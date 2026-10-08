#!/bin/bash
# Задача 3. Graphviz-код и изображения зависимостей matplotlib и express.
# Нужен Graphviz: sudo apt install graphviz

cd "$(dirname "$0")" || exit 1

python3 deps_graph.py pypi matplotlib > matplotlib.dot
python3 deps_graph.py npm express > express.dot

dot -Tpng matplotlib.dot -o matplotlib.png
dot -Tpng express.dot -o express.png

echo "Готово: matplotlib.dot, matplotlib.png, express.dot, express.png"
