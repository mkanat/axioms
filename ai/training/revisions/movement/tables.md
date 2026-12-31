# Movement on reserved pages

[Findings](README.md) · [Method and definitions](plan.md) ·
[Neighbor and width rules](neighbor/plan.md) ·
[Document order](documents/plan.md) · [Raw tables and checks](STATUS.md)

Openings and matched paragraphs are separate overlapping comparisons. A positive
full change counts a complete paragraph correct only with the edit. A loss
counts one correct only when kept. Local matches can survive other edits. The
alternative comparisons give wins and losses for the main rule. The document
rows compare local choices to the last available site where indicated. One
percentage point is abbreviated pp.

## Local and complete recovery

| Corpus   | Policy   | Changed by writer | Abstained | Local match | Old local match | Full gains | Full losses | Net full |
| -------- | -------- | ----------------: | --------: | ----------: | --------------: | ---------: | ----------: | -------: |
| Openings | Any      |            60,048 |     2,533 |         397 |          51,390 |        121 |      30,256 |  -30,135 |
| Openings | Majority |               175 |    62,406 |          96 |              43 |         28 |          27 |       +1 |
| Openings | Whole    |               296 |    62,285 |          82 |              65 |         41 |          36 |       +5 |
| Paired   | Any      |           317,842 |       979 |         838 |         301,027 |        354 |     220,369 | -220,015 |
| Paired   | Majority |               180 |   318,641 |         100 |              44 |         45 |          31 |      +14 |
| Paired   | Whole    |               208 |   318,613 |          82 |              65 |         52 |          43 |       +9 |

## Whole paragraphs over all eligible rows

| Corpus   | Policy   |                 All correct | Change from copy | Changed rows recovered |         Unchanged rows lost |
| -------- | -------- | --------------------------: | ---------------: | ---------------------: | --------------------------: |
| Openings | Copy     |   32,537 / 62,581 (51.992%) |       +0.0000 pp |    0 / 30,044 (0.000%) |         0 / 32,537 (0.000%) |
| Openings | Any      |     2,402 / 62,581 (3.838%) |      -48.1536 pp |  121 / 30,044 (0.403%) |   30,256 / 32,537 (92.990%) |
| Openings | Majority |   32,538 / 62,581 (51.993%) |       +0.0016 pp |   28 / 30,044 (0.093%) |        27 / 32,537 (0.083%) |
| Openings | Whole    |   32,542 / 62,581 (52.000%) |       +0.0080 pp |   41 / 30,044 (0.136%) |        36 / 32,537 (0.111%) |
| Paired   | Copy     | 221,240 / 318,821 (69.393%) |       +0.0000 pp |    0 / 97,581 (0.000%) |        0 / 221,240 (0.000%) |
| Paired   | Any      |    1,225 / 318,821 (0.384%) |      -69.0089 pp |  354 / 97,581 (0.363%) | 220,369 / 221,240 (99.606%) |
| Paired   | Majority | 221,254 / 318,821 (69.398%) |       +0.0044 pp |   45 / 97,581 (0.046%) |       31 / 221,240 (0.014%) |
| Paired   | Whole    | 221,249 / 318,821 (69.396%) |       +0.0028 pp |   52 / 97,581 (0.053%) |       43 / 221,240 (0.019%) |

## Exposure to possible changes

| Corpus   |    Rows | Unchanged | Changed | Offered on changed | Local match | Old local match | Offered pages | Local pages up and down | Full pages up and down |
| -------- | ------: | --------: | ------: | -----------------: | ----------: | --------------: | ------------: | ----------------------: | ---------------------: |
| Openings |  62,581 |    32,537 |  30,044 |                148 |          96 |              16 |           175 |                 96 / 43 |                28 / 27 |
| Paired   | 318,821 |   221,240 |  97,581 |                149 |         100 |              13 |           177 |                100 / 42 |                45 / 29 |

## Subsets of majority proposals

| Corpus   | Majority proposals            | Offers | Local match | Old local match | Full gains | Full losses |
| -------- | ----------------------------- | -----: | ----------: | --------------: | ---------: | ----------: |
| Openings | Contains detected crossing    |    108 |          94 |               2 |         27 |           0 |
| Openings | Same inventory                |     35 |          19 |              11 |         13 |           8 |
| Openings | Changed surround              |    141 |          78 |              32 |         16 |          19 |
| Openings | Changed surround, multi-token |     53 |          30 |               9 |          3 |           6 |
| Openings | Longer                        |     51 |          34 |               4 |          3 |           3 |
| Openings | Shorter                       |     34 |          15 |              13 |          3 |           7 |
| Openings | No decimals                   |    149 |          83 |              33 |         26 |          21 |
| Openings | Multi-token, no decimals      |     48 |          26 |               9 |          5 |           6 |
| Openings | Fresh, no decimals            |     12 |           1 |               9 |          1 |           7 |
| Paired   | Contains detected crossing    |    113 |          97 |               0 |         43 |           0 |
| Paired   | Same inventory                |     34 |          22 |               9 |         15 |           7 |
| Paired   | Changed surround              |    147 |          79 |              35 |         31 |          24 |
| Paired   | Changed surround, multi-token |     30 |          14 |               3 |          7 |           2 |
| Paired   | Longer                        |     30 |          13 |               8 |          5 |           5 |
| Paired   | Shorter                       |     59 |          37 |              14 |          9 |           9 |
| Paired   | No decimals                   |    112 |          61 |              28 |         36 |          21 |
| Paired   | Multi-token, no decimals      |     17 |          10 |               3 |          4 |           2 |
| Paired   | Fresh, no decimals            |      7 |           1 |               6 |          1 |           6 |

## The same site with other arrangements

| Corpus   | Subset        | Offers | Whole move | Fixed positions | Old surround | Facing only | Keep |
| -------- | ------------- | -----: | ---------: | --------------: | -----------: | ----------: | ---: |
| Openings | All           |    175 |         96 |              11 |           18 |          62 |   43 |
| Openings | Multi-token   |     59 |         34 |               1 |            4 |           0 |   10 |
| Openings | Four distinct |     53 |         30 |               0 |            0 |           0 |    9 |
| Paired   | All           |    180 |        100 |               9 |           21 |          80 |   44 |
| Paired   | Multi-token   |     38 |         20 |               1 |            6 |           0 |    4 |
| Paired   | Four distinct |     30 |         14 |               0 |            0 |           0 |    3 |

## Main writer against other choices

| Corpus   | Alternative | Different | Full wins and losses | Two offers | Local wins and losses |
| -------- | ----------- | --------: | -------------------: | ---------: | --------------------: |
| Openings | literal     |        41 |               3 / 14 |          3 |                 0 / 0 |
| Openings | roles       |        13 |                2 / 1 |          2 |                 0 / 0 |
| Openings | single      |        59 |                6 / 6 |          2 |                 0 / 0 |
| Openings | bare        |       127 |              19 / 25 |          2 |                 0 / 0 |
| Openings | near        |        65 |               6 / 14 |          3 |                 0 / 0 |
| Openings | ten         |        54 |               5 / 11 |          0 |                 0 / 0 |
| Openings | count       |       173 |              28 / 27 |          0 |                 0 / 0 |
| Openings | slots       |        89 |               10 / 6 |          0 |                 0 / 0 |
| Openings | whole       |        92 |               4 / 13 |          0 |                 0 / 0 |
| Paired   | literal     |        39 |               4 / 17 |          0 |                 0 / 0 |
| Paired   | roles       |         9 |                1 / 2 |          0 |                 0 / 0 |
| Paired   | single      |        38 |               11 / 2 |          0 |                 0 / 0 |
| Paired   | bare        |       125 |              30 / 30 |          0 |                 0 / 0 |
| Paired   | near        |        71 |              14 / 21 |          0 |                 0 / 0 |
| Paired   | ten         |        55 |              10 / 13 |          0 |                 0 / 0 |
| Paired   | count       |       157 |              43 / 31 |          0 |                 0 / 0 |
| Paired   | slots       |       100 |               24 / 8 |          2 |                 0 / 1 |
| Paired   | whole       |        83 |               9 / 14 |          0 |                 0 / 0 |

## Changing the evidence requirement

| Corpus   | Choice  | Offers | Local match | Old local match | Full gains | Full losses |
| -------- | ------- | -----: | ----------: | --------------: | ---------: | ----------: |
| Openings | all     |    175 |          96 |              43 |         28 |          27 |
| Openings | literal |    137 |          88 |              22 |         25 |          13 |
| Openings | roles   |    164 |          92 |              39 |         26 |          26 |
| Openings | single  |    118 |          64 |              33 |         22 |          21 |
| Openings | bare    |     50 |          35 |               4 |          9 |           2 |
| Openings | near    |    113 |          66 |              24 |         22 |          13 |
| Openings | ten     |    121 |          74 |              27 |         23 |          16 |
| Openings | count   |      2 |           1 |               1 |          0 |           0 |
| Paired   | all     |    180 |         100 |              44 |         45 |          31 |
| Paired   | literal |    141 |          92 |              23 |         41 |          14 |
| Paired   | roles   |    171 |          97 |              41 |         44 |          29 |
| Paired   | single  |    142 |          80 |              40 |         34 |          29 |
| Paired   | bare    |     55 |          44 |               2 |         15 |           1 |
| Paired   | near    |    109 |          73 |              20 |         31 |          10 |
| Paired   | ten     |    125 |          77 |              24 |         35 |          18 |
| Paired   | count   |     23 |          22 |               0 |          2 |           0 |

## Removing the exterior guards

| Corpus   | Policy   |  Offers | Both | Neither | Observed | Looser eligible | New interior | Old interior |
| -------- | -------- | ------: | ---: | ------: | -------: | --------------: | -----------: | -----------: |
| Openings | any      |  60,048 |    0 |   8,261 |      371 |          59,010 |          618 |       54,627 |
| Openings | majority |     175 |    0 |      36 |       93 |             175 |          105 |           44 |
| Openings | whole    |     296 |    0 |     149 |       73 |             295 |          184 |           82 |
| Paired   | any      | 317,842 |    0 |  15,977 |      733 |         310,902 |        1,079 |      303,780 |
| Paired   | majority |     180 |    0 |      36 |       95 |             179 |          118 |           46 |
| Paired   | whole    |     208 |    0 |      61 |       72 |             207 |          117 |           72 |

## Time of the later revision

| Corpus   | Period  |    Rows | Offers | Local match | Old local match | Full gains | Full losses |
| -------- | ------- | ------: | -----: | ----------: | --------------: | ---------: | ----------: |
| Openings | early   |   4,686 |      2 |           0 |               2 |          0 |           2 |
| Openings | interim |     670 |      1 |           0 |               1 |          0 |           1 |
| Openings | late    |  57,225 |    172 |          96 |              40 |         28 |          24 |
| Paired   | early   |   6,808 |      1 |           0 |               1 |          0 |           1 |
| Paired   | interim |   1,688 |      0 |           0 |               0 |          0 |           0 |
| Paired   | late    | 310,325 |    179 |         100 |              43 |         45 |          30 |

## Concentration by page, exchange and wording

| Corpus   | Check              | Offers | Local match | Old local match | Full gains | Full losses |
| -------- | ------------------ | -----: | ----------: | --------------: | ---------: | ----------: |
| Openings | First per page     |    175 |          96 |              43 |         28 |          27 |
| Openings | First per exchange |     92 |          50 |              24 |         14 |          14 |
| Openings | First per template |     59 |          36 |              10 |          8 |           4 |
| Openings | Drop top template  |    139 |          77 |              33 |         19 |          22 |
| Openings | Drop top five      |     85 |          52 |              15 |         12 |          10 |
| Openings | Drop career words  |     84 |          40 |              26 |          9 |          17 |
| Paired   | First per page     |    177 |          99 |              42 |         44 |          29 |
| Paired   | First per exchange |     85 |          41 |              29 |         21 |          22 |
| Paired   | First per template |     51 |          26 |              12 |         13 |           8 |
| Paired   | Drop top template  |    131 |          76 |              33 |         29 |          23 |
| Paired   | Drop top five      |     73 |          39 |              17 |         18 |          11 |
| Paired   | Drop career words  |     98 |          54 |              28 |         18 |          21 |
| Paired   | Later paragraphs   |     71 |          40 |              19 |         12 |          14 |

## Which movers were previously observed

| Corpus   | Policy   | Exposure |  Offers | Local match | Old local match | Full gains | Full losses |
| -------- | -------- | -------- | ------: | ----------: | --------------: | ---------: | ----------: |
| Openings | majority | seen     |     155 |          90 |              33 |         26 |          20 |
| Openings | majority | both     |       7 |           0 |               6 |          0 |           6 |
| Openings | majority | one      |      12 |           6 |               4 |          2 |           1 |
| Openings | majority | neither  |       1 |           0 |               0 |          0 |           0 |
| Openings | any      | seen     |  19,740 |         358 |          16,927 |        108 |      10,159 |
| Openings | any      | both     |   4,399 |           4 |           3,681 |          1 |       2,059 |
| Openings | any      | one      |  21,412 |          23 |          18,424 |          5 |      11,075 |
| Openings | any      | neither  |  14,497 |          12 |          12,358 |          7 |       6,963 |
| Paired   | majority | seen     |     165 |          95 |              37 |         43 |          25 |
| Paired   | majority | both     |       6 |           2 |               4 |          1 |           4 |
| Paired   | majority | one      |       9 |           3 |               3 |          1 |           2 |
| Paired   | any      | seen     |  71,131 |         778 |          66,388 |        326 |      46,672 |
| Paired   | any      | both     |  51,083 |           6 |          48,825 |          2 |      36,218 |
| Paired   | any      | one      | 126,557 |          45 |         120,420 |         21 |      88,449 |
| Paired   | any      | neither  |  69,071 |           9 |          65,394 |          5 |      49,030 |

## Checking both complete training snapshots

| Corpus   | Policy   | Condition                                  |  Offers | Local match | Old local match | Full gains | Full losses |
| -------- | -------- | ------------------------------------------ | ------: | ----------: | --------------: | ---------: | ----------: |
| Openings | any      | Earlier pair                               |  19,740 |         358 |          16,927 |        108 |      10,159 |
| Openings | any      | Fresh pair                                 |  40,308 |          39 |          34,463 |         13 |      20,097 |
| Openings | any      | Both movers fresh                          |  14,497 |          12 |          12,358 |          7 |       6,963 |
| Openings | any      | New interior absent                        |  22,130 |          22 |          18,959 |         10 |      11,050 |
| Openings | any      | Both interiors absent                      |   3,887 |          19 |           3,143 |         10 |       1,854 |
| Openings | any      | Both windows absent                        |  59,387 |         393 |          50,818 |        120 |      29,996 |
| Openings | any      | Both windows and output with flanks absent |  50,925 |         150 |          43,507 |         39 |      25,756 |
| Openings | majority | Earlier pair                               |     155 |          90 |              33 |         26 |          20 |
| Openings | majority | Fresh pair                                 |      20 |           6 |              10 |          2 |           7 |
| Openings | majority | Both movers fresh                          |       1 |           0 |               0 |          0 |           0 |
| Openings | majority | New interior absent                        |      12 |           4 |               6 |          1 |           4 |
| Openings | majority | Both interiors absent                      |       4 |           2 |               1 |          1 |           1 |
| Openings | majority | Both windows absent                        |     174 |          95 |              43 |         28 |          27 |
| Openings | majority | Both windows and output with flanks absent |      40 |          14 |              19 |          6 |          13 |
| Paired   | any      | Earlier pair                               |  71,131 |         778 |          66,388 |        326 |      46,672 |
| Paired   | any      | Fresh pair                                 | 246,711 |          60 |         234,639 |         28 |     173,697 |
| Paired   | any      | Both movers fresh                          |  69,071 |           9 |          65,394 |          5 |      49,030 |
| Paired   | any      | New interior absent                        |  91,565 |          14 |          86,453 |          7 |      64,106 |
| Paired   | any      | Both interiors absent                      |  30,797 |          14 |          28,827 |          7 |      21,752 |
| Paired   | any      | Both windows absent                        | 308,196 |         810 |         291,776 |        339 |     213,029 |
| Paired   | any      | Both windows and output with flanks absent | 288,791 |         420 |         273,574 |        163 |     200,293 |
| Paired   | majority | Earlier pair                               |     165 |          95 |              37 |         43 |          25 |
| Paired   | majority | Fresh pair                                 |      15 |           5 |               7 |          2 |           6 |
| Paired   | majority | Both movers fresh                          |       0 |           0 |               0 |          0 |           0 |
| Paired   | majority | New interior absent                        |       6 |           2 |               2 |          1 |           2 |
| Paired   | majority | Both interiors absent                      |       3 |           2 |               0 |          1 |           0 |
| Paired   | majority | Both windows absent                        |     175 |          96 |              43 |         43 |          31 |
| Paired   | majority | Both windows and output with flanks absent |      43 |          12 |              22 |          8 |          17 |

## Choosing a predecessor from ordinary positions

| Subset                |   Uses | Common | Direct | Mirror | Farther | Initial |  Front |    End | Combined |
| --------------------- | -----: | -----: | -----: | -----: | ------: | ------: | -----: | -----: | -------: |
| all                   | 80,556 | 64,446 | 80,289 | 63,688 |  60,561 |  79,501 | 80,168 | 64,207 |   80,352 |
| first_all             |  9,513 |  7,609 |  9,398 |  7,494 |   7,351 |   9,339 |  9,421 |  7,557 |    9,460 |
| first_no_direct       |    370 |    294 |    294 |    294 |     288 |     352 |    355 |    295 |      355 |
| first_no_article      |     17 |     14 |     14 |     14 |      14 |      17 |     17 |     15 |       17 |
| first_no_either       |     17 |     14 |     14 |     14 |      14 |      17 |     17 |     15 |       17 |
| first_initial_differs |    126 |     71 |    110 |     70 |      74 |      22 |    104 |     70 |      112 |

## Choosing the predecessor after movement

| Group      | Offers | Stayed | Unique order | Movement | Exact pair | Combined | Full gains | Copy |
| ---------- | -----: | -----: | -----------: | -------: | ---------: | -------: | ---------: | ---: |
| all        |    978 |    628 |           76 |       52 |         75 |       76 |         38 |  398 |
| new_pair   |    268 |    206 |            1 |        0 |          0 |        1 |          0 |  122 |
| new_Y      |    234 |    178 |            1 |        0 |          0 |        1 |          0 |  104 |
| first      |    314 |    244 |           14 |        3 |         13 |       14 |          4 |  147 |
| first_page |    978 |    628 |           76 |       52 |         75 |       76 |         38 |  398 |
| multiple   |     69 |     43 |           12 |        8 |         12 |       12 |          4 |   27 |
| changed    |    580 |    230 |           76 |       52 |         75 |       76 |         38 |    0 |

## Extent of a link and extent of a move

| Width rule    | Links | Distinct | Outside three | Wins and losses vs capitals | Movements | Full passages |
| ------------- | ----: | -------: | ------------: | --------------------------: | --------: | ------------: |
| one           |   243 |      128 |           212 |                    12 / 108 |        72 |            36 |
| learned       |   259 |      135 |           228 |                     13 / 93 |        76 |            38 |
| capitals      |   339 |      198 |           307 |                       0 / 0 |        76 |            38 |
| either        |   268 |      141 |           235 |                     20 / 91 |        74 |            37 |
| relative      |   293 |      155 |           249 |                     38 / 84 |        38 |            14 |
| other         |   245 |      130 |           214 |                    14 / 108 |        73 |            36 |
| cap_relative  |   336 |      196 |           291 |                     22 / 25 |        38 |            14 |
| opening       |   344 |      217 |           317 |                     77 / 72 |        31 |            11 |
| framed        |   327 |      174 |           276 |                     56 / 68 |        41 |            16 |
| related       |   374 |      182 |           290 |                    109 / 74 |        41 |            16 |
| cap_framed    |   374 |      214 |           322 |                      36 / 1 |        43 |            18 |
| cap_related   |   410 |      216 |           325 |                     89 / 18 |        43 |            18 |
| next_pair     |   350 |      175 |           281 |                     68 / 57 |        69 |            33 |
| next_one      |   379 |      202 |           306 |                     72 / 32 |        72 |            36 |
| prior_pair    |   328 |      160 |           256 |                     59 / 70 |        73 |            37 |
| loose_pair    |   348 |      177 |           276 |                     68 / 59 |        55 |            26 |
| only_witness  |   347 |      165 |           266 |                     65 / 57 |        75 |            37 |
| relative_pair |   342 |      171 |           273 |                     68 / 65 |        68 |            32 |

## Linked positions and boundary errors

| Method        | Linked | Longer than one | First per page | Ambiguous | Short | Long | Cuts any link |
| ------------- | -----: | --------------: | -------------: | --------: | ----: | ---: | ------------: |
| learned       |    259 |              16 |            259 |        49 |   267 |    0 |           271 |
| capitals      |    339 |             108 |            339 |        84 |   163 |   24 |           174 |
| framed        |    327 |              86 |            326 |        92 |   197 |    2 |           201 |
| cap_framed    |    374 |             144 |            373 |       109 |   127 |   25 |           138 |
| related       |    374 |             150 |            373 |       142 |   131 |   21 |           135 |
| cap_related   |    410 |             197 |            409 |       159 |    72 |   44 |            83 |
| next_pair     |    350 |             124 |            349 |       120 |   151 |   25 |           157 |
| next_one      |    379 |             161 |            378 |       139 |   112 |   35 |           119 |
| prior_pair    |    328 |              90 |            327 |       105 |   185 |   13 |           189 |
| loose_pair    |    348 |             127 |            347 |       122 |   147 |   31 |           155 |
| only_witness  |    347 |             105 |            346 |       112 |   171 |    8 |           176 |
| relative_pair |    342 |             116 |            341 |       121 |   162 |   22 |           167 |

## Returning from the proposed expression to X

| Target | Method        | Matches | Changed learned | Wins and losses | Changed cap_related | Wins and losses |
| ------ | ------------- | ------: | --------------: | --------------: | ------------------: | --------------: |
| Linked | next_pair     |     350 |             140 |        109 / 18 |                 106 |         13 / 73 |
| Moved  | next_pair     |      69 |             200 |           0 / 7 |                 189 |          26 / 0 |
| Linked | next_one      |     379 |             191 |        146 / 26 |                  55 |          5 / 36 |
| Moved  | next_one      |      72 |             181 |           0 / 4 |                 208 |          29 / 0 |
| Linked | prior_pair    |     328 |              91 |          75 / 6 |                 155 |        25 / 107 |
| Moved  | prior_pair    |      73 |             102 |           0 / 3 |                 287 |          30 / 0 |
| Linked | loose_pair    |     348 |             153 |        112 / 23 |                  93 |          8 / 70 |
| Moved  | loose_pair    |      55 |             207 |          0 / 21 |                 182 |          12 / 0 |
| Linked | only_witness  |     347 |             104 |          90 / 2 |                 142 |         29 / 92 |
| Moved  | only_witness  |      75 |             107 |           0 / 1 |                 282 |          32 / 0 |
| Linked | relative_pair |     342 |             127 |        100 / 17 |                 119 |         14 / 82 |
| Moved  | relative_pair |      68 |             216 |           0 / 8 |                 173 |          25 / 0 |

## Swapping whole paragraphs

| Choice        | Offers | Swapped | Stayed | Both unchanged | Raw swap | Full order | Full text | Local wins and losses vs last |
| ------------- | -----: | ------: | -----: | -------------: | -------: | ---------: | --------: | ----------------------------: |
| first         | 42,035 |      36 | 41,816 |              3 |       10 |         33 |         1 |                       19 / 78 |
| last          | 42,035 |      95 | 41,757 |             24 |       21 |         87 |         7 |                         0 / 0 |
| location      | 42,035 |      36 | 41,816 |              3 |       10 |         33 |         1 |                       19 / 78 |
| site_location | 42,035 |      95 | 41,757 |             24 |       21 |         87 |         7 |                         0 / 0 |
| all           | 42,033 |      64 | 41,770 |             16 |       15 |         49 |         3 |                       24 / 55 |
| site          | 42,033 |     104 | 41,732 |             30 |       24 |         87 |         7 |                        18 / 9 |
| two           | 41,914 |      57 | 41,674 |             11 |       11 |         49 |         2 |                       24 / 62 |
| bare          | 42,033 |      49 | 41,794 |              8 |       13 |         38 |         2 |                       28 / 74 |
| count         | 42,033 |      40 | 41,812 |              5 |       12 |         35 |         2 |                       22 / 77 |
| majority      |      3 |       1 |      0 |              1 |        0 |          0 |         0 |                         1 / 0 |
| site_majority |      3 |       1 |      0 |              1 |        0 |          0 |         0 |                         1 / 0 |

## Document order and the text of the document

| Choice | Group          | Offered | Swapped | Stayed | Any reverse | Adjacent in old | Raw swap | Order gain and loss | Text gain and loss |
| ------ | -------------- | ------: | ------: | -----: | ----------: | --------------: | -------: | ------------------: | -----------------: |
| last   | offered        |  42,035 |      95 | 41,757 |         191 |          21,396 |       21 |         87 / 41,333 |         7 / 12,306 |
| last   | changed_order  |     702 |      95 |    424 |         191 |             288 |       21 |              87 / 0 |              7 / 0 |
| last   | contains_turn  |     250 |      95 |    121 |          96 |              97 |       21 |              87 / 0 |              7 / 0 |
| last   | several        |  33,273 |      78 | 33,012 |         174 |          17,041 |       16 |         70 / 32,588 |          6 / 7,956 |
| last   | early          |   1,350 |       0 |  1,350 |           0 |             736 |        0 |           0 / 1,350 |            0 / 976 |
| last   | interim        |     347 |       0 |    347 |           0 |             218 |        0 |             0 / 347 |            0 / 205 |
| last   | late           |  40,338 |      95 | 40,060 |         191 |          20,442 |       21 |         87 / 39,636 |         7 / 11,125 |
| site   | offered        |  42,033 |     104 | 41,732 |         196 |          19,712 |       24 |         87 / 41,331 |         7 / 12,305 |
| site   | first_boundary |  41,851 |     104 | 41,550 |         196 |          19,600 |       24 |         87 / 41,151 |         7 / 12,243 |
| site   | changed_order  |     702 |     104 |    401 |         196 |             241 |       24 |              87 / 0 |              7 / 0 |
| site   | contains_turn  |     250 |     104 |    100 |         107 |              83 |       24 |              87 / 0 |              7 / 0 |
| site   | several        |  33,273 |      87 | 32,989 |         179 |          15,358 |       19 |         70 / 32,588 |          6 / 7,956 |
| site   | early          |   1,349 |       0 |  1,349 |           0 |             719 |        0 |           0 / 1,349 |            0 / 975 |
| site   | interim        |     347 |       0 |    347 |           0 |             208 |        0 |             0 / 347 |            0 / 205 |
| site   | late           |  40,337 |     104 | 40,036 |         196 |          18,785 |       24 |         87 / 39,635 |         7 / 11,125 |
| all    | offered        |  42,033 |      64 | 41,770 |         121 |          16,816 |       15 |         49 / 41,331 |         3 / 12,305 |
| all    | first_boundary |  41,972 |      64 | 41,709 |         121 |          16,801 |       15 |         49 / 41,271 |         3 / 12,274 |
| all    | changed_order  |     702 |      64 |    439 |         121 |             264 |       15 |              49 / 0 |              3 / 0 |
| all    | contains_turn  |     250 |      64 |    127 |          65 |              87 |       15 |              49 / 0 |              3 / 0 |
| all    | several        |  33,273 |      47 | 33,027 |         104 |          12,462 |       10 |         32 / 32,588 |          2 / 7,956 |
| all    | early          |   1,349 |       0 |  1,349 |           0 |             662 |        0 |           0 / 1,349 |            0 / 975 |
| all    | interim        |     347 |       0 |    347 |           0 |             172 |        0 |             0 / 347 |            0 / 205 |
| all    | late           |  40,337 |      64 | 40,074 |         121 |          15,982 |       15 |         49 / 39,635 |         3 / 11,125 |
