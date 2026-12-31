# Reading the count tables

All numbers come from the [fixed study](../plan.md). Each line has
space-separated fields, with its header at the top of the table. Subsets can
overlap. Keep the groups separate. For a one-word or multiword term X, a direct
alternative is an observed exchange. An indirect alternative has at least one
qualifying shared substitute and no observed exchange.

## Exposure

[Training](training.txt) starts with the count of matched paragraph rows.
`possible` counts differing occupants between two matching words on either side.
`unique` also requires those exterior words to identify exactly one interval in
each paragraph. `compatible` excludes overlap or crossing. `observed` summarizes
retained changes by spelling, position and extent of change elsewhere. `screen`
gives one reason per exclusion, taking numeral pairs, any other digit, identical
after case folding, too short, shared words and other nonalphabetic spellings in
that order.

In the coverage tables, `words` counts distinct terms participating in pairs of
that group. The **group** called `words` restricts both to one word. `repeated`
requires at least two supporting pages for a direct pair, or two different
intermediaries for an indirect pair. The groups `four` and `eight` use higher
thresholds. `reciprocal` requires each direction to have a distinct page, on
both arms for an indirect pair. `exposed` means both terms have ordinary samples
left after common articles have been removed. `signed` and `neighbors` report at
least one shared signed position or pair of immediate neighbors. `removed` means
at least one article was excluded.

## Meaning checks

The files ending in `choices.txt` compare two alternatives of X with opposite
labels. `heads` counts distinct X. The raw wins, ties and losses sum to
`comparisons`. For each X separately, add wins and half the ties, then divide by
that X's comparison count. `per_head_pct` gives the mean of those fractions as a
percentage. `up_vs_signed` and `down_vs_signed` count improved and worsened X's
by those fractions.

Files ending in `open.txt` check one preferred partner per X. `total` counts X's
with any option. `answered` requires a unique positive leader. `covered`
requires an independent label for that choice. Missing evidence contributes
neither a yes nor a no. The `multiple` groups require at least two possible
partners. Only test destinations can have `fresh` results, requiring an
unanswered comparison in the development reference data.

- In [direct dictionary comparisons](dictionary.arcs.choices.txt) and
  [direct open choices](dictionary.arcs.open.txt), `pages` counts articles and
  `changes` counts occurrences. `variety` and `inner` count distinct four-word
  or two-word exteriors, capped at the article count. `forward` and `backward`
  count pages with X as the earlier or later form. `weaker` counts disjoint
  pairs of opposite directions. `both_orders` uses the full article count only
  if this is possible. `separate` additionally requires opposing observations
  with no shared exterior word. `single` requires the rest of the paragraph to
  match exactly. `fixed` and `shifted` compare distance from Start. `lower` and
  `caps` restrict both terms to lowercase or uppercase initials respectively.
- In [indirect comparisons](dictionary.pathways.choices.txt) and
  [indirect open choices](dictionary.pathways.open.txt), `third` counts
  intermediaries. `strongest` takes the largest of the smaller arm counts.
  `chain` counts intermediaries on X → Z → Y and `reverse` on Y → Z → X. `merge`
  requires a common later term and `split` a common earlier one. `strict_arms`
  requires strict separation on both arms. `mutual` requires all four directions
  with separate witnesses.
- Controls use ordinary pages only. `frequency` is the alternative's total
  article count. `signed` counts common pairs of word and offset. `plain`
  ignores offset, while `reflected` reverses its sign in just one sample.
  `neighbors` and `outer` count shared two-word exteriors at distance one and
  two respectively. `flipped` interchanges the immediate neighbors in one
  sample.

`one_sense` requires both labels from one outgoing sense. `literal` requires
both directed links to have source markers. `one_definition` combines that
single sense with an identical source definition address for the two markers.
`replicated` is the destination check requiring at least two eligible witnessing
articles for each of the three terms.

`freq2` matches positive ordinary partner frequencies within twofold.
`freq_signed2` adds the same requirement for signed support. `degree2` matches
the number of alternative partners or potential intermediaries. `degree_freq2`
matches both this opportunity and ordinary frequency. `full_samples` requires
both partners on at least 64 pages before common articles are dropped.
`full_without_removal` requires 64 per term including X after removal.
`full_degree2` adds the degree check. `same_support` gives both candidates equal
primary support. `disjoint` uses each term only once.

## Writing

In each `writing.txt`, the unit is the marked exchange. `n` includes all
eligible sites in the stated group. `issued` counts nonempty answers, `first`
successful initial words, `width` correct numbers of words, and `exact` complete
correct replacements after folding case. Each method has an explicit baseline.
`changed` includes any unequal reply, including a change in abstention. `gains`
and `losses` count exact responses only the method or only the baseline got
right. Count article and source-spelling directions by summing the
exact-response difference within each. The concentration check drops the ten
starting terms with largest positive net gains, or all that helped if fewer. The
extreme word columns report a single source term's largest and smallest net
contributions.

The principal direct comparison uses `common` and `ranked`. Other methods with
the same coverage are `near` with two adjacent positions, `wrong` with signs
reversed, `all_plain` ignoring position within the four-word exterior, and
`all_columns` allowing different rows to furnish evidence. `both` and `together`
abstain on ties. `forward_first` and `aligned_first` repeat the first comparison
using only forward exchanges. The name suffix denotes a fixed tie choice. The
forward methods without that suffix abstain on tied support.

The indirect comparison uses `bridge_first` for intermediary count,
`joint_first` for agreement with a single ordinary occurrence before
intermediary count, and `swapped_first` for the reflected check. `retry`
consults indirect proposals only on an abstention by the forward `aligned` rule,
requiring an untied decision with two intermediaries.

`unseen` excludes any directly observed pair, while `path` further requires an
indirect link to the correct answer. These group restrictions use the answer at
evaluation. The writer always receives only X and its four outside positions.
`new_neighbors` excludes an immediate exterior pair already seen at any exchange
involving X. `later_clear` keeps versions from 2024 onward clear of the
full-paragraph repetition screen. `first_source` and `first_page` use the first
occurrence in file order.

## Pair assignment and return to ordinary positions

In `assignment.txt` and `transfer.txt`, each question involves a pair of
articles. `pct` gives half credit for ties. Pairwise comparisons count any
improvement or worsening, including a move to or from a tie. A method can gain
half a point or a whole point.

- `assignment.txt` contrasts two mappings between the original and replacement
  terms. `two` or `four` indicates how many exterior positions are common.
  `balanced` requires both possibilities to have equal letter and length
  support. `unknown` includes a term outside the training inventory. `absent`
  requires all terms in the inventory with no direct exchange under either
  mapping. `direct` requires at least one such link.
- `transfer.txt` contrasts two mappings between original terms and sites on
  unchanged articles. `words` and `preferred_donors` count distinct source terms
  and their exchange-preferred partners throughout, even in control rows.
  `fresh` rules out prior exposure of either source to any of the four signed
  outer positions. `new_words` rules out those exterior words at any of the four
  offsets. `known_words` requires the exterior words to occur somewhere in the
  position vocabulary. `unique` in either assignment study rules out reuse of
  any of the four spellings.
- `own` uses the original terms' signed positions on ordinary pages. `edits`
  uses the original terms' exchange positions. `transfer` uses signed positions
  of exchange-preferred partners on independent ordinary articles. `ordinary`
  and `prevalent` choose partners by signed agreement or overall prevalence.
  `other_separate` and `prevalent_separate` require a changed partner and the
  same spelling screens for the rival assignment. `own_first` breaks ties in
  `own` by `transfer`. `local` uses `own`, then `edits`, then the original's
  ordinary evidence anywhere in the four columns. Names with `then` add a tie
  decision. `both` in a method name requires each site to support the chosen
  assignment separately.
