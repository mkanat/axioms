# Which regularities in language-model weights save space?

A simple sign predictor worked especially well on the output matrices of
[EleutherAI's Pythia models](https://huggingface.co/EleutherAI/pythia-70m). We
checked whether that observation survived new checkpoints, where it came from
and what happens to the model's behavior if we trust the predictions without
checking them.

## Predicting the signs

The output matrix has one row per vocabulary token. For each column, take the
majority sign among the first 1,024 rows, breaking ties toward positive. Use
that one bit to predict the sign in all remaining rows. The first column of
results below measures this test. We kept the original vocabulary order for this
split.

The second test measures the size of the **complete** matrix. Both versions
store all bits. We compare the same encoder with sign prediction disabled and
enabled. The enabled version fits a fresh mask within each block, so it can
adapt even when a prediction from the first rows generalizes poorly.

| Output matrix                                                                     | Signs correct on later rows | Without predictor, bytes | With predictor, bytes | ZipNN, bytes |
| --------------------------------------------------------------------------------- | --------------------------: | -----------------------: | --------------------: | -----------: |
| Pythia-70M, step 0                                                                |                      50.00% |               43,517,440 |            43,517,440 |   43,744,108 |
| Pythia-70M, step 1,000                                                            |                      45.98% |               43,517,404 |            43,257,974 |   43,808,276 |
| Pythia-70M, step 143,000                                                          |                      97.97% |               38,904,573 |            36,008,854 |   40,783,042 |
| Pythia-70M, FP16                                                                  |                      97.97% |               38,903,429 |            36,004,359 |   38,972,996 |
| Pythia-160M                                                                       |                      98.13% |               58,652,627 |            54,327,151 |   58,789,651 |
| Pythia-410M                                                                       |                      46.66% |               87,135,616 |            86,853,741 |   87,096,129 |
| [Pythia-70M deduplicated](https://huggingface.co/EleutherAI/pythia-70m-deduped)   |                      99.21% |               36,971,181 |            34,033,590 |   37,180,011 |
| [Pythia-160M deduplicated](https://huggingface.co/EleutherAI/pythia-160m-deduped) |                      98.20% |               58,127,193 |            53,856,210 |   58,339,062 |
| [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M), tied           |                      63.85% |               37,859,552 |            37,571,576 |   37,850,188 |
| [GPT-2](https://huggingface.co/openai-community/gpt2), tied                       |                      59.24% |              128,437,760 |           128,299,056 |  128,434,673 |

After developing the predictor, we picked the two deduplicated checkpoints to
test a prediction of over 90% accuracy and smaller output matrices than
[ZipNN](https://arxiv.org/abs/2411.05239). Both passed. They share the model
family and sizes used to develop the idea. The 410M result is a warning against
generalizing the pattern even within this family.

The [full results](signs.csv) include the separate input embeddings. On the four
trained 70M and 160M variants these scored only 49–50%. We also shuffled the
scalar bit patterns of each tensor three ways. On the original FP16 Pythia-70M
output matrix, the predictor saved these amounts relative to encoding **the same
data** without it.

| Transformation                                 | Bytes saved |
| ---------------------------------------------- | ----------: |
| Original order                                 |   2,899,070 |
| Permute entries independently down each column |   2,902,095 |
| Permute entries independently across each row  |           0 |
| Permute all entries in the matrix              |           0 |

This locates the advantage in column structure. It survives destroying which
values belong to the same token.

### Why a predictable sign can still matter

Write the row for token $i$ as $w_i=\mu+r_i$, where $\mu$ is the column mean
vector. For a hidden state $h$, every output logit contains the same additive
term $\mu^T h$. Softmax cancels that term in exact arithmetic. On Pythia-70M,
$n\|\mu\|^2/\sum_i\|w_i\|^2$ is 91.69%, with $n$ the number of token rows. After
subtracting the means in binary64, the average per-column majority falls from
98.02% to 51.34%. This explains why the sign pattern can be so strong without
telling us much about which token wins.

We tried two changes to the actual Pythia-70M output head. We replayed it on the
model's original hidden states after checking the unmodified replay against
every full-model logit bit. Each experiment starts from the original weights.
Neither change is used in the archive.

| Change                   | CPU dtype | Changed greedy choices out of 1,024 | Strict reversals | Mean total variation |
| ------------------------ | --------- | ----------------------------------: | ---------------: | -------------------: |
| Discard sign corrections | FP16      |                                 974 |              967 |              0.91129 |
| Discard sign corrections | FP32      |                                 989 |              989 |              0.91056 |
| Center each column       | FP16      |                                 190 |                0 |              0.09870 |
| Center each column       | FP32      |                                   0 |                0 |             0.000041 |

Discarding corrections keeps all magnitude bits and overwrites only 507,984 of
the 25,755,648 signs. This dropped the number of correct next-token predictions
from 355 to 32 out of 1,008 in FP16 and from 354 to 26 in FP32. Centering
subtracts the mean in binary64 and casts the residual to the execution dtype.
The first operation can destroy important information in a small minority of
signs. The second preserves exact-real softmax probabilities, yet rounding can
introduce or resolve ties. A strict reversal requires each model to prefer its
own selected token strictly over the other's. Total variation is half the sum of
absolute differences in binary64 softmax probabilities, averaged over positions.
See [all five checkpoints](ablate.csv) and the [experiment](ablate.py).

Across the four 70M and 160M models, discarding 2,104,321 corrections changed
just 1.63% of output weights. It reversed 2,504 of 4,096 FP32 decisions, all
strictly. Next-token accuracy fell from 1,503 to 874 correct out of 4,032. These
numbers describe repeated evaluation of the same text on different networks.

Centering the output weights is an established transformation. See
[TransformerLens's weight processing](https://transformerlensorg.github.io/TransformerLens/generated/code/transformer_lens.weight_processing.html)
and a
[related study of precision effects in Pythia](https://cintu07.github.io/posts/kerneltrace-bf16/).
The connection we tested here is between a column's predictable sign, its
storage cost and the consequences of discarding the exceptions.

## How much smaller is a model?

Each [storage result](weights.csv) includes direct byte comparison of the
restored file against the original. The file columns below include all tensors,
the original header and every byte of framing. MB means one million bytes.

| Model                         | File MB | Zstandard MB | AXWT MB | Matrix bits per value | Matrix savings vs ZipNN |
| ----------------------------- | ------: | -----------: | ------: | --------------------: | ----------------------: |
| SmolLM2-135M BF16             |  269.06 |       210.46 |  179.04 |                 10.65 |                   0.18% |
| GPT-2 FP32                    |  548.11 |       461.92 |  414.53 |                 26.65 |                   0.04% |
| Pythia-70M FP16               |  166.03 |       126.07 |  111.75 |                 12.69 |                   2.70% |
| Pythia-160M FP16              |  375.00 |       293.79 |  263.95 |                 13.01 |                   1.87% |
| Pythia-410M FP16              |  911.37 |       745.66 |  685.32 |                 13.53 |                   0.13% |
| Pythia-70M deduplicated FP16  |  166.03 |       124.55 |  109.77 |                 12.46 |                   2.91% |
| Pythia-160M deduplicated FP16 |  375.00 |       293.41 |  263.49 |                 12.98 |                   1.88% |

For the last two columns we count only two-dimensional floating-point matrices.
This excludes legacy attention masks, normalization vectors, biases and
file-level framing. [ZipNN](zipnn.csv) uses its default lossless PyTorch method
separately on each matrix, with one thread, including its tensor header. AXWT
counts all block records, templates and payloads for those same matrices. We
checked every ZipNN round trip as bytes. This is a size comparison. It doesn't
establish a speed advantage.

Two effects can look like weight redundancy.

- GPT-2 and the FP16 Pythia files contain repeated masks. Pythia-70M saves
  32.70% of its file size and 20.69% of its matrix bytes.
- In the three Pythia-70M training snapshots every one of the 70,426,624 FP32
  values survives FP32 to FP16 to FP32 bit for bit. The step-143,000 checkpoint
  goes from 281.72 MB to 111.72 MB. Much of that saving is already possible at
  initialization, when the file packs to 118.93 MB.

The [encoder](../codec.py) tests exact narrowing block by block. It can group
exponent bits into one byte, compress the byte planes separately and leave
incompressible planes literal. This follows the same broad observation about
exponent distributions used in [ZipNN](https://arxiv.org/abs/2411.05239) and
[DFloat11](https://arxiv.org/abs/2504.11651). We also test predicting the high
bit by column. Each eligible block uses complete periods of the matrix width
starting at the block boundary. A partial final period reuses the same mask. The
stored bit is the exclusive-or of the prediction and the true sign. We try
storing that bit with the exponent or the fraction and count the mask and header
before accepting a saving.

### Does the archive size measure what was learned?

On SmolLM2, shuffling all scalars independently within each matrix increased
matrix storage by just 0.21%. Correct next-token choices fell from 443 of 1,008
to zero. On Pythia-70M, storage rose by 2.81% and the count fell from 354 to
zero. The shuffle preserves every matrix's exact distribution of values. It
destroys associations that matter for language prediction.

We used FP32 for both sides of this [diagnostic](quality.csv), even when the
checkpoint was stored at lower precision. The [script](quality.py) replaces each
matrix with the same shuffle used by [the storage control](weights.py),
preserving shared input and output weights. Only matrices change. The shuffled
size sums the encoded blocks including framing without looking for duplicate
blocks. The original matrices here have no reused blocks. This is a controlled
test on one text, with different tokenizers across model families. It is not a
language benchmark.

## Running directly from the archive

The [streaming test](inference.py) compares complete logits in separate CPU
processes. We used the first 1,024 tokens of
[Inference from Similarity](../../../inference.md), split into 16 independent
64-token contexts in batches of four. The language diagnostic scores all 63
within-context next-token targets. The streaming test compares all 64 positions
and two more greedy steps using the KV cache. It rejects nonfinite logits and
compares each tensor byte for byte with the dense reference. Every parameter
must be back on the meta device after inference.

All 529,944,096 logit values matched across the ten files. The smaller number of
distinct training runs matters when interpreting this count. The last FP32
Pythia-70M snapshot and the main FP16 file have the same learned values. This
test covers these prompts, execution shapes and software versions. **Unpacking
the archive** provides the input-independent guarantee of an identical
checkpoint.

| Model       | Dense peak MiB | Streamed peak MiB | Dense decode ms | Streamed decode ms |
| ----------- | -------------: | ----------------: | --------------: | -----------------: |
| SmolLM2     |            708 |               467 |           14.34 |             536.24 |
| GPT-2       |          1,073 |               623 |           19.99 |             655.17 |
| Pythia-70M  |            533 |               442 |            4.83 |             173.02 |
| Pythia-160M |            697 |               475 |           11.85 |             456.56 |
| Pythia-410M |          1,161 |               520 |           31.17 |           1,252.85 |

[Full results](inference.csv) give Linux peak RSS for the process, including
framework overhead, model, caches and logit checks. File-backed pages can be
reclaimed by the OS. These measurements do not isolate weight memory or include
the entire system page cache. Timings are the median of six cached one-token
forward calls, four sequences per call, after excluding the first batch. They
exclude startup, verification and logit comparison. The archive reader
decompresses the needed embedding blocks and each dense operation's weights
again on every call. We used four PyTorch CPU threads on a Ryzen 9 9950X. Timing
and memory measurements vary with system load.

## Reproduce the measurements

Use Bash from the repository root. The full run fetches about 3.7 GB of public
checkpoints and creates about 2.4 GB of archives, plus temporary storage. The
[manifest](models.json) pins repository revisions and SHA-256 digests for the
weights, configurations and tokenizers. [Fetching](fetch.py) requires `curl`. It
checks any existing copy and refuses mismatches. None of the models or test
logits are included here.

We used Python 3.13.15, PyTorch 2.16.0+cpu, NumPy 2.5.5, tokenizers 0.22.2,
Transformers 4.57.3 and Safetensors 0.7.0. The whole-file baseline uses the
Zstandard 1.6.0 command line at level 3 in single-threaded mode. Omit `--zstd`
to skip that baseline.

```bash
root=tmp/compression-weights
models=("$root"/{smol,gpt2,pythia,pythia160,pythia410,init70,early70,late70,dedup70,dedup160})
py=(uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python)
measure=ai.inference.compression.measure
"${py[@]}" -m "$measure.fetch" "$root" all --pack
git show 72c5269bd356046ac5aeb161a4ae48413d00a4f2:ai/inference.md > "$root/prompts.md"
"${py[@]}" -m "$measure.weights" --zstd "${models[@]}"
"${py[@]}" -m "$measure.signs" "${models[@]}"
"${py[@]}" -m "$measure.quality" --text "$root/prompts.md" "${models[@]}"
"${py[@]}" -m "$measure.inference" --text "$root/prompts.md" "${models[@]}"
"${py[@]}" -m "$measure.ablate" --text "$root/prompts.md" "$root"/{pythia,pythia160,pythia410,dedup70,dedup160}
```

Each measurement prints CSV to standard output. The default prompt text uses the
current paper. The command above selects the version whose SHA-256 is
`440c77b8a5bc4eee7ef71804fd00945e5514b90618bfb56a020eac9594089d2f`. The order of
directories only determines row order. Each matrix-shuffle run starts NumPy's
default random generator with seed 1729 for the file. The separate
[embedding controls](signs.py) reset the same generator for each tensor, then
create the column, row and global permutations in order.

For [the ZipNN comparison](zipnn.csv), we used a separate CPU environment with
PyTorch 2.9.1. The command reuses the Bash variables above. Compression receives
a clone of each matrix so that a library changing its input in place cannot
invalidate the comparison.

```bash
uv run --no-project --python 3.13 --with 'torch==2.9.1+cpu' --index https://download.pytorch.org/whl/cpu --with zipnn==0.5.4 --with packaging python -m "$measure.weights" --zipnn "${models[@]}"
```
