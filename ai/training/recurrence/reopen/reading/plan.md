# A masked reading after repeated writing

This is a separate follow-up, designed after seeing
[the exact-run comparisons](../plan.md) on these pages. The direct writers'
outputs were already [recorded](../issued.sha256). We fix this protocol before
selecting test sheets or receiving judgments. A development exercise checked the
packet sizes and replay with dummy codes. An earlier
[six-position reading](../../reading/README.md) has used these same page splits
and the same local reading rubric.

## Two disjoint samples

Use one opening per page from each of the two already selected samples. Order
eligible pages by SHA-256 of `long/{group}/{page_id}` with the group spelled
`broad` or `changed` and keep the first 256 in each. Compare the author with the
literal Whole writer, Prefer and Near on those exact prompts.

1. **Broad.** All 2,048 pages in the unrestricted sample are eligible. Impose no
   additional criterion on the suggested or actual endings. Show the original
   visible prompt and up to 36 new positions, including any earlier End. A
   writer that abstains at any point before the limit has failed to supply a
   continuation. Keep it as a miss without presenting a partial reply.
2. **Changed.** Start from the separate 2,048 pages where Prefer initially
   invoked Move. Require all three writers to have supplied twelve real
   positions, with at least two distinct first twelves among them. Show the
   first twelve only. Even if a writer abstains later it has supplied this
   request. Give the author the same twelve-position limit, showing any earlier
   End. This measures changes on supported positions and excludes failures to
   keep writing through twelve. No correctness criterion enters either
   selection.

Also repeat each comparison where **all four** displayed continuations contain
at least twelve real positions. These subsets can depend on the author's length.
In particular the changed subset of this form compares equal-sized excerpts.

## One anonymous continuation per opening per session

Reuse the unmarked [local fit rubric](../../reading/fit.md). Show the complete
visible prefix, its proposed continuation and no other metadata besides a local
row number. Preserve folded spellings and spaces at token boundaries. The marker
`<paragraph-end>` is terminal. Reading on cannot rescue an incomplete phrase
there. At the display limit a continuation can remain unfinished. Do not ask for
factual verification.

Use the [existing procedure](../../reading/deal.py) with 32 fresh AI reader
sessions per assignment, two assignments named u and v. Identical displays share
their ratings. Put distinct continuations of the very same visible words in
different sessions, even across pages. Assignments use separate digests for
group, destination, placement and presentation order. Each reader starts with no
conversation history, receives only a copy of the rubric and one anonymous
packet and writes only the numbered grades for that packet. If a packet is
incomplete or malformed, have the original reader correct its format or use a
fresh reader on the entire packet. Keep the first complete valid set. Never
resolve differences of opinion. Verify the exact order, opening, continuation,
reader and grade using the issued displays and the saved digest of each rated
item.

## Comparisons

Require two A grades for fluent and locally plausible text. For the broader
construction check, require each grade to be A or M. A B signals a break in the
writing. X means the opening itself was too damaged to judge. Include all
selected openings and count abstentions and X as failures. Report grade counts
and agreement on distinct displays.

The main comparisons count paired gains and losses against Whole for Prefer and
Near in each panel. Also compare Near with Prefer and the author with Whole.
Report the numbers of differing displays and passes on those, counting an
abstention as distinct from any supplied continuation. To measure sensitivity to
a single session, omit every opening seen in any condition by that reader and
give the range of net differences in percentage points over all such omissions.

All readers share a model family and may recognize a phrase, style or source.
The results measure these readers' reactions to the displayed text. They do not
establish factual correctness. No rating changes the writer or training.
