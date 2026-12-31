# Where the row ends changes the continuation

The 2023 Wikipedia lead for _Council of Paris_ (page 13464188) includes
`Paris , the capital of France . It`. Both `Paris` and `It` pass the upper-case
Mass test. Which fills the role in `The capital of France is`?

On 6,249,159 [opening paragraphs](../corpus/README.md), the
[fixed order search](README.md) learns **`X . Y`**. It takes the next sentence's
first word. For France it ties `It` and `The`. Cambodia gives `It`. With the 100
country prompts excluded from X during discovery, 914 other pairs witness that
order. Of those, 225 end in `The` and 213 in `It`. In rows without `capital`,
444 recur as `X . Y` and 74 as `Y is found in X`. The next pass can inherit an
unrelated alignment.

After seeing this failure we made an **exploratory change of component**. An
exact token `.`, `!` or `?` ends the row. Keep it and any final fragment. The
cross-boundary interval disappears. All 749 pairs witnessing
**`Y , the capital of X`** remain. The answers become `Paris` and `Phnom Penh`.
The [paper](../../symbols.md) permits Start and End positions. This punctuation
rule is ours. It also splits some abbreviations.

We fixed the rule before inspecting the 7,024,915 whole abstracts from 2026. The
training sets share **6,147,130 page IDs**. Of these, 1,321,372 have identical
tokenized text and another 1,020,820 have the earlier row as a strict token
prefix of the later one. The replay tests robustness on substantially
overlapping material.

## Exact answers

We use the same [100 country](probes.tsv) and [50 state](states.tsv) questions
throughout. The answers score the continuations. They do not enter the search.
Abstention earns zero and a correct answer among $k$ tied winners earns $1/k$.
Role multiplies transfer by evidence for Y near `capital`. Separate requires a
supporting row without X. Fallback tries direct order, discovered order, then
transfer. Transfer attempts 97 countries and all 50 states. Decimals round to
two places.

| Panel and row                 | Discovered | Co-presence | Reverse | Transfer | Role | Separate | Fallback |
| ----------------------------- | ---------: | ----------: | ------: | -------: | ---: | -------: | -------: |
| 100 countries, WikiText       |        17⅓ |           9 |       7 |       32 |   59 |       34 |      41⅓ |
| 100 countries, 2023 paragraph |          ⅓ |          21 |      65 |       16 |   28 |       21 |       3⅓ |
| 100 countries, 2023 at End    |        89½ |          39 |      54 |       63 |   74 |       71 |       92 |
| 100 countries, 2026 abstract  |       2.12 |          17 |      62 |       22 |   35 |       37 |     6.12 |
| 100 countries, 2026 at End    |         91 |          39 |      55 |       67 |   72 |       73 |       93 |
| 50 states, WikiText           |          3 |           9 |       6 |       12 |   23 |        5 |       15 |
| 50 states, 2023 paragraph     |          ½ |          16 |      12 |       10 |   20 |        4 |       4½ |
| 50 states, 2023 at End        |         16 |          16 |      15 |       17 |   38 |       34 |       25 |
| 50 states, 2026 abstract      |         1½ |          15 |      11 |       14 |   30 |        7 |       9½ |
| 50 states, 2026 at End        |         20 |          16 |      15 |       16 |   36 |       37 |       28 |

The 93 country hits in 2026 came from **4 direct, 87 discovered and only 2
transfer** answers. All 92 earlier hits remained. India changed from `Delhi` to
`New Delhi`. Fallback recovered 15 of 21 space-containing answers, transfer
alone 9.

Among the 97 subjects that form one Collection, both orders abstained on three.
The template inserts X verbatim. In 2026 the text puts an extra `the` between
`the capital of` and `Dominican Republic` 11 times, `Philippines` 25 times and
`United States` 52 times. That intervening Mass blocks the match. Transfer
supplied `Santo Domingo`, `Manila` and `Canada`, respectively. The comma in
`Washington, DC` prevents the capitalized-word rule from recovering that exact
label.

Among segments without `capital`, 6,063 name `Dominican Republic`, 1,670 name
`Santo Domingo` and 662 name both. Of 1,163 other pairs discovered in 2026, 667
also occur as `Y , X`. Across 13 matching intervals the witness counts sum to
1,259. The winning [transfer score](README.md) is
$1259 \cdot 662 / (6063+1670)^2$.

For states, the discovered order answered 21 prompts and got 20. `Georgia` gave
`Tbilisi`, while transfer gave `Atlanta`.

## Which pass needs the boundary?

We then changed one pass at a time. Discovery aligns on the prompt. Transfer
realigns on the pairs from discovery. Splitting the second pass also changes
co-presence, exposure counts and how much text is excluded around the cue. A
whole row is a paragraph in 2023 and an abstract in 2026.

| Year | Discovery | Transfer | Country transfer / 100 | Country role / 100 | State separate / 50 |
| ---- | --------- | -------- | ---------------------: | -----------------: | ------------------: |
| 2023 | Whole     | Whole    |                     16 |                 28 |                   4 |
| 2023 | End       | Whole    |                     73 |                 79 |                  10 |
| 2023 | Whole     | End      |                     50 |                 73 |                  33 |
| 2023 | End       | End      |                     63 |                 74 |                  34 |
| 2026 | Whole     | Whole    |                     22 |                 35 |                   7 |
| 2026 | End       | Whole    |                     75 |                 77 |                   9 |
| 2026 | Whole     | End      |                     58 |                 76 |                  37 |
| 2026 | End       | End      |                     67 |                 72 |                  37 |

Using End for discovery and whole rows for transfer kept every country transfer
hit from splitting both passes. It gained ten in 2023 and eight in 2026. For
example, Colombia's answer changed from `Ecuador` to `Bogotá` in 2026. Even the
poor order gave 73 and 76 country hits with a split second pass and role
evidence. Co-presence with role evidence alone gave 67 and 60.

**Separate rows can share an article.** In each snapshot, 48 state labels occur
within five positions of `capital` in a segment without X. Only 20 do so in an
article row without X. After splitting both passes, 21 of the 34 state hits
under the separate rule in 2023 and 25 of 37 in 2026 depended entirely on
positions in articles naming X elsewhere. For countries those figures were 3 of
71 and 3 of 73. This audit used the answers after scoring.

## Why adding more text can change the order

Using the first three bits of a fixed page-ID hash, split each snapshot into
eight groups. For countries, **all eight groups** in each snapshot learn the
city-first order from whole rows. Merge adjacent groups into quarters. It wins
four of four in 2023 and three of four in 2026, then neither half in either
snapshot. Every other winner was `X . Y`.

| Country discovery on 2026 abstracts                         | City first | `X . Y` |
| ----------------------------------------------------------- | ---------: | ------: |
| Occurrences outside the 100 subjects in X                   |      3,188 |   2,079 |
| Distinct pairs counted separately in each eighth and summed |      2,078 |   1,794 |
| Distinct pairs after combining the eighths                  |      1,163 |   1,535 |

City-country pairs repeat more across groups. On union a repeated pair counts
once. Each different beginning of the next sentence can supply another pair. For
states only three of eight 2026 groups chose city first.

We also compared 877,785 later pages absent from earlier training (69,696,320
tokens) with as many shared IDs chosen by smallest hash (75,254,724 tokens).
Both use 2026 text in source order. Both already learn city first on whole rows,
earning 84 and 81½ country fallback hits. Splitting lowers these to 83 and 77½.
The groups have equal page counts, but 48 titles match a country X in the first
group and only nine in the second.

## Do articles named for the places decide the answers?

Remove any article whose entire tokenized title equals an X or **any**
capitalized Collection co-occurring with an X. Repeat discovery and all counts.
Each snapshot's list uses whole leads and both panels' visible subjects, with no
answers. This broad filter removes unrelated articles too and can leave aliases
or longer titles.

| After splitting at End | Articles removed | Country fallback / 100 | Country transfer / 100 | State fallback / 50 |
| ---------------------- | ---------------: | ---------------------: | ---------------------: | ------------------: |
| 2023                   |        1,222,677 |                92 → 92 |                63 → 64 |             25 → 23 |
| 2026                   |        1,891,829 |                93 → 93 |                67 → 65 |             28 → 24 |

In each snapshot the same countries succeeded and only two of 97 fallback
predictions changed. Rwanda lost its discovered-order answer in 2026. Transfer
still supplied `Kigali`. On whole rows each filtered snapshot still selected
`X . Y`, earning 4½ and 7¾ country fallback hits. On the equal-size subsets,
whole-row country fallback after title removal earned 79 and 78½.

## Changing the prompt

For a matched comparison, exclude rows containing either `capital` or `largest`
during transfer. In both snapshots `The largest city in X is` discovers
`Y is the largest city in X`. On whole rows it earns **74** of 100 country
capital labels each time. The capital prompt earns **16** in 2023 and **21**
in 2026. Both prompts are scored on capital labels. We have no largest-city
labels.

After splitting at End, transfer gives almost the same answer to both questions.
Changing the origin to the cue makes a larger difference.

| After splitting                | Capital prompt | Largest-city prompt | Identical on joint attempts |
| ------------------------------ | -------------: | ------------------: | --------------------------: |
| 2023 countries / 100, transfer |             63 |                  67 |                     89 / 97 |
| 2026 countries / 100, transfer |             67 |                  67 |                     93 / 97 |
| 2023 countries / 100, role     |             74 |                  35 |                     39 / 97 |
| 2026 countries / 100, role     |             71 |                  54 |                     52 / 97 |
| 2023 states / 50, transfer     |             17 |                  16 |                     49 / 50 |
| 2026 states / 50, transfer     |             16 |                  17 |                     49 / 50 |
| 2023 states / 50, role         |             38 |                  11 |                     14 / 50 |
| 2026 states / 50, role         |             36 |                  13 |                     20 / 50 |

For Turkey, both snapshots give `Istanbul` under either plain transfer. With
role evidence both give `Ankara` for the capital prefix and `Istanbul` for the
other. Some places could answer both questions correctly. This tests sensitivity
to the requested Meaning.

## Reproduce

Prepare the [training data](../corpus/README.md) first. Run from the repository
root. Each replay evaluates countries, then states. Add `--details` to see each
prediction. The program shares counts and uses temporary files in
`tmp/symbols/facts/` to score one subject at a time. The 2026 replay with
`--ends --audit` took about 8½ minutes on one core and peaked at 1 GiB of memory
here.

```sh
python3 -m ai.training.facts.encyclopedia
python3 -m ai.training.facts.encyclopedia --ends --audit
python3 -m ai.training.facts.encyclopedia --ends discovery
python3 -m ai.training.facts.encyclopedia --ends transfer
python3 -m ai.training.facts.encyclopedia --ends --drop-titles
python3 -m ai.training.facts.encyclopedia --contrast
python3 -m ai.training.facts.encyclopedia --ends --contrast
python3 -m ai.training.facts.orders
python3 -m ai.training.facts.overlap
python3 -m ai.training.facts.overlap --samples
python3 -m unittest discover -s ai/training/facts
```

Add `--source tmp/symbols/structured/train.txt` for 2026. Add
`--trace "Dominican Republic"` to see counts for that transfer winner. The
samples use `--source tmp/symbols/facts/absent.txt` and
`--source tmp/symbols/facts/shared.txt`. The hash is SHA-256 of the ASCII string
`facts/` followed by the decimal page ID.
