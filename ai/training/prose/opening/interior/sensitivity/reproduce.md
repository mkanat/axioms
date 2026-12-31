# Replacing one earlier occurrence

Use the [transfer files](../reproduce.md), including the original `.ballots` and
the corresponding text report. Reserve about 1.5 GiB **additional** disk for two
full sensitivity tables and the optional earlier check. The writer maps the
training text and sites. The Python replay also maps the index of training
positions. These are read-only. The following uses Python 3.14 and C++20 from
the repository root.

```sh
set -e
a=ai/training/prose/opening/interior/sensitivity
t=tmp/symbols/prose/opening/interior/sensitivity
p=ai.training.prose.opening.interior.sensitivity
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_probe"
python3 -m "$p.run" dev --sample earlier
python3 -m "$p.audit" dev --sample earlier
sha256sum -c "$a/earlier.sha256"
for s in dev test
do
    python3 -m "$p.run" "$s" > "$t/$s-write.txt"
    python3 -m "$p.measure" "$s" > "$t/$s-measure.txt"
    python3 -m "$p.audit" "$s" > "$t/$s-audit.txt"
    for name in write measure audit
    do
        cmp "$t/$s-$name.txt" "$a/$s-$name.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
python3 -m "$p.explain" dev 115311:43 17426921:10
```

The writer calculates each change from [the earlier evidence](effect.hpp),
checks all four original winning sites and their replies, then saves all
interventions. The scorer reads reference words only after writing. It also
checks [the earlier report](../report.py) on the six shared panels.

[Independent replay](audit.py) examines the first and every 997th original
decision thereafter. For every such opening with any eligible positions, take
the position at index `request number mod number of positions` within the
eligible interval. Add the first isolated change of wording if present. On the
full study also take every `active_shift` gain and loss of an exact six together
with the corresponding original and the same two sampling checks. The earlier
check skips scoring.

- Enumerate literal matches by the final three positions in the complete
  occurrence index. Test whether the longest width, its matching occurrences and
  recorded training origin remain valid.
- Rescan all sites of the selected frame including rejected ones, recalculate
  the winning length and check the retained addresses. Also submit both original
  and edited prompts to the [live program](../../live.cpp), which considers
  competing widths and compares support again.
- Reconstruct each symbolic group and its surface reply independently. Put a
  fresh spelling at the chosen occurrence. Overlay the actual altered sequences
  directly at every offset. Check the evidence flags and the result of each of
  four elections.
- The [tests](test_probe.py) compare every binary interval of lengths one
  through five to every binary donor interval of lengths zero through five,
  including ties in the best displacement. A synthetic three-way vote checks the
  complete binary files, a change caused by S alone, the exact counts after
  scoring, independence from changes to the hidden words and rejection of
  incomplete output.

## Record formats

`.tracks` consists of unsigned four-byte integers in little-endian order. A
header gives request, frame, first editable position, number of edits, number of
distinct symbolic proposals, number of leading proposals and four original
proposal labels. All proposals follow, each with its six surface positions
padded with zeros from End onward. Leaders precede the remaining proposals,
preserving order of earliest supporting site within each block. Different
symbolic proposals can have identical surface words. Labels start at zero.
Finally each possible edit, in order, gives position flags and four proposal
labels. The order is Tie, Mass, reversal and Mass followed by closest length
(the `equal` column).

For any site of a leading proposal, flags record the spelling shared (1), loss
of M (2), S (4), F (8), R (16), and the last three losses with J′ reversed (32,
64, 128). Additional flags identify S decreasing at Tie's original selected site
(256), an all-letter word (512), such a word seen fewer than 100,000 times in
training (1,024), at least twelve further visible positions (2,048), and a
spelling repeated in J (4,096).

`.changes` lists all `active_shift` edits that gain or lose an exact six, and
the first alphabetic such change of wording per opening with six available. This
is a local inspection aid. Each line gives the request number, row, visible
length, absolute edited position in the paragraph, flags, two labels, gain and
loss. `explain` accepts request and position pairs and provides source article
references and the precise credit for any local excerpts.

## Reading the counts

- `offers` uses all active ties with six real future positions, including
  openings too short for any edit. `any` and `leading` give the number where
  some offered or some leading reply matches. The other completion counts are on
  the original prompts. Changes, gains, losses and article and frame differences
  compare Tie to Edge. The last five columns compare each with the continuous
  writer One. Here `literal` in a group name means a site that did not repeat
  its own opening in its reply. Such a site may still differ from One.
- `edit` groups count eligible cuts, edits, distinct affected cuts, and changes
  of the whole response. Suffix `1` means just the first position, including
  End. Suffix `6` restricts to six real future positions. `exact6` counts
  unedited exact hits on those cuts. `affected6` and `changes6` count changes of
  the whole reply on that set. `any_gain6` and `any_loss6` count distinct
  openings. `gains6` and `losses6` count edits that gain or lose the original
  exact six. The three `mean_` columns sum the proportions per eligible cut with
  six available, giving the expected numbers of changes, gains and losses for
  one uniform edit per cut.
- [The plan](plan.md) defines `stable_mass`, `stable_ends`, `active_shift` and
  `isolated` by holding M, then also F and R, then demanding a loss of S, then
  also holding all three reversed evidence counts. `used_shift` requires the
  loss of S at the original selected site within `active_shift`. `word_shift`
  and `isolated_word` restrict to alphabetic spellings. `active_first` uses the
  first opening in an article with any `active_shift` positions. `first_page`
  uses the first with any editable position. Both decisions precede checking
  that six real positions remain.
