# Resuming from the writer's own words

## Question and comparison

The [paper](../../../../../symbols.md#3-changing-the-origin) permits a change of
origin. Can a known passage and its opening determine **where to continue** as
reliably as remembering the current position? A Mass may occur at several
positions. Moving to a different occurrence could omit the intervening
Collection, even after the writer has said exactly what was intended.

The earlier [restart](../../../write/checks/restart.md) and
[rolling](../../../write/checks/rolling.md) comparisons moved the origin after
one position, after each position or after each Collection. They included an ASV
to BSB check after a miss. Here the writer receives its own **first six**
positions once, including any mistakes, with every later position left open. The
source, the complete opening and the six backward columns are identical before
and after this resumption. The procedure separates losing track of a partially
issued Collection from losing the source position. There is also a controlled
intervention on one distant occurrence during alignment alone.

Use the same old pilot and all subsequent directions as in the
[main plan](../plan.md). From each condition's training rows, use Strong with
second, oracle and shuffle. The last preserves the exact inventories of second.
Focus on second. The principal observations are consistency through End,
including after exact openings, and how many correct continuations are gained
and lost at the same openings. Outcomes for the other training sets help
determine whether a pattern can arise even with broken associations.

## One intervention per run

Supply only complete sources with empty openings. Write to End and record the
proposals. If at least six real positions were written, let B be their text
through position six. Find the original proposal containing the **seventh**
position, which may be End. Its origin is the start of that proposal in source
and target. It can precede the cut if the sixth position was inside a longer
proposal. Remember those two coordinates. Use zero-based offsets in the files.

| Method  | What happens after B                                                                                                                    |
| ------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| kept    | Keep writing without a reset. This supplies the reference for consistency.                                                              |
| reset   | Treat B as a fresh request. Find the alignment and resume from it as usual.                                                             |
| pinned  | Keep the two original coordinates. Reconsider the proposal with B now visible, then continue.                                           |
| literal | Realign B by Mass alone. Keep the same twice-revised evidence for writing.                                                              |
| delay   | If the cut splits a proposed Collection, finish just that Collection, then realign on the entire enlarged opening. Otherwise use reset. |
| given   | Read the main response at six positions, which started with the actual reference opening.                                               |

A boundary cut gives pinned exactly the same inputs as kept. Check that it
produces identical text. For a split proposal, the words already issued from it
restrict which exchanges are admissible on a fresh vote. That restriction could
affect even pinned. A fragment already issued by a winning exchange cannot
remove any of that exchange's supporting positions. If pinned changes the
ending, require a more specific vote and recount the matching training sites
before applying the visible fragment. The old leaders at that greater depth must
have tied. When reset starts the first writing proposal at the same coordinates
as pinned, also require the same answer. Check every uninterrupted answer
against the main Start ledger and every reset with an exact opening against the
corresponding main response. These comparisons do not require that either answer
be good.

### A single distant Mass

The rightmost accepted match of the new alignment ends immediately before the
recorded anchor coordinates. Run two additional controls when all of these
conditions hold.

- The last matched source Mass is identical to the last matched target Mass.
- That source occurrence is at least six positions ahead of the remembered
  source origin. It lies outside the forward columns zero through five.
- There is another real source token immediately after it.

For **hide**, replace that one occurrence by a fresh symbol during alignment.
For **neighbor**, do the same to the next occurrence instead. In each case
restore the full source **before** placing any votes or writing. Neither
intervention changes the opening, the training records or any Mass available to
a vote at a fixed origin. The two cases differ by just one offset in what the
alignment sees.

Count continuations identical to kept and the paired successes and failures of
hide against neighbor. Report all eligible attempts as well as the ones where
reset had already changed the ending. This is an intervention on a deliberately
selected match. The neighboring position has no such selection, so this
comparison does not characterize an arbitrary token. Recovering the prior
wording can also mean recovering an error.

## Counting

Use the reference only after recording the issuances. Restrict this study to
passages with at least twelve real target positions. Report the number with
fewer than six generated words. They remain failures in the unconditional
comparison. Consistency comparisons require that six positions were issued.

- For each method compare with the uninterrupted ending in full, including End.
  Record identical, shorter and longer. Restored means that an ordinary reset
  changed the ending and this method recovered it. Disrupted means the reverse.
- Compare positions seven through twelve, the entire suffix through End, and the
  whole rendering through End with the editorial wording. For each, report
  paired gains and losses from kept. An exactly placed suffix after an incorrect
  opening can get suffix credit alone. A change in wording length can move
  useful material out of those positions. Given already has six correct
  positions supplied, so only its suffix comparison measures what it still had
  to do.
- Split by exact and missed openings, by whether the opening copies the source,
  by split proposal or boundary, and by direction of change of source position
  at boundaries. Use the source position of the first proposal contributing to
  the new ending. For split proposals distinguish whether both coordinates
  survived resumption.
- Use the main overlap and hard-six criteria at the **reference** opening of
  length six. Those criteria describe the target even when a writer issued
  different first words.
- Compare all methods on their own generated prefixes. Also report rows where
  all three training conditions generated six positions, all issued the same
  opening or all issued the correct opening. These stricter cuts condition on
  behavior shared by the three and may favor easy passages.

Preserve counts by direction, with book checks. Do not treat different
directions on the same source passage as independent repetitions. A
[constructed example](test_resume.py) checks two synthetically supplied
exchanges of `home` for `to our house` and the effect of a later `talk to` or
`talk with`. A separate seven-pair example checks how newly visible words can
break an earlier tie even with the same origin. No constructed item enters a
corpus estimate. Any selected natural examples illustrate the counts and are not
independent tests.

## Blind comparison of source fidelity

Before opening the new editions, fix a small paired reading on the ten test
directions. This asks whether two different continuations convey the same claims
as the source. Readers can see the source and the two full generated candidates.
They see no edition, address, reference, condition label, success count,
procedure description, supplied opening length or other reader's answer. The
same kind of AI reader is used in separate fresh contexts. Judgments are a
measurement only and never enter alignment or writing.

Use second. Among clear eligible passages with six generated positions, keep
only those where reset changed the remaining lexical sequence. Include a
premature End. Choose up to one example per direction where the distant
intervention applies and one other changed example. Choose the distant stratum
first, directions in spelling order. Within a stratum and direction take the
lowest SHA-256 of the source followed by a tab and the generated opening,
breaking ties by address. Skip any already represented passage. Allow fewer
examples if a stratum is empty. Do not use either candidate's quality, novelty
or exact reference success for this selection. Never pool the old development
directions into these readings.

Sort the chosen trials by this same digest, then by direction and address.
Alternate the first display between methods, reversing it for a second
independent reader. Record the digests of all displays before issuing them. The
[exact wording](judge.py) asks about fidelity, separately about English
readability, and about the magnitude of each rendering's departures from the
source. It requests one short concrete reason. Retain every response. If a
response is ill-formatted, ask the same reader to format the existing answer
without altering it.

Record both preferences and the absolute marks, disclose disagreements and
report two-reader agreement at the **trial** level. Count agreement on ties and
uncertainty separately. Reversing the candidate order checks some presentation
effects. It cannot prevent shared biases of the same kind of reader, recognition
of familiar passages or a preference for shared wording. Selection on lexical
divergence precludes estimating fidelity across all the writer's outputs.
