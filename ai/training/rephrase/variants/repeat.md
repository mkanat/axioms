# Repeat the comparisons in new contexts

The PG-19 test readings suggested a benefit from adding bounded parallel
evidence to the rule that spends shared frames for rows containing both words.
That was a secondary comparison. Among 84 disagreements, 20 acquired and six
lost grade 3. Six gains came from simply restoring the original coverage choice.
The main parallel rule gained 25 and lost 18 against coverage in its 217
disagreements.

We decided after these results to check the same two comparisons on **other
occurrences of the same words**. The new evidence concerns contexts. The
opportunity to benefit from particular words repeats. Some words will have no
suitable occurrence.

- Use the same full training inventory and saved decisions. Include all 87
  spellings where apart and both disagree, and the 219 where coverage and
  parallel disagree. Their union contains 248 spellings.
- Draw one new source per available word separately from PG-19 development and
  Brown training. The earlier Brown reading used the test split. Use the
  [existing procedure](plan.md) for punctuation, length, priority and spelling.
  In Brown re-tokenize using the same tokenizer as the original rephrasing
  check. Exclude sources repeating any word sequence from a PG-19 test display
  or from Tatoeba training.
- Have two fresh blind readers per batch use the [same rubric](../reading.md).
  Ask whether the increase in grade 3 in each comparison persists, count paired
  gains and losses and check how many gains come from restoring a coverage
  choice. Also report scores of 2 or above and check the effect of excluding
  `permitted`. Keep the two sources separate.
