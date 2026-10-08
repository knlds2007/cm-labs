#!/bin/bash
# Ошибка: неизвестный параметр командной строки.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --unknown value
