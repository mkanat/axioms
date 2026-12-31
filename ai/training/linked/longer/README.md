# How many words can one change supply?

Take
[What's the best way to contact you?](https://tatoeba.org/en/sentences/show/2737305)
and ask for a restatement beginning **What's the best way to get**. Supply no
other clues. The writer has to decide what to say, how many words to supply and
when it can pick up the rest of the original again.

| What the writer used                         | Ending it supplied     |
| -------------------------------------------- | ---------------------- |
| [Earlier rule](../continuation/README.md)    | you?                   |
| New observations, changes up to three words  | started?               |
| Same observations, changes up to eight words | **in touch with you?** |

The last answer matches
[the linked English utterance](https://tatoeba.org/en/sentences/show/2737303).
The middle answer sounds like English but loses the question. Both originals are
by CK. Here and below we use the
[Tatoeba English export](../../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We folded case,
counted punctuation as positions and restored ordinary capitalization and
spacing for display. The completions are experiments with these utterances.

**There were nine shared frames** for `contact` and `get in touch with` in
1,635,630 other English rows. Two examples, all by CK, are

| Training row                                                                                  | Other row at the same endpoints                                                                         |
| --------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| [There's someone I have to contact in Boston.](https://tatoeba.org/en/sentences/show/3023979) | [There's someone I have to get in touch with in Boston.](https://tatoeba.org/en/sentences/show/3023978) |
| [Do you know how to contact Tom?](https://tatoeba.org/en/sentences/show/3738197)              | [Do you know how to get in touch with Tom?](https://tatoeba.org/en/sentences/show/3524344)              |

The first changed word `get` lets the writer choose this exchange. It finishes
the Collection by adding `in touch with`, then copies `you?` from the original.
Two ideas from [Similarity from Symbols](../../../symbols.md) work together. The
Collection can take the position of one word, and its own internal order
determines what to write once we have seen its beginning.

**Such long additions were rare and error-prone.** Of 751 one-language questions
requiring at least three new positions, only 30 could be answered exactly by any
of the 3,049,659 discovered exchanges. The primary rule recovered six. Across
all 5,866 one-language questions, widening the allowed changes recovered 17
answers and spoiled 18.

## Where the first difference falls

Supply a whole English utterance and a second one only through its **first
different word**. Sometimes that is one word from Start, sometimes most of the
utterance. There is no list of possible endings. The earlier
[matching](../README.md) and [two-word completion](../continuation/README.md)
studies had used 15,398 test components. We excluded all of them and chose at
most one question per remaining component in each panel. None of the 18,818
distinct selected source or reference texts occurred in training.

Only unlinked English training text was used to discover positions. Use
[the independent links](../../corpus/tatoeba.md) for evaluation. **Direct**
means an English-to-English link. In the other panels there is no direct link,
but the two English utterances are linked to the same foreign ID in either two
or more languages or exactly one. The one-language panel is the largest and has
the weakest corroboration. References can lose distinctions in English. The
panels can overlap and should be read separately.

The writer can use the [earlier rule](../continuation/README.md) or a new
exchange whose first word matches the last supplied word. Prefer the exchange
with the largest number of shared frames, then the largest fraction of shared
uses. Preserve a witnessed movement at Start or insertion or deletion from the
earlier rule. Otherwise require the new choice to exceed the earlier change's
fraction, or zero if there was no change. Complete the exchange and append the
remaining source words. Up to seven new positions can be supplied. See
[methods](methods.md) for all choices and [the design](design.md) for
development decisions.

| Exact endings, including punctuation       | Questions | Earlier rule | New, up to 3 | New, up to 8 |
| ------------------------------------------ | --------: | -----------: | -----------: | -----------: |
| Direct                                     |     2,863 |        2,605 |        2,602 |        2,604 |
| Two or more languages                      |       694 |          371 |          384 |          385 |
| One language                               |     5,866 |        2,210 |        2,285 |        2,284 |
| Direct, at least one new position required |       319 |          220 |          222 |          224 |
| Two or more, at least one new              |       264 |           48 |           61 |           62 |
| One, at least one new                      |     3,287 |          350 |          397 |          403 |
| Direct, at least three new                 |         8 |            0 |            0 |            2 |
| Two or more, at least three new            |        19 |            0 |            0 |            1 |
| One, at least three new                    |       751 |            0 |            0 |            6 |

A **new position** here means a hidden token beginning with a letter or digit
whose Mass is absent from **both** supplied texts. We require the stated number
in every accepted ending. All nine exact endings in the final three rows also
contained at least three _distinct_ new Masses. Most of the improvement over the
earlier rule came from the larger set of observations available even to the
three-word version.

## What if two more words are given?

[When did you last see your mum?](https://tatoeba.org/en/sentences/show/12152984)
is by sundown. Here are three runs. In the last row we deliberately reversed
only the two extra words.

| Visible beginning     | Writer supplied              |
| --------------------- | ---------------------------- |
| When was              | doing you last see your mum? |
| When was **the last** | **time you saw your mum?**   |
| When was **last the** | see your mum?                |

The middle one matches
[sundown's linked row](https://tatoeba.org/en/sentences/show/12152982). It used
exactly one witness for a change of **four** words into **six**. In training, CK
had written
[When did you last see Tom alive?](https://tatoeba.org/en/sentences/show/11910348)
and
[When was the last time you saw Tom alive?](https://tatoeba.org/en/sentences/show/3417534).
The longer clue selected the change. The rest came from the new source.

We repeated this comparison on the **same questions**, requiring one unambiguous
reference text, two more lexical tokens and at least one further word. Score
only the suffix after those two positions. When the two words were withheld we
discarded the first two predicted tokens before comparing. The reversed words
disrupt ordinary English and alignment to the copied suffix. That perturbation
measures sensitivity to position.

| Remaining suffix                                               | Questions | Withheld | Reversed | Supplied | Gained vs withheld | Lost |
| -------------------------------------------------------------- | --------: | -------: | -------: | -------: | -----------------: | ---: |
| Direct                                                         |     2,168 |    2,048 |      194 |    2,095 |                 55 |    8 |
| Two or more languages                                          |       251 |      133 |       23 |      167 |                 36 |    2 |
| One language                                                   |     3,811 |    1,543 |      315 |    1,923 |                414 |   34 |
| One language, originally requiring three or more new positions |       705 |        5 |        1 |   **28** |                 23 |    0 |

After seeing the extra words the short rule got five of the final 705. Each of
the 23 gains over withholding still required introducing one or two words absent
from the visible input after the extra clue. Two further blind readings endorsed
all 23. This last check examined **successful cases**. It does not measure the
proportion of arbitrary attempts that make sense.

## Can another Collection supply an unobserved change?

Start with
[He told us to depart at once.](https://tatoeba.org/en/sentences/show/449191) by
CM. Give the opening **He told us to set**. The wide writer gave _at once._ A
separate two-step comparison gave **off at once.**, matching
[blay_paul's row](https://tatoeba.org/en/sentences/show/449366).

- `depart` shared ten frames with `leave`, including CK's
  [70418](https://tatoeba.org/en/sentences/show/70418) and
  [503849](https://tatoeba.org/en/sentences/show/503849).
- `leave` shared five with `set off`, including CK's
  [2031097](https://tatoeba.org/en/sentences/show/2031097) and sundown's
  [1062416](https://tatoeba.org/en/sentences/show/1062416).
- Replacing `depart` by `set off` in **any** training row never gave another
  training row, even counting crowded frames and short texts.

When we required no direct offer and used the intermediate form, 38 of 4,800
one-language proposals were exact. A control using a different intermediate form
of similar length, usage and number of partners gave 15 of 4,565. Where both
answered, the first recovered nine that the control missed and the reverse
happened three times. Falling back on these inferred changes when earlier
evidence ran out **reduced** exact endings from 2,210 to 2,171.

There is also a problem with the references. The change from
[This doesn't have to happen again.](https://tatoeba.org/en/sentences/show/3131486)
to [This must not happen again.](https://tatoeba.org/en/sentences/show/3734890),
both by CK, was recovered through `shouldn't`. Both readers rejected it.
Removing a requirement and imposing a prohibition are different things.

## What sounded right?

Separate agent sessions saw a source and one candidate with opaque IDs. Two
judged the writer, two the comparison and two the linked references. Both
readers of each version had to approve it. All used the same underlying model
and can share errors. These are qualitative diagnostics.

The [fixed samples](review.py) are disjoint in the order shown. For the first
three, compare the wide writer against the earlier rule. The last row compares
two-step proposals absent from the direct offers against proposals via a
scrambled intermediate form.

| 50 per sample                            | Natural, writer | Natural, comparison | Preserves, writer | Preserves, comparison | Preserves, reference |
| ---------------------------------------- | --------------: | ------------------: | ----------------: | --------------------: | -------------------: |
| One language, three or more new required |              30 |                  29 |                18 |                    17 |                   30 |
| Three or more new actually supplied      |              19 |                  12 |                 3 |                     4 |                   29 |
| Other changed proposals                  |              37 |                  16 |                21 |                     7 |                   33 |
| Two different indirect proposals         |              24 |                   6 |                 0 |                     0 |                   37 |

Common positions sometimes supplied a natural continuation while failing to
preserve the original thought. See [further controls](controls.md) for
concentration, reference noise, intermediate forms, recovered examples and
tradeoffs between ranking rules.

## Try a completion

Follow [the preparation steps](methods.md#reproduce). The optional witness check
searches the English text again, verifies the number of shared frames and
includes contributor and ID with each displayed row.

```sh
python3 -m ai.training.linked.longer.trace "What's the best way to contact you?" "What's the best way to get" --witnesses 2
python3 -m ai.training.linked.longer.trace 'When did you last see your mum?' 'When was the last' --witnesses 1
python3 -m ai.training.linked.longer.trace 'He told us to depart at once.' 'He told us to set' --via --witnesses 1
```
