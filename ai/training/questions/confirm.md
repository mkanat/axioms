# Preferred order and possible order

The [preceding comparison](separate.md) showed two opposite effects. Returning
the first word immediately before an insertion often helped with a plain mover.
It spoiled every previously correct answer involving one of the three heads
associated with a simple addition or a spelling change.

## Apply the distinction to new inputs

Keep the procedure for a separately expressed `not`. For plain movers, if the
word after the **longest witnessed opening** is the expansion `not`, the leading
insertion `really`, or the next most frequent insertion `still`, put the mover
right before it. The decision uses the distinct kinds of H found earlier. See
the [plan](confirm-plan.md) and [implementation](confirm.py).

The choice of longest opening matters. Both `you` and `you really` match known
openings. The latter can absorb the very word we are looking for. This happened
in thirteen of the new natural examples. Eight still had a marker in the next
position. Five counted as controls with another following word. The new rule
differs from simply selecting the better of the two columns from the previous
table.

From the remaining Tatoeba development groups we used 480 natural questions. We
required a recognized opening with room for another word and a tail. We took all
276 cases with one of the three markers in that next position and mixed in 204
with other words there. All procedures tried every row.

| Type of initial word | Next position |   Cases |  Agreed | Both declined | Previous | Return before markers for all H | Return before markers for plain movers | After any known opening for plain movers |
| -------------------- | ------------- | ------: | ------: | ------------: | -------: | ------------------------------: | -------------------------------------: | ---------------------------------------: |
| Movement             | Marker        |     152 |     150 |             2 |      110 |                             147 |                                    147 |                                      147 |
| Movement             | Other         |     128 |     123 |             1 |      115 |                             115 |                                    115 |                                      118 |
| Addition or spelling | Marker        |     124 |     124 |             0 |       86 |                              19 |                                     86 |                                       86 |
| Addition or spelling | Other         |      76 |      75 |             1 |       72 |                              72 |                                     72 |                                       72 |
| **Total**            |               | **480** | **472** |         **4** |  **383** |                         **353** |                                **420** |                                  **423** |

For ordinary movers the new position gained 28 exact responses with `really` and
nine with `still`, without a loss. In the 52 agreed marked cases absent as
training stretches and beyond a single word edit, it matched 50, compared with
34 before. Ordinary movement and addition do call for different answers. The
[scores](confirm-scores.tsv) give little evidence that the restriction to
markers is necessary. Using every known opening for plain movement improved five
more answers and spoiled two.

## Repeat the comparison with a different insertion

On other source groups, create otherwise identical questions with separate `not`
and `still` like the previous experiment with `really`. All 240 source groups
differed from those in the first intervention. They had appeared in earlier
writing panels in unaltered form. We used twelve new writers across these and
the natural questions. No writer received both members of any pair.

| Type of first word   | Pairs | Both agreed | Previous | All H | Plain movers | Plain movers after any known opening |
| -------------------- | ----: | ----------: | -------: | ----: | -----------: | -----------------------------------: |
| Movement             |   120 |         113 |       78 |    99 |           99 |                                   99 |
| Addition or spelling |   120 |         117 |       64 |     0 |           64 |                                   64 |

Each result requires complete exact outputs on **both** questions. The new rule
gained 23 and lost two on ordinary movement. For this particular sample, just
moving H past a single word on those questions got 97/113 pairs. The
[paired scores](confirm-pairs.tsv) separate those controls. The 64/117 on
addition and spelling leave a different error for the
[next study](insertions.md).

## How often do both orders work?

Consider the difference between `there really is` and `there is really`. If a
writer happens to prefer one, an exact comparison rejects the other. Six new AI
readers [judged](reading.txt) whole sentences in the two arrangements, together
with a foil that puts the mover last. Each case went to two readers, with
different random-looking IDs and ordering.

We took all eligible changes involving **plain movers** from three comparisons.
The old and new proposals had to differ solely in the position of a single
occurrence of H. The third order had to be distinct. This restriction to plain
movers was implicit in the code but missing from the original plan. It excludes
five eligible differences with `did` from the first intervention. One natural
difference also fails the single-occurrence condition.

| Source                       | Inputs checked | Different | Rated | Both readers accept earlier | Both accept direct return | Both accept both |
| ---------------------------- | -------------: | --------: | ----: | --------------------------: | ------------------------: | ---------------: |
| First intervention, `really` |            160 |       138 |   138 |                         116 |                       125 |              116 |
| Second intervention, `still` |            120 |        37 |    37 |                          23 |                        27 |               23 |
| Natural questions            |            280 |        37 |    36 |                          32 |                        35 |               32 |

Acceptance here requires both the grammatical form and the proposition. No foil
was jointly accepted. Of 117 newly exact `really` statements among these
**individual** questions, both readers accepted both arrangements in 109. The
corresponding figures were 19 of 23 with `still` and 32 of 36 on natural
questions. These [ratings](order.tsv) measure a different property from exact
word order. They suggest that many gains concern which of two possible word
orders a writer will choose. The same model supplied all judgments, and the
[review](order-scores.tsv) showed alternatives together.
