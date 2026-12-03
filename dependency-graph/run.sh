#!/bin/sh
set -eu

base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -z "${PYTHON:-}" ] && [ -x "$base/.venv/bin/python" ]; then
    PYTHON="$base/.venv/bin/python"
fi
case "${1:-}" in
    config|direct|graph|reverse|visualize)
        stage=$1
        shift
        exec "${PYTHON:-python3}" "$base/src/$stage.py" "$@"
        ;;
    test)
        shift
        export PYTHONPATH="$base/src${PYTHONPATH:+:$PYTHONPATH}"
        exec "${PYTHON:-python3}" -m unittest discover -s "$base/tests" "$@"
        ;;
    *)
        echo "Использование: $0 {config|direct|graph|reverse|visualize} КОНФИГ.yaml" >&2
        echo "              $0 test" >&2
        exit 2
        ;;
esac
