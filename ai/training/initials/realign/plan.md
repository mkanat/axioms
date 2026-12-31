# Which words supply the letters?

This plan follows exploration on training and development, including the
observed cycle and the strong literal `of` comparison below. It precedes this
study's test predictions, test readers and test scoring. The parent
[initials experiment](../plan.md) already used the shared test articles and its
aggregate results are known. This is a prospective check of new readings and
changes to an existing writer on that material. The
[witness plan](witnesses/plan.md) and [mark update](marks/plan.md) set out
separate checks.

## Evidence and claims

[Similarity from Symbols](../../../symbols.md) describes alignments by Mass and
by Mobility, treating a Collection as a unit, changing the origin, and
reciprocal revision of proposed Meanings and positions. Here the observable
Masses include the words and the letters inside words. We compare complete sets
of signed positions occupied by contributing words, relative to `(`. We then
move to the putative name and to the short spelling to ask about a possible
common referent. An attested interval supports a particular name. It need not
settle which words supplied letters or establish the referent. The choices below
about windows, ranking, signs, splits and feedback are experimental
implementations.

- **Main boundary check.** When another author encloses the longer name in
  `S ( L )`, can a column learned only from unique alignments (**single**) place
  its beginning more often than the nearest legal position (**near**) in
  `... L ( S )`? Use all exact unique training Reverse witnesses in the
  [witness study](witnesses/plan.md). Repeat excluding the label and witness
  pages from the position counts. Also compare with an independent title.
- **Main word check.** Compare **single** with **near** on all contributing
  words jointly where both masked readers give the same definite list. Report
  the boundary separately. Expect gains over near, especially around `of`. For
  both checks compare with `of`, capitals and general omission controls. A
  result that disappears against one word, or outside initials beginning in O,
  is weak evidence for learning a more general relation.
- **Feedback.** Compare **cross** with **single** on both readings. Then test
  **later** against **cross** and the preceding phase of the observed cycle, and
  **forward** against **fresh** on distinct successive sources. Expect little
  additional change. Compare cross with recounting direct choices.
- **Writing.** Compare **cross** with **near**, **of** and **keep** on the first
  two positions after every `(` using the parent Prefer rule, and on complete
  expansions after every `S (`. Check one position, other triggers, both phases
  of the cycle, and spelling and occurrence reuse. Expect far fewer changes than
  in alignment. Check if writing the reverse passage helps when a literal
  continuation was never supplied.

These are paired comparisons on fixed collections, with overlapping subsets and
controls. Report counts including denominators, gains and losses. For the
position and initials comparisons show page balances, and for expansion the
range from removing one affected spelling. The same page, name, acronym or
passage may recur. Small differences among many choices are descriptive.

## Reading at a new origin

Use the [whole-article split](../../corpus/articles/README.md) with the
[original openings](../plan.md). Let `S` be one ASCII uppercase token of two
through seven letters immediately after `(` and immediately before `)`. Take all
ordered subsets of the last ten tokens before the opening mark in this
paragraph, with the final token required. The initial ASCII letters of the
selected words, uppercased, must spell `S`. Encode a choice by 1 for selected
and 0 for intervening positions from its first through last word. Include every
row with at least two choices, even when they differ only internally. A
candidate name `L` is **all** words between those boundaries, inclusive.

- **Near** reads backwards, taking the nearest possible word at every step. This
  order breaks ties. **Far** chooses the earliest start and reads forward as
  early as possible through the required last token. **Caps** maximizes
  contributions beginning in uppercase. **Of** minimizes contributions of
  literal lowercase `of`, a development control prompted by repeated O wins.
- From rows with a unique path count each interior word as retained or omitted.
  Mark spellings with at least ten omissions and more omissions than retentions.
  **Keep** avoids selecting as many such words as possible. **Both** breaks its
  ties by caps.
- Align on the open mark in training. For the last eight preceding positions
  retain the parent signs for ASCII uppercase or lowercase initial, other tokens
  and paragraph boundary padding. Mark a separate sign for a marked spelling
  with an ASCII initial. Count complete bit strings by this eight-place
  Collection of signs. **Single** counts only unique-path rows. Choose the most
  frequent _permitted_ string at the longest matching suffix of signs with any
  permitted witness, shortening down to zero and using near if no witness.
  Uniqueness under these rules does not imply a true abbreviation.
- Controls use no signs (**global**), case alone, four signs, exact eight signs
  without shortening, reversing the preceding signs at application except
  padding and final neighbor, or counting each distinct combination of full
  signs, bit string and short spelling just once (**spellings**). Recounting
  under **use-near**, **use-keep** and other `use-` columns adds every ambiguous
  row once with its corresponding direct choice.
- Assign entire training articles to 0, 1, 2, 3 by the first byte of SHA-256 of
  `letter positions/` followed by the decimal page ID modulo four. **01** and
  **23** learn unique paths and marks in those groups only. **OtherS** learns
  only from unique paths for other spellings, including its marks. Split by
  parity of the first byte of SHA-256 of `letter label/` followed by `S` and use
  the opposite half. **OtherS01** also restricts to 0 and 1. These restrictions
  reduce support.

## Reciprocal steps

A proposed alignment associates a particular Collection with the spelling. Ask
whether adding those provisional associations to the position record helps to
align the next articles. Never count a row twice in any one table.

1. **Once** assigns every ambiguous training row using single, then recounts all
   rows. Other unique rows on the same training page can help.
2. **Cross** assigns ambiguous rows from 0 and 1 using only the unique evidence
   and marks in 2 and 3, and conversely. Recount for evaluation with the pooled
   unique-path marks. For **later** repeat simultaneously with the opposite
   half's previous provisional rows plus its unique rows. Keep each half's
   original marks fixed. Replace prior assignments. Stop at the first exact
   repeat of all ambiguous choices or twelve passes. Compare both phases of the
   period-two sequence seen in training, passes 7 and 8. Feedback can reach its
   own source on these later passes.
3. **Forward** uses marks from 0 throughout. Read the ambiguous rows of 1, then
   2, then 3, using unique and previously assigned rows only from earlier
   groups. **Fresh** uses only unique rows in the same earlier groups for those
   decisions. For evaluation both recount all unique rows and ambiguous rows of
   1, 2 and 3 once each. Group 0 supplies no provisional assignments.

## Boundaries and internal positions

The witness study checks both orders of written text and disjoint source
articles, with its [development sensitivity](witnesses/sensitivity.md).
Separately, on ambiguous starts match each whole candidate against full article
titles in training and the query split after Unicode case folding. Require one
unique width. Break out the query article's own title and the first occurrence
per pair of short spelling and folded name. A coincidental title or a leading
article can mislead this check.

For the [reading task](readers.md) take the lowest hash per distinct `S` over
all ambiguities in test. Hash the literal string
`letter evidence/test/row/column` with zero-based decimal numbers using SHA-256
and keep its first sixteen hexadecimal digits. Two fresh AI reader sessions per
item see only the ten numbered preceding tokens or fewer at paragraph start, the
abbreviation in parentheses and up to four next tokens. Assign packets of at
most 84 by sorting on the digest of side `a` or `b` followed by the key.
Separate the two readers in every case. Hide proposed readings, titles, other
readers, controls and scoring. Permit format and literal-letter consistency
checks within that packet. Readers can say uncertain or unrelated. Save both
votes before any use in scoring.

- Report agreements and disagreements, single-reader scores and definite
  consensus. Keep definite answers outside the allowed set as misses. Compare
  all letters, the first contributor alone and the independent expression start.
  Count cases where these starts differ. No reader judgment enters a proposal or
  a revision.
- Check the fixed-start ambiguities, the O and remaining labels, cases where
  literal `of` can or cannot start a path, and cases with neither a unique title
  nor a Reverse witness. Also report exposure categories including unseen folded
  spellings and positions outside known repeated passages. These readers may
  share prior knowledge and biases. Their answers concern plausible readings,
  without guaranteeing author intent.

## Two ways to write

For initial spelling after the mark, keep the parent's eight signs, literal
choices, last-word test and denominators fixed. Change only the training
assignment of bit strings. Select the leading string in each complete column,
breaking ties lexicographically. Verify near counts against the original winners
and its continuations and switches against the saved original outputs. The
denominator for deciding whether to project includes all occurrences of the
signs. This includes positions without any initials and those omitted by the
smaller training variants.

- Score the unrestricted first token and first two tokens on **every** opening,
  including paragraph End. **Revised** switches from the parent's literal
  candidate on a strictly larger occurrence share. **Prefer** also requires that
  more original alignments than occurrences of the leading literal continuation
  followed the last word, with both counts positive. **Fixed** uses the original
  Prefer switch on pairs, keeping the literal output if no projection is
  available. Score the projected spelling alone separately on the known
  uppercase form. Report changed pages, held-out spellings and clean passages.
  Compare all openings without a visible `of` in the last ten positions as well
  as non-O authors in the narrower form check.
- For expansions give every method **every** open prefix ending in `S (`,
  including those followed by no closing mark. Count the exact most common whole
  `L` in training `L ( S )` under that assignment, keeping omitted interior
  words, excluding names containing parentheses, with lexical ties. Also count
  by distinct pages. Use both phases of the cycle. Exclude the unequal-group
  forward and fresh arms here. Propose that passage followed by `)`. Preserve
  absent answers as misses. Record exact complete continuations and their first
  one and two tokens. Test on literal page text, with no advance cue that a name
  or a closing mark follows.
- Direct **literal** counts the most common earlier `S ( P )` continuation with
  2–10 intervening tokens and no internal parentheses. **Match** requires a
  legal path spanning that whole `P`. **Back** keeps literal and uses the
  indirect name when literal has no answer. **Fall** does that for match. Either
  fallback can only add complete hits to a previously blank response. Contrast
  the parent's original literal one- and two-token writing as well. Report the
  subset where the author actually supplies a complete legal expansion, its
  first occurrence per folded name and `S`, whether that reversal has been
  observed before in training, and case-folded success. An unseen reversal can
  have been written in the opposite order many times.
