# A follow-up with other words in the same notice

This is exploratory. After the [first pass](plan.md), I saw a case in pg31195
where `befel` appeared in the excerpt immediately preceding
`' befell ' amended from '`. Could that position yield the missing word? I also
saw several main-sample misses where the editor kept the word and changed just
the punctuation. The first writer always changes the spelling.

I checked these possibilities in the earlier 14,300 books before applying the
following rules to the second half. Of 315 complete two-choice pairs with strong
first-side phrases, the second spelling was present in the paragraph before the
opening in 11. The nearest different spelling in the immediately preceding quote
recovered one in 16 attempts. Of 8,683 strong open prefixes, 211 had an earlier
instance in that book of the same first word, phrase and opening mark. The next
token matched that earlier answer on 189. A previous example with the same
phrase and mark repeating its first spelling was much weaker evidence that the
current example would also repeat it, with 88 matches out of 273.

Keep the frozen main prefixes and compare with their original joint answers. Use
the earlier positions in these ways, in each case falling back to joint if there
is no such evidence.

1. Seek a different aligned spelling in the same paragraph before X, either
   anywhere or inside the most recent pair of quotation marks. Prefer smaller
   interval cost, then the most recent word. Separately check the first-side
   phrases that prompted this question.
2. Take the latest previous occurrence in this book of the same X, phrase and
   opening mark. Use the alphabetic word observed there. Include earlier
   observations in this paragraph whenever the word is already visible. Compare
   with taking the latest observation with any X and with looking only in
   earlier paragraphs.
3. Look at the most recent previous observation with this phrase and mark. If
   its answer exactly repeated its X, try repeating ours. Then require one or
   two punctuation marks after the repeated word before a quote, and finally
   require those same marks after our X somewhere in the visible body. This
   tests a proposed reciprocal use of positions. Keeping the same word may
   indicate movement of a smaller Collection. Test the effect of dropping each
   restriction.
4. Combine exact reuse first and the most restricted punctuation rule second.
   Score the next token and a short continuation through the next quote. For
   reuse, copy the earlier word and the next quote, including up to two
   intervening punctuation marks if observed. For the punctuation rule, replace
   the previous word, keeping the marks and quote. Otherwise use the joint
   answer and the previous closing mark of X. An empty prediction, missing
   closing quote or extra intervening token counts as a miss.

Report changes across all main openings and the exact number where each
candidate rule applies. Compare also with the strongest predeclared lexical rule
that always favors attested words. Learning and evaluating remain
book-separated. These cases have already contributed to other scores, so the
result can motivate a new test but cannot count as independent replication.
