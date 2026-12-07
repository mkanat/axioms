# Space from Reason Alone, §§1–11

## Points and differences (§§1–5, 8)

Point variables range over the existing points $U$ of a universe (§8). Given
$x$, another point is any $y\ne x$ (**Difference**). Write $xy=\{x,y\}$ for
their pair and $E=\{xy\mid x,y\in U,\ x\ne y\}$. Thus $xy=yx$. Write $e<f$ when
$e$ is the smaller difference and $e\sim f$ for a tie in degree. From $x$,
comparing $y$ with $z$ means comparing $xy$ with $xz$.

**Similarity (§1).** For distinct $x,y,z$, exactly one of $xy<xz$, $xy\sim xz$,
$xz<xy$ holds.

**Symmetry (§2).** On $xy,xz,yz$, both $<$ and $\sim$ are transitive. These are
the clauses of §2 for strict chains and chains of ties under relabeling.
Together with trichotomy they imply the mixed clause.

**Comparability (§4).** On a scale with distinct endpoints $a,z$, exactly one of
$e<f$, $e\sim f$, $f<e$ holds for any two pairs on the scale. Pairs may include
either endpoint. A pair ties with itself. For distinct pairs, only the disjoint
case goes beyond Similarity.

## Ordering (§§6–9)

**Transitivity (§6).** For any differences $e,f,g$ on the scale,

$$
e<f<g\implies e<g,\qquad e\sim f\sim g\implies e\sim g.
$$

The extension beyond triangles is necessary. For example, $ab<ac<ad<ab$ respects
every triangle's Symmetry if $bc,bd,cd$ tie above $ab,ac,ad$.

**Ordering (derived).** If $e\sim f<g$, then $g<e$ would give $f<e$, and
$g\sim e$ would give $g\sim f$. Hence $e<g$. The other mixed chain follows by
reversal. Thus $e\preceq f\iff(e<f\text{ or }e\sim f)$ is a total preorder. Its
tie classes $[e]$ are the degrees of difference, with a unique induced linear
order.

**Universal ordering (§9, derived).** Fix distinct endpoints $a,z$. Every
$x\in U\setminus\{a,z\}$ compares to them by Similarity. Including the endpoints
(§5), this scale covers $U$. Its total preorder therefore ranks every pair of
differences in $E$.

## Comparison patterns (§§9–10)

If $ab\sim bc\sim ac$, none of these differences is strictly greatest.

For distinct $a,b,c,d$, suppose $ab\sim bc\sim ac\sim ad\sim cd<bd$. For any
pairs $e,f$ of these points,

$$
e<f\iff e\ne bd\ \land\ f=bd.
$$

The largest mutually equidistant subsets are $\{a,b,c\}$ and $\{a,c,d\}$.

## Creation by Magnitude (§11)

Given $xy,uv\in E$ with $s=[xy]\ne d=[uv]$, one may adjoin a fresh point $p$ to
$U$, preserving the old comparisons and recorded excesses, with

$$
[xp]=d,\qquad [py]=\operatorname{exc}(\max\{s,d\},\min\{s,d\}).
$$

Here $\operatorname{exc}(h,l)$ denotes the exact excess of the greater degree
over the lesser, witnessed by $py$ after creation. Both inputs precede $p$. With
only $x,y$, every pair has degree $[xy]$. With $x,y,z$, the rule can already
apply if existing differences have unequal degrees (§§11.2–11.3).

A triangle can have side degrees $l<m<h$. The same ranking admits an excess
record for $(h,l)$ with result $l$, or one with result $m$. Ordering alone
leaves exact excess undetermined.
