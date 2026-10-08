#!/bin/bash
# Запуск эмулятора с параметром --script.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --script examples/scripts/stage2.txt
