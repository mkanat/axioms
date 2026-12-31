# Can a second pair of spellings confirm a change?

[The first writer](../README.md) changed
[urro's “No parking is permitted here.”](https://tatoeba.org/en/sentences/show/12606864)
to “No parking is required here.” Why prefer `allowed`? Consider what the same
system discovered in **other** words. Count distinct [frames](../methods.md)
that retain at least three other words and have two to four possible occupants,
including longer alternatives.

| Exchange             | Complete frames shared | Coverage |
| -------------------- | ---------------------: | -------: |
| permitted / required |                    177 |   0.1495 |
| permitted / allowed  |                    361 |   0.1472 |
| permit / allow       |                    160 |   0.1265 |

Coverage measures shared frames relative to all uses. It favors `required` by
just 0.0023. Comparing shorter spellings changes the decision.
`permit / require` fell short of the original minimum of three frames. In 160
different frames one English row had `permit` where another had `allow`.

We used that additional evidence to write **“No parking is allowed here.”** In a
blind check on three other passages containing `permitted`, both readers of each
proposal accepted `allowed` and rejected `required`. The same method changed
`oldest` to `youngest` on the strength of `older / younger`.

## Which observations count?

We followed [Similarity from Symbols](../../../symbols.md) at two scales. First
align words in complete utterances, with the text on either side fixed. Then
align letters from the beginning of the competing words. If changing their
endings reveals a second pair with shared positions elsewhere, let it contribute
to the first choice. The [plan](plan.md) gives the exact spelling requirements
and controls. They are experimental choices. No dictionary, list of endings or
sentence links went into a prediction.

The [unlinked training text](../../corpus/tatoeba.md) yielded 10,219 single-word
exchanges involving 3,713 words. Each exchange changes at least one of the first
three letters. Of these pairs 1,000 had parallel evidence. The largest
supplement for any given exchange comes from **one** other pair.

- **Coverage** gives $q=c/(a+b-c)$ for $c$ complete shared frames and $a,b$
  occurrences. **Parallel** adds the greatest coverage among aligned variants of
  the words. **Bounded** caps the addition at the original $q$.
- **Apart** spends one shared frame for each row containing both forms. Its
  score is $r=\max(0,c-t)/(a+b-c)$ for $t$ such rows. The idea is that writers
  may need both words precisely because they differ in Meaning. **Both** adds
  bounded parallel support to this score, calculating $r$ on the supporting pair
  too.

As a check after seeing the results, require both the direct and the supporting
exchange to meet the one-eighth coverage cutoff used in the
[first study](../README.md). Only two pairs qualified, `allow / permit` and
`allowed / permitted`. They support each other. The motivating example is
unusually favorable.

## What survives in a passage from another book?

We first chose one occurrence per word where any of these five rules disagreed.
This gave 599 words from 81 PG-19 test books. We then [repeated](repeat.md) the
two comparisons below on new occurrences in 44 PG-19 development books and 181
Brown documents. Each line compares two answers to the **same** input. Count
only the words where those two rules disagree. The location of the change is
fixed.

| Evidence added            | Source         | Different choices | Same Meaning before | After | Gained | Lost | At least the gist before → after |
| ------------------------- | -------------- | ----------------: | ------------------: | ----: | -----: | ---: | -------------------------------: |
| Parallel to coverage      | PG-19 test     |               217 |                  27 |    34 |     25 |   18 |                          66 → 77 |
|                           | PG-19 dev      |               215 |                  19 |    29 |     23 |   13 |                          61 → 64 |
|                           | Brown training |               217 |                  15 |    29 |     23 |    9 |                          52 → 68 |
| Bounded parallel to Apart | PG-19 test     |                84 |                  10 |    24 |     20 |    6 |                          26 → 36 |
|                           | PG-19 dev      |                82 |                   8 |    18 |     13 |    3 |                          22 → 32 |
|                           | Brown training |                85 |                   4 |    19 |     15 |    0 |                          19 → 32 |

Sources were absent from Tatoeba training under case and punctuation
normalization. Two of 1,265 initial PG-19 proposals reproduced training word
sequences. Both received grade 1 from both readers. No later proposal matched a
training word sequence.

The new passages repeat many of the same choices. Of 215 words with all three
comparisons between coverage and parallel, 40 gained more strict passes than
they lost, 24 lost more and 151 tied. For the second comparison the counts were
23, 5 and 53 among 81 words. Of its gains, 6, 3 and 4 in the three samples
simply restored what coverage had chosen before any adjustments. Dropping
`permitted` costs both comparisons one gain in each sample.

Charging for joint use had a cost. Across all 599 first passages, coverage gave
54 strict passes and 160 broken sentences. Apart alone gave 52 strict passes and
208 broken sentences. The combined rule gave 66 strict passes and 204 broken
sentences. These are deliberate disagreements, with one vote per input word. The
result says little by itself about how often the writer changes a sentence
usefully.

## Where the evidence misleads

- **Unrelated spellings.** `these / here` had coverage 0.00026. `them / her`
  supplied 0.02293, enough to displace `those`. The program wrote “thanks to all
  here causes” in [Gutenberg 3340](https://www.gutenberg.org/ebooks/3340).
  Bounding the contribution kept `those`.
- **Opposites with genuine variants.** The exchange `closed / opened` found
  support in `close / open`. Charging for joint uses restored `closed / shut`.
  That control failed for `tallest / shortest`, supported by `taller / shorter`.
  The towers in [Gutenberg 55871](https://www.gutenberg.org/ebooks/55871) went
  from tallest in the world to shortest. `tallest` and `shortest` shared five
  qualifying frames but never occurred in a row together.
- **One Mass, multiple Meanings.** Readers accepted `passport` for `key` where
  French was “the key to this second education” in
  [Gutenberg 7412](https://www.gutenberg.org/ebooks/7412). The same change
  failed for a room key in
  [Gutenberg 34100](https://www.gutenberg.org/ebooks/34100) and a cabin key in
  Brown `cl02`. The rule always gives the same answer for a particular word.

## Can the writer choose the location too?

On 6,474 directed English alternatives from
[five held partitions](references.md), parallel support recovered 3,831 exact
changes with the spot supplied, near the 3,836 for coverage. With no supplied
location the scores were 2,857 and 3,114. Most of the loss came from **moving
the edit to a different word**. This check counts the one linked utterance on
each trial. Readers can accept another good answer.

A [final outside check](open.md) let the rules choose any word in each of 8,578
Brown and Books development utterances. When Apart chose the spot, adding
bounded parallel support for the replacement changed just 174 answers. Across
all 174 the number of strict passes rose from 20 to 55. The number preserving at
least the gist rose from 74 to 76. This is a gain of 35 strict passes over the
whole set, **0.41 percentage points**. Even with a substantial effect on certain
words, there were few chances to use it.

We used 94 fresh AI agents for these variant studies, with two readers per
display. They agreed on 3,904 of 4,099 grades. They used the
[same guide](../reading.md) without rule names or alternate answers for the same
source. Strict passes require both readers to give 3, and gist requires both to
give 2 or more. These agents share a model family and can make the same errors.

[Reproduction instructions](reproduce.md) include the file checks and a command
for trying a sentence. Examples from Project Gutenberg are excerpts from
[PG-19](../../corpus/README.md) with case and punctuation spacing adjusted. The
original parking example is adapted from the linked
[Tatoeba contributor](https://tatoeba.org/en/sentences/show/12606864) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
