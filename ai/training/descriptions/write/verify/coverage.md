# Additional checks after the pilot

The [original plan](plan.md) checks source selection and reconstruction on all
pilot requests and two disjointly counted samples of the larger partitions.
After the pilot agreed, two ways to broaden coverage became practical.

1. Read every paired training article from the original clean description and
   first paragraph files. Reassemble both rows from physical positions and
   vocabulary bytes. Require empty rows on both sides if either side is missing.
   Check initial padding, row boundaries, spellings, successive introduction of
   word numbers and End.
2. Replay every recorded supporter of every paragraph. Use its page number and
   anchor positions as given. Check that the anchor really matches, then
   recompute its extra agreements, relative order among these supporters,
   possible transfers, conflicts and reversal. Reconstruct all 29 blank and 12
   prefix decisions. Count each issued remainder and terminal state as one
   check. Derive the literal and whole visible description controls directly
   from the paired rows for every request.

The second check can detect malformed retained positions and wrong answers.
Omitted supporters and the choice between possible positions on a retained page
remain independently checked only on the original sample. These checks read the
same types of inputs as the pilot. They do not score correctness against hidden
answers.
