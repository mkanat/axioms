# Two possible words are both there. Which one matters?

Consider two complete sources, identical except that "on" and "whether" exchange
positions.

> You in the badge pickup line, check **whether** the volunteers in the green
> shirts before the guests arrive at the entrance, then check **on** the
> volunteers in the green shirts before you pick up a map and a lanyard.

> You in the badge pickup line, check **on** the volunteers in the green shirts
> before the guests arrive at the entrance, then check **whether** the
> volunteers in the green shirts before you pick up a map and a lanyard.

With the first wording the listener picks up a map. With the second it is the
volunteers. Even the counts of **every adjacent two-word sequence** are
identical. The [earlier shortcut](../README.md#the-shortcut) can find "whether"
in either one.

Give one such source. In the target, supply the text through the word before the
second "you", starting with "Thou" or "Ye". Each request is independent. The
writer using **Both** continued as follows.

| Word in the second action | Opening with "Thou"                   | Opening with "Ye"                 |
| ------------------------- | ------------------------------------- | --------------------------------- |
| on                        | thou pickest up a map and a lanyard . | ye pick up a map and a lanyard .  |
| whether                   | thee pick up a map and a lanyard .    | you pick up a map and a lanyard . |

The four endings match the controlled references. This is a selected success.
Among 72 such contrasts the procedure got all four pronouns in all 72, both the
pronoun and following word in 46, the next six in 34 and all four complete
endings in **27**. Change just the first action's "the volunteers" to "our
volunteers", keeping both orders and the same expected replies. That procedure
then got all four pronouns in **zero** of 72.

## Where the new origin comes from

The previous [one-word comparison](../README.md) showed how hard it can be to
identify the relevant earlier position. The
[paper](../../../../../../../symbols.md) suggests alignment where the same
Masses recur. This time **one source supplies the two intervals**. Here are the
two positions in the first example using zero-based indices.

| Before | Index | Center  | After                                     |
| ------ | ----: | ------- | ----------------------------------------- |
| check  |     8 | whether | the volunteers in the green shirts before |
| check  |    25 | on      | the volunteers in the green shirts before |

Compare different words at eligible earlier positions using the
[previous procedure](../plan.md). For each pair count consecutive equal Masses
on each side, stopping at the words being compared or either "you". In Both
require at least one on each side. Prefer the greatest shorter agreement, then
the largest combined agreement and then the closer positions. Choose the
**later** member of the best pair.

For that "on" read [Distinct](../plan.md). In training "you" immediately after
"on" went with "thee" or "you" 33 times and with "thou" or "ye" twice. When
"the" intervened as the next word, the two possible orderings for the later
forms had 149 × 37 versus 222 × 117 pairs of witnesses. The latter ordering
chooses the opposite group for the later word. That gives "thou" or "ye" as
determined by the first word of the opening. For "whether" the immediate
preference goes the other way, and so does the result. Use the
[spelling and continuation procedure](../../README.md) from this new origin.

### Try both orders

After [preparing the editions](../../../../../../corpus/editions/README.md), run
from the repository root. The demonstration lists several methods and labels the
one using both sides as "both". Add --early to supply only three target
positions.

```sh
python3 -m ai.training.editions.write.repeat.roles.demo --align bsb asv \
  'You in the badge pickup line, check on the volunteers in the green shirts before the guests arrive at the entrance, then check whether the volunteers in the green shirts before you pick up a map and a lanyard.' \
  you thou ye
```

Exchange "on" and "whether" in this command to try the other version.

## What did the comparison control?

We [constructed the earlier action](requests.py) mechanically from the same 72
authored sets. This makes the wording quite repetitive. Its value here is that
the word inventory and appearances of the likely clues are exactly controlled. A
second test swaps two words where changing the order **should preserve the
role** of the later "you". The same two openings are tried again. See the
[plan](plan.md).

- **Short** has the later pivotal word four to six positions before "you".
  **Long** adds four words within the interval in each use. All 72 pairs have
  the same inventory of one-word and two-word sequences at each length, 18 also
  for three words and five for four words.
- **Changed neighbor** retains those four extra words in both uses. Change the
  first word immediately following the first pivotal word only. Change "the" to
  "our" and the other forms to "the". Each order still has the same inventory of
  single words. These pairs now differ in some two-word sequences.
- Twelve fresh masked AI sessions [checked](../../twins/reading.md) the intended
  role in a balanced sample of 24 sets. For both main orders and all three
  constructions, both readings agreed with the author in all
  [288 judgments](ballots.tsv). The readers had no access to a second version of
  the same underlying instruction. This check asked only about the second "you".
  It says little about the quality of the repeated wording in the added action.

## Which changes survived?

Every table cell below counts sets out of 72. Right requires four correct
pronouns over both orders and both numbers. Swapped requires reversing both
numbers' choices. The two numbers use shared evidence and the constructions use
the same small inventory of changed words. They are dependent.

| Near                                    | Short right | Swapped | Long right | Swapped | Changed neighbor right | Swapped |
| --------------------------------------- | ----------: | ------: | ---------: | ------: | ---------------------: | ------: |
| Presence of the rarer immediate group   |           0 |       0 |          0 |       0 |                      0 |       0 |
| Previous signed positions (Joined)      |           3 |       3 |          0 |       0 |                      0 |       0 |
| Extend those positions by four          |           2 |       2 |          2 |       5 |                      2 |       5 |
| Previous Scan                           |          36 |       0 |          3 |       0 |                      3 |       0 |
| Last eligible word                      |          72 |       0 |          5 |       0 |                      5 |       0 |
| Both sides                              |          72 |       0 |         72 |       0 |                      0 |       0 |
| Both sides, use earlier match           |           0 |      72 |          0 |      72 |                      0 |       0 |
| Previous side only                      |          71 |       0 |         71 |       0 |                     71 |       0 |
| Following side only                     |          72 |       0 |         72 |       0 |                      3 |       0 |
| Largest combined agreement, either side |          72 |       0 |         72 |       0 |                     22 |       0 |
| Supply the relevant position            |          72 |       0 |         72 |       0 |                     72 |       0 |

Short can be solved just by taking the last eligible word. The advantage of the
extra alignment shows up after the insertion. Both located the later pivotal
position in each of the main Short and Long contrasts. Taking the earlier of the
same two matched positions reversed all 72 contrasts. Both also recovered all
four responses at the pronoun where the role should stay fixed in each Short and
Long set. In the changed-neighbor version, the procedure never produced
different pronouns across the main two orders. In the controls it kept the same
role every time but had it right only 36 times.

Looking solely at the preceding sequence got the four pronouns in 71 sets in all
three versions, and got the roles right in all 72 unchanged-role controls. In
[wood06](../prompts/wood.tsv), "entrance ," preceded both "see" and "then" in
one ordering. Those two matching positions beat the single matching "see" before
the relevant words. The writer used "then".

### Continuing after a wrong start

With only three target positions given, all four opening drafts already
disagreed with the references in all 72 sets, at both lengths. The full modern
source remains available, so the comparisons of repeated intervals within it are
still possible. With Both the same 72 sets got the later pronouns, 46 the
following word as well and 34 six positions together. No set got all four
**entire** endings. In the second long example above the singular request
yielded

> thou in the badge pickup line , check upon the volunteers in the green shirts
> before the guests come at the door , and check whether the volunteers in the
> green shirts before thee pick up a map and a lanyard .

See the [issued examples and matched positions](results/evidence.txt).

### Are such alignments available in ordinary writing?

In a further check we revisited the
[single-occurrence test](../README.md#check-outside-the-exercise). Allow the
search to use the complete source before its only "you". Both found **no**
eligible match in 266 development and 516 test passages. The preceding side
alone found a position in 15 test cases, offered a group in 14 and got seven of
those right. Even adding all 502 remaining decisions from the training majority
yielded just 197 right against 442 from using the immediately preceding word
with the same fallback.

The added action makes evidence available on purpose. A single word disturbing
one agreement can remove the benefit of this exact rule. The outcome is evidence
for a particular operation on repeated intervals. Its scarcity here limits what
it can contribute in ordinary passages.

## Reproduction

After running the [one-word comparison](../README.md), use these commands at the
repository root.

```sh
p=ai/training/editions/write/repeat/roles/pivot/order
d=tmp/symbols/editions/write/repeat/roles/pivot/order
m=ai.training.editions.write
q=$m.repeat.roles.pivot.order
python3 -m "$q.read" prepare
sha256sum --quiet -c "$p/before.sha256"
python3 -m "$q.run"
sha256sum --quiet -c "$p/issued.sha256"
python3 -m "$q.read" report > "$d/reading.tsv"
python3 -m "$q.score"
python3 -m "$q.evidence" > "$d/evidence.txt"
for f in "$p/results/"*; do cmp "$f" "$d/$(basename "$f")"; done
python3 -m "$m.compare" "$p/results/study.tsv"
```

The [counts](results/study.tsv) include the extra same-role control and retain
each author separately. The "earlier" and "later" columns count the chosen
positions only for procedures which separately record the selected site within
this source. The [reading results](results/reading.tsv) use the saved ballots.
The [additional checks](evidence.py) inspect the local sequence inventories,
selected examples and ordinary passages.
