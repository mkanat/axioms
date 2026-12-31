# Reading plan for new names

These are the [initial questions](plan.md) about making an introductory
statement. This page fixes the writing choices after development on real
articles, before generating or reading any responses for the invented names. No
test articles enter this panel. Treat it separately from exact reproduction of a
source paragraph.

## Questions

Use all 76 titles in the two independent sets of
[paired descriptions](prompts/authored.tsv) and
[contrasts](prompts/contrasts.tsv). Each title gives two requests. The two sets
contain 40 and 36 titles respectively. All names are supplied as complete
openings. The same writers receive the same evidence. No title or explanation is
looked up. Use all 152 requests, including any failure to respond.

## Selection on development

Compare [the five training selections](methods.md) with two supplied tokens. The
table gives the count of exact introductory statements at the start of the
paragraph followed by the count of exact first six positions. The first group
has 63,830 openings, the second 17,671 where the opening equals the title.
Fixed-six counts require six available author positions. Each method in this
table uses the head spelling if observed twice, then its initial letters, then
the description ending alone (`both`).

| Selection             | Initial | Six | Initial with title | Six with title |
| --------------------- | ------: | --: | -----------------: | -------------: |
| Closed                |     205 | 530 |                170 |            395 |
| Broader               |     238 | 546 |                193 |            409 |
| Supplied name width   |     261 | 595 |                214 |            446 |
| Modal connector width |     240 | 547 |                196 |            414 |
| Both widths           |     263 | 596 |                217 |            455 |

Use **both widths**, which won these four comparisons, for all statement
methods. The extra step back to earlier positions in the connector (`return`)
gave matching initial counts of 263 and 217, six-position counts of 596 and 454,
and one more fully recovered paragraph in each group. Use the simpler `both` in
this panel. The most frequent connector had only 116 exact initial statements
among the supplied openings equal to the title. An incorrect author match can
still be an acceptable statement.

## Five proposals per request

1. Use the most common connector and closing Mass at the supplied name width.
2. Use the observed ending of the description to choose these positions.
3. Use the same ending plus head and initial-letter evidence (`both`).
4. Use the prose election on both rows without moving words (`aligned`).
5. Exchange the interval that differs between the descriptions before electing
   the prose continuation (`reciprocal`).

The first three always put the name before the whole description and supply the
intervening and closing positions. They can fail through unsuitable wording, an
incorrect connector or an unsuitable supplied description. For the last two,
follow the elected article to its End, the first occurrence of the modal closing
Mass from the closed search, or 36 positions, whichever comes first. This can
cut off a passage in an unintended place, including at an abbreviation. Keep the
clipping and the name, even if it looks wrong. Record the supporting training
ordinal in a separate assignment file. For the first three proposals this is the
first observation of the winning connector and final Mass.

## Blind readings

[Prepare](panel.py) one card per distinct display consisting of the name,
description and proposed sentence, even when several methods make that proposal.
Intermix twelve [control cards](controls.tsv) with their own anticipated
judgments withheld. Put one copy of each card into each of two groups of ten
readers. In each group assign the cards for one name to different readers,
balancing packet sizes and using SHA-256 order to break ties. Randomize display
order separately in each packet by sorting on the digest of the reader number
and display code. Agents start with independent context, see the
[same rubric](rubric.md) and one packet, and return grades in packet order. They
have no method name, original request code, evidence about the source article or
other readers' judgments. Any patterns visible from the proposals themselves
remain visible. Do not remove readers on the basis of judgments.

[Check](readings.py) all IDs, response counts, allowed grade values and packet
digests. Keep the grades in order with the digests. Before reporting a
comparison, regenerate the assignments and require agreement. A transcription
error calls for a correction to the affected reading, without revealing method
identities.

A primary success requires **both** readers to accept the sentence, recover the
entire intended assertion and find no unsupported or conflicting detail. Count
an abstention as a failure. Report each component, disagreement, counts for each
reader group and counts accepted by either reader. Count paired gains and
losses, and the number of titles with _different_ jointly successful responses
to both prompts. The last count is especially important for interpretation. A
system that repeats the supplied descriptions will often succeed on the
distinction itself by construction. The reader results measure how well such
information survives in the final sentence.

Do not interpret agent agreement as independent human validation or as
certification of facts outside the prompts. Report the control results alongside
it. A conflict code takes priority if the same card also contains unsupported
extras.

## Reproduction

From the repository root, after preparing the
[paired training tables](../write/) and `seams`, run

```sh
x=ai/training/descriptions/expand
d=ai.training.descriptions.expand
sha256sum -c "$x/design.sha256"
sha256sum -c "$x/panel.sha256"
python3 -m "$d.panel" width_modal both
python3 -m "$d.readings" score width_modal both
```

The [reading archive](readings.tsv) keeps packet digests and ordered grades.
Packets and assignments remain in `tmp/symbols/descriptions/expand/invented/`.
To conduct the original reading, one agent filled each corresponding file under
`responses/`. The `collect` command created the archive once. The `score`
command checks it and writes `quality.tsv`, `titles.tsv`, `paired.tsv` and
`checks.tsv`. Only the last table contains the anticipated judgments of the
control questions.
