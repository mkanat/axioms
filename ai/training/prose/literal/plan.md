# Literal alignment before the full development run

The [paper](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
asks which Masses occupy positions that satisfy several given relationships at
once. Here the relationships are all to the left of a cut. We keep only rows in
which every required relative position occurs together. The source of a row can
be any training paragraph. A paragraph can supply several rows at different
origins.

This is a control for what **literal positional agreement alone** can buy on the
[new corpus](../files.md). Repetition can come from quoted material, templates,
closely related pages or multiple passages on one page. A win here alone cannot
establish that two spellings have a similar Meaning.

## Through the open position

1. Give each nonempty prefix a separate turn. Put its last visible Mass at
   position zero. Do not reveal remaining length or the page name. Use only
   spellings in that prefix and [training positions](../../completion/index.py)
   when writing. An unknown spelling cannot match End.
2. Keep the longest contiguous alignment ending at zero supported on at least
   **one** training page. Independently require at least **three** training
   pages. There is no fixed width. No position may cross the paragraph boundary
   on either side. A missing last Mass or insufficient support produces silence.
3. At that width, every occurrence contributes once, including several
   occurrences in the same paragraph. Take six positions or stop at the first
   End, whichever comes first. **Whole** takes the most frequent complete
   continuation. **Column** takes the most frequent first Mass, retains only
   rows with that Mass and repeats with each successive column. Break each tie
   by the earliest training occurrence supporting the choice. End is a vote,
   silence is a miss.
4. Preserve the [full ledger](../files.md#literal-decisions) and the optional
   short occurrence lists. The 256-site limit on the lists has no effect on
   which votes enter either decision. The list and every count are recoverable
   from a visible prefix without consulting another request.

## What to compare

Count correct next positions including End, exact runs of two, three and six
real tokens when available, and exact complete replies through position six or
earlier End. The principal contrasts are next with Column and six with Whole.
Compare One with Three on the same cuts. Show changes, paired gains and losses,
article-level directions and cases with a large run of shared prose screened
out. Screening belongs to evaluation alone.

Before looking at held-out results, examine how often extra matching positions
trade against having more pages in development. Break out width gained, repeated
sites on the same page, votes for the preferred first Mass or complete reply,
and ties. Probe two-page and three-occurrence requirements separately to
distinguish recurrence within a page from recurrence across pages. For a tied
whole count, try the larger first-column count next. Also reverse these
priorities, then take the earliest surviving site in either case. Report any
decisions informed by development separately.

## Checks

Before full-scale writing, compare the complete records and occurrence lists on
invented paragraphs and an independent small corpus against a direct scan of the
training text. Replay Three on the earlier
[encyclopedia openings](../../recurrence/suffix/README.md). Keep that historical
comparison separate from this held-out test. Check the larger ledgers directly
against the positional evidence as well.
