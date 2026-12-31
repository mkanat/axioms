# Does an exchange among related spellings help?

Follow up on `permitted` in the [original reading](../README.md). This check was
designed after seeing the original development and test results, and after
examining unlinked training exchanges. The original experiment saw the full
training text, including the training groups we now rotate out. We set these
rules before checking links within training or reading the new prose panel.

## Discovery and choice

Use [the original nonempty interval inventory](../methods.md), retaining its
frame limits even when competition comes from longer alternatives. Restrict this
experiment to single alphabetic words at least three letters long, excluding
normally capitalized forms. Require different initial three letters between two
proposed alternatives. This deliberately examines rewriting beyond simple
changes to an ending.

1. For a candidate `x / y` look for another exchange `u / v` in the same
   inventory. Require `x` and `u` to share at least three initial letters,
   covering at least three quarters of the shorter spelling. At most four
   letters of the longer may remain. Apply the same requirements to `y` and `v`.
2. Require both spellings to grow or both to shrink, with the two longer words
   ending in the same letter. Thus `allow / permit` fits `allowed / permitted`.
   This rule can admit unrelated forms. Even genuine variants like
   `older / younger` can support a change in meaning.
3. Let $c$ count complete shared frames, $a,b$ count occurrences in all rows,
   and $t$ count rows using both words. Start with coverage $q=c/(a+b-c)$. Also
   calculate $r=\max(0,c-t)/(a+b-c)$, spending one frame for each row in which
   the two words occupy distinct positions. This asks whether their users need
   both words at once.
4. Let $Q$ and $R$ be the greatest $q$ and $r$ respectively among other pairs
   meeting both requirements, or zero without support. Compare these rules.

| Rule     | Score         |
| -------- | ------------- |
| Count    | $c$           |
| Coverage | $q$           |
| Parallel | $q+Q$         |
| Bounded  | $q+\min(q,Q)$ |
| Apart    | $r$           |
| Both     | $r+\min(r,R)$ |

Break ties by greater coverage, then greater shared count, then earlier
spelling. For a free choice across multiple positions in an utterance, compare
score, coverage and shared count before preferring the earlier position. Still
choose when the highest score is zero. For one additional control at a given
position, pass all the $Q$ values among alternatives for the same source word.
In spelling order, try each nonzero cyclic shift once and report the average
match of the resulting parallel choices. A word with only one option keeps it.

The main comparison is **parallel against coverage**. The bound and apart
comparisons check whether one rich set of spellings can outweigh the direct
evidence and whether use of two forms at different positions signals different
Meanings. Evidence that a change helps should survive giving individual words or
exchanges equal weight.

## Readings outside the training source

Use the entire originally unlinked English training inventory. For each
different input word on which at least two of the five fraction-based rules
disagree, seek one passage from [PG-19 test](../../corpus/README.md). We use all
test books because no PG-19 material was used to learn exchanges. Cut paragraphs
after sentence punctuation, allowing an intervening closing quote. Keep 6–28
tokens ending in sentence punctuation or punctuation and a closing quote.
Require the affected word to be lowercase and used once. Exclude matches with
Tatoeba training, ignoring case and punctuation. Use the smallest fixed hash of
occurrence coordinates per word, giving scarce words priority when choosing
between uses of the same text. Keep distinct source texts.

Compare the proposed sentences on the **same occurrence**. Two blind agent
readers per answer use the [existing rubric](../reading.md), with different
answers to the same source separated between batches. Record the lower grade,
asking especially how many receive 3, the paired gains and losses, and how many
receive 2 or better. Report the words where choices actually differ between the
rules being compared. A pair of rules agrees everywhere else. Count the same
proposal once when the rules agree. Check for concentration by shared beginnings
and inspect errors, including words outside the original example.

## Link check within the earlier training partition

Compute [number](../../corpus/prepare.py) on `variants:` followed by the decimal
[component ID](../../corpus/tatoeba.md). Partition by the remainder modulo five.
For each part rebuild every count, including capitalization, using only unlinked
English rows in the other four parts. Save the choices for all words and the
open edits for every row before reading the links. Give each held row only its
own part's choices.

Keep linked endpoints that differ at exactly one position after folding case,
retaining punctuation. Require two alphabetic words at least three letters long
with distinct first three letters. No capitalization or training support filter
on the reference. As before report direct links and separately indirect links
with shared translations in at least two languages. Count both directions of
each. An abstention misses. Ask two questions.

- At the changed position, would the writer supply that exact alternative? Here
  the position is given only to isolate a choice between replacements.
- Without any cue, does the best change at any position yield the complete
  linked utterance?

Report counts overall, including missing exchanges. Also compare equal weights
per distinct exchange and check the effect of repeated contributors. The links
test reproduction of one attested answer. The outside readings test whether that
edit preserves an assertion in another setting. Neither task individually
establishes a general account of Meaning.
