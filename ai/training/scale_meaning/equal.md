# Do equally many uses support the same decisions?

Consider `cat`, `kitten` and `dog`. The first two words share fewer positions
than the first and third. `kitten` occurs far less often than either of the
others. When the words have the same number of opportunities, this particular
decision reverses in both [WikiText](README.md) and [PG-19](books.md).

This follow-up asks how often that correction helps over a whole list. It uses
[the smaller experiment's counting method](../meaning/README.md) with two
changes. Pool the full training articles or books and take a single $k$ for
**all four words** in each quartet. Use the smallest of their four occurrence
counts, capped at 100 to bound the cost of exact counting.

For a Mass with $n$ uses, a particular observed position present in $f$ of them
will appear in

$$
\binom{n}{k} - \binom{n-f}{k}
$$

of its $k$-use rows. For two Masses, multiply these counts for each common
position, then sum. This counts the total size of the intersections over every
pair of rows. Divide by the corresponding total size of the unions. **Single**
treats the two immediate positions separately with their signs. **Both**
requires the two origins to occur together. Missing positions at paragraph
boundaries supply no observations. **Size** uses only the smaller occurrence
count divided by the larger.

## Directed choices

Here a quartet produces eight comparisons. Each Mass appears twice as reference,
twice as intended partner and twice as foil. The associated-foil subset uses
only the closer topical alternatives in the linked quartets. The entries count
correct decisions. No ties occurred at full scale.

| WikiText      | Original, 1,024 | Associated, 128 | Balanced, 512 | Associated, 64 | Opposition, 512 |
| ------------- | --------------: | --------------: | ------------: | -------------: | --------------: |
| Size          |             599 |              83 |           264 |             36 |             255 |
| Pooled Single |             776 |              99 |           368 |             41 |             316 |
| Equal Single  |             746 |              92 |           386 |             44 |             304 |
| Pooled Both   |             795 |             102 |           380 |             42 |             325 |
| Equal Both    |             733 |              88 |           384 |             43 |             323 |

| PG-19         | Original, 1,024 | Associated, 128 | Balanced, 512 | Associated, 64 | Opposition, 512 |
| ------------- | --------------: | --------------: | ------------: | -------------: | --------------: |
| Size          |             582 |              76 |           280 |             36 |             264 |
| Pooled Single |             767 |              89 |           405 |             47 |             314 |
| Equal Single  |             779 |              93 |           407 |             48 |             319 |
| Pooled Both   |             813 |              96 |           413 |             49 |             323 |
| Equal Both    |             763 |              89 |           394 |             46 |             324 |

Equating the number of observations per word can change the answer in either
direction. On the original questions **Equal Both** costs 62 correct decisions
on WikiText and 50 on PG-19. On the additional balanced list the change is a
gain of four on WikiText and a loss of 19 on PG-19. In the much larger book
collection **Equal Single** improves slightly over **Pooled Single** on all
three lists.

An observation that occurs once is present in only $k/n$ of the rows. Pooling
every occurrence into one set counts it on the same terms as a position that
recurs many times. Equating uses gives recurring positions more influence and
rare ones less. This changes more than the relative amounts of text available
for different words.

The gap also changes with scale. On the original 1,024 choices at the first
[PG-19 checkpoint](books.md#scale), Pooled Both and Equal Both were nearly tied
at 60.9% and 60.6% including half credit for ties. At 100 million tokens they
gave 796 and 759 correct. The remaining books added 17 correct under Pooled Both
and four under Equal Both. Even with $k$ capped, adding books changes which
subsets are available.

## Require all eight answers to agree

For four words there are exactly three ways to put them into two pairs. Ask
whether **every** Mass strictly prefers its proposed partner to **both** other
Masses. At most one pairing can meet that condition. Abstain when none does. The
three counts in each cell give intended pairings / competing pairings /
abstentions. This evaluates one decision per quartet, retaining every quartet in
the denominator.

| WikiText      | Original, 128 | Balanced, 64 | Opposition, 64 |
| ------------- | ------------: | -----------: | -------------: |
| Size          |  27 / 14 / 87 |  8 / 13 / 43 |    4 / 11 / 49 |
| Pooled Single |   47 / 3 / 78 |  19 / 4 / 41 |     7 / 7 / 50 |
| Equal Single  |   38 / 0 / 90 |  22 / 0 / 42 |     7 / 7 / 50 |
| Pooled Both   |   49 / 3 / 76 |  25 / 5 / 34 |   11 / 10 / 43 |
| Equal Both    |   34 / 0 / 94 |  19 / 1 / 44 |     8 / 4 / 52 |

| PG-19         | Original, 128 | Balanced, 64 | Opposition, 64 |
| ------------- | ------------: | -----------: | -------------: |
| Size          |  19 / 15 / 94 |  7 / 11 / 46 |     7 / 9 / 48 |
| Pooled Single |   44 / 5 / 79 |  30 / 3 / 31 |    10 / 7 / 47 |
| Equal Single  |   41 / 3 / 84 |  23 / 0 / 41 |     6 / 2 / 56 |
| Pooled Both   |   57 / 3 / 68 |  31 / 2 / 31 |     9 / 5 / 50 |
| Equal Both    |   42 / 2 / 84 |  22 / 0 / 42 |     7 / 4 / 53 |

On the original WikiText questions, Equal Both agrees with all 34 strict
pairings it returns. It passes over 94 quartets, including **all 32** contrasts
with opposites. Allowing strict agreement to choose which questions to answer
also changes the kinds of decisions represented.

On PG-19 the corresponding rule gives 42 intended pairings and two competitors.
Both competitors are opposites. On the separate opposition list only seven of
eleven strict answers agree with the intended pairing. Even requiring mutual
preferences can link the two ends of a contrast.

## Reproduce

Use the [prepared corpora](../corpus/README.md) and run from the repository
root.

```bash
python3 -m ai.training.scale_meaning.run --equal
python3 -m ai.training.scale_meaning.books --equal
```

The strict table in the command output separates the two competing pairings. Its
columns omit the associated-foil subset, since the decision involves all four
words at once.
