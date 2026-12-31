# Does shuffling change the minimum relative order?

We shuffled all case-folded training tokens, including punctuation, in the
[Brown and Books collections](../recover/README.md). Global shuffling keeps
token frequencies and the length of every row. Within-row shuffling also keeps
the tokens assigned to each row. We ran each condition with Python Random seeds
0 through 4. The reconstruction received no length constraints.

| Collection | Original | Global shuffle | Within each row |
| ---------- | -------: | -------------: | --------------: |
| Brown      |        3 |              3 |          2 or 3 |
| Books      |        3 |              3 |               3 |

Each entry applies to all five runs of that condition. The
[results](results.tsv) give the rows left after identifying patterns and after
solving the remaining equations at order three with the
[existing procedure](../recover/README.md). Every run ended with zero unresolved
rows.

To prove two insufficient, we looked for four rows `abc`, `ax`, `xc`, `b` with
different tokens at `b` and `x`. Replace them with `axc`, `ab`, `bc`, `x`. The
program checks the available multiplicities and verifies equality of all
relative counts through two. Failure to find this exchange leaves the minimum
open. Order one loses word order in every run.

These permutations test whether the minimum alone distinguishes English from
randomly ordered tokens. They do not estimate the minimum for shuffled PG-19 or
for tokens sampled uniformly from a vocabulary.

After preparing the Brown and Books indexes as in the
[reproduction instructions](../recover/README.md#reproduce), run from the root

```sh
python3 -m ai.training.allpairs.shuffle.run | diff - ai/training/allpairs/shuffle/results.tsv
```
