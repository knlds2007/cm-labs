#!/bin/sh
set -eu

base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
case "${1:-}" in
    assemble)
        shift
        exec "${PYTHON:-python3}" "$base/src/assembler.py" "$@"
        ;;
    interpret)
        shift
        exec "${PYTHON:-python3}" "$base/src/interpreter.py" "$@"
        ;;
    test)
        shift
        export PYTHONPATH="$base/src${PYTHONPATH:+:$PYTHONPATH}"
        exec "${PYTHON:-python3}" -m unittest discover -s "$base/tests" "$@"
        ;;
    *)
        echo "Использование: $0 assemble ИСХОДНИК РЕЗУЛЬТАТ [--test]" >&2
        echo "               $0 interpret ПРОГРАММА ДАМП НАЧАЛО КОНЕЦ" >&2
        echo "               $0 test [-v]" >&2
        exit 2
        ;;
esac
