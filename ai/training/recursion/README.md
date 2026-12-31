# Can we use Mobility to align again?

[Similarity from Symbols](../../symbols.md) proposes aligning sentences first by
Mass and then by observed Mobility. This tests that step recursively on single
blanks. It uses no initial relationships of Meaning.

**Aligning again helped when a blank needed a witness in a single row.** An
exact row check backed by separate observations of the two positions
outperformed even three passes of whole-row alignment on first guesses.
Agreement between the two approaches identified a smaller set of more reliable
guesses. Recomputing the most frequent origins can cycle forever.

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
  ties first by the number of rows where exactly one origin changes to a member
  of its group and then by rows where both change. Each row counts once. A word
  with only transferred evidence can still compete.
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

The guesses concentrate on common Masses. In an exploratory check after scoring,
I matched the number of times each word was proposed. For example, agreement
proposed `the` 118 times on Brown and 52 on Books. Among unique direct guesses
of each word, keep that many either uniformly or by the largest lead in position
counts over the runner-up (zero for an absent runner-up). Split ties at the
cutoff. Uniform selection would recover 77.11 and 56.44 originals in
expectation. Selecting by lead earned 89.50 and 79.00. Agreement recovered 107
and 83. Its advantage at this coverage was smaller on Books.

There were 88 Brown blanks and 37 Books blanks where both origins had to change
to find any aligned row in pass two. On these same blanks Row earned 11.04 and
6.53 first choices, direct positions 14.83 and 8.00. On the 61 and 18 blanks
with **any** aligned row but no direct candidate, Row earned 6.14 and 2.00.
Simply permitting either direct position earned 6.75 and 4.00. Replacing origins
can work, but these small samples give little reason to prefer it to relaxing
the direct requirements.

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
python3 -m ai.training.recursion.run books test
python3 -m ai.training.recursion.run brown test --trace 3487
python3 -m ai.training.recursion.stability brown --dev
python3 -m ai.training.recursion.stability books --dev
```
