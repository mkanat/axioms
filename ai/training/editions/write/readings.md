# When a different answer still works

We asked fresh AI sessions to read the entire proposal against the given source.
Each reader considered three [separate questions](rubric.md) about English flow,
preservation of the assertion and compatibility with the requested register. We
required **both** readers of a display to say yes. An authentic reference was
one of the masked alternatives.

In the main sample, more changes helped the register while hurting flow and
preservation of the assertion. Exact wording alone missed some successes. It
also missed the danger of a fluent change to what was said.

## The books

These are 96 clear passages from the asv to bsb comparison, selected in fixed
digest order, and 96 different clear passages in which Strong actually
introduced at least two new lexical Masses and differed from Limited. Both
source and target have at least twelve positions and differ from one another.
Six positions of the target were supplied. We asked for present-day English.

| Sample           | Writer         | Flow | Same assertion | Both | Register | All three | All three with two new words | Exact |
| ---------------- | -------------- | ---: | -------------: | ---: | -------: | --------: | ---------------------------: | ----: |
| First 96         | Align and copy |   57 |             58 |   48 |       25 |         9 |                            0 |     0 |
|                  | Limited        |   57 |             57 |   46 |       37 |        14 |                            0 |     2 |
|                  | Strong         |   45 |             47 |   34 |       60 |        19 |                            5 |     2 |
|                  | Reference      |   94 |             63 |   63 |       96 |        63 |                           54 |    96 |
| Selected changes | Align and copy |   55 |             61 |   46 |        4 |         2 |                            0 |     0 |
|                  | Limited        |   54 |             54 |   43 |       10 |         4 |                            0 |     0 |
|                  | Strong         |   30 |             35 |   20 |       52 |        14 |                           14 |     1 |
|                  | Reference      |   96 |             73 |   73 |       96 |        73 |                           73 |    96 |

For all three criteria in the first sample, Strong gained six over Limited and
lost one. For flow and meaning together it gained none and lost twelve. On the
selected changes the corresponding gains and losses were 12 and 2 for all three,
1 and 24 for flow and meaning together. Selection on the writer's proposals
changes the difficulty. These samples do not estimate the frequency of success
across other directions.

Only 63 references in the first sample passed all three criteria. Legitimate
changes of interpretation, differences between individual numbered passages and
reader error can all matter. In a [further check](results/paired_readings.txt)
confined to those 63 cases, Strong passed all three on 15 to Limited's 11. On
flow and meaning it passed 26 to Limited's 36.

Examples selected after grading show why the scores can diverge.

- In John 10:8 the given beginning was `all who came before me were`. Strong
  wrote `thieves and robbers . but the sheep did not listen to them .` Both
  readers accepted this. A comma instead of the first period would have matched
  the reference. The source ended `the sheep did not hear them .`
- In Job 6:14, the source asks for kindness from a friend even to someone who
  forsakes the fear of the Almighty. Given `a despairing man should have the`,
  all three writers continued `fear of the almighty .`. Both readers accepted
  flow and register and rejected preservation of the assertion.
- There are generous judgments. The accepted response for Judges 11:2 opens a
  quotation with a single mark but leaves it unclosed. The accepted Job 3:7
  joins two independent clauses with a comma.

## Contemporary statements

Four independent AI authors each supplied 24 pairs of comparable statements in
earlier and present-day English. They had no access to the experimental outputs
or methods. We used all 96 in each direction with no target words and again
after six target positions. The subject matter includes reporting speech, modern
appliances and travel. The 384 requests reuse the same 96 situations. The
writers still have only their original paired English books as training
evidence.

In the table each cell is a count out of 96. The three numbers in each method
column give **flow and meaning together / all three / all three with two
distinct new words**. New spellings must be absent from the whole source and any
supplied beginning.

| Desired English | Given | Align       | Limited     | Strong       | Authored reference |
| --------------- | ----: | ----------- | ----------- | ------------ | ------------------ |
| Current         |     0 | 96 / 9 / 0  | 66 / 15 / 4 | 45 / 19 / 9  | 96 / 96 / 96       |
| Current         |     6 | 25 / 10 / 0 | 18 / 10 / 0 | 11 / 10 / 1  | 96 / 96 / 88       |
| Earlier         |     0 | 96 / 43 / 0 | 66 / 33 / 5 | 34 / 19 / 12 | 96 / 96 / 96       |
| Earlier         |     6 | 30 / 17 / 0 | 18 / 12 / 1 | 13 / 10 / 2  | 96 / 96 / 88       |

With no supplied opening the Align control copies the entire source. Current
English can sound neutral enough for an earlier register. That makes some
requests particularly easy for this control. Giving the opening creates a new
join. The writer can miss where the wording should resume, even when the same
source could be rewritten successfully from the beginning.

In [elm12](probes/elm.tsv), no supplied target yielded an accepted rendering.

> Source — for want of ink i printed but one copy of the plan , which now lieth
> upon thy desk .
>
> Writer — for lack of ink i printed but one copy of the plan , which now lies
> on your desk .

Start the same request with `i only had enough ink to`. The writer adds
`printed but one copy of the plan , which now lies on your desk .`. Both readers
still credit the assertion and register, but `to printed` breaks the sentence.

The reverse can happen too. In elm21 the writer attempted
`have you still returned the drill` from `hast thou yet returned the drill`.
With the supplied beginning `have you returned the drill we`, it completed
`borrowed on tuesday , or does it still lie in the boot of your car ?`. Both
readers accepted the latter and rejected the former.

A fluent sentence can also invent a fact. In elm15 the source was

> the driver bade us keep our tickets till we had crossed the river , for the
> inspector might ask to see them .

Given `the driver told us to keep`, the writer continued

> our tickets until we had crossed the nile , for the inspector might ask to see
> them .

Both readers accepted the flow and register and rejected preservation of the
assertion. Limited retained `river` and passed all three. Of nine eligible
positions with `river` in the source, a comma immediately after and `the`
immediately before in the proposed wording, three gave `nile`. The earliest was
Genesis 41:3. It was possible to
[recover the source from this very change](reverse/results/probes.txt). The
reverse vote chose `river` for `nile` in 15 of 26 eligible positions. The
additional location has no support in the request itself.

Across these probes, from Start, Strong got 2 of 192 initial sixes exact and
zero whole passages. After six given positions, it got nine next sixes and
[one whole ending](examples.md#a-repeated-local-exchange-outside-the-books). The
paired single-word control got eight and two. See the
[exact counts](results/probes.tsv) and [reading counts](results/reading.tsv).

## How the readings were collected

[Assignments](reading.py) covered 576 requests. Identical rendered responses to
a request shared one display, leaving 1,980 distinct displays. Each went to two
separate sessions. No packet included two renderings of the same verse or
authored situation, even across tasks and directions. We used 166 fresh sessions
in total. Each saw only a masked packet of at most 24 displays, the rubric and
instructions. Two pilot sessions had agreed on 24 development displays.

The [recorded votes](ballots.tsv) contain the masked display ID and the three
bits in rubric order. Of 1,980 displays, the sessions agreed on all three bits
in 1,810. They differed on flow in 40, meaning in 44 and register in 89. These
are display counts. The per-method table counts a shared judgment once for each
method proposing that text.

All readers belong to the same model family. They can share errors or recognize
passages. No reader was told which text was the original target or which
procedure supplied an answer. Agreement here measures judgments under a stated
rubric, with no human assessment or external check of truth.
