#!/bin/bash
# Этап 3. VFS с 5 уровнями вложенности: examples/vfs/deep

cd "$(dirname "$0")/.." || exit 1
python3 src/main.py --vfs examples/vfs/deep \
    --script examples/scripts/stage3.txt
