# Composition test plan

Written after inspecting training substitutions and counting eligible rows,
before generating or judging the test outputs. This is a new evaluation on the
existing Brown split, already used for other experiments.

## Population and claim

Learn one substitute per lower-case alphabetic word occurring at least 50 times
in Brown training. Use exact supplied tokens including case and punctuation.
Collect distinct ordered pairs of immediate neighbors seen **together** around
the word in one sentence, with boundary markers. Among other eligible training
words choose the largest intersection divided by union of these sets (ties
lexicographically last). Keep the choice only if it shares at least five pairs
and scores at least 0.05. Freeze the map before reading held sentences. It
receives no sentence clues.

Count one opportunity per Brown test sentence of 6–28 tokens ending in a
separate period, question mark or exclamation point. Require three distinct
mapped words, at least two adjacent. Require **each** replacement pair to be
unseen in training at its resulting signed distance within a sentence. Also
count stricter novelty where the words never appeared together at any distance
in either order. Select the triple with highest minimum score, then highest sum,
then shortest span, then earliest indices. Novelty and proximity select the test
positions, never the substitute.

The claim is that whenever all three separate edits pass, the three double edits
and the triple edit also all pass. One clear counterexample refutes a guarantee.
For a practical benchmark, tolerate an interaction failure in 5% of these rows.
Compare the four combined results with their component singles and report the
frequency of at least one failure per row, including a separate count of triples
that break despite all six simpler edits passing. Also compare the rule “allow
exactly when all component edits work” with actual judgments, counting both
exclusions of good constructions and admissions of bad ones.

## Power and stopping

Draw rows independently and uniformly **with replacement** using Python
Random(20270101) in file order. Save one decision per distinct construction and
reuse it on duplicates. Stop the primary count at the first 320 draws whose
three single edits pass, irrespective of their combined results. Judge in
batches, retaining all overshoot decisions for audit. Report distinct rows and
documents. Under fixed labels, conditioning on all singles passing samples
uniformly with replacement from that finite subpopulation. Duplicate draws are
part of this design. This inference concerns these rows under this rubric,
without assuming documents are drawn independently from English. It does not
measure reader error. Show sensitivity to omitting one document at a time.

For 320 draws use exact binomial tails, 0.025 per direction against 5%. At most
eight failures supports a lower rate (null tail 0.01963, power 0.99455 at 1%).
At least 25 supports a higher one (0.01947, power 0.92298 at 10%). Intermediate
counts are inconclusive on this benchmark. A fivefold improvement and a doubling
are both practically important. If uncertainty remains on combined outputs,
require the conclusion to hold with all such ambiguous rows counted either way.
Report a 95% exact interval.

## Targeted check

Separately use **all** eligible development sentences at a relaxed minimum score
of 0.035 with the same word count and shared frame requirements. Instead of
requiring every pair unseen, require adjacent edits of “the” to “a” and a
following word starting with a consonant letter to one starting with a vowel
letter. Use the same triple ranking. This probes a specific article agreement
failure suggested by the training map. Letter class is only a sampling cue.
Readers decide actual pronunciation and syntax. Never pool these with test
rates.

## Reader instructions

Accept the known original automatically. Present every distinct changed sentence
to two independent readers, with the method, original and related variants
hidden. Use random opaque IDs. Have a third reader resolve every disagreement or
uncertainty before analysis, recording reasons. Score only grammar in the entire
sentence as written, ignoring tokenizer spaces. Allow any grammatical reading in
ordinary written English, including reported speech and established
constructions of the period. Nonsense, unusual vocabulary, inelegance, unlikely
events and changed meaning all pass if syntactically possible. Reject a form
requiring a repair such as agreement, article choice, verb form, missing
argument or an extra word. Do not invent a proper name, quotation or new lexical
category to rescue it. Mark genuinely unclear cases uncertain. Count exact,
accepted, failed, uncertain and abstained separately.
