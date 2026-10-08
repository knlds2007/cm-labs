#!/bin/bash
# Ошибка: стартовый скрипт не существует.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --script examples/scripts/missing.txt
