# Reconstructing a line from unordered letters

Give the system `ot ist no his adhns`. It receives the word positions and the
letters at each, including repetitions. It has to put **all** the letters in
order at once. Both Brown and Books give `to sit on his hands`, a sequence
absent from both training sets. The word positions let us decide which of `sit`
and `its` to use, even if we cannot yet tell `on` from `no`.

This applies [Similarity from Symbols](../../symbols.md) at two scales. A word
is a row of letter Masses with Start and End. The ordered row in turn forms one
Mass in a larger row. Letter Mobility can propose a spelling we never observed.
Word Mobility can settle ambiguity between observed spellings. We can test
recovery of the original without assuming that every other construction is
invalid.

## Reproduce

After [preparing the corpora](../corpus/), run from the repository root.

```bash
python3 -m doctest ai/training/letters/run.py
python3 -m ai.training.letters.run dev
python3 -m ai.training.letters.run test
python3 -m ai.training.letters.run show 'ddeefil eflsu . ot ist no his adhns . a dgo no a'
```

`show` sorts the letters in each input word before solving it. It accepts
space-separated tokens and prints tied constructions separated by `|`. The
experiments use all lines of the named split. Each corpus uses only its own
training text. We chose the rules on development data. Tables below use the
held-out test documents.

Case is folded. Word boundaries, the order of the bags and nonalphabetic tokens
(including punctuation, contractions and hyphenated forms) are given. For each
alphabetic bag we first look up **all** training spellings with exactly those
letters. A single candidate fixes that position. Multiple candidates call for
word Mobility. If none fit, we use letter Mobility. Both searches enumerate the
possibilities, so cost can grow rapidly with bag size or a long run of ambiguous
words.

## Can we construct a word we never saw?

For each distinct alphabetic training spelling put a Start before its first
letter and an End after its last. For each candidate ordering of an unknown bag
of at most seven letters, find the longest matching Collection at each boundary.
Each match must occur intact in one row. The two matches may come from different
rows.

The paper provides the idea of changing the origin, aligning Collections and
recording position counts. We add a decision rule. Maximize the sum of the two
lengths. This favors overlap when shorter parts can agree on some of the same
letters. For equal sums prefer more distinct supporting spellings at the less
supported boundary, then the other boundary. An unmatched side has zero support.
Longer bags without an observed spelling remain unanswered.

For example, `ddeefil` has 1,260 distinct orderings. Brown has no word with that
bag. It can align `fielde` from `fielder` at Start and `ielded` from `yielded`
at End. They agree in the five middle positions. This gives `fielded`, the
actual Brown answer. Books constructs `defiled` from the same letters, with
support from `defilement` and `undefiled`. Neither result establishes which
Meaning a writer intended. The same mechanism also creates nonwords. Brown takes
`eflsu` to `uself` instead of `fuels`. The two lengths sum to eight in either
case, and `uself` has stronger support on the weaker side.

### Test results for new spellings

Count one decision per distinct 4–7 letter spelling with no observed anagram.
Divide one point uniformly among all top candidates. Entries are total credits
out of the number of spellings. Chance gives equal weight to each distinct
permutation. The signed pair controls include the two boundaries and test every
adjacent position. The first maximizes the number of observed positions. The
second compares the counts of their witnesses, smallest first.

| Evidence                                       | Brown (729) | Books (197) |
| ---------------------------------------------- | ----------: | ----------: |
| Chance                                         |        5.75 |        1.48 |
| Signed pair presence                           |        5.96 |        2.02 |
| Signed pair counts                             |       68.00 |       15.00 |
| Longest Start match                            |      138.51 |       53.42 |
| Longest End match                              |       83.46 |       25.88 |
| Both lengths                                   |      240.17 |       82.35 |
| Both lengths, then supporting spellings        |  **261.00** |   **88.00** |
| Same rule with the training spellings reversed |        5.00 |        1.00 |

Adjacent position sets alone hardly narrow the search. Overlapping two
Collections recovers 35.80% and 44.67%. One shortcut is to copy part of a longer
word. Excluding targets contained anywhere in any alphabetic training token
leaves 154.5/572 (27.01%) on Brown and 38/132 (28.79%) on Books. Chance gives
2.89 and 0.73 credits on those same subsets.

The initial lookup can itself prevent recovery. Another 144 of Brown's 873
unseen 4–7 letter spellings and 30 of Books' 227 have an observed anagram.
Because we always use the known inventory if available, these all fail. Across
**all** unseen spellings in that length range the rule gets 261/873 (29.90%) and
88/227 (38.77%).

## Can word Mobility settle the remaining choices?

Enumerate all assignments within each consecutive run of ambiguous bags. For
every assignment record the training counts for each directed adjacency within
the run and to the anchors at its ends. These are counts for offset +1 in the
paper's matrix. Start and End can be anchors. An unseen bag has no observed word
contacts and contributes zero on both sides.

Our joint rule sorts the counts from smallest to largest and compares lists
lexicographically, larger winning. This prefers fewer missing observations, then
stronger evidence for the weakest contact. Ties use ascending lists of word
counts in the same way. The separate rule drops all contacts **between**
ambiguous positions. The reversed control uses contacts from reversed rows,
keeping Start and End fixed. All rules use the same letter fallback for unseen
bags.

In the opening example, Brown gives contacts of 63, 0, 196, 47 for
`to its on his hands`, and 17, 4, 196, 47 for `to sit on his hands`. The one
unwitnessed position defeats `its` despite its stronger evidence next to `to`.
This can go wrong. Brown gives `a god on a` over the original `a dog on a`
because it has one witness for `god on` and none for `dog on`.

### Test results for ambiguous bags and whole lines

Each tied assignment gets an equal share. Token credit sums the shares that
place the original word there. For exact lines we multiply the original
assignment shares across runs and independent spelling choices. A single
unanswered position means zero line credit. The line rows include every test
line containing at least one ambiguous bag. The token rows cover all ambiguous
positions, including 53 and 58 where the original is absent from the candidates.

| Corpus and unit   |  Count | Word counts alone | Separate |      Joint | Reversed |
| ----------------- | -----: | ----------------: | -------: | ---------: | -------: |
| Brown tokens      | 24,512 |            92.07% |   94.37% | **94.91%** |   88.18% |
| Books tokens      | 27,176 |            92.11% |   95.93% | **96.43%** |   89.07% |
| Brown exact lines |  5,311 |            47.90% |   53.52% | **54.71%** |   41.84% |
| Books exact lines |  4,871 |            53.23% |   62.71% | **63.81%** |   47.28% |

Remove the spelling fallback and abstain on unseen bags. Joint exact line credit
falls by 168 in Brown and 215 in Books.

Common words dominate token recovery. Restrict to places where the original is
observed but strictly less common than another candidate. Joint alignment
recovers 908/1,848 (49.13%) in Brown and 1,384/2,074 (66.73%) in Books, up from
761 and 1,261 for separate alignment. This is where one uncertain Mass helps
position another. Even a perfect reconstruction would only demonstrate recovery
under the supplied word boundaries and letter inventory. It would leave the
question of Meaning open.

## Follow-up experiment on longer Masses

The seven-letter limit comes from enumeration. The winning **set** can be
constructed directly. We tried this extension after the original experiment and
kept those whole-line results unchanged.

```bash
python3 -m ai.training.letters.join dev --verify
python3 -m ai.training.letters.join test --verify
python3 -m ai.training.letters.join show aaabceiinorrttuuz dfghhilloooopstt
```

`aaabceiinorrttuuz` admits 3,705,077,376,000 distinct orders. On Brown,
`bureaucrati` from `bureaucratic` agrees with `cratization` from
`democratization` at five positions. The only winning construction is the unseen
original, `bureaucratization`. Conversely the letters of `photofloodlights`
yield `photosfloodlight`. Neither target occurs inside any alphabetic Brown
training token.

### Why the direct construction is exact

Extend from Start and End separately, using only remaining letters and stopping
a branch when the aligned Collection has no witness. Pair the resulting prefixes
and suffixes, including the empty ones. Require exact agreement at overlapping
positions. Charge each letter position once against the bag. Any letters left
over can occupy the uncovered middle in any order. The `show` command puts such
letters in brackets.

Every ordering supplies a feasible pair of longest matches. Conversely every
completion of a winning pair has those exact longest matches. If it extended
either match, it would give a feasible pair with a larger sum. Thus winning
pairs describe disjoint sets of orderings, and their sizes add. For each pair
the count is the factorial of the middle length divided by the product of the
factorials of the middle letter multiplicities. This lets us compute exact tie
credit without expanding the permutations.

`--verify` compares the resulting winning sets with full enumeration for short
bags. They agreed on all 748 Brown and 215 Books distinct unseen test bags of up
to seven letters.

### Test results for longer spellings

Use the same spelling rule and tie credit as before for distinct spellings of at
least eight letters with no observed anagram. The first restriction excludes all
targets embedded in any alphabetic training token. The second additionally
requires that **every** compatible prefix or suffix leaves at least two
positions uncovered on its own.

| Test spellings               | Count | Start credit | End credit | Joint credit | Joint recovery |
| ---------------------------- | ----: | -----------: | ---------: | -----------: | -------------: |
| Brown                        | 1,195 |       237.74 |      71.67 |       616.17 |         51.56% |
| Brown outside training words | 1,128 |       184.14 |      55.32 |       550.17 |         48.77% |
| Brown with both restrictions |   584 |        33.02 |      25.92 |       253.33 |         43.38% |
| Books                        |   379 |        95.39 |      30.30 |       249.83 |         65.92% |
| Books outside training words |   343 |        67.72 |      20.77 |       215.83 |         62.93% |
| Books with both restrictions |   177 |        11.56 |      10.77 |       105.83 |         59.79% |

Reversing the training spellings gave zero credit on both corpora. These longer
bags were easier to recover than shorter ones despite their much larger numbers
of possible orders. They can contain long recurring Collections on both sides. A
spelling built almost entirely from familiar parts can still be new as a whole.
The subsets differ in word composition, so the experiment does not isolate
length as the cause.
