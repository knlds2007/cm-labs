#!/bin/bash
# Задача 2. Получение express без менеджера пакетов: из git-репозитория.

dir=$(mktemp -d)
git clone --depth 1 https://github.com/expressjs/express.git "$dir/express"

echo
echo "=== Версия и зависимости из package.json ==="
grep -E '"(name|version)"' "$dir/express/package.json"
sed -n '/"dependencies"/,/}/p' "$dir/express/package.json"

echo
echo "Исходники лежат в $dir/express"
echo "Установка зависимостей: cd $dir/express && npm install"
