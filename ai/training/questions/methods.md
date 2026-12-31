# What the procedures assume and observe

This is an experiment extending
[Similarity from Symbols](../../symbols.md#alignment-of-collections). We chose a
task, two terminal marks, a family of allowed alignments and ways of selecting
among witnessed positions. Those choices matter. We supplied no list of moving
words, suffix replacements, inflected forms, parts of speech or grammatical
analyses. The procedures never read writer answers to generate a proposal or
collect positions. We used development references to choose rules and examined
errors from each previous panel to design later experiments.

## Sources and review

The [Tatoeba preparation](../corpus/tatoeba.md) assigns a whole connected group
to a split. It groups punctuation-insensitive duplicates, direct links and
shared translations in the supplied languages. This experiment uses no links as
observations. For a row to qualify we require 3–20 words plus `.` or `?`. Words
must be alphabetic after removing apostrophes and hyphens attached to words.
Case is folded for learning and comparison. Keep distinct word sequences once
per End mark in training.

[panel.py](panel.py) ranks by the SHA-256 of `questions/` followed by the
decimal ID. Within a held-out group the lowest ranked eligible row wins
regardless of mark. Then take rows in that order separately for each mark.

| Split       | Eligible . | Eligible ? | Group winners . | Group winners ? | First sample per mark |
| ----------- | ---------: | ---------: | --------------: | --------------: | --------------------: |
| Development |    157,410 |     19,069 |         130,149 |          15,680 |                    80 |
| Test        |    155,793 |     18,735 |         130,831 |          15,357 |                   240 |

Two agents wrote development references, one per row. We inspected development
errors before fixing the [first test](plan.md). The final development tally was
69/76 and 36/38. For the four initial test panels, twelve AI agents supplied two
separately written references per row in batches of 80. The agents saw only the
[instructions](guidelines.txt), IDs and English inputs for their batches. They
could see the earlier batches they had themselves answered. They shared a model
and may share biases. We had no independent human judgments.

The writers preserved the proposition, tense, speaker and explicit negation in a
direct yes/no question or its corresponding statement. They marked unconvertible
rows, including information-seeking questions, with a dash. They could differ
about requests, fragments, emphasis and the changes needed to preserve a
proposition. [score.py](score.py) requires the exact sequence including End
after tokenization and case folding. An alternative phrasing or abstention earns
no exact match. Compare the resulting string with the SHA-256 references in the
four initial panels ([first](test.tsv), [disagreement](challenge.tsv),
[revision](revision.tsv), [fresh](fresh.tsv)). These keep the original IDs for
retrieval. Run `panel dev`, `panel test` or the corresponding follow-up module
to prepare new reading sheets under `tmp/symbols/questions/`. To replace
references with a new review, put answers beside the sheets with `-a` or `-b`
appended before the extension and run that module with `--collect`.

The primary columns in each score file are `all`, `output` on all rows, `agreed`
on a specific nonempty answer, `tried` among those, and `exact` among those.
`primary_only` counts answers correct only with the original full `again` rule
and `alternative_only` the reverse. `rejected` means both writers declined, and
`false_offer` counts proposals on those. The last four columns give counts
against each writer separately. In development and the first two authored probes
the sole reference occupies both columns. The [combined replay](replay.tsv) is
exploratory.

### Further writing panels

Across the eleven dual-writing panels there are 10,640 prompts. This includes
deliberate interventions, different versions of the same request, and
opportunities selected for a specific difficulty. The
[family readings](sense.tsv), [order](order.tsv), [omission](omission.tsv) and
[position](slots.tsv) comparisons separately cover 2,031 sets of three
alternatives with two readers each. These counts describe the amount of review.
They are unsuitable as a pooled accuracy denominator.

The [transfer](transfer-plan.md), [family](family-plan.md),
[conditions](conditions-plan.md), [internal changes](separate-plan.md),
[orders](confirm-plan.md), [insertions](insert-plan.md) and
[competing alignments](support-plan.md) panels use the same exact comparison.
Their separate plans describe the later observations and interventions. Starting
with `repeat`, reading sheets used the first 12 hex digits of a digest of the
study name and prompt ID to obscure the source and arm. The
[location pairs](location.tsv) have two blind references per member, as do the
corpus interventions. Separate ratings of variants measure acceptability and do
not enter the exact comparison. The [omission test](omission-plan.md) compares
three complete proposals on previously used inputs. The
[three positions](slots-plan.md) use the same reading procedure on new inputs.

In later score files the same two difference columns compare each method to
`base` for family, `oriented` for repeat, `frozen` for separate, `previous` for
confirm, `earlier` for insert and `broad` for support. The
[insertion pairs](insert-pairs.tsv) compare against `once` instead. Some of
these score tables append a column giving the number of changed predictions on
**all** sampled inputs. Audits also test proximity to training forms, membership
in earlier panels, and whether both members of a pair stayed in distinct writing
blocks.

## Direct alignments

[discover.py](discover.py) looks for `A X T .` opposite `H A Y T ?`. A is 1–4
words and T is at least one word, both identical in the two rows. H is one word.
X and Y may each be a word or absent. X may also be the apostrophe and attached
letters on the end of A. For a pure insertion count the shortest A once. Skip X
equal to Y when both are present. The search finds 124,209 contrasts. The two
IDs remain in each local record.

1. When X is H and Y is absent, H has changed sides. Count 2,436 such witnesses
   involving 34 distinct H. For the main rule, accept H when at least one A has
   exchanged places with it and with another H. This leaves 42 such A and 33 H.
   The item with eight examples that drops out is `what`. In four cases a word
   with just one or two witnesses enters the set. These are `might`, `shall`,
   `must`, and `wouldn't`.
2. When X and Y are both absent, 368 of 837 insertions begin with `do`, the
   leading Mass. When both are alphabetic, remove the longest common initial run
   of at least two letters. Among pure deletions witnessed on at least five
   distinct original spellings, keep the H with the most such spellings per
   ending. The results are `s` and `es` with `does` (62 and 5), `ed` and `d`
   with `did` (46 and 20).
3. For each H discovered by deletion, require the strongest Y given X and H and
   the strongest X given H and Y. Break tied counts alphabetically. Require at
   least three examples and the same initial letter, or ten examples when the
   initials differ. There are 47 retained forward entries. Insert in descending
   support, then alphabetical order, keeping the first entry for each forward or
   reverse key separately. The two lookup tables need not be exact inverses.

## Revisit statements

[reuse.py](reuse.py) searches again with the learned H as the start of K. It
compares `A X T .` with `A K Y T .` for alphabetic unequal X and Y. Require K
itself to be a mover and X and Y outside the mover set. Apply the same
reciprocal selection anew. Keep existing entries. This yields 100 forward and 99
reverse entries. Of 113,582 initial contrasts before these filters, 103,138
contained `didn't` or `doesn't`. Only five contained a K outside the mover set.
Dropping that condition (`broad`) leaves the same entries in this corpus. The
more informative control, `same`, requires K to equal H.

Independently, find 20,019 contrasts between an apostrophe ending on A and a
separate mover immediately after A in otherwise identical statements. First pick
the most frequent expansion seen with the same following word, then the pooled
choice if seen at least three times in total. Fall back to a direct question
contrast, preferring expansions ending with the attached letters and requiring
at least three witnesses for the selected expansion.

## Choosing a transformation

[run.py](run.py) prefers the longest witnessed opening that has exchanged
positions with at least two Masses. Otherwise, when asking, scan for the first
supported attached word, mover or retained spelling change. Failing those, use
the first weaker attachment or supported letter deletion. The scan can pass four
words on new text. The fallback in both directions is the opening of up to four
words most often followed by a frequent mover as a fraction of uses. Require
three such positions. Use one word if no opening qualifies. For these supporting
counts a frequent mover has three direct witnesses.

For a plain mover, compare the direct evidence at the next unchanged word for
three possibilities. Move X, change its spelling as well, or retain it and
prepend the leading insertion. For an independent spelling change prefer the
exact pair, then a supported shortening. At least two letters must remain. The
shorter spelling must occur after a frequent mover more often than the original,
or have at least four letters and occur somewhere. Prefer more occurrences after
movers, then more total occurrences. Otherwise prepend the leading insertion. In
reverse, remove the leading insertion, use an inverse pair or the most frequent
attested extension for a deletion head, or place a known mover after the chosen
opening. Abstain when none applies.

[study.py](study.py) records all the controls. The first pass is `joint`.
`direct` omits the comparison at the next unchanged word. `move` attempts the
exchange alone. `plain` adds attachments and simple insertion. `suffix` allows
letter changes, `exact` allows exact spelling pairs and also compares the next
unchanged word when interpreting a mover. Membership in a mode also affects the
boundary search. These are procedure comparisons. `first` forces a one-word
opening and `ratio` uses only the fallback. `raw` substitutes the frequency
criterion for membership when moving the chosen word. Boundary search still uses
the shared-opening evidence. `literal` totals witnesses for complete opening
replacements that produce the same output. `again` adds both second searches,
`attached` only the joined-word search, `oneway` drops reciprocal selection, and
`first2` and `raw2` rerun the named controls on the second pass. `roundtrip`
keeps a proposal only if applying `again` in reverse recovers the input.

## Interpretation and checks

- The spelling changes and the short location tests are experimental hypotheses
  built on the paper. A contrast does not identify a proposition or prove two
  words have the same Meaning.
- The [review of disagreements](followup.md),
  [nested openings](revision-plan.md), [fresh position test](position-plan.md)
  and [scale study](scale-plan.md) each explain which observations had already
  been seen. A changed denominator changes the question.
- [audit.py](audit.py) checks for repeated held-out groups. It compares
  normalized inputs and exact proposals against **all** training rows. It checks
  exact contents anywhere inside a longer row and whole rows within one
  insertion, deletion or substitution. A changed beginning ends after the first
  word of the longest retained suffix, with a minimum length of three when
  available. A near match may still reflect a real operation.
- The [controlled changes](changes.tsv) and [nested pairs](series.tsv) are
  original AI-authored probes. Four writers supplied those sets, two per set.
  They are small, structured interventions. Repeated vocabulary and paired forms
  make independent-trial interpretations unsuitable.
