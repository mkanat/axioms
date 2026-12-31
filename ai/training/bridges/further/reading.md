# Reading individual positions

For each new word in the primary panel, scan D by paragraph. Consider tokens
from the start or just after a terminal mark through a terminal mark (`.`, `!`,
`?`). Require five to 22 letter-initial tokens, at most 26 tokens including the
final mark, one occurrence of the word and no other word from this set of four
or the two sets of origins. Select the book by smallest digest of word and book
ID among eligible books. Use the earliest qualifying passage in that book. Show
the original case and tokenized spacing. A mark can split an abbreviation or
leave a fragment. If no display qualifies, comparisons involving this word
contribute zero.

Each group supplies up to six comparisons. A reader sees at most one from a
group. We shuffle the comparisons, reversing the order for the second reading.
[assess.py](assess.py) prepares the files and restores grades to the two uses by
a digest of their texts. Only the grades and identifiers are checked in. The
following text supplies the criteria for each agent.

## Instructions to readers

Each row has an ID and two English passages. Compare only the words in square
brackets as used there. The passages may use older English, varying punctuation
or fragments. Judge each row independently. Write two letters.

For the first letter judge closeness of the **concepts in these uses**. Ignore
mere changes in inflection when assessing the underlying concept. Use S for
substantially the same meaning. Use O for direct opposites. Use C for close
alternative senses of the same concept or close members of a narrow kind (such
as oak and pine). Use U for everything else, including sharing only a broad
category, topic, association or grammatical role. Use X only if a word's sense
is too unclear to judge.

For the second letter, **swap the two marked words** in these passages. Keep the
spellings and all surrounding words exactly as they are, allowing case changes.
Use Y if both positions remain grammatical with the words exchanged. A strange
or false claim can still be grammatical. Use N if either exchange is
ungrammatical, including errors of number or tense. Use X only where you cannot
tell.

Return one ID and one two-letter code per line in the original order. Do not
consult outside material or other batches.
