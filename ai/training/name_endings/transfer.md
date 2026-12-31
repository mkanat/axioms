# Can we write six Masses that never appeared together?

In the [prose continuation experiment](continuing.md), re-aligning on the entire
inferred name helped select a continuation. The proposed name and following
words came from one training introduction. Could we keep the name and take the
following words from a _different_ Collection?

We tested [alignment of Collections](../../symbols.md) twice. Use the three
Masses immediately before the inferred name to align the **left** edge. Find the
**right** edge separately in each matching introduction and compare the columns
after those different ends. One name could take two positions and another four.
We used the same [ordinary prompts](README.md). No initials or following
positions were supplied.

## What changes?

Keep the 2,048 occurrence limit and the agreement requirement from the
[preceding test](continuing.md). Only move if the proposed name adds at least
one word and the initial free continuation begins with exactly that addition.
Keep the proposed name. Test the following choices for what comes next. Default
to the whole-name procedure if the requested evidence is absent.

- [Slot](slots.py) takes up to 2,048 occurrences of the three preceding tokens
  together. Keep a first capitalized use after them per sampled introduction and
  infer the end of that run, with the same lower-case insertions as for the
  original name. Require the resulting Collection to differ from the proposed
  name. Apply the same joint agreements on the left to vote, position by
  position, on what follows the right edge.
- **Fixed** uses those same different names but skips exactly as many tokens as
  the proposed name would occupy, dropping rows where this oversteps End.
  **Modal** uses variable width and no further check of earlier positions.
  **Unique** counts the first row per distinct alternative spelling. **Shared**
  requires the same first or last Mass as the proposed name.
- **Pool** combines whole-name rows with all names in the same three-position
  context. A training introduction can contribute only once. Prefer its
  whole-name position.
- **Resume** uses the pool through the first Mass after the name. If the
  whole-name vote agrees on that first Mass, take the remaining words from the
  whole-name vote. **Reverse** exchanges their roles.

This is an exploratory follow-up to the six unexpected new sequences from moving
to the last word alone. On development, pooling had more hits through one extra
Mass than the original whole-name vote (6,207 versus 6,105) but fewer
six-position hits (3,601 versus 3,784). That led to the resume and reverse
comparisons. They use only the frozen outputs. All choices were specified before
reading the new slot results on test.

## One variable-length success

> The 1988 United States Senate election in Rhode

The initial vote gave `Island`. Under the new rule, positions −3 through −1 were
`Senate election in`. The training rows for
[Maryland](https://en.wikipedia.org/?curid=26251794),
[Minnesota](https://en.wikipedia.org/?curid=30691389) and
[Florida](https://en.wikipedia.org/?curid=22622559) had those three positions
and the preceding `1988 United States`. See what happens when the program
assumes those names have the same width as `Rhode Island`.

| Operation                                             | Next six Masses                   |
| ----------------------------------------------------- | --------------------------------- |
| Direct or whole name                                  | `island took place on november 2` |
| Skip two positions in the other rows                  | `island held on november 8 ,`     |
| Skip the inferred name, modal                         | `island was held on november 5`   |
| Skip the inferred name, with context                  | `island was held on november 8`   |
| [Reference](https://en.wikipedia.org/?curid=30388101) | `island was held on november 8`   |

The two-position skip carried the new origin one token past each one-word name,
losing `was`. The variable skip retained it. The six generated tokens never
occurred together in this order anywhere in the training text. All occurred
together in at least one introduction in other positions. The date came from
recurring descriptions of related elections. The program made no calculation
about calendars.

## How often does that work?

There are 51,124 ordinary prompts with six subsequent positions, including End
at most once. The [scorer](transfer.py) uses three nested tests. The first
counts every exact six-position completion. The second requires that the visible
head plus those six tokens never appeared together in that order. The third asks
whether even the six generated tokens **alone** were absent. The two absence
tests exclude End. The final column counts how often the writer offered six
unseen tokens on any of the 51,124 prompts.

| Operation                 | All 51,124 | Head and six absent 35,276 | Six alone absent 29,960 | Offered unseen six |
| ------------------------- | ---------: | -------------------------: | ----------------------: | -----------------: |
| Direct                    |      4,182 |                          0 |                       0 |                  0 |
| Whole name                |  **4,511** |                          0 |                       0 |                  0 |
| Last word                 |      3,116 |                          6 |                       1 |                949 |
| Fixed width               |      2,821 |                         28 |                      15 |              9,451 |
| Modal                     |      2,752 |                         20 |                       9 |              7,709 |
| Slot with different names |      2,910 |                     **35** |                  **18** |              8,208 |
| Unique names              |      2,839 |                         29 |                      13 |              8,071 |
| Shared first or last word |      3,242 |                         17 |                       3 |              4,060 |
| Pool                      |      4,130 |                         28 |                      14 |              4,665 |
| Resume                    |      4,350 |                         25 |                      13 |              3,211 |
| Reverse                   |      4,291 |                          3 |                       1 |              1,454 |

All 18 exact unfamiliar additions from variable widths were distinct. Each had
the correct inferred name and endpoint. Here “unfamiliar” means the contiguous
case-folded sequence was absent. The name and the following text had each
appeared separately.

Both fixed and variable widths recovered the same nine unfamiliar six-token
additions. Another nine went to variable width alone and six to fixed width
alone. The raw audit below identifies each such page and which methods matched
it.

The 18 exact unfamiliar additions were **0.22% of 8,208 unfamiliar proposals**.
Many other continuations could be coherent. We only know how often the
particular recorded text was reproduced. Development with 512 occurrences gave
12 such hits with variable width and four with fixed width. The gains on absent
targets came at a large cost on the full set. Even resume, which kept many of
the original completions, gained 97 exact six-position cases and lost 258
against using the whole spelling alone.

We [rescanned the original training lines](new_audit.py) independently of the
integer index for every apparent novel hit. For the 18 six-token successes,
removing punctuation-only tokens from both sides explained none. For 15 the
distinct remaining words occurred somewhere in the same training introduction,
and three lacked even that. Under fixed width those counts were one, eight and
six out of 15 respectively. There are too few successes here to conclude that
varying the width generally improves new construction.

One of the three was
[an album description](https://en.wikipedia.org/?curid=69400715). The prompt
ended in `The band supported the album by opening for Oingo`. The six added
tokens were `boingo on a north american tour`. The names
[Cheap Trick](https://en.wikipedia.org/?curid=56854396),
[Yo La Tengo](https://en.wikipedia.org/?curid=69160161) and
[Big Audio Dynamite II](https://en.wikipedia.org/?curid=20398411) had all
appeared in the same position with that continuation. Fixed width and the modal
rule also worked.

## What about just the next Mass past the name?

Check exact text through that position on every longer title match. Of 25,075
such questions, 3,637 lacked the reference and that one extra token in the
training text, excluding End from the absence check. Of these, 2,282 had an
alphabetic successor, including words absent from training. All questions remain
in the denominator, including wrong name decisions.

| Operation                 | Through reference plus one | Absent | Absent, alphabetic successor |
| ------------------------- | -------------------------: | -----: | ---------------------------: |
| Direct                    |                      6,715 |      0 |                            0 |
| Whole name                |                  **7,005** |      0 |                            0 |
| Last word                 |                      5,794 |     22 |                            7 |
| Fixed width               |                      4,574 |     39 |                           19 |
| Modal                     |                      5,390 |     41 |                           16 |
| Slot with different names |                      5,733 |     47 |                           17 |
| Unique names              |                      5,632 |     46 |                           17 |
| Shared first or last word |                      5,960 |     14 |                            8 |
| Pool or resume            |                      6,965 |     35 |                           12 |

Of the 47 absent cases recovered by the slot rule, **30** matched a training
line after dropping punctuation alone. Of the other 17, only one lacked all its
distinct words in any single training line. Pooling's development gain did not
carry over to test. Against using the whole name, resume gained 812 and
lost 852.

The left positions help locate compatible right positions. A name can be
exchanged accurately in a recurring construction, yet names sharing those
positions can differ in Meaning. For example, the same slot rule continued
[an introduction about a military ordinariate](continuing.md) with
`church denomination in venezuela . it`. Looking up the whole predicted name
preserved that distinction and got all six positions right.

## Reproduce

Run after [the ordinary prose and continuation tests](continuing.md). The writer
reads only the training data, visible prefixes and earlier guesses. Resume and
reverse are deterministic comparisons of these guesses. The raw audit prints
page IDs and matched sequences for inspection.

```sh
python3 -m ai.training.name_endings.explain --prompt \
  'The 1988 United States Senate election in Rhode'
for split in dev test
do
  cap=512
  if [ "$split" = test ]; then cap=2048; fi
  python3 -m ai.training.name_endings.slots "$split" --limit "$cap"
  python3 -m ai.training.name_endings.transfer "$split" --limit "$cap"
  python3 -m ai.training.name_endings.new_audit "$split" --limit "$cap"
done
```

Examples from [Structured Wikipedia](../corpus/README.md), Wikipedia
contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Excerpts are tokenized, shortened or case folded.
