# What happens to unmatched rows when a pair leaves?

The [sequence](sequence.md) tries different orientations against the same field
of alternatives. Another form of recursion is to repeat one orientation after
removing the assignments it has just made. Fewer alternatives may resolve a tie.
A spelling once too common to be an origin can become distinctive in the smaller
field. A mistaken assignment can also leave another opening with no correct
choice.

This experiment uses the closed inventory, where each article is known to have a
counterpart somewhere. Apply the same rule to both title cohorts in the full
mixed pool. Start with the [original main choice](direct.md) and remove both
endpoints of every unique reciprocal winner, even those using only one
qualifying origin. Carry out **two** more rounds, each ending with another
simultaneous removal. Keep these two treatments separate from round two onwards.

- `frozen` keeps the original list of qualifying origins and their original
  rarity. Search the remaining rows against all remaining rows. The only thing
  that can change a surviving question's choice is the disappearance of a
  competitor.
- `recount` counts every origin's remaining rows on both sides, using the same
  limit of 64 per edition and the same comparison by rarity. Then search the
  remaining rows, using those new counts. All surviving positive observations
  continue to be available. The incidence of a previously qualifying spelling
  cannot rise above the cutoff under removal.

Use original positions and original independent tie order. A new pair must have
a positive score, win uniquely in each direction and use no reserved row. All
earlier acceptances are final within a treatment. In particular there is no
forced completion based on the size of the smaller pool. The pairing key never
enters the removal or recount. Store all nominations before looking at it.

For each direction and round show how many of the still active questions have
actually lost their right answer, how many acquire a new reciprocal match and
how often those matches are right. Count the false acceptances on rows with a
missing answer separately. Of correct new matches, how many had no original
proposal of the known article? For the unrestricted score let every still
unconfirmed row keep its original choice even when that choice is no longer
available. This agrees with the fallback in the different-orientations
experiment. Report results on the new split only, even though decisions for all
training alternatives participate in each removal.

The main question concerns the visible Simple→ordinary search after the third
round, compared to the original one-round search and the different perspectives.
Compare `recount` to `frozen` for the role of changed incidence counts. Report
the hidden condition even if removals cause many further errors. I chose this
experiment after the initial calibration and development comparisons and after
trying the sequential orientations on training, before trying this removal study
and before the final sets were available.
