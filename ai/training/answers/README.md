# Answering a whole question

> Why didn't you vote?
>
> I didn't vote because I wasn't old enough.

Two observed exchanges in [Tatoeba](../corpus/tatoeba.md) were enough to
discover this order of words. Neither was about voting. Fifteen other English
rows put _vote_ and _old enough_ close together. The answer combined those
observations. Both readers accepted it. The same procedure produced “I didn't
ask because I wasn't a question.”

The useful distinction is between **putting a Collection in a position** and
**finding one that makes sense there**. Both replies are new. Both satisfy the
same positional checks. Only one explains the choice. The first study below lets
two positions change together. [A second study](dialogue.md) takes arbitrary
complete questions from books and short conversations, including questions with
none of the four recurring orders found here.

| Test                                        | Main result                                                     | Important comparison                                                                         |
| ------------------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Which country goes in the reply?            | 93 of 100 complete answers matched the reference.               | 75 with the same counts and divisor, omitting the comparison of roles.                       |
| Can the connection go through a third word? | 58 of 100 with direct evidence suppressed on both sides.        | 56 after also removing routes with three shared letters in succession.                       |
| Does the reason fit this action?            | Readers accepted 25 of 80. Thirteen were specific.              | A constant reason earned 50 acceptances and zero specific judgments.                         |
| Can the order itself generalize?            | 13 of 586 natural Tatoeba questions fit one of the four orders. | [Allowing longer shared intervals and new changes](dialogue.md) gave 187 stricter transfers. |

The studies use observations of English alone for construction. Readers,
external references, author names and article titles enter only evaluation or
subsequent checks. The rules extend [Similarity from Symbols](../../symbols.md),
especially its sections on alignment of Collections, changing the origin,
combining the matrices and reciprocal learning. The choices of units, counts,
arithmetic, cutoffs and tie breaks are ours. The paper does not prescribe this
algorithm.

## Discovering the order

[Discovery](discover.py) found 4,469 English training rows with a quoted
question followed by a quoted utterance in the same row. For each, replace one
word that occurs in both turns by X in both places. Replace one other answer
word by Y. Try every such choice. Group the results by equality of every
remaining position, folding case. Require at least two distinct X and at least
two distinct Y. Just four orders survived. The resulting X and Y are annotations
made by the program.

| Question          | Answer                         | Observed X and Y, with Tatoeba contributors                                                                                                                                                                                                                                                  |
| ----------------- | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Where is X?       | X is in Y.                     | Toronto, Canada from [sundown 12964581](https://tatoeba.org/en/sentences/show/12964581) and Berlin, Germany from [araneo 13009824](https://tatoeba.org/en/sentences/show/13009824)                                                                                                           |
| Why didn't you X? | I didn't X because I wasn't Y. | eat, hungry and sleep, sleepy from AlanF_US [3425665](https://tatoeba.org/en/sentences/show/3425665) and [3425672](https://tatoeba.org/en/sentences/show/3425672)                                                                                                                            |
| Where do you X?   | I X in Y.                      | live or work from [CK 73975](https://tatoeba.org/en/sentences/show/73975), [Amastan 8313742](https://tatoeba.org/en/sentences/show/8313742), [sundown 10965648](https://tatoeba.org/en/sentences/show/10965648) and [carlosalberto 11363357](https://tatoeba.org/en/sentences/show/11363357) |
| Who X the cakes?  | Y X them.                      | bakes or baked from [unattributed 1010194](https://tatoeba.org/en/sentences/show/1010194) and [CN 1010199](https://tatoeba.org/en/sentences/show/1010199)                                                                                                                                    |

All Tatoeba adaptations here use the
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) material of the
credited contributors. We have marked positions, replaced words, and normalized
case and spacing. The city and action replies below adapt the first and second
rows respectively. The two action examples came from one contributor, a
substantial limitation.

We chose the first two orders after inspecting training. Development used 27
actions and the 100 capitals in [the earlier study](../facts/probes.tsv). We
fixed [the plan](plan.md) before looking at the fresh prompts, labels and
results. Eight separate agents authored two panels fitting these orders. The
questions give the program no marked position, answer choices, intended answer
length, reference spelling or separate city or action list.

## Deciding what to say

1. Align a new question with the fixed beginning and end of a witnessed
   question. Let the intervening X be a Collection of any positive number of
   words. Keep it intact when building the answer.
2. Set aside all 4,469 quoted exchanges. Across the remaining Tatoeba training
   rows, find every one- to four-word Collection Y occurring between the two
   immediate neighbors of the answer position. Require alphabetic initials. This
   yields 26,940 candidates for the city order and 3,914 for the action order.
   The modal observed spelling supplies case. Each spelling competes as a whole,
   including any article.
3. For each Y record the set C(Y) of distinct pairs of tokens immediately before
   and after it in those other rows. Drop the pair used to admit the candidate.
   Include the row boundary when appropriate. For each example Y₀ compare the
   size of the intersection of C(Y) and C(Y₀) to the size of their union. Use
   the smaller fraction across the two examples as R(Y), scoring an empty union
   zero. This is the [comparison of roles](roles.py). It proposes Similarity of
   Meaning from agreement of observed positions.
4. Change the origin to X. [Count rows](links.py) with Y entirely within twelve
   positions to either side, disjoint from X. Give one vote per row even with
   multiple observations. Use Tatoeba without the exchanges for actions. For
   cities use the 7,024,915 training abstracts in
   [Structured Wikipedia](../corpus/README.md), stopping at a period, question
   mark or exclamation point. We chose the text for each task. For a sparse X
   use the longest interval inside X with five occurrences, preferring the
   rarest among equally long ones, then the earliest. If there is none, use X.
   No city was shortened. This affected 22 of the 80 actions.
5. Call that count B(X,Y). [Choose](run.py) the largest positive value of B(X,Y)
   × R(Y) / √(1 + |C(Y)|). The divisor tempers candidates with many placements.
   Break ties by more observations in the answer position, then later spelling.
   Give an abstention zero credit. Insert X and Y in the witnessed order,
   preserving the ending.

For the vote example, _old enough_ occurred with 48 distinct remaining neighbor
pairs. It shared 14 with _hungry_ and 11 with _sleepy_. It had no witness with
the entire longer ending “I wasn't old enough.” in those Tatoeba rows. The
construction can therefore succeed across a new local combination too. It also
found _a question_ in 133 rows near _ask_. Those contacts provide no way to tell
which participant could be _a question_.

## A country as the missing information

Four agents each chose cities in a region. They supplied two names in each of 50
countries, excluding national capitals and designating a more and a less
prominent city. This is a convenience sample. City names may have other
referents. The archived references give one intended reading per name in
[Africa](africa.tsv), [Asia](asia.tsv), [Europe](europe.tsv) and
[the Americas and Oceania](west.tsv), using GeoNames, City Population and
institutional sources. The [scorer](report.py) requires the complete
question-specific answer, including the city and final period. It folds case and
allows one leading _the_ on the country. “Where is” alone does not specify that
level of detail.

| Ranking on the same 100 prompts                                        | Answered | Exact | Both cities right out of 50 |
| ---------------------------------------------------------------------- | -------: | ----: | --------------------------: |
| Main rule                                                              |      100 |    93 |                          46 |
| Contact count B                                                        |      100 |    43 |                          10 |
| B with the same divisor, omitting R                                    |      100 |    75 |                          35 |
| B restricted to Y with a capital initial in some word                  |      100 |    85 |                          40 |
| Same intervening words and direction as in both original pairs         |      100 |    82 |                          39 |
| Same intervening words with direction reversed                         |      100 |    82 |                          38 |
| Use the same signed intervals with R and the divisor                   |      100 |    91 |                          44 |
| Reverse left and right when comparing roles                            |      100 |    89 |                          43 |
| Restrict the main rule to single words                                 |      100 |    81 |                          40 |
| Admit all 84,707 alphabetic-initial single words in other Tatoeba rows |      100 |    85 |                          42 |
| Use Tatoeba alone for the main rule                                    |       59 |    16 |                           2 |

The main rule got 47 of 50 more prominent and 46 of 50 other names. It gained 18
and lost zero against the comparison with the same divisor and no R. All 100
complete question word sequences were absent from both texts. Of 98 complete
replies absent even after ignoring punctuation, 91 matched. For 55 cities the
name itself was absent from Tatoeba. Of these, 51 matched. The broad single-word
check dropped **all** neighbor pairs with either immediate position in common
with the required placement, for the exemplars as well as candidates. It got 85
of the 88 one-word country references.

**Does the particular Meaning inferred from the examples matter?** Replace
Canada and Germany in the comparison of positions with other eligible single
words nearest in Tatoeba frequency with matching initial case. Leave every
candidate and every B fixed. The five pairs produced 92, 90, 92, 90 and 77
matches. The closest pair, _Italian_ and _Martha_, changed only two answers. One
was [Ajman](https://www.geonames.org/292932/ajman.html), where the correct
“Ajman is in the United Arab Emirates.” became “Ajman is in Dubai.” Much of the
gain survives poor exemplars. There is weak evidence here for needing the
specific two example countries.

We also tried [a later diagnostic](swap.py) on **the same prompts**. Keep each
candidate's occurrence counts, denominator and contacts, and give it another
candidate's R. Rotate by one in 20 different hashed orders within groups with
the same word count, same presence of a capital initial and the indicated
frequency restrictions. The counts being matched are the number of observations
in the candidate inventory and the number of distinct neighbor pairs. Bins put
zero alone, then 1, 2–3, 4–7, and so on. Singletons retain their own R.
Averaging R within a group offers a comparison without the extra variation of a
rotation.

| Matching rule                                  | Prior winners with R changed, mean | Exact, mean (range) | With group average R |
| ---------------------------------------------- | ---------------------------------: | ------------------: | -------------------: |
| Both counts equal                              |                               20.5 |        90.0 (88–92) |                   92 |
| Both in matching bins                          |                               93.8 |       81.45 (78–84) |                   84 |
| Only number of neighbor pairs in matching bins |                              99.85 |        75.6 (69–80) |                   80 |
| Only length and case                           |                                100 |       40.35 (31–54) |                   73 |

In the broad single-word search matching both bins gave 47.5 (40–54), and the
group average gave 79, versus 85 with the observed roles. Thus which
**candidate** has which placements appears to matter. Exact frequency matching
scarcely moves most original winners. Coarser matches change more of them but
leave room for frequency differences to explain part of the result. None of
these interventions isolates concepts directly.

## What the misses reveal

We inspected every literal miss and
[recounted the larger Collections](exclude.py) surrounding the selected words.

- Both [Ghanaian cities](https://www.citypopulation.de/en/ghana/cities/), Kumasi
  and Koforidua, got _the capital_. Ghana was absent from the candidate
  inventory. The broad search recovered both.
- Brno got _Prague_. Of 520 supporting abstracts, 393 also had _south-east of_
  just before _Prague_ within the window. The wrong relationship had substantial
  support. Hradec Králové got _the Czech Republic_. The
  [official equivalent of Czechia](https://mzv.gov.cz/jnp/en/foreign_relations/public_diplomacy/digital_diplomacy/using_Czechia.html)
  still misses the frozen spelling rule.
- [Chicago](https://www.geonames.org/4887398/chicago.html) got _Illinois_, a
  true answer at a different level.
  [Albuquerque](https://www.cabq.gov/guides/new-to-albuquerque-guide) got
  _Mexico_. Of 1,209 supporting abstracts, 1,201 supplied _New Mexico_ in the
  same window.
  [Wollongong](https://www.wollongong.nsw.gov.au/community/art-and-culture/history-heritage)
  got _Wales_, with _New South Wales_ in 235 of 237. A short Mass was credited
  with positions belonging to a larger Collection.

As an additional check, we removed every article with **any** of the 100 city
names as a contiguous case-folded token interval in its title. This excluded
15,243 articles and 37,915 city mentions. The procedure still got 91 right,
losing Arba Minch and Ajman. Only this check consults titles. It does not remove
indirect references, variants or other articles that state the country
explicitly.

## Passing through a third word

The [indirect experiment](indirect.py) blocks direct X–Y evidence during the
search. Consider the 906 single words with a modal capital initial in the
Tatoeba placement, 889 of which occur in Structured. A word inside the city name
cannot be its own answer.

1. Find all training abstracts with the complete X. Reject **any** containing
   any possible Y, even far away. For each other word M in the retained articles
   count articles containing it, F(M). Consider only alphabetic initials
   observed 100 to 15,000 times in the whole text. Keep the eight highest F(M)²
   / frequency(M).
2. Exclude **every** article with X, including ones rejected in step one. Count
   remaining articles H(M,Y) with Y within twelve positions of M in either
   direction, without crossing a stop.
3. Substitute the sum of F(M) × H(M,Y) / frequency(M) over M for B. Keep the
   same R and divisor. Global word frequencies still include all articles. The
   Tatoeba roles are unchanged.

Of 73 articles with
[Dire Dawa](https://www.citypopulation.de/en/ethiopia/cities/), nine remained on
the first side. One supplied _bahir_. Eighteen articles without the city put
_Ethiopia_ near _bahir_. Another route used _dessie_ with counts one and
fourteen. A much larger route through _ethiopian_ had counts seven and 466. Even
dropping all routes sharing three letters in succession between M and Y gave
“Dire Dawa is in Ethiopia.”

| Indirect comparison                                            | Exact out of 100 | Both cities right |
| -------------------------------------------------------------- | ---------------: | ----------------: |
| All routes                                                     |               58 |                23 |
| Drop every route sharing a three-letter interval               |               56 |                21 |
| Use only counts of shared three-letter intervals weighted by F |               25 |                 9 |
| Drop R                                                         |               49 |                18 |
| Change the two reference roles as before                       |               57 |                22 |

All answered 99. Keep all twelve multiword references in the denominator.
Restricting to the 55 city names absent even from Tatoeba gave 36 and 34 matches
for the first two rules. The [independent count](audit.py) verifies both sets of
votes for the winning routes and exclusion of every X article from the second
side. Intermediates can be other names, related spellings or indirect clues.
This is strong enough to recover some links without seeing them together during
the search. It cannot establish understanding of the relationship.

## Why a plausible reason is harder

Four other agents wrote 80 fresh action questions, grouped by first letter into
[A–D](ad.txt), [E–L](el.txt), [M–R](mr.txt) and [S–Z](sz.txt). Forty actions
were one word and forty were two to five words. We held the 27 development
actions out as first words. The main method constructed 80 answers absent from
Tatoeba after discarding punctuation. Fifteen question word sequences were
already present.

Sixteen fresh agent readers each received only a shuffled set of exchanges and
[one rubric](rubric.md). No reader saw two replies to the same question. Two
readers judged each distinct display. They agreed on the level for 422 of 451
and on acceptance for 428. Require **both** to approve. These readers share an
underlying model and can share errors. For example, both regarded “I didn't take
the train because I wasn't going.” as specific, a generous reading of a
potentially circular reason.

| Method                                                                | Answered | Wording intact | Accepted | Specific | Distinct Y |
| --------------------------------------------------------------------- | -------: | -------------: | -------: | -------: | ---------: |
| Main rule                                                             |       80 |             77 |       25 |       13 |         64 |
| Same divisor without R                                                |       80 |             77 |       18 |        8 |         57 |
| Replace hungry and sleepy with safe and correct                       |       80 |             77 |       26 |       13 |         62 |
| Also use one more preceding position                                  |       75 |             73 |       38 |        6 |         37 |
| Always use the most common single word in that longer position, ready |       80 |             78 |       50 |        0 |          1 |
| R alone, always thirsty                                               |       80 |             78 |        0 |        0 |          1 |
| Main Y displaced by one question                                      |       80 |             77 |       18 |        1 |         64 |
| Longer-position Y displaced by one                                    |       75 |             73 |       38 |        2 |         37 |

The longer check multiplies B and R by the count with one additional preceding
word fixed and divides by 1 + |C(Y)|. Displacement keeps X in place and rotates
only Y in a hashed order separately for one-word and longer actions. Main gained
18 acceptances and lost 11 relative to displacement. With the longer position it
gained and lost 15 each. The broader role alone gives _thirsty_ across unrelated
actions.

For “Why didn't you open the window?” the constructed answer was “I didn't open
the window because I wasn't hot.” The full action appeared in 140 rows, six near
_hot_. Outside the required placement _hot_ shared 99 and 64 pairs with the two
examples. Both readers found this specific. The same response survived changing
both examples. As with cities, a sensible completion is easier to demonstrate
than a need for a specific inferred Meaning.

[Reproduce the studies and inspect individual outputs](replay.md).
