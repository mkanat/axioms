# Can we write a complete paragraph without being told where to insert anything?

The [location experiment](../README.md) preserved every position, even where an
item was concealed. In this study the removed positions disappear entirely. The
writer gets an earlier paragraph and an unmarked, possibly contracted, later
paragraph. It sees no blank, absent spelling, removal rule or desired length.
The input might already be complete. Can observed Masses and their relative
positions tell us when to insert words, which words, where and how many?

This tests construction by
[alignment of Collections](../../../../symbols.md#alignment-of-collections). A
pair of visible Masses can be adjacent now but separated in another observation.
Their separation supplies an observed interval and its possible occupants. An
occupied interval is evidence of a possibility. A writer cannot deduce from this
observation alone that the new passage requires an insertion.

## Questions before answers

Use every first paragraph pair in the
[two releases](../../../corpus/revisions/README.md). There is one per common
page with material on both sides. Do not screen on change, length, matchability
or whether a removal actually occurs. Use development first and test only after
methods are fixed. There is no lexicon carried from page to page. Each pair uses
new positive local integers for its distinct spellings, numbered in order of
appearance in the earlier text and then the **visible** later text. Preserve
case, order and punctuation. The writer gets two arrays only. It cannot look up
what the integers spell.

Compare four presentations of the **same** later paragraphs.

- **Occurrences** are the primary experiment. Remove a position if the first
  byte of a SHA-256 digest of an independent fixed salt, the page ID, the
  paragraph number within its page and the original position is divisible by
  eight. There is no minimum number removed.
- **Families** remove every occurrence of the spelling families concealed in the
  [location experiment](../plan.md), deleting the positions as well.
- **Blocks** use independent hashes of consecutive groups of four positions. Use
  a page-dependent offset from zero to three when making the groups. Drop a
  group on the same one-in-eight rule. Initial and final groups can be short.
- **No removal** presents the intact later paragraph. Count every change to it
  as damage. This check estimates how much the methods rewrite genuine
  differences in the absence of the experimental omissions.

For an additional scope use all later prose paragraphs on every shared page.
Apply the occurrence rule. Select an earlier source paragraph by the largest
number of disjoint, ordered, three-token Collections unique in both complete
articles using **only** the contracted version of the later article. Ties take
the first earlier paragraph. If there is no positive match, give the writer an
empty earlier array. Include every later row in the denominator even if the
later array is empty. Keep this scope separate. It contains many of the same
first paragraphs as the primary study.

## What one alignment permits

A pair of positions corresponds only where the Masses are identical. Start and
End delimit both rows. For each possible gap between two consecutive visible
positions, including the outer boundaries, ask whether their two correspondents
occur in the same order in the earlier row, with no other correspondence between
them. If so, propose inserting the intervening earlier Collection intact.
Otherwise leave the gap alone. This operation cannot erase or alter any visible
word.

1. Compare the initial unique origins, one round and all rounds of reciprocal
   expansion, first uses against first uses when counts are equal, and the
   [local counts and position procedure](../interval-plan.md) with priority to
   counts. Here the two arrays in the question delimit the observations
   available for each count. Include a left-to-right greedy ordered alignment
   that takes the next equal earlier position when available and skips the
   visible Mass otherwise. Check the reversed version as well.
2. Take a greatest ordered Collection of matching positions. Each position may
   serve once at most. Among the greatest such alignments take the
   lexicographically first sequence of (earlier, visible) positions. Use the
   same gap rule. This is the **primary writer**. Also run the converse tie
   convention by reversing both rows. Exact ordered correspondence is the
   evidence. The maximum-length and tie rules are experimental decisions.
3. Preserve **all** greatest alignments for assessing uncertainty. For each gap
   keep every sequence available under the rule, including empty when a path
   leaves it empty. Check writing only where all greatest paths agree on the
   sequence. Also check agreement of just the two extreme paths, and writing
   only the single-word proposals of the primary path.
4. Track the complete set of attainable **total** inserted token counts over all
   greatest alignments. In one version require every licensed insertion on that
   path. In another allow each insertion to be declined. Adjacent gaps cannot
   silently mix mutually incompatible alignments. Compare with the broad set
   from zero to the entire earlier width. Check how often the actual count is
   covered, how many alternatives remain, and what happens when agreement forces
   a single count. These sets are observations under a rule. They give no
   probability or certainty about the true wording.

## Comparisons and denominators

Compare with keeping the visible text, returning the complete earlier text, and
returning the earlier one only when the visible sequence is a subsequence of it,
else keeping the visible one. The last check can exploit a great deal of
repetition. In the primary comparison count exact whole paragraphs, gains and
losses against the conditional copy and against greedy and ordinal alignment.
Score every issued decision before using reference information. Repeat on
changed versions and especially on **both copies wrong**, which excludes all
victories from simply returning either input. Keep all strata separate. Report
unchanged-control damage on the same pages. Compare by page as well as by
paragraph. On the primary panel these are identical.

Also count true missing runs by gap, complete gap repairs, wrong proposed
sequences and insertions in actually empty gaps. Distinguish failure of exact
coordinates from failure of exact text. Repeated words can give the same
complete paragraph with different placements. Give separate counts for exact
length and whole text. Mark cases where a missing spelling has no occurrence in
the earlier input, an absolute limitation of earlier-word transfers.

No selection by these diagnostics enters writing. The writer can use only its
two arrays. Visible text plus a previous version is substantial evidence. This
question is about construction in that setting. Unprompted authorship and
general forward completion require separate evidence.
