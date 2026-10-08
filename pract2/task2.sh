#!/bin/bash
# Задача 2. Служебная информация о пакете express (JavaScript).

echo "=== npm view express ==="
npm view express

echo
echo "=== package.json из пакета express ==="
dir=$(mktemp -d)
(cd "$dir" && npm pack express --silent >/dev/null && tar -xzf express-*.tgz)
cat "$dir/package/package.json"
rm -rf "$dir"
