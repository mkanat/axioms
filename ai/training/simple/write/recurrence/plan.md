# Should this Collection occur again?

In the [primary writer](../), an ordinary paragraph helps start an account of
the same subject. We observed more repeated sixes than the authors wrote and
cases where the writer moved into a passage on a different subject. On
[a small independent set](../new/) of invented leads, it copied 15 of the 16
sources through the first 36 positions or End at Start. With a prefix, it could
import other people or places or repeat one phrase indefinitely.

The [self-displacement](../../../../symbols.md#4-combining-the-matrices) of a
Collection gives a further experiment. When a particular pair `C=(x,y)` occurs
twice, what distances have been observed from one occurrence to another? Do we
have evidence to _allow_ a repeat, to _ask for_ a repeat, or both? For a writer
introducing a word the source never used, we can also check whether similarly
aligned authors introduced that word.

This extension follows the primary and directional development runs. Leave both
writers frozen. Use the original selected paired writer, the same questions and
training pairs, the same article partitions, case, spelling and End. Record all
next positions, then also free continuations from Start, four and eight. The
latter continue up to 36 real Masses as before. At every step evaluate the
proposed answer on the visible text, including the writer's previous choices.
Never supply a future author word for that decision.

## Permissions to continue

When a proposed real Mass `y` would finish a pair `(x,y)` already present in the
visible Simple prefix, take the distance `d` to the nearest prior occurrence of
the _whole pair_. Include overlapping occurrences. No permission is needed if
the pair would be new.

- **echo** requires `d` among the positive distances from that pair to itself
  anywhere on a single Simple training paragraph or in this ordinary source.
- **registered** requires only that the pair has repeated somewhere in one of
  these paragraphs, at any displacement.
- **word** checks `y` relative to itself at that same `d`.
- **reject** denies every recurrence of a pair.
- **lax** accepts echo or a pair appearing even once in this ordinary source.

A separate restriction applies when the proposed real Mass appears nowhere in
the ordinary source or the visible Simple prefix. On the longest matching Simple
suffix used in the primary target-only rule, count training sites where this
Mass is also the next word and is absent both from that site's ordinary partner
and its earlier Simple text. Each article can count only once since the Mass
must be new there.

- **insert** requires at least three such training articles.
- **broad** accepts insert or three articles agreeing on just the immediately
  preceding word, including Start.
- **never** disallows all such introductions.
- **guard** applies insert and echo.
- **guard_lax** applies insert and lax.

These restrictions preserve a proposed End. If denied, try the ordinary copy at
the current origin advanced past the words since agreement. If that continuation
violates the same restriction, pass. Always charge passes as misses and measure
coverage separately. **Guard against paired** is the main comparison for longer
writing, including losses.

## Reasons to ask for a repeat

Now suppose the visible prefix ends in `x` and `x` occurred earlier. The word
`y` after the nearest earlier `x` is a possible completion. Use its signed
displacement `d` to this `x`. Record the number of occurrences in the ordinary
source of `x` and of `(x,y)` separately, capping each count at two. Also record
whether all observed ordinary `x` are followed by `y`, and the width of
uninterrupted agreement ending at the two Simple `x`, capped at three.

Use these observations together as the key. Each Simple training article votes
once per key on its first such opportunity. Count whether `y` was again the next
Mass. A different word or End counts against it. The **restore** rule chooses
`y` for the question when at least three articles support that placement and
they form a strict majority. Otherwise use paired. **pool** removes `d` from the
key. **repeat** uses the nearest earlier choice unconditionally.
**restore_guard** uses restore when its majority is available, then guard_lax.
The main comparison for asking for the repeated placement is **restore against
paired**.

Keep the score for all openings alongside cases in which the Simple author
actually repeated a pair. Count where ordinary or training self-displacements
were sufficient. Inspect over-repetition, End, passes, exact agreement and new
words absent also from the author's whole remaining paragraph. Such a word can
be accurate. Mere absence from the text cannot establish falsity.

## A reading on invented subjects

A separate author wrote [twelve invented examples](invented.tsv) before seeing
this plan. Each asks for the second word of a legitimate repeated pair. The
first six ordinary introductions contain the same pair twice and the rest once
or less. Keep these cases in addition to naturally occurring repetitions in the
two encyclopedias. Do not use any invented examples in training, adjusting, or
choosing a writer.

For an exploratory reading take all sixteen earlier invented introductions with
the first eight positions of each of the two independent accounts, and these
twelve new examples at their specified opening. Show every distinct response
from copy, paired, insert, guard, restore_guard and the independent author
(likewise limited to 36 positions). Deduplicate identical prompt and reply
combinations. Match empty passes to failure. Two independent agent readers see
the source, supplied prefix, endings and whether an ending was cut short. Hide
writer identities and use different orders. Ask whether the continuation fits,
whether the completed claims follow from the source, whether it adds supported
detail and whether it repeats needlessly. Preserve the reader scores and
disagreements. A source may itself be fiction. Report this as a small reading
distinct from
[the independent reading on actual encyclopedia accounts](../../reading/).
