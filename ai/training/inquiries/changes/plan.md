# Which answer ought to change?

Give a writer a question about two people and one transaction. The paragraph
also contains a transaction in the other direction. Interchange their names in
the question. Now exchange what they received in the paragraph too. The two
changes together ought to restore the first answer.

This tests [Direction](../../../symbols.md#direction),
[Alignment of Collections](../../../symbols.md#alignment-of-collections) and
[Combining the Matrices](../../../symbols.md#4-combining-the-matrices). We test
spelling, the positions at which a name can occur and whether a reader can infer
a relationship between the participants. The word inventories alone are
identical in all four questions. If a procedure ignores order in either row it
cannot answer all four correctly. Remembering position alone can also fail if an
entire sentence moves, or if several words take the place of one.

## What to keep separate

- Natural English comes from the [shared study](../schema.md). Public training
  material supplies training and internal development. We will keep reserve and
  the public development material serving as our last comparison closed until
  the common release. This study does not use the official hidden test.
- Each program receives only one `Prompt` at a time and returns zero or more
  words. It sees no change instructions, decorations, alternatives, titles or
  other questions on the passage. It can consult the same English training
  examples as in the shared study. No supplied position of the answer is
  available to it.
- Make the modified requests from the words alone. Present unique requests in a
  digest order independent of the answer. Seal the exact issued words before
  using the article numbers, answer texts, answer positions or plausibility
  labels for that split. Compare repeated calls and original replies from
  separate programs. Report discrepancies and repetitions. The controlled
  examples have known intended answers by construction. Issue them through the
  same interface, separately.
- Measure whole, case-sensitive answers with an explicit right edge. Keep
  case-folded matches, first Mass, omissions and answer extents separately. We
  can observe agreement with an author or consistency under a mechanical edit.
  Neither proves preservation of Meaning. Do not credit mere persistence of a
  wrong answer as successful transfer. Count every eligible case and the first
  per article separately where there are natural answer claims.

## Natural observations

Assign each original supplied passage and question to one of three families by a
fixed salted digest of their tokens. In each family use up to 2,450 eligible
prompts, taking the smallest values of a separate digest. Keep identical prompts
together and report all original opportunities. This is a deliberate sample,
with one vote per question. Analyze the selection separately for each family. Do
not use answer boundaries, labels, writer replies or the presence of alternative
questions when choosing cases.

Treat a capitalized Collection as a maximal run of one through three alphabetic
tokens of at least two letters, each beginning with a capital. This mechanical
test also takes in many ordinary words. Exclude anything beginning a sentence in
the paragraph under the punctuation convention below. Require its constituent
Masses to be unique within the paragraph after folding case. Form new
capitalized spellings deterministically, one distinct token at a time, excluding
every spelling in training and in the supplied pair. Reuse a replacement when
changing the same positions in the question. Only the final shift control below
may remove a token with punctuation.

1. **Change a possible answer.** Take every eligible Collection absent even in
   part from the question. Require at least two of equal width. Keep all width
   groups with two or more. Replace the Collections by fresh names of the same
   widths. Replace each again by the same fresh name plus one word. Separately
   rotate the original Collections within each width, keeping every position and
   the whole inventory. Compare exact recovery for answers **equal to** one of
   those Collections. Keep answers containing a whole replacement plus other
   words, unchanged answers and answers cut by an edit in separate counts. This
   can also change facts that affect an unchanged answer indirectly.
2. **Change an origin.** Take a single eligible Collection occurring exactly in
   the question as well, with no extra use there of any constituent. Prefer the
   widest, then the earliest. Replace it by a fresh name one token longer in
   just the passage, just the question and both. Compare the original and double
   change for answers entirely outside the edited span. Report what writers do
   on the mismatches without assuming the facts become insufficient. A reader
   might infer what was meant despite a new spelling.
3. **Move the evidence.** Break the supplied passage after each `.`, `!` or `?`,
   retaining the marker. Keep a final unterminated piece. Require at least three
   pieces with four or more tokens each. Select the one with the most distinct
   alphabetic spellings shared with the question, folding case and taking the
   earliest positive maximum. Select the other eligible piece closest in length,
   ties earliest. Exchange their positions. Then try removing either one alone
   from the original. For answers contained uniquely within either of the moved
   pieces compare the two removals at that same opening. One hides the original
   occurrence. The other leaves it visible. Also keep the subset with equal
   piece widths. We call these pieces intervals since punctuation can fall
   inside abbreviations.

The primary natural comparisons are the three coverages of exact transfers in
the first family, retention under the double change in the second and retention
under movement in the third. For each use **all applicable unique original
targets** and report gains, losses and double successes. Also ask how often a
writer exact on the original follows the edit. Here a unique original target
requires one distinct author answer after tokenization with its boundaries
known, occurring exactly once in the passage, even when case is ignored. We
score the new sequence obtained by applying the same operation at those
positions. An intersection cutting through a changed name or moved interval has
no single such projection. Do not count a deleted answer as a correct refusal.
Report abstentions and persistence, including on originally unsupported
questions, separately. Readers can disagree with mechanical projections.

## Controlled contrasts

Six independent agent authors each supply eight one-sentence English facts and
corresponding questions. The template gives roles A and B and a third name X.
Each author contributes two of each combination of which role is written first
and which is asked about first. Restrict all three to names. The authors know
those instructions. They have no access to earlier examples, training rows or
answers from any procedure. Preserve the original templates and record any
exclusions. Authors and subsequent readers can share biases.

Each paragraph places the same relationship between A and B with answer X,
between B and A with Y, between C and D with Z and between D and C with W. All
resulting names are absent from training. Vary the placement of distractors
across templates. Make these changes independently.

- Ask about A and B, then B and A. Only their order changes.
- Interchange X and Y in their original positions. This reverses both answers.
- Move the two corresponding complete statements without changing the facts.
- Use one or two words per participant and one or two per answer, crossing these
  widths. Keep a one-word name as the opening word of its longer form.

A principal square of four questions at the original widths and statement order
requires the correct answer and boundary under **both** role orders and **both**
assignments of X and Y. A second principal comparison asks for all eight
including the statement movement. Also preserve every width combination, both
questions per assignment, wrong roles, changes when meaning should stay fixed
and the same comparisons when an answer identifies one name among extra words.
Do not treat repeated forms of a single template as independent observations.
Break comparisons down by the writers' original directions and domains.

Keep the original spellings and vary only the two unrelated answers. Remove
either of the two relevant statements or one unrelated statement. A question
about the sole missing relationship should get no reply, even though both names
and the other relationship are visible. A question about the surviving
relationship should still get its answer. Additionally substitute a second
reported value for one unrelated statement so the requested relationship has two
answers. Report which answer was given or whether the writer abstained, with no
single right choice. Have blind readers check ordinary, missing and ambiguous
versions and keep all cases in every primary count. Judge the comparison
separately where the intended answer is corroborated.

## What could solve the controlled problem?

Compare the shared writers, including their reversals and literal controls. Try
a further direct construction from the visible rows alone. Align equal length
rows on their positions from Start. At every column of variation ask which
Masses reappear in the question. Prefer rows recovering more of them. Within a
row, try to write the remaining contiguous variable Collection. For ties
separately take the earliest row, count pairs of matching Masses in the same
order, or count matched **signed** displacements from each variable Mass to
common fixed Masses. Compare dropping the signs and reversing them. This is
deliberately favorable to repetitive wording. None of these choices is entitled
to identify a speaker, direction or requested fact from the names alone. Check
how often they can even propose a reply on natural text.

A useful result should follow the intended answer after a change, keep it after
an irrelevant change, and withhold it when the supporting positions disappear.
When no writer does all three, report the separate failures.
