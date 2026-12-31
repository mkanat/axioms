# Writing another way of saying it

**Keeping the ability to change the wording after the first change helped in all
30 directions.** With the full source passage and an opening from another
English edition, the writer got the next six positions exactly right at 373,453
of 2,921,445 openings (12.78%). Stopping after the first change got 330,559
(11.31%). Writing the entire ending well remains much harder.

The task gives the writer a great deal of help. It can read **one complete
account of what to say**, even when the requested wording has only just begun.
There is no list to choose from, length to match or indication of which book a
request comes from. The writer studies paired renderings of **other** passages.
Its input for a request can be as little as the complete source with no words in
the desired edition.

## A change that affects the next change

In Judges 11:32, the complete source from the American Standard data reads

> so jephthah passed over unto the children of ammon to fight against them ; and
> jehovah delivered them into his hand .

Given no opening, our writer produced

> so jephthah went over to the children of ammon to make war on them ; and the
> lord gave them into his hands .

This selected example agrees in all 24 positions with the Basic English
reference. Seven changes include `fight` → `make war`, followed by `against` →
`on`. Where did that last word come from?

- **Mass.** Identical words in earlier paired passages let us see the interval
  between them. In five training passages, `fight` occupied such an interval
  opposite `make war`. Three gave `be fighting`.
- **Meaning.** We took the pairing of whole passages as an initial association
  of similar Meaning. The smaller correspondence `fight` ↔ `make war` became a
  tentative one. Using it to divide larger intervals raised its count from five
  to seventeen. This count depends on how we divided the evidence.
- **Mobility.** After writing `make war`, start again at `against`. Which word
  went in the corresponding position in training? Require `them` next in the
  source and `make war` immediately before it on the other side. Three positions
  met these conditions. Two gave `on`, one `against`. Rely on the original
  preceding words instead, and the writer produces `make war against them`.

[Run the intervention](witness.py) or [inspect its trace](results/witness.txt).
Withhold just the inferred `fight` ↔ `make war` origin for one round. This still
gives `make war` but changes the **following** word. Either phrase can work in
English. The observation is that rediscovering positions affected the choice
between them. The [worked examples](examples.md) give the training sources and
failure cases.

## What was learned?

The writer uses the [paper's](../../../symbols.md) ordered Collections, changes
of origin and signed positions. It alternates between two operations. It reads
which different spans occupied corresponding positions. It then treats some
correspondences as further origins. At writing time a proposal specifies how
much source to consume and what words to write. The new words can participate in
the next decision. The search order, counts and thresholds are our
[particular implementation](procedure.md) of these ideas.

- **Repeated exchanges help even when copying is impossible.** In 987,431 harder
  six-position requests the target needs at least two different lexical
  spellings absent from the visible text. The six positions occur nowhere in
  training, and the passage passes a further screen for repeated wording.
  Repeated changes got 15,680 of these exactly (1.59%). One change got 4,741.
  Allowing just one observation got 16,563, at a substantial cost overall.
- **Changing origins mattered most the first time.** Using only literal anchors
  for the original alignments gave 368,400 exact sixes. Realigning on inferred
  correspondences once gave 373,328, then twice 373,453. Using both rounds in
  training alone gave 373,940. How to place the opening and how to divide
  training passages are separate questions.
- **The same supplied words can call for different answers.** Change only which
  second edition the writer studied. When the two next words are absent from the
  entire visible input and pass the overlap screen, both came out right in 1,293
  of 22,998 comparisons. They came out reversed in six. Changing the source
  instead also changed the responses. See the
  [controlled comparisons](contrasts.md) and the test of
  [one shared word with two different continuations](senses/).
- **Complete changes of wording are possible but infrequent.** Without a target
  opening, 1,603 of 134,400 entire passages matched exactly. Of these, 951
  differed from the source and 419 needed at least two new lexical spellings.
  Given six positions, 2,661 of 129,905 whole endings matched and 377 of those
  needed two or more such spellings. The corresponding one-change count was 60.
- **Agreement with one wording is a limited check of Meaning.** We also asked
  fresh AI readers to judge flow, preservation of the assertion and register in
  [masked samples](readings.md), including independently authored requests about
  today's world. The writer uses only textual positions and counts. The readers
  supplied no training data or proposals.

## Can one choice still matter much later?

With "you" rendered as "ye" earlier in a passage, the ordinary writer once
continued "if ye love me, thou shalt keep". Correcting only the later pronoun
gave "ye shalt keep". Writing again from the new position gave "ye shall keep".
The reference has "ye will keep".

- [Use the earlier change as another origin](repeat/). Find training passages
  that also made that change. On 2,941 openings just before a repeated word,
  this raised exact next words from 1,762 to 1,861. Forcing the earlier spelling
  gave 1,275.
- [Move inside the word](repeat/roles/). In an independently written instruction
  about shooting baskets, changing just the first word still affected how the
  writer continued after "while". It wrote "thou dribblest" or "ye dribble".
  Neither verb spelling occurred in the six training editions. The modern one
  was in the source. With both spellings absent from training this worked in 34
  of 53 controlled cases. Each success required both replies. The
  [demonstration](repeat/roles/README.md#try-a-request) accepts new requests.
- [Keep both neighbors identical](repeat/roles/twins/). In "before you change",
  who changes? In one case the listener, in another the dancers standing in
  front of the listener. Looking farther away in both directions got all four
  pronouns right in 25 of 72 contrasts and reversed both roles in nine. A single
  choice governed both numbers in each context. These highly constrained tasks
  still leave much room for mistakes.
- [Change only one earlier word](repeat/roles/pivot/). The same procedure now
  gets three of 72 right and three reversed. Aligning one position and reading a
  longer interval from there gets 36 right. Adding four words inside that
  interval brings this back down to three.
- [Supply two parallel actions](repeat/roles/pivot/order/). Exchanging "on" and
  "whether" between the actions leaves even the inventory of adjacent word pairs
  identical. Aligning the repeated intervals and choosing the later occurrence
  gets all 72 four-pronoun contrasts right through the insertion and 27 sets of
  complete endings. Changing one word next to the earlier occurrence takes the
  pronoun count to zero. Such opportunities were absent in a test of 516
  ordinary passages.

## Scope and further checks

Each direction studies exactly two of the
[six English renderings](../../corpus/editions/README.md) on 22,875 training
passages in 37 books. Development used 12 books. The test figures here use 17
other books, 4,480 passages in each direction. Some editions have close
relationships, notably the revision of American Standard that gave rise to World
English. We keep those results visible. Positions include punctuation and ignore
case. Different directions and successive openings often ask about the same
words. These counts describe this collection and the selected tests.

The [plan](plan.md), [procedure](procedure.md) and [reading rubric](rubric.md)
were fixed before the main test. The [results](results.md) separate the main
endpoints from descriptive extensions. For related questions see

- [checking forecasts from the training observations](checks/) and trying a
  fresh alignment after writing a word,
- [asking whether a change can be reversed](reverse/) and matching the number
  and size of changes exactly,
- [separating the books used to infer a correspondence from the books where it supplies an origin](books/).

For a single request, after preparing the corpus, run this from the repository
root. Omit the last quoted argument to start with no supplied opening.

```sh
python3 -m ai.training.editions.write.example asv bsb \
  'Now therefore, my sons, hearken unto me; for blessed are they that keep my ways.' \
  'Now therefore, my sons,' --trace
```

[Reproduce the study](reproduce.md) or start with the
[earlier restatement study](../../linked/continuation/README.md) that worked
without explicit pairs of corresponding passages.
