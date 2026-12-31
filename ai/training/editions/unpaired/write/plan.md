# Writing from recovered correspondences

## Question

Can relationships discovered in two separately presented Collections support new
continuations that recur in a third set of passages?

The [paper](../../../../symbols.md#a-recursive-process-for-learning) asks how
far learning can get without any starting associations of Meaning. We start from
two inventories of English renderings and the upstream pairing procedure. A
proposed pair of passages provides a **hypothesis** about Meaning. Within those
passages, literal Masses supply positions from which to observe changes in
neighboring Collections. Corresponding intervals suggest additional ways to
align passages. Recursively, those new origins can change the collection of
available exchanges. At writing time the exchanges may have different lengths on
each side. Writing one changes the columns available for writing the next.

## Fixed procedure

Use the [same interval alignments and writing rules](../../write/procedure.md)
as in the earlier paired study. Its proposals include the exact tie rules,
minimum counts and limits on the length of intervals. They are our operational
choices for testing the paper. Do not fit any new rule to an edition. All
observations available to the [writer](program.cpp) come from the supplied file
for that one condition. Neither vocabulary nor observations persist across
conditions. The caller supplies no separate dictionary of Meaning, alignment of
any smaller interval or row identifiers.

For a new passage, give the full source and a target opening. Write without
being given choices. Every opening is a different request. A completely
independent request gives the empty opening, so the writer must produce the
entire target and decide where it ends. A second long request gives exactly six
positions. At both of these lengths all seven writers continue through End.
Elsewhere retain up to the next six positions. In all cases the writing process
has access only to the source and the actual visible or already written target.

[The interface](interface.md) specifies formatting, exact endpoints, all seven
writers and book-level comparisons. Training columns are sorted separately to
remove pairing information in the two unpaired controls. Copy inherits Strong's
initial placement. Align, Loose and Pivot use a literal placement that does not
depend on a learned pair. Loose can change spellings and Pivot can change them
in response to the developing target. Limited keeps Strong through its first
change, then copies. Seed removes both rounds of added alignment origins while
retaining the same writing rule.

## Comparison

Use the two old directions between Basic English and Young's Literal on the
development books to check the interface and scoring. Neither provides fresh
evidence. Reserve the new editions until the coordinated freeze. Use both
directions between the new editions, then both directions between each new
edition and each of the two old ones. The latter eight are transfer checks on
partly familiar material. Report them separately from the two entirely new
directions.

The [common cohort](../cohort.py) and [pairing controls](../controls.py) define
training conditions. Keep the same requests for all of them. Score all the
following files with no selection on results.

| Training conditions                                                                           | What to compare                                                                         |
| --------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| first, second, third, topic, opposite, rotate, divide, unused, forward, order, words, letters | Anonymous alignments supplied by the discovery procedure                                |
| shuffle, nearby, equalfirst, equalsecond, random                                              | Broken associations and matched-size controls                                           |
| oracle, source, target, verified, quota                                                       | Full editorial pairing and reference-based checks on the effect of selection and errors |

The focus is **second with Strong**. Read gains and losses against broken
associations preserving the exact two inventories, especially shuffle and
nearby. Compare the alignment and word-substitution controls on the same rows.
Compare against oracle to see what editorial associations add. Its different
training size and coverage also matter. Paired comparisons with the other
reference conditions, and equalfirst against equalsecond, help separate these
possibilities. The [common comparison](../report.py) owns the pooled estimates.

Inspect raw and hard six-position successes. A hard success requires a clear
passage, a novel ordered six and at least two lexical spellings absent from both
visible parts. Also inspect whole renderings from Start, changed ones, and
complete continuations given six positions with at least six remaining. Always
include the End decision in a complete success. Use every nonempty opening
including stops for the first-position check. Inspect new lexical words
separately to reduce automatic credit from shared spelling.

Count books, directions, requests, paired gains and losses. Openings overlap
within passages, and the same passage can recur in several directions. Raw
counts are descriptive. Exact wording is a stringent, narrow test. A paraphrase
can miss at the first position and a successful local exchange can appear in a
sentence that has lost a central distinction.

## Integrity checks

- Compile a standalone process. Send only training pairs and a stream of
  requests through the documented interface. Require unambiguous terminal
  symbols and deterministic choices. Discard new query vocabulary after every
  response.
- Record the input and forecast digests before scoring. Run every direction of a
  phase before examining that phase's scores. Check the full coverage and
  ordering of requests against the scoring files. Count different answers even
  where both miss the desired reading.
- [Tests](test_write.py) cover controlled transformations, reconstructed
  openings, unpaired marginal invariance, request order, early and late stops
  and paired gain signs. [Legacy comparison](legacy.py) checks all shared fields
  against the separately issued full-pair development forecasts, with
  multiplicity. Additional checks are performed independently.
- A [separate study](resume/plan.md) feeds generated words back to the same
  writer. No decision there can change the main forecasts or comparisons.
