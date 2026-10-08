#!/bin/bash
# Задача 1. Служебная информация о пакете matplotlib (Python).
# Перед запуском: python3 -m pip install matplotlib

echo "=== pip show matplotlib ==="
python3 -m pip show matplotlib

echo
echo "=== Заголовки файла METADATA (каталог *.dist-info) ==="
python3 -c "
import importlib.metadata as m
print(m.distribution('matplotlib').read_text('METADATA'))
" | grep -E '^[A-Z][A-Za-z-]+: ' | grep -v '^License'
