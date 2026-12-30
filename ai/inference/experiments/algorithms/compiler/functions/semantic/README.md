# Completing the word data with word vectors

The [first experiment](../) used shortest paths to invent the missing ranks.
Here we use a language model and all 34,691 original decisions to generate a
second list for the same 6,119 words. **The shortest-path representation grew
from 37,588 bytes to 10,184,376 bytes.** On this list it costs more than storing
all 18,718,021 four-bit ranks directly.

## Agreement with human judgments

Take the question of whether a door is more like a gate or a desk. Neither pair
occurs in
[the word file](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv).
The first completion favors desk. The new one favors gate, which all 22
participants chose in the [Three Terms Task](https://osf.io/at8cs/). The new
method still makes mistakes. It favors oil over mine for coal, while 19 of 26
participants chose mine.

We [tested both completions](evaluate.py) on human judgments, keeping only
questions where **neither pair occurs in the word file**. We matched exact
labels, including spaces and capitalization. We excluded split votes and equal
ratings. Predicting a tie counted as a miss on either test.

| Test                         | Questions | Shortest paths |   Word vectors | Change in agreement, percentage points |
| ---------------------------- | --------: | -------------: | -------------: | -------------------------------------: |
| SimLex-999                   |       432 |    211 (48.8%) |    256 (59.3%) |                      +10.4 [3.3, 17.0] |
| Three Terms Task             |        63 |     42 (66.7%) |     54 (85.7%) |                      +19.0 [6.5, 31.7] |
| Withheld word file decisions |    34,691 | 25,262 (72.8%) | 28,282 (81.5%) |                        +8.7 [7.9, 9.5] |

- [SimLex-999](https://aclanthology.org/J15-4004/) by Hill, Reichart and
  Korhonen rates two words for similarity. We compared ratings for two pairs
  with a common subject and the same part of speech.
- The [Three Terms Task](https://www.nature.com/articles/s41597-023-02015-3) by
  Borghesani, Armoza, Hebart, Bellec and Brambati asks about association. We
  used the majority choice from the
  [aggregate data](https://osf.io/download/c32xj/)
  ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Only 63 questions
  qualified, across 54 subjects.
- For the word file we repeated the earlier five-fold test. Each fold excluded
  all decisions with the test subjects before creating the graph, adjusting the
  word vectors or fitting ranks. Those words could still appear as alternatives.
  Subjects were identical across methods. The file contains both curated and
  mechanically derived comparisons.

The intervals are 95% paired bootstrap intervals for the difference. We
resampled whole subjects 10,000 times per test. Questions can still share
alternatives across subjects. These samples cover a small, selected subset of
word relationships. We used neither external test to generate the answers. We do
not know whether the pretrained model encountered these examples.

**Ties are a weakness.** The vector method recovered only 370 of the 3,045
withheld ties, compared with 823 for the graph. On the 31,646 withheld strict
preferences, it matched 27,912 compared with 24,439. On the full synthetic
Universe, 13.4% of individual questions have a tie, down from 32.8% in the graph
completion. We have no estimate of the true proportion.

## Generating the integer list

1. [Encode](embed.py) each word or phrase with
   [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).
   Average the unmasked token vectors and normalize to unit length. Omit numeric
   sense suffixes from the input text but keep distinct Entity IDs.
2. For each strict preference, connect the subject to its preferred alternative.
   Add half the mean of each word's distinct neighbors' vectors to its own
   vector, using the original vectors throughout. Normalize again. This gives
   different senses some context from the word file.
3. Multiply each coordinate by 256, round and clip to the range from −127
   to 127. Use an integer dot product for each pair. The [generator](build.py)
   compares the score with 15 fixed cutoffs, from 0.09 to 0.67 scaled by $256^2$
   and rounded. Rank 1 is closest. The cutoffs and context weight were
   experimental choices.
4. For observed pairs, group distances that the supplied decisions tie. Connect
   groups by arrows from shorter to longer. Process groups in reverse
   topological order to leave space for every required successor. In forward
   order, round the group's mean predicted rank and bring it inside the
   remaining bounds. Store any changed pair as a correction.

This last step preserves all input decisions. The [checks](../check.py) also
replayed 37,429,923 adjacent comparisons sufficient to force every individual
answer. The resulting symmetric ranks admit a Euclidean drawing by the same
construction as in the first experiment. Keep these invented answers separate
from the actual evidence for inference.

## Cost of reproducing this list

| Representation                      |      Bytes |
| ----------------------------------- | ---------: |
| Four-bit list with header           |  9,359,021 |
| List compressed with XZ             |  6,887,556 |
| Shortest paths and corrections, XZ  | 10,184,376 |
| Integer vectors and corrections     |  2,379,202 |
| Integer vectors and corrections, XZ |  1,729,296 |

All sizes exclude code, labels and temporary storage. The graph was rebuilt from
the new list's 19,100 pairs of rank 1. Shortest paths needed 16,261,580
corrections, including 16,243,306 on the 18,687,815 previously unseen pairs.
Even assigning each path length its most frequent actual rank still required
15,635,542 corrections for this graph. These counts measure exact rank
reproduction. Other rank lists may give identical individual answers.

The [standalone reader](reader.py) stores 384 signed bytes per word, 15
thresholds and 5,886 corrections. It needs at most two dot products per
question. It runs without the original language model. We regenerated the
integer table from the saved function and checked every pair.

**The vector method has the same advantage the graph had in the first
experiment.** We used it to generate the unknown entries. To test sensitivity,
we also generated a target with the same vectors before integer rounding and
used the original decimal cutoffs. Both targets preserve every input answer, yet
730,766 ranks changed. Reproducing this second target with the integer vectors
would require 736,612 corrections. The 1.73 MB figure cannot predict storage for
a complete set of actual human judgments.

## Reproduction

From the axioms root, use Python 3.13 with NumPy 2.5.5. Supply local copies of
the
[SimLex file](https://github.com/rishibommasani/Contextual2Static/blob/master/SimLex-999.txt)
and the Three Terms aggregate CSV as the environment variables `SIMLEX` and
`THREE_TERMS`. The evaluation is optional.

```sh
out=tmp/semantic-ranks
pkg=ai.inference.experiments.algorithms.compiler.functions.semantic
words="$HOME/projects/space-ai/space/words.csv"
mkdir -p "$out/minilm"
base=https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41
curl -fsSL "$base/tokenizer.json" -o "$out/minilm/tokenizer.json"
curl -fsSL "$base/onnx/model.onnx" -o "$out/minilm/model.onnx"
uv pip install --python .venv/bin/python --target "$out/lib" --only-binary :all: --no-deps onnxruntime==1.22.1 tokenizers==0.22.1
export PYTHONPATH="$out/lib:." OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false
.venv/bin/python -m "$pkg.embed" "$out" "$words"
.venv/bin/python -m "$pkg.build" "$words" "$out"
.venv/bin/python -m "$pkg.evaluate" "$words" "$out" "$SIMLEX" "$THREE_TERMS"
python3 -m "$pkg.reader" "$out" door gate desk
```

The files `ranks.bin`, `orders.bin` and `words.txt` use the
[original formats](../#files-and-reproduction). The SHA-256 of the packed list
in this run is
`36cb5b20a3d375080c911ff57f1c8cabd5e50fc1fef42fddbddb812917cfe7e0`. After
decompression, `vectors.xz` begins with `SV01` and three little-endian 32-bit
unsigned integers giving word count, vector length and cutoff count. The signed
32-bit cutoffs precede the signed byte vectors in ID order. Each remaining
five-byte record stores an unsigned 32-bit key $an+b$ for $a<b$ followed by the
one-byte corrected rank.
