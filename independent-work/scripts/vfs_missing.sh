#!/bin/bash
# Этап 3. Ошибка загрузки VFS: каталог не существует.

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/missing \
    --script examples/scripts/stage3.txt
