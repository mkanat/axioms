# Fresh English before the writer sees it

[Similarity from Symbols](../../../symbols.md) distinguishes the Mass on the
page, the positions it can occupy and what it means. A useful test of the
distinction changes just one of these while keeping others as constant as we
can. Another gives the writer ordinary text without engineering a target. These
questions apply to a whole earlier account as well as a word or Collection in a
paragraph.

This plan, the material checks, all scoring code and the
[blind reading instructions](protocol/reading.md) precede opening any of the
writer's replies in this directory. Use the
[combined study](../combined/plan.md)'s final choice from development elsewhere.
This suite has no tuning set. Keep the two batches of minimal pairs separate.
The [recognition plan](protocol/recognition.md) covers the later diagnostic with
options supplied. A [second conditional test](protocol/locations.md) supplies
the locations of three names in the earlier text.

## Independent texts

Each file of 12 lines comes from a fresh agent, working without examples or
predictions. The data are artificial English passages. They give controlled
contrasts outside the corpus, with the risk of regularities specific to these
authors. They do not sample everyday requests in any known proportion. Use the
separate held-out prose studies for natural frequencies.

| Material                            | Authors | Units |                             Openings |
| ----------------------------------- | ------: | ----: | -----------------------------------: |
| [Connected texts](material/natural) |       8 |    96 | 96 principal, 288 changes of history |
| The same texts at every cut         |         |    96 |                                6,389 |
| [Records](material/roster)          |       6 |    72 |                               20,736 |
| The same records as two accounts    |         |    72 |                               10,368 |
| [Initial pairs](material/choice)    |       6 |    72 |                                  144 |
| [Additional pairs](material/more)   |      24 |   288 |                                  576 |

The [author protocol](protocol/authors.md) requested independent writing with
roles, word choices or neither. The second batch of pairs follows
[additional instructions](protocol/extra.md). It was commissioned before any
writing trials after seeing how few pairs each original topic had. Each new
topic has four separate authors. The material and checking scripts have
[initial](material.sha256) and [additional](more.sha256) digests.

### Were the targets fair?

Before the writing trials, 30 further agents judged the choice tasks without
seeing the intended answers, other sides of the same pair, corpus or writer.
Each saw the relevant passage and a permutation of its options. Ties and neither
were available. Use the original wordings for these readings. Use the training
spelling boundaries and case folding for the writer.

- On the initial pairs, three judgments per opening agreed in 432 of 432
  readings. On the 216 restatements of record questions, two per question with
  reshuffled ordinary names agreed in 432 of 432 readings.
- On the additional pairs, 1,713 of 1,728 judgments agreed. Twelve allowed a tie
  and three chose the other word. Both sides had majority support in 284 of 288
  pairs. Readers clearly caught an author error in order4-09. Swapping the sun
  and the barn still puts the shadow toward the barn. The other three without
  two supported sides are letter2-02, letter3-08 and sense3-10.
- Retain every item with its frozen label and report a supported-only check.
  Never infer uniqueness among all English words from a choice between two. We
  use agents of the same underlying model. Agreement is an internal consistency
  check. The authors, checkers and readers provide no evidence for choosing
  words while writing.

## What the writer sees

Give it a single visible opening in isolation, with zero or more preceding
paragraphs. Count even punctuation as one position. The writer can use training
and its own previous choices. No headings, other alternatives, labels, remaining
length, paired change or next words are input. The visible table contains only a
digest of those inputs, a task indicating the budget, the current prefix and the
earlier paragraphs. Its SHA-256 is
a6c798db8e9baa924f25159f51136c2a02d69e018c873fbef00cd3b210d14bc7. The decision
function sees just the word IDs, earlier rows and rule. Reuse identical visible
evidence within a request.

1. Compare the combined writer, the
   [literal development choice](../literal/selected.hpp) and
   [direct history](../history/live.py). Use their whole choices and advance by
   up to six positions, then update the origin. Independently use their
   first-column choices, updating after each Mass. The latter names start with
   `word_` in the tables. Compare like strides first. The direct history writer
   comes with its own literal fallback.
2. On the principal openings and pairs also run One, the confirmed return and
   both crossed decisions. In `whole_each`, choose by the whole Collection and
   advance one position. In `column_six`, take the whole reply issued by the
   first-column writer. On the sweep, retain One as an additional reference.
3. On the principal openings, sweep and records try copying only what the user
   supplied. Align the longest matching suffix and copy from immediately after
   it, once. Resolve ties separately by first and last in document order.
   Earlier complete paragraphs can give End. A copy running into the current cut
   runs out of evidence. These controls abstain with no prior occurrence of the
   last Mass. Neither target in the choice cases is present to copy.

Use 36 positions for the principal text trials including their changed
histories, 12 for pairs, six elsewhere. Stop at the first End, abstention or
budget. Keep loops. Count End and an unsupported position separately. A budget
does not assert an End. Store all answers with source addresses and seal them
before using any reference targets.

## How far can we write?

The eight registers are advice, conversation, explanation, domestic writing,
narrative, local news, reference and personal reflection. In each, nine passages
have long second paragraphs and three have short ones. Cut the former 8–25
positions in and the latter 4–8 in using a fixed hash of the source ID. Never
cut based on how well any rule writes. Include one earlier paragraph. Repeat
with it omitted, with its positions scrambled, or with the earlier paragraph of
another text in the same register and length group. For these changes use
history and combined, both strides. Report what changes even when neither answer
exactly matches. Removing the earlier paragraph can also enable an opening rule.

- **Primary open reading.** All 96 original cuts, two windows of six and 36. A
  new, blinded pair of readers judges each distinct nonempty display for a given
  window and prompt. Identical responses share a reading. Count a success when
  both give full credit for the join, grammar throughout and fit to the passage
  (222). Also count each dimension, allowing all three with a lower mark, each
  reader separately and the subset reaching the limit. A coherent early End can
  succeed. For sustained writing require both full credit and all 36 positions
  on the 72 long prompts. Give empty replies a mechanical miss and report how
  many were actually shown. Reader judgments are qualitative even when
  tabulated.
- **Controls for reading.** Include the six main methods, both crossed
  decisions, the latest copy, the author's own continuation and a displaced
  continuation in the same register and length group. Add both combined methods
  under all three changes of history. Always show the reader the original
  history. Judge the displaced author's content separately among continuations
  whose join both readers accept. Show identical case and token spacing with
  distinct markers for End, budget and abstention. Assign each window to 40
  independent agents by masked hashes, balancing packet lengths. No reader sees
  the same family twice, even as a displaced author. Report agreement on
  distinct displays and paired gains and losses on the same prompts. Bind packet
  order, rubric and open ledger by checksum before assigning them. No change to
  the rubric after seeing any readings.
- **Exact recovery.** At 1, 6, 12 and 36 count the author's words through any
  earlier End. Also count exact blocks separately among those with enough
  positions left. The separate sweep asks at every original cut from the first
  visible Mass through the last. Supply the genuine earlier text each time,
  never another answer. Its main endpoints are next position including End, six
  actual Masses, and six through any earlier End. The sweep and principal trial
  overlap at 96 cuts. Check equality through six for all nine methods they
  share.
- **Where the words came from.** Inspect lengths, End, refusals and repeated
  sixes within the reply, repeats of supplied sixes and three immediate copies
  of any block of length 1–6. Verify training exposure of both complete supplied
  paragraphs. At each generated endpoint find the longest matching training
  suffix. A run of length d ending at the i-th new position has at most min(d,i)
  words inside the continuation. Distinguish borrowing a whole answer from
  placing it after the same one or three visible words. For each full window
  count even a single six unseen in training separately from a whole window
  absent from training. Also check the author's exact sixes and support in the
  earlier or current visible text.

## Can a request select a particular earlier Mass?

For each of 72 unrelated records with three roles and three names, issue all six
assignments of the names, each queried separately for each role. Try four forms
of the same names. Use ordinary first names, new words differing only in the
last letter, a shared first name with those new last names, and mixtures of one
to three words. The 216 proposed new spellings include 213 distinct forms, with
one stem repeated across records. Verify actual vocabulary presence.

Give the record first as a separate paragraph, then inline. Ask using the exact
phrase before the name or a separately written restatement. Record the
opportunity for direct copying on rewordings. Of 216, only 40 end in the Mass
directly before the desired name. Include a separate count for each role and the
effect of swapping the two irrelevant names.

- Require **every word of the correct name starting at the next position**. Also
  report the first word, a following period and exact closure after that period.
  These measure distinct things. A shared first name alone need not discriminate
  at all. Inline copying cannot supply End and the last role has special access
  to End in the preceding paragraph.
- Count perfect triples within assignments and perfect 18/18 families, as well
  as incorrect or unprovided names. Compare the nine unordered assignment pairs
  connected by a single swap for each role. Six change its target and three
  leave it unchanged. Require both correct when the target changes.
- With the same material give two earlier accounts containing conflicting exact
  statements, one draft and one final. Use single ordinary and new names. Flip
  only these labels, leaving the prompt and everything else intact. Require
  **both correct** when the earlier label changes, and count taking the draft,
  always picking the first account and always picking the second. Compare the
  target statement first after the label and last in its paragraph. This jointly
  changes continuous overlap, order and proximity to End. It cannot isolate
  distance alone.

## Can a changed opening elicit an absent word?

The two prompts of each pair differ before at least three shared closing
positions. They cover a one-letter edit, singular and plural, opposite outcomes,
word order, questions and senses of a common word. The second batch has exactly
144 one-word changes and 144 two-word swaps. Count the intended first word, the
rival and everything else, plus exact sixes and twelves with and without shorter
endings. Require **both first words** for a completely resolved pair. Report
changes and missing answers as well as direct hits. These words give a demanding
reference among many possible replies. Read other plausible words as unmeasured
by this score.

## Checks and interpretation

Judge each claim by the comparison it requires.

- Before interpreting the reading, check that both readers give full credit more
  often to the original author's continuation than to the displaced one. Check
  the content judgment separately among plausible grammatical joins.
- An advantage in sustained writing requires more paired gains than losses
  against the corresponding strong literal **and** direct history controls, at
  36 on the long prompts. Keep each stride separate. A better next Mass or a
  good opening six would support a narrower claim.
- Recovering names in an echo can follow directly from a repeated Collection.
  Test any broader claim against the latest and earliest copies and the
  rewordings, particularly those where the word immediately before the name has
  changed. A true response to the change in role has to follow the target
  through the exchange.
- For a new next word, distinguish one isolated correct side from both openings
  answered correctly. A judgment about choosing between words given in advance
  belongs only to the conditional studies.

Use authored passages, records and pairs as the substantive units. A matched win
or loss changes correctness on the same question. Give passage-level directions
of changes and the differences that survive omitting any one passage on the
sweep. The constructed repetitions have no claim to independent sampling. Do not
attach population confidence claims to individual openings. A position used in
training documents is evidence for observed Mobility. A useful vote from its
occurrence can suggest a relationship in Meaning. Neither establishes a rule of
what is permissible.

Reconstruct the exact visible ledger and check every answer, including its
horizon. Enumerate both copying methods independently. Replay the public writer
on all original and changed principal cuts and both sets of word pairs. On all
other tracks, select the question IDs whose independent replay hash is divisible
by 97. Preload unknown spellings in reverse lexical order. Also attempt the
complete reversed stream, reversing method order as well. Retain any
disagreement. Independent tests check the name, End, packet, position scanner
and assignment calculations on fixtures.
