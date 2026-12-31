# An exchange, one position at a time

Here is an invented reading of the first integer case in the
[test fixture](fixture.py). Six positions need not end at a sentence boundary,
and the last three visible positions can include punctuation.

| Text | Earlier Collection | Intervening word | Last three visible | +1 | +2 |
+3 | +4 | +5 | +6 |
+7 | | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | |
Training | Marlow | opened | in June . | Marlow | now | serves | the | eastern |
district | … | | Supplied | South Ridge | opened | in June . | | | | | | | | |
Issued | | | | South | Ridge | now | serves | the | eastern | district |

The two Masses appearing together as **South Ridge** occupy the place occupied
by **Marlow** on the training side. Replacing Marlow by the entire Collection
displaces the later positions by one. The training Mass `district` at +6 now
occupies +7. If we append to the written six from the original donor's +7, we
skip it.

The [paper](../../../../symbols.md#alignment-of-collections) distinguishes exact
positions from what can be placed there. Ask four separate questions about this
output.

1. **Did any source contain those six together?** In this fixture the answer is
   no. The only occurrences of the two new Masses before the cut are in the
   supplied text.
2. **Which pieces were available?** `South Ridge` appeared in the supplied text.
   `now serves the eastern` appeared in training. The longest whole piece of the
   reply that we can find is four positions. The least number needed to cover
   the six is two.
3. **Which ordered pairs had to be put together?** Both `. South` from the
   visible ending into the answer and `Ridge now` inside the answer were new.
   Every other adjacent pair in the six was observed. The earlier expression
   `South Ridge` was available long before the first new pair.
4. **Was a width change necessary?** The recorded donor used one. Other fixture
   passages permit exchanges of equal width as well. The fact that this donor
   demonstrates displacement does not by itself eliminate other ways of
   obtaining the same six. The [alternative passage search](flanks.md) tests
   that question.

The example gives words to a test of the **recorded proposal**. The component
ballots are hand specified to exercise the audit. This is not a claim that the
main writer would choose this passage after training on a few such sentences.
Shared placement can explain the repeated role of a name without deciding what
either name refers to.
