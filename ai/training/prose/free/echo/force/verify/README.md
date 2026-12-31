# Independent replay of returning Collections

The [force](../plan.md) and [vary](../vary/plan.md) experiments publish their
decisions before scoring. This check rebuilds the questions and ballots from the
[common sources](../../../../files.md). It uses the standard library, reads the
experiments' binary records for comparison and never loads the training answer
cache or the packed donors. No writer or scorer from either experiment is
imported.

From the repository root, after the original runs have issued their decisions
and scored them, run

```sh
python3 -m ai.training.prose.free.echo.force.verify pilot
python3 -m ai.training.prose.free.echo.force.verify pilot --phase drafts
```

Use `dev` or `test` in place of `pilot` for the corresponding completed run. The
first command checks choices and then scores, closing the writing inputs between
passes. Use `--phase choices` or `--phase scores` to run only that pass. The
separate drafts pass needs the longer outputs. The commands print JSON coverage
counts and fail on the first discrepancy. They leave the ledgers unchanged.

## Which decisions are checked?

[Read the text](source.py) one token at a time. Look back to all equal last
tokens of earlier prefixes. Check the required three or five adjacent positions,
visibility of all six earlier positions and the two permitted distance ranges.
Build each hypothetical span by appending the missing positions from the earlier
copy. Compare every candidate, in order, including the new-run indicator. Check
the nearest candidate, every offered Mass and acceptance mask, both ordinary End
protections and the interval ballot gates on **every opening**.

For the more expensive [training search and elections](decisions.py), use every
pilot opening. On each full split, count openings separately for each value of h
and each overlap status, starting at one. Take the first 256 disjoint and every
521st disjoint opening, plus the first 32 overlapping and every 131st
overlapping opening. This sample is fixed independently of the training answers,
decisions and outcomes. It is a verification sample. Performance comparisons use
every eligible opening.

1. Recover [ordinary replies](ordinary.py) from the original literal origins,
   tie choices and component exchanges. Recompute the History vote from
   completed earlier paragraphs and the visible prefix. Apply the
   [Combined priority](../../../../combined/plan.md) independently. The pilot
   also recounts One and Short, including shorter-suffix tiebreaks. At full
   scale, check the actual training origins and the selected Strong fallback
   against the literal ledgers.
2. Find each candidate G at its least frequent consecutive triple in the
   [training index](../../../../../completion/index.py). Verify all six
   positions. Inspect every possible return through displacement 31 in that
   paragraph, including short replies. Search separately for both constituent
   triples at the requested distance. The pilot checks the entire index for
   missing and repeated positions, ordering and boundaries.
3. Rebuild the fifteen force offers. For each disjoint opening count distinct
   articles using sets per reply and count sites separately. Rank by support,
   then earliest contributing training start and smaller displacement. Recompute
   all ten placement comparisons and five gates. Withhold each intervening
   position in turn on changed, nonrepeating Aligned answers. Compare all 112
   integers of each sampled force record and all 220 of each sampled interval
   record.

## What is rescored?

The [reference pass](measures.py) recomputes paragraph classes from spellings
and verifies training exposure from the longest literal suffix at each position.
A suffix of width 32 proves a shared run. A final suffix as wide as the
paragraph proves a complete match. The pilot also searches the training text
directly for shared passages. The [force recount](repetition.py) and
[interval recount](intervals.py) use every issued reply, including unchanged and
protected End decisions. They check paired effects, article totals, disjoint
targets, matched Collections, all subsets and the individual Aligned cases.

The [longer draft pass](drafts.py) independently selects the first actual
disjoint change after three in each article. It uses the logged ordinary offers
on generated prefixes, checking consistency across writers that reach the same
prefix. It looks up each proposed displacement afresh in training, assembles all
five drafts, checks their stops and recomputes both score tables. It does not
regenerate the ordinary writer on a novel prefix.

The full checks use one process. They periodically release resident file
mappings above 512 MiB and stop under sustained host pressure. On Linux the
limits are 3% memory and 10% I/O for the ten-second full-stall averages. Run the
interrupted phase again after pressure subsides.
