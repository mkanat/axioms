# Space from Reason Alone, §§1–11

This is a formalization of Space From Reason Alone, written in maximum density
by GPT-6.2 Astra.

There are Lean proofs and formalizations of every statement and every component
of every statement, linked from the text.

## Points and differences (§§1–5, 8)

Point variables range over the [existing points][Stage] $U$ of a universe (§8).
Given $x$, another point is any $y\ne x$ ([**Difference**][Pair.distinct]).
Write $xy=\{x,y\}$ for their [pair][Pair] and $E=\{xy\mid x,y\in U,\ x\ne y\}$.
Thus [$xy=yx$][Pair.same_reverse]. Write $e<f$ when $e$ is the
[smaller difference][Ranking.lt] and $e\sim f$ for a [tie in degree][Tied]. From
$x$, comparing $y$ with $z$ means [comparing $xy$ with $xz$][OnScale].

**[Similarity (§1)][Ranking.similarity].** For distinct $x,y,z$,
[exactly one][Compared] of $xy<xz$, $xy\sim xz$, $xz<xy$ holds.

**[Symmetry (§2)][Ranking.symmetry].** On $xy,xz,yz$, both $<$ and $\sim$ are
transitive. These are the [clauses of §2][TriangleSymmetry] for strict chains
and chains of ties under relabeling. Together with trichotomy they imply the
[mixed clause][mixed_of_compared].

**[Comparability (§4)][ScaleLaws.compare].** On a scale with distinct endpoints
$a,z$, [exactly one][Compared] of $e<f$, $e\sim f$, $f<e$ holds for any two
pairs on the scale. Pairs may [include either endpoint][Ranking.covers]. A pair
[ties with itself][Ranking.tiedRefl]. For distinct pairs,
[only the disjoint case goes beyond Similarity][incident_from_similarity].

## Ordering (§§6–9)

**Transitivity (§6).** For any differences $e,f,g$ on the scale,

$$
e<f<g\implies e<g,\qquad e\sim f\sim g\implies e\sim g.
$$

[Strict transitivity][ScaleLaws.strictTrans] ·
[Tie transitivity][ScaleLaws.tieTrans]

The [extension beyond triangles is necessary][Cycle.not_transitive]. For
example, [$ab<ac<ad<ab$][Cycle.pattern] respects
[every triangle's Symmetry][Cycle.triangle] if $bc,bd,cd$ tie above $ab,ac,ad$.

**Ordering (derived).** If $e\sim f<g$, then $g<e$ would give $f<e$, and
$g\sim e$ would give $g\sim f$. [Hence $e<g$][mixed_of_compared]. The
[other mixed chain][Ranking.strictTied] follows by reversal. Thus
[$e\preceq f\iff(e<f\text{ or }e\sim f)$][Ranking.Le] is a total preorder
([reflexivity][Ranking.leRefl], [transitivity][Ranking.leTrans],
[totality][Ranking.leTotal]). Its [tie classes][Ranking.sameDegree_iff] $[e]$
are the degrees of difference, with a
[unique induced linear order][Ranking.uniqueOrdering]
([order on representatives][Ranking.le_congr],
[antisymmetry on classes][Ranking.mutualLe_iff_tied]).

**Universal ordering (§9, derived).** Fix distinct endpoints $a,z$. Every
$x\in U\setminus\{a,z\}$ compares to them by [Similarity][Ranking.similarity].
Including the endpoints (§5), [this scale covers $U$][Ranking.covers]. Its total
preorder therefore [ranks every pair of differences][Ranking.compare] in $E$.

## Comparison patterns (§§9–10)

If [$ab\sim bc\sim ac$][Equilateral],
[none of these differences is strictly greatest][equilateral_no_strict_longest].

For distinct $a,b,c,d$, suppose
[$ab\sim bc\sim ac\sim ad\sim cd<bd$][Diamond.Pattern]. For any pairs $e,f$ of
these points,

$$
e<f\iff e\ne bd\ \land\ f=bd.
$$

[Proof for the named points][Diamond.strict_on_named_points]

The [largest mutually equidistant subsets][Diamond.largestEquidistant] are
$\{a,b,c\}$ and $\{a,c,d\}$.

## Creation by Magnitude (§11)

Given $xy,uv\in E$ with $s=[xy]\ne d=[uv]$, one may
[adjoin a fresh point][CreationByMagnitude] $p$ to $U$, preserving the
[old comparisons][Placement.preservesOrder] and
[recorded excesses][Placement.preservesExcess], with

$$
[xp]=d,\qquad [py]=\operatorname{exc}(\max\{s,d\},\min\{s,d\}).
$$

[Copied degree][Placement.copied] ·
[Excess when $s>d$][Placement.excess_base_over_copy] ·
[Excess when $d>s$][Placement.excess_copy_over_base]

Here $\operatorname{exc}(h,l)$ denotes the [exact excess][Stage.exact] of the
[greater degree over the lesser][Stage.ordered],
[witnessed by $py$ after creation][Placement.remainder].
[Both inputs precede $p$][CreationByMagnitude]. With only $x,y$,
[every pair has degree $[xy]$][onlyEndpoints]. With $x,y,z$,
[the rule can already apply][Triangle.creation_from_triangle] if existing
differences have unequal degrees (§§11.2–11.3).

A triangle can have [side degrees $l<m<h$][Triangle.sideOrder]. The same ranking
admits
[an excess record for $(h,l)$ with result $l$, or one with result $m$][Triangle.alternative_excesses].
[Ordering alone leaves exact excess undetermined][excess_undetermined].

[Stage]: lean/ScaleneSpace/Magnitude.lean#L10
[Pair.distinct]: lean/ScaleneSpace/Comparison.lean#L12
[Pair]: lean/ScaleneSpace/Comparison.lean#L9
[Pair.same_reverse]: lean/ScaleneSpace/Comparison.lean#L19
[Ranking.lt]: lean/ScaleneSpace/Comparison.lean#L94
[Tied]: lean/ScaleneSpace/Comparison.lean#L64
[OnScale]: lean/ScaleneSpace/Comparison.lean#L70
[Ranking.similarity]: lean/ScaleneSpace/Comparison.lean#L98
[Compared]: lean/ScaleneSpace/Comparison.lean#L66
[Ranking.symmetry]: lean/ScaleneSpace/Comparison.lean#L170
[TriangleSymmetry]: lean/ScaleneSpace/Comparison.lean#L143
[mixed_of_compared]: lean/ScaleneSpace/Comparison.lean#L132
[ScaleLaws.compare]: lean/ScaleneSpace/Comparison.lean#L87
[Ranking.covers]: lean/ScaleneSpace/Comparison.lean#L105
[Ranking.tiedRefl]: lean/ScaleneSpace/Comparison.lean#L155
[incident_from_similarity]: lean/ScaleneSpace/Comparison.lean#L78
[ScaleLaws.strictTrans]: lean/ScaleneSpace/Comparison.lean#L88
[ScaleLaws.tieTrans]: lean/ScaleneSpace/Comparison.lean#L90
[Cycle.not_transitive]: lean/ScaleneSpace/Examples.lean#L248
[Cycle.pattern]: lean/ScaleneSpace/Examples.lean#L212
[Cycle.triangle]: lean/ScaleneSpace/Examples.lean#L242
[Ranking.strictTied]: lean/ScaleneSpace/Comparison.lean#L164
[Ranking.Le]: lean/ScaleneSpace/Comparison.lean#L175
[Ranking.leRefl]: lean/ScaleneSpace/Comparison.lean#L177
[Ranking.leTrans]: lean/ScaleneSpace/Comparison.lean#L185
[Ranking.leTotal]: lean/ScaleneSpace/Comparison.lean#L179
[Ranking.sameDegree_iff]: lean/ScaleneSpace/Comparison.lean#L217
[Ranking.uniqueOrdering]: lean/ScaleneSpace/Comparison.lean#L193
[Ranking.le_congr]: lean/ScaleneSpace/Comparison.lean#L233
[Ranking.mutualLe_iff_tied]: lean/ScaleneSpace/Comparison.lean#L207
[Ranking.compare]: lean/ScaleneSpace/Comparison.lean#L108
[Equilateral]: lean/ScaleneSpace/Examples.lean#L9
[equilateral_no_strict_longest]: lean/ScaleneSpace/Examples.lean#L16
[Diamond.Pattern]: lean/ScaleneSpace/Examples.lean#L53
[Diamond.strict_on_named_points]: lean/ScaleneSpace/Examples.lean#L142
[Diamond.largestEquidistant]: lean/ScaleneSpace/Examples.lean#L153
[CreationByMagnitude]: lean/ScaleneSpace/Magnitude.lean#L39
[Placement.preservesOrder]: lean/ScaleneSpace/Magnitude.lean#L31
[Placement.preservesExcess]: lean/ScaleneSpace/Magnitude.lean#L32
[Placement.copied]: lean/ScaleneSpace/Magnitude.lean#L33
[Placement.excess_base_over_copy]: lean/ScaleneSpace/Magnitude.lean#L53
[Placement.excess_copy_over_base]: lean/ScaleneSpace/Magnitude.lean#L60
[Stage.exact]: lean/ScaleneSpace/Magnitude.lean#L15
[Stage.ordered]: lean/ScaleneSpace/Magnitude.lean#L12
[Placement.remainder]: lean/ScaleneSpace/Magnitude.lean#L34
[onlyEndpoints]: lean/ScaleneSpace/Magnitude.lean#L70
[Triangle.creation_from_triangle]: lean/ScaleneSpace/Examples.lean#L272
[Triangle.sideOrder]: lean/ScaleneSpace/Examples.lean#L304
[Triangle.alternative_excesses]: lean/ScaleneSpace/Examples.lean#L307
[excess_undetermined]: lean/ScaleneSpace/Magnitude.lean#L90
