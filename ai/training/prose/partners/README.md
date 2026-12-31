# Can a different word supply the next few positions?

[Similarity from Symbols](../../../symbols.md) suggests that repeated
observations of where two Masses occur can reveal similar uses. A way to test
that idea is to move the origin of a paragraph and ask whether the new alignment
helps us write something we could not recover from the original Mass alone.

This experiment separates the information in an earlier stretch of wording from
the information in a proposed partner for the last word. It also tries a second
alignment at the next position. We use **partner** to mean a candidate for a
similar use, with no dictionary claim attached.

## Try an opening

With the [corpus tables](../files.md), partner observations and
[interactive reader](../live/) prepared, try this development example.

```bash
python3 -m ai.training.prose.live --rule one_col --rule agreement \
  'the genus Pseudomonilicaryon, which is distinguished from Dileptus'
```

| Source of the completion              | Next six positions                |
| ------------------------------------- | --------------------------------- |
| Literal observations of the last Mass | margaritifer has a slender body , |
| Agreement across substitutions        | by the form of the carina         |
| Author                                | by the shape of its macronucleus  |

No training paragraph contained either `from dileptus` or `dileptus by`. There
were 31 earlier occurrences of `, which is distinguished from` with a different
last Mass. Three had the required positional evidence elsewhere. Two agreed on
`by`. The continuation recovered two positions, then described a different
structure. The [exact sources and other cases](examples.md) explain what each
observation contributed. These excerpts are adapted from English Wikipedia
contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## What counts as learning?

1. **Mass.** Observe the same spelling in different paragraphs. Center
   observations on that spelling and retain signed positions. Also center on an
   earlier Collection of several spellings.
2. **Mobility.** Ask which different Masses occupy the same places. For a
   proposed substitution, look for shared positions on both sides in other
   articles. The [study plan](plan.md) separates this evidence from the words
   already matching the visible paragraph.
3. **Meaning.** Treat agreement as evidence for a possible shared use. Test it
   by asking whether a placement transfers to a fresh opening. The same spelling
   can occur in unrelated discussions, and unrelated spellings can have similar
   positions. A successful transfer alone cannot identify a concept.
4. **Mobility again.** Use a proposed partner as the new origin. Repeat the
   alignment on its follower and candidates known after the original Mass.
   Separately try [constructing a continuation](construction.md) from positions
   supplied by different rows.

On [development](development.md), a useful sign was a column recurring across
different substitutions on different articles. The
[selected procedure](agreement.md) recovered 1,294 previously unobserved
placements of the next Mass in 3,085 attempts. A simple vote without the partner
stage could already recover 1,031 of them. Forcing a second alignment at the
next position often discarded better proposals. The
[matched control](matched.md) changes the observed positions of the last Mass
while retaining its training count, the available donor rows and the literal
evidence.

The [decisions for the separate article test](freeze.md) fix the procedure,
controls and development evidence.

## A worked example

The following deliberately small example is
[an executable test](test_partners.py) called `test_harbor`. It illustrates the
original double alignment. The selected agreement rule would decline to change
the literal choice in this case because only one partner supports `carried`.

> at the harbor tugboats …

In this constructed training set, `harbor tugboats` has never occurred.
Immediately after `tugboats`, the most frequent word is `towed`. The earlier
Collection `at the harbor` appears on three training articles.

| Prior wording | Word in the position of `tugboats` | What followed                       |
| ------------- | ---------------------------------- | ----------------------------------- |
| at the harbor | hotels                             | hosted visitors .                   |
| at the harbor | hotels                             | hosted guests .                     |
| at the harbor | ferries                            | carried passengers across the bay . |

Hiding just the last word and voting on the next column would choose `hosted`.
Instead, look in other articles, excluding every instance immediately after
`harbor`. We find `blue tugboats moved` and `blue ferries moved`, also
`two tugboats turned` and `two ferries turned`. With each candidate at the
origin, the same Masses occupy −1 and +1 in two different settings. That makes
`ferries` a partner here.

Now take `carried` from that donor and `towed` from the observed followers of
`tugboats`. Can we align them too? Other rows give both `ships … loads` and
`crews … cargo` with either word in the middle. None of those observations is
immediately after `tugboats` or `ferries`.

| Procedure                                                | Chosen continuation                 |
| -------------------------------------------------------- | ----------------------------------- |
| Use the literal last Mass                                | towed barges .                      |
| Pool alternatives after the earlier wording              | hosted visitors .                   |
| Require both alignments and propose a new first position | carried passengers across the bay . |
| Exchange that first word with the aligned familiar one   | towed passengers across the bay .   |

The awkward last row illustrates a limit of local positional evidence. `towed`
and `carried` shared the positions around `loads` and `cargo`. Whether they can
share them around `passengers` is a further question.

## Reading and repeating the study

The [ballot reference](ballots.md) specifies how signed positions turn into
votes. The [original run order](reproduce.md) and
[follow-up commands](followup.md) give the preparation, checks, table
definitions and usage of the [selected direct reader](agreement_reader.py).
