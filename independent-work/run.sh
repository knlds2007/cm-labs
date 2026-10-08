#!/bin/bash
# Запуск эмулятора и тестов.
#   ./run.sh          запустить эмулятор
#   ./run.sh test     запустить тесты

ROOT=$(cd "$(dirname "$0")" && pwd)

if [ "${1:-}" = "test" ]; then
    PYTHONPATH="$ROOT/src" exec python3 -m unittest discover \
        -s "$ROOT/tests" -v
fi

exec python3 "$ROOT/src/main.py" "$@"
