# Does an occurrence move with the other two in a third article?

The [complementary check](../plan.md) can be difficult to interpret when the
generated words have already departed from the author's prose. We have also seen
that its small rehearsal had just two distinct targets with support for a new
mark. This follow-up takes a separate set of articles entirely within the
original **training** collection. It tests a particular third position after a
visible pair of occurrences. No answer here changes any writing rule for
development or test.

## Separate the articles first

Use the first three blocks of 280,000,000 physical positions each, including
paragraph boundaries, rounding each cut down to the start of an article. The
three blocks, in order, are A, C and B. This bounds the scan to about 3.36 GB of
training text. Empty articles have no positions. In the small rehearsal
substitute 300,000 positions per block. A and C are the reference articles. B is
the group to be answered. Only article separation, order and equality of Masses
matter to the choices. The numeric spellings are shared, including for words
found elsewhere in training. Article order may reflect different kinds of
writing in the three collections.

## Find a pair and a possible third position

Keep d = 2, 3, 4 or 5. The interval Q has d−1 positions, P has exactly one. A, C
and B each stand for a different article.

| Article | Observed opening | Position to check       |
| ------- | ---------------- | ----------------------- |
| A       | P Y Q Y T        | Y                       |
| C       | P Z Q Z T        | Z, Y, or something else |
| B       | P X Q X T        | ?                       |

Require P, Q and T to match literally across the openings. They can include
either changing Mass as an additional **fixed** occurrence. X, Y and Z must be
pairwise different. There are no rules based on grammar, names, word frequency
or punctuation. This is the
[paper's use of several signed positions at once](../../../../../../symbols.md#4-combining-the-matrices).
It borrows the geometry of a change and its immediate return from the
[carry study](../../plan.md) without using the same request selection or a
one-difference search budget.

In A take the first occurrence of Y at a distance k from 6 to 12 after the
second designated Y. The k−1 positions before it comprise T. This puts the
question beyond the original six positions counting from the second Y. Other
intervening Ys can still occur before distance six. For B require the observed
opening only. The next position can be End. If several As qualify take the
earliest in training order with Y different from X. This requires storing at
most the first A and the earliest A with a different Y for each opening shape.
One B occurrence supplies at most one question per d and k.

## Which observation in C matters?

Among the C articles with the same opening and a Z distinct from X and Y, count
articles where Z fills the indicated position and articles where Y fills it. One
article can attest both at different sites. The additional observation either
changes with the earlier pair, keeps the same spelling, does both, does neither,
or is unavailable. Keep these five groups separate. Also repeat requiring two
articles for each kind of evidence. As a displacement check use the next
position in the same C paragraph, if the original position was ordinary, keeping
A and B unchanged. Compare these two readings on questions where both C
positions are available.

Record the two proposals X and Y, their physical positions and the evidence
before accessing the B answer. Earlier B words can serve as part of later
openings. Each decision depends only on its own visible B positions, A and C.
The candidate set is supplied by those observations. No choice uses the number
of positions remaining after the proposed answer.

## Counts

The primary comparison asks whether carrying X beats keeping Y at **one question
per distinct B answer position**, in each of the five C groups. Take the
earliest first X position, breaking ties towards smaller d. Choose before
filtering by evidence. The secondary comparison keeps all requests. Report the
first applicable request on each article separately.

Count exact X and Y answers, End, articles ahead and behind, distinct
contributing A sites and distinct B positions. Include separate screens for
alphabetic X and Y, alphabetic author positions and cases with or without
further occurrences of X or Y among fixed words. An agreement between three
articles may reflect repeated formatting. It supplies evidence about placements
and cannot determine the intended Meanings.
