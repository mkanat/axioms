# Watching the positions change

These are examples chosen after examining the responses. See
[the full counts](results.md) for how often such cases occur. The edition keys
identify sources of tokenized research data. All proposals are the writer's own
output. Case is folded, and each punctuation token occupies one position.

## Dividing a pair can alter a later word

Take the
[Judges 11:32 example](README.md#a-change-that-affects-the-next-change). Start
in the asv material with
`so jephthah passed over unto the children of ammon to fight against them`. Ask
for a full rendering from the asv to bbe observations. No target text was
supplied. We can read all seven changes in the [record](results/witness.txt).

| Source → written   | Starting offsets in each, from zero | Supporting / eligible sites | Matching columns | First supporting training verse |
| ------------------ | ----------------------------------- | --------------------------: | ---------------: | ------------------------------- |
| passed → went      | 2, 2                                |                     29 / 47 |                1 | Genesis 12:6                    |
| unto → to          | 4, 4                                |                       4 / 4 |                3 | 1 Samuel 14:6                   |
| fight → make war   | 10, 10                              |                       6 / 6 |                3 | Numbers 22:11                   |
| against → on       | 11, 12                              |                       2 / 3 |                4 | Numbers 22:11                   |
| jehovah → the lord | 15, 16                              |                   345 / 368 |                2 | Genesis 2:7                     |
| delivered → gave   | 16, 18                              |                       2 / 4 |                2 | 1 Samuel 26:23                  |
| hand → hands       | 20, 22                              |                       3 / 4 |                5 | 1 Samuel 23:14                  |

Support for an alignment counts different training verses. Support for a
proposal counts observed positions. A vote can favor an unchanged source word,
and a winner can have less than half the votes.

The third change requires `fight` at zero and `against` at +1 on the source side
and `to` at −1 on the side being written. Write two tokens and consume one. The
next decision has the following four columns in common with these training
positions.

| Training verse | Source 0 | Written −1 | Source +1 | Written −2 | What stood at written 0 |
| -------------- | -------- | ---------- | --------- | ---------- | ----------------------- |
| Numbers 22:11  | against  | war        | them      | make       | on                      |
| 1 Kings 20:25  | against  | war        | them      | make       | on                      |
| 2 Kings 3:21   | against  | war        | them      | make       | against                 |

The first two sites became available only after realignment. Before then the
evidence included larger units. For instance Numbers 22:11 already had
`fight against` opposite `make war on`. We have recovered a familiar phrase. The
contribution of the new boundary was to expose the difference within it.

### Withhold one inferred origin

Start over with the same training rows. Count the passages giving the shorter
correspondence on each pass. As a control, suppress only `fight` ↔ `make war` as
an origin in one pass. Every other correspondence, including any later
reappearance of this one, remains available.

| Passes using this origin | After dividing on literal matches only | After pass 1 | After pass 2 | Writer's four words   |
| ------------------------ | -------------------------------------: | -----------: | -----------: | --------------------- |
| Both                     |                                      5 |           17 |           17 | make war on them      |
| Withhold on 1            |                                      5 |            5 |            5 | make war against them |
| Withhold on 2            |                                      5 |           17 |            5 | make war against them |

The competing `fight` ↔ `be fighting` has counts 3, 6 and 6. Withholding the
first origin on pass 1 allows that competitor to become the inferred partner on
pass 2. Thus the jump to seventeen counts partly reflects the decision to start
dividing on these very words. Reappearance in the same training passages gives
dependent evidence.

In this example, retaining the old source words as backward columns after the
first decision also gives `make war against them`. Both outputs convey the
intended assertion. Letting one observation suffice produces
`the lord had given them into his hands`. The paired one-word substitutions
leave `fight against them` and produce `and lord given them into his hand`.

[Reproduce the intervention](witness.py) with

```sh
python3 -m ai.training.editions.write.witness
```

This exploratory check uses the [independent reconstruction](checks/) to
recompute the votes and requires the ordinary run to match the entire original
decision record. The script uses a known test example selected for explanation.

## A useful opening can solve part of the order problem

Joshua 14:7 from dby begins

> forty years old was i when moses the servant of jehovah sent me from
> kadesh-barnea to search out the land

With a six-position web opening, `i was forty years old when`, the writer got
all 29 remaining positions and End right.

> moses the servant of the lord sent me from kadesh barnea to spy out the land .
> i brought him word again as it was in my heart .

It changed a name, split a hyphenation, substituted `spy` for `search`, replaced
a mark and reduced `and i` to `i`. The actual inversion came entirely from the
supplied opening. Without it the writer begins `forty years old was i when` and
gives the same remaining 29 positions. The procedure can reorder material inside
an observed exchange. It advances monotonically across exchanges.

## A misplaced opening can lose the subject

At the first test row, Joshua 1:1, the asv source begins
`now it came to pass after the death of moses the servant of jehovah`. The bsb
opening is `now after the death of his`. The intended continuation begins
`servant moses , the lord spoke to joshua`. The writer instead appends

> the servant of the lord that the lord spoke to joshua son of nun , moses '
> minister , saying ,

This gives `his the servant` and loses the first mention of Moses. The correct
later wording `the lord spoke to joshua` does little to repair that join. A
match with the correct surface words near an origin can misplace the actual
participants.

## A repeated local exchange outside the books

One [independently authored instruction](probes/fir.tsv), fir23, supplies

> If you don't have a paper ticket, show the conductor the code on your phone
> instead.

Using bsb to asv training and the opening `if thou hast no paper ticket`, the
writer continued

> , show the conductor the code upon thy phone instead .

Here the word `on` alone gave `upon` in 704 of 1,982 eligible observations.
After `upon`, `your` gave `thy` in 34 of 55. None of the six training editions
contained the tokens `ticket`, `conductor`, `code` or `phone`. The writer had
them in the supplied source. A paired word substitution control also matched the
authored reference.

In reverse, `upon` became `on` in 704 of 1,267 observations, then `thy` became
`your` in 43 of 45. But `instead` became `in place` in 11 of 16. The result ends
`show the conductor the code on your phone in place .` The paired word control
kept `instead` and matched the author's rendering. Across all 192 requests with
six positions given, this ticket example was Strong's only exact full ending.

A harder [dialogue](probes/ash.tsv), ash01, starts in one version with
`“ can you tell me which of your kids swallowed the battery ? ”` and ends with
`the paramedic asked me .` The other starts `the paramedic said unto me ,`.
Given that opening, the writer immediately returned End. The reporting clause
has moved across an entire question, defeating the left to right progression.
See the [masked readings](readings.md).

## Further traces

The [command on the main page](README.md) uses Proverbs 8:32 from development.
The request starts `now therefore , my sons ,` and the writer finishes
`listen to me , for blessed are those who keep my ways .`. The votes include
`hearken` → `listen` (3/5), then `unto` → `to` (2/2), and `they` → `those` (2/2)
followed by `that` → `who` (2/2). See the
[independent examples](checks/examples.md) for a second pass that finds a word
and another that loses it.
