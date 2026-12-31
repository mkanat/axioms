# Replaying the number comparisons

After generating the original tables, run these commands from the repository
root. They read the equal-title introductions and clean row lists and write
their own tables under `tmp/symbols/simple/reading/verify/`.

```bash
python3 -m ai.training.simple.reading.verify.replay
python3 -m ai.training.simple.reading.verify.projected
python3 -m ai.training.simple.reading.verify.audit
python3 -m ai.training.simple.reading.verify.partners
```

The [first replay](replay.py) independently selects both training origins and
the [development queries](../positions.md). It counts distinct article support
for each pair of signed words. In a question, every supported pair connects a
Simple position to an ordinary one. Counting distinct endpoints gives the score.
All four comparisons favor an assignment exactly when its weaker score beats the
stronger score of the other assignment.

The [second replay](projected.py) rebuilds the
[questions without shared words](../unshared.md) in training B, development and
calibration. It checks every score and the counts of surviving windows and
removed positions. Either replay runs on its own. Both reject missing,
duplicate, extra or different rows in the tables they compare.

The [audit](audit.py) checks the masking and boundaries. It exchanges the two
ordinary numbers and discards the Simple target and suffix after selecting each
development query. The first comparison must see the same words at the same
positions. Selection still uses the numbers. The audit also compares scores from
the first replay, giving ties half credit. The approximate 95% intervals use the
standard error of paired differences across articles. They assume independent
articles, which repeated templates may violate. They describe development
results and omit uncertainty from selecting the rules.

The [exchange check](partners.py) independently pairs pages within each
orientation and topic group for the [gap controls](../gaps.md). It first masks
each article on its own, then removes any overlap with the other article's
original windows in the opposite edition. It checks that all eight windows
together retain no spelling common to both editions. Each comparison uses that
same mask for all four assignments.

The check reconstructs the gap counts, all exchange matrices and the published
summary tables. It treats an article as the unit for recovering the order, and a
pair of articles as the unit for recovering the right account. Strict agreement
in the latter task applies to four article totals. An article with one empty
window can still have a strict preference.

The exchange check writes `exclusions.tsv` to the private verification
directory. Each row gives the number of article pairs and the wins, ties and
losses under summed support for the main comparison and three controls. The
`positive_cells` column counts positive entries in the main comparison's four
article scores. Zero means all four scores tied at zero. With one positive
score, a single match can settle the comparison by exclusion.

The groups overlap. An empty account has lost both windows from one edition of
an article. An empty article has lost both accounts. The `eight` group retains
some wording in every window, and `incomplete` contains all remaining pairs.
