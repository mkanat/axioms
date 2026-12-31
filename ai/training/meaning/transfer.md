# Can a candidate Meaning supply new positions?

[The four-word decisions](README.md) ask whether Mobility suggests Meaning. Here
we follow [Similarity from Symbols](../../symbols.md) in the other direction.
Can an inferred partner suggest a **new position** that the target word actually
takes in unseen text?

Take `Friday`. The training sentences had `on Friday` and `on Monday morning`,
but no `Friday morning`. From `January`, `March` and `Monday`, the Adjacent-k
and Frame-k comparisons both picked `Monday` to supply positions for `Friday`.
One of its proposals was `on Friday morning`. The test split contains exactly
that sequence.

Now take `large`. Of the alternatives `big`, `little` and `small`, both
comparisons picked `small`. This failed the evaluator's Meaning judgment. It
still supplied four frames later confirmed for `large`, including `a _ group`,
`a _ piece`, `a _ volume` and `no _ number`. The last two came only from `small`
among the three alternatives. A transfer can be right about Mobility while
reversing what a writer means.

## Protocol

Pool Brown and books training sentences. In each complete quartet, each word in
turn is the target. Rank the other three using only the training observations.
For the comparisons at equal numbers of uses, take the smallest count across all
four so every source is considered at the same $k$. Ties divide credit equally.
The alternative set comes from the probes and this limits the conclusions. The
scoring methods receive no indication of which word is the intended partner.

Each source proposes all the positions where it was observed but the target was
absent from the training observations. A proposal is confirmed if the target
occurs in that position in held-out text. Count each distinct position once per
target and line. Evaluate both signed neighboring positions and exact two-sided
frames. In a stricter check, count only proposed frames with at least one signed
neighboring position new for the target. This excludes recombinations of known
positions.

A more frequent source might simply make more proposals. Give all sources the
same number of proposals per target, the smallest available count $b$ among the
three. If a source has $n$ proposals and $h$ confirmations, averaging over every
choice of $b$ distinct proposals gives $bh/n$ expected confirmations. This is
zero for $b=0$. Add these exact fractions across targets. An unconfirmed
proposal might still be valid.

## Results

The rules were fixed before scoring the development documents and kept unchanged
for the test documents. There were 508 target cases from 127 complete lines. The
second probe list had 236 cases from 59 complete lines. Of those, 233 had at
least one new frame from each of their three sources.

Each entry below is an expected number of confirmations. The first row of
numbers gives the number of proposals used in each column. The last column uses
the second probe list on the same test documents. **Intended** uses the
evaluator's supplied Meaning answer as a diagnostic. **Any** chooses one of the
three sources uniformly. **Size** chooses the source with the most similar
occurrence count.

| Source rule    | Dev frames | Test frames | Test signed neighbors | Test frames with a new neighbor | Second list test frames |
| -------------- | ---------: | ----------: | --------------------: | ------------------------------: | ----------------------: |
| Proposals      |     25,373 |      25,373 |                21,966 |                          21,450 |                   5,689 |
| Any            |     171.93 |      132.57 |                280.50 |                           37.71 |                   19.85 |
| Most frequent  |     151.66 |      115.98 |                241.28 |                           34.15 |                   16.54 |
| Least frequent |     207.39 |      158.56 |                315.07 |                           41.65 |                   21.00 |
| Size           |     208.18 |      145.59 |                310.68 |                           40.89 |                   21.00 |
| Intended       |     222.95 |      168.51 |                323.93 |                           49.07 |                   24.38 |
| Origins-k      |     205.07 |      160.70 |                320.07 |                           44.39 |                   27.89 |
| Neighbors-k    |     239.72 |      176.17 |                342.06 |                           46.49 |                   27.02 |
| Adjacent-k     |     238.89 |      175.84 |                342.28 |                           45.35 |                   25.55 |
| Frame          |     232.90 |      170.82 |                332.13 |                           53.54 |                   23.73 |
| Frame-k        |     239.40 |      173.00 |                329.09 |                           49.49 |                   25.25 |

Adjacent-k raised average confirmation of new frames from 0.52% for Any to 0.69%
on the original test. The same comparison gives 0.35% and 0.45% on the second
list. Changes of source rule matter, but evidence is sparse. Even pooling every
proposal from all three sources could have supplied only 763 of 8,041 distinct
new test frames and 234 of 5,365 frames with a new neighbor. On the second list
the corresponding numbers were 123 of 1,911 and 39 of 1,394. These are limits of
the selected sources on this test. The target words and suggested source sets
are known in advance.

## Choosing just one new frame

After seeing the aggregate results, I added an exploratory comparison. For each
active target, propose exactly one frame from its selected source. Compare
uniform choice, the most frequently observed frame with the source, and taking
first the largest number of immediate positions independently witnessed with the
target (zero, one or two), then the largest source count. Average ties exactly.
Also try pooling counts across all three sources.

| Source rule    | Uniform frame | Source count | Sides then count | Sides then count, second list |
| -------------- | ------------: | -----------: | ---------------: | ----------------------------: |
| Test proposals |           508 |          508 |              508 |                           233 |
| Any            |          3.27 |        15.99 |            26.56 |                          6.30 |
| Adjacent-k     |          4.00 |        17.05 |            29.66 |                          8.14 |
| Frame-k        |          4.10 |        15.07 |            27.32 |                          7.47 |
| Intended       |          4.10 |        13.25 |            23.98 |                          6.74 |
| Pooled         |          2.34 |        21.43 |            33.93 |                         10.62 |

For this restricted task, pooling the three sources and checking both sides of a
proposal helped more than choosing a single source. Gains were smaller when the
frame had to include at least one new neighbor. The pooled choice then gave
10.24 of 508 expected confirmations and 1.38 of 228 on the second list.

## Would the target's own observations suffice?

As a further exploratory control, pair a left neighbor of the target with a
right neighbor of the target. Exclude pairs already jointly observed for the
target. Rank the rest by the less frequent of the two separate counts, then the
more frequent. Try requiring a witness for that pair in training, either any
symbol at all or one of the other three words. Score one tied choice in
expectation on the same targets, keeping those with at least one eligible pair
under the strictest requirement.

| Probe list and split | Targets | No witness required | Any training symbol | One of the three words |
| -------------------- | ------: | ------------------: | ------------------: | ---------------------: |
| Original development |     497 |               52.42 |               53.12 |                  56.58 |
| Original test        |     497 |               29.33 |               29.33 |                  37.00 |
| Second development   |     206 |               13.75 |               13.75 |                  21.00 |
| Second test          |     206 |                9.50 |                9.50 |                  13.50 |

Here the probe writers provided three alternatives, generally of similar
grammatical use and with at least one similar intended Meaning. The
[open transfer test](open_transfer.md) asks whether the text itself supplies
useful witnesses.

## Reproduce

After [corpus preparation](../corpus/prepare.py), run from the repository root.
The source traces show all confirmed frames requiring a new neighbor before
averaging over subsets.

```bash
python3 -m ai.training.meaning.transfer dev
python3 -m ai.training.meaning.transfer test
python3 -m ai.training.meaning.transfer dev --replication
python3 -m ai.training.meaning.transfer test --replication
python3 -m ai.training.meaning.transfer test --group kind --show friday
python3 -m ai.training.meaning.transfer test --group opposite --show large
```
