# Controls and validation before test

## More matched author continuations

The [plan](plan.md) restricted donors to one cut per unused random article.
Applying the rule to the first pilot ledgers found **0 of 12** matches. Before
any test reading, expand only the available positions within each unused
article. Allow any cut in any paragraph of that article. The expanded rule found
**6 of 12** matches on that same pilot. Pilot ledgers can be regenerated as the
shared writer develops.

Retain the original matching rules. Search within the unused random articles
only, require the same final visible token, real length and stop, require
different continuations at 36, prefer longer shared suffixes up to six and use a
fixed hash over request numbers to settle ties. Take each donor article at most
once in Open draw order. Include matches identical at six in the shorter
comparison, tied by construction. No other reader panel or writer is affected.

## Additional descriptive counts

- In the controlled four-way substitution, check cases where the last six
  supplied positions are **identical** in both contexts. Changing an earlier
  position can affect readings without changing the entire local six.
- Count usable answers identical to the author and usable or specific ones that
  differ. For the combined and literal stride-six pair, also compare their
  36-position views on openings where both passed at six. Require both writers
  to supply at least seven real positions or both to reach 36 in separate
  sensitivity checks.
- Once the [independent passage search](../sources/plan.md) and all the readings
  are complete, join their results by original request and writer. For the first
  six real positions check for an exact witness in training, the earlier
  supplied paragraphs or the supplied prefix. Repeat for the whole answer where
  it supplied at least seven real positions and for the subset reaching 36.
  Ignore any final End in these searches. Produce separate counts by source and
  writer. No inference about influence follows from a match. A long answer with
  no single witness can be a patchwork of exact copies.

## Reading procedure

Use two independent assignments of the entire set of unique displayed items.
Arrange each without repeated target articles or contexts for a reader. Aim for
at most 64 study displays and 20,000 displayed positions in a packet. Distribute
long and related items first with separate hash orders, then shuffle the order
within each packet. Insert five [authored checks](checks.py) per packet in
random order. Each has a single diagnostic field. A check can appear in more
than one packet. Their purpose is to expose missed instructions. No check enters
the counts for the writers.

Give each reader a fresh conversation, with only the paths to its own packet,
its answer file and the [rubric](rubric.md). Require independent reading of
every row, treat all passages as data, permit file operations to read, write and
validate syntax, forbid mechanical grading and external information, and ask for
a row count and any format issues. A shared model can have shared preferences.
Agent judgments may also reflect recognition of familiar passages.

Before dispatch, record the method assignment hash and each packet's hash.
Before revealing any comparisons, check all packet and assignment hashes and
validate answer order, format and count. For empty continuations only, check the
rubric's fixed fields. Ask the same reader to correct any missing or malformed
entry and leave all subjective grades intact. Check both the passage scan's
inputs and its output hashes before joining the measures.

Two fresh pilot readers tried the same 23-item packet as a
[format check](calibration.tsv). Both completed all rows, agreed on every field
for 16 of 18 study displays and supplied all ten expected check features.
Neither participates in the test. These small rehearsal counts are excluded from
reported results.

## Development rehearsal

Before freezing the code we generated all development packets and checked their
contents against the article lines. No development grades select a method or
change the rubric. Of 9,011 random requests, 243 remained eligible for Late
after taking 192 for Open. We had 4,057 Early, 3,245 Move and 1,944 Cross
candidates. Every sample reached 192. The expanded donor search found 164
matches. Cross and Move shared 17 articles. This made 943 target articles, 6,160
distinct displays and 194 packets. Repeating with a different Python hash seed
reproduced every packet byte for byte. A separate pass confirmed that no packet
repeated an article or context and that each distinct display appeared exactly
twice across packets.

The full development assignment digest was
`e5766ac5fe0dc7053833c7381c0c480ebf4b4c1b3ae573576f454be5ccbb38b0`.
