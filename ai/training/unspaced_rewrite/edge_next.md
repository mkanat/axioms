# Can a better division help us continue a sentence?

At the end of one prompt the program reads `well imust` and predicts `be`. It
learns to divide `imust` into `i must`. With the corrected units it predicts
`have`. The writer chose `be`. Why can the right division cost us a correct
answer?

This is an exploratory follow-up to [the ending comparison](edges.md). We
already knew how much each proposed rule helped or hurt word recovery. We asked
whether relearning positions from those units helps choose a word when **none of
its letters are given**.

## One prompt per eligible row

Use the [Wordspaces question](../wordspaces/README.md) on every row with at
least three projected words. Select one position with two or more predecessors
by a hash of the row number. Give the system the letters up to that position
with **all spaces removed**. It knows that the prompt ends at a true boundary.
Divide this prefix on its own, with no access to the complete divided row. The
reference word and all later text stay out of the lookup.

As in [Similarity from Symbols](../../symbols.md), take a Collection as the
origin and ask what can occur one place beyond it. Use the last two inferred
units together. Count each unit observed at +1 in the divided **training** rows
and offer the most frequent. Without a witness take the last unit alone, then
the most frequent unit overall. Never cross a row boundary. Credit only a match
to the complete next projected word, sharing one point uniformly across tied
answers. The score measures agreement with the writer. Other completions may
also make sense.

Each observed follower supplies evidence about Mobility at this origin. These
counts leave open what other words could fit or what the writer meant.

The counts here use every divided training row, including those beyond the
initial letter recounts. No dictionary, answer list or grammatical categories
enter the choice. In the supplied comparison only, both training and prompt use
the projected reference boundaries. This changes the available units as well as
the origins.

## Which divisions help?

Scores are percentages on identical prompts within each column. The
[methods](edge_methods.md) give the split history, training counts and commands.

| Training divisions    | Prompt divisions      | Tatoeba A, 128,363 | Tatoeba B, 128,395 | PG-19 dev, 25,910 | PG-19 test, 76,340 |
| --------------------- | --------------------- | -----------------: | -----------------: | ----------------: | -----------------: |
| Initial               | Initial               |            19.1946 |            19.3638 |           13.7015 |            13.4288 |
| Add all proposed cuts | Add all proposed cuts |            19.4144 |            19.6276 |           13.4092 |            13.0555 |
| Check both edges      | Check both edges      |            19.4760 |            19.6382 |           13.7354 |            13.4590 |
| Check right piece     | Check right piece     |            19.4615 |            19.6369 |           14.0057 |            13.6424 |
| Initial               | Check right piece     |            18.8410 |            19.0222 |           13.5079 |            13.2028 |
| Check right piece     | Initial               |            19.0581 |            19.2800 |           13.7108 |            13.3826 |
| Supplied              | Supplied              |            23.5044 |            23.6958 |           15.9501 |            15.7378 |

Using the right piece in both stages improved Tatoeba B by 0.273 percentage
points. Of 128,395 prompts, 1,137 gained credit and 894 lost it. Accepting every
cut came within 0.01 points even though it hurt word recovery. In PG-19 test,
the right-piece check helped 527 prompts and hurt 379. It improved mean credit
in 42 of 59 books, with six ties and 11 losses. Accepting every cut hurt both
spacing and continuation there.

The number of units in the origin matters. With just the **last unit**, the
right-piece check changed Tatoeba B from 13.137% to 12.846% and PG-19 test from
10.496% to 10.559%. Improving the units does not guarantee better prediction
from every origin.

With the revised units in PG-19 test, always choosing the most common unit
scored 5.18%. Looking one place **before** the last unit scored 1.46%. The last
four letters at an inferred cut gave 10.18% when we looked forward. Using the
final pair in order gave 13.64%.

### Could the program have seen the whole opening?

After seeing the first results, we excluded every prompt whose entire lowercase
letter string starts some training row, even if it ends inside a word there.
Shorter phrases can still recur. Keep the trained decisions unchanged. These
scores use both stages of each rule.

| New openings only | Tatoeba A, 55,248 | Tatoeba B, 55,503 | PG-19 dev, 22,443 | PG-19 test, 66,197 |
| ----------------- | ----------------: | ----------------: | ----------------: | -----------------: |
| Initial           |            18.833 |            18.837 |            13.623 |             13.376 |
| All               |            18.702 |            18.808 |            13.327 |             13.012 |
| Both edges        |            19.000 |            19.052 |            13.610 |             13.382 |
| Right piece       |            18.997 |            19.065 |            13.881 |             13.563 |
| Supplied          |            22.946 |            23.159 |            15.600 |             15.537 |

### Which prompts actually gained?

We looked at the right-piece rule in more detail after inspecting the scores.
The next table gives **net points gained**, including fractional credit, against
the initial decisions. Classify the prompt by the final two units used for
prediction. An earlier division is irrelevant when the last two units stay as
they were.

| Change to the last two units                   | Tatoeba B prompts | Net points | PG-19 test prompts | Net points |
| ---------------------------------------------- | ----------------: | ---------: | -----------------: | ---------: |
| Unchanged                                      |           124,110 |    +455.35 |             73,504 |    +219.53 |
| Split the penultimate unit alone               |             1,896 |     −44.05 |              1,388 |     −24.83 |
| Split the last unit into the correct two words |             1,895 |     −33.40 |              1,204 |     −24.81 |
| Split the last unit any other way              |               494 |     −27.28 |                244 |      −6.85 |
| All                                            |           128,395 |    +350.62 |             76,340 |    +163.05 |

The net gain came from changing the **training evidence for unchanged origins**.
On these prompts, the program verified that changing the prompt alone left the
full set of tied choices unchanged. Even a correct final division could be
costly on average. The same pattern occurred on Tatoeba A and PG-19 development.
Correctly dividing the last unit there cost 33.82 and 7.74 net points
respectively.

One simple control leaves the training counts and prompt completely alone.
Divide each initially proposed answer with the same rule and return its first
piece, retaining the initial tie shares. This recovers 97.08 extra points on
Tatoeba B and 11.89 on PG-19 test. Recounting which forms follow a given origin
accounts for more of the gain.

The opening example is the first PG-19 test loss with a correct final split and
a unique proposal either way. It comes from prompt 2,902 in the screened test,
[book 5962](https://www.gutenberg.org/ebooks/5962). The first such gain is
prompt 1,416 in [book 860](https://www.gutenberg.org/ebooks/860). The old origin
`for aninstant` predicted `and`. The new origin `an instant` correctly predicted
`the`. Both examples have lost case, punctuation and original spacing. In both,
the new origin also lost one preceding word. The number of units is the same,
but their letters cover less text.

## Keep the same letters in view

This suggested a final **post hoc** comparison. After a proposed division,
regroup the new units covering the old last two units as one Collection. Look
for the same Collection in the revised training rows. Offer the most frequent
unit at +1. Without a witness, use the earlier decision from the last two
revised units, including its usual fallbacks. No reference boundaries enter the
grouping. The true divisions were used above only to sort observations after
scoring.

The Collection can now contain three or four units. A control tries exactly
three when either of the last two original units has split and at least three
new units are available. It has the same fallback.

| Source     | Initial | Last two revised units | Try three after a split | Keep original span | Wider span seen in training |
| ---------- | ------: | ---------------------: | ----------------------: | -----------------: | --------------------------: |
| Tatoeba A  | 19.1946 |                19.4615 |                 19.5655 |            19.5654 |               2,860 / 3,534 |
| Tatoeba B  | 19.3638 |                19.6369 |                 19.7657 |            19.7637 |               2,719 / 3,354 |
| PG-19 dev  | 13.7015 |                14.0057 |                 14.0934 |            14.0934 |                   724 / 838 |
| PG-19 test | 13.4288 |                13.6424 |                 13.7529 |            13.7552 |               2,148 / 2,568 |

On 1,204 PG-19 test prompts where the final division recovered both true words,
the initial 15.96% fell to 13.90% with the last two revised units. Keeping the
original span raised it to **18.42%**. The analogous Tatoeba B figures on 1,895
prompts were 19.00%, 17.24% and **20.95%**.

There were 130 training occurrences of `well i must` with a following unit.
Those positions favored `be`, recovering the writer's word. In the other example
the 1,158 witnessed continuations of `for an instant` favored `and`, losing the
earlier match to `the`.

These results support keeping the earlier context available as the system
refines a Mass. They give little evidence for privileging this exact amount of
text. Keeping the original span and trying three units differ only when both
original units split. That happened just 20 times in Tatoeba B and 32 times in
PG-19 test. The favorable result on correctly divided endings also comes from a
subset selected with knowledge of the true boundaries. The all-prompt scores
above include every error.
