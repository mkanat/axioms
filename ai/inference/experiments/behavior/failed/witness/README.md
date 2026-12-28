# Do all token Similarity answers determine the next token?

Pythia-70M greedily completes “Of the two choices, a dog and a car, a cat is
most similar to a” with **dog**. A second state of the same network chooses
**car**. Reversing the order of the two choices gives the same result. The two
states agree on every distance between tokens in both learned token tables.

## Which answer is forced?

Each Entity is a token. We use the 50,277 IDs in the checkpoint's tokenizer,
excluding the 27 extra rows in its tables. Let the more similar token be the one
at smaller Euclidean distance. We test that definition separately in the input
embedding table and in the output table. All 50,277 token vectors are distinct
in each table. This choice of distance is an assumption about what the Observer
measures. Similarity between contextual representations could differ.

The three words in the prompt are single tokens with a leading space. Their IDs
are 5798 for ` cat`, 4370 for ` dog` and 1113 for ` car`. The following numbers
are **exact squared distances in units of $2^{-48}$**. Each binary16 coefficient
is an integer multiple of $2^{-24}$, so the [check](verify.py) uses integer
subtractions, squares and sums.

| Token table |      cat to dog |      dog to car |      car to cat |
| ----------- | --------------: | --------------: | --------------: |
| Input       | 184320036971652 | 232627125632927 | 232911720495363 |
| Output      | 128480234941696 | 142148969864720 | 172077015829264 |

In each table, give the Observer only two answers.

1. Dog favors cat over car.
2. Car favors dog over cat.

These give $d(\text{cat},\text{dog}) < d(\text{dog},\text{car}) <
d(\text{car},\text{cat})$. By the
[General Rule of Favor](../../../../../inference.md#general-rule-of-favor),
either cat returns dog's favor or car favors cat. The second premise rules out
the latter. **Cat must favor dog over car.** There is no need to ask at cat.

## How can the next token change?

Reflect every row of both tables in the same way. Negate component 445
(zero-based) and leave everything else fixed. The component is a direction in
the representation. The Entities are still the tokens.

Write $R$ for this reflection. For any two token vectors $u,v$ from either
table, $(Ru)^T(Rv)=u^Tv$ and $\|Ru-Rv\|^2=\|u-v\|^2$. The check verifies the
sign-bit change in every row, including signed zeros. The identity then covers
all 63,540,723,687,150 individual Similarity questions per table, including
ties, without enumerating them. Even the dot products between input and output
token vectors stay fixed.

The rest of the transformer stays fixed too. If it maps a sequence of input
vectors $X$ to the last hidden vector $h(X)$, the output score for token $t$
changes from $u_t^T h(X)$ to $(Ru_t)^T h(RX)$. The token distances supply no
rule requiring $h(RX)=Rh(X)$.

Here are the CPU FP64 results. Each probability uses the full softmax over all
50,304 outputs. The margin is the winning logit minus the runner-up logit over
that same set.

| Choices in prompt | State     |   P(dog) |   P(car) | Winner |   Margin |
| ----------------- | --------- | -------: | -------: | ------ | -------: |
| dog, car          | Original  | 0.194219 | 0.032926 | dog    | 1.421139 |
| dog, car          | Reflected | 0.055486 | 0.168596 | car    | 1.111380 |
| car, dog          | Original  | 0.194388 | 0.054971 | dog    | 1.263047 |
| car, dog          | Reflected | 0.046783 | 0.264570 | car    | 1.732574 |

The winners were also strict in FP32 and FP16. A program returning the geometric
Similarity answer could safely reuse the deduction in either state. A program
required to reproduce the next token would need more information. This example
establishes no general preference between the two models.

We selected the wording and reflection to find a clear counterexample. We tried
22 initial prompt forms, examined all 512 single-axis reflections on three
forms, then tried 104 variations with axis 445. For the displayed wording, a
separate scan of all 512 axes in FP64 gave **22** with car winning strictly in
both orders, **384** with dog winning strictly in both, and **106** other
outcomes. These counts apply only to this selected wording and triple.

## Reproduce

Use a local copy of
[EleutherAI/pythia-70m at revision a39f36b](https://huggingface.co/EleutherAI/pythia-70m/tree/a39f36b100fe8a5377810d56c3f4789b9c53ac42).
The script checks the SHA-256 of `config.json`, `tokenizer.json` and
`model.safetensors`, and runs locally with four CPU threads and SDPA. It clones
the two tables before changing them and checks restoration byte for byte.

From the repository root, with the local directory in `PYTHIA`, run

```sh
uv run --locked --group inference --with transformers==4.57.3 \
  --with tokenizers==0.22.2 --with safetensors==0.7.0 \
  python -m ai.inference.experiments.behavior.failed.witness.verify "$PYTHIA" --all-axes
```

Omit `--all-axes` for just the original and the selected reflection. Use
`--dtype float32` or `--dtype float16` for the lower-precision checks.
