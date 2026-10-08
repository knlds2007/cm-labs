% Задача 6. Зависимости пакетов root, foo, left, right, shared, target.
% Версия пакета задаётся номером в списке его версий,
% 0 означает, что пакет не установлен.

array[1..2] of string: foo_versions = ["1.0.0", "1.1.0"];
array[1..2] of string: shared_versions = ["1.0.0", "2.0.0"];
array[1..2] of string: target_versions = ["1.0.0", "2.0.0"];

var 0..2: foo;
var 0..1: left;
var 0..1: right;
var 0..2: shared;
var 0..2: target;

% root 1.0.0 -> foo ^1.0.0 и target ^2.0.0
constraint foo >= 1;
constraint target = 2;
% foo 1.1.0 -> left ^1.0.0 и right ^1.0.0
constraint foo = 2 -> left = 1 /\ right = 1;
% left 1.0.0 -> shared >=1.0.0
constraint left = 1 -> shared >= 1;
% right 1.0.0 -> shared <2.0.0
constraint right = 1 -> shared = 1;
% shared 1.0.0 -> target ^1.0.0
constraint shared = 1 -> target = 1;

% Пакет ставится, только если он кому-то нужен
constraint left = 1 -> foo = 2;
constraint right = 1 -> foo = 2;
constraint shared >= 1 -> left = 1 \/ right = 1;

% Предпочитаем самые новые версии
solve maximize foo + left + right + shared + target;

function string: ver(var int: v, array[int] of string: names) =
    if fix(v) = 0 then "не установлен" else names[fix(v)] endif;

output [
    "root 1.0.0\n",
    "foo ", ver(foo, foo_versions), "\n",
    "left ", ver(left, ["1.0.0"]), "\n",
    "right ", ver(right, ["1.0.0"]), "\n",
    "shared ", ver(shared, shared_versions), "\n",
    "target ", ver(target, target_versions), "\n"
];
