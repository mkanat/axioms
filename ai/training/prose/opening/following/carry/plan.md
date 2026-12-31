# Does a second return require a new alignment?

The [opening continuation experiment](../plan.md) starts from a visible prefix
and a six-position vote that puts the opening Collection X somewhere in its
answer. After that block the [restarted rule](../again.md) sometimes writes X
again. Development had 14 exact chains with such a second placement and no
literal restart recovery on those 14. In the
[Riachuelo example](../examples.md), the restarted rule found the same training
supporter twice. That supporter itself contained two returns of its opening Y.

Consider a simpler mechanism. The [paper](../../../../../symbols.md) asks what
positions have been observed for a symbol relative to another origin. We might
transfer **further positions of the same Y** from the first training passages,
using the original alignment without conducting a fresh search. This check was
prompted by the earlier results. We specify the extension before inspecting its
votes or scoring it. No original decisions are changed.

## Same first block, same initial supporters

Use the [primary view](../plan.md). Keep every original nonterminal event and
the **exact generated block**, even if the initial six positions already contain
another spelling of Y, even if the final X only fitted by extending the block
and even when words in it are wrong. A supporter is a training site that voted
for the winning block when the opening still had markers. This is the same set
as in the earlier new vote. Independent direct counting verifies those votes
before supplying the supporting addresses for this check.

If the selected position of X was h, resume each site after its own return Y and
all the following positions already consumed during the construction of the
first block. There can be zero such extra positions. No use of Y beginning
before this new training cursor counts. Only complete copies in the same
training paragraph can support the new placement.

## A second six-position vote

The **primary decision** takes the following six positions of each initial
supporter, substituting X for Y again if that supporter repeats it. As before,
replace just the first complete return beginning at one of the next six
positions. Move the remaining word positions with the right edge of Y. Keep an
earlier End and truncate after six **output** positions. The training Y must be
present in full even when only the beginning of X will fit. Count whole votes by
markers for positions of X, including literal votes when Y does not return. Keep
the earliest supporter of a tied winner. Spell out X only at the end.

Compare against

- the previously measured [aligned new vote](../README.md), using literal second
  replies on exactly these training sites,
- choosing the winning literal reply first, then substituting on its earliest
  supporter,
- taking only the earliest of the original supporters and substituting on that
  one,
- substituting as in the primary decision but taking the same number of Masses
  from one position later in the prompt, and
- the earlier fresh literal and opening restarts, which both see the generated
  block.

As a sensitivity check, also substitute at **every** complete, nonoverlapping
occurrence of Y beginning while the second block still has room. Read left to
right, resuming on the training side after Y and on the output side after X.
Never treat material just generated as another Y in this traversal.

The first X always stays the one originally selected. The restarted writer can
choose a different width. This is a comparison of ways to continue from an
identical known block.

## Scoring

The primary comparison is change in **exact whole chains** against the aligned
literal vote over all events with at least g + 6 ordinary reference positions,
with g the length of the first block. Give paired gains, losses and net changes
by article. Include the first proposal per article chosen before checking for a
terminal first block or the number of remaining positions. Report openings in
the first and later paragraphs, those where the author-supplied chain never
appeared in training, and those where the paragraph shares neither a complete
copy nor a run of 32 positions with training.

Keep separate the subset with at least one supporter repeating its Y and that
where the winning second proposal contains markers. Check the cases where the
restarted writer itself proposes a complete second return of the original X,
including how often **both** methods give the correct next six after a correct
first block. Count complete placements, including the same immediate and shifted
controls as in [the second vote audit](../again.md). Report the first block and
next position, the whole answer through an earlier End and the last six
irrespective of errors in the first block. No test case will be scored before
the joint release.
