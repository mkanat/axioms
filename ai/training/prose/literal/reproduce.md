# Replaying the literal comparisons

Run these commands at the repository root with Python 3.12 or later, a C++20
compiler available as `g++` and a little-endian Linux machine. The
[source paragraphs](../../corpus/links/README.md) and
[training index](../../corpus/links/index/README.md) come first. The
[shared positions](../files.md) specify token IDs, unseen spellings, paragraph
and article boundaries, End and the raw ledgers.

## Check the counting rules

```sh
sha256sum -c ai/training/prose/literal/before.sha256
sha256sum -c ai/training/prose/literal/controls.sha256
sha256sum -c ai/training/prose/literal/changes.sha256
sha256sum -c ai/training/prose/literal/live.sha256
sha256sum -c ai/training/prose/literal/widths.sha256
sha256sum -c ai/training/prose/literal/sample.sha256
sha256sum -c ai/training/prose/literal/check_short.sha256
python3 -m unittest ai.training.prose.literal.test_literal ai.training.prose.literal.test_confirm ai.training.prose.literal.test_ties ai.training.prose.literal.test_short
```

The fixtures include repeated pages, tied complete and first positions, a
430-position match, 256 versus 257 occurrences, a vote with over 100,000 sites,
changes beyond a visible cut and deliberately damaged records. The writer sorts
requests by the **reversed visible prefix** to share counts. The order affects
which work is reused. The checks vary the other requests, the number of workers
and the material following a given prefix.

For a complete small run, use the first 6,000 training and 500 development
articles. Their position numbers belong to the small index. Make the pilot once
and reuse it across the prose studies.

```sh
python3 -m ai.training.prose.pilot
python3 -m ai.training.prose.literal.write dev --pilot
python3 -m ai.training.prose.literal.audit
python3 -m ai.training.prose.literal.confirm dev --pilot
python3 -m ai.training.prose.literal.ties dev --pilot
python3 -m ai.training.prose.overlap.run dev --pilot
python3 -m ai.training.prose.literal.widths dev --pilot
python3 -m ai.training.prose.literal.sample dev --pilot
python3 -m ai.training.prose.literal.compare dev --pilot
python3 -m ai.training.prose.literal.repeated dev --pilot
python3 -m ai.training.prose.literal.check_scores
python3 -m ai.training.prose.literal.short dev --pilot
python3 -m ai.training.prose.literal.check_exchange dev --pilot
python3 -m ai.training.prose.literal.catalog --pilot --minimum 8
python3 -m ai.training.prose.literal.tie_changes dev --pilot
python3 -m ai.training.prose.literal.check_changes
python3 -m ai.training.prose.literal.check_short dev --pilot
python3 -m ai.training.prose.literal.check_catalog
python3 -m ai.training.prose.literal.staged dev --pilot --check
python3 -m ai.training.prose.literal.staged dev --pilot --confirm --check
```

Two additional Python checks try the shorter alignments literally from the
training text. They need only the pilot files just written.

```sh
python3 - <<'PY'
from ai.training.completion.index import ROOT
from ai.training.prose.literal import test_confirm, test_ties
pilot = ROOT / "prose" / "pilot"
print(test_confirm.verify(pilot))
print(test_ties.verify(pilot, pilot / "prose" / "literal" / "dev.ties"))
PY
```

The pilot has 924,865 training tokens and 75,452 requests. All 150,904 primary
decisions and all 280,484 One and 343,359 Three witness positions were
reproduced from raw integer paragraphs. All 75,452 sets of intermediate choices
and shorter-ending decisions were recovered as well. The Python scorer agrees
with all 32 total scores and the primary paired changes at different widths. The
separate [tie diagnostic](changes.md) recovers every one of 17,654 changed pairs
using training counts at 12,497 different endings. Pilot scores are reported
separately. The [live reader](live.md) also reproduces the decisions when the
index cutoff changes. To compare a previous catalog with a rebuild, use the same
command with `--check`.

## Full corpus

```sh
python3 -m ai.training.prose.prepare train
python3 -m ai.training.prose.prepare dev
python3 -m ai.training.prose.literal.write dev
python3 -m ai.training.prose.literal.staged dev --confirm
python3 -m ai.training.prose.literal.ties dev
python3 -m ai.training.prose.overlap.run dev
python3 -m ai.training.prose.literal.widths dev
python3 -m ai.training.prose.literal.sample dev
python3 -m ai.training.prose.literal.compare dev
python3 -m ai.training.prose.literal.repeated dev
python3 -m ai.training.prose.literal.strong dev --freeze
python3 -m ai.training.prose.literal.short dev
python3 -m ai.training.prose.literal.check_exchange dev
python3 -m ai.training.prose.literal.catalog
python3 -m ai.training.prose.literal.tie_changes dev
python3 -m ai.training.prose.literal.check_short dev
python3 -m ai.training.prose.literal.staged dev --check
sha256sum -c ai/training/prose/literal/catalog.sha256
sha256sum -c ai/training/prose/literal/development.sha256
sha256sum -c ai/training/prose/literal/dev-changes.sha256
```

The [original writer](write.cpp) assigns one worker to every request sharing the
last visible spelling. It extends the suffix as long as qualifying rows survive.
A single remaining request can use the greatest and third-greatest article
maxima at once. The [voter](votes.hpp) compares complete replies directly on
small sets. On larger ones it groups first by the next position. A group smaller
than an already observed whole count cannot tie it. The winning column still
gets its own full count. The [second reader](confirm.cpp) recounts the evidence
independently as described in [the controls](controls.md).

Publishing writes to `tmp/symbols/prose/literal/`. The writer and the reader can
scatter updates across large temporary files. On Linux, [staging](staged.py)
runs the same binaries with those random-access outputs backed by anonymous
memory and copies the results sequentially to regular files. It needs
`memfd_create` and `/proc/self/fd`, plus about 80 bytes per request for the two
temporary decisions and offsets or 40 bytes per request for verification.
`staged dev` can replace `write dev`. Likewise `confirm dev` can replace
`staged dev --confirm`. The `--check` variant compares all bytes with a previous
run. The ordinary writer's optional `--limit N` writes separate files for the
first N requests and does not replace the full ledgers.

After freezing the choices, run the held-out partition in the same way. The test
exporter reads the frozen choices. It never looks at the test totals to choose a
rule.

```sh
python3 -m ai.training.prose.prepare test
python3 -m ai.training.prose.literal.staged test
python3 -m ai.training.prose.literal.staged test --confirm
python3 -m ai.training.prose.literal.ties test
python3 -m ai.training.prose.literal.strong test
python3 -m ai.training.prose.literal.short test
python3 -m ai.training.prose.overlap.run test
python3 -m ai.training.prose.literal.widths test
python3 -m ai.training.prose.literal.sample test
python3 -m ai.training.prose.literal.compare test
python3 -m ai.training.prose.literal.repeated test
python3 -m ai.training.prose.literal.check_exchange test
python3 -m ai.training.prose.literal.tie_changes test
python3 -m ai.training.prose.literal.check_short test
```

## A fresh scan without the position index

The exhaustive second reader uses the same physical postings as the writer.
[Another check](sample.py) selects every 4,099th request, counting from zero,
with at least three visible positions. On the pilot the step is 17. For every
selected triple a [single forward pass](sample.cpp) over the raw integer
training text collects all its occurrences through a limit of 8,192. An 8,193rd
occurrence excludes the entire group. The Python check keeps triples supported
on three or more pages. Thus all four maximum widths must be at least three, and
all their qualifying origins are in the retrieved lists.

For each retained request, count how far each training occurrence can extend
left. Look up its article by binary search on the original paragraph starts. Use
the three greatest article maxima for One, Two and Three, and the third greatest
individual match for Sites. Recount the eligible votes from the raw words and
compare every field in `.one`, `.three` and `.extra`. This sample checks those
decisions independently. Its sparse conditions would bias a score, so none is
reported.

The [supplementary verification](check_short.py) takes exactly the same sample.
It rebuilds the primary ballots, keeping **every** tied leader for the next
position and for the complete reply. Append each leader to the matched ending.
Repeat with the first visible position removed, then the next, all the way down
to the last visible Mass. A [second forward scan](patterns.cpp) counts these
exact strings in training, including overlaps and any final End. This pass has
no access to article numbers, postings or the live catalog.

The stored Short and Priority origins must agree with the resulting order. For
any changed pair the counts at the first difference and at width one must match
the evidence file. Each exported reply must be present exactly where the
ordinary answer changed. The pilot has only the Short exports. Its independent
pass recovered 1,436 tied ballots, 24,870 distinct strings and 488 changed pairs
on 1,025 sampled cuts. This verification was added after the choices were frozen
on development. It supplies no alternative replies or scores.

## Results of the checks

The four-worker development writer and the two-worker staged replay agreed on
every byte of both ledgers and both witness streams. The original writer took 40
minutes 40 seconds and the staged replay with comparison took 9 minutes 30
seconds. The runs shared a busy machine with changing disk load. These times
indicate resource requirements only. Sampling the staged replay's Linux
`RssAnon` and `RssShmem` every ten seconds gave a largest combined reading of
about 5.4 GiB. The read-only training index and other file mappings use
additional memory.

For development, the second reader verified all 68,976,352 One and Three
decisions. It compared all 507,121,948 stored One positions and 705,648,992
stored Three positions against the visible spellings. It rebuilt 32,960,121
distinct ballots with 8,058,494,750 votes. The writer had made 33,123,684 counts
over 8,058,658,313 votes. The difference of 163,563 in both totals comes from
reusing single-site votes in the second pass. It also checked the article lookup
and paragraph boundaries at every position in training.

The shorter comparisons involved 29,722,858 tied records at widths of at least
two. This counts One and Three separately, even when they have the same ending.
The separate tie diagnostic checked 18,318,934 changed pairs in four groups. One
changed 3,440,954 first positions and 4,830,689 complete replies. Three changed
3,530,015 first positions and 6,517,276 complete replies. The score changes
agreed with the ordinary comparison on each group.

At the 4,099-step interval there were 8,190 development cuts with at least three
visible tokens. The raw pass excluded 1,275 with too many sites and 2,058 with
fewer than three supporting articles. All three ledgers agreed on every
remaining cut, covering 4,857 requests and 4,776,689 occurrences of their final
triples. A shared triple is counted once per retained request.

## What to read

All binary fields are unsigned little-endian 32-bit integers without a header.
Use the request order of [the original controls](../files.md#literal-decisions).

| File suffix                    | Contents                                                                                                                                                                                                                                   |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `.one`, `.three`, `.witnesses` | Original eight-field positions and concatenated occurrence lists.                                                                                                                                                                          |
| `.extra`                       | Ten integers per turn. Tie and First origins for One, then for Three, then width, Whole origin and Column origin for Two and for Sites.                                                                                                    |
| `.ties`                        | Six integers per turn. Short Whole, Short Column and first-count-prioritized shorter order for One, then the same for Three. At width one the shorter order stays at the original winner. Priority there uses the Tie entry from `.extra`. |
| `.strong_next`, `.strong_six`  | Seven integers per changed reply in the [shared exchange format](../files.md#checks-after-writing). For next, an omitted position keeps `one_col`. For six, it keeps `one`. An entry holds an entire proposed reply in both files.         |
| `.short_next`, `.short_six`    | The same exchange format from the same bases for Short One Column and Short One Whole.                                                                                                                                                     |
| `.changes`                     | Fourteen integers per changed pair in the order of [the record definition](tie_changes.hpp). Contrasts zero and one refer to One Column and Whole, two and three to Three Column and Whole.                                                |
| `.changes.tsv`                 | Paired [tie changes](changes.md). Counts here concern only changed replies, so the page count excludes pages with no eligible change.                                                                                                      |
| `.widths.tsv`                  | All visible widths, support and ambiguity with both ballots. Only the prompt boundaries, training positions, primary ledgers and separate overlap screen are needed.                                                                       |
| `.totals.tsv`                  | Available denominators, coverage, exact runs, complete replies including earlier End and immediate End proposals.                                                                                                                          |
| `.paired.tsv`                  | Candidate comparisons and primary Three-to-One breakdowns on changes of width. Gains and losses are relative to `base`. The `first_` fields refer to the first changed proposal per article.                                               |
| `.repeated.tsv`                | Sites against Three on cuts where allowing several occurrences on a page gains a position. Where Two reaches at least that width, Sites has exactly two pages. Otherwise it has one. The `_both` groups omit Three's abstentions.          |

The binary origins point to training positions **immediately before** the
proposed replies. Zero denotes silence. Every actual reply reads at most six
spellings from that address plus one, retaining the first zero and stopping
there. Only the seven-integer exchange pads the remaining positions with zero.
The names and families of decisions are in [the selection code](choose.hpp) and
[their plan](controls.md).

The [width table](widths.cpp) includes silence at width zero. `at_start` means
the entire **visible** prefix matched. The matching training positions can still
lie inside a paragraph. Among answers, `single`, `repeat_one_page`, `two_pages`
and `three_plus` partition the possible support. `within_page` marks any repeat
on a page, even when many pages supply the suffix. For each ballot with at least
two sites, `same` means all agree, `unique` means a single leader with dissent,
and `tie` means at least two leaders. `column_tie` counts ties at any step in
the Column vote. `first_differs` and `reply_differs` compare Column against
Whole at that same width.

The [exchange check](check_exchange.py) runs the [shared scorer](../score.cpp)
on all four sparse files, recovers the omitted positions and compares the totals
for each horizon in both panels. The [change reader](tie_changes.cpp) uses the
catalog to recover exact votes at every shortening. The separate
[scorer](tie_scores.cpp) only then sees the author’s continuation. It checks
that the changed-pair counts agree with the original score differences.

## Earlier article openings

The historical run reuses the earlier encyclopedia index and its
one-paragraph-per-page convention. Its temporary measurements live separately
under `tmp/symbols/prose/literal/earlier/`. The replay checks
[the previous Three ledgers](../../recurrence/suffix/README.md) if those
measurements are available. Use `--check` on `prior` to compare existing binary
files without recreating them.

```sh
python3 -m ai.training.prose.literal.prior dev
python3 -m ai.training.prose.literal.prior test
sha256sum -c ai/training/prose/literal/earlier.sha256
python3 -m ai.training.prose.literal.confirm dev --earlier
python3 -m ai.training.prose.literal.ties dev --earlier
python3 -m ai.training.prose.literal.compare dev --earlier
```

All 3,180,410 prior development and 3,154,827 prior test decisions matched on
widths, occurrence and page counts and both continuations. The previous trial
also recorded full winner evidence on 274,823 development and 271,011 test
openings. All the overlapping origins, counts and tie indicators matched.
