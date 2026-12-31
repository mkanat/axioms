# Registered questions and design

This study starts with the paper's
[example of letter similarity](../../../symbols.md#similarity-of-masses). Could
a reader learn that the first letter of _April_ has a closer relationship to the
first letter of _apricot_ than to the first letter of _brick_? Could knowledge
of where the letters occur then change how the reader writes a second word?

The [proposed recursion](../../../symbols.md#a-recursive-process-for-learning)
gives us a concrete test. Locate positions by exact Mass. Discover a new link
from the Masses exchanging places there. Use that link to expose a previously
ambiguous position. Remove the link to see what stops working. We also ask
whether the same inferred relationship between letters can guide the movement of
a larger Collection. The units in these experiments range from a single Unicode
character to a complete paragraph.

The method uses ordered positions, counts of supporting pages, comparison of
signed columns, and a few fixed choices to resolve ties. Thresholds, the limited
change sizes, alignment rule and decision order below are experimental choices.
The paper supplies the questions and operations. No dictionary, labelled parts
of speech, trained external system, supplied case pairs or list of affixes
enters any proposed writer.

## What counts as evidence

- **Mass.** A character is an exact Unicode code point. A word is one token of
  the shared input. We compare words, intervals of one or two tokens, and
  changes inside them. Spacing is visible when we join the tokens by single
  spaces. Capitalization is retained throughout.
- **Mobility.** We align two versions of a passage at a repeated Mass, a
  Collection, an observed change, or the start or end of a word. A symbol
  occupying a position once supplies an observation. Independent occurrences of
  the placement in different Masses support transfer. We count positions at two
  scales. For instance, a shift at the start of one word may be followed by a
  shift either at the next character or at the next word.
- **Meaning.** We have no guarantee that a corrected expression preserves its
  concept. We measure the practical value and the limits of treating two forms
  as corresponding in a local passage. A blind reading separates visible
  differences in written form, rewording and apparent changes of substance. Even
  perfect recovery of case partners supplies no direct synonym labels.

## Data boundaries

Use the [shared English Wikipedia revisions](../../corpus/revisions/README.md),
with 2023 as the earlier reading and 2026 as the target. Split whole pages
before looking for corresponding paragraphs. Use only the matching training
paragraphs to build the tables. For a pilot, take the development pages whose
numerical page ID is divisible by five as queries and the rest as supporting
pages. All choices here could reflect that pilot, the full training records and
the development results. Freeze the code and this design before opening the test
split.

The main deployment check is on all paired **leads**. They require text from
both dates and the same page ID. They need no agreement between the two texts.
The **matched paragraphs** offer more evidence about identifiable local changes.
Their selection requires three ordered disjoint unique triples from both
versions, coverage of at least 60 percent on each side, and a margin of at least
two triples over rivals in both directions. This uses the future text. Treat
those results as conditional. The two sets overlap. Never add their sizes or
scores.

Supply one old paragraph, then feed the new paragraph one token at a time. The
caller asks for a continuation at _every_ opening from before the first token to
before End. A response contains up to six tokens or an earlier End. An absent
reply misses. A shorter supplementary prompt can contain just the first letters
of the next token. We ask this question at the first supplied character
incompatible with copying, since before then the old token remains a literal
answer. The full token and the length remaining are hidden. We keep a separate
book for this task. It supplies no information to ordinary next-word prediction.

Store each answer, or the old index and decision bits needed to reproduce it,
before any scoring. No other new paragraph, page title, date or row match
evidence is passed to a writer. At a later prompt the writer can use previously
supplied words, including ones for which its earlier predictions were wrong.
Within one predicted span there is no feedback from the target.

## From position to transferable evidence

**Old origin.** At the current cut compare the suffix of the supplied words to
the suffix ending at each possible old cut. Prefer the longest agreement, then
agreement back to both Starts, then smaller displacement from the new position
and finally the earlier position. A zero-length match is usable only at Start.
The ordinary copier can use a tie or a single matching word. New transfers
require a unique winner with agreement through Start or at least two exact
preceding words. This condition is called anchored in the tables.

**Completed intervals.** At an anchored discrepancy try widths of 1 and 1, 1 and
2, or 2 and 1 in the two versions. Require the first pair of words and the last
pair to differ, followed by two unchanged words. Within a prompt the event
becomes usable only after both witnesses have appeared. The same definition
applies to observations in training. Also collect runs of two to six
corresponding changed words, all changed and followed by two agreements, for the
recursion experiment.

**Spelling movements.** Inside an interval align from Start until the first
difference, then from End without counting a position twice. Require at least
two common characters in those two alignments together. Permit at most four
characters on either changed side. Each whole interval must have 2 to 64
characters, begin and end with a letter, and otherwise contain letters or single
internal spaces, apostrophes or hyphens between letters. These are explicit
choices about the observable Masses. A movement records the two widths, whether
each edge was reached, and the exact removed and introduced characters.
Reapplication must recover that very same movement when aligned again.

For transfer across training pages require at least three pages and two
different older Masses per movement. Count the pages attesting each of the two
preceding and two following characters around the change, plus the preceding and
following words around the whole interval. Start and End have places of their
own. Rank by how many of these six signed positions have support, then their
summed page counts, then pages supporting the movement. Earlier spelling order
of the proposed expression and then smaller old width resolve remaining ties.
Compare with supporting pages alone, only letters, only words, reversed outside
word positions, and the frequency of the proposed word.

**Earlier changes in the same passage.** Once a completed interval is visible,
try the movement again at every subsequent anchored position past its two right
witnesses in the old passage. Prefer exact returns, then more matching positions
out of the six, then more matching letters, later observations, and earlier
offsets. An exact spelling return gets four character matches. The strict rule
moves with at least five of six matches. Compare moving every time, only on
whole returns, when the proposed first word is more frequent, when that exact
exchange recurs on three training pages, and when a matching set of positions
led to a strict majority of the proposed first words with at least three votes.
For these decisions, the first qualifying trial on a training page supplies one
vote per group. Include outcomes that yield neither the proposal nor the older
spelling.

## Can one exchange expose another?

Among movements affecting exactly one character of one word, count Start,
interior and End separately. At each site choose the partner supported on the
most pages unless the lead is tied. Require the strongest return in the other
direction. These reciprocal links are the initial observations. The main
character inventory uses Start. Only after issuing the links, compare against
the 52 directed ASCII case relationships and report total non-ASCII and other
proposals using Unicode case folding as a diagnostic.

In a second source of evidence retain completed intervals of one word or runs of
two to six where every corresponding word is the same length as before, every
word changes, and at least two character positions change overall. Compare each
word with its counterpart character by character.

1. **One glyph hidden.** When asking for the partner of a given character,
   remove all direct Start changes touching it in either direction and redo the
   reciprocal selection. Ask where this source character occurs in the second
   evidence. Compare all changed targets in the expression, targets cyclically
   displaced by one changed position, the aligned targets, and the aligned
   targets when all other changes already correspond to known pairs. Also
   require an observation past the first character in a separate comparison.
   Each candidate needs at least three pages and two different older
   expressions. Pick the one with the most supporting pages unless tied.
2. **Many hidden.** Split glyphs by the first SHA-256 byte of their UTF-8
   encoding modulo four. In turn remove all direct Start evidence touching each
   quarter. Consider positions where exactly one exchange remains unresolved.
   Require both endpoints to be unpaired and require the reciprocal strongest
   choice. Add the qualifying pairs simultaneously. Repeat until no new pair
   appears. For each glyph score only the run in which it was hidden. Repeat
   without hiding any glyphs to ask whether the natural inventory expands.
3. **Intervention.** For each later hidden admission, count distinct supporting
   pages for each direction before and after the preceding pass. Remove each
   pair from that preceding pass in turn, both directions, with everything
   earlier held fixed. Record which removals alone prevent the later admission
   at its original pass. Several supports can substitute for one another.
4. **Second association.** Training revealed a specific defect in the disjoint
   choice. When an endpoint's ordinary partner is hidden, it can acquire a
   different partner and then block a strong return. Change just one condition.
   Permit a new reciprocal pair if at least one endpoint is still unused. Keep
   every earlier link available to explain other positions. Score the first
   partner for each hidden glyph. Compare against the original procedure and
   count how often an already occupied endpoint is involved.

Use nested fractions of the training pages. Interpret the first four SHA-256
bytes of `spell/` followed by the decimal page ID as an unsigned big-endian
integer U. Take pages with U times the divisor less than 2 to the power 32.
Divisors are 2048, 512, 128, 32, 8, 2 and 1. Repeat both quarter tests with 16
additional assignments, using the first digest byte of
`spell/folds/{number}/{glyph}` modulo four for numbers 1 through 16. These are
sensitivity checks on the same pages.

**Continuation consequence.** At the first visible discrepancy inside the old
word, copy the older suffix only if the old and newly visible letters form a
proposed directed link. Otherwise take the most frequent training word starting
with the supplied letters, or stop at the supplied letters if there is none.
Hold this vocabulary comparison fixed at the full training size. It includes the
text of singleton changes without their pairings. No literal exchange table is
consulted by these masked writers.

## Can movements cross the edge of a word?

**Two directions.** For each discovered reciprocal Start pair compare the
fractions of occurrences of each letter at the start of a token in the older
training paragraphs. Assign the positive sign to the higher fraction and the
negative sign to the lower one, with zero for a tie. Also try the end fraction
and simply the rarer letter. If a newly supplied word differs only by that
first-character exchange, realign after its old counterpart. The next old word
may have an initial partner of its own. The positional rule changes it if the
old initials both have positive signs.

Count how often a similar second change, literal return or other answer followed
the visible first change. Group by the ordered pair of signs, ordered initials,
exact second word or exact pair of words. Give each training page its first vote
per group. The combined rule starts with the positional rule. A strict majority
among at least three observations of the word, then the pair, can determine the
choice. A covered group without such a majority for changing keeps the word.
Iterate on predicted exchanges up to six words, stopping at the first retained
word.

Independently learn the decision between successive characters **within** a
changed word. At its first discrepant character, ask whether the next old
character moved to its partner. Compare votes from this task with votes learned
**between** words. Try each decision in the other task. Also try changing one
character only, changing every linked character, and separating first from later
character positions. Standalone votes require at least three yes pages and a
strict majority against copying plus all other answers.

**New space.** After an old word is supplied in strictly shortened form starting
with a letter, the boundary itself signals a possible change. Locate this
boundary in the old word. Learn the next literal token from the remaining
suffix, its first two characters or its first character, in that order. Take the
first strict majority with at least three page votes. Otherwise continue from
the old successor. If a winning token occupies only a prefix of the remaining
suffix, append the rest as one token. Compare stopping after the winning token
and reapplying the rule recursively. Also compare the actions of copying the
suffix, dropping its first character, separating that character, or skipping it
all, grouped by that character and distance to End. Keep a simple control that
splits off one character when it is a nonletter and otherwise skips the suffix.

**Lost space.** If the typed discrepancy occurs exactly one character beyond the
old word, try joining it to the next old word. Use only learned movements from
two words to one that respect the supplied letters. At a newly visible space try
the converse. To test reciprocal transfer, invert movements learned in the other
direction and keep the same outside columns. Compare with literally attaching
the next old word, with and without preserving its first character.

## Fixed decisions and tests

The **word-boundary control** copies at the old origin. If the previous word
differed at an anchored opening and there is now no copy origin, continue after
that old word. Do so also when just the first letter differed and two or more
characters remained unchanged. At a newly visible space use the simple nonletter
control above. The proposed writer instead uses the one-step suffix decision at
a new space, the combined successive decisions after a recognized initial
change, then the strict local movement if available. Otherwise it retains the
control. We also show unconditional scores for a plain copier, replacing every
earlier discrepant word, and simpler agreements in length or spelling.

For **typed completions** the comparator first uses the most widely attested
literal exchange of one or two old words matching the typed prefix. Resolve ties
by shorter old width and then earlier UTF-8 order. Otherwise use the most
frequent word with that prefix. The stronger benchmark directly attaches the
next old word after a newly typed nonletter in place of a space, absent a
literal exchange. Suppress one repeated character at the join. The proposed
writer tries a learned join after the literal exchange when extending an old
word. Elsewhere it gives priority to a compatible earlier change in the same
paragraph. It next tries an observed literal exchange. If there is none, it uses
a transferable movement with the most frequent proposed word after at least
three common leading characters, or copies after a recognized initial exchange.
Back off to prefix frequency. Count prompts with no actual letters left
separately.

Four primary checks will be reported even if they fail.

1. Recover at least 47 of 52 individually hidden ASCII partners at full size,
   beating bare aligned targets. Test late against first-pass quarter links at
   1/128 and 1/32 on prompts with letters remaining. Expect gains for most
   additional assignments at those sizes. Include full size, where direct
   competition may reverse that result. Test whether the second association
   reduces the full-size harm.
2. Compare Start against frequency and End as a direction cue. After a visible
   initial exchange, check the combined successive changes against following the
   old text. Separate gains on the very next word from gains later in the
   six-word continuation. Compare within-word and between-word evidence on the
   same questions.
3. On all leads compare the proposed boundary answer to the strong control.
   Report incremental changes for spaces, initials, and earlier movements, as
   well as results conditional on matched paragraphs. Show failures of
   unrestricted transfer including losses on originally correct copies.
4. On all lead discrepancies with at least one unseen letter compare the
   proposed typed answer with the stronger benchmark. Repeat for exact target
   words absent from both sides of training and absent from the supplied old
   paragraph and current prefix. Further separate cases where both actual right
   positions agree but the actual exchange was never recorded in training. These
   latter labels use the outcome only for scoring.

Require positive net gains and more improved than harmed pages for a directional
claim on continuations. Check whether the gain survives removing the best page.
Give counts for gains, losses and neither. Small or concentrated differences
warrant caution even when positive. Extra comparisons across groups, methods and
scales are diagnostic. No independence of neighboring positions or multiple
masks is presumed.

## Scoring and reading

Score exact next token including End, exact next two and next six when that many
real tokens remain, and the entire response through six or earlier End. An
immediate End can earn the first and entire-response scores. Compare the same
positions under both answers. Give page signs for first and six and scores on
the first opportunity per page. Distinct exchanges, initial pairs and old words
with their typed prefixes provide additional checks for concentration.
Predicted-spelling frequency uses only the later training texts. Novelty
requires absence from both versions of training.

Use the later revision date only in scoring. Revisions before October 2023 serve
as a negative control for genuine editorial changes. Separate January 2024
onward from the intervening dates. Different rendering and extraction can affect
every date group. For shortened words also count whether simply joining the new
tokens reconstructs the old token.

After issuing answers, sample disagreements about the next word on matched
paragraphs in eight strata. Take successive initials against realignment, strict
reapplication against copy, the one-step space answer against skipping the
suffix separately for omitted letters and nonletters, that same answer against
the nonletter control, joins against literal-or-popular completion, other typed
prompts against that comparator, and the effect of an earlier change on a typed
answer. Use the 20 lowest page hashes in each stratum and the lowest cut hash
per page. The domains and ordering are in [examples.py](examples.py). Two
independent agent readers receive only the [reading instructions](judge.md) and
the old and new focus tokens with short context. They see neither predictions,
strata, dates nor scores. Keep disagreements as such. These selected comparisons
describe disagreements and cannot estimate prevalence across Wikipedia.
