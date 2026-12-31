# Does a row relationship transfer across corpora?

With about 100 million training tokens apiece, counting how many Masses two rows
share worked about as well as looking up a more detailed relationship between
them. The detailed relationship transferred between Wikipedia and books.

## Repeat at about 100 million tokens per source

Use every prepared WikiText training article and the first 1,200 PG-19 training
books in the [prepared](../../corpus/README.md) hash order. The
[original experiment](../levels/README.md) used 1,000 Wiki articles. The
expanded Wiki run shares its test set. PG-19 is a separate replication. Use case
folding and keep punctuation. Each source supplies its own tables.

| Training |     Tokens | Documents with trials | Eligible windows | Distinct full triples |
| -------- | ---------: | --------------------: | ---------------: | --------------------: |
| WikiText | 99,203,929 |                27,875 |          643,286 |                24,246 |
| PG-19    | 98,312,630 |                 1,198 |        1,129,729 |                35,849 |

From six consecutive paragraph rows in one document, show the first two A,B and
last two C,D. Require each shown row to have six or more tokens. Recover AB and
CD against the swap AD and CB. Every row has the same role in either assignment.
The direct rule adds the two counts of distinct Masses shared within each pair.
Only a Mass in exactly one start and exactly one follower can change this
margin.

Promote a pair's count to a single symbol, or split it into a triple counting
shared Masses that occur in two, three and four displayed rows. For each symbol
count adjacent joins $p$ and crossed joins $n$ in training. Add the two scores
$(p-n)/(p+n)$ for each assignment with missing scores set to zero. Transfer to
the other source by looking up its observed triples in this table. No shared
vocabulary is needed. As a control shuffle row roles in each training window
before counting triples. Give ties half credit.

## Results on held-out documents

Apply the existing [overlap screen](../../corpus/overlap.py) to all 100 PG-19
test books against all PG-19 training books. Exclude 41 books with at least
1,000 covered words or a match of at least 256. Shorter overlaps can remain. The
59 remaining books yield 62,909 eligible trials from 82,660 windows. In Wiki, 57
of 59 articles contribute 1,584 trials from 1,781 windows.

| Method                       |   Wiki |  PG-19 | Wiki, equal articles | PG-19, equal books |
| ---------------------------- | -----: | -----: | -------------------: | -----------------: |
| Direct, first and last three | 55.27% | 52.26% |               56.06% |             52.38% |
| Triple, first and last three | 55.40% | 52.47% |               56.37% |             52.42% |
| Direct, equal token budgets  | 67.83% | 55.06% |               65.95% |             56.08% |
| Direct, full rows            | 73.11% | 58.95% |               71.84% |             60.74% |
| Promoted total, full         | 69.85% | 57.97% |               70.39% |             58.90% |
| Triple, full                 | 72.16% | 58.88% |               70.78% |             60.25% |
| Other source's triple, full  | 72.51% | 59.03% |               70.71% |             60.13% |
| Shuffled roles, triple, full | 52.37% | 50.72% |               52.74% |             51.28% |

On the same Wiki test the full triple improved from 66.98% to 72.16% as matching
training keys rose from 6,053 to 6,283 of 6,336 joins. PG-19 covered 251,328 of
251,636. More data nearly closed the gap. The triple also worked across corpora.
It gave **no consistent advantage over direct overlap**.

Compared with direct on full rows, the in-domain triple corrected 26 outright
errors and introduced 41 in Wiki. Half-credit changes split 44 to 44. It
improved 18 articles, tied 18 and hurt 21. In PG-19 it corrected 1,147 and
introduced 1,247, with 2,487 half gains and 2,381 half losses. It improved 26
books, tied four and hurt 29.

The larger effect still came from exposing more positions. Full direct beat
six-position direct in 48 articles and 57 books and lost in three articles and
two books. Equal budgets take as many positions as the shortest shown row,
evenly spaced including endpoints with indices rounded down. This retains part
of the improvement while equalizing token-pair opportunities within a trial.

Windows overlap. On starts 0,6,12,… before eligibility checks, 288 Wiki and
10,475 PG-19 disjoint trials gave 69.44% and 58.91% direct versus 70.49% and
58.50% with full triples. Even disjoint trials share documents. With all
windows, the largest article contributes 112 trials and the largest book 7,562.
For document trial counts $n_i$, concentration $(\sum n_i)^2/\sum n_i^2$ is
equivalent to 30.09 equally weighted articles and 25.19 books. This measures
imbalance only. No independent sample size is established. Recovery with
supplied alternatives leaves open whether a system can generate coherent
paragraphs or orient either pair by itself.

## Reproduction

See [plan](plan.md), [training](train.txt), [development](dev.txt) and
[test](test.txt). In the logs diagram is the triple, noise shuffles roles, cross
transfers the other table and edge means six positions. Changes against full
direct are in half-credit units. The final three counts are improved, tied and
worsened documents. From the root after corpus preparation run both training
commands before either evaluation.

```sh
python3 -m unittest ai.training.allpairs.row_replication.test_run
for split in train dev test; do
  for source in wiki pg19; do
    python3 -m ai.training.allpairs.row_replication.run "$source" "$split"
  done
done
```
