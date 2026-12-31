# Checking all retained sources after the development sample

The [direct search](plan.md) found agreement even on frequent runs that required
subsampling. It used the physical text with no sorted position table. The
[full replay](coverage.md) checks each retained source but takes the writer's
choice of sources as given. Add one more check before the held-out run to look
for omissions outside the sample.

## Establish that each sorted table contains exactly the physical positions

A site is a physical position with nonzero Mass. Count them directly in the two
text files. For each sorted array require exactly that many entries and check
that each entry identifies a nonzero Mass inside its own text. Require strict
increasing order between every pair of neighbors. Compare at most 48 Masses in a
paragraph and through End in a description. Use physical order for ties,
including ties after a joint End. This strict total ordering rules out every
duplicate. With the same cardinality as the set of sites, the array therefore
contains each site exactly once.

Recompute the array boundaries of each initial Mass. Require that the separate
list of description beginnings contains exactly those sorted description sites
immediately following End, in order. The initial two padding positions and each
End are separately checked against the raw rows.

## Look for every source again

Independently search the checked paragraph table for the visible suffix
beginning at every position, stopping at 48. Use one binary search on the whole
suffix to locate its insertion point. The longest shared run must occur at the
insertion point or its predecessor because rows with any fixed prefix form a
contiguous interval. Measure both lengths. Use two further binary searches to
find all matches of this longest prefix.

Apply the [same limits and tie rules](../decisions.md) as the writer. Recover
the page number of each sampled site by binary search on the physical starts.
Count the other agreements directly and sort all candidates, then keep only the
first occurrence of each distinct page through 256 pages. Require the result in
full rank order to match the recorded page, two offsets, width and number of
other agreements. The placements and subsequent decisions are already checked by
the full replay.

This check uses the sorted arrays after validation. Its errors could differ from
those of the direct scan. Compare their counts in the pilot. No measures of
writing quality or answers for individual examples enter this check.
