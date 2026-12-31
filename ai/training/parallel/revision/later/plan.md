# Do new words for the same decision select the same report?

## Before reading the new scenarios

The [first panel](../plan.md) showed that a comparison of intact records learned
on short examples did not transfer to records with several sentences. We tried
changing the unit **after** that test. With each sentence its own record and the
records leading up to a report treated as one larger example, both reports were
recovered on 14 of 16 pairs with repeated wording. Simply comparing word counts
gave 13. Both rules got zero pairs after the wording of the decision changed,
even though all 32 answers were offered. On the 16 freer narrative pairs, two
correct reports were never even available together.

We also tried changing how to locate a word that might signal a decision.
Counting from both ends can align `was` with `defeated`. On the wording panel,
requiring three consistent alignments corrected this. Under both methods the
strongest comparison on the books for choosing between pairings was easily
rivaled by spelling. With the three alignments, spelling gave 23 of 32 including
ties and six uniquely correct pairs. The new test will compare the different
sources of evidence with three consistent alignments.

## New requests

Four agents each write eight scenarios following
[these instructions](../replication.md). Each supplies two demonstrations with
opposite outcomes and a third request with an unfinished report. There are four
versions of the same request. Two repeat a word signaling the outcome and two
rephrase that word. The task is to identify which whole answer to produce when
the rest of the prompt is the same. Inference sees each request by itself. The
examples, decisions, old scores and choices of rule above predate inspection of
the new scenarios. The new prompts are deliberately designed to _allow_
selection based on one word.

Count every requested continuation, with no correction or removal. Compare on
all four fronts.

- How often can we recover both complete reports uniquely under the two repeated
  signals? This tests the revised choice of unit. The primary comparison for
  this question is whole sentences versus word inventories.
- How many of these cases survive under two **new** signals? Give all the
  comparisons in [signals.py](../signals.py). The lexical comparisons are
  exploratory; the sample is too small to rank many of them confidently.
- If the prompt includes enough information to align the new signals, can we
  recover the two reports? The primary comparison is between keeping and
  dropping the sign after one change of names in the exchange below.
- Does the correspondence still work through two changes of names? Give all
  results, including errors made even in the setting with extra evidence.

Also measure whole endings correct including ties, number of unique outputs,
number of pairs yielding identical answer sets, and how many pairs a choice
among the available proposals could possibly solve. The separately generated
answers and vocabulary are known only to the prompt generator and to scoring. No
choice or target length is supplied.

## Change the unit

[The new procedure](../blocks.py) retains each of the author's record
boundaries. Split further on the four frequent terminal marks in the earlier
Brown experiment. Match the final unfinished sentence to earlier ones by the
original rule. Treat each stretch **between** the best earlier reports as the
evidence leading to the next report. For the first one start at the beginning.
For each proposed prior report, align its entire preceding block and visible
report words as one row with the corresponding new row. Take changed intervals
between matched Masses and also their one-word changes when lengths agree.
Substitute these in the ending of that report. No recursive transfer is used at
this stage.

Among these proposed reports prefer the ones with the greatest number of
matching **complete prior sentences** in the two blocks, allowing multiple
occurrences up to the lower count. Compare taking each previous report equally,
copying, tallying words in any order, signed agreements from both ends of the
block, and matching whole sentences at the same position from the report. As a
control try inferring changes separately within corresponding sentences when the
two blocks have the same number of sentences. Keep the same voting and tie
rules.

## Change the word for the decision

On ties between two reports try the most recent pair of aligned earlier
sentences with a consistent changing position. Use the earlier longest
subsequence and all corresponding places in equal-width intervals. All three
pairwise comparisons must agree on the three positions. Keep changed alphabetic
Masses absent from their own prior report, requiring an alphabetic Mass absent
from the visible request at the new position. Score triples by their smallest
number of matching signed offsets between any two. Keep ties and require at
least one matching offset. If the new Mass agrees with one of the old, let that
alignment vote for its report.

Otherwise, for each old Mass ask how it compares to the new one. A difference
contributes one vote in the winning direction. Compare letters in order, narrow
frames in Tatoeba, shared immediate signed positions, shared pairs of
neighboring words and signed intervals in the main PG-19 training books. The
last includes asking which old word tends to accompany the new one, the converse
and which can take the other's place with the **other** old word at the other
end of the same ordered interval. Use up to 100,000 evenly spaced index entries
per Mass, using the less frequent endpoint to check an interval. Repeat the book
comparisons in Tatoeba. These are separate outputs, without learning which words
imply approval. Include every failure to locate the relevant positions. Report
the number of distinct cue pairs to expose reuse of any successful comparison.

## Supply corresponding records separately

The **same underlying exchange** has two transcripts. The names are different
and on every line the speaker and addressee exchange positions. For example, the
earlier pair of words might be `accepted` and `refused`, the later pair
`approved` and `declined`. The two wordings are supplied by the writer of each
scenario. A separate, deliberately constructed group of records can be included
in the prompt. Give the inference procedure these rows in scrambled order,
separately from the records being completed.

```text
Lira wrote accepted to Pera.
Pera wrote refused to Lira.
The other name for Lira was Doro.
The other name for Pera was Thal.
Doro wrote approved to Thal.
Thal wrote declined to Doro.
```

Treat the changing positions in the two earlier utterances as origins. Each has
evidence about which other Mass appeared at each **signed** distance. Pair the
two varying Masses at a shared offset. Change to those paired origins in
**other** rows by the same procedure used to
[transfer two changes](../../composition.md). Carry the original offset with the
inferred change. Look back at what occurred at this offset relative to the new
word in the transcript. Count a vote for the corresponding report if that Mass
occurs there. No word is specifically identified as a person, a name or a
marker.

Also try two consecutive name changes, stopping one round early, removing the
alias records, using unsigned positions, and interchanging the inferred
assignments by reversing the supplied correspondence. A trial reversing a cue's
assignment keeps the author's original desired answer for scoring. Test both
possible choices of which name appears with which outcome. No candidate report
is deduced from these extra records. They serve only to choose between the
interpretations of the cue.

This tests whether we can _use_ a supplied correspondence. It does not test
discovering that correspondence from free English. The extra records
intentionally have a form that allows the signed positions to remove the
ambiguity.
