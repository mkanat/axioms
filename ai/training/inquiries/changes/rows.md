# What can the visible rows tell us by themselves?

This diagnosis uses no training beyond the passage supplied in a single request.
We know in advance the [controlled prompts](plan.md) heavily repeat a single
form. This favors the following procedure. Test its coverage on natural
paragraphs too.

Take a terminal mark to be `.`, `!` or `?`. Split the supplied passage just
after each one. Include a final piece without such a mark. Align all pieces of
equal length on Start. Form one such table for each length that repeats at least
twice. Fold case for comparison. In a given table some columns can be constant.
Keep tables with at least two constant alphabetic positions, counting
occurrences.

Look at one row. Call a word in a changing column that also occurs in the
question an origin. Require **two different** origin spellings. If every
changing position left over forms a single nonempty interval, offer the literal
words of this interval. This method is intended to separate finding an
appropriate extent from choosing an occurrence of it. In particular, answering
with an invented name absent from all training can be a matter of returning the
only variable words left in one row.

Keep rows sharing the most distinct origins with the question. Try the following
choices among them. Further ties prefer the earliest row in the passage.

- **First.** Take that earliest row directly.
- **Order.** Count distinct ordered pairs of different origins occurring in the
  same order in the question. The distances can change.
- **Signed.** The main choice. At each origin X look at the positions of
  constant Masses W in this row. Count all distinct (X,W,displacement)
  observations in common with the question. A position must have the right sign
  and distance. Ignore repetitions of the same observation. The constant Masses
  need no supplied grammatical roles.
- **Reverse.** Reflect those observed displacements about zero in the question
  only.
- **Distance.** Keep the absolute displacements and forget their signs on both
  sides. Count an unsigned observation only once.
- **Adjacent and distant.** Split the signed count by whether the two positions
  touch. Use one part alone at a time.
- **Together.** Require two different origins to agree on both displacements
  from one occurrence of W in each row. Count distinct such agreements.
- **Unique.** Return the signed answer only when the signed count is positive
  and all leaders agree on its spelling. Otherwise abstain.

In a repeated paragraph, variation in one column can make a word a possible
answer. The separate question is whether its positions tie it to the right
origins. Taking a series of observations in the same row is a stronger test than
intersecting the available displacements for each pair. It can lose the answer
when legitimate word order differs between question and original statement.
Check the result separately when the two origin names change order.
