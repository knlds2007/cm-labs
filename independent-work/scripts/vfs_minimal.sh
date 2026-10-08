#!/bin/bash
# Этап 3. Минимальная VFS (один файл): examples/vfs/minimal

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/minimal \
    --script examples/scripts/stage3.txt
