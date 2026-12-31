# Testing an initial association of Meaning

These choices follow [Similarity from Symbols](../../symbols.md). We used the
development split to choose the questions, limits and comparisons below. We
reserved the test split for exact comparison under the fixed rules. The separate
blind reading experiment uses development text only.

## Evidence and questions

This is the paper's
[Alignment by Meaning](../../symbols.md#alignment-by-meaning) starting
condition. Suppose somebody has told us that two **whole** Collections express
related Meanings. Can that help us learn where a part of one can stand in for a
part of the other? Can we place the same words in a different order?

Use the [Tatoeba partition](../corpus/tatoeba.md). In this condition, supply the
direct English links from training as evidence. Every such link is a hypothesis.
Even two good restatements can have parts that fail to correspond. The
additional position checks use all 1,635,630 training rows with no links. In
particular these rows also contain the English text of the demonstrations. Hold
the English observations fixed while varying the number of links.

Training, development and test have disjoint connected components, including
connections via the same foreign ID and the same normalized English words. Learn
from English text and English pairs only. Compare two kinds of reference
separately.

- **D** is a direct English link.
- **I** has no direct link. Each pair shares translations in at least two other
  languages. We use the precomputed counts for evaluation only.

These categories partition the reference edges we use. The same prompt can occur
in both. Drop references whose English words agree after case folding and
punctuation removal. For all other comparisons keep the tokenizer's words,
punctuation and order, folding case. An exact recovery must match every
resulting token. An abstention is a miss. Other good answers may well exist.

## What to put in place of a marked interval

For each linked training pair, align on Start and remove the longest common
initial Collection. Then do this from End on the remaining symbols. Store the
two intervals left over as a bidirectional proposed association. Count the
supplying links. The cases with one empty interval dominate the corpus. We study
changes with both sides present. See
[the separate insertion study](../rephrase/README.md) for optional words.

For example, in an invented pair, “we are still ready” and “we remain ready”
leave `are still` and `remain`. The position of the following `ready` shifts by
one when the Collection changes length.

Use the same operation on each reference to **specify the question**. Take each
direction separately. Show the old interval and the immediate word on each side,
with Start and End at boundaries. The chooser sees neither the requested
replacement nor any reference list. It proposes one replacement. Positions
outside the interval stay fixed.

- In the broader panel, each interval contains one through three tokens, each
  starting with a letter.
- The primary **lexical** panel also requires alphabetic words throughout. No
  word on one side may share its first two letters or its last two letters with
  any word on the other. Take all available letters for a one-letter word. This
  removes identical words, many spelling variants and all apostrophes. It still
  allows some relatives in spelling and many differences of function or
  inflection. Apply the same restrictions to the proposals.

One source and interval may have several linked alternatives. The directed
comparison gives one vote to each reference direction. Also compute the mean
success rate with one vote per distinct unordered exchange, and separately one
per component.

For **unmarked construction**, take each source ID once. Try every location and
eligible length. Write one complete alternative and accept any of its references
in the same panel D or I. Report the number of sources with any reference, plus
the number with a reference reachable by the allowed kind of change. When
otherwise tied, take the earliest position, shorter original interval, then
alphabetically first proposed interval.

## Reusing what the two ends teach

[The procedure](alignment.py) starts from the nonempty pairs, pass zero. Each
later pass takes an existing wider pair and tries removing one through three
words on each side at the same end. Leave at least one on each side. Reapply the
literal Start and End alignment to the remainder. Propose a new link if both
resulting intervals are nonempty.

In the main condition, require that the two parts removed were themselves
associated on an earlier pass. Two linked parts of different lengths can thus
serve as the same origin. Never use an association on the pass that produced it.
Keep the earliest pass, counting one vote per distinct wider pair producing this
result on that pass. Remember a first trace in a fixed order. Two passes are the
main comparison with pass zero. Check passes one, three, four and eight for
sensitivity.

Contrast the following tests of what made a cut possible.

- **Shared Mass** allows a cut if the very next Mass exposed at the chosen end
  is identical on both sides. No earlier association is required.
- **Reversed end** uses the learned widths at the opposite end.
- **Crossed** permutes the second members of lexicographically ordered pairs
  within each pair of widths at each pass. Use five random seeds for the lexical
  checks. Some original pairings can survive.
- **Any** allows all widths in a single pass. This offers a much larger set.

The main [choice rule](choice.py) aligns the proposed interval with both visible
origins in the unlinked text. Prefer an actual occurrence with **both**
neighbors together. Then prefer more of the two signed positions witnessed
individually. Break ties by earlier pass, more evidence, then alphabetic order.
The count comparison uses just the last three criteria. Further checks reverse
the two neighbors, ignore their order, use joint or individual positions alone,
prefer more frequent replacements or count equal letters at identical positions.

Compare proposals from [repeated English frames](../rephrase/exchanges.py),
learned without supplied links. Use at least three different whole-row frames.
Within a frame at least three other words remain and two through four different
intervals fit. Prioritize the number of frames divided by the mean of the two
occurrence counts. In the union, append only new proposals after the last
learned pass. Position evidence still comes first. The fallback uses these
proposals only when the old interval has no learned options.

[Additional checks](checks.py) include contributor, name, template and
identifier concentration. The strict screen requires two different known owners
other than CK, IDs more than 100 apart, neither Tom nor Mary and no
demonstration of that change between the two literal neighbors. Other screens
remove the ten largest exchanges or remove CK from both the text and the links.
Use five nested shuffles of the direct links with seeds 0 through 4 to study
sample size.

[The novelty check](reciprocal.py) distinguishes two increasingly strict
questions. Is the desired change absent among the minimal differences in
supplied links? Is there even one pair of English training rows differing by
exactly this change? For the second check search all occurrences of the rarer
part, substituting the other and testing whole-row membership.

The same script tests reusing **one neighbor** as an alternate origin. Keep any
literal joint witness first. Otherwise ask if a joint witness exists after
changing one neighbor to a known one-word alternative. Compare this before and
after the individual positional tests, with direct, learned, unlinked and
reassigned alternatives.

## Removing every example of the kind requested

[Withhold](withheld.py) all direct links whose minimal intervals satisfy the
lexical rule, in both directions at once. Train on the remainder. In a stricter
version also remove every nonidentical training link reachable from a withheld
one by sharing an English ID, iterating to exhaustion. This exclusion concerns
English IDs. It can leave the same owner or an unrelated use of the same
wording. The count choice consults only the retained pairs. The signed choice
additionally consults all unlinked English positions, including those of the
removed rows.

Count distinct proposals corroborated by the withheld associations. The fraction
corroborated measures agreement with a sparse inventory. A missing association
remains unresolved. For equal numbers of proposals, use the number offered by
the two-pass learned-end rule. Apply the same pass and support ordering to each
method. At the last tie report the worst, mean under uniform selection, and best
possible number of corroborations. The main comparison on new rows still takes
the first proposal under each rule.

Compare the union of two separate two-pass runs, one using shared Mass and one
using linked ends, with a run allowing both on **each pass**. In the separate
union take the earlier, then better supported derivation. In the joint run, an
interval discovered by shared Mass can license a later alignment by Meaning and
vice versa. Separate the effect of new proposals from changes in support for
existing ones. Also check additional origins from unlinked frames, removing all
differences containing apostrophes, and proposing a link between two intervals
seen against the same third interval. For the last check give one vote per
different common origin. No conclusion of transitivity is assumed.

## Moving a word across a Collection

[Look for](motion.py) an entire unchanged row except for `A B` exchanging order
with `B A`. Here A is one alphabetic word. B has one through eight tokens
starting with letters and neither its first nor its last word is A. With two
single words, retain both possible explanations. Use the adjacent outer Masses L
and R, including boundaries. Keep each distinct (L, A, B, R) once.

[Choose a movement](transfer.py) from an unmarked source. Enumerate all
locations, widths and both directions. The main rule considers a word A only if
it moved in training. Favor crossings of exactly the same B by A. Then take the
largest number of agreements against one known placement of A, comparing L, the
first word of B, its length, its last word and R. Next prefer more distinct best
matching five-position patterns and then more different Collections previously
crossed by A. Final ties choose earlier start, shorter crossing, then the left
word moving right.

Compare exact copying, the two outer positions alone, the three inner
observations alone, reversing the observed positions, and checking the three new
adjacent pairs of the proposed row in unlinked text. In the combined rule those
adjacent pairs come after exact copying and before the five comparisons.

The comparison with all unlinked training rows searches for **both orders as
whole rows**, even where no link was given. Match the set of movers and
separately draw five samples with the same number of distinct observations per
mover. These samples can contain demonstrated movements.

An eligible source has at least one reachable reference. A **new crossing**
requires every reachable reference to have an unordered changed interval absent
from all unlinked training observations. A **new frame** also requires each
possible mover with its two outer words to be unseen there. Compute these
screens once against the full unlinked set, even when removing CK. Check how
much depends on the three most observed movers in the supplied pairs. Vary the
number of links with the same five draws as for marked changes.

## Blind reading on development text

Can a guessed exchange preserve the message in another use? Use
[the same guide](../rephrase/reading.md) throughout, with two independent AI
readings per displayed pair. The readers see the original and revision mixed
across conditions, with no method labels, training examples or reference
partners. Use the lower of the two scores. Treat 3 as full preservation, 2 as
preservation with a qualification, 1 as a material change and 0 as broken or
incoherent English.

[Sample](review.py) the two-pass joint discoveries that neither pair of separate
passes recovered under the strict English-ID exclusion. Try one direction per
unordered proposal. Use a fixed digest for ordering, trying the other direction
if necessary. For each proposal with a usable source draw three controls, one
from the separate runs, one from unrestricted cuts outside the joint run and one
from the original lexical demonstrations. Avoid reusing an unordered proposal.
Favor the same lengths on both sides, then the closest training frequency bins
in powers of two. This comparison is descriptive. The kinds of exchange
available to each rule can differ in other respects.

Use development rows of four to 24 tokens and the first occurrence in a row.
Exclude a proposed output already present as an entire training row. Keep
components separate across exchanges. Choose a context by digest, then find a
context for the **same directed replacement** with the strongest training
evidence for the new positions, breaking ties by the same digest. If the two
coincide, count the same grade for both. This tests choosing _where_ an exchange
might work when many possible source rows are available. It differs from
choosing _what_ to write in a single fixed context.
