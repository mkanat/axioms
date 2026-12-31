# Can several origins supply a single roster?

Many changes to a lone vote proved harmful. In
[checking both endpoints](reciprocal.md) on calibration and development, a
particularly useful second perspective was how far the two openings agree from
Start. In calibration, among the free visible openings, this alone added 1,118
reciprocal correspondences of which 1,113 were right. Even if a later
perspective is weaker, it may cover cases the first one leaves out.

This experiment combines those observations into a roster. Start with no
reserved rows. Under each orientation take every pair independently chosen as a
unique winner by both sides, provided **both rows are still free**. Reserve them
for the rest of the experiment. The original choices include the whole field at
every step. Do not search again after removing accepted pages. Each confirmation
must survive competition with all the earlier winners.

Use the following orders, specified after observing the single-step checks and
before trying these sequences.

1. `main` starts with `places`. It then uses `start`, `numbers`, `uppercase`,
   `bag`, `single`, `same_order`, `seldom` and `pair` in that order. The
   opening, number and capital tests cannot confirm anything in the hidden case.
2. `reverse` uses the same considerations in reverse order after `places`,
   preserving the same initial assignments.
3. `start_first` gives `start` the first choice, followed by `places` and all
   remaining methods in the original order.

These orders put orientations with good calibration precision first, late or
ahead of the original choice. No one order follows from the paper. For each
stage report the number of newly reserved rows and how often they are correct.
Also show the score when every unpaired question keeps its original `places`
choice, including ties and abstentions. Consider both directions on the entire
unpaired pool, measuring the current split only.

After the main order, try **one more** perspective from each of the two
experiments on exchanges. Use each independently to see whether it still finds
useful additions among the openings left after such a strong literal control.
Use the same conditions as before. The primary checks are the final literal
roster and the increment from `local` over that roster on visible Simple
questions. Include rotated partners and the simpler changes of literal
perspective for comparison. The number of opportunities can be very small.

For training, use the same literal order with no further exchange-derived
choices. As with the original [exports](direct.md), the file made available for
the [writing experiment](../write/design.md) filters to the same-title cohort
**after** all decisions have been made. Its first four fields are the ordinary
row, chosen Simple row or −1, and two flags for an accepted unique reciprocal
pair. The fifth flag indicates that the pair was an original strict choice. The
full evaluation still charges choices outside the cohort.
