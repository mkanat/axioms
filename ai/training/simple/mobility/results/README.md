# Tables for the interval experiments

The [reader](../measuring.md) describes which observations each rule receives.
[Replay commands](../reproduce.md) rebuild the full ledgers. Each file here is a
UTF-8 tab-separated table with a header. The columns `titles` and `split`
distinguish the two [cohorts and partitions](../../../corpus/simple/plan.md). No
file pools their outcomes.

## Training and independent evidence

- [Recovery](recovery.tsv) includes the number of correctly matched article
  pairs, published exchanges, and supporting observations on the correct
  subjects. The control uses the same selected ordinary pages with their true
  Simple accounts. For a round-specific row the intersection requires first
  publication in that round under both procedures.
- [Position controls](positions.tsv) test both assignments of two exchange
  partners. `forward` counts pages containing ordinary X and Simple Y. `proper`
  further requires uniqueness and reciprocal absence, still ignoring exact
  placement. The remaining rules compare sets of two-sided positions on
  [disjoint pages for each X, Y](../corroborate.md).
- [Shared exclusions](disjoint.tsv) remove the same subjects for all four
  candidates. `direction=back` uses X in Simple and Y in ordinary English.
  `shared` counts common frames, `fresh` erases those seen on any removed page,
  `reversed` exchanges the sides of the frame, and `opposite` exchanges sides
  and erases the corresponding frames. `covered` requires at least one available
  frame for every term. See the [common control](../shared.md).
- The pending lexical tables have these fields. `words.tsv` counts every
  eligible link, including those with neither headword available. Synonyms count
  in either direction. `direct` and `inverse` show the two synonym directions
  and can overlap. `any_main` counts at least one of the named relationships.
  `any_link` also accepts any other reported relation. `switched.tsv` counts
  **two** links per question on each side. More recorded links of a given kind
  wins the assignment. These files use the
  [independent lexical check](../words.md).

## Position questions

- [Opportunities](opportunities.tsv) counts X, Y, both, neither, and blank
  second accounts by eligible ordinary article and proposed exchange. An article
  can enter many questions.
- [Ranks](ranks.tsv) scores the differences between the two articles using the
  same pair of spellings. [Rivals](rivals.tsv) scores
  [two different alternative wordings](../rivals.md) when the Simple author used
  neither instance of X. `share` gives half credit for measured equality
  (`ties`) and unavailable evidence (`missing`). `macro` uses equal weight per
  observed exchange or, for rivals, per X. `better` and `worse` compare each
  method to Joint (for rivals, `joint-dropped`) on the very same assignments.
- [Eligibility](eligibility.tsv) records positions offered and articles changed.
  For the separate rival question the counts are opportunities, article-with-X
  units and two-article assignments, with no editing action. For the local
  editor it counts admissions before selecting one per page.

## Construction checks

- [Changes](changes.tsv) gives the four nonblank outcomes, exact placement of Y
  or the original X at the nearest two neighbors or in wider contexts, and
  complete paragraph matches. `max_link` and `max_frame` count how many articles
  contribute to the largest exchange or neighbor pair.
- [Policy differences](policy.tsv) compare Joint with other procedures on the
  union of the articles they touched. Positive net differences favor Joint.
  [Concentration](concentration.tsv) restricts repeated exchanges and neighbor
  pairs. [Coverage](coverage.tsv) compares at the same number of changes or on
  the same article IDs. See the [sampling rules](../concentration.md).
- [Local](local.tsv), [local coverage](local-coverage.tsv) and
  [complete matches](complete.tsv) repeat those checks for the
  [literal placement screen](../local.md).
- [Simultaneous](simultaneous.tsv) distinguishes single changes from multiple
  separated changes in one introduction. `all_y` counts pages on which every
  change gained Y alone. `all_near` requires every new placement between both of
  its original neighbors.
- [Coupled](coupled.tsv) compares changes on
  [immediately touching pieces](../repair.md). The first eight fields identify
  the sample and its number of pages and intervals, followed by the number of
  distinct changes and all opportunities. `chosen` uses only the single primary
  action per page. `accepted` also includes the other admissions. Presence
  somewhere, two neighbors, up to six neighbors and complete paragraphs each
  have four columns. The first two are the hit counts. Wins and losses count
  only cases where exactly one of the joint writing and its alternative was
  present.

The [blind local readings](../blind/README.md),
[comparison between editors](../blind/editors/README.md) and
[completion study](../transfer/README.md) use separate tables beside their
descriptions.
