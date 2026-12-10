# Space from Reason Alone, §§1–18

This is a formalization of Space From Reason Alone, written in maximum density
by GPT-6.2 Astra.

## Observer and points (§§1–3, 8)

**Existence.** The Observer exists without physical attributes. Its only ability
is to make decisions, which take effect when made.

**Entities, Creation, and Difference.** Initially there are no points. The
Observer may create a point distinct from itself and every existing point.
Points have no intrinsic attributes. Their names are labels.

**No Imaginary Points.** Point variables range over points existing together at
the current decision. For distinct points $x,y$, write $xy$ for the difference
of $x$ from $y$.

## Comparison and Ordering (§§4–10)

**Comparability of Difference.** Only distinct items may be compared. For any
distinct point differences $e,f$, the Observer decides exactly one of $e<f$,
$e\sim f$, $f<e$, with $\sim$ denoting equality of degree.

**Similarity and Universal Similarity (from Comparability).** For any distinct
$x,y,z$, compare $xy$ with $xz$. If $xy<xz$, then $x$ is more like $y$ than $z$.
If $xy\sim xz$, then $x$ is equally like both.

**Symmetry.** Reversing the endpoints of a point difference preserves its
degree.

**Transitivity.** For pairwise distinct point differences $e,f,h$,

$$
e<f<h\implies e<h,\qquad e\sim f\sim h\implies e\sim h.
$$

**Ordering (derived).** Comparability and Transitivity give a unique strict
total order on the classes of tied differences, hence a strict weak order on the
differences.

**Euclidean interpretation (§§9–10).** A ranking can exclude collinearity while
leaving the dimension spanned by the points undetermined.

## Difference of Differences (§11)

**Gap.** The gap $g(e,f)$ exists exactly for point differences $e,f$ of unequal
degree. It is unchanged by exchanging its inputs. Gaps and point differences
share the Ordering. The rank of a gap depends only on its input degrees.

**Smaller than the whole (§11.1).** If $e<h$, then $g(e,h)<h$.

**Complementarity (§11.2).** If $e<h$ and $f<h$, comparing $g(e,h)$ with $f$
gives the same outcome as comparing $g(f,h)$ with $e$.

**Gaps and ordering (§11.3).** If $e<f<h$, then $g(e,f)<g(e,h)$ and
$g(f,h)<g(e,h)$.

**Combined gaps (§11.4).** For $a<b<c$, the steps of $g(a,c)$ through $b$ are
$g(a,b)$ and $g(b,c)$. Pair the steps of any two such splits in either order. If
each step of the first ranks at most as high as its partner, the first whole
ranks at most as high as the second, with equality exactly when both pairs match
in rank.

**Decision order (§11.5).** Create the point, rank its new point differences,
then rank the resulting gaps. Each decision extends the existing Ordering
subject to the applicable axioms.

## Triangle Inequality (§12)

**Triangle Inequality.** For distinct points $x,y,z$ with $xy\not\sim xz$, the
gap $g(xy,xz)$ ranks at most as high as $yz$.

## From a point to a ruler (§§13–17)

**Betweenness.** For distinct $x,y,z$, $y$ is between $x$ and $z$ exactly when
$xy<xz$ and $g(xz,xy)\sim yz$. The endpoints are interchangeable. By §11.1,
$yz<xz$, and by §11.2, $g(xz,yz)\sim xy$.

**Straightness and line.** A triple is straight when one point is between the
others. A set of existing points is a line when every triple of distinct points
in it is straight.

**Midpoint.** A point $y$ is a midpoint of $x,z$ when $y$ is between $x$ and $z$
and $xy\sim yz$.

**First midpoint and unit.** Create $a$ as the initial reference frame, then
create $b$, then $c$. Choose $ab\sim bc<ac$. The gaps $g(ac,ab)$ and $g(ac,bc)$
have the same rank by substitution. That rank is below $ac$ by §11.1 and at most
that of $bc$ by §12. Thus $g(ac,ab)<bc$ or $g(ac,ab)\sim bc$. Choose the tie.
Then $b$ is between $a$ and $c$, and $ab\sim bc$ makes $b$ a midpoint. Take the
degree of $ab$ as the unit.

The remaining constructions from other starting triples in Appendix A may be
formalized later.

**Non-Coincidence (§15).** Points occupying the same exact position must be the
same point. The general criterion for sameness of position is deferred to later
axioms.

**Linear Consistency (§16).** If two straight triples share exactly two points,
their four points admit a strict total order such that, for any three of the
four, the middle point is between the outer points.

**Midpoint uniqueness (derived).** A pair of endpoints has at most one midpoint.

**Ruler (§17).** Extend past either endpoint by placing a mark whose difference
from it has the unit degree, with that endpoint between the new mark and every
other old mark. To bisect a marked segment, use its existing midpoint or create
one if needed. Starting with the order $a,b,c$, these operations can be repeated
in any finite sequence so that whenever $x,y,z$ occur in ruler order, $y$ is
between $x$ and $z$.

## Perpendicular points (§18)

**Perpendicular at a midpoint.** Let $a,b,c,d$ be distinct, with $b$ the
midpoint of $a,c$. Then $d$ is perpendicular to $ac$ at $b$ exactly when $a,c,d$
are not straight and $ad\sim cd$.

**Off the line (derived).** Under these hypotheses, $ad\sim cd$ suffices for
perpendicularity. In a straight triple the difference between the endpoints
exceeds each of the other differences. If $a,c,d$ were straight, $d$ would
therefore be a second midpoint of $a,c$. By §16, straightness with any pair of
marks on a line containing $a,c$ would imply straightness with $a,c$.

**First perpendicular point.** From the first midpoint frame, create $d$. Choose
$bd\sim ab$, $ab<ad\sim cd<ac$, and $g(ad,ab)<g(ac,ad)$. By §11.3,
$g(ac,ad)<g(ac,ab)\sim ab$. Thus $d$ is perpendicular at $b$ and $bd$ has the
unit degree.
