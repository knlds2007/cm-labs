#!/bin/bash
# Этап 3. Ошибка загрузки VFS: неверный формат (файл вместо каталога).

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/minimal/readme.txt \
    --script examples/scripts/stage3.txt
