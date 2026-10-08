#!/bin/bash
# Задачи 4-7. Запуск всех моделей MiniZinc.
# Нужен MiniZinc: https://www.minizinc.org/software.html

cd "$(dirname "$0")" || exit 1

run() {
    echo "=== minizinc $* ==="
    minizinc --solver gecode "$@"
    echo
}

run lucky.mzn
run menu.mzn
run foo.mzn
run deps.mzn menu.dzn
run deps.mzn foo.dzn
