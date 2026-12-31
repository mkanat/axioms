# When can a Collection supply the letters of the next Mass?

This fixes the primary comparison after discovery in training and development on
the 2023 full Wikipedia text. Other experiments have used the same articles. The
[expansion study](expand/plan.md) concerns the reverse direction. Its test
results have been withheld from the person designing this writer. We use no
titles, concept labels, expansion dictionaries or answer choices.

## Training

In the [training survey](discover.py), take every 101st article, starting with
the first. For each unbroken ASCII alphabetic Mass of three through seven
letters, try a Collection of equally many consecutive all-letter words on either
side, with zero through three intervening tokens. Read its first, second, last
or penultimate letter column in either order. Distinguish the case of the short
form and count both occurrences and distinct short spellings.

The largest number of distinct spellings came from taking the **first** letter
of each word in forward order, skipping one token, and comparing with a Mass in
capitals. In 8,990 of 9,284 matches the short spelling was enclosed in
parentheses. Thus we selected `(` as the observable origin. This is a choice
informed by the training data. We supplied the candidate transformations and the
case distinctions. [Similarity from Symbols](../../symbols.md) suggests the
positions within a Mass, alignment on a Collection, intervals, counts and
changes of origin.

The [main scan](scan.cpp) uses every opening parenthesis, even when it is the
first or last token. It spans no paragraph boundary. The following conditions
for a short form were chosen after the survey.

- Accept two through seven ASCII capitals as one token followed immediately by
  `)`. For the long form, any token beginning with an ASCII letter can supply
  that letter, regardless of subsequent characters.
- In the ten positions immediately before the mark, work backwards through the
  letters of the short form. Require the final letter to come from position −1.
  For each earlier letter choose its nearest eligible earlier position. Keep the
  entire interval through the first such letter. Record a one for each
  contributing position and a zero for any position skipped. Count an empty
  match as a failed alignment. A match can occur by chance.
- For each interior Mass count how often it contributed a letter or was skipped.
  Mark it if skipped at least ten times and more often skipped than retained.
  This second view of the positions gives the Revised rule. Never use a test
  answer to update it.

Training has 40,287,470 marks. Of 2,501,406 short forms, 1,481,975 aligned. Of
469 potential omissions, 142 began with an ASCII capital and 277 with an ASCII
lowercase letter. Only these 419 affect Revised's patterns.

## Two open continuations and a diagnostic

Align on the last eight positions, marking a capital initial, lowercase initial,
other token, or padding at Start. In Revised give marked letter-initial Masses a
separate sign. Tabulate how often each of the following occupied the relevant
position in a row with each pattern.

1. The next token, including paragraph End.
2. The next two positions, stopping at the first End.
3. The short spelling, among the short forms.
4. The exact bit string connecting the two forms, among the successful matches.

Take the most frequent occupant in each column, breaking ties by ascending
spelling. Retain counts. The two-position decision is a **single Collection**
decision. It can choose a different first position from the one-step writer.
Both see only the opening. The [writer](write.py) materializes the training
lookups for visible literal strings in batches to save memory.

**Literal.** Use the longest final Collection of one, two or three visible
tokens with at least two observations before the origin, falling back to
Revised's case pattern. A tie can give a winner with one witness. The empty
prefix can match previous starts. Score absence of any answer as a miss.

**Revised.** Apply the best bit string to the actual words. Use it only if all
required positions and letters exist. Compare its count divided by all
occurrences of its eight-place pattern, including all failures, with Literal's
winning count divided by all occurrences of its selected column. If strictly
larger, write the resulting Mass, plus the close for the two-position test.
Otherwise keep Literal.

**Prefer.** Add a separate test involving just the last word. The count of
**all** successful alignments there must exceed the highest count of any one
literal continuation there. Both counts refer to the same single word before the
mark. One occurrence cannot suffice. We corrected an early development version
that failed to enforce this on singletons.

The **primary contrast** is Prefer vs Literal on all two-position completions,
then Revised vs Literal, Prefer vs Revised, and the same comparisons at one
position. Count exact matches, reversals and pages favoring either writer.
Report lead, body, the first mark on each page and removal of
[repeated paragraphs or 32-token spans](../corpus/articles/README.md). Report
all occasions that the new rule fires, even when the two writers return the same
text. This separates losses on ordinary text from gains on short forms. The
study does not address where to write the opening parenthesis.

For **controls**, Simple omits the extra sign. Few uses it only on the four most
skipped lowercase spellings. Frequent gives it to as many Masses of each initial
case as Revised but chooses by total interior observations. Each competes with
Literal. Other controls keep Revised's occasions fixed and take consecutive
capitals, jump over marked Masses, use only Simple's letter positions, or
reverse the proposed letters. When these alternatives fail to propose a
spelling, retain Literal. Report the other exploratory variations from
development separately.

The diagnostic **given the form** restricts both the writer and the evaluation
to two through seven capitals followed by a close. Compare literal repetition
with these different ways of constructing the spelling, and a mixture using the
same count comparison conditional on the short form. This experiment does not
test recognition of the occasion.

## Novelty and later use

For the [diagnostics](novel.py) distinguish new uppercase spellings, new even
after folding case throughout training, first occurrence per new spelling in the
evaluation, and those lacking both earlier use on their page and the specified
passage overlaps. Separately identify newly aligned long and short pairs, uses
of nonadjacent letters and cases admitting no alignment at all. These are
**answer-defined** slices. Also report how often a spelling **proposed** by the
writer is new and right, considering every actual continuation. Both
denominators are needed.

[Look again](again.py) for an uppercase token identical to the proposed Mass
after the two withheld positions, excluding parenthetic labels of the same form.
Report later paragraphs separately, earlier appearances and comparisons with the
simpler proposals. A repetition can be conventional or accidental. It cannot
establish identity of Meaning. The parallel investigations of occurrence
witnesses and blinded local plausibility use separate protocols.

## Development results before freezing

On 400,530 opportunities, Literal, Revised and corrected Prefer gave
respectively 74,225, 75,284 and 75,426 exact pairs. Of the 780 Prefer proposals
absent as spellings even when case was folded, 63 succeeded and Literal had 23
exact continuations. Among 399 true short forms with that absence, Revised's
spelling alone recovered 155 vs 163 using capitals with omissions. This result
motivated the controls. The test remains a replication of an exploratory
procedure.
