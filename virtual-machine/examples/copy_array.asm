# Исходный массив [17, 0, 1234] в ячейках 256–258.
load 256, r0
load 17, r1
write r0, r1
load 257, r2
load 0, r1
write r2, r1
load 258, r2
load 1234, r1
write r2, r1

# Копия в ячейках 512–514.
load 512, r3
read r1, 0, r0
write r3, r1
load 513, r3
read r1, 1, r0
write r3, r1
load 514, r3
read r1, 2, r0
write r3, r1
