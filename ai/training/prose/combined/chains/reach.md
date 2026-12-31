# Can any timing of these two replies succeed?

This question follows the development comparisons of fixed strides and the pilot
comparison of [changing commitments](adaptive.md). It was added before counting
this bound on development or evaluating test.

At each opening there are two replies from one family. Use direct article
evidence, the original combined rules or the later corroboration rules, one
family at a time. Could **any** sequence of commitments to these two replies
write the author's following words? Check taking only one, only six, either one
or six, and any number from one to six. A writer can choose a different proposal
at each visit. It stops on reaching a chosen End. Neither an abstention nor a
boundary produces a new opening.

This is an **upper bound** on choosing between two proposals. It uses the answer
to check existence. No operational writer gets to choose with this knowledge. It
complements the
[width limits on all possible literal choices](../../paths/argument.md) and the
[separate experiment reopening at the end of a shared Collection](../../opening/interior/live/rollout/).
Here even the most favorable timing has access only to the two answers actually
proposed at a cut. We cannot choose the underlying observations or consult an
unrelated third writer.

## Counting a possibility once

Let m be the longer initial real match of the two already issued answers, at
most six. A commitment of k correct real positions is available exactly when 1 ≤
k ≤ m. Every such prefix of the longer match exists as part of that same
proposal. A matching End is a separate possibility if we commit far enough to
reach it.

- At a fixed stride s, the next s positions can be kept when m reaches s. The
  best length then equals s plus the best length at the advanced opening.
  Otherwise only the first m real positions can match. Check direct End
  separately when the remaining length is shorter than s.
- When several strides are allowed, take the largest length attainable by any
  first stride followed by the same choices again. To count complete endings,
  ask whether **any** such route correctly reaches End. We may count h real
  positions even if a later position inside the last chosen block would be
  wrong.
- Score every opening backward through its paragraph and compare with
  independent forward enumeration on the same systematic verification sample.
  Include the same overlap and original source checks as in the fixed-stride
  trial. Every tested policy must be attainable under its corresponding choices.

Compare these bounds to the union of actual fixed choices and to the union
including the adaptive rules. In particular, some passages may require switching
between one and six, and others may require accepting at least one intermediate
number of positions. The bounds do not measure free writing quality beyond the
first error.

## Why timing alone cannot free the direct article writer

The [earlier argument](history.md) applies even to arbitrary changes between the
two direct article rules. Write k for the number of new real positions since the
initial prompt and use T and J for maximal widths in training and visible
article evidence. Whenever a choice comes from training we have **T ≥ k + 1**.
Whenever it comes from the article we have **J ≥ k** and J is positive.

The claims hold at the beginning because the selected width is positive. After r
further words the winning width grows by exactly r. This follows from the same
projection of contiguous Collections. If the next choice uses the same source,
the bounds persist. If training gives way to the article, the new J is at least
the new T minus one under either rule. This covers all k + r new positions. If
the article gives way to training, the new J is at least two since it just grew
by at least one. At such widths either rule taking training requires T strictly
greater than J, which provides the extra position.

Every choice therefore preserves a witness for all newly written words. Any
continuation absent as a unit from the original three sources must be an
overlapping repeat of a suffix at least six positions long. It cannot also stop
correctly. This claim holds even when an examiner is free to take whichever
direct proposal would be most favorable at every opening. The proof uses neither
an assumption about likely spellings nor a selection among particular topics.
