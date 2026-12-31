# Replaying the additional comparisons

The [word-order](order/README.md) and [continuation](augment/README.md) checks
follow the first [results](README.md). They share a new inventory to prevent an
example in one from turning up again in the other. We froze the
[two plans](more.sha256) and [the proposal and comparison code](further.sha256)
before looking for additional examples. Prior work on the dictionary covered
many whole-word links and some occurrences. Fresh here concerns the **texts used
for evaluation**.

## What goes into the new tests?

The [inventory](fresh.py) begins with the same raw entries, with empty external
source markers, a single highlighted token span and a nonempty gloss. Keep at
least four alphabetic words. For each candidate compare every six consecutive
alphabetic words to the earlier inventory of 30,303 texts. If shorter, check all
four or five consecutive words against every segment of that size. Reject
matches and repeated complete token sequences. This restricts test material
without changing any book observations.

Reserve potential mixed-source questions first. For these, each sense needs its
own exclusive positive synonym under the previous direction, spelling and
contradiction checks. The head must have been absent from the previous sets of
**tested heads**. Use a distinct unreferenced example and a quotation with an
extracted reference in one entry. Keep any remaining unreferenced examples
available for the open test, one site per text. The two new sets use the
[previous book and prior-corpus overlap screen](screen.py).

There were [31,978 candidates](fresh.txt). Among the mixed-source candidates the
screen kept 103 of 127 examples and 92 of 183 quotations. The
[paired comparison](order/tables/questions.txt) retained 47 head spellings after
checking eligibility, both alternatives and assignment of examples. Among the
open cases, a single choice per distinct pair of visible words and a maximum of
sixteen per target and panel [left 9,738 prompts](augment/tables/questions.txt).

The [training table](table.sha256) did not change. The second continuation test
uses its immediate neighbors at −1 and +1 in observation order, kept together as
native unsigned 32-bit IDs. The [partitioner](augment/profiles.cpp) counts
occurrences in the first 14,195 retained books. It then uses the original
midpoint selection to find the last retained row before the boundary for every
spelling. When using separate book sets, the candidate inventory and all counts
for x come from one side only. Every other origin contributes observations from
the opposite side. The initial sampling rate for a spelling still depends on its
whole-corpus exposure. Different books may have common passages or related
editions.

## Reproduce

Run the [main study](methods.md) first. Keep its ignored continuation files,
`individual.tsv`, source indexes and position table available. Use Bash, Python
3.12 or newer, g++ with C++20 support, and a few more GB for the compact
two-column table and the new checks. The source and evaluation keys remain local
under ignored `tmp/`.

```sh
set -eo pipefail
M=ai.training.lexicon.observations.senses
P=ai/training/lexicon/observations/senses
O=tmp/symbols/lexicon/observations/senses
mkdir -p "$O/new" "$O/order" "$O/augment"
python3 -m unittest "$M.test_more"
sha256sum -c "$P/more.sha256" "$P/further.sha256"
python3 -m "$M.fresh" | tee "$O/new/inventory.txt"
sha256sum -c "$P/new.sha256"
python3 -m "$M.screen" "$O/new/texts.tsv" --work "$O/new" | tee "$O/new/screen.txt"
cmp "$O/train/exposure.bin" "$O/new/exposure.bin"
python3 -m "$M.augment.prepare" questions | tee "$O/augment/questions.txt"
python3 -m "$M.order.prepare" | tee "$O/order/questions.txt"
sha256sum -c "$P/opened.sha256"
python3 -m "$M.engines" order | tee "$O/order/run.txt"
sha256sum -c "$P/order/predictions.sha256"
python3 -m "$M.order.measure" > "$O/order/results.txt"
python3 -m "$M.order.audit" | tee "$O/order/audit.txt"
python3 -m "$M.augment.prepare" book | tee "$O/augment/profiles.txt"
sha256sum -c "$P/augment/profiles.sha256"
python3 -m "$M.engines" augment | tee "$O/augment/run.txt"
sha256sum -c "$P/augment/predictions.sha256"
python3 -m "$M.augment.score" > "$O/augment/results.txt"
python3 -m "$M.augment.audit" | tee "$O/augment/audit.txt"
python3 -m "$M.augment.trace" > "$O/augment/trace.txt"
sha256sum -c "$P/additional.sha256"
cmp "$O/new/inventory.txt" "$P/fresh.txt"
for sub in order augment
do
  for f in "$P/$sub"/tables/*.txt
  do
    cmp "$f" "$O/$sub/${f##*/}"
  done
done
```

The [new source inventory](new.sha256), [question files](opened.sha256) and
[predictions for orders](order/predictions.sha256) and
[for endings](augment/predictions.sha256) have separate manifests. The
[additional tests](test_more.py) check repeated words and tie sets on invented
data, including actual book divisions. The [word-order audit](order/audit.py)
enumerates all permutations on a sample of the actual questions. The
[continuation audit](augment/audit.py) independently ranks **all** endings on
selected prefixes across the three book allocations, including those below the
fifth position, and checks the saved tie groups.
