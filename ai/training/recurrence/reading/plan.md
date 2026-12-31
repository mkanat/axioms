# Does this spell the same thing twice?

In [Similarity from Symbols](../../../symbols.md), two occurrences with the same
Mass can have different Meanings. The [writer](../write.cpp) proposes returning
an opening word or Collection `X` within the next six positions. We ask three
separate questions.

1. Does the resulting text read naturally and fit the visible context?
2. Where both occurrences are visible, do they name the same thing?
3. Can we find this actual arrangement of Masses later on the same page?

This protocol follows a development pilot. We fixed the test sample rule, reader
tasks, scoring and checks before selecting test pages. Other studies in this
repository also use these sources.

## One cut per article

Use the [recorded openings](../ledger.py) from the English Wikipedia
introductions. Take every [occasion](../policy.py) where the winning Move
proposal has a slot for `X` and at least two training sites voted for the whole
proposal. For each page retain the smallest SHA-256 of `position/{page}/{cut}`.
Rank pages by a separate SHA-256 of `article/{page}`. Use page IDs as written
and the decimal count of visible tokens for the cut.

- The primary test takes the first 512 pages or all if fewer.
- From the remaining pages take up to 192 where this already selected proposal
  received **more than half** the votes of all sites at the chosen alignment,
  including those without a return. Score separately. A majority can mark a
  formulaic opening or a small comparison set.
- Do not select on what the author wrote, any other writer's answer, agreement
  between writers, overlap with training, title or readers' opinions.

The [selector](panel.py) uses one vote per training site, which can include
several sites from the same article. Outcomes across pages can share training
witnesses and formulas. Results describe this selection.

## Compare five continuations of the same opening

- **Move** replaces the returning Collection in each contributing training row
  with the visible opening `X`. Vote on the whole continuation, keeping slot
  positions distinct from literal words.
- **Suffix** uses the most frequent whole continuation of the longest visible
  suffix observed on at least three training pages. This is `end_whole`.
- **Literal** uses the same two anchor Collections as Move and takes a vote on
  the unchanged training continuations.
- **Donor** takes the original continuation of the first row supporting the
  winning Move proposal. Undoing that one substitution keeps both flanks
  whenever both versions fit. Different widths can change how much we see of the
  second flank. Report equal widths with uncut returns separately.
- **Author** gives the original continuation.

Allow both an unfinished phrase and early paragraph End. Show the full visible
opening and all six positions up to and including End in case-folded spelling.
Explicit End can stand alone. Keep punctuation and spaces from tokenization.

## Two different readings

Ask fresh AI agent sessions to read anonymous [sheets](deal.py), using only the
given rubric and displayed text. Send no method name, training witness, page ID,
held-out title or other continuation for that opening. Each distinct display in
a task gets one reading in each of two independently ordered assignments. Share
votes for identical displays. Spread alternative continuations across different
sessions. Order openings, allocate sessions and order each sheet by separate
digests. Store packet, local number, first 24 hex digits of the display digest
and grade. The [replay](ratings.py) must recover every assignment and vote.

1. **[Local fit](fit.md).** Use 48 sessions per assignment. Show all five
   continuations unmarked. Neither the instructions nor the sheet mentions a
   return of `X`. Require two A grades for a natural and locally plausible
   continuation. Allow A or M from both readers for grammatical form. The two
   main comparisons count gains and losses of acceptance for Move against Suffix
   and Donor. Retain ties and unusable displays in the denominator. Show the
   range of paired differences after dropping every page touched by any one
   session, in turn.
2. **[Reference](role.md).** Use 16 other sessions per assignment. Mark the two
   occurrences of `X` when the whole return appears in Move. Where the author
   repeats `X` in full within the displayed continuation, mark that first return
   too. Judge what the two expressions containing the marks refer to. Keep
   agreement on the same thing, distinct linked things, apparently unrelated
   things, no identifiable reference, insufficient text and reader disagreement
   separate. Cross with the unmarked acceptance test. Compare author roles
   descriptively since only some authors repeated `X`.

All agents share an underlying model, can recognize styles and may recall the
text. This is a check on local readings. No human annotations or fact checks are
implied. No judgments enter training or generation.

## Planned checks after selection

The [score](score.py) counts exact recovery of the author's available positions,
including an early End. Check clear vs flagged introductions under the existing
[overlap screen](../../corpus/articles/README.md). Clear means no entire
introductory row or 32 contiguous tokens duplicated anywhere in training
paragraphs. Check complete six-token Move outputs absent from both the visible
prefix and every training paragraph. Score partial returns separately. To
determine if the author repeated `X` in the six positions, allow a complete
return **beginning** within them even if it finishes later. Inspect the subset
with no such author use, a clear introduction, a new Move continuation and a
fully shown return. Also report majorities and the first case per pair of short
anchor Collections in the respective sample.

Use the same selected cut on **every** qualifying page for two further checks.

- [Hidden title](title.py). Classify `X` as the whole title, a strict prefix of
  it, longer with that title at the start, or other. Preserve punctuation and
  disambiguators. Compare title matches to all nonmatches and to strict prefixes
  separately. For each title match, average the outcomes of all controls of the
  same width, return offset and majority status. Repeat requiring the same first
  two tokens after `X`. Keep a comparison only where controls exist. Compare
  actual returns and exact replies of Move and Suffix. For the blind panel also
  report readings with the whole title and a title prefix.
- [Later use](reuse.py). Search all other paragraphs of each page for the exact
  six tokens, never crossing a row or counting End. Check occurrences absent
  even from the entire introduction. Count those with at least two alphabetic
  tokens outside the moved positions. Separately, where the next token `Y` after
  the proposed `X` is visible and alphabetic, look for `X Y` in later
  paragraphs. Exclude pairs already present in the visible prefix. For each
  page, compare with using `Y` from another eligible page of equal width and
  offset. Require the alternative pair to be equally new on the receiving page.
  Average over eligible pages, retaining repeated values of `Y`. Sum the
  fractions and compare to hits on the same pages with available controls.
  Repeat with the first two tokens after the opening `X` held fixed, and with
  novelty relative to the entire introduction. Check all and clear pages. Also
  tabulate later use for accepted and other Move proposals in the two panels.

## Pilot

The development writer made 19,307 qualifying proposals on 7,682 pages. We took
the first 48 after the same one-cut procedure. Of 222 distinct unmarked displays
and 45 marked ones, readers agreed on 215 and 41 grades respectively. Twelve
unmarked and four marked sessions supplied [fit](dev-fit.tsv) and
[reference](dev-role.tsv) judgments. Both readers accepted Move 20 times, Suffix
24, Literal 19, Donor 17 and Author 48. Among 40 full Move returns, ten read as
naming the same thing and 21 as naming distinct linked things. Only one of the
48 proposals had a majority.

We also examined later occurrences and title contrasts in development. Of 23
Move replies found in the later text and absent from the whole introduction, ten
contained at least two alphabetic tokens outside the moved positions. Exact Move
recovery occurred in 190 of 2,670 whole-title cases and 358 of 2,854 strict
prefixes. Among 1,480 new `X Y` pairs absent from the introduction with
alternatives preserving the two following tokens at the opening, 51 occurred
later against 49.58 expected. These observations motivated secondary checks.
