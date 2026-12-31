# Counts for all the main comparisons

Method rows in the first two tables give the number correct out of `n`. `types`
counts distinct short spellings, `pages` distinct articles. `possible` counts
cases whose answer was among the training readings. `repeat` counts those with a
subsequent short use after a declaration of that reading on some training page.
The [plan](plan.md) defines each method. The [replay](replay.md) also produces
smaller panels and paired changes grouped by spelling and article. The columns
overlap.

## Exact name

A natural use has an immediate or later link. The constructed panel replaces the
whole written name and parenthesized short spelling by the short spelling. Each
case counts even when no training page supplies that name for these initials.

| Rule        | Dev natural | Dev immediate | Dev later | Dev constructed | Test natural | Test immediate | Test later | Test constructed |
| :---------- | ----------: | ------------: | --------: | --------------: | -----------: | -------------: | ---------: | ---------------: |
| n           |         675 |           222 |       453 |            6280 |          724 |            259 |        465 |             6858 |
| types       |         512 |           213 |       320 |            3026 |          567 |            245 |        347 |             3237 |
| pages       |         595 |           198 |       410 |            4200 |          624 |            221 |        420 |             4421 |
| possible    |         573 |           151 |       422 |            5441 |          625 |            192 |        433 |             5863 |
| repeat      |         531 |           122 |       409 |            4998 |          564 |            155 |        409 |             5399 |
| `common`    |         406 |            88 |       318 |            3718 |          417 |             87 |        330 |             4003 |
| `literal`   |         281 |            58 |       223 |            2609 |          281 |             66 |        215 |             2818 |
| `signed`    |         427 |            98 |       329 |            4014 |          436 |            108 |        328 |             4238 |
| `reverse`   |         404 |            87 |       317 |            3542 |          404 |             85 |        319 |             3746 |
| `near`      |         425 |            95 |       330 |            4073 |          444 |             98 |        346 |             4321 |
| `passage`   |         454 |           110 |       344 |            4422 |          497 |            135 |        362 |             4750 |
| `align`     |         457 |           109 |       348 |            4405 |          494 |            134 |        360 |             4749 |
| `phrase`    |         448 |           110 |       338 |            4308 |          473 |            118 |        355 |             4592 |
| `exclusive` |         448 |           100 |       348 |            4303 |          477 |            117 |        360 |             4585 |
| `separate`  |         457 |           108 |       349 |            4366 |          479 |            124 |        355 |             4672 |
| `rotate`    |         337 |            58 |       279 |            3097 |          340 |             61 |        279 |             3255 |
| `omit`      |         448 |           108 |       340 |            4386 |          499 |            137 |        362 |             4693 |
| `volume`    |         297 |            52 |       245 |            2804 |          284 |             53 |        231 |             3012 |
| `position`  |         306 |            67 |       239 |            3457 |          295 |             66 |        229 |             3689 |
| `confirmed` |         453 |           109 |       344 |            4410 |          490 |            134 |        356 |             4765 |

## Exact following position

Bare includes plain uses and all later links. Later on its own excludes
previously visible labels. End and punctuation count. The following position of
an immediate label is fixed by construction and excluded.

Each row is a method from the saved ledger. For the long-name transfers, `all`
pools readings, `top` chooses the common reading, `read` takes align, `mixed`
rotates, `matched` takes position and `both` takes confirmed. Supplied is a
separate diagnostic which receives the reference name.

| Rule             | Dev bare | Dev later | Dev constructed | Test bare | Test later | Test constructed |
| :--------------- | -------: | --------: | --------------: | --------: | ---------: | ---------------: |
| n                |    85713 |       453 |            6280 |     86152 |        465 |             6858 |
| types            |     6852 |       320 |            3026 |      6865 |        347 |             3237 |
| pages            |    31137 |       410 |            4200 |     31060 |        420 |             4421 |
| `raw`            |    32058 |       138 |             950 |     32173 |        136 |             1009 |
| `plain`          |    32192 |       141 |            1002 |     32339 |        140 |             1076 |
| `after`          |     7294 |        66 |             878 |      7321 |         72 |              985 |
| `after_common`   |     8022 |        72 |             755 |      8030 |         76 |              851 |
| `after_chosen`   |    12030 |        77 |             764 |     11896 |         71 |              828 |
| `pool`           |    29292 |       146 |            1145 |     29413 |        139 |             1262 |
| `frequent`       |    30032 |       137 |            1105 |     30057 |        140 |             1224 |
| `chosen`         |    30893 |       143 |            1097 |     31004 |        142 |             1191 |
| `mirror`         |    28867 |       117 |            1033 |     28944 |        122 |             1131 |
| `displace`       |    31019 |       141 |            1070 |     31125 |        141 |             1146 |
| `definitions`    |    29109 |       137 |            1324 |     29204 |        138 |             1418 |
| `tie_pool`       |    32216 |       142 |            1026 |     32354 |        140 |             1121 |
| `tie_common`     |    32209 |       142 |            1033 |     32337 |        140 |             1118 |
| `tie_chosen`     |    32222 |       142 |            1032 |     32345 |        140 |             1120 |
| `full_all`       |    11836 |        46 |            1603 |     12084 |         53 |             1814 |
| `full_top`       |    10453 |        36 |            1480 |     10572 |         44 |             1618 |
| `full_read`      |    11356 |        40 |            1507 |     11505 |         47 |             1619 |
| `full_mixed`     |    11550 |        36 |            1382 |     11642 |         46 |             1444 |
| `full_matched`   |     9509 |        45 |            1502 |      9686 |         50 |             1697 |
| `full_both`      |    11453 |        39 |            1499 |     11570 |         46 |             1623 |
| `closer_all`     |    32224 |       142 |            1283 |     32399 |        141 |             1383 |
| `closer_top`     |    32219 |       140 |            1193 |     32372 |        143 |             1281 |
| `closer_read`    |    32222 |       140 |            1211 |     32375 |        141 |             1300 |
| `closer_mixed`   |    32218 |       141 |            1164 |     32372 |        142 |             1247 |
| `closer_matched` |    32212 |       142 |            1258 |     32379 |        143 |             1344 |
| `closer_both`    |    32225 |       140 |            1213 |     32371 |        140 |             1302 |
| `ties_all`       |    32225 |       142 |            1040 |     32354 |        141 |             1132 |
| `ties_top`       |    32215 |       142 |            1036 |     32362 |        141 |             1125 |
| `ties_read`      |    32218 |       142 |            1036 |     32365 |        141 |             1127 |
| `ties_mixed`     |    32217 |       142 |            1034 |     32360 |        141 |             1118 |
| `ties_matched`   |    32215 |       142 |            1036 |     32354 |        141 |             1130 |
| `ties_both`      |    32217 |       142 |            1036 |     32364 |        141 |             1129 |
| `supplied`       |        - |       146 |            1095 |         - |        143 |             1173 |

## Two expansions of the same short spelling

Entries are pairs with both open names exact / both exchanged. The remaining
pairs have at least one other outcome.

| Rule      | Dev natural | Dev constructed | Test natural | Test constructed |
| :-------- | ----------: | --------------: | -----------: | ---------------: |
| n         |          29 |             691 |           39 |              808 |
| common    |         0/0 |             0/0 |          0/0 |              0/0 |
| literal   |         0/0 |            41/4 |          1/0 |             54/4 |
| signed    |         3/0 |            96/7 |          5/0 |             95/6 |
| reverse   |         1/0 |            41/8 |          3/0 |             29/8 |
| near      |         1/0 |           106/0 |          5/0 |             93/2 |
| passage   |         5/0 |           163/3 |         13/0 |            181/4 |
| align     |         5/0 |           162/4 |         12/0 |            186/2 |
| phrase    |         5/0 |           151/2 |          7/0 |            160/9 |
| exclusive |         6/0 |           111/1 |          7/0 |            123/1 |
| separate  |         4/0 |           111/2 |          6/0 |            126/2 |
| rotate    |         0/0 |           14/14 |          0/0 |            18/15 |
| omit      |         5/0 |           155/3 |         10/0 |            165/5 |
| volume    |         0/0 |             0/0 |          0/0 |              0/0 |
| position  |         1/0 |            47/2 |          1/0 |             46/5 |
| confirmed |         5/0 |           163/4 |         12/0 |            186/2 |

## Allocation of two supplied followers

For two different names and followers of the same short spelling, each entry
gives **original favored / tied / crossed favored**. These are separate pairs
selected before comparing the allocations. All rows use at least one witness per
permission. See the raw replay for the two-witness variation.

- `full` and `back` look at +1 and −1 from the long name in articles without the
  short spelling.
- `repeat` and `previous` look at +1 and −1 from a later short use after a link.
  `mixed` disrupts the training link to that later use.
- `align` and `rotate` take the saved open proposals. `label` supplies the
  answer for diagnostic purposes.

| Origin and reading |  Dev later |    Dev contract | Dev contract-letters | Test later |   Test contract | Test contract-letters |
| :----------------- | ---------: | --------------: | -------------------: | ---------: | --------------: | --------------------: |
| full, align        | 0 / 12 / 2 |  136 / 469 / 60 |        46 / 132 / 15 |  3 / 7 / 4 |  151 / 548 / 69 |         54 / 149 / 17 |
| full, rotate       |  2 / 9 / 3 |   85 / 499 / 81 |        31 / 134 / 28 | 0 / 13 / 1 |   95 / 578 / 95 |         27 / 168 / 25 |
| full, label        |  5 / 6 / 3 |  184 / 413 / 68 |        62 / 114 / 17 |  5 / 4 / 5 |  214 / 472 / 82 |         77 / 122 / 21 |
| back, align        | 0 / 11 / 3 |  104 / 471 / 90 |        20 / 152 / 21 | 2 / 10 / 2 | 108 / 556 / 104 |         25 / 171 / 24 |
| back, rotate       | 1 / 13 / 0 |   89 / 501 / 75 |        20 / 153 / 20 | 2 / 11 / 1 |   93 / 591 / 84 |         15 / 183 / 22 |
| back, label        |  2 / 7 / 5 | 130 / 415 / 120 |        31 / 137 / 25 | 1 / 11 / 2 | 151 / 479 / 138 |         34 / 159 / 27 |
| repeat, align      |  4 / 9 / 1 |  122 / 477 / 66 |        42 / 140 / 11 |  2 / 7 / 5 |  138 / 552 / 78 |         39 / 167 / 14 |
| repeat, rotate     | 0 / 11 / 3 |   89 / 518 / 58 |        20 / 161 / 12 | 0 / 13 / 1 |   79 / 593 / 96 |         18 / 176 / 26 |
| repeat, label      |  8 / 6 / 0 |  161 / 416 / 88 |        52 / 125 / 16 |  3 / 8 / 3 |  187 / 482 / 99 |         58 / 145 / 17 |
| previous, align    | 1 / 13 / 0 |   81 / 507 / 77 |        11 / 170 / 12 |  1 / 9 / 4 |  104 / 577 / 87 |         22 / 183 / 15 |
| previous, rotate   | 1 / 12 / 1 |   60 / 537 / 68 |         7 / 172 / 14 | 1 / 12 / 1 |   72 / 625 / 71 |          9 / 199 / 12 |
| previous, label    |  5 / 8 / 1 |  106 / 466 / 93 |        22 / 156 / 15 | 0 / 11 / 3 | 139 / 510 / 119 |         28 / 173 / 19 |
| mixed, align       | 0 / 13 / 1 |  104 / 473 / 88 |        26 / 149 / 18 |  2 / 9 / 3 | 111 / 556 / 101 |         28 / 172 / 20 |
| mixed, rotate      | 1 / 12 / 1 |   85 / 524 / 56 |         25 / 162 / 6 | 1 / 12 / 1 |   97 / 588 / 83 |         25 / 180 / 15 |
| mixed, label       |  3 / 9 / 2 | 132 / 430 / 103 |        29 / 144 / 20 | 2 / 10 / 2 | 125 / 523 / 120 |         33 / 157 / 30 |
