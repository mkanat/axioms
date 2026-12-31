# Which earlier example should set the ending?

This study follows the failure on corrections in
[combining facts](../composition.md). After exploring the earlier prompts, we
decided to vary the **other rows that mention the same name**, while keeping the
unfinished row the same. We will also look for spelling changes in
[actual books](errata/plan.md).

## Claim at risk

If two different completions match the exposed Masses in the same positions, the
other uses of those Masses in this prompt might tell us which completion to
follow. The corresponding Masses can themselves supply new origins. We want to
know whether signed positions or a second change of origin add anything to
simple counts of shared words.

We will measure whether the _same_ procedure can handle both a genuine change
and a refusal to make that change. The older [A](../novel_a.tsv) and
[C](../novel_c.tsv) prompts supply **no general demonstration of the
exception**. Replaying them will be exploratory. Their results were already
known when we began.

## Procedure

Follow the [earlier rules](../composition.md) for tokenization and finding the
best prior rows. Give each such row one proposed ending by the two rounds of
transfer already called `twice`. The training text for that transfer consists of
this prompt. No answer choices or length enter the procedure. Keep the complete
proposed ending including punctuation and End.

We will also try **choosing among** these equally aligned examples. For each,
align its visible portion to the unfinished row. Find the changed Collections
and the changes inside those Collections as for `split`. For each proposed
change of origin X to Y, use other records of the prompt to look for the same
word in the same signed position relative to X and relative to Y. Omit all
equally best examples from this comparison. Count matching occurrences up to the
smaller multiplicity, measuring from the nearer edge of each origin. Add over
the different pairs.

Choose examples with the most agreements, then use the changes inferred in one
further round as fresh pairs of origins to settle ties the same way. This is the
primary new rule. Each equally best example casts one vote. Give the result with
the most votes. Divide credit equally across remaining ties among distinct
endings.

We will compare these choices while keeping the proposed endings fixed.

- Give every tied example a vote. Also try the first, the last and the least
  preferred examples. Count separately whether **any** example offered the right
  answer, an upper bound for this selection.
- Stop after the original changed words. Try both rounds with order removed from
  the comparison, and with only the side of the origin preserved. These controls
  still use order when constructing the ending.
- For a separate test of new wordings, use evidence from English Tatoeba
  [two-occupant frames](../../bridges/README.md) to settle ties. Count the
  number of narrow frames for each distinct pair of different words in a shared
  relative position. Compare using spelling overlap alone. The evidence predates
  the new prompts. It can include opposites.
- Report the earlier `links` as well as `twice`. The two can generate different
  sets of candidates.

## What is being varied?

First build explicit parallel records. Change two factors separately. One is
whether the successful change has a distinct Mass as signal or only a different
order of the same Masses. Another is whether the signal occurs with the name or
in a row with a second identifying word learned from the name. Counterbalance
which earlier case illustrates a successful change and the order of both
possible choices within its request. Keep an unrelated case with a contrary
outcome. Interchange its signal with the requested one, so both sides of each
experiment have exactly the same Masses. Check that renaming the Masses does not
change the result. These are tests under constructed conditions.

Six new agent sessions were given [instructions](authors.md) before the new
algorithm was run. Each is writing eight independent pairs with a fixed
unfinished line, a real change and an apparent change or refusal. Two agents
write parallel examples using the same signals throughout, two alter the wording
of the signals and two write less restricted narratives. They cannot see
predictions. We will keep their answers, including any defects, identify
violations of the intended design, and report all 96 items. These are exercises
with one desired wording each. The authors and any readers share a model family.
They do not participate in inference.

The primary result on new prompts is the number of pairs on which **both entire
endings are uniquely correct**, comparing the signed rule with `twice`. Also
count exact fractional credit per item, correct changes and correct refusals
separately, the number of pairs for which the outputs are identical and results
by author condition. New wordings, narrative and order comparisons will be
reported separately regardless of outcome.

The procedures and their digests will be recorded before examining the new
prompts. Any changes after this point will be labeled exploratory.

## A follow-up before opening the authored prompts

On our own controlled examples, changing a one-word choice to two words shifted
several punctuation marks. With the original signed comparison that could
outweigh the only word signaling an approval. A second issue arose when a new
change used as an origin was exactly the disagreement between a refusal and
approval. Scoring it where it was discovered could reward the **wrong** pairing.

So we added a separate comparison. Keep the whole matching row outside the
changing origin intact. For a second change of origin, discard every row
containing any of the earlier changed spans before counting matching rows. We
will compare the direct count, both rounds, removing order from the comparison,
and using the signed preferences only to settle ties. These methods were added
after seeing the controlled cases. We have yet to see any of the six new panels.
Keep the original primary result and show all comparisons on the new panels.
