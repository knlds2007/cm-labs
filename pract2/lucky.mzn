% Задача 4. Счастливый билет: сумма первых трёх цифр равна сумме
% последних трёх. Все цифры различны, сумма трёх цифр минимальна.
include "globals.mzn";

array[1..6] of var 0..9: digits;
var 0..27: half_sum = sum(digits[1..3]);

constraint half_sum = sum(digits[4..6]);
constraint all_different(digits);

solve minimize half_sum;

output [
    "Билет: ", concat([show(d) | d in digits]), "\n",
    "Сумма трёх цифр: ", show(half_sum), "\n"
];
