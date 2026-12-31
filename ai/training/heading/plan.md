# Decisions before writing on the test articles

This record concerns the [article split](../corpus/articles/README.md) in this
experiment. Training and development observations, including several generations
of the writer, informed the choices. We also checked aggregate recognition of
marked rows in WikiText including a pool selected by title from development and
test. The corpus builders have reported repetition rates in the test articles.
No test article completions from this study were used to choose the rule.
[These checksums](before.sha256) identify the working files and training tables.
They are a reproducibility record within one project, without external time
certification.

## Three primary comparisons

1. **Which short paragraph comes next?** Check whether aligning on the previous
   short paragraph together with a Collection in the lead beats the previous
   paragraph alone, lead alone and lead cues moved between articles. Require the
   exact entire spelling. Score every true continuation regardless of support.
   Report first and later openings separately. At the first opening the previous
   symbol is Start, so the combined rule and lead rule coincide.
2. **What follows our proposed paragraph?** Use its spelling as the next origin
   and compare with staying at the old origin. Require the first three tokens of
   the long follower. Score separately on the words alone and on having both the
   short paragraph and three words exactly right. Development suggested opposite
   directions on these measures. Retain misses on impossible spellings and
   failed substitutions. Repeat using the actual short paragraph as an origin in
   a separate diagnostic.
3. **Should we stop?** Check all positions including End. Compare (a) first
   deciding whether there is a continuation, then which one and (b) letting End
   compete with each complete spelling. Count correct decisions, correct
   complete replies including End, the number of nonempty replies offered and
   how many hit. Always report the number of real continuations and endings.

The unit for paired accounting is the article. On each primary continuation
comparison count wins and losses by position and by the sign of the sum of
differences on a page. These describe this split. Repeated article structures
and topics can still carry dependencies across pages.

## Openings and rules

The test position is either after the lead or just after a short and long pair.
Take every **nonleading line of one through six tokens immediately followed by a
line of at least twenty tokens** as a pair. This is a supplied operational
criterion. It can include lists, markup and short prose. Other text between
pairs is skipped. End means no further pair. Also count exact immediate raw line
completions without skipping. The writer gets at most the first 32 tokens of the
lead, previous short line ID or unknown, and number of previous pairs. It
receives no future words, title, length, or candidates.

[The training passes](prepare.py) use the whole training split. Keep case and
punctuation as tokenized. A short line can be proposed if observed in a pair on
32 or more pages. A cue is a contiguous pair of ASCII alphabetic tokens present
in the visible lead on at least 128 pages. Use the first occurrence of each
recognized short line on a training page as an origin. Start occurs once per
page. Unknown origins pool all later positions. The primary rule takes the
largest single share for an answer among the matching columns with at least 16
continuations, breaking ties by larger denominator then commoner cue. If none
qualify, stay at the previous line alone. For End decisions include all
observations in the denominator. Keep answer spellings outside the inventory in
the denominator. Resolve spelling ties by global support then lexicographic
order. [The writer](writer.py) details the rules.

Record body openings as one or three literal tokens and as one or three tokens
where each Mass also seen in the lead is represented by its first such position.
Keep forms with at least four occurrences. The new origin is the proposed short
line with a fresh choice of matching lead column. Also try selecting both parts
as one Collection, or keeping just the proposed line and its original column
while reading the following words.

## Checks and extensions

- Compare the modal spelling for first and later places, ordinal up to a cap of
  eight, the opposite direction, eligibility restricted by a long follower on at
  least half the pages containing the line, and minimum continuing support of
  four and 64. Rotate the lead within the exact previous ID and depth,
  cyclically in digest order, keeping singletons fixed. Keep each original
  position in the denominator.
- Report the score when the lead and following long line each avoid a complete
  case-folded training repeat and an exact span of at least 32 tokens. This
  condition uses the [corpus comparison](../corpus/articles/positions.md) for
  scoring only. Also check whether exact heading and body openings were seen in
  training. Use the whole heading and body combination and, separately, the
  case-folded three-word opening anywhere in a training paragraph.
- Feed back proposed paragraphs without seeing any actual continuation for the
  first two and three steps. Require exact order and measure whether the full
  ordered triple occurs contiguously anywhere in the training sequence of pairs.
  For the last step alone also compare receiving the actual previous line.
- In a separate experiment hold the short line fixed. Locate an initial
  Collection using the eight pivots from
  [the boundary experiment](../boundaries/README.md) on the training sample.
  Permit moving a word only inside that interval. Compare absolute positions
  with positions from its end. Also rebuild from a fixed two-token interval and
  one continuing through capitalized tokens, and change only the test endpoint
  to two tokens. This follows an observed development error involving a shorter
  name.
- Assess transfer to marked sections in the 488 WikiText articles with a title
  matching a development or test title and no matching training title. Score all
  marked headings, using the initial prose and previous marked heading. The
  older snapshot can share material with the source and serves as a diagnostic.

## Masked reading of disagreements

After writing, consider continuations meeting the no-repeat condition above
where the previous line is Start or recognized and the combined, previous-only
and rotated rules each give a nonempty reply. Require different combined and
previous-only replies. Take 64 first positions and then 64 later positions from
distinct pages, ordered by the digest of `heading-review/{page}/{cut}`. Keep
even cases where neither reply is exact. For each compare the combined reply,
previous-only reply, rotated reply and source line with the actual following
paragraph opening. [The rubric](rubric.md) and [packet maker](readings.py)
define this check.

Use two independent rounds of ten fresh agent sessions, one reader per displayed
variant per round, with at most one variant of any article per reader.
Deduplicate identical displays. Treat both readers finding a broad or specific
fit as a pass and report separately when both find a specific fit. Count every
uncertain grade as failing. Disclose disagreements and scores where neither
method exactly matched the author. No grades enter any table used for writing.
These are same-family machine judgments of an enriched sample. They cannot
establish general reader preferences.
