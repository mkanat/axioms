# Can we construct an ending that carries a clue from the beginning?

A continuation can be absent from training simply because one word has changed.
[The first trial](README.md#would-we-want-to-read-the-result) showed how often
that happens. Here the writer must build an ending from two overlapping
Collections. Even the **longest** contiguous match anywhere in training may
cover at most three quarters of the ending.

## A change in one Collection

Two of the [fresh prompts](starts.tsv) differ near the beginning. The `repeated`
rule gave the following results on PG-19.

| Prefix                                                                | Words supplied                          |
| --------------------------------------------------------------------- | --------------------------------------- |
| Mira followed the **muddy footprints** until they disappeared beneath | the water with a thin layer of mud .    |
| Mira followed the **little bubbles** until they disappeared beneath   | the water with a line of hissing foam . |

In both cases the same training paragraph, row 4,828,210, continues
`disappeared beneath` with `the water with a resounding splash`. Keep
`the water with a`. A second change of origin, to a distinctive Mass in the
prompt, supplies the final Collection. Align these two observations on **with
a**.

| Origin for the second observation | Training row | Last six words              |
| --------------------------------- | -----------: | --------------------------- |
| muddy                             |   15,294,753 | with a thin layer of mud    |
| bubbles                           |   30,444,396 | with a line of hissing foam |

Both first readers accepted these completed sentences. Both endings have six
consecutive words in training. Under a different rule the two prompts produced
the identical ending “the warming influence of old norman rusticity.” A good
example leaves open whether early origins usually help.

## Constructing the overlap

These are operational choices for the paper's alignment of Collections. Use the
case-folded PG-19 [index](README.md#try-it) throughout. Work within the original
paragraph on each side.

1. Align the last one, two and three Masses of the prompt separately. At each
   width take up to 4,096 evenly spaced positions as in the earlier trial. Count
   each position once, at the widest match sampled for that position. Collect
   following intervals of 3–6 alphabetic words. Count how many positions yield
   each interval. For every possible shared ending keep the six best openings
   ordered by aligned prompt positions, width, count and earliest position.
2. Select up to four distinct known alphabetic prompt Masses in increasing order
   of occurrence count. Take the same spread of up to 4,096 positions per
   origin. Look ahead for the first terminal mark within 31 positions. When it
   is a period, keep 3–6 alphabetic words immediately before it, entirely after
   the origin. For identical closings prefer the nearest period and then
   earliest position.
3. Superimpose the end of the first interval and start of the second. Require
   one or more shared words and at least two words contributed exclusively by
   each side. Keep 6–8 distinct words. Do not immediately repeat the final
   prompt word or use any of the four distinctive origins. Append a period. Test
   the three-quarters constraint on the words alone, excluding prompt and
   period, against the entire training index.
4. For the `row` comparison, allow an unchanged continuation of 6–8 distinct
   alphabetic words followed by a period. Select by aligned positions, width and
   earliest position. It has no novelty requirement.

Let $w$ be the width of the suffix match, $k$ the overlap length, $a$ the number
of matching prompt positions, and $c$ the count of the opening interval. To test
whether a closing word usually occurs near a prompt origin, count the distinct
sampled paragraphs containing it within 24 positions on either side of that
origin. Examine the first sampled occurrence in each paragraph. For $n$ such
paragraphs among $N$ sampled, add $(n-1)/(N(1+f_{word}/f_{origin}))$ if $n$ is
at least two. The frequencies $f$ count all training occurrences. This discounts
a word that occurs everywhere. Sum over origins, ignore words in the prompt or
origin set, and use the largest sum among the words added by the second interval
as $b$.

Compare the following choices lexicographically, largest first. Resolve
remaining ties by the nearest closing period, then earliest left and right
observations.

- `aligned` uses $(a+k,\min(w,k),w,k,c)$.
- `repeated` uses $(\min(w,k,2),c,a,k,b)$.
- `displaced` keeps the prompt and opening evidence, but takes closing origins
  from the prompt eleven places ahead, wrapping within each group of thirty.
  Apply `repeated` with those origins.

## First reading

Development used earlier prose and explanation prompts. Freeze the rules before
evaluating 30 new story starts and 30 explanation starts. All rules returned a
continuation every time. Two new readers received the deduplicated complete
sentences in hash order without method, rule, source paragraphs or keys. They
agreed on 231 of 239 grades. Use the lower [grade](exchange.tsv). "Formed"
includes syntactically complete but implausible results. "Coherent" requires
both readers to accept the whole sentence. These are agent judgments with shared
biases.

| Rule      | Stories formed /30 | Coherent | Of these, near copy | Explanations formed /30 | Coherent |
| --------- | -----------------: | -------: | ------------------: | ----------------------: | -------: |
| row       |                 26 |       19 |                  19 |                      23 |        3 |
| aligned   |                 26 |       10 |                   1 |                      18 |        0 |
| repeated  |                 20 |        9 |                   2 |                      20 |        0 |
| displaced |                 20 |       10 |                   3 |                      19 |        0 |

A near copy is any same-length training interval differing at most by one word
substitution. The [audit](audit.py) checks all such intervals by looking for the
first and final triples. At least one disjoint triple must survive a single
substitution. This does not screen insertions, deletions or more complex reuse.
It also verifies the opening, overlap and closing against the recorded training
positions.

Early origins did **not** beat displaced ones in coherence. The successful Mira
pair warranted a different question. Even when readers reject the whole
sentence, can they still tell which earlier Mass led to which ending?

## Change exactly one word

An independent writer provided [50 more pairs](pairs.tsv) with a single changed
word and the same last four or more positions. Half are stories and half
explanations. In addition to `repeated`, try `early`, which takes up to two
distinctive origins **before** the final four and moves $b$ ahead of the opening
count, giving $(\min(w,k,2),b,c,a,k)$. This changes both origin selection and
priority. The control for this new combination uses the same scoring with
origins eleven pairs ahead in the same group of 25. The order within each
displaced pair is independently flipped by a fixed hash. All three rules retain
the original prompt's left evidence and blocked words.

For each distinct set of two prompts and two endings independently shuffle
prompts and endings. Two [blind readers](assign.tsv) chose straight (`S`),
crossed (`X`) or insufficient evidence (`?`) for a better topical match. Require
agreement. Identical endings are counted separately. A different
[pair of readers](single.tsv) judged individual unlabelled sentences from the
two undisplaced rules. Agreement was 103/109 on the matching task and 191/196 on
the individual grades.

| Rule      | Matched /50 | Reversed | Uncertain | Same | Formed /100 | Coherent /100 | Matched and both coherent /50 |
| --------- | ----------: | -------: | --------: | ---: | ----------: | ------------: | ----------------------------: |
| repeated  |          15 |        3 |         6 |   26 |          64 |             9 |                             0 |
| early     |          33 |        5 |         6 |    6 |          74 |             9 |                             1 |
| displaced |          11 |       13 |        17 |    9 |           — |             — |                             — |

With `early` the readers matched 16 story pairs and 17 explanation pairs. **None
of the fifty explanation sentences** from this rule passed both readers. For
instance, they correctly assigned the ending with “linen thread” to `needle` in
the pair with `pencil`. The completed claim said that one end of a needle often
has “a small pinch of nutmeg and a little linen thread.” One topical word was
enough to give away the pairing.

The one matched pair with two accepted sentences gives a sense of the threshold.
After “On our way home the bus pulled up to the” the writer added “bridge while
i was too frightened to go.” Changing `bus` to `boat` gave “other end of the
shore in safety.” These judgments allow awkward phrasing. The ability to carry a
clue is much stronger than the evidence for good writing.

### Two openings with errors

Two of the one-word changes left the wrong article in the opening, `a oven` and
`A owl` on lines 40 and 47 of [pairs.tsv](pairs.tsv). That can cost a writer
credit for a sentence it cannot repair. We kept every original trial above. As a
check we dropped both pairs from scoring, keeping the original outputs,
displaced origins and reader decisions.

| Rule      | Matched /48 | Reversed | Uncertain | Same | Formed /96 | Coherent /96 | Matched and both coherent /48 |
| --------- | ----------: | -------: | --------: | ---: | ---------: | -----------: | ----------------------------: |
| repeated  |          15 |        3 |         5 |   25 |         63 |            9 |                             0 |
| early     |          31 |        5 |         6 |    6 |         73 |            9 |                             1 |
| displaced |          11 |       13 |        15 |    9 |          — |            — |                             — |

To check the difference after running [contrast.py](contrast.py), look up
zero-based pair numbers 39 and 46 in `tmp/symbols/completion/contrast/key.tsv`.
Compare column four's ID with [assign.tsv](assign.tsv) and column five's
expected assignment. Both removed pairs matched under `early`, both were
uncertain under `displaced`, and `repeated` had one uncertain and one identical
pair. The last two columns give the [individual grade IDs](single.tsv). Each
graded rule lost one formed sentence and no coherent ones.

## Reproduce

Run from the repository root after building the PG-19 position index.

```sh
python3 -m ai.training.completion.exchange --prompt 'Mira followed the muddy footprints until they disappeared beneath'
python3 -m ai.training.completion.exchange
python3 -m ai.training.completion.audit
python3 -m ai.training.completion.contrast
python3 -m ai.training.completion.contrast --report
```

The writer and the paired test save separate display and key files under
`tmp/symbols/completion/exchange/` and `tmp/symbols/completion/contrast/`.
Display IDs refer to exact strings. Both keys reproduced byte for byte on rerun.
