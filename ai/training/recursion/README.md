# Can we use Mobility to align again?

[Similarity from Symbols](../../symbols.md) proposes aligning sentences first by
Mass and then by observed Mobility. This tests that step recursively on single
blanks. It uses no initial relationships of Meaning.

**Aligning again helped when a blank needed a witness in a single row.** An
exact row check backed by separate observations of the two positions
outperformed even three passes of whole-row alignment on first guesses.
Agreement between the two approaches identified a smaller set of more reliable
guesses. A later comparison using just the original columns did even better at
the same coverage. Recomputing the most frequent origins can cycle forever.

## What changes on a pass?

Start with each Mass separate. Count every symbol immediately before and
immediately after each training word. For each direction keep the set of origins
tied for the highest count. Group two words if these sets agree on both sides. A
single observation can suffice. Punctuation can be an origin, but only
alphabetic Masses observed with both sides get grouped.

On the next pass count the same observations again, this time identifying
**origins** by the previous groups. Compute fresh groups for the individual
words. A pair can separate again. Predictions never enter the observations. The
most frequent positions, exact agreement of both sets and the rules below are
experimental choices.

For a small example, train on three copies each of `the dog slept` and
`the wolf slept`, two each of `dog ran home` and `wolf fled home`, and one
`ran over fence`. On pass one, `dog` and `wolf` agree on `the` and `slept`. On
pass two, `ran` and `fled` agree on that group to the left and `home` to the
right. Now `fled ___ fence` admits `over`. It has never followed `fled` in these
observations. [The test](test_run.py) checks this example.

Why use partial evidence? Suppose we required equivalent left origins to have
**identical sets of following words**, and equivalent right origins identical
sets of preceding words. Every transferred middle word would already have
occurred in both required positions separately. Substitution could still help
rank those words. It could never enlarge their intersection.

## How to fill a blank

Given `L ___ R`, every alphabetic training Mass can compete. Case is folded.
Punctuation occupies positions. Only within-sentence observations count.

- **Row** counts training occurrences of `L w R` for each proposed `w`. Break
  ties first by the number of occurrences where one origin changes to a member
  of its group and then by occurrences where both change. Each occurrence counts
  once, including repeats within one sentence. A word with only transferred
  evidence can still compete.
- **Combined** inserts a check immediately after the exact row count. If
  `+1 ∈ M(w,L)` and `−1 ∈ M(w,R)`, give `w` the sum of those two position
  counts. Otherwise give it zero for this check. These observations may come
  from different sentences. Pass zero aligns only by Mass. Its combined
  candidate set is the [direct intersection](../mobility/README.md) of the two
  columns.

Ignore candidates with no evidence. An empty list receives zero credit. For a
tie give the original word its share of the remaining places, e.g. one third if
three words tie for the last place. All results measure exact recovery, which
can penalize other coherent sentences. Sharing a group provides no guarantee
that two words have similar Meanings.

## Held-out completion

I explored the grouping, distance and evidence ordering on Brown development. I
then fixed the following comparisons before scoring the test splits. Each corpus
uses its own training text. Each count below includes every test blank in the
denominator, including 176 unseen answers on Brown and 94 on Books. **Reached**
means the original appears anywhere in the candidate list.

| Corpus        | Pass | Row reached | Row top 1 | Row top 5 | Combined reached | Combined top 1 | Combined top 5 |
| ------------- | ---: | ----------: | --------: | --------: | ---------------: | -------------: | -------------: |
| Brown (4,908) |    0 |       1,114 |    508.87 |    781.18 |            2,223 |         832.67 |       1,408.17 |
|               |    1 |       1,766 |    662.32 |  1,092.02 |            2,442 |         832.50 |       1,430.91 |
|               |    2 |       2,116 |    698.31 |  1,222.50 |            2,616 |         838.48 |       1,457.57 |
|               |    3 |       2,027 |    709.39 |  1,223.00 |            2,573 |         841.33 |       1,458.31 |
| Books (3,983) |    0 |       1,579 |    626.40 |  1,121.38 |            2,544 |         842.00 |       1,609.50 |
|               |    1 |       2,081 |    733.19 |  1,365.31 |            2,687 |         843.50 |       1,627.03 |
|               |    2 |       2,212 |    760.08 |  1,423.41 |            2,741 |         844.00 |       1,635.00 |
|               |    3 |       2,136 |    765.45 |  1,406.06 |            2,700 |         844.50 |       1,632.50 |

As a control, shuffle pass-two group assignments five times within training
frequency bands 1, 2–3, 4–7, 8–15, etc. This preserves which words are grouped,
group sizes and each group's frequency bands.

- **Row** beats every shuffle on first choice. The shuffled ranges are
  634.25–646.50 on Brown and 708.33–720.29 on Books.
- **Combined** falls within the shuffled ranges of 834.00–838.92 and
  842.83–846.00. Pass two admits 393 additional originals beyond direct
  positions on Brown and 197 on Books. They receive just 6.14 and 2.00 first
  choices when direct evidence takes priority. Transferred Mobility helped
  retrieve alternatives. It often left the choice unresolved.

### When the two origins had never enclosed an alphabetic word

For these cases, try answering only when the direct intersection and the
pass-two row comparison each have a **unique winner and both agree**. They share
training evidence. Agreement selects easier cases and makes far fewer guesses.

| Corpus | Such blanks | Unique direct, correct / tried | Agreement, correct / tried | Shuffled agreement precision |
| ------ | ----------: | -----------------------------: | -------------------------: | ---------------------------: |
| Brown  |       2,103 |            296 / 1,452 (20.4%) |          107 / 304 (35.2%) |                   30.2–33.6% |
| Books  |       1,088 |              194 / 820 (23.7%) |           83 / 170 (48.8%) |                   35.8–44.4% |

There were 88 Brown blanks and 37 Books blanks where both origins had to change
to find any aligned row in pass two. On these same blanks Row earned 11.04 and
6.53 first choices, direct positions 14.83 and 8.00. On the 61 and 18 blanks
with **any** aligned row but no direct candidate, Row earned 6.14 and 2.00.
Simply permitting either direct position earned 6.75 and 4.00. Replacing origins
can work, but these small samples give little reason to prefer it to relaxing
the direct requirements.

### Can the original columns select equally good guesses?

Agreement proposed `the` 118 times on Brown and 52 on Books. To check whether it
just favors common Masses, keep **the same number of guesses of each word** from
all the unique direct guesses above. Change only which blanks receive those
guesses. Split ties at the cutoff. This uses the proposal counts of agreement to
set quotas, without using the answers.

We first tried selecting uniformly and by the lead in position counts over the
runner-up (zero for an absent runner-up). A later review tried several other
ways to compare support in the two columns. For `L ___ R` and guess `w`, let `a`
count occurrences of `w` immediately after `L` and `b` those immediately before
`R`. Let `A` and `B` count **all** observations in the respective positions,
including punctuation and words outside the intersection. Compare the two shares
`a/A` and `b/B`. Ten witnesses in a column of twelve are different evidence from
ten in a column of thousands.

| Which attempts to keep | Brown, correct / 304 | Books, correct / 170 |
| ---------------------- | -------------------: | -------------------: |
| Uniformly              |                77.11 |                56.44 |
| Largest lead           |                89.50 |                79.00 |
| Largest sum of counts  |                81.00 |                70.09 |
| Largest `min(a,b)`     |               105.06 |                77.45 |
| Pass-two agreement     |                  107 |                   83 |
| Larger share           |               113.67 |                76.83 |
| Smaller share          |                  138 |                83.33 |
| Sum of shares          |                  124 |                   79 |
| Product of shares      |                  139 |                   90 |

For the last four rows, keep the largest values of the stated quantity. The
product selects more correct guesses than agreement on both tests. It also does
so on development, 150 versus 130 of 324 on Brown and 120 versus 102 of 252 on
Books. The advantage over selection by lead therefore gives little reason to
require agreement when deciding whether to answer.

The same calculation can change the proposed word. **Within a blank** the
denominators are constant. Comparing products of shares amounts to counting all
`a × b` pairs of witnesses, including combinations drawn from different
sentences. Those pairs reuse observations. In Combined, keep the exact row count
first and replace only the sum of the two column counts with this product.
First-choice credit changes as follows.

| Test and pass |    Sum | Product |
| ------------- | -----: | ------: |
| Brown 0       | 832.67 |  850.33 |
| Brown 2       | 838.48 |  857.48 |
| Books 0       | 842.00 |  849.00 |
| Books 2       | 844.00 |  850.50 |

Changing how we compare two observed positions helped more here than realigning
twice. The latter still added about 7 and 1.5 credits with the product. Both
checks are exploratory. We inspected test results for several rankings,
including comparisons by the weaker count and by the two shares.

### Does the comparison travel to different writing?

We fixed the two product comparisons before [transferring](transfer.py) the same
Brown training observations and groups to two other corpora. Both had been used
by other experiments. These particular comparisons were new.

- **Wiki** uses all 1,952 [shared masks](../corpus/README.md) in 59 WikiText
  test articles.
- **PG-19** uses 43,913 short paragraphs in the 59 test books left by the
  [broad passage screen](../corpus/overlap.md). Apply the Brown mask to
  paragraphs of 6–40 tokens, using the book ID and zero-based paragraph number
  within the book. Skip case-folded duplicates of Brown training rows and keep
  only the first copy of each eligible paragraph. Familiar fragments can remain.

Here is first-choice credit for **all** blanks. The product helped more than the
two realignments on both sets. Most originals newly reachable after realignment
still fell below first place. On PG-19 the product recovered 23.45 credits from
2,224 newly reachable answers.

| Corpus | Pass 0, sum | Pass 0, product | Pass 2, sum | Pass 2, product |
| ------ | ----------: | --------------: | ----------: | --------------: |
| Wiki   |      246.50 |          251.50 |      249.50 |          254.50 |
| PG-19  |    5,662.00 |        5,741.67 |    5,686.78 |        5,765.12 |

Next consider only blanks where no training row had an alphabetic word between
these two origins. There were 1,090 on Wiki and 20,481 on PG-19. Direct counts
gave a unique answer on 507 and 9,216 respectively. Again keep those answers
fixed and change which attempts to keep, matching the number of proposals of
each word.

| Corpus |  Keep | Agreement |   Lead | Smaller share | Product of shares |
| ------ | ----: | --------: | -----: | ------------: | ----------------: |
| Wiki   |   109 |        56 |     41 |         53.50 |                57 |
| PG-19  | 1,931 |       765 | 625.67 |        841.43 |            908.33 |

As a stricter check, match the number of guesses of each word **within each
document**. This can force identical choices. For example, if there is just one
direct guess of `the` and agreement kept it, both methods must keep it. Compare
the product of shares against agreement in documents with at least one
agreement. “Forced” counts attempts where the quota exhausts all choices for
that word in that document.

| Test  |      Forced | Agreement | Product of shares | Documents better / tied / worse for product |
| ----- | ----------: | --------: | ----------------: | ------------------------------------------: |
| Brown |    69 / 304 |       107 |               129 |                                 20 / 28 / 4 |
| Books |     5 / 170 |        83 |                90 |                                   2 / 0 / 0 |
| Wiki  |    48 / 109 |        56 |                54 |                                  3 / 32 / 5 |
| PG-19 | 125 / 1,931 |       765 |            876.33 |                                 32 / 18 / 8 |

On Wiki the small difference changes direction under the stricter check. On
PG-19 much of the advantage survives. These comparisons use agreement to set how
often to guess each word. A system deciding on a single new blank would still
need a rule for when to abstain.

### What a substitution actually did

These are selected traces from the Brown test file. Use the zero-based sentence
indices with `--trace`.

- **3487**. For `united ___ constitution`, Row gives `nations`, `states`, then
  `nations`. In pass two, `constitution` groups with `government`. Both have
  `the` as the most frequent origin to the left and the same group of 108 Masses
  to the right. Five occurrences of `united states government` contribute to
  eleven rows supporting the original `states`. The direct intersection excludes
  it.
- **571**. For `eat ___ hat` only pass two of Row makes a proposal. Both origins
  must change. Of 96 candidates, `his` wins with 31 observations, including
  `how his remarks`. This recovers the original without showing that the
  procedure understands the expression.
- **121**. For `down ___ runway`, both comparisons favor `the` on every nonzero
  pass. The original used `a`.

## Does the recursion settle?

I followed this up after the test runs. Recounting can cycle indefinitely. On
Books training data, the **entire assignment** at pass 24 equals the one at pass
20, with three different assignments between them. Brown has no repeat through
64 passes. Of 2,616,780 pairs of words grouped together in Brown at pass two,
just 664,966 stay together at pass three.

A two-pass cycle needs only four kinds of rows. Take three copies each of
`x a .` and `x b .`, and two each of `a a .` and `b a .`. Both `a` and `b` have
`x` as the most frequent predecessor and the period as the most frequent
successor. They group together. Now the joint group precedes `a` four times,
beating `x` with three. Only `x` precedes `b`. The group splits and the original
situation returns.

One way to guarantee termination is to **fix the initial sets of origins**.
Choose either all observed origins or only the most frequent on each side. On
each pass replace their identities by the previous groups and compare the
resulting sets. There is no recount. Equal sets stay equal when their members
are grouped further. Starting from singletons, induction gives only mergers, so
a finite vocabulary must stabilize. In both corpora, using all origins
stabilized at pass one and fixing the most frequent stabilized at pass four.

How much does each choice allow? Count distinct `L w R` triples with an
alphabetic middle. For each pair of origin groups multiply their sizes by the
number of distinct observed middle words between them. Sum over pairs. This
counts all substitutions the rule permits, including the originals.

| Rule                        |          Brown |         Books |
| --------------------------- | -------------: | ------------: |
| Observed                    |        588,058 |       529,712 |
| Fixed all, stable           |        934,770 |       657,869 |
| Most frequent, pass one     |  1,731,412,196 |   932,758,595 |
| Recount, pass two           | 10,491,541,339 | 1,771,085,676 |
| Fixed most frequent, stable |  3,342,389,986 | 1,492,272,542 |

The stable rule still admits billions of combinations. On the development
splits, Row with fixed most frequent origins earned 711.87 / 5,020 on Brown and
1,042.74 / 5,561 on Books. Recounting twice earned 730.90 and 1,038.99
respectively. Stability alone gives no clear advantage in exact recovery. Treat
the new positions as hypotheses and retain their witnesses separately from
observations.

## Reproduce

Use the [shared corpus preparation](../README.md) and run from the repository
root. The trace prints tied winners (up to eight), their scores, and example
training rows. For grouped origins it also shows the most frequent groups on
each side as (first member in training, number of members). The stability audit
uses training alone unless given `--dev`.

```sh
python3 -m unittest ai.training.recursion.test_run
python3 -m ai.training.recursion.run brown dev
python3 -m ai.training.recursion.run brown test
python3 -m ai.training.recursion.run books dev
python3 -m ai.training.recursion.run books test
python3 -m ai.training.recursion.transfer
python3 -m ai.training.recursion.run brown test --trace 3487
python3 -m ai.training.recursion.stability brown --dev
python3 -m ai.training.recursion.stability books --dev
```
