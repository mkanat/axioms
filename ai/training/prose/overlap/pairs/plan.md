# What remains after the adjacent positions agree?

[Similarity from Symbols](../../../../symbols.md) defines M(A,B) as the set of
observed positions of A relative to B. We ask which distinctions in a new
paragraph require knowing more than its individual Masses or adjacent pairs.
This is an evaluation after writing. None of the tables here feed the writers.

## Measurements fixed before the full development run

The [working files](../../files.md) use case-folded Masses. Count punctuation,
stop at paragraph boundaries, and use only unlabelled training prose. At signed
separations one through five, record the first witness, if any, of each
requested cell. For an ordered pair B then A at distance d, check whether +d is
in M(A,B). A membership test carries one vote regardless of the number of
witnesses. A missing cell means only that no such pair was observed. The paper
allows the same A to have multiple Meanings. We make no attempt to separate
them.

Sample each nonempty request with probability 1/128 before reading any answers
(1/8 on the small pilot). Require five visible Masses on the same row. Include
an answer in these comparisons only when it contains six real Masses. Report a
stricter subset where all six appeared individually in training, the six
together **never** did, and the whole row passed the
[overlap check](../plan.md). Call this subset **new**. Also check the effect of
requiring all six to be alphabetic. Repeated cuts, even within one article, are
dependent. Use a separate check with at most one observation per article. No
choice is adjusted to maximize agreement with held-out prose.

## The same Masses in other orders

Hold both edges of the six fixed. Take every distinct order of the four interior
Masses, at most 24. No ordering has privileged status in a tie. For each, count
the witnessed cells of all fifteen pairs. Also try

- just the five adjacent cells,
- either sign at the specified distance,
- any distance from one to five with the specified sign,
- the wrong sign at the specified distance.

Ignoring both sign and distance must tie because the unordered pairs are
unchanged. Report how often the author's arrangement has support for every cell,
how many alternatives survive that requirement and how often the original is the
sole survivor. For ranking give 1/t credit only if the author is among t tied
best arrangements. The neutral comparison is 1/n for n distinct orders. Keep a
challenging subset where the author and at least one other arrangement satisfy
**every adjacency**. Rank only these surviving arrangements. Here a gain from
requiring the specified distances and signs must use nonadjacent positions.

## The same continuations after different openings

For each k from one to four, group sampled requests by the last k visible
Masses. Pair within groups in shuffled order without replacement. Discard pairs
from the same article and those also sharing the preceding Mass. Never repair a
discarded pair or inspect an answer to find a partner. Compare the actual two
assignments of answers with the exchange. All six Masses and all their internal
relationships stay fixed. The two pairs immediately crossing the cuts also stay
fixed as a set. There are fifteen pairs crossing each cut with distance at most
five. A preference can come only from cells relative to **earlier** origins. At
k = 4, just one distance-five cell on each side can distinguish the assignments.

Count wins, ties and losses for pooled membership across both cuts, with the
same sign and distance checks as above plus ignoring both within the
five-position range. Also test the paper's stricter requirement that all cells
be present. Report the new subset only when **both** authors qualify. These are
contrasts against matched alternatives. The author is one allowed answer, and an
exchange may also be good English.

## Emitted answers

After the literal tables are sealed, repeat the two comparisons above with each
literal writer’s replies. The **new** subset still refers to exposure of the
author’s words. Also compare the author with each writer at the **same**
opening. Include ties and report identical replies and early stops separately.
Because these writers copy a witnessed continuation, all internal cells must
have training support. With at least five matched visible positions, all fifteen
crossing cells must also have support. Show results separately below this width.
A preference here can reflect exposure of the answer itself. It does not measure
fluency or new knowledge of Meaning.

## Checks

Compare every pilot cell with a direct scan of the requested distances.
Independently check adjoining cells against the literal widths where available.
Use every selected request, including repeated or identical words. Count a
distance once per pair of positions even when the same two spellings recur. Use
the [pilot](../../pilot.py) to test implementation. Leave test sealed through
development.

## Additional controls after the pilot

In the pilot a preference in the exchange could often be explained by the two
Masses occurring near one another at **any** offset within five. Add two checks
before inspecting the full signed matrices. For the interior order challenge
among adjacent-compatible choices, group arrangements by the number of cells
supported at the required distance in either direction and by the number
supported in the required direction at any distance. Keep the group of the
original arrangement when it contains another order. For the exchange, condition
on the two assignments tying on both of these counts and on the number of pairs
witnessed at any separation up to five. This tests what the **joint**
specification of direction and distance adds after matching their separate
totals. The two criteria can disagree even when the separate totals are equal.
Also report all exchange pairs where every requested pair was seen nearby in
either direction in both assignments.
