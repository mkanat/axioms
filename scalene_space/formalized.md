# Space from Reason Alone, §§1–12

This is a formalization of Space From Reason Alone, written in maximum density
by GPT-6.2 Astra.

There are Lean proofs and formalizations of every statement in §§1–11, linked
from the text.

That coverage applies to the [earlier formalization].

## Observer and points (§§1–3)

**Existence.** The Observer exists. Its decisions take effect as it makes them.
The paper calls a freely chosen decision an axiom. Write $U$ for the points
existing together at a given decision. Initially $U$ is empty.

**Entities.** A point distinct from the Observer may exist. Point names are
labels. The initial description assigns no spatial or physical attributes to the
Observer or the points.

**Creation.** The Observer can decide that a point exists. Creating $x$ changes
$U$ to $U\cup\{x\}$.

**Difference.** Distinct points may coexist. Creating another point means that
$x$ is distinct from each point already in $U$ (Point Difference).

**No Imaginary Points (§8).** Point variables range over $U$. A difference $xy$
may be used once its distinct endpoints $x,y$ exist. A lone point supplies no
difference. A lone difference supplies no comparison.

## Similarity and comparison (§§4–7)

**Similarity.** When comparing distinct $y,z$ from a third point $x$, the
Observer may decide that $x$ is more like $y$, equally different from both, or
more like $z$. In order, write these outcomes $xy<xz$, $xy\sim xz$, and $xz<xy$.
Here $xy$ denotes the difference of $x$ from $y$, and $\sim$ denotes equality of
degree.

**Comparability of Difference.** Only distinct point differences are compared.
Their endpoints may overlap or be disjoint. For such $e,f$, exactly one of
$e<f$, $e\sim f$, $f<e$ holds.

**Universal Similarity.** For any distinct $x,y,z$, apply Comparability to
$xy,xz$. This gives Similarity at each point of every triple in $U$. Points
compared in such a judgment belong to the same universe.

**Symmetry.** A point difference has the same degree viewed from either
endpoint.

## Transitivity and Ordering (§§8–10)

**Transitivity.** For pairwise distinct point differences $e,f,g$,

$$
e<f<g\implies e<g,\qquad e\sim f\sim g\implies e\sim g.
$$

The mixed clauses follow. If $e\sim f<g$, then $g<e$ would give $f<e$, and
$g\sim e$ would give $g\sim f$. Hence $e<g$. Reversing the order gives
$e<f\sim g\implies e<g$.

**Ordering.** The degree class of $e$ consists of $e$ and the differences tied
to it. Tie transitivity makes these classes disjoint or identical. The mixed
clauses make $<$ independent of representatives. Comparability and transitivity
give a strict total order on the classes. Thus $<$ is a strict weak order on the
differences, uniquely determined by their comparisons. For distinct items $e,f$,
write $e\preceq f$ when they share a rank or $e$ ranks below $f$.

After Symmetry, the comparisons in Figure 5 give $ab<az<bz<ab$. Transitivity
excludes this cycle. The §7 example gives $ab<az\sim bz$.

**Comparison patterns (§§9–10).** An equidistant triple $ab\sim bc\sim ac$ has
no strictly greatest side. In a straight-line drawing of distinct points, the
outer endpoints give a strictly greatest side.

For distinct $a,b,c,d$ with $ab\sim bc\sim ac\sim ad\sim cd<bd$, the equidistant
triples are $a,b,c$ and $a,c,d$. The flat and folded drawings have the same
ranking and the same equidistant subsets. A test based on reflection can count
only existing points with the specified pair of degrees. Dimension and Euclidean
embedding are interpretations of these comparisons.

## Difference of Differences (§11)

**Gap.** Each unordered pair of existing point differences $e,f$ of unequal
degree has a gap $g(e,f)$. Rank gaps with one another and with point differences
in the same strict weak order. Tied inputs have no gap between them.

**Smaller than the whole (§11.1).** If $e<h$, then $g(e,h)<h$. This is a
restriction on Gap. Existence, symmetry and comparability alone permit
$g(e,h)\sim h$.

**Complementarity (§11.2).** For $e<h$ and $f<h$,

$$
g(e,h)\mathrel{\diamond} f \iff g(f,h)\mathrel{\diamond} e
\qquad(\diamond\in\{<,\sim,>\}).
$$

Interchanging $e,f$ gives each converse. The $>$ case follows from the other
cases by trichotomy.

**Gaps and ordering (§11.3).** If $e<f<h$, then $g(e,f)<g(e,h)$ and
$g(f,h)<g(e,h)$. Without this axiom all gaps on the triple could tie below $e$,
satisfying §11.1, §11.2 and Transitivity.

**Combined gaps (§11.4).** Take existing point differences $a<b<c$ and $x<y<z$.
Pair $g(a,b),g(b,c)$ with $g(x,y),g(y,z)$ in either order. A shared step
contributes its recorded rank to both splits. If both pairs have matching ranks,
the wholes have the same rank. If each step of $g(a,c)$ is at most its partner
in rank and at least one is strictly smaller, then $g(a,c)<g(x,z)$.

For $a<b<c<d$, the splits of $g(a,c)$ and $g(b,d)$ share the step $g(b,c)$. Only
the outer steps need comparing. By trichotomy,

$$
g(a,b)\mathrel{\diamond}g(c,d)
\iff g(a,c)\mathrel{\diamond}g(b,d)
\qquad(\diamond\in\{<,\sim,>\}).
$$

For $a<b<c<d<e$, if $g(a,b)\sim g(d,e)$ and $g(b,c)\sim g(c,d)$, the reversed
pairing gives $g(a,c)\sim g(c,e)$.

**Decision order (§11.5).** Create the point. Decide its similarities and rank
its differences consistently with the existing differences and recorded gaps.
Once their unequal inputs exist and are ranked, decide the ranks of the new
gaps, preserving earlier comparisons and satisfying the applicable axioms.

**Scalene triangle.** Let $s<m<h$ be its side differences and write $p=g(s,m)$,
$q=g(s,h)$, $r=g(m,h)$. The only split is $s<m<h$, so §11.4 adds no constraint.
The complete rankings on this triangle are exactly the strict weak orders
extending

$$
p<m,\qquad p<q<h,\qquad r<q,\qquad
(q\mathrel{\diamond}m \iff r\mathrel{\diamond}s)
\quad(\diamond\in\{<,\sim,>\}).
$$

If $r<s$, then $q<m$. When $s<q$, insert $p$ anywhere below $q$ relative to
$r<s$, allowing ties. When $q\sim s$ or $q<s$, only the comparison of $p$ with
$r$ remains free in each case. Exchanging $s,r$ and $m,q$ gives the rankings
with $s<r$. If $r\sim s$, then $q\sim m$, and only the comparison of $p$ with
$s$ remains free.

## Triangle Inequality (§12)

**Triangle Inequality.** For distinct $a,b,c$ with $ab\not\sim ac$,

$$
g(ab,ac)\preceq bc.
$$

**Arbitrary starting triple.** Name its distinct sides $s,m,h$ in rank order,
allowing ties. Up to relabeling these are all cases.

| Side ranking    | Triangle Inequality                                                                     |
| --------------- | --------------------------------------------------------------------------------------- |
| $s\sim m\sim h$ | No gap is defined.                                                                      |
| $s\sim m<h$     | $g(s,h)\preceq m$ and $g(m,h)\preceq s$. Complementarity makes these bounds equivalent. |
| $s<m\sim h$     | $g(s,m)\preceq h$ and $g(s,h)\preceq m$ both follow from §11.1.                         |
| $s<m<h$         | $p\preceq h$ follows from $p<m<h$. Complementarity gives $q\preceq m\iff r\preceq s$.   |

**Tied inputs.** If a gap is defined on the degrees of its inputs, replacing a
side by a tied side preserves the gap's rank by definition. If gaps are indexed
by pairs of _point differences_, §§11–12 alone allow $g(s,h)<g(m,h)<s\sim m<h$.
Both gaps satisfy the triangle bound, and both compare equally to the shorter
sides as Complementarity requires. There are too few distinct side degrees for
§11.3 or §11.4 to impose another comparison.

Section 12 is independent of §11. In the scalene case §11 permits
$p\sim s<r<m<q<h$, which violates $r\preceq s$.

**A consistent creation.** Choose an existing side $h$ of greatest degree at a
finite stage containing a side. Create $p$. For every old point $x$, give $px$
the degree of $h$. For each old side $e<h$, give $g(e,px)$ the rank of $g(e,h)$.
Every new instance of a gap rule then uses the ranks for $h$. In a new triangle
the old side either ties with both new sides or is strictly smaller. In the
latter case §11.1 puts each gap below the opposite new side.

**Construction goal.** For each starting triple allowed by §§1–12, exhibit a
sequence of creations yielding a spatial frame while preserving the triple's
existing comparisons of side degrees and gaps.

[earlier formalization]: https://github.com/mkanat/axioms/blob/e992c77114f866c2e330c6d80551e7c1d4e6ac30/scalene_space/formalized.md
