# Space from Reason Alone, §§1–19

This is a formalization of Space From Reason Alone, written in maximum density
by GPT-6.2 Astra.

**Setup** gives the starting assumptions. **Axiom** marks a rule assumed here.
**Construction** marks a choice for particular points. **Derived** marks a
consequence, including any paper axiom obtained from other rules. Each **proof
obligation** states a claim to be established and gives its proof status.

## Observer and points (§§1–3, 8)

**Axiom (Existence).** The Observer exists.

**Setup.** The Observer has no physical attributes. Its only ability is to make
decisions, which take effect when made. Initially there are no points. Created
Entities have no intrinsic attributes.

**Axioms (Entities, Creation, and Difference).** The Observer may create an
Entity distinct from itself and every existing Entity.

**Definition (point).** A point is an Entity created by the Observer. Its name
is a label.

**Scope (No Imaginary Points).** Point variables range over points existing
together at the current decision.

**Notation.** For distinct points $x,y$, write $xy$ for the point difference of
$x$ from $y$.

## Comparison and Ordering (§§4–10)

**Axiom (Similarity, §4).** The Observer can compare one point with two other
distinct points and decide whether it is more like the first, more like the
second, or equally different from both.

**Notation (degree of difference, §5).** For distinct items $e,f$, write $e<f$
when $e$ has lower degree than $f$ and $e\sim f$ when their degrees are equal (a
tie). Comparing $xy$ with $xz$ expresses the Similarity comparison of $x$ to
$y,z$. The three outcomes above are written $xy<xz$, $xz<xy$, and $xy\sim xz$,
respectively.

**Axiom (Comparability of Difference, §5).** Only distinct items may be
compared. For any distinct point differences $e,f$, the Observer decides exactly
one of $e<f$, $e\sim f$, $f<e$.

**Derived (Universal Similarity, §6).** For any distinct $x,y,z$, the point
differences $xy,xz$ are distinct. Comparability therefore supplies the
Similarity comparison of $x$ to $y,z$.

**Axiom (Symmetry).** Reversing the endpoints of a point difference preserves
its degree.

**Axiom (Transitivity).** For pairwise distinct point differences $e,f,h$,

$$
e<f<h\implies e<h,\qquad e\sim f\sim h\implies e\sim h.
$$

**Derived (Ordering).** Tied differences compare alike with any third
difference. A reversal would contradict transitivity of $<$, and a tie with only
one would contradict transitivity of $\sim$. Comparability therefore gives a
unique strict total order on the classes of tied differences, hence a strict
weak order on point differences. This is the Ordering.

## Difference of Differences (§11)

**Axiom (Gap).** The gap $g(e,f)$ exists exactly for point differences $e,f$ of
unequal degree. It is unchanged by exchanging its inputs. Gaps and point
differences share the Ordering. The degree of a gap depends only on its input
degrees.

**Axiom (Gaps Are Smaller Than The Whole, §11.1).** If $e<h$, then $g(e,h)<h$.

**Axiom (Gaps Are Complementary, §11.2).** If $e<h$ and $f<h$, comparing
$g(e,h)$ with $f$ gives the same outcome as comparing $g(f,h)$ with $e$.

**Axiom (Gaps Cannot Violate The Ordering, §11.3).** If $e<f<h$, then
$g(e,f)<g(e,h)$ and $g(f,h)<g(e,h)$.

**Axiom (Combined Gaps Are Consistent, §11.4).** For point differences $e<f<h$,
the steps of $g(e,h)$ through $f$ are $g(e,f)$ and $g(f,h)$. Pair the steps of
any two such splits in either order. If each step of the first has degree at
most that of its partner, the first whole gap has degree at most that of the
second. Under this hypothesis the whole gaps have equal degree exactly when each
step has the same degree as its partner.

**Construction rule (decision sequence, §11.5).** Create the point, rank its new
point differences, then rank the resulting gaps. Each decision extends the
existing Ordering subject to the applicable axioms.

## Triangle Inequality (§12)

**Axiom (Triangle Inequality).** For distinct points $x,y,z$ with
$xy\not\sim xz$, the gap $g(xy,xz)$ has degree at most that of $yz$.

## From a point to a ruler (§§13–17)

**Definition (betweenness).** For distinct $x,y,z$, $y$ is between $x$ and $z$
exactly when $xy<xz$ and $g(xz,xy)\sim yz$.

**Derived (endpoint symmetry).** If $y$ is between $x$ and $z$, then $y$ is
between $z$ and $x$. By §11.1, $yz<xz$, and by §11.2, $g(xz,yz)\sim xy$.

**Definitions (straightness and line).** A triple is straight when one point is
between the others. A set of existing points is a line when every triple of
distinct points in it is straight.

**Definition (midpoint).** A point $y$ is a midpoint of $x,z$ when $y$ is
between $x$ and $z$ and $xy\sim yz$.

**Construction (first frame).** Create $a$ as the initial frame, then create
$b$, then $c$. Choose $ab\sim bc<ac$.

**Derived (first gap choices).** The gaps $g(ac,ab)$ and $g(ac,bc)$ have the
same degree by substitution. By §11.1, $g(ac,ab)<ac$. By §12, $g(ac,ab)<bc$ or
$g(ac,ab)\sim bc$.

**Construction (first midpoint and unit).** Choose the tie. Take the degree of
$ab$ as the unit.

**Derived (first midpoint).** The chosen tie puts $b$ between $a$ and $c$. Since
$ab\sim bc$, $b$ is a midpoint of $a,c$.

The remaining constructions from other starting triples in Appendix A may be
formalized later.

**Axiom (Non-Coincidence, §15).** Points occupying the same exact position must
be the same point. The general criterion for sameness of position is deferred to
later axioms.

**Axiom (Linear Consistency, §16).** If two straight triples share exactly two
points, their four points admit a strict total order such that, for any three of
the four, the middle point is between the outer points.

**Derived (midpoint uniqueness).** A pair of endpoints has at most one midpoint.
If $b,d$ were distinct midpoints of $a,c$, §16 would order them, say $a,b,d,c$
after exchanging labels. Betweenness would give $ab<ad$ and $dc<bc$, contrary to
$ab\sim bc$ and $ad\sim dc$.

**Construction (ruler, §17).** Call the points of the ruler its marks. Extend
past either endpoint by creating a mark whose point difference from that
endpoint has the unit degree, with the endpoint between the new mark and every
other old mark. To bisect a marked segment, use its existing midpoint or create
one if needed.

**Derived (finite ruler).** Starting with the order $a,b,c$, these operations
can be repeated in any finite sequence so that whenever $x,y,z$ occur in ruler
order, $y$ is between $x$ and $z$.

_Proof._ Record each interval between successive marks by a finite row of
identical strokes. An extension adds a copy of the unit row at the chosen end.
For bisection, replace each stroke in every row by a pair. The row for the
chosen segment then splits into equal halves. Uniform refinement preserves all
comparisons of rows and their gaps, so each step preserves the earlier
decisions.

## Perpendicular points (§18)

**Definition (perpendicular at a midpoint).** Let $a,b,c,d$ be distinct, with
$b$ the midpoint of $a,c$. Then $d$ is perpendicular to $ac$ at $b$ exactly when
$a,c,d$ are not straight and $ad\sim cd$.

**Derived (off the line).** Under these hypotheses, $ad\sim cd$ suffices for
perpendicularity. In a straight triple the difference between the endpoints
exceeds each of the other differences. If $a,c,d$ were straight, $d$ would
therefore be a second midpoint of $a,c$. By §16, straightness with any pair of
points on a line containing $a,c$ would imply straightness with $a,c$.

**Construction (first perpendicular point).** From the first midpoint frame,
create $d$. Choose $bd\sim ab$, $ab<ad\sim cd<ac$, and $g(ad,ab)<g(ac,ad)$.

**Derived (perpendicular unit mark).** Since $ad\sim cd$, the off-line result
makes $d$ perpendicular to $ac$ at $b$. The tie $bd\sim ab$ gives $bd$ the unit
degree. By §11.3, $g(ac,ad)<g(ac,ab)\sim ab$.

## Four directions (§19)

**Construction (opposite point).** From the frame of §18, create $e$. Choose
$be\sim bd$, $de\sim ac$, and $ae\sim ce\sim ad$.

**Derived (shared midpoint and uniqueness of $e$).** By gap substitution,
$g(de,bd)\sim g(ac,ab)\sim ab\sim be$. Since $bd<de$, $b$ is the midpoint of
$d,e$. The only point $p$ beyond $b$ from $d$ with $bp\sim bd$ is $e$. By §16,
distinct points beyond $b$ from $d$ lie in one strict order, so their point
differences from $b$ have different degrees.

**Derived (perpendicular rulers).** The opposite pairs at $b$ are $a,c$ and
$d,e$. All four arms have the unit degree. By §18, $d,e$ are perpendicular to
$ac$ at $b$, and $a,c$ are perpendicular to $de$ at $b$.

## Euclidean proof obligations

**Definition for the Euclidean proof obligations (realization and fixed
shape).** A Euclidean realization represents distinct existing points by
distinct marks and reproduces every decided comparison of point differences and
gaps by the corresponding comparison of segment lengths and their differences.
The Ordering fixes a Euclidean shape if and only if it admits exactly one
realization up to uniform rescaling and rigid motion. Two realizations are
equivalent if, after a uniform rescaling of one, a distance-preserving bijection
between their affine spans matches corresponding marks. Such rigid motions
include rotations within the span. The dimension of a realization is the
dimension of the affine span of its marks. Euclidean lengths and spans belong to
the interpretation of the Ordering.

**Derived (nonstraight triple, §§9–10).** In the Ordering
$ab\sim bc\sim ac\sim ad\sim cd<bd$, the differences $ab,bc,ac$ all tie. In a
straight triple the difference between the endpoints strictly exceeds both other
differences. Thus $a,b,c$ cannot be straight.

**Proof obligation (dimension, §§9–10). Proved.** Two Euclidean realizations
reproduce the stated side ordering. One spans a plane and the other spans
three-dimensional space. Hence this Ordering does not determine a unique
Euclidean dimension.

**Proof obligation (exact dimension and shape of the finite ruler, §17).
Proved.** For each finite sequence of specified extensions and bisections from
the first midpoint frame, the Ordering produced by the §17 row construction has
exactly one Euclidean realization up to the stated equivalence. Its marks span a
line.

_Existence._ In the §17 construction each mark has a finite row of strokes from
the first mark to it. At any common scale for the strokes, the row lengths give
positions on a line. The unmatched suffix of two rows represents the interval
between their marks. The same comparison of interval rows represents their gap
when their degrees differ. This realizes the ruler's Ordering.

_Dimension and uniqueness._ In every realization, betweenness puts every
interior mark on the segment joining the endpoints. Since the endpoints are
distinct, the marks span exactly one dimension. Match $a,b$ in two realizations
by uniform rescaling and rigid motion of their lines. Then $c$ matches because
$b$ is the midpoint of $a,c$. At each extension only one position lies beyond
the specified endpoint at the unit separation. At each bisection the specified
pair has a unique midpoint. Thus every corresponding mark matches after any
finite sequence of steps.

**Derived (five-point frame, §19).** Since $ab<ac$ and $bd<de$, the gap ties
$g(ac,ab)\sim bc$ and $g(de,bd)\sim be$ give betweenness. The arm ties make $b$
the midpoint of both $a,c$ and $d,e$. The two endpoint differences tie,
$ac\sim de$, and the four cross differences tie, $ad\sim dc\sim ce\sim ea$. By
§§18–19 the rulers are perpendicular at $b$.

**Proof obligation (fixed Euclidean shape, §19). Proved.** The five-point
Ordering admits a Euclidean realization, and every such realization is a square
with successive vertices $a,d,c,e$ and center $b$.

_Necessity (proved)._ In any Euclidean realization the two midpoint ties place
$b$ between $a,c$ and between $d,e$. Since $d$ is off the line through $a,c$,
these intersecting lines span a plane. In that plane $a,d,c,e$ have equal
successive sides and equal diagonals bisecting each other at $b$. This
characterizes a square with its center by segment comparisons alone.

_Existence._ The choices of §§18–19 determine every comparison on the five
labels. The square reproduces all of them, including $g(ad,ab)<g(ac,ad)$.

**Derived (finite ruler steps on both axes).** Given a Euclidean realization,
each §17 extension or bisection on either ruler preserves all comparisons among
earlier marks. This holds after any finite sequence of such steps.
