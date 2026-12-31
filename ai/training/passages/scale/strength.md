# Can weaker document evidence undo a stronger training alignment?

In PG-19 development at full scale, Agreement loses about 252 credits against
training on 25,756 two-sided blanks. It loses about 524 credits on the 13,151
where the document shares a candidate with training but aligns more weakly. The
rest of the development blanks offset some of this loss. WikiText development
also showed a loss in this subset.

Test one change. Use Agreement only when document strength is at least training
strength, where strength is the original pair of counts of matching positions
and matching adjacent positions. Otherwise keep the training choice. All
comparisons happen before the answer is known. This prevents both the weaker
intersection and the weaker fallback to a recurrent Mass.

Compare this restriction with training, Agreement and Document at every training
size. Decompose the full-scale contrast into shared sets and disjoint sets at
each ordering of strengths. Keep the original signed choices so no retraining or
new observations can change the comparison. Check document signs and sensitivity
to omitting any one document.

This is an exploratory comparison. It was specified after WikiText results,
PG-19 development and the longer generations, before inspecting the PG-19
one-position test scores. The prompts and documents are reused.
