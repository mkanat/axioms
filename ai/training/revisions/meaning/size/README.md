# When do more observed positions help?

Giving the writer a few examples of where each exchange can occur **hurt** its
choices on development articles when it already knew how frequent every exchange
was. The result changed as it saw the same alternatives in many more places.
Every comparison below asks the same 25,324 questions. This
[exploration](plan.md) uses training and development only.

A question supplies the original expression X and the two nearest words on each
side of a known change. Credit requires the entire replacement Y. Each
unanswered question counts as a miss. The **common** choice is the partner of X
seen on the most training pages, counting either direction. The **ranked**
choice first looks for the most matching words in their respective positions in
any one earlier example. It then counts how many pages attained that match, then
uses the common choice's comparisons. An earlier witness breaks remaining ties
in both rules.

## Grow the inventory

Split the training articles into three disjoint blocks by article ID. Take
nested draws within each block. Each range below gives the lowest and highest
result from the three draws. The samples share questions and reuse the same full
inventory for the last comparison.

| Approximate share of training | Contributing articles | Distinct exchanges | Correct Y available | Ranked correct | Ranked minus common |
| ----------------------------- | --------------------: | -----------------: | ------------------: | -------------: | ------------------: |
| 1%                            |         10,172–10,325 |      15,362–15,950 |         9,064–9,283 |    5,867–5,915 |          −32 to +68 |
| 10%                           |       102,343–102,548 |    120,810–121,423 |       13,175–13,312 |    8,121–8,295 |        +285 to +390 |
| A third                       |       340,774–342,804 |    344,617–346,009 |       15,235–15,329 |    9,317–9,501 |        +606 to +755 |
| All                           |             1,025,479 |            882,181 |              16,926 |         10,385 |              +1,013 |

Keep **exactly the same alternatives** as in each 1% draw. Restore all their
witnesses on additional training pages. The ranked choice now gains 1,018–1,097
correct answers over its own small-sample result. The common choice gains
277–325. For example, in block 0, ranked rose from 5,915 to 6,981 with no new
answers available. Adding the other exchanges brought it to 10,385. Both the
alternatives and the number of witnesses mattered.

## Reveal only the positions

Hold every alternative, every frequency and every tie order fixed. Use the same
page draws to select which examples include visible positions. In the rest,
replace the four words by a value that cannot match a known word. The common
rule answers 21,559 questions and gets 9,372 right at every stage. Hiding all
positions reproduces those answers exactly for every comparison. Revealing all
reproduces the original six methods exactly.

The following are **net additional exact answers over common** at equal
coverage. The last column concerns only the 17,623 questions where no exchange
of X in full training had both immediate neighbors in place.

| Positions visible on | Ranked, four positions | Two nearest only |   Four reflected | Ranked, unseen neighbors |
| -------------------- | ---------------------: | ---------------: | ---------------: | -----------------------: |
| No articles          |                      0 |                0 |                0 |                        0 |
| 1%                   |           −269 to −187 |      −138 to −64 |     −570 to −530 |             −186 to −148 |
| 10%                  |            +92 to +186 |     +249 to +266 |     −915 to −911 |              −120 to −58 |
| A third              |           +501 to +663 |     +634 to +716 | −1,248 to −1,090 |              +41 to +123 |
| All                  |                 +1,013 |           +1,047 |           −1,280 |                     +299 |

At 10% the overall count improved even as more source expressions got worse than
got better in every draw. At full visibility 830 expressions improved and 546
declined. On strict spelling changes the full gain was 348 on 8,205, and on
changes involving a multiword expression it was 184 on 8,505. The two nearest
positions alone worked at least as well as four on these full-data development
comparisons.

## Inspect the conflicting choices

After seeing the reversal, we reconstructed the strongest witnesses of each
rival in every disagreement. The four positions have to match within **one
example** to count four. Two articles reaching the same number of matches may
match different subsets of the positions.

| Positions matched by ranked | One best article, gains / losses | Two or more best articles, gains / losses |
| --------------------------- | -------------------------------: | ----------------------------------------: |
| 1                           |                        104 / 159 |                                 270 / 112 |
| 2                           |                        245 / 263 |                                 506 / 157 |
| 3                           |                        222 / 147 |                                  254 / 56 |
| 4                           |                         136 / 41 |                                  222 / 11 |

These are the 7,186 full-visibility disagreements. Ranked alone was right 1,959
times, common alone 946 times and neither 4,281 times. Multiple best articles
account for 916 of the net 1,013 gains. Every draw showed a net loss with one
best article at one or two matches, and a net gain with multiple best articles
at each match count. The cases change as evidence grows. This does not measure
the effect of adding one article to a particular example.

The results concern predicting a known change in these Wikipedia articles. A
match can predict an update of a fact as well as a change preserving the
assertion. The three draws do not give independent estimates of performance
elsewhere.

## Reproduce

Follow the [main commands](../reproduce.md) through training and development
prediction, then run from the repository root.

```sh
m=ai.training.revisions.meaning.size
d=ai/training/revisions/meaning/size
q=tmp/symbols/revisions/meaning/size
python3 -m unittest "$m.test_size"
mkdir -p "$q"
python3 -m "$m.run" > "$q/counts"
python3 -m "$m.score"
python3 -m "$m.reveal" > "$q/revealed"
python3 -m "$m.check_reveal"
python3 -m "$m.trace"
for table in counts results revealed exposure disagreements
do
  diff "$q/$table" "$d/$table.txt"
done
```

- [Counts](counts.txt) gives contributing articles, eligible changes and unique
  unordered exchanges for each draw, then the same three totals with all
  witnesses for those pairs restored. [Revealed counts](revealed.txt) gives
  visible articles and changes. A name such as g1-30 means block 1 and 30 of 300
  buckets.
- [Inventory results](results.txt) goes from sample to more witnesses to full.
  [Visibility results](exposure.txt) goes from zero to 300 visible buckets. Step
  columns compare each rule against its preceding stage. Other gain, loss, page
  and term counts compare ranked against common within that stage.
  [Method names](../results/README.md) follow the main study. The reachable
  group requires that the correct partner was available at the first stage.
  Competing requires at least two choices there. Constant pool also requires
  that no additional partner entered at full scale. Empty groups are omitted.
- [Disagreements](disagreements.txt) repeats the same decisions, partitioning
  them by maximum matches, by supporting articles, by both, by whether the
  common choice had any visible examples and by whether it tied the winning
  match count. The latter requires a strict advantage on the number of
  supporting articles to change the answer. The final row set uses the single
  full-visibility inventory shared across all three blocks.
