# Exact compression of neural networks

How much of a trained network can we remove without changing what it does?

There are two ways to answer this question. We can restore the original weights
exactly. Or we can show that a smaller program gives exactly the same answers on
a specified set of inputs. The second approach can remove weights that we could
never reconstruct.

| What must stay identical?                                                   | Tool                                    | Measured result                                                                                                                    |
| --------------------------------------------------------------------------- | --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Every byte in a Safetensors file                                            | [Lossless archive](archive.py)          | Pythia-70M went from 166,029,852 to 111,745,647 bytes                                                                              |
| Every output bit on a continuous input region restricted to binary32 points | [Certified inactive units](structural/) | Five trained networks went from 1,348 weight bytes to 627–965 stored bytes                                                         |
| Every logit for a specified finite input set                                | [Exhaustive compiler](finite/)          | One small Transformer went from 68,868 state bytes to 9,216 across all 4,096 requests                                              |
| Every winner in a fixed catalog                                             | [Ranking compiler](semantic/)           | A network trained on 5,000 human rankings went from 322,816 weight bytes to 15,016 bytes. Preserving the logits took 200,016 bytes |

Each measurement counts the model-specific data required by its decoder. The
links give the exact contracts, costs, baselines and counterexamples.

## Try an existing checkpoint

Run from the repository root. The archive uses NumPy and the standard library.
The `inference` group supplies NumPy and PyTorch. The first command also checks
for provably redundant feed-forward units in recognized Transformer layers.

```sh
uv run --locked --group inference python -m ai.inference.compression analyze model.safetensors --structural --detail
uv run --locked --group inference python -m ai.inference.compression pack model.safetensors model.axwt
uv run --locked --group inference python -m ai.inference.compression verify model.axwt model.safetensors
uv run --locked --group inference python -m ai.inference.compression unpack model.axwt restored.safetensors
cmp model.safetensors restored.safetensors
```

- `analyze` creates and verifies a temporary archive. Allow space for it.
  `--detail` reports sizes and the number of sign predictions, corrections and
  bytes saved per tensor. The extra pass compares the selected blocks to the
  same encoder with sign prediction disabled. `--structural` is a separate
  mathematical analysis. It assumes complete standard floating-point layers,
  treats absent biases as zero and checks a sibling `config.json` when present.
  Otherwise it infers the activation from tensor names alone. Do not rely on
  these counts for a partial shard or custom architecture. The scan never
  modifies a checkpoint.
- `pack` decodes the completed archive and compares **every byte** against the
  source before publishing it. `unpack` checks the reconstructed file against
  the stored SHA-256. Both require a new destination on a filesystem supporting
  hard links. Keep the original until you have verified your copy.
- `verify` with the original compares bytes directly. On its own, it checks
  internal consistency. The digest cannot authenticate an untrusted source.

For a ready-to-run example, the following downloads a pinned checkpoint with
`curl`, checks the three input files, makes an archive and runs a short
completion.

```sh
uv run --locked --group inference python -m ai.inference.compression.measure.fetch tmp/weights pythia --pack
OMP_NUM_THREADS=4 uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.compression run tmp/weights/pythia tmp/weights/pythia/model.axwt "The capital of France is" --tokens 5
```

`run` needs only the archive and matching `config.json` and `tokenizer.json`. It
verifies the whole archive once, loads parameters on demand, and releases them
after each operation. The [CPU adapter](runtime.py) supports the tested GPT-2,
GPT-NeoX and Llama layouts with a uniform FP16, BF16 or FP32 parameter dtype. It
uses local files and the pinned Transformers implementation with scaled dot
product attention. Use one inference at a time on a little-endian CPU. The
example returns a fixed number of greedy tokens.

Across [ten checkpoints](measure/), all **529,944,096 tested logits** matched
the dense CPU reference bit for bit, including cached decoding. Peak process
memory fell by 16–55%. Decoding took 29–47 times as long. For ordinary
inference, unpack once and run your existing model. That path restores the
original bytes regardless of the model architecture or the prompts you plan to
use.

## What the analyzer found

A language model's output matrix has one row per token. In four trained Pythia
models, a single bit per column predicted **98–99%** of signs on unseen rows.
The [encoder](codec.py) keeps each exception and all magnitude bits. On two
checkpoints reserved to test this observation, the output matrices used 7.7% and
8.5% fewer bytes than [ZipNN](https://arxiv.org/abs/2411.05239). Across all
matrices those gains were 1.9% and 2.9%. On GPT-2 the difference was only 0.04%.
[The measurements](measure/) include initialization, training steps, shuffled
controls and comparisons with Zstandard.

The exceptions matter. On Pythia-70M, discarding the 1.97% of signs that
disagreed with the stored predictions dropped FP32 next-token accuracy from 354
to 26 correct out of 1,008 on the test text. Preserving all magnitude bits was
insufficient. The lossless encoder keeps both the predictions and their
corrections.

We also checked 230,400 feed-forward units across five pretrained models. None
qualified for the [structural reductions](structural/) we tested. A
real-arithmetic identity allowed us to omit 2,304 key biases in Pythia-70M.
Doing so in FP16 changed the greedy prediction at 131 of 2,048 positions. That
rewrite is excluded from the lossless path.

## What the Similarity rules tell us

[Inference from Similarity](../../inference.md) shows how the number of
questions needed to settle all comparisons can grow much more slowly than the
number of possible questions. That matters when a system stores a table of
answers. The ranking compiler uses this fact directly. It records an ordering
and any decisions the ordering gets wrong.

A network may already store a compact rule for generating the answers. We
[constructed a one-layer network](limits/) where a vanishing fraction of
questions settles the entire answer table, yet the worst case still requires
every independent weight bit. We checked all 32,768 networks on seven Entities.
The fraction of deducible answers alone gives no bound on the fraction of
weights we can remove. None of these tools claims to find a shortest equivalent
program.

## Format and scope

AXWT v1 stores the original
[Safetensors](https://github.com/safetensors/safetensors/blob/main/README.md)
header verbatim. Tensors use independent blocks of at most 1 MiB, with a
nine-byte record for the method, payload size or earlier block index, and CRC32.
The archive also stores a header checksum and the digest of the original file.
The encoder tries literal storage, DEFLATE, byte planes, column sign prediction
and exact narrowing of FP32 blocks. It uses the smallest candidate it tried. A
tiny or incompressible file may grow because framing takes space. Repeated
blocks can share a payload. The final comparison also checks all such
references.

The parser accepts dense, contiguous, byte-aligned tensor types listed in
[archive.py](archive.py), with one file per invocation. It rejects unsupported
types and inconsistent layouts. For sharded models, archive each file separately
and retain the index. Streaming currently accepts one archive. Keep model
configuration, tokenizer and any other external assets separately. Use trusted
local files and leave them unchanged during a run.

## Tests

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m unittest $(find ai/inference/compression -name 'test_*.py' | sort)
```

The tests build tiny Transformers locally. The [larger replication](measure/)
downloads real model weights only when requested.
