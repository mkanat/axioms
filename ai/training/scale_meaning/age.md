# Is a kitten like young, or like a young cat?

The [paper](../../symbols.md#similarity-of-meaning) says `young` is more like
`kitten` than `cat`. When we [compare the three alone](books.md), their
immediate positions in PG-19 favor `cat`. A possible reason is that `young` can
be part of a description of a kitten without being able to replace one.

The paper also suggests
[aligning Collections](../../symbols.md#alignment-of-collections). Compare the
outside origins of `L young cat R` with those of `L kitten R`. This uses the
left edge of `young` and the right edge of `cat`. As in the
[separate exploration of two-word substitutes](../substitution/expansion.md), it
permits a change in length. Each observation stays within one paragraph. The two
can come from different books.

## Questions

I wrote [eight questions](age.txt) pairing two kinds of animal or plant, then
repeated them in the plural. Each line supplies two choices in a given test, so
there are 32 choices. For instance, `cat kitten dog puppy` gives a turn to both
`cat` and `dog`. The spelling variants are related tests. The Masses `sheep` and
`deer` even recur unchanged.

For every named Mass the program gathers its own outside positions and those of
the Collections formed by prefixing it with `young` or `old`. The order of the
names in each line is used only to ask these questions. This is an exploratory
test with two supplied modifiers.

| Question   | Compare these two | Against these two | What varies                  |
| ---------- | ----------------- | ----------------- | ---------------------------- |
| Alone      | young, kitten     | young, cat        | The paper's comparison       |
| Age        | young cat, kitten | old cat, kitten   | Age with the same base       |
| Direction  | young cat, kitten | young kitten, cat | Which word gets the modifier |
| Base       | cat, kitten       | cat, puppy        | Kind without a modifier      |
| Collection | young cat, kitten | young cat, puppy  | Kind with the modifier       |

**Pooled** compares the two simultaneous origins over all training material.
**Equal Both** compares the same positions with [equal use counts](equal.md).
**Equal Single** uses one column for each origin and direction. Each question
uses the lowest count among its Masses and Collections, capped at 100. Base and
Collection share one such count. A missing Mass or Collection ties the question
under all three rules.

## PG-19 results

Each cell gives the number preferring the first comparison / the second /
neither. The first comparison is the intended one in all 32 cases per row.

| Question   |      Pooled |  Equal Both | Equal Single |
| ---------- | ----------: | ----------: | -----------: |
| Alone      |  0 / 32 / 0 |  8 / 24 / 0 |  12 / 20 / 0 |
| Age        | 21 / 11 / 0 |  26 / 6 / 0 |   29 / 3 / 0 |
| Direction  |  28 / 2 / 2 | 14 / 16 / 2 |  20 / 10 / 2 |
| Base       | 17 / 15 / 0 | 19 / 13 / 0 |  22 / 10 / 0 |
| Collection | 17 / 15 / 0 |  23 / 9 / 0 |  22 / 10 / 0 |

**Holding the base word fixed helps isolate age.** With `kitten` as the
reference, the positions of `young cat` have 1.3816% overlap and `old cat`
4.2574%. There are 90 uses of `young cat` against 934 of `old cat`. Giving each
side 90 uses reverses that decision to 8.1752% and 3.9724%. Equal Single gives
the intended answer for all 16 singular questions. It misses `horses`, `goats`
and `ducks` in the plural.

Identifying the kind is harder. Equal Both puts `dog` closer to `kitten` than to
`puppy`. It puts `young dog` closer to `puppy`, by 5.8705% versus 5.5875%.
Across all 32 choices this change of reference adds four correct decisions for
Equal Both and none for Equal Single. The apparent success of Direction under
Pooled also disappears when the number of uses is controlled in Equal Both.

## A more direct test of the paper's question

Treat `young` as a particular origin. Compare the fraction of each Mass's uses
that occur at position $+1$ from it. This **Precedes** test is the count of uses
of a Collection divided by the count of uses of its second Mass.

$$
\frac{\#(\text{young kitten})}{\#(\text{kitten})}
= \frac{64}{7823} \quad > \quad
\frac{90}{68622}
= \frac{\#(\text{young cat})}{\#(\text{cat})}.
$$

This picks the juvenile word in **30 of 32** cases. Both errors are one family.
`piglet` occurs 63 times and `piglets` 109 times. Neither follows `young` even
once, whereas `pig` and `pigs` do. Changing the question from sharing the
positions of `young` to occupying a position relative to it gives very different
results. The second relation is directional. It provides evidence of an
association with an attribute. It cannot establish that two words replace each
other.

## The same questions on WikiText

I fixed the questions on the books first, then repeated them on WikiText. This
is a check on a second corpus. The earlier observations about `cat`, `kitten`
and `young` were already known.

| Question   |      Pooled |  Equal Both | Equal Single |
| ---------- | ----------: | ----------: | -----------: |
| Alone      |  6 / 26 / 0 | 22 / 10 / 0 |  14 / 18 / 0 |
| Age        |  6 / 2 / 24 |  7 / 1 / 24 |   9 / 5 / 18 |
| Direction  |  6 / 5 / 21 |  4 / 7 / 21 |   4 / 9 / 19 |
| Base       | 8 / 11 / 13 | 14 / 5 / 13 |  12 / 7 / 13 |
| Collection |  5 / 5 / 22 |  4 / 6 / 22 |  11 / 4 / 17 |

Only one `young cat` and one `young kitten` occur in WikiText training. This
still favors `kitten` on the Precedes question since there are 95 uses of
`kitten` against 2,203 of `cat`. Neither `young cat` nor `old cat` shares a
simultaneous outside pair with `kitten`. In 18 of the 32 Age questions at least
one of the required names or Collections is absent. The apparent advantage for
Collections in the books remains uncertain in this second corpus. Even the Alone
question gives very different results for Equal Both.

## Does the particular origin matter?

After seeing the first result on PG-19, I repeated Precedes for every left
origin and reversed the direction for every right origin. For instance, `young`
on the right asks about `kitten young` and `cat young`. The counts show how many
comparisons favor the juvenile word / the base / neither.

| Origin             |       PG-19 |    WikiText |
| ------------------ | ----------: | ----------: |
| young on the left  |  30 / 2 / 0 |  20 / 6 / 6 |
| old on the left    |  2 / 30 / 0 | 10 / 14 / 8 |
| the on the left    | 17 / 15 / 0 | 19 / 13 / 0 |
| young on the right | 5 / 12 / 15 |  0 / 2 / 30 |
| old on the right   | 4 / 18 / 10 |  0 / 1 / 31 |
| the on the right   | 12 / 20 / 0 | 2 / 19 / 11 |

Rank origins by how often they strictly favor the juvenile word, giving ties no
credit. Of the 48,483 distinct Masses immediately preceding at least one of
these 62 words in PG-19, `young` comes first with 30. The next four are `little`
and `tiny` (28 each), `her` (27) and `its` (24). In WikiText, `young` also leads
among 6,956 left origins with 20. The period and `the` are close behind with 19
each.

This ranking favors coverage. Only 88 left origins on PG-19 and eight on
WikiText give strict answers on all 32 choices. It also uses the intended
direction of each example in [the supplied questions](age.txt). It tests which
origins agree with those examples. The ranking alone cannot tell us how to
discover the attribute or choose its examples without prior guidance.

## Reproduce

Use the [prepared corpora](../corpus/README.md). The trace includes both scores,
occurrence counts and the number of uses selected for each comparison.

```bash
python3 -m ai.training.scale_meaning.age --trace --origins
python3 -m ai.training.scale_meaning.age --wiki --trace --origins
```
