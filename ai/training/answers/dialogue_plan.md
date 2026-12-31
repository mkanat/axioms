# Transfer to natural exchanges

These decisions follow development with 558 Tatoeba and 347 screened PG-19
pairs, plus a count of **13/586** matching questions in Tatoeba test under
[the earlier four orders](plan.md). Treat the 586 as exploratory. The fresh
material for this transfer experiment is PG-19 test after the existing
[book overlap screen](../corpus/overlap.py). At this point its quoted pairs have
not been extracted. The books or passages may have been used in other studies.
We make no claim of novelty for the texts themselves.

## Observations

Use a Tatoeba row consisting of two quoted turns with the first ending in a
question mark. Also take two strictly consecutive wholly quoted paragraphs of 2
to 20 tokens in the same book, with the first ending in a question mark and the
second in a period, exclamation or question mark. Keep internal marks in both.
This need not identify the speakers correctly. Require no label of who is
talking. Give the program **only the first turn**.

Use Tatoeba train followed by PG-19 train. For comparisons run each alone. Use
the same training sources to check any position, including when checking
novelty. Index all their rows, including text outside quoted turns.

## Rules frozen in carry.py and dialogue.py

- Compare every exchange about a shared alphabetic-initial word that occurs just
  once on each side. Tabulate immediate changes on the same side of this word.
  Give a pair at one direction one vote per exchange. Count unchanged words too.
  Use changes with at least 20 votes and at least four times as many votes as
  the next placement. We chose these numbers.
- In each training exchange, match a contiguous interval of any length inside
  the question to a corresponding interval of the reply. Require at least one
  same word. Allow the changes above immediately beside a matched word. Keep at
  least one question token at the beginning and one word outside the transferred
  interval in the answer. Use the period or exclamation point as End, with no
  internal sentence stop in that answer.
- When a new question has the same ends and different intervening material, put
  that material in the corresponding position of the answer. Allow the learned
  changes with an adjacent word in the same direction inside the new interval.
  Require a different first token in the answer and at least one word in the
  retained answer ends absent from the question.
- **Literal** prefers the greatest total number of shared question positions,
  then the longer shared beginning. Break ties by the least change in length of
  the transferred interval, fewer retained answer tokens, earlier training row,
  then the first placement considered.
- **Joined** first prefers answers whose every pair and triple touching the new
  interval occurs in training, then those with every pair, then others. Within
  that prefer orders observed with multiple distinct old intervals, then the
  shared positions and beginning above, then more distinct old intervals and the
  remaining tie breaks.
- **Trusted** is our name for a stricter test, without any guarantee of
  correctness. Choose the best joined proposal among those satisfying all three
  conditions. (1) Every pair and triple fits. (2) At least two tokens of the
  beginning match. (3) Multiple old intervals support the same order or the old
  interval has at least two tokens and differs in length from the new one by at
  most two. We tried several choices on development, including checking only the
  top joined reply and also considering the frequency of the answer's opening.
- **Near** repeats the most frequent full answer found following the longest
  observed beginning of the question. **Common** requires at least two
  observations of that answer. Both allow an empty beginning and prefer earlier
  witnesses on ties. **Combined** uses trusted wherever possible and common
  otherwise. These methods have no access to missing ending length.

## Tests and comparisons

For every row, record complete exact answers and opening token agreement,
folding case. Report coverage and how often the full answer without its final
mark occurs as a contiguous interval anywhere in training. Count also the
questions absent there. A natural answer can differ from the one recorded. The
main question is whether the stricter transfer can contribute responsive new
utterances, above what repeating common already achieves. The number that
actually add specific content beyond a yes or no with the prompt's words is a
separate outcome. Check this by reading the complete exchanges.

For each corpus collapse identical case-folded questions to their **first**
occurrence. Take the 64 smallest 16-hex SHA-256 prefixes of the folded
space-separated question (including the final mark) for a general sample. Also
take **all** unique questions admitting trusted transfer. Report these subsets
separately. No selection on the quality of proposed or reference answers.

- On the general sample read combined, common, near, literal, joined, and the
  recorded reply. Also displace the combined answer by one in the circular hash
  order of these 64 questions.
- On the trusted subset compare trusted, common, near, the recorded reply and
  the chosen training reply unchanged. Intervene on the same placement by
  carrying the question's Masses literally, also by reversing the side of the
  anchor for applying learned changes. Among cases where a word changed, did
  this matter?
- Give each distinct displayed question and answer two independent agent
  readings. Do not show method, source or scores. Each reader sees at most one
  answer to the same folded question. Use
  [the written criteria](dialogue_rubric.md) and the lower score. Count missing
  outputs as failures. Report paired gains and losses, distinct displays,
  agreement and novel complete answers. Readers may share a model. Do not treat
  them as independent human subjects. Questions in one text can be related.
