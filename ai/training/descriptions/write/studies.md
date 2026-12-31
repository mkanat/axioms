# Decisions and when they were made

All experiments use the same
[paired English source](../../corpus/descriptions/files.md). Training supplies
two token rows per article and the fact that they belong together. This is
already information about a correspondence. The writer receives no predefined
correspondence between positions, dictionary, subject labels, language rules,
titles, links or external facts. The supplied paragraph is an entire first
paragraph and can have several conventional sentences.

The calculations use observed positions, displacements, intersections, counts
and substitutions of Collections as suggested by
[Similarity from Symbols](../../../symbols.md). We chose the search bounds,
thresholds, tie rules and comparisons. These choices are experimental.

## Sequence

1. The [initial plan](plan.md) addressed whole writing, continuation and
   differences between visible and prior positions. The
   [concrete rules](decisions.md) were set before development scores.
   [Design digests](design.sha256) identify the implementation including the
   common position reader. A data audit found embedded styles. The full study,
   including preparation of training evidence, uses the cleaned descriptions.
2. The [size comparison](size.md) and [measurement digests](measures.sha256)
   cover the original comparisons. The primary contrast remains `repeated`
   against `shared`, using **exact whole answers through End on paired blank
   prompts**. The separate continuation trial uses all nonempty cuts. Its first
   and whole scores include End, and we also report nonfinal cuts separately.
3. The [iterative alignment study](again/plan.md) followed a small rehearsal and
   preceded scoring the full development set. The rehearsal used the first
   75,000 training articles and first 1,000 development articles. The article
   order overrepresents titles opening with numbers and the rehearsal selected
   no final method. [Its digest](again/initial.sha256) records the plan.
4. The [breadth study](breadth/plan.md) followed the original development
   results. We tried combinations and changes of origin in that study and
   selected within it. The [record](breadth/initial.sha256) precedes the full
   breadth run. Highest exact recovery won, ties by next Mass and then label.
   This was applied separately to blank prompts and visible openings. The
   [resulting methods](breadth/choices.tsv) stay fixed. A prefix trial supplies
   actual earlier words. It does not imply that starting with the blank winner
   and giving its output to the prefix winner automatically preserves those
   decisions.
5. The [direction comparison](direction/plan.md) and
   [availability diagnostic](support/plan.md) followed the original results and
   a rehearsal of the breadth study. They use the original and two-flank pools
   without changing the selections. See the
   [direction](direction/initial.sha256) and
   [availability](support/initial.sha256) files. Only the latter reads the
   targets to measure potential positions.
6. After the direction and availability development results, the
   [handoff check](direction/handoffs.md) asked where in observed short rows the
   new proposals were supported. The [record](direction/handoffs.sha256) covers
   that check. The [two-source experiment](combine/plan.md) separately asked
   whether two transfers deliver a correct answer no single retained source
   could supply, even allowing every disjoint subset of permitted exchanges. Its
   [initial digest](combine/initial.sha256) identifies the plan. These are
   follow-ups. Keep all earlier methods in the evaluation.
7. The [independent audit](verify/README.md) has separate plans and records. Its
   checks of positions, returns and receipts can be performed without using
   reference descriptions. An additional [assessment](../checks/) covers
   exposure to previously seen text, direct controls on the prompt, resuming
   from written positions and blind assessment of Meaning.

## Selection

The [breadth table](results/dev/breadth.blank.scores.tsv) favored
`linked_positions` for blank writing. Retain the extended set of training
paragraphs and allow the two immediate flanks to license a transfer. Count a
broken position when its Mass occurs in the proposed description and
corresponding **training** paragraph but nowhere in the supplied paragraph. Keep
candidates with the fewest breaks. Vote for each candidate once per agreeing
paragraph position, including its original shared run and extra agreements.
`linked_positions_raw` applies this to the original short rows.

The [prefix table](results/dev/breadth.prefix.scores.tsv) favored `tail` for
supplied nonempty openings. Use the same extended set and transferred proposals.
Keep those beginning with all supplied words. If none qualify, move the origin
to the longest ending of those words appearing inside any proposal. Prefer an
alignment at the same distance from Start on ties. Let each remaining page
contribute one vote for what follows, through End. Without such a site use the
literal fallback. `tail_raw` uses the original short rows. In each mode the
matched raw comparison also won over other methods restricted to that kind of
direct retrieval in the breadth study.

## Interpretation

Both outcomes were chosen on development. Use the held-out sample for
independent comparisons. Repeated wording, recurring page structures,
near-duplicate introductory passages and many cuts per page all introduce
dependence. We report raw counts, paired gains and losses, and concentration
checks. Treating all cuts as independent trials would exaggerate the evidence.

The digest files identify the bytes used. They are local records. The original
design, the later development choices and the follow-ups have different
evidential roles. The main answer, all continuations and all supplementary
replies must be sealed on the held-out split before using its reference
descriptions for scoring. Prefix requests are generated only after all held-out
blank ledgers are sealed. The [reproduction instructions](reproduce.md) specify
the order.
