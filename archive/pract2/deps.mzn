% Задача 7. Задача о зависимостях пакетов в общей форме.
% Конкретный экземпляр задачи описывается только файлом данных .dzn.
%
% Версии каждого пакета пронумерованы по возрастанию: 1, 2, ...
% installed[p] = 0 означает, что пакет p не установлен.

enum PACKAGE;
PACKAGE: root_package;
int: max_versions;
array[PACKAGE] of 1..max_versions: n_versions;
array[PACKAGE, 1..max_versions] of string: version_names;

% Зависимость d: пакет dep_pkg[d] версии dep_ver[d] требует
% пакет dep_on[d] версии из диапазона dep_lo[d]..dep_hi[d]
int: n_deps;
set of int: DEP = 1..n_deps;
array[DEP] of PACKAGE: dep_pkg;
array[DEP] of int: dep_ver;
array[DEP] of PACKAGE: dep_on;
array[DEP] of int: dep_lo;
array[DEP] of int: dep_hi;

array[PACKAGE] of var 0..max_versions: installed;

constraint forall(p in PACKAGE)(installed[p] <= n_versions[p]);
constraint installed[root_package] = 1;

% Если установлена версия с зависимостью, зависимость выполнена
constraint forall(d in DEP)(
    installed[dep_pkg[d]] = dep_ver[d] ->
        installed[dep_on[d]] in dep_lo[d]..dep_hi[d]
);

% Пакет (кроме root) ставится, только если его кто-то требует
constraint forall(p in PACKAGE where p != root_package)(
    installed[p] > 0 -> exists(d in DEP where dep_on[d] = p)(
        installed[dep_pkg[d]] = dep_ver[d]
    )
);

% Предпочитаем самые новые версии
solve maximize sum(installed);

output [
    if fix(installed[p]) > 0 then
        show(p) ++ " " ++ version_names[p, fix(installed[p])] ++ "\n"
    else "" endif
    | p in PACKAGE
];
