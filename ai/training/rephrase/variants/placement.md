# Does support help choose where to write?

After separating switches of location from switches of word in the link results,
we set one last check on independent prose. We counted opportunities before
choosing the panel sizes. The question is whether a gain in choosing a word at a
given place extends to **selecting the change**. The tested rules have no access
to the readings.

Start with the [same six saved single-word choices](plan.md) and use the highest
ranked offer across all positions. We use three variants in each of two
comparisons.

| Comparison                       | First    | Change the word at that same location | Let that rule also choose the location |
| -------------------------------- | -------- | ------------------------------------- | -------------------------------------- |
| Ordinary coverage                | Coverage | Parallel                              | Parallel                               |
| Spend a frame per row using both | Apart    | Both                                  | Both                                   |

Use all Brown development and Books development rows. Apply the same
[punctuation and length rules](repeat.md), with the same tokenizer for both
corpora. All positions can now compete, including capitals and repeated words.
Remove duplicate sources, ignoring case and punctuation, taking Brown first.
Also exclude matches to Tatoeba training and the words of any earlier display in
this variant study.

For each corpus, draw 96 eligible sources by a fixed hash for an overall check,
including abstentions as misses. Separately for each comparison draw 96
disagreements between the first two columns and 96 disagreements between the
second and third. For the relatively rare word changes at the position chosen by
Apart, keep **all** disagreements. Give each draw a different hash prefix. The
same source can be in more than one draw. Show any one output for it once only
and separate its distinct outputs into different batches.

Use the [existing rubric](../reading.md) and two fresh blind readers per
display. Record the lower score. Report paired gains and losses at 3 for strict
Meaning and 2 or above including nuance changes. Separate the two corpora. The
disagreement samples assess the particular decisions that could change the
result. Counts from the samples cover different numbers of possible
disagreements. Do not use their sum as a population rate.
