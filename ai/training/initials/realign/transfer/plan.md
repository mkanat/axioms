# Writing a new order of a name

This is a **follow-up** to the [original reversal test](../plan.md) and
[diagnostic](../diagnostics.md). On 174 test openings with no earlier 2–10-token
direct phrase but a candidate expansion, substituting the candidate gave 27
correct pairs where either original literal or Prefer had 4. On 234 development
openings the counts were 35 and 4. These were inspected after scoring. The main
test of reversing whole names found no difference in complete hits between
nearest and recounted positions. This plan precedes any prediction comparison
for the new two-way article check.

## Claim to test

In [Similarity from Symbols](../../../../symbols.md), a Collection can be
treated as a unit and its position reconsidered from a different origin. If `L`
and `S` in `L ( S )` can refer to the same thing, we might write `L )` after
`S (`, even where no such complete continuation has been seen. Recognition of
that position remains uncertain. The proposed writer restricts this substitution
to one kind of literal gap. The choice of delimiters, widths, counts and
substitution rule is experimental.

- The **primary** comparison is the exact first two positions after every
  eligible open prefix, using **near** instead of the original **Prefer** only
  when near makes the specified substitution. Report both directions separately
  as well as combined. Expect positive differences against Prefer and the same
  comparison against Literal. Also check the first token alone.
- To attribute a gain to identifying the words of a name, also compare near with
  copying the last few words, clipping a legal name to that length, and giving
  the name to another spelling with the same first letter and length. In
  particular, check names whose complete expansion requires extra words.
- To attribute a gain to corrected assignments, compare **cross** with near,
  with avoiding `of` and with avoiding words often omitted in the source. Small
  differences and exploratory comparisons are descriptive. An advantage of
  reversing a known name can hold even if assignment choices have no effect
  beyond the basic relation.

## Article separation

Use only the original **training** partition, previously used to build the
earlier studies' counts and design this comparison. No new outside articles
enter this check. Split complete training pages by the original four hashed
[portions](../plan.md). Use 0 and 1 as the only source to write on 2 and 3, and
then exchange the roles. No source choice can see the other half's words, even
when deriving marks for the literal fallback. This is a robustness check with
disjoint article IDs within each direction. Reversing the roles reuses articles.
Repeated or related text can cross articles. Do not interpret the directions as
two independent random samples.

At every opening parenthesis preceded by one token `S` of two through seven
ASCII capitals, allow the writers to see that token and the preceding words in
the paragraph. Do not require that a closing mark, word, name or abbreviation
follows. The parent **Literal** and **Prefer** use their original
[rules](../../plan.md), recounted on the source half. Use paragraph End as in
the original writer. Preserve all the original continuations where no
substitution is made.

## Reversing observations

Retain a literal lookup from the exact `S` to all observed `S ( P )` in the
source with exactly 2–10 tokens between parentheses and no other parentheses
inside, **even if unrelated to the initials**. For substitution require zero
such observations. This may still allow one-word, nested, incomplete or longer
parenthetical uses. Check separately zero, one and at least two source
occurrences of the visible `S (` regardless of the next words.

Take observations in the opposite order `... L ( S )` in the source. For each
assignment keep the whole exact name up to and including the final preceding
word. Exclude internal parentheses. Choose the most frequent exact name for each
`S`, breaking ties in Unicode order. Write this complete name followed by the
closing mark at every eligible opening where the substitution is allowed. Use
only the first one or two tokens when comparing to the earlier writers. No
proposal yields the original writer. Record all source choices and opening
decisions before computing accuracy.

- **Near** keeps the original nearest backwards assignment. **Page** gives at
  most one vote per source article for each of these exact names.
- **Cross** assigns each ambiguous source observation from the other _quarter_
  in the same source half. Infer its omission list and position columns only
  from that quarter's unique alignments. No feedback. **Of** and **keep**
  minimize contributions by literal `of` and by spellings marked from all the
  source half's unique alignments, respectively. **Lower** restricts the marked
  list to ASCII lowercase beginnings. All use the same nearest tie order as
  before.
- **Clip** keeps only the last `len(S)` words of each legal near name before
  counting. **Tail** takes that many preceding tokens from _any_ `( S )` with
  enough tokens in the source, regardless of matching initials. Neither admits
  parentheses within its proposal.
- **Rotate** gives each short spelling the next spelling's leading near name,
  cycling in alphabetical order among eligible source spellings with the same
  length and first letter. Eligibility here uses the near proposal and the
  direct-phrase exclusion. Keep a group of one unchanged and count the number of
  unchanged choices.

## Reporting and checks

Count opportunities, responses, exact hits, gains, losses and changed responses.
The same outputs can succeed on a first word but fail to complete the actual
name. Include complete continuations through the closing mark among
substitutions, without awarding credit to an absent answer. Inspect complete
responses after case folding the name separately.

For the primary contrast show the balance by short spelling and by target page,
and the range of net changes after dropping one spelling. Repeat once per `S` in
each direction using the first applicable substitution in article order. Also
check source page counts of the proposed name (one vs several), whether
competing names were present, and whether the visible `S (` was ever seen in the
source. These counts can change with available material.

For triggered cases with no source occurrence of `S (`, also check that neither
the token `S` nor its complete proposed name appeared earlier anywhere on the
target page before this `S`, ignoring case. This removes obvious local copying
opportunities without proving novelty of the underlying referent. A post-writing
check uses the actual `S ( P )` to distinguish a legal initial-letter expansion
and to see whether `P` contains more tokens than there are letters in `S`. Keep
all other cases in the open score.

Short spelling reuse is inherent in this task. The requested expansion was
already available as a literal Collection in the source in another position. The
task cannot demonstrate invention of a previously unseen long name,
understanding of arbitrary definitions or general unrestricted prose.
