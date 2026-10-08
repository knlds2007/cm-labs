#!/bin/bash
# Запуск эмулятора с параметром --vfs.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/several_files
