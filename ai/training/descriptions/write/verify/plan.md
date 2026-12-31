# Direct check of description writing

The [description experiment](../plan.md) aligns Collections in two long rows and
moves a corresponding Collection in a short one. This is a way to test
[alignment by Mass and Mobility](../../../../symbols.md). A positive result
depends on the writer's position index, handling of repeated Masses and
implementation of voting. This check recomputes the positions and the decisions
by a different route.

## Which pages to examine

Check every opening of the 1,000-page rehearsal. For each larger partition use
zero-based page numbers with remainder 111 on division by 257. Also take up to
128 page numbers where the answer from transferring a Collection before counting
differs from the answer from counting unchanged descriptions. For this extra
check choose the first 128 such disagreements in ascending order of SHA-256 of
the decimal page number. Count a page only once. Include the description
prefixes of those same pages when available. The extra check deliberately favors
interventions. There is no selection on whether an answer is right.

Read only saved decisions, requests and training tables. Begin each check after
the writer has issued its answers. The test requests and outcomes remain closed
until release. A disagreement calls for investigation and an explicit record of
any resulting change.

## Independent calculations

- Read the long training text in physical order. Store the possible visible
  Collections and count their literal occurrences. No sorted postings, links or
  cached matches from writing participate. In a second pass find the positions
  supporting the widest and nearly widest matches. Apply the same stated limits
  on widths, starts and numbers of positions as the writer. Restore the
  published tie order where those limits require subsampling. A small example
  checks this scan against direct enumeration of all starts.
- Recompute each candidate's signed positions and agreements with Start and End.
  Keep one candidate per article. Compare the entire retained list and every
  placement with the evidence file. For each training Collection repeated in a
  description, look up the positions with the same immediate left and right
  neighbors in the visible paragraph. Check distinctness, agreement beyond these
  neighbors, possible overlaps and proposed moves in both directions.
- Reconstruct the whole descriptions and choices by column, including the
  possibility of returning to a witness that had been set aside. Count End as a
  real alternative. Where a prefix is supplied, withhold all later positions
  while applying each rule. For each ledger compare the exact case-folded words
  and terminal state.

The check tests implementation agreement. The choices of rules and thresholds
are shared. This gives no extra evidence of the truth of a description.
