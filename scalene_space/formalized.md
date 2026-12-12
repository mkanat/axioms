# Space from Reason Alone, §§1–19

<!-- to do #F1: Section numbering and coverage lag behind space_from_any_triangle.md.
Problem: References here use the older numbering (§§1–19, where Gap is §11, Triangle Inequality §12, Linear Consistency §16, Ruler §17, Perpendicular §18, Four Directions §19), whereas the main paper is now numbered §§1–23 (Gap §13, Triangle Inequality §14, Non-Coincidence §17, Linear Consistency §18, Ruler §19, Perpendicular §20, Four Directions §21, Flatness §22, Roundness §23). Flatness, Roundness, and the 3D frame are not yet formalized here.
Solution: Synchronize all section citations to §§1–23, then append formal Axiom/Derived/Proof-obligation blocks for Flatness (§22), Roundness (§23), and the 7-point 3D frame. -->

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

<!-- to do #F2: Test Chvátal's 6-point metric betweenness laws (M5)–(M6).
Problem: Chvátal (2002, §6) showed that 6-point real metric betweenness obeys two new laws (M5) and (M6) beyond (M1)–(M4), proved via sums over unrelated edges, whereas Combined Gaps Are Consistent only compares 2-step splits.
Solution: Add a formal proof obligation (or Lean/SAT check) testing whether (M5) and (M6) follow from our four qualitative Gap axioms + Triangle Inequality or whether Chvátal's non-metric B1/B2 admit qualitative gap models. -->

**Construction rule (decision sequence, §11.5).** Create the point, rank its new
point differences, then rank the resulting gaps. Each decision extends the
existing Ordering subject to the applicable axioms.

<!-- to do #F3: Distinguish unconstrained local extensions from constructive realization-preserving steps.
Problem: By Goodman & Pollack (1980, Footnote 1), Knuth (1992, §6 NP-completeness), and Mnëv / Richter-Gebert (ETR-completeness), extending an arbitrary finite Ordering in compliance with local axioms does NOT guarantee that future realizable extensions remain possible (two Euclidean realizations of the same finite ordering admit different realizable extensions).
Solution: Explicitly separate (a) universal axioms checked on any finite state from (b) designated constructive step rules (following Suppes 2001) that preserve an explicit realization invariant step by step. -->

## Triangle Inequality (§12)

**Axiom (Triangle Inequality).** For distinct points $x,y,z$ with
$xy\not\sim xz$, the gap $g(xy,xz)$ has degree at most that of $yz$.

## From a point to a ruler (§§13–17)

**Definition (betweenness).** For distinct $x,y,z$, $y$ is between $x$ and $z$
exactly when $xy<xz$ and $g(xz,xy)\sim yz$.

**Derived (endpoint symmetry).** If $y$ is between $x$ and $z$, then $y$ is
between $z$ and $x$. By §11.1, $yz<xz$, and by §11.2, $g(xz,yz)\sim xy$.

<!-- to do #F4: Add Menger's 4-point transitivity (M4) as a Derived theorem BEFORE Linear Consistency.
Problem: Formalization currently derives (M1)–(M3) and jumps straight to Linear Consistency, leaving unstated that Menger's (M4) ([abc] & [acd] => [abd] & [bcd]) already holds purely qualitatively from the four Gap axioms + Triangle Inequality (with zero self-comparisons).
Solution: Insert Derived (four-point betweenness transitivity, M4) here: from ab<ac<ad, bc<ac<ad, and Triangle Inequality derive bc<bd, g(bc,bd)<=cd=g(ac,ad), bd<ad, and g(bd,ad)<=ab=g(bc,ac) (by complementarity). Split by trichotomy of ac vs. bd: if ac~bd, gap substitution gives ab<=cd<=ab; if ac<bd, apply Combined Gaps Are Consistent to the two distinct overlapping gaps g(bc,bd) and g(ac,ad) (sharing middle step g(ac,bd)); if bd<ac, apply it symmetrically to g(bc,ac) and g(bd,ad) (sharing g(bd,ac)). In all cases g(bc,bd)~cd ([bcd]) and g(bd,ad)~ab => g(ab,ad)~bd ([abd]). -->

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

<!-- to do #F9: Formalize “Reasoning in Curved Space” (§20.2 of
space_from_any_triangle.md, Figures 22(b) and 23).

Work before Linear Consistency, which already excludes the loop. Use only
the four existing points and their Ordering, without assuming space or time.

1. Prove that every loop with AB = BC = CD = DA < AC = BD and
   gap(AC, AB) = AB can be represented by two binary distinctions. Recover
   the two partitions AB | CD and AD | BC from the comparisons, up to
   exchanging the distinctions and reversing their labels. All four
   combinations occur. Adjacent points differ in one respect and opposite
   points in both. Verify that this representation preserves the gap tie.
2. Open question. Can the Observer always decompose reasoning about such a
   loop into reasoning along two logically independent scales? Define what
   independence and preservation of the reasoning require. Determine whether
   the binary representation suffices or whether further assumptions are
   needed, particularly for subdivision of either scale. -->

**Axiom (Linear Consistency, §16).** If two straight triples share exactly two
points, their four points admit a strict total order such that, for any three of
the four, the middle point is between the outer points.

**Derived (midpoint uniqueness).** A pair of endpoints has at most one midpoint.
If $b,d$ were distinct midpoints of $a,c$, §16 would order them, say $a,b,d,c$
after exchanging labels. Betweenness would give $ab<ad$ and $dc<bc$, contrary to
$ab\sim bc$ and $ad\sim dc$.

<!-- to do #F5: Add three immediate finitary Derived theorems right after Linear Consistency.
Problem: Linear Consistency immediately yields strong global line structure that is currently left implicit or proved only for the constructed §17 ruler.
Solution: Add three short Derived results here:
  (1) 4-point type exclusion: combined with (M1)–(M4), Linear Consistency eliminates all 6 non-linear metric 4-point types of Chvátal (2002, p. 10) (Y-fork, bent chain / Huntington–Kline I failure, diamond, tripod K_{1,3}, broken 4-cycle, closed 4-cycle). Note explicitly NOT to weaken Linear Consistency to Menger's Zweitripeleigenschaft, which fails to kill the closed 4-cycle on finite sets without existential convexity.
  (2) Unique line determination & coincidence of line definitions: mutually-straight maximal sets, Menger simple metric lines G(a,b), and Chvátal closure-lines all coincide, and distinct c,d in L(a,b) imply L(c,d) = L(a,b) (Menger 1928, p. 112).
  (3) Global strict linear order on ANY finite mutually-straight set S: choose x,y in S maximizing xy in the Ordering; every other z in S satisfies [xzy]; Linear Consistency on {x,y,z,w} strictly orders S by difference from x; and (M4) on [xpq], [xqr] gives [pqr] for any xp < xq < xr. -->

**Proof obligation (no cycles under midpoint reflection). Open.** Let
$x_0,\ldots,x_n$ be a finite sequence of existing points with $x_0\ne x_1$. For
each $0<i<n$, suppose $x_i$ is the exact midpoint of $x_{i-1}$ and $x_{i+1}$.
Prove from the axioms through Linear Consistency that the points are pairwise
distinct and that $x_j$ is between $x_i$ and $x_k$ whenever $0\le i<j<k\le n$.
The hypotheses specify only consecutive triples, so the proof must establish
that the whole sequence lies on one line in that order.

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

**Derived (one third of the original unit).** On the finite ruler just
constructed, the Observer can create $t$ between $a$ and $b$ with $at<tb$ and
$g(tb,at)\sim at$, preserving every earlier comparison.

_Proof._ Start with one stroke for $ab$. Extensions leave its stroke count
unchanged and each bisection doubles it. Thus after $k$ bisections the row for
$ab$ has $m=2^k$ strokes. No existing mark divides it into rows in the ratio
$1:2$, since $3$ does not divide $m$.

For the new decision replace every stroke on the ruler by three. This triples
the lengths of all old rows and gaps without changing their order or ties.
Insert $t$ after $m$ strokes from $a$ toward $b$. The rows for $at$ and $tb$ now
have $m$ and $2m$ strokes, so their gap has $m$. Comparing rows and their
unmatched suffixes as above ranks every difference involving $t$ and every new
gap. The strokes used for these comparisons introduce no other points.

<!-- to do #F6: Generalize this stroke-row proof to 2D and 3D using Suppes's (2001) finite-construction-sequence formalism.
Problem: The 1D stroke-row proof is cleanly constructive and finitary, but 2D/3D reachability is not yet formalized constructively without slipping into existential closure or background Euclidean planes.
Solution: Adopt Suppes (2001, Finitism in Geometry §§5–7): formalize constructive steps as quantifier-free relations adding one brand-new distinct point per step (Bisect(a,b,c), Extend(a,b,c), and orthogonal reflection/tiling steps), prove an Inductive Analytic Representation Theorem assigning unique dyadic coordinates (and arbitrary rational ratios p/q via Suppes's finite trapezoid/parallel step) to every finite construction sequence (C_1, ..., C_n), and prove an Independence-of-Path Theorem showing a constructed point's coordinates do not depend on which finite construction sequence built it. -->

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

<!-- §22.2 of space_from_any_triangle.md, Figure 26. What can the Observer
decide from the four points?

No rule using only this Ordering of differences and first-level gaps can
distinguish the following two realizations. Normalize AB = BC = BD = 1.
In both, AC = 2 and AD = CD = t. For every 1 < t < 3/2 the complete
Ordering, with ties grouped, is

  t − 1 < 2 − t < 1 = gap(AC, AB) < t < 2.

In the Euclidean plane take A = (−1,0), B = (0,0), C = (1,0), D = (0,1).
Then t = √2. On a sphere take B at the north pole and A, C, D at latitude
45° and longitudes 0°, 180°, 90° respectively. Measure shortest arcs in
units of 45°. A and C are 90° apart through B. The unit radius vectors
for A and D, and for C and D, have dot product 1/2, so both arcs are 60°
and t = 4/3. These drawings interpret the same four existing points.

Thus the Ordering admits a Euclidean drawing but cannot force the metric
to be Euclidean. Indeed, in any Euclidean drawing with these equalities B
bisects AC and BD is perpendicular to AC, forcing t = √2. The spherical
lengths violate that requirement while preserving every comparison.

Keep this distinct from deciding whether an Ordering admits any Euclidean
drawing. There are finitely many four-point Orderings at this gap depth,
so the realizable ones can in principle be specified by a finite list.
Ruling out a single separating linear inequality would not rule out such
a test. -->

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

<!-- to do #F7: Formalization roadmap for Flatness (§22), Roundness (§23), 2D/3D Orientation, Vacuity Boundaries, and Independence Models.
Problem: Once Flatness, Roundness, and the 7-point 3D frame are formalized here, four formal subtleties must be handled explicitly so no proof obligation is overclaimed:
  (1) Intrinsic bisector covectors: define \sigma_{xy}(p) in {+, 0, -} directly from Similarity (px < py, px ~ py, py < px) to formalize all 3^2 = 9 2D orientations on {a,b,c,d,e} and 3^3 = 27 3D orientations on {a,b,c,d,e,f,g} without introducing a separate mirror kite.
  (2) Frozen-finite-set vacuity boundary: universal 5-point Flatness and Roundness are vacuously satisfied by non-Euclidean frozen finite metrics lacking witness midpoints/bisectors—specifically P_3 + K_1 (4 pts, 1-2 metric), the {4,7} simplex (4 pts), Menger's 5-point pseudo-Euclidean quintuple, and Chvátal's 6-point complete quadrilateral B4 (which even violates Pasch's Axiom). See #F8 for a case where both rules apply and for the separate proof obligations in §23.
  (3) Explicit dependency of 3D off-plane forcing on Roundness: proving that point f (af ~ cf, df ~ ef, f != b) cannot lie in the 2D plane requires bisectors to be thin 1D lines meeting uniquely at b, which fails in L_\infty (where bisectors contain solid 2D wedges) and therefore formally depends on Roundness.
  (4) Independence & Countermodel Summary + Dimension Closure: add a compact independence table (following Fano 1892 / Veblen–Young 1910: equidistant simplex -> Similarity; C_4 and P_3 + K_1 -> Linear Consistency; H^2 -> Flatness; L_4 -> Roundness), and explicitly separate lower-bound dimensional Extension (our 2n+1 ladder) from an upper-bound Closure axiom (analogous to Veblen–Young E_3') if the universe is to be capped at 3D. -->

<!-- to do #F8: Formalize the limits of the five-point tests and the positive
construction for §23 of space_from_any_triangle.md (paper TODO #9).

Counterexample. Start with the cross a,b,c,d,e. Extend bc and bd through c
and d to x = c₂ and y = d₂. Assign the following degrees and use absolute
subtraction for gaps.

  10   ab bc bd be cx dy
  14   ad ae cd ce
  19   xd xe ya yc
  20   ac de bx by
  28   xy
  30   ax ey

Verify the full Ordering on these 21 pairs and their gaps. The original
cross has the same comparisons as the Euclidean cross with arm 10 and
diagonal 10√2. Check the Triangle Inequality and Linear Consistency.
Up to symmetry, Flatness applies to b,x,y with midpoints c,d. For Roundness
the bisector of a,c contains the midpoint triples d,b,e and b,d,y.
The bisector of d,e contains a,b,c and b,c,x. Check exhaustiveness.

Show that no extension preserving the old comparisons can bisect dx.
If m bisects dx, Flatness on d,x,e makes bm half of xe since b bisects de.
Then bm ~ xm since xe ~ xd and equal wholes have equal halves (gap
monotonicity). But xm < xd < bx gives g(bx,xm) > g(xd,xm) ~ xm ~ bm,
contrary to the Triangle Inequality. Use only gap comparisons in this
last step so the obstruction holds for any realization of the Ordering.

Existence. Extend the finite ruler result above and #F6 by induction on
the chosen construction (Suppes, Finitism in Geometry, §§4–7). Carry one
Euclidean realization of the existing points through the induction. Check
the initial gap rankings, including the original third point for Appendix A
starts. Average endpoints for bisection, reflect for doubling, and add a
perpendicular unit arm at b for a new axis. Reuse occupied positions.
For each step verify every new difference and gap comparison, preserve
all old comparisons including ties, and check the axioms. For squared
distances s and midpoint m of u,v, use
  s(m,t) = (s(u,t) + s(v,t))/2 − s(u,v)/4
for each old t. Compare gaps of lengths, taking square roots first.
Check agreement of different constructions of the same position. In the
successful construction bx < xd, excluding the example above.

Scope. This induction would establish existence of successful sequences.
Separately justify any claim that the Observer can select the comparisons
from existing relationships alone (§10), or that every admissible Ordering
is Euclidean. Before invoking James (1945), derive a real normed linear
space and the required orthogonality property from the hypotheses, or
seek a direct finite proof. Permission to add midpoints alone does not
establish these hypotheses. Avoid assuming Pythagoras in a proof that the
axioms force it. -->

## Relationships to Earlier Work

References below relate the present axiom system (Ordering, four Gap axioms,
Triangle Inequality, Linear Consistency, 5-point Flatness [Midpoint Scaling],
5-point Roundness [Flat Bisectors], and the constructive $2n+1$ orthogonal
ladder under the `No Imaginary Points` scope) to classical foundations of
metric, projective, finitistic, combinatorial, and causal geometry.

**Qualitative metrics and 4-point betweenness (Menger 1928; Huntington & Kline
1917; Piesyk 1977; Chvátal 2002/2004).** Menger (1928, _Untersuchungen über
allgemeine Metrik_, III §I.1, pp. 142–143) explicitly proposed a purely
qualitative distance structure consisting of a total comparability relation on
point-pairs equipped with a qualitative subtraction operation—an exact precursor
to our Ordering + Gap framework—before specializing to $\mathbb{R}$-valued
metrics. In Menger's metric betweenness calculus (I §2, pp. 77–81), properties
**(M1)** (distinctness), **(M2)** (anti-cyclicity), and **(M3)** (endpoint
symmetry) follow immediately from our betweenness definition and Gap axioms
(§13.1–§13.2). Moreover, Menger's 4-point transitivity **(M4)**
($[abc] \land [acd] \implies [abd] \land [bcd]$) follows purely qualitatively
from our four Gap axioms and the Triangle Inequality alone, without Linear
Consistency, real addition, or self-comparison: from $ab < ac < ad$ and
$bc < ac < ad$, order preservation and the Triangle Inequality yield $bc < bd$,
$g(bc, bd) \le cd \sim g(ac, ad)$, $bd < ad$, and (by complementarity)
$g(bd, ad) \le ab \sim g(bc, ac)$; splitting by trichotomy of $ac$ vs. $bd$ and
applying Combined Gaps Are Consistent to the two distinct overlapping gaps
$g(bc, bd)$ and $g(ac, ad)$ (when $ac < bd$, sharing $g(ac, bd)$) or $g(bc, ac)$
and $g(bd, ad)$ (when $bd < ac$, sharing $g(bd, ac)$) forces both equalities,
yielding $[bcd]$ and $[abd]$.

Given **(M1)–(M4)**, every 4-point metric betweenness falls into exactly 9
isomorphism types (Chvátal 2002, §6, p. 10). Our single axiom of **Linear
Consistency** eliminates all 6 non-linear types simultaneously: Y-fork, bent
chain (failure of Huntington–Kline Condition I, shown by Piesyk 1977 [cited in
Suppes 2001] to be independent on 4-point domains), diamond (double midpoint),
tripod $K_{1,3}$ (Menger's _Dreibein_), broken 4-cycle, and closed 4-cycle. On
finite point sets without existential convexity, Linear Consistency is strictly
stronger than Menger's _Zweitripeleigenschaft_ (I §12, pp. 109–113), which
permits the closed 4-cycle unless an auxiliary fifth point is posited. Under
Linear Consistency, our mutually-straight sets, Menger's simple metric lines
$G(a,b)$ (I §10), and Chvátal's closure-lines $\operatorname{aff}(\{a,b\})$
(2002, §3) coincide identically; any two distinct points of a line determine the
same line (Menger I §12, p. 112); and every finite mutually-straight set admits
a global strict linear order induced by difference from a diameter endpoint. For
6 points, Chvátal (2002, §6) established two further real-metric betweenness
implications **(M5)** and **(M6)**; whether **(M5)–(M6)** follow from our four
qualitative Gap axioms alone remains open.

**Harmonic midpoint iteration, characteristic-2 collapse, and prime periodicity
(Fano 1892; Veblen & Bussey 1906; Veblen & Young 1910).** In projective geometry
with a fixed point $\infty$, harmonic conjugation $H(O A_k, A_{k-1} A_{k+1})$
reduces to affine midpoint reflection $A_{k+1} = 2A_k - A_{k-1}$ (Veblen &
Bussey 1906, §5, p. 248), the projective analogue of our 1D ruler extension.
Fano (1892, §§6–14) and Veblen & Bussey (1906, §§3, 5) proved that without
strict linear order, iterated midpoint reflection suffers two degeneracies: (i)
**characteristic-2 collapse** ($1+1=0$, yielding $PG(r, 2^n)$, where every point
is its own harmonic conjugate and exact halving fails—an anomaly surviving even
Fano's cyclic order postulates V$a$–VI$a$, p. 126, requiring Fano's independent
Axiom $H_0$), and (ii) **prime-modular wrap-around** ($A_{p+1} = A_1$ in
$PG(r, p^n)$ for every odd prime $p$, which Fano §13, p. 124 proved cannot be
excluded by any finite lower bound on line cardinality, and which Veblen &
Bussey §5, pp. 248–249 proved prevents finite projective lines from embedding
collinearly in $\mathbb{R}^n$). In our system, strict Ordering together with
Gaps Are Smaller Than The Whole excludes characteristic-2 collapse directly
($ab \sim bc < ac$), and 4-point Linear Consistency eliminates every finite
cyclic wrap-around ($C_4$ and all prime periods $p \ge 3$) simultaneously
without an infinitary postulate.

Additionally, Fano (1892, §§15–17) and Veblen & Young (1910, Ch. IV §§32–34,
Theorem 20; §57) established that constructive rational nets ($R^1, R^2, R^3$)
already satisfy all non-continuity incidence axioms, confirming that
continuum/Dedekind completeness is logically independent of constructive
coordinate structure. Finally, Veblen & Young's inductive cone hierarchy
$S_0 \to S_1 \to S_2 \to S_3 \to S_n$ (Ch. I §§7–12) separates intrinsic
alignment (A1–A3), lower-bound dimensional extension ($E_0$–$E_n$), and
upper-bound dimensional closure ($E_n'$); our constructive $2n+1$ orthogonal
ladder mirrors their extension hierarchy using existing finite points and metric
betweenness rather than pre-existing infinite lines and existential
intersections (A3), while replacing 3D Desargues (Ch. II §16) with 2D-sufficient
metric Flatness and Roundness.

**Quantifier-free constructive finitism (Suppes 2001; Burke 2022).** Suppes
(2001, _Finitism in Geometry_ and _Quantifier-Free Axioms for Constructive
Affine Plane Geometry_; cf. Burke 2022 for bounded 2D/3D quantifier-free
constructions) formalized finitistic geometry by replacing existential closure
axioms (`∀a,b ∃x ...`) with explicit **finite construction sequences**
$(C_1, \dots, C_n)$ in which each step introduces one new distinct point via
quantifier-free ternary relations (bisection $B(ab,c)$ and doubling $D(ab,c)$),
mirroring our Observer's sequential creation rule and `No Imaginary Points`
scope. Our stroke-row proof for the finite 1D ruler is the 1D counterpart of
Suppes's inductive Analytic Representation Theorem (_Finitism in Geometry_, §5),
which assigns unique dyadic coordinates inductively per finite step without
actual infinity (with arbitrary rational ratios $p/q$ constructible finitely via
parallel/trapezoid steps, _Quantifier-Free Affine_ Fig. 11, and path-invariance
proved by an Independence-of-Path theorem, §§6–7).

**Discrete-grid anisotropy and Galois-field finitism (Weyl 1949; Järnefelt 1951;
Kustaanheimo 1950/1957; Van Bendegem 1987, SEP; Forrest 1995; Fritz 2013).**
Fixed discrete periodic lattice metrics fail Euclidean isotropy at every
macroscopic scale (Weyl's 1949 tile argument; rigorously generalized to all
periodic discrete graphs by Fritz 2013, surveyed in Van Bendegem SEP), while
attempts to rescue discrete grids via thick lines (Van Bendegem 1987) or
adjacency balls (Forrest 1995) implicitly approximate background Euclidean
circles, and finite-field approximations $EG(k, p)$ (Järnefelt 1951;
Kustaanheimo 1950/1957) impose arbitrary fixed-$p$ cardinality bounds and
modular line wrap-around. Because our ontology uses continuous-order relational
differences and gaps governed by Flatness and Roundness rather than hop-count
grids or $GF(p)$, finitely constructed configurations realize exact irrational
Euclidean ratios ($\sqrt{2}$, $\phi$, $\sqrt{3}$, $2\cos(\pi/7)$) with zero
periodic anisotropy, placing the system in **constructive (potential) finitism**
(always finitely many existing points, arbitrarily extendable) rather than
fixed-lattice or fixed-$p$ finitism.

**Combinatorial orientation, bisector covectors, and finite realizability limits
(Goodman & Pollack 1980; Knuth 1992; Folkman & Lawrence 1978; Mnëv 1988; Ziegler
1996; Richter-Gebert & Ziegler 1995; James 1945).** Purely combinatorial
order-type and orientation formalisms—Knuth's 5-point CC systems and 6-point
weak-CCC systems (1992), Goodman & Pollack's allowable sequences (1980), and
oriented matroids (Bland & Las Vergnas 1978; Folkman & Lawrence 1978; Ziegler
1996)—are invariant under Beltrami–Klein projective embeddings of hyperbolic
space $\mathbb{H}^d$ and under every flat Minkowski norm
$(\mathbb{R}^d, \|\cdot\|)$. They therefore cannot distinguish Euclidean
geometry from hyperbolic curvature or anisotropic norms ($L_1, L_4, L_\infty$),
proving the metric/norm necessity of Flatness and Roundness. Moreover, chirality
predicates (`pqr` / chirotopes $\chi$) negate under reflection and are
undefinable from reflection-invariant Difference and Similarity alone (matching
Knuth §10's 2-to-1 correspondence $\{\chi, -\chi\}$). Conversely, Similarity
intrinsically generates oriented-matroid **covectors** via perpendicular
bisector cuts $\sigma_{xy}(p) \in \{+,0,-\}$ ($px < py$, $px \sim py$,
$py < px$), yielding all $3^2 = 9$ 2D orientations on the 5-point cross and
$3^3 = 27$ 3D orientations on the 7-point cross directly. Under the
Folkman–Lawrence Topological Representation Theorem (Ziegler 1996, §2), bisector
hypersurfaces without Roundness behave as curved pseudo-hyperplanes; 5-point
Roundness straightens every bisector into an affine hyperplane, triggering
Robert C. James's (1945) theorem that flat perpendicular bisectors in a flat
normed space of dimension $d \ge 2$ uniquely characterize Euclidean
inner-product geometry.

Regarding finite realizability, Goodman & Pollack (1980, Thm. 3.3 & Footnote 1),
Knuth (1992, §§6, 9, 21; citing Bokowski & Sturmfels), Mnëv (1988; Ziegler 1996,
§3.1), and Richter-Gebert & Ziegler (1995) establish fundamental limits for
arbitrary finite combinatorial configurations: no finite list of $\le k$-point
local axioms characterizes real realizability; partial consistency of 5-point CC
axioms is NP-complete; real realizability of planar order types and 4-polytopes
is $\exists\mathbb{R}$-complete (forcing arbitrary real algebraic numbers,
whereas 3-polytopes remain tame by Steinitz's Theorem); and two Euclidean
realizations of the same 4-point combinatorial type can admit distinct
realizable 5th-point extensions. Likewise, frozen finite metric snapshots
lacking witness midpoints/bisectors satisfy purely universal $\le 5$-point
axioms while failing Euclidean embeddability in any $\mathbb{R}^k$ (e.g.,
Menger's 1928 Satz 2 pseudo-Euclidean $(n+3)$-tuples and Chvátal's 2002 6-point
complete quadrilateral `B4`, which violates Pasch's Axiom; cf. Menger 1928
Theorem II requiring $(n+3)$-point Cayley–Menger determinants). Together, these
results explain formally why Euclidean rigidity in our system is achieved
constructively via the rigid orthogonal ladder and legal extendability rather
than via unconstrained finite snapshots.

**Pure-order spacetime duality (Robb 1914).** Robb (1914, _A Theory of Time and
Space_) proves that primitive metric distance and congruence can be eliminated
in favor of a single binary relation (`after`) without background space, but at
the cost of moving to an eternalist $(3+1)$-dimensional causal continuum with
real null cones and existential/Dedekind postulates (Postulates II, IV–XV, XVII,
XIX–XXI). Crucially, flat Minkowski–Finsler cones $t \ge \|x\|$ for
non-Euclidean norms ($L_4$, $L_3$, $L_{1.5}$, and 2D Radon norms) satisfy Robb's
Postulates I–XVII; only **Postulate XVIII** (3-parallel-inertia-line
light-triangle commutativity, p. 155) forces the conjugate slice to be flat and
locks in a quadratic $L_2$ spatial metric—serving as the exact Lorentzian
spacetime dual of our 5-point **Roundness** axiom. Robb's trichotomy of plane
triangles (p. 360: Euclidean $a+b > c$, null $a+b = c$, Lorentzian $a+b < c$)
likewise clarifies the specifically spatial role of our Triangle Inequality
(§14).

**Ideal poles at infinity and Hilbert geometries (Hilbert 1895; Kelly & Straus
1958; de la Harpe 1993; Foertsch & Karlsson 2005).** Defining Difference as
infinite separation between unreachable ideal poles $a, z$ and comparing
interior points $b, c$ relative to $(a, z)$ encounters a sharp geometric
obstruction in dimension $d \ge 2$. On a flat Euclidean line $\mathbb{R}$,
translations $x \mapsto x + t$ and dilations $x \mapsto \lambda x$ fix
$\{-\infty, +\infty\}$, so comparing interior points against ideal endpoints
yields only strict linear order ($b < c$) and cannot encode midpoint or
segment-length comparisons. Extracting a finite additive interior distance from
ideal poles at literal infinite distance requires the projective cross-ratio
(**Hilbert metric**, Hilbert 1895),
$d_\Omega(b, c) = \frac{1}{2}\ln\frac{|c - a|\cdot|z - b|}{|b - a|\cdot|z - c|}$,
on an open bounded convex domain $\Omega \subset \mathbb{R}^d$ where line $bc$
meets $\partial\Omega$ at $a, z$. While $(\Omega, d_\Omega)$ is isometric to
$(\mathbb{R}, |\cdot|)$ for $d = 1$, in every dimension $d \ge 2$ a rigid
dichotomy prevents Euclidean geometry: $(\Omega, d_\Omega)$ is isometric to a
flat Minkowski normed space if and only if $\Omega$ is an open $d$-simplex (de
la Harpe 1993; Foertsch & Karlsson 2005), yielding the polyhedral variation norm
$\|u\|_{\mathrm{var}} = \frac{1}{2}(\max_i u_i - \min_i u_i)$ on
$\{u \in \mathbb{R}^{d+1} : \sum u_i = 0\}$ (regular hexagonal unit ball for
$d = 2$, rhombic dodecahedron for $d = 3$—violating Roundness), whereas
$(\Omega, d_\Omega)$ is Riemannian/isotropic if and only if $\Omega$ is an
ellipsoid (Kelly & Straus 1958; Beltrami–Klein hyperbolic space
$\mathbb{H}^d$—violating Flatness). Consequently, no Hilbert geometry generated
by ideal poles at infinity is Euclidean in dimension $d \ge 2$, confirming that
flat, round Euclidean space must be built from finite comparisons among existing
finite points rather than from infinitely distant ideal poles.
