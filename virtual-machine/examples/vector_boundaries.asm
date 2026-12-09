# Исходный вектор в ячейках 256–263.
load 256, r0
load 0x00000000, r2
write r0, r2
load 257, r1
load 0x03FFFFFF, r2
write r1, r2
load 258, r1
load 0x00000080, r2
write r1, r2
load 259, r1
load 0x00000100, r2
write r1, r2
load 260, r1
load 0x00010000, r2
write r1, r2
load 261, r1
load 0x01000001, r2
write r1, r2
load 262, r1
load 0x00FF00FF, r2
write r1, r2
load 263, r1
load 0x01010101, r2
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
