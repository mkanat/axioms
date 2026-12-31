# What can we write about a subject we have just read about?

An example illustrates why it can matter where a word appeared. Suppose we read
four pairs of introductions.

| First account         | Second account |
| --------------------- | -------------- |
| A (red) east.         | A east.        |
| A (blue) west.        | A west.        |
| A (purple) up.        | A up.          |
| A (silver blue) west. | A west.        |

Now give the writer `A (other) north.` and ask it to continue another account
beginning `A`. It could copy the opening parenthesis. It could take `west`,
which appeared most often in this position. Or it could observe that in three of
four examples, the second author went three positions ahead from the opening
parenthesis. For the new subject, that movement gives `north`. This writer then
changes the origin to the position after `north`, takes the period there and
chooses End. The [executable example](test_write.py) checks the complete
sequence.

## From four observations to two encyclopedias

The [paired corpus](../../corpus/simple/) gives us ordinary and Simple English
introductions to the same subject. We train on **154,231 pairs**, each with the
same title across the two editions. The writer reads only the two paragraphs.
Punctuation and repeated words count as positions. The text within each
paragraph can cross several periods. Neither titles as separate fields nor the
length of an intended reply are supplied.

- A **Mass** is a visible spelling after case folding, including punctuation.
  Several consecutive Masses can form an ordered Collection.
- **Mobility** is observed in the placement of these Masses and Collections.
  Align a supplied Simple opening with the ordinary text and compare the columns
  around that alignment with earlier pairs. Some observations agree on a
  spelling, some on a displacement. When they support the same answer in two
  orders of inspecting the columns, the writer can change its decision.
- The texts have a shared subject, giving one starting relationship of
  **Meaning**. The authors can disagree on facts, emphasis and chronology. The
  [unpaired alignment study](../align/) tests discovering related texts
  directly. Here we also ask what writing survives when trained on those
  discovered correspondences.

The [paper](../../../symbols.md) supplies the ideas of changing origins,
combining matrices of positions and using new agreements to seek further ones.
How to count votes, when to follow them and when to pass are
[experimental choices](procedure.md). After every new word the writer realigns
on its **own reply**. No future Simple word is supplied during that reply.

## Experiments

| Question                                                       | Where to look                                                             |
| -------------------------------------------------------------- | ------------------------------------------------------------------------- |
| How much can one recover after a prefix or from Start?         | [Development](development.md) and [comparison protocol](freeze.md)        |
| Did the result depend on the actual word or on its position?   | [Direction and varying spellings](direction/)                             |
| Can one move a boundary across intervals of different lengths? | [Independent interval tests](checks/)                                     |
| How can we preserve a needed repetition and avoid a loop?      | [Self-displacements and introductions](recurrence/)                       |
| What happens with new subjects and independent endings?        | [Fictional subjects](new/) and [independent article reading](../reading/) |
| How much can be independently regenerated?                     | [Ballot and continuation replay](replay/)                                 |
| How can I try a fresh passage or inspect each decision?        | [Run the writer](run.md) and [read its tables](results/)                  |

The [original design](design.md), [additional variants](second.md),
[choice procedure](calibration.md) and [matched interventions](interventions.md)
record how the questions developed. The two main comparisons ask for **six
actual positions after a nonempty opening** and, separately, the location of an
interval's far boundary. A pass costs a miss. An early End can only succeed in
the separate account of completions that include such an End.

Exact agreement is a demanding check with one answer per opening. There are many
other valid ways to write about the same subject. Conversely, a plausible
sentence can introduce a date, name or place that the source does not support.
We retain both copy controls and readings with access to the supplied source.
