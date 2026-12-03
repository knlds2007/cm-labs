"""Вывод всех прямых зависимостей заданного выпуска Cargo."""

from cargo_index import CargoIndex
from config import config_parser, load_config


def format_dependency(dependency):
    """Показать пакет, ограничение, тип, псевдоним и целевую платформу."""
    flags = [dependency.kind]
    if dependency.optional:
        flags.append("optional")
    if dependency.target:
        flags.append(dependency.target)
    if dependency.alias:
        flags.append(f"alias={dependency.alias}")
    if dependency.registry:
        flags.append(f"registry={dependency.registry}")
    return f"{dependency.name} {dependency.requirement} [{', '.join(flags)}]"


def main():
    """Показать записи deps для заданного пакета и версии."""
    parser = config_parser("Прямые зависимости Cargo")
    try:
        config = load_config(parser.parse_args().config)
        if config.test_mode:
            raise ValueError("Для этапа сбора данных задайте test_mode: false")
        index = CargoIndex(config.repository)
        release = index.exact(config.package, config.version)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")
    print(release.package)
    for dependency in release.dependencies:
        print(format_dependency(dependency))
    if not release.dependencies:
        print("Прямых зависимостей нет")


if __name__ == "__main__":
    main()
