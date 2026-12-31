# Random sentences from 300,000 invented words

The minimum relative order was **two** for every uniform sample and **three**
for every inverse-rank sample. The [results](results.tsv) give each run.

| Sentences |              Tokens | Uniform minimum | Inverse-rank minimum |
| --------: | ------------------: | --------------: | -------------------: |
|    50,000 |   998,064–1,001,261 |               2 |                    3 |
|   300,000 | 5,991,649–6,014,469 |               2 |                    3 |

[Generation](run.py) assigns distinct six-letter spellings to 300,000 word IDs.
Each word is one Mass. Letters, punctuation and sentence boundaries do not enter
the counts. See [example sentences](examples.tsv).

For each of three seeds, sentence lengths are independent uniform draws from 1
through 39. Both conditions use identical lengths and matched random numbers for
token selection. Each word is drawn independently with replacement, either
uniformly or with probability proportional to the reciprocal of its rank. The
smaller sample is a prefix of the larger one for each seed. The larger uniform
samples used the entire vocabulary. The larger inverse-rank samples used 278,650
to 278,767 words.

## Why two suffice for the uniform samples

In all three large uniform samples, the usual procedure of starting with a word
that occurs once could not recover even one sentence. We used the following
[pair test](pairs.cpp) instead.

1. Find the largest separation with a positive pair count. Every pair at that
   separation gives the endpoints of a longest remaining sentence.
2. For an interior position, list the words seen at the required distance from
   the left endpoint. Intersect with those at the required distance from the
   right endpoint. A single survivor is forced.
3. Use every forced word as another constraint on the remaining positions.
   Repeat until the sentence is determined or no more positions are forced.
4. If every endpoint pair determines a sentence, each pair count gives its
   multiplicity. Subtract the entire longest length and continue. Single-word
   sentences follow from the remaining word counts.

For speed the program checks the steps in reverse, indexing all sentences up to
each length. This gives exactly the positive pair counts that would remain after
subtracting longer sentences. A stalled test is inconclusive. On all 465
unordered pairs of binary rows of lengths one through four, the test certified
251 unique collections and stalled on 200 unique and all 14 ambiguous
collections. Every generated sample contains a sentence with two different
words, so exchanging them rules out order one.

## Why the inverse-rank samples need three

In every sample the [four-row exchange](../shuffle/README.md) gave a different
collection with the same counts through two. The
[reconstruction procedure](../recover/README.md) resolved every sentence through
three, including the final count equations. These witnesses use sentences of
lengths one, two and three. The minimum describes the whole collection. It could
change if we excluded short sentences.

The results show how the minimum can change with word frequencies even when
there is no grammar in either condition. They do not give a universal law for
other vocabulary sizes, length distributions or sample sizes.

## Reproduce

From the repository root with Python 3.12 or later and a C++20 compiler, run

```sh
python3 -m ai.training.allpairs.invented.run 2>tmp/examples.tsv | diff - ai/training/allpairs/invented/results.tsv
diff tmp/examples.tsv ai/training/allpairs/invented/examples.tsv
```
