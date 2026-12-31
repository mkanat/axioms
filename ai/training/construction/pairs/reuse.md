# How much did two repeated frames contribute?

In the [last 118 requests](README.md#3-control-the-length-and-position), the
signed columns rule had ten successes on both criteria. **Six used just two
frames.** Four had the form “the [ ] was this.” and two had “the [ ] goes on.”
For example, “the positive proof was this.” and “the standard problem was this.”
use different requested pairs in the same positions.

We revisited the blind judgments after seeing these successes. Replace the
requested pair with one blank and keep every other word and the final mark.
Compare each rule with its own control matching the order, length, position of
the pair and final mark. When excluding a frame, drop the request from both
sides if either used it.

Each score gives **rule / control**. Coherence uses every remaining request.
“Both” also requires preserving the relation in a reference that both readers
judged clear. Gains and losses count requests meeting both criteria on only the
rule's side or only the control's side, respectively.

| Rule            | Frames excluded         | Requests | Coherent | Clear |   Both | Gains | Losses |
| --------------- | ----------------------- | -------: | -------: | ----: | -----: | ----: | -----: |
| Signed columns  | None                    |      118 |   13 / 7 |   105 | 10 / 5 |     7 |      2 |
| Signed columns  | `the [ ] was this.`     |      105 |    9 / 6 |    93 |  6 / 5 |     3 |      2 |
| Signed columns  | Also `the [ ] goes on.` |      103 |    7 / 6 |    91 |  4 / 5 |     1 |      2 |
| Contiguous runs | None                    |      118 |  13 / 12 |   105 | 10 / 7 |     7 |      4 |
| Contiguous runs | `the [ ] goes on.`      |      116 |  11 / 12 |   103 |  8 / 7 |     5 |      4 |

Those exclusions deliberately target frames with multiple successes. For a
separate check, start again with all 118 requests. Pool the frames of each rule
and its control and exclude every frame used on more than one request,
regardless of grade. A rule and its control can still agree on a single request.

| Rule            | Requests | Coherent | Clear |  Both | Gains | Losses |
| --------------- | -------: | -------: | ----: | ----: | ----: | -----: |
| Signed columns  |       55 |    6 / 5 |    45 | 4 / 4 |     1 |      1 |
| Contiguous runs |       55 |    4 / 8 |    45 | 3 / 4 |     1 |      2 |

Only 27 of the 55 requests were common to both comparisons, 19 with clear
references. Neither rule had more joint successes than its control here. Both
checks are exploratory. The exclusions change the mix of requests and leave few
successes. They show how much the original comparison depended on repeating a
frame.

After [reproducing the length controls](README.md#reproduce), run the
[recount](reuse.py) from the repository root. It reads the same outputs and
ratings and checks their identifiers.

```sh
python3 -m ai.training.construction.pairs.reuse
```
