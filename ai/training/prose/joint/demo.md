# A five-paragraph demonstration

The [paper](../../../symbols.md#alignment-by-mobility) suggests aligning
observations, using a possible position to make a new observation and repeating.
This example lets you see which part of the evidence each step uses. Run it from
the repository root with Python 3.12 or later and a C++20 compiler.

```sh
python3 -m ai.training.prose.joint.demo
```

The [script](demo.py) creates a temporary training index. The first two rows
below belong to two different documents. The last three are paragraphs of a
third document. These sentences are invented to make the mechanism easy to
inspect. The experiment assumes no facts about those places.

> The village of Amber is named after Amber Creek in the hills.
>
> The village of Cedar is named after Cedar Creek in the hills.
>
> This bridge is named after Oak Lake in the valley.
>
> This bridge is named after Elm Lake in the valley.
>
> This bridge is named after Ash Lake in the valley.

## Ask for a continuation

Give the writer `The village of Linden is named after`. Case is folded and the
period occupies a position of its own. The Mass `linden` has no training
observations. All five rows end a segment with `is named after`. The five
different replies each have a single vote, so the literal rule takes the first.

| Method                                                      | Reply                       |
| ----------------------------------------------------------- | --------------------------- |
| [Longest ending](../literal/)                               | amber creek in the hills .  |
| [One differing position](gap/)                              | amber creek in the hills .  |
| [Carry the earlier Mass into its later position](exchange/) | linden creek in the hills . |

The first two documents align for seven positions with one difference. In each,
the Mass four positions before the answer returns at the first following
position. Mark both returns with the address of the earlier Mass. The marked
replies agree even though `amber` and `cedar` differ. Reading that address in
the current opening gives `linden`.

## Use one word of the reply

Append just `linden` and ask again. Now two positions differ in each of the
first two rows. Every training row ends the previously matching part with a word
other than `linden`.

| Method                                               | Reply                        |
| ---------------------------------------------------- | ---------------------------- |
| [Repeat the original transfer procedure](recur/)     | Silence                      |
| Free just the last position                          | lake in the valley . `<End>` |
| [Link every occurrence of the changed Mass](repeat/) | creek in the hills . `<End>` |

Freeing the final position makes all five sites agree over four positions with a
single difference. Three share the `lake` reply. Linking the two uses of
`linden` can instead align eight positions with either `amber` or `cedar`. The
agreement supplies the entire remainder of the original proposal and its End.

The demonstration then changes `linden` to another unseen spelling, `orchid`.
The spelling at the proposed return changes with it. Substituting `near` for
`of` before `linden` leaves the shorter literal choice intact but removes the
longer one-difference alignment. There is no transfer in that case.

The choice of examples favors this mechanism. It establishes no fact about a
village's name, or even whether a village exists. For frequencies in ordinary
prose, compare [direct transfer](exchange/), [repeated decisions](recur/) and
[linked changes](repeat/) on their separate populations.

## Try other paragraphs

Each UTF-8 training file is a separate document with one paragraph per nonempty
line. Supply `--training` once for each document, followed by one or more
openings. With only one document there can be no confirmation across documents.

```sh
python3 -m ai.training.prose.joint.demo --training first.txt --training second.txt "a different opening"
```

The [reader](demo.cpp) calls the same decision functions used in the full
experiments. The second ballot is shown only after a confirmed transfer. It
appends the proposed words through the first marked return, including that
return. The visible opening can grow by one to six positions in this step.
