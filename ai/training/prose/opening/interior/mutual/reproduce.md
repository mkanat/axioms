# Rebuild both sets of proposals

Use [the transfer](../reproduce.md) and
[the fallback files](../resolve/reproduce.md) including `both_tie`. This adds
about 0.4 GiB of working files for both paragraph splits. The primary scan maps
the existing training text, occurrence index and site table as read-only files.
Use Python 3.14 and C++20 on a little-endian host from the repository root.

```sh
set -e
a=ai/training/prose/opening/interior/mutual
t=tmp/symbols/prose/opening/interior/mutual
p=ai.training.prose.opening.interior.mutual
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_mutual"
for s in dev test
do
    python3 -m "$p.run" "$s" > "$t/$s-write.txt"
    python3 -m "$p.audit" "$s" > "$t/$s-audit.txt"
    python3 -m "$p.report" "$s" > "$t/$s-report.txt"
    for name in write audit report
    do
        cmp "$t/$s-$name.txt" "$a/$s-$name.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
```

## Stages

1. [Rebuild both sets](collect.cpp) at every double tie. W is at least three
   because the selected alignment has the same final three visible Masses as its
   training examples. For the literal side locate every triple in the suffix,
   take the shortest occurrence list and require agreement of the full suffix.
   Keep every occurrence and count multi-position answers again. Check the
   number of occurrences, largest vote and original winner. For the alignment
   side keep the original retained sites and reproduce both Edge and Tie.
   Restore the original article bounds of every retained training paragraph to
   identify the outside evidence.
2. [Compare all pairs](choice.hpp) and [publish](combine.cpp) both the local
   choices and the entire set of primary overrides. No reference words are
   involved. On development two separately compiled runs produced identical
   bytes for all three files.
3. [Check](audit.py) every change to the original overrides and every selected
   reply against its earlier record. On the first 24 examples of each maximum
   outside agreement length and every 503rd double tie starting with the first,
   recompute all literal occurrences from the **last** triple, map articles
   using a binary search on paragraph starts, reconstruct symbolic proposals,
   and compare every pair directly in Python. Require agreement on all
   co-leaders, training addresses, scores and choice labels.
4. [Score](report.py) only now. Recheck the original opportunities and scores
   against the earlier fallback study. For the main comparison on all cuts also
   require agreement between adding the local differences and rescoring the
   whole list with the [common scorer](../../../score.cpp).

The [tests](test_mutual.py) use three retained articles and extra paragraphs
from one retained and one new training article. The second paragraph of the
retained article supports the old winner. The outside article supports the other
proposal. The fixture also changes the hidden text and deliberately breaks the
suffix count. A second test checks 540 combinations of small sets with all, some
or no offers from outside. They include repeated words, different votes spelling
the same reply and replies ending early.

## Records

All integers use four bytes little-endian. A missing outside address has all
bits set.

- `.offers` has eight header fields giving request, paragraph, cut, numbers of
  offers in A, G and D, literal width and literal occurrences. Read A first.
  Each literal record gives the first contributor, earliest outside contributor
  and six-position reply. Its addresses point at the last matched position in
  training. Each following G record gives the earliest aligned site, three
  comparison counts from Tie, first site at that score, number of supporters at
  that score and six-position reply. These addresses are opening site numbers.
  The words use zero padding from End onward.
- `.choices` repeats this header and gives the maxima for ordinary, outside,
  unpositioned and reversed comparisons, then 21 local labels in
  [the recorded order](ledger.py). A labels start at zero. G follows A.
- `.common` contains the updated [full override list](../../../files.md) for the
  primary `common` rule. Requests absent from the file use One.

## Reading the reports

Rows give agreement at the first position including End, two, three and six
ordinary positions, then through six or an earlier End. The next five counts
give changes, gains, losses and numbers of articles with a net gain or loss on
the six-real task. The final five repeat that comparison on the first position.
Panel headings give active double ties, positions with two, three and six real
tokens left, articles with six available, and ceilings on those six-token
replies for A, D, G, G ∩ A and G ∩ D.

All new choices are on double ties only. **In this report** the all-cut `one`,
`edge` and `tie` rows correspond to `keep`, `both_edge` and `both_tie` in the
[fallback check](../resolve/plan.md). They preserve the original switch
elsewhere. The names indicate which words they write on double ties.

- `common` requires exact agreement. `prefix` maximizes the matching consecutive
  start. `mass` discards positions, and `reverse` reverses the real literal
  words for comparison. Each uses D and resolves the survivors in G by Tie. The
  names prefixed `open_` allow the full literal set A.
- `_edge` resolves surviving G votes by the earliest site, compared to Edge.
  `_one` writes the earliest participating literal vote, compared to One.
  `outside` chooses the earliest outside contributor regardless of agreement,
  keeping One if there are none. With no match of the specified kind each
  procedure keeps its old answer.
- Hyphenated rows compare two procedures directly. Otherwise a G choice compares
  to Tie, an earliest-site choice to Edge and a literal choice to One.
  `external_partial` means K from one through five, `external_exact` means six
  and `internal_exact_only` means complete agreement is possible with A but
  unavailable with D.
