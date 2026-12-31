# Repeating the continuation checks

Use a little-endian host with Python 3.12 or later, a C++20 compiler called
`g++` and the repository root as the working directory. There are no additional
Python package dependencies. All binary ledgers here are local files.
[The table guide](tables.md) defines the counts.

## Small checks without the downloaded corpus

```sh
d=ai.training.prose.combined.chains
python3 -m unittest "$d.test_chains" "$d.test_pieces" "$d.test_interval"
```

The fixtures exercise exact and missed End, explicit abstention, a 130-position
success, duplicate answers, repetition, variable commitment, unseen spellings
and paragraph boundaries. The one-Mass search includes nearly identical
alternatives at both ends and inside a twelve. One deliberately missing
alternative would appear to exist if paragraph boundaries could be replaced by
words. The interval tests cover each allowed change of width, a repeated word,
two separated absent pairs, unrelated past articles, and changes at either end.

## Inputs

Use [the common 2026 writing positions](../../files.md) and the same training
and held-out spellings. The program consumes the already issued answers of the
[literal](../../literal/), [article](../../history/), [combined](../plan.md) and
[corroboration](../agreement/plan.md) experiments. Preserve their choices and
prepare the [overlap tables](../../overlap/plan.md) for scoring. The independent
writing check requires the complete [live inputs](../../live/).

- The original full reply at a training site comes from the position of the last
  matched Mass. The [prior file](../prior.cpp) records both literal One results,
  the last six supplied positions when present, and whether any earlier
  paragraphs are available in this article.
- Sparse overrides in `.strong_next` and `.strong_six` are the strong literal
  decisions on development and test. Use `.short_next` and `.short_six` on the
  small subset. `.change` and `.sixchange` provide article decisions. A guarded
  comparison falls back to the corresponding One answer on a repeat of the last
  six supplied positions. A source returning exactly One can therefore leave
  that repetition in place.
- `.next` and `.six` in the combined and agreement directories are differences
  from One column and One whole respectively, retaining the **full** submitted
  answer. Read `.next.decisions` and `.six.decisions` from the original combined
  study to describe each selected source.
- Every continuation score uses only decisions at reached openings through the
  first disagreement. No phase that issues a free draft receives the author's
  continuation, its length or an exposure score.

## End-to-end commands

The small rehearsal uses the same [pilot](../../pilot.py) as the upstream
studies, with the refreshed joint choices. The expanded command includes both
combined writers. Omit `--corroborate` to use the original comparison alone,
through the live check.

```sh
d=ai.training.prose.combined.chains
for study in run verify audit pieces interval live publish
do
  python3 -m "$d.$study" dev --pilot --corroborate
done

part=dev
for study in run verify audit pieces interval live publish
do
  python3 -m "$d.$study" "$part" --corroborate
done
sha256sum -c "ai/training/prose/combined/chains/results/$part/checks.sha256"
```

Use `part=test` for the held-out comparison after preparing those writers. The
full and small runs use separate local directories under
`tmp/symbols/prose/combined/chains/`. Expanded results go under
`agreement/pilot`, `agreement/dev` or `agreement/test`. The original `pilot`,
`dev` and `test` directories are also where the
[other checks](../checks/reproduce.md) find `runs.tsv` and `events.tsv`. The
expanded command verifies their original columns against any existing files byte
for byte and creates those two files when missing. The publish command copies
aggregates to `results/` next to this document. A pilot publication goes only to
`summary/` inside its own working directory.

## Why there are several passes

1. [Run](run.py) counts every opening. [Backward induction](chain.hpp) and
   independent forward stepping must agree on the exact length **and** terminal
   event for every fixed stride. [Changing commitments](adaptive.hpp) has the
   corresponding two calculations. Compute the [upper bounds](reach.hpp) on both
   counts separately and check that they cover every observed success. Check the
   [width restrictions](retain.md) at every opening. Compare with the ordinary
   independent first, two, three, six and through-six totals where available,
   and with the supplied training six-position exposure records everywhere.
2. [Verify](verify.py) resolves both literal replies from the original training
   positions, without the prior table. It expands the sparse decisions and
   scores every fixed and changing commitment afresh. It enumerates the
   attainable positions forward under each [set of choices](reach.md), checking
   the maximal matched length and whether any path could reach End correctly. A
   separate training search uses the position index for occurrence and absence
   of the longest available continuation. Direct comparisons find the analogous
   lengths in supplied text. Confirm the training widths by separate position
   searches and article widths by reversing all supplied paragraphs. Check every
   pilot opening and full request numbers congruent to 17 modulo 32,771.
3. [Audit](audit.py) reconciles the different denominators, stopping
   distributions and paired changes. Recount new passages, disjoint and distinct
   successes, [cyclic explanations](history.md) and the recorded changes of
   source from the corresponding opening IDs.
4. [Pieces](pieces.py) finds the minimum number of observed pieces and tests all
   possible changed positions in a twelve. It checks representative sites
   against the original IDs. The pilot also enumerates every candidate in the
   training and supplied paragraphs for agreement with
   [the indexed test](pieces.cpp).
5. [Interval](interval.py) runs the [two flank searches](interval.cpp). Check
   the returned sites against the actual Masses, compare the complete one-Mass
   position masks to the previous pass, and compare all feasible width pairs to
   exhaustive enumeration on the pilot.
6. [Live](live.py) reissues complete **free drafts** from the initial visible
   positions and earlier paragraphs. It saves them before scoring. The
   systematic part uses request numbers congruent to 17 modulo 2,357 on the
   pilot and modulo 31 × 32,771 otherwise. Each has a limit of 24 positions. Add
   the first verified combined whole stride-six short ending in the sample and
   selected longest, clear and new openings for that writer and the combined
   column stride-one writer. Long checks stop at 120 positions. Compare every
   on-path decision including the first wrong one, as well as the number matched
   and the kind of stop. An answer at a fixed stride is checked in full even if
   the stride takes just one Mass. For the adaptive rules check every
   commitment. For One and direct article column choices also compare the
   **entire** free drafts at the two strides, including any part after a
   disagreement.
7. [Publish](publish.py) verifies the aggregate identities again and records
   checksums of the local event files, samples and live outputs. It omits all
   request-level token sequences and the full generated drafts from the public
   results.

## Looking at the words in a worked example

After the runs above, the following displays the
[selected openings](examples.md) from the local text, along with the article's
source URL and revision.

```sh
python3 -m ai.training.prose.combined.chains.examples dev --corroborate
```

Use `test` in place of `dev` for the held-out illustration. To inspect the
rehearsal, add `--pilot` to the command shown above. At each turn, compare a
replacement by direct article evidence or One with the actual combined decision
**from this same opening**. The next turn is shown only if the combined decision
agrees with the author and did not end the paragraph. The alternatives on that
next turn are independent comparisons from the new opening. The local display
uses the case-folded spellings that entered scoring.

## Trying an adaptive continuation

Use the same trained positions as for the fixed choices. The paper and other
unmodified source texts can be read separately. No held-out article files are
needed to try the following example after training is prepared.

```python
from ai.training.prose.combined.chains.adaptive import write
from ai.training.prose.live.engine import Reader

with Reader(pilot=True) as reader:
    prompt = reader.names.encode("The first expedition to the island")
    earlier = (reader.names.encode("Two expeditions reached the island."),)
    draft = write(reader, prompt, "combined_first_column", earlier=earlier, limit=24)
    print(reader.names.show(draft.words), draft.stop)
    for action in draft.actions:
        print(reader.names.show(action))
```

Use `Reader()` for the full training index. The [choice names](adaptive.md) take
the prefix `combined_` or `corroborate_`. An action lists the positions the rule
accepted before any truncation by the overall writing limit. The returned words
retain an explicit End if the writer reached one. These completions can repeat
or contradict text, including material from the corpus. The
[source record](../../../corpus/links/) gives provenance and licensing.
