"""Чтение и проверка конфигурации YAML."""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")
TEST_NAME = re.compile(r"[A-Z]+")
NUMBER = r"(?:0|[1-9][0-9]*)"
IDENTIFIER = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"
VERSION = re.compile(
    rf"(?P<core>{NUMBER}\.{NUMBER}\.{NUMBER})"
    rf"(?:-(?P<pre>{IDENTIFIER}))?(?:\+(?P<build>{IDENTIFIER}))?"
)


class ConfigError(ValueError):
    """Ошибка чтения или проверки конфигурации."""


@dataclass(frozen=True)
class Config:
    """Настройки анализа из YAML."""

    package: str
    repository: str
    test_mode: bool
    version: str
    output: Path
    ascii_tree: bool


def valid_version(value):
    """Проверить синтаксис точной версии SemVer."""
    match = VERSION.fullmatch(value)
    return bool(match) and not any(
        part.isdigit() and part.startswith("0") and len(part) > len("0")
        for part in (match["pre"] or "").split(".")
    )


def read_values(path):
    """Загрузить отображение с шестью известными параметрами."""
    try:
        values = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise ConfigError(f"Не удалось прочитать YAML {path}: {exc}") from exc
    if not isinstance(values, dict):
        raise ConfigError("В YAML ожидается отображение ключей и значений")
    fields = Config.__annotations__.keys()
    missing, extra = fields - values.keys(), values.keys() - fields
    if missing:
        names = ", ".join(sorted(missing))
        raise ConfigError(f"Отсутствуют параметры: {names}")
    if extra:
        names = ", ".join(map(str, extra))
        raise ConfigError(f"Неизвестные параметры: {names}")
    return values


def text_value(values, key):
    """Получить непустое строковое значение."""
    value = values[key]
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{key}: ожидается непустая строка")
    return value.strip()


def bool_value(values, key):
    """Получить логическое значение YAML."""
    value = values[key]
    if not isinstance(value, bool):
        raise ConfigError(f"{key}: ожидается true или false")
    return value


def repository_value(value, directory, test_mode):
    """Проверить URL индекса Cargo или путь к тестовому JSON."""
    if not test_mode:
        return index_url(value, directory)
    path = (directory / value).resolve()
    if not path.is_file():
        raise ConfigError(f"repository: тестовый файл не найден: {path}")
    return str(path)


def index_url(value, directory):
    """Проверить URL разреженного индекса Cargo."""
    url = urlsplit(value.removeprefix("sparse+"))
    if url.scheme == "file" and not url.netloc and url.path:
        path = (directory / unquote(url.path)).resolve()
        if not path.is_dir():
            raise ConfigError(f"repository: каталог индекса не найден: {path}")
        return path.as_uri()
    if url.scheme in {"http", "https"} and url.hostname:
        if not any((url.username, url.password, url.query, url.fragment)):
            _ = url.port
            return url.geturl().rstrip("/")
    raise ConfigError("repository: ожидается URL HTTP(S) или file: индекса")


def output_value(value, directory):
    """Проверить имя файла PNG и доступность его родительского пути."""
    path = (directory / value).resolve()
    if path.suffix.lower() != ".png" or path.is_dir():
        raise ConfigError("output: ожидается имя файла с расширением .png")
    for parent in path.parents:
        if parent.exists() and not parent.is_dir():
            raise ConfigError(f"output: {parent} не является каталогом")
    return path


def load_config(path):
    """Загрузить настройки и разрешить пути относительно YAML-файла."""
    path = Path(path).resolve()
    values = read_values(path)
    test_mode = bool_value(values, "test_mode")
    package = text_value(values, "package")
    pattern = TEST_NAME if test_mode else NAME
    if not pattern.fullmatch(package):
        raise ConfigError(
            f"package: ожидается имя в формате {pattern.pattern}"
        )
    version = text_value(values, "version")
    if not valid_version(version):
        raise ConfigError("version: ожидается точная версия SemVer (1.0.0)")
    try:
        repository = repository_value(
            text_value(values, "repository"), path.parent, test_mode
        )
    except ConfigError:
        raise
    except ValueError as exc:
        raise ConfigError(f"repository: {exc}") from exc
    output = output_value(text_value(values, "output"), path.parent)
    outputs = {output, output.with_suffix(".d2")}
    inputs = {path, Path(repository)} if test_mode else {path}
    if inputs & outputs:
        raise ConfigError("output: имя совпадает с входным файлом")
    return Config(
        package, repository, test_mode, version, output,
        bool_value(values, "ascii_tree"),
    )


def config_parser(description):
    """Создать парсер с обязательным путём к YAML-файлу."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("config", type=Path, help="путь к файлу YAML")
    return parser


def main():
    """Показать все параметры для демонстрации первого этапа."""
    parser = config_parser("Проверка конфигурации")
    try:
        config = load_config(parser.parse_args().config)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")
    for field, value in vars(config).items():
        if isinstance(value, bool):
            value = str(value).lower()
        print(f"{field}={value}")


if __name__ == "__main__":
    main()
