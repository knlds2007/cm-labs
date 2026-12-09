# Исходный вектор в ячейках 256–263.
load 256, r0
load 1, r2
write r0, r2
load 257, r1
load 2, r2
write r1, r2
load 258, r1
load 3, r2
write r1, r2
load 259, r1
load 4, r2
write r1, r2
load 260, r1
load 5, r2
write r1, r2
load 261, r1
load 6, r2
write r1, r2
load 262, r1
load 7, r2
write r1, r2
load 263, r1
load 8, r2
write r1, r2

# Результат в ячейках 512–519.
load 512, r3
bswap 0, r3, r0, 0
bswap 1, r3, r0, 1
bswap 2, r3, r0, 2
bswap 3, r3, r0, 3
bswap 4, r3, r0, 4
bswap 5, r3, r0, 5
bswap 6, r3, r0, 6
bswap 7, r3, r0, 7
