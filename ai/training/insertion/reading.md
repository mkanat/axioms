# Instructions for independent readers

Read only the assigned panel and these instructions. Do the reading yourself
without consulting other results, a dictionary, a model, or outside sources. Use
shell or Python to read the file, transcribe your decisions and verify the
labels. Do not automate the judgments. Each panel is a tab-separated text file
under `tmp/symbols/insertion/blind/`. In that directory write one file with the
same stem and the extension `.ratings` instead of `.tsv`. Preserve the order and
ID of every row. For each write just the ID, one tab and your one-character
label. No header. No other file edits. Verify row counts, IDs and the alphabet
of labels. No Git. Report the number completed without examples.

## whole

The two fields are an ID and one proposed English sentence from a story. Judge
the **entire sentence** as written. Ignore capitalization, spaces before
punctuation and ordinary punctuation omissions. Allow natural older English.

- 0 for incomplete, malformed or ungrammatical text.
- 1 for a formed sentence that is implausible, unnatural, contradictory,
  confusing, or needs specific invented background to make sense.
- 2 for an ordinarily natural, coherent sentence. The latter part should make
  sense in the situation established earlier. Mere grammaticality, word
  association, or being able to invent a supporting story is insufficient.

## match

The fields are an ID, two unfinished English story openings A and B, and ONE
proposed ending. Which opening does this ending fit better? A or B for a
specific clue in the ending favoring that opening. Use ? for no real basis to
choose, an even match or meaningful uncertainty. A topical clue can suffice even
if the full sentence reads badly. Do not force a choice.

## strict

The two fields are an ID and one proposed English story sentence. Reconsider the
whole sentence independently. Use 1 only for grammatical, natural and coherent
writing that continues the situation it sets up. Check the literal sense, time,
dependencies, participants, reference, and implication of each added phrase.
Reject dangling modifiers, unintroduced individuals required for the thought to
work, unexplained non sequiturs and endings that require inventing a special
situation or supplying missing words. Ignore capitalization and spaces before
punctuation. Allow idiomatic older English. Use 0 for anything failing this high
bar or for uncertainty.
