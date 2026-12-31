# Several positions of the same changed Mass

If a writer uses [one differing position](../exchange/) to propose another
occurrence of that Mass, its new opening can differ from every witness in
**two** places. Can the repetition become the next origin of alignment? The
[example](../demo.md) demonstrates how this can supply a continuation. The
[study design](plan.md) asks when the same operation helps in ordinary text.

## Holding the other words fixed

Let X be the last visible Mass, including an unseen spelling. Match every X
within the aligned ending to the **same** other Mass Y in training. No fixed
position may contain Y. Keep every other position exactly. The fixed part must
have at least two Masses and more positions than the longest literal ending. A
rare intact Collection supplies the search sites. The [search](collect.hpp) uses
a minimum width found within 32 positions and extends qualifying matches as far
back as they go.

Use all maximal matches. Three choices hold the width and all fixed positions
constant.

| Choices     | Masses occupying earlier X positions in the source  |
| ----------- | --------------------------------------------------- |
| Linked      | Every one is Y                                      |
| `any`       | Each can be any Mass except X                       |
| `different` | Each differs from X and at least one differs from Y |

The last choice is only available where extra witnesses occur. Separately
compare the linked answer with [One](../../literal/) and with the
[one-difference choice](../gap/) allowing just the last Mass to differ, falling
back to One. The `all` rows leave the specified comparison answer alone wherever
there is no linked decision.

## Three populations

- `sample` takes every opening in a fixed one-sixty-fourth of articles.
- `unknown` takes every opening whose final Mass never appeared in training. An
  unseen spelling has its own ID. Two unfamiliar spellings do not match just
  because neither appeared in training.
- `generated` takes the first [confirmed whole transfer](../exchange/) on every
  article and appends exactly its words through the first marked return. The
  author supplies none of these additions. Use the author's position following
  the same **number** of words as the test. If the author ended before those
  words would be complete, no position can be scored there.

In the last group `correct_prompt` requires every appended word to have matched
the author. This is checked only after the second set of proposals is complete.
Most questions concern new positions after the inserted words. `remaining`
separately checks just the positions still unconsumed in the original six,
including any End. Here `retained` simply keeps the writer's earlier words.

The `scope` table records the search and `coverage` counts scoreable positions.
The `report` table uses `one` including immediate End, `six` requiring six
ordinary positions and `through_end` for six or through earlier End. The
populations and additional screens can overlap. Run the
[reproduction steps](../reproduce.md) and [independent checks](check/) to
compare them.
