# Repeat the agreement checks

Use the four first-paragraph presentations in the
[construction files](../reproduce.md) and their already issued
[training decisions](../observations/reproduce.md). The construction article
comparison is outside this secondary study. Run the following at the repository
root with Python 3.12 or later. The reported results used 3.14.11.

```bash
set -euo pipefail
d=ai/training/revisions/locations/construct/text
w=tmp/symbols/revisions/locations/construct
m=ai.training.revisions.locations.construct.text
s=dev
p=$w/text/$s
mkdir -p "$p"
sha256sum -c "$d"/*.sha256
python3 -m unittest "$d/test_text.py"
for n in occurrences none families blocks
do
    f=$w/$s/$n
    paste "$f/requests" "$f/answers"
done | python3 -m "$m.write" "$w/observations/$s/decisions" > "$p/outputs"
python3 -m "$m.check" "$s"
python3 -m "$m.score" "$s"
for name in scores paths reversed
do
    cmp "$p/$name.tsv" "$d/results/$s/$name.tsv"
done
sha256sum -c "$d/results/$s/local.sha256"
```

Use `s=test` only after the procedures are fixed.

The [plan](plan.md) originally had one extra `../` in its link to the paper.
That link alone was corrected after development and before test. Adding the
extra step back gives the original SHA-256 digest
`e345dfc087370462c9536894c090106271b76408ed2e874ace59bdb20a0b5c57`.

- [Unlabeled inputs](write.py) consist of the two arrays, the original
  construction proposals and the original withdrawals from training
  observations. The latter are needed only for the three combinations marked
  `train_`. Each output line gives the variable intervals, distinct insertion
  lists and indices of the lists belonging to the eleven methods. Each interval
  record contains its first and last gap numbers, both inclusive, then
  indicators for agreement on wording, on count, for every interior position
  having a partner and for agreement of the two extreme readings.
- [The tests](test_text.py) compare complete output sequences from seven
  readings with an independent [exhaustive computation](oracle.py) on all pairs
  of binary rows through length five and ternary rows through length three.
  These contribute 3,969 and 1,600 checks, respectively. Separate examples
  distinguish wording from count, gap, embedded positions, whole paragraphs and
  agreement of just the two extreme paths.
- [Reversing the two observations](check.py) recomputes the original proposals
  from the other end for **every** paragraph. It then repeats the interval
  decisions and independently renders the complete outputs by splicing from the
  right. Reversal of that result must reproduce the issued words for gap, whole,
  text, embedded and ends. The numbers of variable intervals must also match.
  The first path, count alone and the training combinations depend on a choice
  of coordinate order. They need not pass this check.
- [Scoring](score.py) then opens the private files. It checks that all counts
  were permitted by the earlier procedure and that the same five reference
  methods had identical page, accuracy, modification and length counts in every
  comparison. The per-presentation `paths.tsv` gives agreement counts. In
  `scores.tsv` the three columns ending in each reference name count differing
  complete outputs, gains of exact paragraphs and losses of exact paragraphs
  relative to that reference.
