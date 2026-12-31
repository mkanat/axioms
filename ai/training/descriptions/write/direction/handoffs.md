# Can a new answer be assembled without moving a visible word?

The [development possibility study](../support/plan.md) suggested this further
question. With the broader unaltered descriptions, reopening from the previous
position alone produced 109 correct descriptions absent even as contiguous
intervals from all training prose, training descriptions and supplied
paragraphs. The two-origin independent columns gave 82. This follow-up was set
after seeing these counts. It is a diagnostic on previously issued replies.

## How strong is the novelty?

Use the [independent inventory](../../checks/inventory.py) of the same six
writers on all paired articles. These are the left and right reopenings and the
simultaneous independent columns. For each take the unmodified short rows and
separately the short rows transferred under `broad`. Count new **proposals** and
exact answers among them. The output can be new relative to the contributing
pages yet familiar elsewhere. Distinguish the following.

- **Local** means absent from the entire set of short rows being voted on for
  this particular paragraph, after any transfers.
- **Unseen** means absent as an interval from all three sources. It includes
  answers obtained through transfer even when a single changed row supplied
  every word.

Keep both counts, their intersection, and whether the target itself is unseen.
Group the correct unseen answers by letters only, the presence of a pair of
adjacent Masses never observed together and the minimum number of previously
observed contiguous pieces determined by the inventory.

## How many sources are necessary?

For each unseen reply using **unaltered** candidates, replay the column
elections from the physical training descriptions of the retained pages. When
reopening, a witness for column k must support both its elected Mass and the one
written immediately before it, at the corresponding positions from the chosen
edge. At the first position only that Mass is required. For independent columns
a witness must supply the elected Mass at the required distance from both Start
and End. In all cases also demand a witness for the terminal decision.

Find the longest initial run of decisions that a single candidate witnesses.
Then take the longest run beginning at the next uncovered position and repeat.
This finds the minimum number of consecutive runs with one witness per run. To
see why, extend the first run of any shortest partition to its longest possible
end. Remove the now-covered positions from the later runs. Any remaining part of
a later run retains its witness. This can only reduce the number of runs needed.
Apply the same reasoning to the remainder. A witness may recur in separated
runs. Count runs of **words** and the possible extra switch to close the
description separately.

An unseen complete description assembled in this way must have at least two word
runs. Every word occurred in a training description. In either reopening
direction, **every neighboring pair** also occurred in some training
description. The reason is immediate from the witness condition. Requiring
overlapping support permits new entire rows while excluding previously unseen
neighboring pairs. The independent column rule can violate that second
restriction. A correct hit under any of these conditions shows a way to place
Masses. Testing Meaning needs additional evidence.
