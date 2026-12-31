# What can the final visible Collection supply on its own?

These are controls for the [recurrence study](../README.md), specified after
development and before running them on its test openings. Other studies have
used the same underlying splits. Development informed which two controls to
extend to every opening.

In the lead corpus each row is a different page. Place the first missing Mass at
zero and match the entire visible Collection at positions −1 through −w in one
occurrence. Use the greatest w supported by at least three training pages, with
no maximum width. The preceding words are free. A row boundary always blocks a
match. Count all occurrences, even several on one page. Resolve any tie by the
earliest contributing position in training file order. Use the same case folding
and punctuation as the parent. All three rules stop after six tokens or at End,
whichever comes first.

1. **Whole** counts complete continuations, including shorter ones ending with
   End.
2. **Column** counts the next Mass. Write the most common, retain every
   occurrence contributing that Mass and continue among just those occurrences.
3. **Refresh** counts the next Mass as in Column, writes it, then aligns again
   on the extended prefix. If even the final Mass occurs on fewer than three
   pages, leave the rest unanswered.

Compare all three on exactly the openings from the recurrence experiment. Report
exact next position including End, exact first two, three and six with at least
that many real tokens available and the entire reply through six including any
earlier End. Count gains and losses of Refresh against Column at six real
tokens, including net signs by page. Check how often the six real tokens written
by Refresh were absent as a unit throughout training leads and how often these
match the author. A whole or retained-column sequence always has a training
witness by construction.

Run Whole and Column again on every nonempty opening, including the full row
where the next answer is End. Score an initial abstention as a miss. Repeat
scores after excluding leads with a complete or 32-token match in any training
paragraph, following the [parent's overlap check](../ledger.py). Require the two
runs to agree exactly on shared openings. Recurring phrases and overlapping
openings within one page limit how independently these counts can be
interpreted.
