# Relational Foundations of Space: Constructive Synthetic Geometry Without Numbers

*Max Kanat-Alexander, with extensive assistance from Gemini 4 Neon, GPT-6.2 Astra, and Fable 5.2.*

*November 30, 2026*

## Abstract

Standard treatments of Euclidean geometry presuppose real numbers, Cartesian coordinates, or an uncreated continuum of points. This paper traces how constructive synthetic space arises from five pre-geometric, observer-based axioms—describing an observer capable of creation, binary distinguishability, comparative dissimilarity, and ranking of differences at creation—with no assumed numbers, coordinates, background spacetime, or uncreated continuum of points. Starting from this *pre-geometric ground* and imposing four coherence conditions on comparative dissimilarity and ranking at creation, we first develop a geometry-neutral *comparative dissimilarity space*: closed dissimilarity balls, spheres, maximum-component product dissimilarity, metric-free betweenness via ball tangency, elementary loci, and finite realization of any coherent comparison table—including an equilateral seed, straight rulers, and bisection—alongside finite countermodels showing why Axioms 1–5 and comparison consistency alone do not force Euclidean geometry. We then lay out the explicit sequence of five structural choices (breakpoints) by which the observer narrows a comparative dissimilarity space to a *neutral space* (absolute geometry), a *neutral plane* ($d = 2$), a *Euclidean plane* (Euclid's parallel rule), an *Archimedean Euclidean plane* (Archimedean comparability), and finally a countable *constructible Euclidean plane* $\Pi$ via minimal finite-output compass-and-straightedge generation. On $\Pi$, primitive dissimilarity agrees identically with segment transport and Euclidean distance in an external $\mathbb{R}^2$ embedding, supporting Eudoxean and Thalesian proportions and straightedge homothety without arithmetic.

## 1. Introduction

A long tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach (1883) to Julian Barbour (1999) and Carlo Rovelli (2002)—holds that absolute space is not fundamental: geometry emerges instead from internal relations among distinguishable states. A parallel tradition in synthetic geometry—from Euclid's *Elements* through Mario Pieri (1908), Alfred Tarski (1959; Tarski and Givant, 1999), and constructive Tarski geometry (Beeson, 2015)—reconstructs Euclidean space directly from qualitative relations among points without numerical coordinates.

This paper develops a constructive foundation for synthetic space starting from five minimal static axioms describing a non-spatiotemporal observer who can posit entities, distinguish one creation from another, compare how different pairs of creations are from one another, and choose how new differences rank at creation. Crucially, **"without numbers" describes what the observer needs as primitive data**: the observer manipulates neither numbers nor coordinates, nor is an uncreated continuum of points assumed to exist in advance of the observer's constructions. Where convenient in the metatheoretic proofs (such as finite induction, tally or mark bookkeeping, or external real-coordinate interpretation), we explicitly mark the boundary between the geometric observer $\mathcal{O}$'s synthetic primitives and the external analytical lens—treating any marks or tallies used in a proof as potential creations of a separate observer, the analyst, rather than as uncreated primitives or extra capabilities of $\mathcal{O}$.

Equally important, **the five axioms do not force space to be Euclidean.** Because Axiom 5 permits the observer to choose any coherent ranking of new pairwise differences at each creation, other spatial structures (such as discrete, non-Euclidean, or higher-dimensional spaces) are equally compatible with Axioms 1–5. Forming flat two-dimensional Archimedean Euclidean space specifically requires the observer to make a particular coherent sequence of choices under Axiom 5.

Our derivation proceeds in three stages, separating what follows from the axioms alone from each breakpoint where a further geometric choice narrows the space:

1. **The Five Primitive Axioms and Comparison Consistency (Section 2):** State the five static observer-based axioms and the four coherence conditions governing comparative dissimilarity and ranking at creation, establishing congruence as an equivalence relation and $\preceq$ as a total preorder on pairs without numbers.

2. **Comparative Dissimilarity Space (Section 3):** Define dissimilarity balls, spheres, product dissimilarity, metric-free betweenness, and elementary loci purely from Axioms 2–5 and Section 2.1; show how to realize any finite coherent comparison table (including an equilateral seed, straight rulers, and bisection); and exhibit finite countermodels confirming that comparison consistency alone leaves geometry open.

3. **Constraining Space to a Constructible Euclidean Plane (Section 4):** Lay out the explicit sequence of five named breakpoints narrowing a comparative dissimilarity space to a *neutral space*, a *neutral plane*, a *Euclidean plane*, an *Archimedean Euclidean plane*, and a countable *constructible Euclidean plane* $\Pi$; witness coherent Axiom 5 choices via analyst mark records; prove order–transport compatibility and agreement with an external $\mathbb{R}^2$ embedding; and recover Eudoxean comparison, Thalesian proportions, and straightedge homothety without arithmetic.

The [Lean proof guide](lean/PROOF_PLAN.md) lists the formal statements for each section and their mathlib correspondences.

## 2. The Five Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our static spatial ontology begins with five axioms ([shared Lean formalization](../lean/ObserverAxioms.lean)):

<!-- DO NOT EDIT THE FIVE AXIOMS BELOW without explicit authorization from the user approving specific wording changes. -->
* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no background space, energy, mass, or metric time.

* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a nonempty domain of creations $\mathcal{P}$ permitting more than one entity. No uncreated entities are assumed to exist in advance of $\mathcal{O}$'s constructions.

* **Axiom 3 (Distinguishability):** Every creation is distinct from every other creation; given $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether $a$ and $b$ are the same creation ($a = b$) or different creations ($a \neq b$).

* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether $a$ and $b$ are strictly less different from each other than $c$ and $d$ are, written $(a, b) \prec (c, d)$. $\mathcal{O}$ can also directly decide whether the two differences are equal, written $ab \equiv cd$.

* **Axiom 5 (Dissimilarity at Creation):** When creating an entity, $\mathcal{O}$ chooses how each new pairwise difference ranks among all old and new differences, allowing ties and preserving the order among the old differences.
<!-- END PROTECTED AXIOMS: Never edit the text of the five axioms above without explicit authorization from the user approving specific wording changes. -->

*Note on notation:* Letters and subscripts such as $a$, $e_1$, and $p_0$ are the author's notation for creations. Two expressions can denote the same creation, as when $c_1=c_2$. If an observer creates a name for an object, that name is itself a separate creation. The constructions below present the objects themselves and use no naming or lookup operation.

### 2.1 Consistency Conditions on Axioms 4 and 5

The comparisons read under Axiom 4 and the rankings chosen at creation under Axiom 5 obey the same four coherence properties for all $a, b, c, d, e, f \in \mathcal{P}$:

1. **Irreflexivity and Asymmetry:** Never $(a, b) \prec (a, b)$; if $(a, b) \prec (c, d)$, then never $(c, d) \prec (a, b)$.

2. **Transitivity of Strict Difference and Incomparability:** If $(a, b) \prec (c, d)$ and $(c, d) \prec (e, f)$, then $(a, b) \prec (e, f)$. The strict order characterizes Axiom 4's direct judgment of **equidifference (congruence)**.

   $$
   ab \equiv cd \iff \neg\bigl((a, b) \prec (c, d)\bigr) \land \neg\bigl((c, d) \prec (a, b)\bigr).
   $$

   We write $(a, b) \preceq (c, d)$ for $(a, b) \prec (c, d) \lor ab \equiv cd$. We require $\equiv$ to be transitive (making $\preceq$ a total preorder on pairs).

3. **Symmetry:** $ab \equiv ba$.

4. **No Self-Difference:** There is no difference between a creation and itself: all self-pairs are equidifferent ($aa \equiv bb$), and for all $a \neq b$, $(a, a) \prec (a, b)$.

From (1)–(4) it follows immediately that $\equiv$ is an equivalence relation on pairs, that $ab \equiv cc$ implies $a = b$ (identity of congruence), and that congruent pairs are freely substitutable inside $\prec$: if $ab \equiv a'b'$, $cd \equiv c'd'$, and $(a, b) \prec (c, d)$, then $(a', b') \prec (c', d')$. Note that with only two distinct creations $a \neq b$, No Self-Difference gives $(a, a) \prec (a, b)$ while $ab \equiv ba$, so comparing degrees of difference among *distinct* creations—such as $(a, b) \prec (a, c)$—requires at least three distinct creations. No numbers have been introduced as primitive data. A pair $(a, b)$ does not carry a numerical length; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs. [Lean proofs of the comparison order](lean/RelationalSpace/Comparison/Order.lean)

## 3. Comparative Dissimilarity Space: Loci, Betweenness, and Finite Realizations

Before adopting any geometric constraint, we call a domain $\mathcal{P}$ obeying Axioms 2–5 and the four comparison consistency conditions of Section 2.1 a **comparative dissimilarity space**. Everything in this section holds in any comparative dissimilarity space; nothing here restricts the space to be neutral, two-dimensional, flat, or Archimedean. Its comparison structure matches what Keller and Petrov (2020) call an *ordinal space*, and its starting data—an order on pairwise dissimilarities with no numerical distances—are those of nonmetric multidimensional scaling (Shepard, 1962; Kruskal, 1964).

### 3.1 Dissimilarity Balls, Spheres, and Product Dissimilarity

Given a center creation $a \in \mathcal{P}$ and a boundary creation $b \in \mathcal{P}$, define the **closed dissimilarity ball** $D(a; b)$ and **dissimilarity sphere (circle)** $S(a; b)$ purely via Axiom 4 (representing the loci of potential positions reachable by $\mathcal{O}$ inside $\mathcal{P}$):

$$
D(a; b) = \{ x \in \mathcal{P} \mid (a, x) \preceq (a, b) \},
$$

$$
S(a; b) = \{ x \in \mathcal{P} \mid ax \equiv ab \}.
$$

By convenient extension, when the second argument is a segment $s = \overline{pq}$ rather than a boundary point, we write

$$
D(a; s) = \{ x \in \mathcal{P} \mid (a, x) \preceq (p, q) \}, \qquad S(a; s) = \{ x \in \mathcal{P} \mid ax \equiv pq \}
$$

for the closed ball and sphere centered at $a$ with radius congruent to $s$. By No Self-Difference, $D(a; a) = \{a\}$, while for any $b \neq a$, both $a$ and $b$ belong to $D(a; b)$.

![Closed dissimilarity ball and boundary sphere](figures/dissimilarity_ball_sphere.svg)

*Figure 1.* Closed dissimilarity ball $D(a; b)$ and boundary sphere $S(a; b)$ defined purely from comparative dissimilarity $\prec$ and congruence $\equiv$, partitioning creations into interior ($x_1$), boundary ($x_2$), and exterior ($x_3$) points.

**Product Dissimilarity on Multi-Creation States.** When a state consists of an ordered tuple of points on component loci $C_1, C_2 \subseteq \mathcal{P}$—such as $(x, y) \in C_1 \times C_2$—the observer compares state differences purely via Axiom 4 using the **maximum component dissimilarity**: given $(x_1, y_1)$ and $(x_2, y_2)$, define their product dissimilarity to be the larger (under $\preceq$) of $(x_1, x_2)$ and $(y_1, y_2)$. A closed product dissimilarity neighborhood of radius segment $\varepsilon$ around $(x', y')$ is therefore exactly $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$. [Lean proof for the maximum-component neighborhood](lean/RelationalSpace/Comparison/Loci.lean)

### 3.2 Metric-Free Betweenness and Elementary Loci

In Tarski's axiomatization of Euclidean geometry (Tarski, 1959; Tarski and Givant, 1999), lines, planes, angles, and congruence rest on just two primitives: congruence ($ab \equiv cd$) and **betweenness** ($B(a, b, c)$, read "$b$ lies on the closed segment joining $a$ and $c$"). Betweenness need not be added as an independent primitive—it is definable directly from Axiom 4 via ball tangency. Definition 1 below is the definition of $B$ from the segment order $\le$ given by Tarski and Givant (1999, Section 5), who credit the result essentially to Pieri (1908) and follow the argument of Robinson (1959); they also observe that the quaternary relation $ab \le cd$ can serve as the only primitive notion of Euclidean geometry in every dimension.

**Definition 1 (Betweenness).** A creation $b$ lies *between* $a$ and $c$, denoted $B(a, b, c)$, if and only if $b$ is the unique point common to the closed dissimilarity balls centered at $a$ and $c$ passing through $b$:

$$
B(a, b, c) \iff D(a; b) \cap D(c; b) = \{b\}.
$$

**Proposition 1 (Elementary Properties of Betweenness).** Under the consistency conditions of Section 2.1:

1. $B(a, a, c)$ and $B(a, c, c)$ hold for all $a, c \in \mathcal{P}$.

2. $B(a, b, c) \iff B(c, b, a)$.

3. $B(a, b, a) \iff b = a$.

4. *Strict monotonicity along segments:* If $B(a, b, c)$ and $b \neq c$, then $(a, b) \prec (a, c)$.

*Proof.* (1) Since $D(a; a) = \{a\}$ and $(c, a) \preceq (c, a)$ implies $a \in D(c; a)$, we have $D(a; a) \cap D(c; a) = \{a\}$. The second identity is symmetric. (2) Immediate from symmetry of set intersection. (3) If $B(a, b, a)$, then $D(a; b) = \{b\}$. Since $(a, a) \preceq (a, b)$ always gives $a \in D(a; b)$, it follows that $a = b$. Conversely, $D(a; a) = \{a\}$. (4) Suppose for contradiction that $(a, c) \preceq (a, b)$. Then $c \in D(a; b)$. By No Self-Difference, $(c, c) \preceq (c, b)$, so $c \in D(c; b)$ as well. Hence $c \in D(a; b) \cap D(c; b) = \{b\}$, forcing $c = b$, a contradiction. Because $\preceq$ is a total preorder (Section 2.1), it follows that $(a, b) \prec (a, c)$. $\blacksquare$ [Lean proof of Proposition 1](lean/RelationalSpace/Comparison/Betweenness.lean)

In Euclidean space, for any $b \notin \{a, c\}$, the intersection $D(a; b) \cap D(c; b)$ collapses to $\{b\}$ if and only if the two spheres $S(a; b)$ and $S(c; b)$ are externally tangent at $b$—which occurs precisely when $b$ lies strictly between $a$ and $c$ on the straight segment $\overline{ac}$ (at the endpoints $b = a$ or $b = c$, one of the two balls degenerates to $\{b\}$ itself).

![Metric-free betweenness via external tangency of dissimilarity balls](figures/betweenness_tangent.svg)

*Figure 2.* Betweenness $B(a, b, c)$ characterized by external tangency of the closed dissimilarity balls $D(a; b)$ and $D(c; b)$ at the unique common point $b$.

![Failure of betweenness when dissimilarity balls overlap](figures/betweenness_overlap.svg)

*Figure 3.* Non-betweenness ($\neg B(a, b, c)$): when $b$ lies off segment $\overline{ac}$, $D(a; b)$ and $D(c; b)$ intersect in a lens containing both $b$ and its reflection $b'$ across $L(a, c)$.

From congruence ($\equiv$) and betweenness ($B$), define the standard synthetic loci (requiring no parallel postulate or dimension bound to state):

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.

* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ (when unique) is the **midpoint** $\mu(a, b)$ (with the convention $\mu(a, a) = a$). A line $L'$ is **perpendicular** to $L(a, b)$ at $\mu(a, b)$ if every point of $L'$ belongs to $H(a, b)$.

* **Planes and Parallelism:** Given three non-collinear points $a, b, c$, the plane $\Pi(a, b, c)$ is generated by all lines meeting two sides of $\triangle abc$ at distinct points. (In the generated Euclidean plane of Section 4.2, every point lies on a line through one vertex and a distinct point on the opposite closed side; [Lean proof](lean/RelationalSpace/Constructible/TrianglePlane.lean).) Two coplanar lines are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

### 3.3 Finite Comparison Tables, Rulers, and Non-Euclidean Countermodels

**Finite realization of comparison tables.** Given a nonempty finite set of labels and a ranking of its pairs satisfying Section 2.1, the observer can realize the table one creation at a time. Use Axiom 2 to create the first point. Its only pair is a self-pair. At each subsequent creation, use Axiom 5 to rank all pairs involving the new label as prescribed by the table. The restriction of the table to the earlier labels agrees with all comparisons already chosen. After the last creation every comparison agrees with the table. [Lean realization by successive creations](lean/RelationalSpace/Finite/Tables.lean)

In particular, starting with distinct $a,b$, create $c$ with $ac \equiv bc \equiv ab$. This gives an equilateral seed. None of the three points lies between the other two, since Proposition 1(4) would then require one side to rank strictly below another. [Lean construction of the equilateral seed](lean/RelationalSpace/Finite/Creation.lean)

One choice also gives a straight ruler. The observer creates an origin and successive endpoints under Axiom 2 and chooses the rankings of their differences under Axiom 5. To exhibit a coherent choice for every finite stage, the proof assigns each endpoint a tally of the extensions made up to its creation (each tally entry being a potential creation of an external observer, the analyst, rather than an extra primitive of $\mathcal{O}$). It ranks an interval by the number of extensions between its endpoints. Each new endpoint therefore preserves every earlier comparison, consecutive intervals tie, and Definition 1 agrees with the order of the endpoints along the chain. Given the endpoints of two intervals, the observer can inspect their differences directly under Axiom 4.

The same bookkeeping verifies bisection. In the proof, doubling each old tally preserves the rankings. The sum of the two original endpoint tallies then specifies the midpoint in the refined scale. If that position already has a creation, it serves as the midpoint. Otherwise Axioms 2 and 5 allow a fresh creation with the prescribed rankings. In either case it is the unique point between the endpoints whose two half-intervals tie. [Lean ruler proof](lean/RelationalSpace/Finite/RulerGeometry.lean) · [Lean midpoint proof](lean/RelationalSpace/Finite/RulerGrid.lean)

A different choice illustrates why Definition 1 specifies a domain. Start with just two distinct points $a,c$ and create $b$ with $ab \equiv bc$ and $(a,b) \prec (a,c)$. Then $D(a;b)=\{a,b\}$ and $D(c;b)=\{c,b\}$, so $b$ is the unique equidifferent point between $a$ and $c$. Now create $d$ with $ad \equiv ab$, $cd \equiv cb$, and $bd \equiv ab$. Both balls now contain $d$ as well as $b$. Every old pair keeps its rank relative to every other old pair, yet $B(a,b,c)$ ceases to hold.

The **equidifferent (discrete-metric) counterexample** is another choice available at every creation. On a domain $\mathcal{P}$ with at least three distinct creations, declare $(x, x) \prec (y, z)$ whenever $y \neq z$, and declare all pairs of distinct creations equidifferent ($xy \equiv zw$ for all $x \neq y$ and $z \neq w$). Every condition of Section 2.1 is satisfied. Yet for any three distinct creations $a, b, c$, we have $D(a; b) = \mathcal{P}$ and $D(c; b) = \mathcal{P}$, so $D(a; b) \cap D(c; b) = \mathcal{P} \neq \{b\}$. No point lies strictly between two distinct points, so a segment with distinct endpoints has no midpoint. The degenerate segment still has $\mu(a,a)=a$. [Lean proofs of both counterexamples](lean/RelationalSpace/Finite/Countermodels.lean)

Everything through Section 3.3 holds in an arbitrary **comparative dissimilarity space** (using only Axioms 2–5 and Section 2.1). As the two counterexamples show, comparison consistency alone leaves the geometry open: to narrow a comparative dissimilarity space to a flat two-dimensional Archimedean Euclidean domain, the observer must make explicit structural choices under Axiom 5.

## 4. Constraining Space to a Constructible Euclidean Plane

We now separate what is already derived in any comparative dissimilarity space from the explicit sequence of named geometric breakpoints that narrow the observer's domain to a countable *constructible Euclidean plane* (Tarski and Givant, 1999; cf. Beeson, 2015, for intuitionistic constructive variants). Throughout, our metatheory uses classical logic (as in the trichotomy and proof by contradiction in Proposition 1(4)).

### 4.1 Breakpoints from Comparative Dissimilarity Space to an Archimedean Euclidean Plane

**Already derived in any comparative dissimilarity space (Axioms 2–4, Section 2.1, and Definition 1):** Reflexivity ($ab \equiv ba$), transitivity of congruence, identity of congruence ($ab \equiv cc \implies a = b$), and identity of betweenness ($B(a, b, a) \implies a = b$, Proposition 1(3)).

To narrow a comparative dissimilarity space to an ambient classical two-dimensional Archimedean Euclidean model $\mathcal{E}$ satisfying the standard Tarski axioms with circle-intersection closure, the observer passes through **four named geometric breakpoints**:

1. **Breakpoint 1 — Neutral Space:** Adopting the standard axioms of *neutral* (also called *absolute*) synthetic geometry with circle-intersection closure rules out discrete and betweenness-breaking comparison tables (such as Section 3.3's countermodels) while leaving dimension, curvature/parallelism, and Archimedean scale open. *(We use the standard term "neutral space" rather than "absolute space" to avoid confusion with Newton's background space.)*

   * *Segment construction:* Given $a, b, c, d \in \mathcal{E}$, there exists $x \in \mathcal{E}$ with $B(a, b, x)$ and $bx \equiv cd$.

   * *Five-segment congruence:* If $a \neq b$, $B(a, b, c)$, $B(a', b', c')$, $ab \equiv a'b'$, $bc \equiv b'c'$, $ad \equiv a'd'$, and $bd \equiv b'd'$, then $cd \equiv c'd'$. [Verification on the constructed plane](lean/RelationalSpace/Breakpoints/NeutralSpace.lean)

   * *Inner Pasch rule:* If $B(a, p, c)$ and $B(b, q, c)$, there exists $x \in \mathcal{E}$ with $B(p, x, b)$ and $B(q, x, a)$.

   * *Line–circle and circle–circle intersection closure:* Whenever a segment $\overline{pq}$ (or a circle $C_1$) contains one point strictly inside a dissimilarity ball $D(o; s)$ and one point strictly outside $D(o; s)$, it meets the boundary circle $S(o; s)$.

2. **Breakpoint 2 — Neutral Plane:** Constraining a neutral space to two dimensions fixes a plane rather than a one-dimensional line or a three- or higher-dimensional space:

   * *Two-dimensionality ($d = 2$):* There exist three non-collinear points, and any three points equidistant from two distinct points $a \neq b$ are collinear.

3. **Breakpoint 3 — Euclidean Plane:** Branching away from hyperbolic or other non-Euclidean planes by adopting flat parallelism narrows a neutral plane to a **Euclidean plane**:

   * *Euclid's parallel rule:* Given a line $L$ and a point $p \notin L$, there is at most one line through $p$ parallel to $L$. [Uniqueness on the constructed plane](lean/RelationalSpace/Breakpoints/PlaneIncidence.lean)

   By Tarski's classical representation theorem for elementary Euclidean geometry with circle-intersection closure (Tarski, 1959, Theorem 6; Tarski and Givant, 1999), Breakpoints 1–3 together guarantee that $\mathcal{E}$ is coordinatized over a Euclidean ordered field $K$ (an ordered field closed under positive square roots).

4. **Breakpoint 4 — Archimedean Euclidean Plane:** Ruling out infinitesimal or infinitely remote separations narrows a Euclidean plane to an **Archimedean Euclidean plane**:

   * *Archimedean (Eudoxean) comparability:* For any $a, b, c, d \in \mathcal{E}$ with $a \neq b$ and $c \neq d$, concatenating finitely many congruent copies of $\overline{ab}$ end-to-end along ray $\overrightarrow{cd}$ eventually produces a point $p$ with $B(c, d, p)$ (no nonzero difference is infinitely larger than another). [Finite segment copies in the constructed frame](lean/RelationalSpace/Breakpoints/Archimedean.lean)

   Archimedean comparability forces $K$ to be Archimedean, so $K$ embeds uniquely as an ordered subfield of $\mathbb{R}$, and $\mathcal{E}$ embeds (up to uniform scaling of a reference segment) into $\mathbb{R}^2$. *(Note that combining Breakpoints 1 and 4 without requiring two-dimensionality or Euclid's parallel rule defines an **Archimedean neutral space**—and along any single line, an **Archimedean line**.)*

### 4.2 Breakpoint 5: Constructible Euclidean Plane

Breakpoints 1–4 specify an ambient **Archimedean Euclidean plane** $\mathcal{E}$, but leave open how many points exist in the observer's domain (for instance, whether $\mathcal{E}$ is an uncountable continuum). To match Axiom 2 (no uncreated points), a fifth breakpoint restricts the domain to the countable compass-and-straightedge closure of a finite seed, yielding the **constructible Euclidean plane** $\Pi$.

**Explicit Finite-Output Generation of the Constructible Plane $\Pi$.** Existential axioms alone do not specify a unique "least" generated domain because degenerate hypotheses can admit infinitely many witnesses (for instance, in segment construction with $a = b$, Proposition 1(1) yields $B(a, a, x)$ for every point $x$ on the circle $S(a; \overline{cd})$, so closing under *all* witnesses would pull in an entire uncountable circle in one step, whereas picking a single witness requires an explicit selection rule). To match Axiom 2 unambiguously inside an ambient Archimedean Euclidean model $\mathcal{E}$, realize the equilateral seed of Section 3.3 as $S_0 = \{o, e_1, e_2\} \subset \mathcal{E}$ ($o e_1 \equiv o e_2 \equiv e_1 e_2$, all distinct), perform any finite sequence of setup constructions (whose coherent Axiom 5 rankings are witnessed by the analyst's proof records below), let $S_{\text{setup}}$ consist of their designated outputs, and define the observer's constructible plane $\Pi \subseteq \mathcal{E}$ as the **least** subset containing $S_0 \cup S_{\text{setup}}$ closed under the following three **finite-output compass-and-straightedge operations** applied to previously constructed points (requiring $a \neq b$ to define a line $L(a, b)$ and $p \neq q$ to define a circle $S(o; \overline{pq})$):

* *Line–line intersection:* Given two distinct non-parallel lines $L(a, b)$ and $L(c, d)$, include their unique intersection point.

* *Line–circle intersection:* Given a line $L(a, b)$ and a circle $S(o; \overline{pq})$, whenever $L(a, b) \cap S(o; \overline{pq}) \neq \emptyset$, include every point of that intersection (one point at tangency, or two distinct points at a transverse crossing).

* *Circle–circle intersection:* Given two distinct circles $S(o_1; \overline{p_1 q_1})$ and $S(o_2; \overline{p_2 q_2})$ (meaning $o_1 \neq o_2$ or $\overline{p_1 q_1} \not\equiv \overline{p_2 q_2}$), whenever their intersection is nonempty, include every point of that intersection (one point at tangency, or two distinct points at a transverse crossing).

These three operations use the ambient lines and circles. Because each operation adds at most two uniquely determined points per finite tuple of already-posited points, $\Pi$ is uniquely defined, countable, and coordinatized over the smallest Euclidean subfield $K_0 = \mathbb{Q}^{\text{eucl}}(S_{\text{setup}}) \subseteq \mathbb{R}$ generated by the coordinates of $S_{\text{setup}}$ relative to $S_0$ (in particular, $K_0 = \mathbb{Q}^{\text{eucl}}$ when $S_{\text{setup}} = \emptyset$). [Lean characterization of the coordinate field](lean/RelationalSpace/Constructible/CoordinateField.lean)

![Equilateral seed, perpendicular bisector, and midpoint](figures/equilateral_seed_and_bisector.svg)

*Figure 4.* Equilateral seed $S_0 = \{o, e_1, e_2\}$ with congruent sides and compass circles $S(o; e_1)$ and $S(e_1; o)$, whose intersections $e_2, e_2'$ generate the perpendicular bisector $H(o, e_1)$ and midpoint $\mu(o, e_1)$.

**Witnessing Coherent Axiom 5 Choices via Analyst Mark Records.** To exhibit a planar Euclidean extension of the equilateral seed's rankings—showing constructively that the observer *can* make coherent Axiom 5 choices satisfying Breakpoints 1–5—the proof represents each creation by a pair of signed mark records relative to the two sides of the equilateral seed. Any such mark is a potential creation of a separate observer, the analyst, used strictly for the proof's bookkeeping to witness that coherent Axiom 5 ranking choices exist; the geometric observer $\mathcal{O}$ itself has no primitive mark-list data structure, posits only its own creations, and reads pairwise differences solely through Axiom 4. Each signed record in the proof has two lists of marks, for opposite contributions, and a nonempty denominator list. Copying and cancelling blocks implements addition, multiplication, reciprocal of a nonzero record, strict comparison, and equality. For two points, let $u,v$ denote the differences of their respective records. The record for $u^2+uv+v^2$ specifies the ranking the observer can choose under Axiom 5. These symbols abbreviate operations on marks. On the original ruler this rule preserves every comparison. Turning a displacement $(u,v)$ into $(-v,u+v)$ and placing the tip on the same base makes both new arms tie the base. [Lean construction and comparison proofs](lean/RelationalSpace/Constructible/MarkedPlane.lean)

The proof represents an element of a square root extension by a pair of earlier records. The sign of such a record is decidable by comparisons in the preceding stage, down to cancellation of marks. In the proof, each intersection instruction above takes previously created points as input, solves a linear or quadratic relation on their records, reuses an existing creation at each matching position, and specifies the Axiom 5 rankings for each newly created intersection point. In the real interpretation of the equilateral frame, the returned creations are exactly the common points of the specified loci. Finite runs from the equilateral seed reach exactly its least closure under the three operations. The same proof applies after any finite setup whose points have been assigned records by finite constructions. A setup point acquires its position by such a construction, and its coordinates over $K_0$ describe the constructed point. [Intersection procedures](lean/RelationalSpace/Constructible/IntersectionSteps.lean) · [Lean proof of exact generation](lean/RelationalSpace/Constructible/GeneratedPlane.lean)

**Betweenness Agreement and Euclidean Closure on $\Pi$.** In what follows, Definition 1 uses all of $\Pi$. Its betweenness agrees with ambient betweenness on points of $\Pi$. In the proof's records, this betweenness on three created points is decided by checking collinearity of their records and comparing each distance to the middle point with the distance between the endpoints. [Lean equivalence with Euclidean betweenness](lean/RelationalSpace/Constructible/IncidenceTestsModel.lean) An ambient singleton intersection of the two balls remains a singleton in $\Pi$ because it contains $b$. Conversely, suppose $b$ is off the ambient segment from $a$ to $c$. If $a=c$, then $a$ is a second common point. If $a,b,c$ are collinear with $a\ne c$, the endpoint nearer to $b$ lies in both balls. Otherwise the two circles centered at $a$ and $c$ through $b$ meet again at the reflection of $b$ across $L(a,c)$. Circle–circle closure includes that second point in $\Pi$, so the intersection there also fails to be a singleton.

These facts give the Euclidean rules of Section 4.1 for $\Pi$. [Lean proofs of the neutral rules](lean/RelationalSpace/Breakpoints/NeutralSpace.lean) · [Lean dimension proofs](lean/RelationalSpace/Breakpoints/NeutralPlane.lean) · [Lean proofs of incidence and parallelism](lean/RelationalSpace/Breakpoints/PlaneIncidence.lean) Five-segment congruence and the dimension bound follow from agreement with ambient betweenness and congruence. The seed supplies three non-collinear points, and line–line closure gives the ambient parallelism relation. Archimedean comparability follows because each of the finitely many segment transports required in $\mathcal{E}$ can be performed in $\Pi$ by the segment construction below. Line–circle and circle–circle crossing closure follow immediately from the second and third operations (without requiring Dedekind completeness or non-quadratic roots). For *segment construction* on $a, b, c, d \in \Pi$, take $x = b$ if $c = d$, take the unique point of $L(a, b) \cap S(b; \overline{cd}) \subset \Pi$ satisfying $B(a, b, x)$ if $a \neq b$ and $c \neq d$, and if $a = b$ and $c \neq d$, pick any posited $u \in \Pi \setminus \{a\}$ (available from $S_0$) and take either point of $L(a, u) \cap S(a; \overline{cd}) \subset \Pi$. For *inner Pasch* on $B(a, p, c)$ and $B(b, q, c)$, either the configuration is degenerate (so an existing vertex or $p$ or $q$ in $\Pi$ witnesses $x$) or $L(p, b)$ and $L(q, a)$ are distinct non-parallel lines whose unique intersection lies in $\Pi$ by the first operation.

**Order–Transport Compatibility and External $\mathbb{R}^2$ Embedding.** Because the Euclidean representation theorem governs $(B, \equiv)$ while our observer starts with a primitive comparison $\prec$ on *all* pairs, we verify directly that $\prec$ agrees identically with synthetic segment transport and hence with standard Euclidean distance under the embedding of $\Pi$ into $\mathbb{R}^2$. *(Note that the proof of Proposition 2 below relies only on Section 2.1, Proposition 1(4), and ray segment transport from Breakpoint 1—it already holds in any **neutral space** and does not depend on Euclid's parallel rule.)*

**Proposition 2 (Order–Transport Compatibility).** Under Axioms 2–4, Section 2.1, Definition 1, and the constructive Euclidean plane rules above, let $a, b, c, d \in \Pi$ with $c \neq d$, and let $b'$ be the unique point on ray $\overrightarrow{cd}$ satisfying $cb' \equiv ab$. Then

$$
(a, b) \prec (c, d) \iff \bigl(B(c, b', d) \land b' \neq d\bigr).
$$

(When $c = d$, No Self-Difference gives $\neg((a, b) \prec (c, c))$ immediately.)

*Proof.* Because $b' \in \overrightarrow{cd}$, either $B(c, b', d)$ or $B(c, d, b')$.

* If $B(c, b', d)$ and $b' \neq d$, then Proposition 1(4) yields $(c, b') \prec (c, d)$. Since $ab \equiv cb'$, substitution of congruent pairs inside $\prec$ (Section 2.1) yields $(a, b) \prec (c, d)$.

* If $b' = d$, then $ab \equiv cd$, so $\neg((a, b) \prec (c, d))$.

* If $B(c, d, b')$ and $b' \neq d$, then Proposition 1(4) yields $(c, d) \prec (c, b')$, whence $(c, d) \prec (a, b)$ by congruence substitution and therefore $\neg((a, b) \prec (c, d))$ by asymmetry.

Hence $(a, b) \prec (c, d)$ holds if and only if $B(c, b', d) \land b' \neq d$. $\blacksquare$ [Lean proof for a supplied transport point](lean/RelationalSpace/Breakpoints/OrderTransport.lean) · [Existence and uniqueness on the constructed plane](lean/RelationalSpace/Constructible/PlaneBetweenness.lean)

![Order-transport compatibility via segment transfer](figures/order_transport.svg)

*Figure 5.* Order–transport compatibility (Proposition 2): transferring segment $\overline{ab}$ onto ray $\overrightarrow{cd}$ via $S(c; \overline{ab})$ locates $b'$ with $cb' \equiv ab$, so $(a, b) \prec (c, d)$ holds if and only if $b'$ lies strictly between $c$ and $d$.

Sending the sides of the equilateral seed to unit vectors at an angle of $60^\circ$ embeds the generated plane $\Pi$ in $\mathbb{R}^2$. In this embedding, the observer's strict order on pairs agrees in both directions with strict comparison of Euclidean distances, and Proposition 2 gives the same order by segment transport. [Lean embedding and countability proofs](lean/RelationalSpace/Constructible/EuclideanPlane.lean) **Crucially, this embedding into $\mathbb{R}^2$ is strictly an external analytical lens** used in metatheoretic proofs: $\mathcal{O}$ itself manipulates only finitely posited points and qualitative relations inside $\Pi$, with circles and disks denoting potential loci where compass constructions may posit creations on demand.

### 4.3 Proportions and Scaling Without Arithmetic

Constructive Euclidean geometry supports two number-free notions of proportion (Euclid, *Elements*, Books V and VI), which enter at different breakpoints of Section 4.1:

1. **Eudoxean Comparison (Euclid, Book V — Archimedean Neutral Space, Breakpoints 1 and 4):** Given a segment $\overline{ab}$ and a ray starting at $o$, $\mathcal{O}$ constructs finitely iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing two such finite chains along a common ray yields a single comparison between multiples without numerical division; Eudoxean *equality* of two ratios (Euclid, *Elements*, Book V, Definition 5) requires matching order across *every* pair of positive multiplicities, whereas the Thalesian parallel-line test below gives $\mathcal{O}$ a finite procedure for deciding equality of ratios directly once a **Euclidean plane** (Breakpoint 3) is adopted.

2. **Thalesian Proportion and Homothety (Euclid, Book VI — Euclidean Plane, Breakpoint 3):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written

   $$
   (o, a) : (o, b) :: (o, c) : (o, d),
   $$

   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

In the proof, the finite comparison of signed mark records for constructed segments agrees with the Eudoxean test even for incommensurable lengths. On the two rays above the parallel-line test gives the same answer. Two lines with different directions have a unique crossing in the constructible domain, even when the observer has yet to create that crossing. [Lean proofs for equimultiples and Thalesian proportion](lean/RelationalSpace/Proportions/Geometry.lean)

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x \notin L(o, u)$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$ (if $x \in L(o, u) \setminus \{o\}$, one first scales an auxiliary point $w \notin L(o, u)$ to $w'$ using $(u, v)$, and then scales $x$ using $(w, w')$; the center $o$ itself remains fixed). [Lean proof of the parallel-line construction](lean/RelationalSpace/Constructible/PlaneConstructions.lean)

![Thalesian proportion and homothety by parallel lines](figures/thalesian_homothety.svg)

*Figure 6.* Thalesian proportion and homothety without arithmetic: given center $o$ and reference pair $(u, v)$ on $R_0$, the line through $v$ parallel to $L(u, x)$ intersects $\overrightarrow{ox}$ at $x'$.

## 5. Relation to Existing Literature and Conclusion

Defining Euclidean space from comparative dissimilarity and equidistance follows Euclid's *Elements* (Books I, III, V, and VI), Mario Pieri's point-and-sphere geometry (Pieri, 1908), Alfred Tarski's number-free axiomatization of elementary geometry (Tarski, 1959; Tarski and Givant, 1999), and constructive Tarski geometry (Beeson, 2015). Taking the comparison of pairs as the sole primitive and defining betweenness from it by ball tangency follows Pieri (1908), Robinson (1959), and Tarski and Givant (1999, Section 5); the comparison structure of Sections 2.1 and 3 matches the ordinal spaces of Keller and Petrov (2020) and shares its ordinal starting point with nonmetric multidimensional scaling (Shepard, 1962; Kruskal, 1964). The paper situates geometric structure within the relational tradition of Leibniz, Mach (1883), Barbour (1999), and Rovelli (2002). Rather than adjoining second-order Dedekind continuity, our construction uses explicit finite-output compass-and-straightedge generation inside an Archimedean Euclidean model, providing line–circle and circle–circle crossing closure without uncreated transcendental points.

In summary, starting from the *pre-geometric ground* of Axioms 1–5 and the comparison consistency conditions of Section 2.1 yields a **comparative dissimilarity space** supporting dissimilarity balls, spheres, maximum-component product dissimilarity, metric-free betweenness, elementary loci, and finite realizations of arbitrary coherent comparison tables (Section 3)—without forcing space to be Euclidean. Narrowing to flat two-dimensional Archimedean Euclidean space proceeds through five named structural breakpoints under Axiom 5: **neutral space**, **neutral plane**, **Euclidean plane**, **Archimedean Euclidean plane** (Section 4.1), and **constructible Euclidean plane** $\Pi$ (Section 4.2). Using finite mark records and their square-root extensions (with each mark understood as a potential creation of an external analyst) as metatheoretic proof bookkeeping establishes that such coherent Axiom 5 choices exist at every creation and generate $\Pi$, while the geometric observer $\mathcal{O}$ itself posits creations and compares differences solely through Axioms 2–5—satisfying order–transport compatibility (Proposition 2), agreement with Euclidean distance in an external $\mathbb{R}^2$ embedding, and number-free Eudoxean and Thalesian proportions and homothety (Section 4.3).

## References

* Barbour, J. (1999). *The End of Time: The Next Revolution in Physics*. Oxford University Press.
* Beeson, M. (2015). A constructive version of Tarski's geometry. *Annals of Pure and Applied Logic*, 166(11), 1199–1273. https://doi.org/10.1016/j.apal.2015.07.006 (arXiv:1407.4399)
* Euclid. (c. 300 BCE). *Elements*, Books I, III, V, and VI. (Trans. T. L. Heath, Dover Publications, 1956.)
* Keller, K., & Petrov, E. (2020). Ordinal spaces. *Acta Mathematica Hungarica*, 160(1), 119–152. https://doi.org/10.1007/s10474-019-00972-z (arXiv:2412.17391)
* Kruskal, J. B. (1964). Multidimensional scaling by optimizing goodness of fit to a nonmetric hypothesis. *Psychometrika*, 29(1), 1–27.
* Mach, E. (1883). *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (*The Science of Mechanics*). Brockhaus.
* Pieri, M. (1908). La geometria elementare istituita sulle nozioni di 'punto' e 'sfera'. *Memorie di Matematica e di Fisica della Società Italiana delle Scienze*, Series 3, 15, 345–450.
* Robinson, R. M. (1959). Binary relations as primitive notions in elementary geometry. In L. Henkin, P. Suppes, & A. Tarski (Eds.), *The Axiomatic Method, with Special Reference to Geometry and Physics* (pp. 68–85). North-Holland.
* Rovelli, C. (2002). Partial observables. *Physical Review D*, 65(12), 124013.
* Shepard, R. N. (1962). The analysis of proximities: Multidimensional scaling with an unknown distance function. I. *Psychometrika*, 27(2), 125–140.
* Tarski, A. (1959). What is elementary geometry? In L. Henkin, P. Suppes, & A. Tarski (Eds.), *The Axiomatic Method, with Special Reference to Geometry and Physics* (pp. 16–29). North-Holland.
* Tarski, A., & Givant, S. (1999). Tarski's system of geometry. *Bulletin of Symbolic Logic*, 5(2), 175–214.
