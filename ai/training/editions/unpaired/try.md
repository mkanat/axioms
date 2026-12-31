# Give it a new passage

The [example command](example.py) uses exactly the writing program that issued
the forecasts. Give it one complete passage and, optionally, an opening in the
other wording. With no opening, or with an opening of six tokens, the program
writes through `[End]`. Otherwise it writes up to six more tokens or an earlier
End. Punctuation counts. It ignores case. All generated wording is the
experiment's own.

## Use the existing collections

After [preparing the pilot](reproduce.md#run-the-pilot), try a passage of your
own. This one is invented.

```sh
python3 -m ai.training.editions.unpaired.example --direction bbe-ylt \
  'And the young man went down to the river with his father.' --trace
```

Give a second argument to supply the opening. No answer key or selection of
candidate passages is needed.

```sh
python3 -m ai.training.editions.unpaired.example --direction bbe-ylt \
  'And the young man went down to the river with his father.' \
  'And the young man'
```

Use `--stage first`, `--stage second` or `--stage third` to choose which
discovered training pairs to offer. The default is Second. Use `--trace` to
compare literal placement and a single exchange. For changed proposals with up
to six supporting positions, the trace independently recounts the votes. Each
parenthesized triple gives the row in the chosen training pairs file, the source
position and the target position, all zero-based. The writer can also copy,
including source words it never encountered in training.

## Try two new collections

From the repository root, with Python 3.12 or later and g++ supporting C++20,
try two UTF-8 files, each with one passage per line. Use ordinary prose. Remove
numbers or labels if they would identify the desired match. The order of the
passages in either file is immaterial. Keep the words in each passage in their
original order.

```sh
python3 -m ai.training.editions.unpaired.example \
  --collections earlier.txt later.txt \
  'I shall take the first train to the city.' --trace
```

The program folds case, separates punctuation, sorts each collection
independently and discovers pairs from scratch. It prints the number of pairs
found at each stage. It uses temporary files for this run. It has no way to
check that your two collections actually say the same things.

Use substantial collections with some shared material. A candidate pairing needs
two distinct uncommon origins in order on each side. No word can be uncommon
when both collections have fewer than 32 passages. To build new word links from
these pairs the program needs repeated examples. In practice many more than 32
passages help. Formatting numbers, duplicate boilerplate or coincidental phrases
can give very misleading evidence. See the test with
[little or no common material](parts/).
