# Learning which of two functions to use

We gave a program two functions and a target list built by choosing between
them. It had to discover the pattern of choices. The functions were the
[graph](../graph/) and [word-vector](../ordinal/) archives, including all their
corrections. We charged for both in full. This is a test of selection given two
candidate functions. It does not learn the candidates from the mixed list.

## Preparing the target

For each of the same 6,119 words, we made a hidden yes or no decision. Does the
word label in the original file of names have six or fewer characters? Use the
graph when the decisions match, the word-vector function otherwise. Then use the
graph for all 30,206 pairs mentioned in the original decisions. This last step
guarantees that all those decisions are preserved. The [program](mix.cpp)
checked all 34,691 answers on each of five inputs.

For the four other inputs we independently reversed a fraction of the choices
before restoring the 30,206 known pairs. We used one pseudorandom stream with
progressively larger thresholds. These are nested perturbations, not independent
repetitions. The fitter saw neither the labels nor the original decisions. We
knew the rule family.

## Recovering the choices

For 1,882,420 pairs the two functions give the same answer. There is no need to
record a choice. For the other 16,835,601 pairs, one bit per pair takes
2,104,451 bytes. A selection rule could be much cheaper.

Consider two words A and B. For any third word C where both choices are known,
we can get a vote on whether A and B have the same hidden label. If both AC and
BC use the graph, or if both use the word-vector function, vote that A and B
match. Otherwise vote that they differ.

1. Label each word according to whether it matches the first word. Use a
   majority vote from seven evenly spaced reference words. Count no vote if a
   choice is unknown. Break ties in favor of a match.
2. Reconsider one word at a time. Each informative pair involving it specifies
   which label agrees with the current label at the other end. Change the label
   if that would fix more pairs than it would spoil. Stop after ten passes or
   when none change.
3. Store one bit per word. For each pair on which the functions differ, store
   one more bit indicating whether we must reverse the inferred choice. Try
   Zstandard level 6 and literal storage for that bit stream. We need no rank
   values in the corrections because the other function always supplies the
   right one here.

The two functions together require 1,523,308 bytes. With no added noise, 765
bytes described the labels and 18,025 bytes covered all 8,848 remaining
exceptions. The container has a 13-byte header including the two lengths. All
6,119 labels matched up to reversing the two names for the groups.

## Measured bytes

| Probability of reversal | Graph and corrections | Word vectors and corrections | Both with one choice per disagreement | Both with learned labels and exceptions |
| ----------------------: | --------------------: | ---------------------------: | ------------------------------------: | --------------------------------------: |
|                      0% |             6,036,609 |                    7,519,173 |                             2,830,190 |                           **1,542,111** |
|                    0.1% |             6,040,152 |                    7,522,703 |                             2,855,388 |                           **1,580,987** |
|                      1% |             6,067,052 |                    7,550,357 |                             3,042,717 |                           **1,808,784** |
|                     10% |             6,177,089 |                    7,661,894 |                             3,597,804 |                           **2,666,693** |
|                     50% |             6,225,877 |                    7,716,988 |                         **3,627,772** |                               3,628,537 |

The first two methods each pay only for their own function. They also store
every rank difference modulo 16, packed two per byte and compressed with
Zstandard level 6. The last two both use the same bit-stream coder.
[Results](results.csv) include all four byte counts and the number of
misclassified words, taking the better of the two label orientations.

At 10% noise, every word was still classified correctly. At 50%, the label
assignments were almost unrelated to the original ones. Neither bit stream
compressed. The extra 765 bytes of labels were all overhead. Choosing between
the two formats after encoding avoids this loss.

All results require sequential expansion. This implementation holds the two full
expansions and a dense array of pair choices in memory. It targets this specific
universe. We have no measurement of random lookup performance.

## Reproduction

Build the [graph archive](../graph/#reproduction) and
[word-vector archive](../ordinal/#reproduction) first. Retain the paths to
`0-15.bin` and `semantic.ms` as the shell variables `graph` and `vectors`. Run
the following from the repository root using the same dependencies and Zstandard
1.6.0.

```sh
d=ai/inference/experiments/functional/multiple/selector
bash "$d/run.sh" "$graph" "$vectors" > tmp/selector.csv
diff "$d/results.csv" tmp/selector.csv
```

The [script](run.sh) checks the expansions of both functions before fitting. The
program reuses an expansion only after checking every byte of the embedded
function against the original. It decodes all 20 candidates and reopens each
winner. For the first case the script also extracts the models from the winning
archive and runs both decoders again in a fresh directory, then compares all
output ranks to an independently generated target.
