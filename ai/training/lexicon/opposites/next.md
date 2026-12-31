# Follow-up on writing after a shared origin

The [first plan](plan.md) is closed. The paired comparison in the articles
favored retaining the literal answer. Of its 1,503 lost hits, 678 were on
`both the X and`. In the same book inventory we already had
`both the X and the`. This suggests that the missing position may still **belong
to the interval** between X and its partner.

Fix the following actions and replies before applying them to any remaining
article, speech or book split. We have seen those corpora used in other studies.
We have seen information about their sizes and file layouts. We have read the
earlier aggregate results in this study, including the dictionary and judgments.
The only evidence the writers can use consists of the original books, word
exchanges and positions in the sealed inventory. The [second seal](next.sha256)
covers the procedures and the tables of replies. The questions below include
alternatives to check how a result arises.

## When equally many witnesses support two different words

Use exactly the same set of literal witnesses as before. If the largest count is
tied, keep every tied spelling, including punctuation and End. Change **only**
the decision in such ties. No list of eligible answers comes from the passage.

- The original `visible` priority takes the earliest witness. The stronger
  `suffix` control counts X M Y, dropping U. If still tied take the earliest
  original witness.
- The question for `ordered` is whether the same **directed** pair X, Y after
  **any** of the 29 earlier origins and matching interiors can settle the tie.
  Count exact occurrences, once per position, retaining all answers even outside
  the original exchange set. Use `suffix` if still tied. Compare omitting U
  (`bare`), reversing X and Y (`reversed`), counting both ways (`both`), or
  requiring X and Y to share a complete utterance frame to get the extra vote
  (`eligible`). Also repeat with U and without it after excluding the whole
  current M (`other`, `other_bare`). Reversal can only contribute if Y was an
  eligible first word.
- Realign **X** itself. Count different other first words Z which permit U Z M Y
  (`origins`), restrict Z to those sharing at least one complete utterance frame
  with X (`peers`), then also require X and Z to have two books with Joint
  support (`contrasts`). This last step tests whether a proposed distinction of
  Meaning can help find another position. All of these rules also use `suffix`
  if tied.

Report all openings and separately ties with and without evidence through U.
Compare changes with both literal controls. These new rules use occurrences
within the openings, whereas the first plan ranked most partners by distinct
books.

## When the next word may still belong to M

Keep U and X at the same positions. Look for a retained origin with exactly one
extra position D appended to M. Require that D followed the shorter alignment
more than half the time, across all eligible X in the books. Exactly two
qualify. After `between the X and` the next word was `the` on 40,104 of 70,102
uses. After `both the X and` it was `the` on 10,960 of 19,657.

1. If no direct witness through U exists, write D for such a shorter alignment
   (`expand`). Otherwise retain `visible`. Compare dropping X on every
   unsupported U (`pool`), requiring a strict majority (`majority`), retaining
   the original partner rule on the remaining cases (`expand_use`), and settling
   all remaining ties as above (`expand_suffix`, `expand_ordered`). The `pool`
   label here describes this follow-up action. In the first plan `pool` meant
   omitting both U and X everywhere.
2. Issue **two tokens at once** on every shorter alignment which permits D, even
   when there is a direct witness. Issue D and take the forecast for the longer
   U X M D. Neither actual token is visible, and both must match exactly.
   Compare second positions from the original `visible`, `last`, `pool`,
   `joint`, `inside`, `direction`, `other` and `use` methods, and `suffix`,
   `ordered` and `peers` above. The unrestricted `literal` control first writes
   the old one-token answer, then the most frequent second word after **its own
   first word** among the same literal witnesses, earliest occurrence breaking
   ties. Stop on End. The `hybrid` action uses D followed by `ordered` if the
   literal action already gave D or there was no direct witness through U.
   Otherwise keep the literal pair.

## Which passages

Use both withheld splits of [articles](../../corpus/articles/README.md),
[parliamentary turns](../../corpus/speech/README.md) and
[PG-19](../../corpus/README.md), reporting each split and the sum within its
source. They were not used to choose either action. Treat the articles as
primary because they had the largest number of changes in the first study. The
book holdouts include passages and editions also found in the book count. For
another descriptive comparison use all of Brown and the training pages of
WikiText. The latter overlaps the article source in subject and language. Keep
all five sources separate. Count first and second answer positions even if
punctuation, absent from the writer's vocabulary or End. Count passages helped
and hurt by net hits per document and report the same comparison grouping all
identical U X M openings. A document is a page, book, whole turn or Brown
source. These sources are much smaller than those of the first study. Even
strong local improvements could involve few distinct origins.
