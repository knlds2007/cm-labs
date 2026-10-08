#!/bin/bash
# Задача 1. Получение matplotlib без менеджера пакетов: из git-репозитория.

dir=$(mktemp -d)
repo=https://github.com/matplotlib/matplotlib.git
git clone --depth 1 "$repo" "$dir/matplotlib"

echo
echo "=== Описание пакета в pyproject.toml ==="
sed -n '/^\[project\]/,/^\[/p' "$dir/matplotlib/pyproject.toml"

echo
echo "Исходники лежат в $dir/matplotlib"
echo "Установка из исходников: python3 -m pip install $dir/matplotlib"
