# Exploratory plan for writing from a new origin

The main [writing plan](../plan.md) and procedures stay unchanged. This
additional check was designed **after** seeing development outputs. We fixed the
code and the criteria below before evaluating restarts on test. Some test
ledgers already existed and their independent implementation checks were
underway. The new check uses only the saved Strong decisions.

## The comparison

The [paper](../../../../symbols.md#3-changing-the-origin) proposes changing
origins. After completing an exchange, Strong continues at the two positions
just reached. What if it aligned the entire enlarged opening with the entire
source again?

- **Once** writes the first position, then starts again from the enlarged
  opening. Stop after six real positions or an earlier End.
- **Each** starts again after every new position.
- **Units** starts again after each completed proposed Collection. If the
  opening already contains part of the first proposal, finish it.
- **Back** is a restricted Once. Only consider starting again if the first new
  position finishes its proposal. Start again only when the fresh first source
  position is earlier than the one just reached.
- **Recover** repeats that comparison after each completed proposal, including
  proposals longer than one position. On an equal or forward placement, continue
  on the old path. On an earlier placement, proceed from the fresh path.

Use the [same positions and voting rule](../procedure.md). The new position is
the beginning of the first source interval touching the output, after consuming
all wholly visible exchanges. Compare it to the old cursor after the consumed
source width. All decisions use only source A, earlier training pairs and B
written or supplied so far.

## Exact scoring without supplying a correction

The ledger has requests for every reference opening. On the first difference
from the reference, an exact match of the whole requested span is already
impossible. Stop counting that attempt and score a miss. Otherwise the enlarged
opening is exactly the one the writer itself just produced. Its literal request
is already in the ledger. Use that response for any restart and continue. This
gives the exact-match result on **every eligible cut**. It cannot describe what
a writer eventually says after a miss.

Compare every method against continuing Strong at all nonempty openings with six
real positions remaining or more, pooling all 30 directions and showing gains
and losses by direction and book. Keep case folded and punctuation in the main
comparison. Repeat separately in the already defined lexical-only projection.
Split gains and losses also compare Each directly against Units. Include the
six-position opening alone, the main study's clear subset, and clear requests
requiring at least one lexical Mass in the reference six absent from the full
source and given opening.

On the main projection also report the first six from Start with no opening.
From Start and from cut six, require at least six real positions remaining and
score the whole continuation including End for Strong, Each and Units. Keep the
same maximum length in each case, six times the length of A including End. The
short saved responses suffice to read the next position or Collection but cannot
always supply the rest of a whole utterance after a single restart.

Separately, inspect adjacent openings where Strong actually wrote the first new
token correctly. Require an initially nonempty opening. Compare the next
position including End and, when available, the next five real positions.
Separate a completed boundary from an interrupted Collection. Compare fresh
source position to old source position, after advancing at a boundary. Within
each, record earlier, later, equal source with a different target cursor, or
both equal. At an identical boundary the writer has identical evidence. Require
the same next decision and subsequent five positions through End.

On 2,097,115 development windows Strong had 254,162 exact sixes. Once gained 806
and lost 3,350. Among completed first boundaries, moving back accounted for 622
gains and 236 losses. Moving forward accounted for 87 gains and 1,797 losses.
This observation motivated Back and Recover. Recover gained 768 and lost 478.
Each gained 1,123 and lost 12,950, and Units gained 1,021 and lost 9,929. These
observations are exploratory. Texts, windows, editions and directions are
dependent. The held-out comparison checks the size and direction of the effects
on other books.
