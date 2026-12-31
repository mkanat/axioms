# What follows a return?

It can be hard to predict what comes after an unfamiliar name. The same
difficulty can arise when a writer has just constructed a perfectly good name
from a different position. Does the [original alignment](../plan.md) still tell
us what to write there? Should we align again, treating the known **return** of
the opening Collection as the new origin?

This is a further experiment on the same held-out pages. The original test
results, some examples and the closer-alignment results are already known.
Development informed this plan, including the decision to follow a whole
Collection when the first answer ends inside it. We have not run the new writers
on test. These are follow-ups on a reused source. The writer has neither
headings nor future indications of how far the row continues.

## Two different tasks

Use all eligible 2023 introductions and the original selections of width and
origins. The visible row now ends in a second occurrence of X.

```text
X B G C D X | ?
```

- **Observed.** Slide along the author's text. At each original eligible cut q,
  remember X and the original choice of B and C, all determined by the first q
  positions alone. If the next w positions actually supply the same X, issue a
  request **after** that occurrence, with D empty. There is no use of the next
  position or of any earlier Move vote. This task assumes we have been given a
  return. It measures reading this specific configuration.
- **Generated.** At each cut where Prefer uses Move, take its h intervening
  words D, then write the entire X, including any positions beyond the original
  limit of six. No part of D or the second X is supplied. Place the cut after
  this new Collection even when the earlier choices were wrong. Every method
  must reproduce **every** intervening position as well as the following ones to
  earn credit. Thus a correct prediction after a wrong name earns nothing.

Count every request separately. The two tasks can share an endpoint and have
very different support. In the second, neighboring original requests can lead to
the same new cut. Separately count the earliest q per (page, second start, w)
and the first q per page before checking any outcomes.

## Which origin?

The same training row may offer several sites, each with a training opening Y of
its own width. Retain End like the parent. Read six positions from each
candidate site, stopping at End. Vote on the whole answer or select one column
at a time from the surviving observations (`_col`). Resolve ties at the earliest
training site. Each choice of origins, aggregation rule and limit here is a
proposal built on changing origins and aligning Collections in
[Similarity from Symbols](../../../symbols.md).

1. **Whole, Column, Refresh** use the [ordinary suffix](../suffix/plan.md) of
   the new visible text through X. They receive exactly the same prompt the new
   writer has. They know nothing about its formation.
2. **Voters** keep all the sites that voted for the original winning
   six-position Move proposal. Advance through D and the site’s full return of
   Y, whatever its width, and vote on the next positions. **First** takes only
   the earliest such voter. Both apply only to Generated. The voters already
   agree on the first `max(0,6-h-w)` of the following positions by construction,
   stopping at End. They can disagree later.
3. **Span** keeps the same original B and C, requires the intervening D, then
   skips as many real tokens as there are positions in Y. A row can supply a
   vote even when Y never returned. **Same** requires that Y actually returned
   first at h. A return requires exact identity of the two occurrences within
   the donor. The compared rows can have entirely different spellings and
   widths.
4. **Mask** and **Renew** repeat the original search for the most supported
   extension with X's width fixed and the right origin now ending at the end of
   D. For this alignment, require three different pages and three different Y
   values showing a return starting **immediately**. Both arms use this newly
   chosen population, which can be unavailable. Mask skips each Y's width, Renew
   also requires a real Y there. The difference tests the final restriction
   after choosing origins using real returns.
5. **Prior** supplies Whole on Observed and Voters on Generated. **Again** takes
   Renew when available and Prior elsewhere. **Length** does the same for Mask,
   **Keep** for Same. **Next** takes Same by column, otherwise the available
   Voters by column, otherwise Column. **Direct** takes Whole if the literal
   suffix passes back beyond X, otherwise Again.

## Counts

The two primary comparisons are Again against Prior on each task, with the **six
real tokens after X** required exactly. These require at least one position
beyond the original vote, sometimes all six. Keep the original denominator when
there is no answer. Also report how many prompts reach X correctly. Keep offers
of End at short horizons separate. The one-position and full counts, the latter
through six or an earlier End, include every request even when the actual row
ends before the proposed X. Two, three and six require at least that many real
positions left after the projected end of X. Paired differences on six come only
from requests reaching X correctly, with counts of pages gaining and losing
overall.

Count the first real position past both X and the six-position vote with all
positions through it required. For Observed this is simply the first real
position past X. For Generated the `outside` panel has no preagreement at all
(`h+w>=6`). Compare this with the others (`overlap`) and with the case where X
itself crosses the original limit. Compare identity and skipping the same width,
renewal and staying at the old origins, and column choices. Check both answers
being available, the original lead overlap screen and multiword X. A separate
replay varies tie and page counting.

After writing, check the combinations against the **310 million training
positions in introductions**. At correctly reached sites with a further real
token, check X and X followed by that token for absence. Separately require a
known alphabetic follower in an unobserved combination. When six real tokens
follow, check the concatenation of X with all six. These report novelty within
the training material that was available to this writer. The six words alone can
all come from one observation.

## Development evidence

- Of 2,945 Observed requests on 2,632 pages, 2,531 had six remaining real
  positions. Whole, Length, Keep and Again recovered 90, 240, 252 and 253. Again
  gained 19 and lost six against Length. Next got the first position right 1,598
  times against Column's 659.
- Of 19,307 Generated requests, just 4,289 reached X correctly. Of the 15,996
  with room for six real tokens after X, 3,480 reached it. Whole, First, Voters,
  Length, Keep and Again recovered 199, 861, 939, 912, 932 and 936. Only 14
  gains and 17 losses separated Again from Voters. In the 5,032 cases with six
  real positions and no preagreement, Again and Voters got 190 and 189.
- Favoring a familiar suffix even when it covered more than X (Direct) reduced
  six correct to 203 and 622 on these tasks.
