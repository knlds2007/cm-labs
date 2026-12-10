#!/bin/sh
set -eu

project=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python=${PYTHON:-python3}

case "${1:-}" in
    install)
        shift
        exec "$python" -m pip install -r "$project/requirements.txt" "$@"
        ;;
    test)
        shift
        export PYTHONPATH="$project/src${PYTHONPATH:+:$PYTHONPATH}"
        exec "$python" -m unittest discover -s "$project/tests" "$@"
        ;;
    *)
        exec "$python" "$project/src/main.py" "$@"
        ;;
esac
