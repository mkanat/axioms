# Test of automatic reciprocal choices from books

We learned that the supplied `jumped` and `leaped` choose each other using the
intersection over union of complete immediate neighbor pairs. At 100M training
tokens their score is 194/1,786. We set the training thresholds after seeing
that example. We know how many pairs meet them and have seen several examples.
We have no construction judgments from this experiment yet.

Require each word to be the other's **unique** highest scoring substitute, at
least 100 distinct shared frames and a score of at least 0.10. Apply both
thresholds after ranking. Use every lowercase alphabetic training token as a
possible substitute. Preserve case and punctuation everywhere, with no boundary
marker. Use the [three training prefixes](../scale/README.md) of PG-19. This
yields one, 59 and 606 unordered pairs respectively. The rule receives no clues
from the position it will be asked to fill.

## Population

Use 2,000 other PG-19 books, indices 2,000 through 3,999 in the digest order of
books after the first 200M training tokens as in the
[Brown transfer plan](../single/books.md). These books have no ID in common with
the preceding 2,000 or the separate composition panel. Require whole supplied
paragraphs of 6–45 tokens, starting with a capital and ending with a separate
period, question mark or exclamation mark. Exclude repeated source paragraphs
and exact copies from any of the 100M training tokens. No language filter beyond
the prepared corpus. Count internal lowercase alphabetic slots.

Require a **new signed neighbor** for the proposed B. At least one of the two
required word adjacencies was never witnessed in this prefix in this direction.
Also test the stricter requirement that **both** are absent. No other choice is
substituted when a placement is ineligible.

## Questions and decision

1. Does the 100M rule pass at least 95% on a designated new use per source word?
   Keep the first by digest for every source with an eligible use. Repeat using
   two new sides, one per source again. Also tabulate both directions on pairs
   for which both are testable. For each check show sensitivity to excluding the
   user's supplied examples and the entire set of pairs selected for the earlier
   Brown-to-books study.
2. Does it pass at least 95% on a designated use per **book**? Keep the first by
   the same digest over all eligible uses in each book. This allows common words
   to be chosen repeatedly. It addresses a different population.
3. Repeat the source-word census for 1M and 10M with the same site priority.
   Count coverage over all held slots, shared proposals and changes. Only
   compare as paired results when both the underlying paragraph and position are
   identical. Do not infer a change in transferability from changes in the
   vocabulary. Show the grammatical outputs missed at smaller sizes. No
   optimization or additional cutoff search.

Review **all** those designated constructions. These finite inventories give
exact answers under the rubric, including any departure from 95%. There is no
sampling test. Record accepted, definitely failed and uncertain counts. A claim
fails if well-defined errors exceed 5% even with every uncertainty allowed.
Count only accepted judgments toward meeting the target. Report where the
verdict changes when using both original readers' votes instead. Use independent
readers with the [same grammar criterion](../single/rubric.md) and blind review
of every split. Reuse identical displays and interleave 150 unchanged controls.
Construction scores have no effect on the rule. These are book paragraphs and
selected word pairs. A finding does not determine the rate for untested words or
the rest of English.
