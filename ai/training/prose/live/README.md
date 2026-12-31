# Complete a prefix and inspect the evidence

Run from the repository root with Python 3.12 or later, a recent `g++` with
C++20 and a little-endian system. The first invocation compiles a helper. The
[writer](engine.py) uses only observations from training, your prefix, any
earlier paragraphs you supply to a history rule and its own output. It can run
with **no development or test files**.

## A small local example

Use one or more UTF-8 files with one paragraph per line. This command uses the
paper itself for a small test of the interface. It opens it read-only. New
tables and executables go in a temporary directory and disappear at exit.

```bash
python3 -m ai.training.prose.live --training ai/symbols.md \
  --rule one --rule history --trace \
  --earlier 'A fish was seen swimming in the rear courtyard.' 'A fish was seen'
```

The literal training search abstains. The earlier paragraph places
`swimming in the rear courtyard .` after the four matching Masses. This is a
check of copying from a supplied origin. Replace `ai/symbols.md` with a more
interesting file and repeat `--training` to add documents. Each counts once in
the distinct-document comparisons. The [local builder](local.py) holds all
positions in memory. For corpora of billions of positions, use the prepared disk
indices below. On fewer than 6,201 tokens the
[rarity condition](../returns/plan.md) prevents any word used twice from seeding
a transfer.

## A longer, fallible continuation

Here is an actual pilot opening. The command asks for at most 42 new positions.
Every six positions the system makes a new decision based on what it wrote so
far.

```bash
python3 -m ai.training.prose.live --pilot --limit 42 --trace \
  --rule one --rule return --rule fixed --rule confirmed \
  'The 18th North Carolina Infantry Regiment was an infantry regiment raised'
```

- One finds a seven-position ending in the
  [Virginia article](https://en.wikipedia.org/w/index.php?oldid=1272103598). It
  continues `in virginia for service in the`.
- Return sees the earlier `virginia` opposite `north carolina`. It writes
  `in north carolina for service in`. That two-position Collection changes the
  location of all the later words. Four decisions in, the continuation is still
  correct. On decision five it borrows from
  [a second article](https://en.wikipedia.org/w/index.php?oldid=1272101681) and
  mistakenly changes `army of northern virginia` as well.
- Fixed checks whether `virginia` occurs there even without an earlier
  `virginia`. It retains the name of the army. The result matches
  [the original paragraph](https://en.wikipedia.org/w/index.php?oldid=1196639619)
  through End. This is the example that suggested
  [the extra check](../returns/fixed/plan.md). It is a demonstration, excluded
  as independent evidence.

- Confirmed only changes the literal answer if the alignment reaches a
  [sufficient boundary or changes are visible in two other articles](../returns/support/plan.md).
  It also keeps the name of the army.

Examples adapted from Wikipedia contributors,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The pilot
learns from the first 6,000 training pages, whose titles often start with
numbers. A larger corpus can give a different answer. Outputs often borrow
verbatim text, including mistakes and potentially offensive language. The links
identify contributing revisions, without guaranteeing the resulting claim.

## Supply other prefixes

The default is `text`. Give any number of quoted prompts, or omit them to read
one per line. Each starts a fresh draft. Earlier paragraphs, when supplied,
apply to each prompt independently. The only differences between these two
trials are the unit of commitment and how soon chosen words can affect the next
answer.

```bash
python3 -m ai.training.prose.live --pilot --rule one_col --stride 1 --limit 24 'There was a'
python3 -m ai.training.prose.live --pilot --rule one_col --stride 6 --limit 24 'There was a'
```

Try `--json --trace` to keep every decision, including uncommitted parts of each
offer. `--limit` counts new positions including punctuation and any End. A stop
of `limit` means the experiment stopped asking. `End` means a paragraph boundary
was proposed. `abstain` means no choice was supported. Neither an End nor an
abstention adds a word. An immediate End can be a correct answer when no text
remains. The program leaves any loops visible. The two `one_col` trials above
should give exactly the same text. [Advancing by one position](../paths/)
preserves the surviving origins of that vote. Try the same comparison with
`combined` after building the extra tables.

The [tokenizer](../../corpus/encyclopedia.py) keeps punctuation as positions and
the comparison folds case. Distinct unfamiliar spellings keep distinct IDs. All
trace offsets start at zero except displacements after the last visible Mass,
which start at +1.

| `--rule`                               | Decision                                                                                                                                               |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `one`, `three`                         | Longest visible ending found at one site or in at least three articles. Take the most frequent whole six, stopping at End.                             |
| `one_col`, `three_col`                 | Same sites. Choose the first Mass, restrict to its supporters and repeat. Ties go to the earliest witness.                                             |
| `return`, `return_col`                 | Let [recurring phrases](../returns/plan.md) move before counting. Fall back to the corresponding One reply.                                            |
| `supported`, `supported_col`           | Request movement from the Three sites. Keep the One fallback.                                                                                          |
| `fixed`, `fixed_col`                   | As Return, but [keep the original donor](../returns/fixed/plan.md) when other articles demonstrate a fixed position.                                   |
| `history`, `history_col`               | Also consider [earlier paragraphs and earlier visible text](../history/live.py). Repeat `--earlier` in chronological order.                            |
| `opening`, `opening_col`               | Test an exchange of the [first Collection](../opening/). Requires the opening tables.                                                                  |
| `partners`                             | Test [other occupants of the same places](../partners/). Requires the partner tables. Otherwise keep `one_col`.                                        |
| `confirmed`, `confirmed_col`           | Use a [corroborated return](../returns/support/plan.md).                                                                                               |
| `shorter`                              | Keep Confirmed, then [check a shorter suffix](../returns/shorter/) at unresolved places.                                                               |
| `J-elected`                            | Reopen the [positions still varying](../history/roles.hpp) after J-full.                                                                               |
| `agreement`, `unseen`                  | Compare [agreement across occupants](../partners/agreement.md) at an unfamiliar last pair. Require the new pair also to be unseen for the second rule. |
| `rare`, `gap`, `joint`                 | Align on [a less frequent earlier Mass](../joint/plan.md), allow a missing position, or combine. Add `_col` for next-position choices.                 |
| `J-rest`, `J-phrase`, `E-rare`         | Try an [earlier interval, phrase or uncommon word](../history/follow.md) in a One column vote.                                                         |
| `J-frame`, `J-both`, `J-full`, `T-any` | Resolve [column ties](../history/ballots.md) with visible article positions and counts, or use training counts alone for T-any.                        |
| `combined`, `combined_col`             | Choose the [first applicable change](../combined/plan.md), else use the strong literal rule. Requires full preparation of the component studies.       |
| `corroborate`, `corroborate_col`       | Preserve [independent agreement](../combined/agreement/plan.md) with One. Needs the same tables as Combined.                                           |
| `text`, `text_col`                     | Use the same order without opening or partner tables, with Short One for the literal default. Works with `--training`.                                 |

Other names from [the literal comparison](../literal/choose.hpp) are accepted as
well. A whole ballot chooses a six as a unit, a column ballot decides within
that same ballot one position at a time, and `--stride 1` reopens the question
against **all** of training after just one new position. These are three
different operations. The [other article variants](../history/extras.py) also
accept `--earlier`. A trace reports which writer provided the answer. A training
address is meaningful when an individual site supplied that continuation. Some
exchanges depend on several places and supply no single address. A repeat of
supplied text reports the paragraph and its position when available. The reader
can hold up to 131,072 distinct new spellings per session.

## Reproduce with the large English index

Use the [English paragraphs](../../corpus/links/README.md),
[position index](../files.md), and [training tables](../prepare.py). Starting
with the prepared `links/index` directory, omit `--pilot` in the commands above
after running

```bash
python3 -m ai.training.prose.prepare train
python3 -m ai.training.prose.returns.run index
```

For speed, [index common endings](../literal/catalog.py) once with
`python3 -m ai.training.prose.literal.catalog`. Without it, the program counts
sites directly and some common endings can take a long time. Use trusted local
workspaces. The programs reuse compiled helpers and training files under
`tmp/symbols`. The first run builds an [exact spelling table](names.py) keyed by
a checksum of the training vocabulary. The vocabulary lookup checks each
matching spelling byte for byte.

For the 6,000-page rehearsal, start with the local `links` text, page and ID
files and run

```bash
python3 -m ai.training.prose.pilot
python3 -m ai.training.prose.returns.run index --data pilot
python3 -m ai.training.prose.literal.catalog --pilot --minimum 8
```

The last command is optional. If a catalog exists, add `--check` to compare a
rebuild. Use separate training procedures in [opening](../opening/) and
[partners](../partners/) for those rules.

## Checks

`python3 -m unittest ai.training.prose.live.test_live` creates temporary
documents. It checks a one-word to two-word transfer, an intervention on an
adjacent Mass, repeated feedback, distinct unknowns, abstention, End and the
history source.

After generating all pilot ledgers, `python3 -m ai.training.prose.live.check`
compares both literal records and 38 sets of replies to the batch results. This
is the only command here that requires the pilot evaluation files. It assigns
the 2,885 unknown spellings in reverse order. All **75,452** openings agreed,
including **4,458** after a new spelling, and 55,563 distinct donor addresses
resolved to their correct articles. The two opening comparisons each changed at
most one answer on this pilot. Use the larger study to assess them. These
figures use the development choices for the [joint vote](../joint/) and the
short literal rules. The file [check.py](check.py) lists every comparison.
