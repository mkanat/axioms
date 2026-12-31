# Can the same position hold opposite Meanings?

“Is this seat **vacant**?” can become “Is this seat **occupied**?” or “Is this
seat **open**?” by changing one word. The second question reverses the first.
The third asks nearly the same thing. What could we see in positions alone that
would distinguish those two changes?

All three questions occur in [Tatoeba](../../corpus/tatoeba.md), contributed by
CK ([vacant](https://tatoeba.org/en/sentences/show/1495876),
[occupied](https://tatoeba.org/en/sentences/show/11054136),
[open](https://tatoeba.org/en/sentences/show/1886888),
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/)). We have
normalized spacing and emphasized the changing word.

| Partner for vacant | Shared utterance positions | Books within six places | Books with the intervening words | Books also matching an earlier origin |
| ------------------ | -------------------------: | ----------------------: | -------------------------------: | ------------------------------------: |
| occupied           |                          2 |                     194 |                                5 |                                     3 |
| open               |                          1 |                     127 |                                7 |                                     0 |

The last column comes from alignments such as `were X or Y`. The first matching
[book](https://www.gutenberg.org/ebooks/46479) contains “were vacant or
occupied”. We found the alignment by looking across thousands of changes of
**letters in other words**. We had a reason to suspect these particular
positions might express opposition. The question was whether they could help on
words we had set aside.

They could. When we compared an explicitly listed opposite with a listed
synonym, counting books matching both origins scored **72.95%** with equal
weight per starting word and half credit for ties. Using just the intervening
words scored **55.51%**. The same positions also turn up many alternatives such
as consecutive numbers. Even among 200 disjoint pairs with the strongest book
support, readers agreed on opposite Meanings in only **65** of the utterances.
And a plausible opposite can be wrong as the next word in a passage.

[What we tried to write](writing.md) · [The initial plan](plan.md) ·
[Reproduction and data](reproduce.md)

## From letter positions to word positions

We used the recursive proposal in [Similarity from Symbols](../../../symbols.md)
at three scales.

1. **Mass.** Make each word a row of letters. Align the two ends separately.
   Which additions to the beginning of a word often appear with that same word
   on the other side of a single intervening word? In 28,390
   [PG-19 books](../../corpus/README.md), `un` had 1,122 distinct bases in that
   position, ahead of `re` with 482. Final `s` had 2,868. The most frequent
   addition overall would have been a different choice.
2. **Mobility.** Move up a level and align paragraphs on **both** forms in
   either order. In `U X M Y`, X and Y are the two forms, M is everything
   between them and U is one or two places immediately before X. Keep frequently
   repeated U and M combinations in which the initial `un` change is especially
   common among spelling changes. For instance, `whether X or Y` had 164 such
   pairs among 297, with examples in 480 books. We retained
   [29 alignments](results/forms.txt) with seven different M's. Here the pair of
   earlier and intervening positions acts as one Collection.
3. **A proposed distinction in Meaning.** Independently, take any two words that
   occurred in a Tatoeba training utterance with every other token, punctuation
   mark and boundary identical. Allow two through 24 observed occupants,
   retaining at least three other letter-initial tokens. Apply a book frequency
   and spelling screen. Every one of these **282,704 pairs** was set aside from
   the letter search, removing 1,043 overlaps. For each pair count distinct
   books containing it at the retained positions. Call that count **Joint**.
   Call the count using M alone **Gap**.

The choice to interpret these positions as possible oppositions came from the
[earlier study](../../opposition/README.md). We inspected book counts and
examples to set the cutoffs. A preliminary pass even picked out dictionary
entries in PG-19. We screened out entire books by title and recomputed all
counts on the remaining 2,332,867,406 tokens. The screen can miss other
reference works, quotations and related editions. We used no supplied
connectives, parts of speech or list of opposites. The
[initial seal](before.sha256) includes the [forecast digests](predicted.sha256),
the plans and all the original scoring procedures.

## Choosing between known alternatives

Only after generating the forecasts did we compare them with
[English Wiktionary](../../corpus/entries/README.md). Among the 282,704 pairs we
found 280 with an explicit opposite and 1,662 with an explicit synonym on a
sense, keeping only unmarked sources in either direction. Eight pairs had
conflicting direct labels and were excluded. Most pairs have no answer under
this check.

For each of the 237 words X with both kinds of links, compare **every** listed
opposite with **every** listed synonym in the exchange inventory. The method
gets a point when it gives the opposite a higher count, zero when lower and half
a point on a tie. Average these scores for each X, then give all X's equal
weight. This reduces the influence of words with long lists.

| Which comparisons qualify                 | X's | Comparisons |  Joint |    Gap | Anywhere within six places |
| ----------------------------------------- | --: | ----------: | -----: | -----: | -------------------------: |
| All                                       | 237 |       1,117 | 72.95% | 55.51% |                     60.15% |
| Both links in the same definition         |  94 |         271 | 72.50% | 52.94% |                     59.15% |
| All three words in one utterance frame    |  99 |         190 | 73.99% | 52.26% |                     56.02% |
| No repeated spelling across comparisons   | 120 |         120 | 74.58% | 59.17% |                     59.17% |
| No word from a discovery pair with `un`   | 168 |         690 | 73.65% | 56.42% |                     60.58% |
| Both alternatives observed at Joint       |  93 |         241 | 87.15% | 60.91% |                     62.10% |
| Frequency and nearby books within twofold |  64 |         122 | 76.62% | 46.90% |                     57.89% |
| Also match Gap books within twofold       |  22 |          37 | 80.68% | 60.23% |                     51.89% |

Joint had 562 outright wins, 348 ties and 207 losses. The raw score with half
credit, weighting comparisons equally, is 65.89%. Joint beat Gap at 116 starting
words and lost at 24. Counting only the earlier origin scored 59.87%. Using the
smaller of the two separate counts scored 59.65%. Putting the earlier words
after the pair scored 64.78%. Using `re` and final `s` to choose alignments gave
42.30% and 62.86%. Those additions also produced different numbers of
alignments. Allowing punctuation alone in U did slightly better at 73.83%. The
particular 29 alignments have no claim to optimality.

The stricter [template check](../../corpus/entries/markup/README.md) found 222
starting words and scored 71.90% for Joint. This checks the extraction of the
same source material. Including whole-entry links in the original check gave
71.27% on 452 starting words. Including external sources as well gave 68.24%
on 647. [All comparisons](results/lexical.txt) ·
[Direct templates](results/markup.txt)

### When the writer has to find its own partner

For each X choose just one word from **all** its eligible partners. Among the
237 words with both kinds of links, Joint chose 118 listed opposites, 10 listed
synonyms and 109 unresolved words. Gap chose 69, 28 and 140 respectively. Across
**all 17,986** words Joint chose 207, 479 and 17,300. There are many more listed
synonyms available. We cannot assign a success rate to the unresolved choices.
[Open choices](results/lexical.open)

### Can a third word carry the distinction?

Suppose X and Z share a position in an utterance with just those two occupants.
Suppose Z and Y appear in Joint on at least two books, while X and Z do not
reach that threshold. Count each such Z as a vote for X and Y to be opposites.
Also allow the two roles to reverse.

On the 331 comparisons where **neither** choice had a single Joint book, these
votes scored 55.64% across 103 starting words. Counting the more common
candidate as the opposite gave 61.82%. Preferring the pair with **fewer** shared
two-occupant frames gave 68.56%. Allowing any shared frame on the unmarked side
of the third-word comparison gave 64.82%. The particular recursive rule is weak
where we need it most. Used just to resolve ties, it raised the full Joint score
from 72.95% to 74.82%, a result which needs those controls for perspective.

## Does it mean the same thing in this use?

Pick three words that share one actual utterance. X and one alternative appeared
at Joint in at least two books. X and the other appeared there in none. The
control had at least as much Gap evidence and at least as many distinct
midpoints observed in both orders. Match word frequencies, nearby books, Gap
books and number of shared utterances, first within twofold and then fourfold.
Keep 235 triples with disjoint spellings. A separate sample takes the first 200
disjoint pairs in descending Joint order. Both samples exclude shared first or
last three letters and embedded words.

Two fresh AI sessions judged each exchange in its utterance, following the same
[rubric](rubric.md). They saw neither book evidence nor labels, and a session
never saw both alternatives to the same X. We used 34 packets and retained
[every ballot](ballots.txt). These are repeated judgments by one model family.
They are correlated and can have systematic errors.

| Where both readings agree      | Joint, 235 | Control, 235 | High support, 200 |
| ------------------------------ | ---------: | -----------: | ----------------: |
| Opposite                       |         15 |            1 |                65 |
| Nearly equivalent              |         11 |           20 |                 2 |
| Conventional counterparts      |          2 |            0 |                32 |
| Other members of the same kind |         90 |           85 |                72 |
| Other                          |         98 |          112 |                13 |
| Uncertain                      |          0 |            1 |                 0 |
| Readers disagree               |         19 |           16 |                16 |

In one triple both changes expressed opposition. That leaves **14 Joint-only
cases and zero control-only**. Among the 118 tighter matches the counts were 10
and 1 before subtracting the shared case. A later check found 14 and zero in the
221 triples with neither pair explicitly linked in our main dictionary check.
The source is concentrated. Excluding every triple with a contribution from the
leading author leaves only 61 and the counts become 2 and zero.
[All reading results](results/readings.txt)

## Where the interpretation can go wrong

CK's “Tom is a **light** eater” has counterparts with **big** and **fast**
([light](https://tatoeba.org/en/sentences/show/2547588),
[big](https://tatoeba.org/en/sentences/show/1025200),
[fast](https://tatoeba.org/en/sentences/show/2548122),
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/), emphasis and
spacing changed). Readers judged light and big opposite here. Joint found twelve
supporting books for big, zero for fast. But the first
[book witness](https://www.gutenberg.org/ebooks/33656) reads “the light from the
big porch lantern”. The two roles are completely different.

After finding this case we [fixed a second reading procedure](book_plan.md). We
asked 52 fresh sessions to judge 1,007 book passages, two judgments per passage.
No source classification or earlier judgment was visible. The readers could see
the actual wording of U. Both called the two marked words incidental in **17**
of the 235 Joint book uses, including the lantern, and 30 controls.

- Both readers found opposite Meanings in 19 Joint book uses and two controls.
  **All four** readers agreed across book and utterance in 14 and one
  respectively. Of the 65 high-support utterance oppositions, 64 had the same
  judgment in the book.
- For 338 pairs we could hold **X M Y itself** fixed in another book without a
  qualifying U. Readers agreed on opposition in 82 cases with U and 77 without.
  They identified 75 on both sides. The extra origin was more useful for finding
  promising pairs than for changing the interpretation of the very same words in
  that order.

[Book rubric](book_rubric.md) · [Ballots](book_ballots.txt) ·
[Comparisons](results/book_readings.txt)

The distinction between possible partners led to a separate question. Even once
we have found two likely endpoints, **is the next place ready for the second
one?** [The writing experiments](writing.md) include cases where lengthening the
interval helped more than choosing another partner.
