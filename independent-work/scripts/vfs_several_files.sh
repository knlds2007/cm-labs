#!/bin/bash
# Этап 3. VFS из нескольких файлов: examples/vfs/several_files

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/several_files \
    --script examples/scripts/stage3.txt
