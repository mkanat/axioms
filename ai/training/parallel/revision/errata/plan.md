# Which spelling does the book contain?

A reconnaissance of the first 3,000 training books found notices like
`' villanous ' changed to ' villainous '` as well as the opposite order
`' between ' amended from ' beween '`. We will test whether the words between
quoted alternatives can tell us which Mass occurs in the rest of the book. The
task concerns an observed position in a **whole book**. We cannot assume that
the notice was followed or that the appearance elsewhere is in the passage
intended by the notice.

Use only PG-19's training books. Fix the first 14,300 in their prepared order
for learning and reserve the remaining 14,300 for testing this procedure. The
pilot lies inside the former. Other experiments have used every part of these
data.

1. Search the first and last 75 paragraphs for a mention of transcribing or
   errata. In the 75 paragraphs starting at each match, seek two separately
   quoted words, distinct and made of letters, separated by one to six tokens
   containing no quote. Keep case, word order and punctuation. We supply the
   search cue for finding these documents, without any list of words expressing
   correction.
2. In the book outside the searched blocks, check which of the two Masses
   occurs. Report both, neither and each one alone. For the last two categories
   ask which appears. Use only their counts from the learning books to infer the
   meaning of a position around the quoted words. Count support across
   **books**. Keep overlaps and ties explicit. Repeat with no ordered spelling
   pair shared with learning books in either direction and one count per
   distinct combination.
3. Test matching the entire intervening Collection. Report coverage and what is
   lost using first or last occurrence alone, both on all answers and separately
   when each direction is correct. Resolve unsupported choices by giving both
   sides equal credit. Compare with choosing the spelling more frequent in the
   first 14,300 books.
4. Also try matching tokens one by one, at signed offsets from the two quoted
   origins. Compare with pooling their evidence in any order and with projecting
   the entire choice from another book's most closely aligned phrase.
5. The second spelling may nearly always be right. Check the minority direction
   and counts per title. Investigate groups for which the two alternatives are
   both familiar words and how well these procedures handle them. This is a test
   with two visible candidates. Pursue open continuation separately if enough
   text shows a position where a reader could use the correction.

As in the other [prompt experiment](../plan.md), we will record which follow-ups
use information from test results.

## Details fixed from the first half

The extraction uses separate single and double quotation marks, including curly
double quotes. It accepts any of these as a quote on either side of a word,
including straightened apostrophes. A start line contains the letters
`transcrib` or `errata`, ignoring case. The quantity test counts exact spellings
outside the same note blocks in the first 14,300 books. We report the smaller
group in which both spellings appeared at least 50 times there and one count was
at most twice the other, as well as all rows with 50 occurrences on both sides.
For a rare-spelling check keep pairs in which neither spelling appeared there.

For each intervening phrase and outcome, keep the set of supporting books. A
book can support both directions. Each such combination of book, phrase and
direction contributes once. Compare with the word at each signed position from
each quoted origin, again giving a separate vote to each supporting book per
column and side. With order removed, give one vote per book and side for each
distinct word shared with the phrase. For the closest complete phrase, take only
phrases in the earlier books offering at least one shared word. Prefer more
aligned positions around both quoted words, then more shared words in order,
then closer lengths. Pool tied books once per side. These comparisons ignore the
quoted spellings themselves. Compare the vote for the first side with the vote
for the second side. Ties are worth half. Include only one-sided observations in
learning the direction in every case.

For the distinct comparison, remove any unordered pair of spellings appearing in
training notices, including ambiguous ones. Then take the first occurrence in
prepared order of each ordered pair of words with its exact intervening phrase.
Also report previously unseen phrases and the small diagnostic subset on which
first versus last actually changes the result between nearly identical
intervening phrases. The directional comparison uses `changed to` and
`changed from`. This wording was selected from the learning portion. Report mean
success per book and total exact credit, including ties.
