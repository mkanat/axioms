# Can a changed word supply the next origin?

[Similarity from Symbols](../../../symbols.md#alignment-by-meaning) gives two
ways to align rows. First use a Mass the two rows share. Then try aligning on
two different Masses for which we suspect a connection. The proposed
[recursive investigation](../../../symbols.md#a-recursive-process-for-learning)
asks whether the second alignment teaches us where _other_ words can go. The
experimental choices here specify how to turn those questions into decisions.
This outline precedes inspecting paired development rows or running a discovery
pass. We know examples of short descriptions from the shared source. Final
settings and any refinements will be recorded before the reserved test.

## Two rows from one article

Take the first nonempty paragraph and the short description supplied with the
same article in [the paired English data](../../corpus/descriptions/). The
writer can see which rows came together and the order of their Masses. It sees
no page name field, dictionary, category, destination, part of speech or
external judgment. Treat this pairing as a substantial starting advantage. The
two rows can emphasize different things or even contradict one another. A useful
_correspondence_ may be a name and a related descriptor, or an event and a date.
Sharing enough positions to be proposed as partners is no guarantee of
interchangeability.

Here are two invented articles with one common origin in each pair.

| Paragraph              | Short description |
| ---------------------- | ----------------- |
| ... a guide from Doran | Dorani guide      |
| ... a miner from Doran | Dorani miner      |

Align on `guide`, then separately on `miner`. Relative to each origin, `Doran`
starts at +2 and `Dorani` ends at −1. This puts the same two different spellings
in corresponding positions twice. A third article with different Masses might
read

| Paragraph              | Short description  |
| ---------------------- | ------------------ |
| ... a smith from Doran | Dorani metalworker |

The third pair has no shared spelling. Once we have independent reason to try
`Doran` with `Dorani`, we can ask whether `smith` and `metalworker` correspond.
A final writing question could have `smith` followed by other words and no
mention of Doran. Matching the source spellings inside a new description is only
one possible way of putting these observations to use.

## Learning prospects

- Fold case, keeping punctuation when measuring distances. A candidate interval
  is an alphabetic Collection of one through three words. For the primary trial
  every Mass in it must be absent from the opposite row. Learn changes in both
  widths and individual words. Distinguish pairs with no common sequence of
  three letters even after removing spaces.
- Begin at a shared Mass. Inspect the interval immediately before or after it in
  the description, and every eligible interval at signed distances one through
  four in the prose. Take the distance between the nearest ends when a
  Collection has several positions. The two signs can differ.
- Compare three kinds of evidence for X in the prose and Y in the description.
  Count articles placing the two intervals, different origins over which they
  vary together, and different origins conferring the same pair of signed
  displacements. A hundred uses around one origin count as just one example of
  variation.
- Ask which Y best matches X under these comparisons, which X best matches Y and
  whether they agree. Compare like widths so that every three-word interval need
  not defeat one of its own words. Retain the exact placements for independent
  replay. Resolve threshold and ambiguity choices in development.
- Split training by article. Discover proposed partners on one part. Use them as
  new origins on another part. Try one more round on a third. Require all
  dependencies to be traceable back to literal agreements. For the direct
  comparison, keep literal alignments on **the very same articles** available to
  the recursive rule. A newly discovered anchor on the last round has no
  authority to change the evidence that helped discover it.
- Reserve additional training articles for trying the inferred pairs in new
  positions. Compare fresh proposals with raw article counts, evidence for a
  link in only one direction and observers matched on opportunities. Include
  variants that change the partners while keeping endpoint uses or the quantity
  of evidence fixed. Separate discovery of a new correspondence from one already
  seen literally that gains stronger support.

## Checks and use in writing

Assess the correspondences independently of how well they restate the short
descriptions. Have blinded readers distinguish a close match in Meaning from a
related concept or an incidental association. A separate [evaluation](checks/)
may consult the withheld dictionary. None of these answers is supplied to the
writer.

Test whether a partnership learned at one pair of displacements predicts other
placements, including a different anchor or an unknown spelling nearby. Compare
literal Masses, alignments on changed Masses and tests on the same positions
after switching or displacing the relationships. Attempt writing, including a
next word without a list of choices and a short Collection as a whole. Keep
prompts with no applicable change in the totals. Show how much comes from
reusing known descriptions, how much requires a change, ability to stop at End
and performance on expressions absent from training. Keep development results
separate from the shared article test. Record the actual proposals before
consulting author continuations or judging Meanings.
