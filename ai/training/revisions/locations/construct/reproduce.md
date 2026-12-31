# Reconstructing, scoring and checking

First produce the
[shared earlier and later corpora](../../../corpus/revisions/reproduce.md),
including first paragraphs, dates and both source lookup tables. Use Python 3.12
or later. These outputs used Python 3.14.11. The main experiment is
standard-library Python. The
[additional training comparison](observations/README.md) also uses C++20.

## One partition

Run at the repository root. Set `s=pilot` for the development rehearsal, `s=dev`
for all development pages and `s=test` after the procedures are fixed. The
rehearsal uses the [page sample rule](../../../corpus/revisions/reproduce.md)
with divisor 16 and the same page salt. The complete development run includes
these pages.

```bash
set -euo pipefail
d=ai/training/revisions/locations/construct
m=ai.training.revisions.locations.construct
s=dev
w=tmp/symbols/revisions/locations/construct/$s
sha256sum -c "$d"/*.sha256
python3 -m unittest "$d/test_construct.py"
for n in occurrences none families blocks article
do
    python3 -m "$m.prepare" "$s" "$n"
    f=$w/$n
    python3 -m "$m.write" < "$f/requests" > "$f/answers"
    paste "$f/requests" "$f/answers" | python3 -m "$m.confirm" > "$f/confirmations"
done
for n in occurrences none families blocks article
do
    python3 -m "$m.score" "$s" "$n"
    python3 -m "$m.score_confirm" "$s" "$n"
    python3 -m "$m.verify" "$s" "$n"
done
python3 -m "$m.collect" "$s"
cmp "$w/local.sha256" "$d/results/$s/local.sha256"
for name in scores pages gaps support confirm-scores confirm-pages verified
do
    cmp "$w/$name.tsv" "$d/results/$s/$name.tsv"
done
```

The [plan](plan.md) preceded the rehearsal. A
[check of reachable whole texts](support-plan.md) followed rehearsal writing but
preceded its scoring. A [return experiment](confirmation-plan.md) followed the
rehearsal scores. The main reconstruction works identically with or without the
supplement. Once fixed, both can run before either scorer.

## Files and separation

[Preparation](prepare.py) writes the sensitive scoring information to `key`, one
line per later paragraph containing page, revision, earlier row (or −1), later
row and all removed original positions. It writes two lengths and two arrays of
local positive integers to each line of `requests`. Numbering starts at one
again on every line and uses only the earlier and visible spelling sequences. No
reserved value, missing slot, label or source address appears in the arrays. For
occurrences the selection uses the first byte of the SHA-256 of
`construct/place/page/paragraph/position`, with the three numeric fields in
decimal. For blocks use the low two bits of the first byte for
`construct/shift/page/paragraph` as the offset, then the first byte for
`construct/block/page/paragraph/group`. Position, paragraph and group numbers
start at zero. A byte divisible by eight removes the position or entire group.

[Writing](write.py) takes only standard input. Each `answers` line stores the
number of matched pairs in a greatest alignment, sorted sets of attainable
insertion counts, ambiguous gaps and their possible contents, unique actions and
indices into those actions in the specified method order. An action is a list of
pairs giving the visible gap and its ordered insertion. Gap zero comes before
the first visible word. Gap `n` comes after `n` visible words. For an empty
visible paragraph the two boundaries enclose one gap.

[Confirmation](confirm.py) takes the same question with the issued integer
forecast. The output `confirmations` contains the unique revised actions and
their indices. The [later reference](records.py) enters only at scoring. Each
scorer checks every local input integer against the original spelling and every
removed position against the design.

## Independent checks

The [exhaustive enumerator](enumerate_paths.py) tries pairs of subsets of
positions, working downwards from the longer candidate alignments. The
[tests](test_construct.py) compare this with the compressed calculation on all
3,969 pairs of binary rows of length zero through five. They also enumerate
possible complete texts on smaller examples, check incompatible gap choices,
empty paragraphs and repeated words, and repeat every method after arbitrarily
relabeling the local integers on 260 deterministic sample inputs.

[Verification](verify.py) reconstructs every answer by inserting from right to
left. It counts all correct paragraphs, modifications, exact lengths and paired
changes against the primary writer again. It independently checks whether the
earlier passage contains the full visible sequence. For pages selected by
`revisions/construct-length/<page>` with the first eight digest bytes
interpreted as a big-endian integer divisible by 64, it recomputes the greatest
number of matching positions on a dense grid. The
[verification table](results/dev/verified.tsv) gives these counts and the total
number of rows checked. The [collection script](collect.py) retains hashes of
the larger local files. Published results contain only aggregate counts.
