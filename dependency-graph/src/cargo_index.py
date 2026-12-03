"""Чтение записей из разреженного индекса Cargo напрямую по URL."""

import json
from dataclasses import dataclass
from urllib.request import urlopen

from config import NAME, valid_version
from versions import parse_comparator, precedence, requirement_matches

SPLIT_PREFIX = 4
FETCH_TIMEOUT = 15


@dataclass(frozen=True)
class Package:
    """Узел графа с именем и версией. У тестовых узлов версии нет."""

    name: str
    version: str = ""

    def __str__(self):
        return f"{self.name}@{self.version}" if self.version else self.name


@dataclass(frozen=True)
class Dependency:
    """Одна запись deps, включая имя исходного пакета при переименовании."""

    name: str
    requirement: str
    kind: str = "normal"
    optional: bool = False
    target: str | None = None
    alias: str | None = None
    registry: str | None = None


@dataclass(frozen=True)
class Release:
    """Метаданные опубликованной версии пакета."""

    package: Package
    dependencies: tuple[Dependency, ...]
    yanked: bool


def crate_path(name):
    """Получить путь записи по правилам Cargo Registry Index."""
    if not NAME.fullmatch(name):
        raise ValueError(f"Неверное имя пакета: {name!r}")
    name = name.lower()
    if len(name) >= SPLIT_PREFIX:
        return f"{name[:2]}/{name[2:4]}/{name}"
    prefix = f"3/{name[0]}" if len(name) == len("abc") else str(len(name))
    return f"{prefix}/{name}"


def read_release(record):
    """Преобразовать строку индекса Cargo в запись о выпуске."""
    dependencies = tuple(
        Dependency(
            name=dep.get("package") or dep["name"], requirement=dep["req"],
            kind=dep.get("kind") or "normal",
            optional=dep.get("optional", False), target=dep.get("target"),
            alias=dep["name"] if dep.get("package") else None,
            registry=dep.get("registry"),
        )
        for dep in record["deps"]
    )
    version = record["vers"]
    if not isinstance(version, str) or not valid_version(version):
        raise ValueError(f"Неверная версия в индексе: {version!r}")
    return Release(Package(record["name"], version), dependencies,
                   record.get("yanked", False))


class CargoIndex:
    """Индекс с кэшем запросов в памяти одного запуска."""

    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.cache = {}

    def releases(self, name):
        """Прочитать строки NDJSON для всех версий данного пакета."""
        key = name.lower()
        if key not in self.cache:
            url = f"{self.base_url}/{crate_path(name)}"
            try:
                with urlopen(url, timeout=FETCH_TIMEOUT) as stream:
                    self.cache[key] = tuple(
                        read_release(json.loads(line)) for line in stream
                        if line.strip()
                    )
            except OSError as exc:
                raise ValueError(f"Не удалось загрузить {url}: {exc}") from exc
            except (ValueError, KeyError, TypeError) as exc:
                message = f"Повреждённая запись индекса {url}: {exc}"
                raise ValueError(message) from exc
        return self.cache[key]

    def exact(self, name, version):
        """Найти конкретный выпуск, в том числе помеченный yanked."""
        for release in self.releases(name):
            if release.package.version == version:
                return release
        raise ValueError(f"В индексе отсутствует {name}@{version}")

    def resolve(self, dependency):
        """Выбрать новейшую допустимую версию зависимости из индекса."""
        if dependency.registry:
            raise ValueError(
                f"Для {dependency.name} нужен отдельный реестр: "
                f"{dependency.registry}"
            )
        comparators = tuple(
            parse_comparator(part) for part in dependency.requirement.split(",")
        )
        candidates = (
            release for release in self.releases(dependency.name)
            if not release.yanked and requirement_matches(
                precedence(release.package.version), comparators
            )
        )
        chosen = max(candidates, key=lambda x: precedence(x.package.version),
                     default=None)
        if chosen is None:
            raise ValueError(
                f"Нет доступной версии {dependency.name} "
                f"{dependency.requirement}"
            )
        return chosen.package
