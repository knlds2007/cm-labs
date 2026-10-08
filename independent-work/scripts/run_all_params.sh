#!/bin/bash
# Запуск эмулятора с обоими параметрами.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/several_files \
    --script examples/scripts/stage2.txt
