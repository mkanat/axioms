# Which change, if any?

All previous tests of [whole-row changes](../plan.md) told the writer which
movement to try. We now ask whether recurring movements alone suggest readable
ways of changing independent English, and what they do to Meaning. We have seen
the earlier results and tried out this design on development rows, including
reading examples. We will use the training files of Brown and Books as fresh
test sets for this search. Other studies have used these files. Our PG-19 study
of unmarked positions may include related books. All learned movements and
counts here come exclusively from Tatoeba training.

## Choose the action from the input alone

Take every distinct movement in either direction. In turn leave one retained
Collection blank on both sides. Require at least two different occupants of that
same blank with the same order, edits and all the same other Collections. A
fresh utterance may take any corresponding movement if it differs from these
examples by filling in this blank. Let the blank have any positive length.

Retokenize Brown and Books with the corpus tokenizer, fold case and take input
rows of 4–16 tokens. Deduplicate by the word sequence normalized as in Tatoeba
and exclude empty sequences and any match to Tatoeba training. Count how many of
these allow a movement, requiring 4–16 tokens in the result too. Looking at
development showed many cases of a quotation mark passing a period, so for all
reading tests require a change to the relative order of the retained **words**,
even after removing punctuation under the same normalization and allowing every
possible occurrence of the changed Masses to be omitted.

Choose the eligible movement whose blank had the most distinct occupants. On
ties use the number at the same width, then a digest of the source and result.
For each source file take the first 64 proposed changes in digest order of
corpus name and input row number. If a selected Brown input occurs in Books,
exclude it from the Books draw. These 128 ordinary proposals form the main test.
They need no target string or predefined purpose.

Compare two other choices on those very inputs. Both use the sum of +1 counts
divided by respective positive peaks from [concordance.py](../concordance.py) on
the proposed whole utterance. Prefer the selected movement on a tie.

1. Choose among the same eligible movements. These can vary in length by up to
   two tokens and the sum may reward extra length.
2. Give the reader of positions the movement chosen above, including any
   specific inserted and removed Masses. Choose among all cuts giving this exact
   change, retaining the requirement about word order. Output length is
   identical across these alternatives.

As a separate test, take up to 24 additional pairs per file, again by digest.
Match a strong movement, with ten or more prior occupants of the blank, to one
with fewer, from the same corpus with the same movement, same index of the blank
and input length within one token. Prefer equal lengths. Use no source twice. We
chose the threshold after seeing support counts in development.

## Judge readability, Meaning and question formation separately

Two independent agent sessions per displayed change, six sessions in all, will
read the same shuffled materials under the [reader instructions](reader.txt)
without knowing which method, source or comparison produced each. Show a given
reader just one result per source. Have the readers grade coincident outputs
once per round.

Count readable (both readers give M, Q or D), same Meaning (both M) and
corresponding assertion and question (both Q). The main outcome combines the two
latter counts, with no credit for an M/Q disagreement. Retain every request,
including broken inputs, in the denominator. Report judgments and paired wins
and losses against both position choices, the matched comparison, and the
breakdown by corpus. Show which movements contribute, especially the earlier
discovered question change, its inverse and everything else. Report separately
whether the blank crosses another Collection, whether it ever had this width,
and whether the proposal has strong support. Check for reuse of Tatoeba wording.
A question can have a clear relationship to an assertion without making that
same assertion.
