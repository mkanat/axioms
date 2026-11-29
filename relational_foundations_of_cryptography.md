# Relational Foundations of Cryptography: Deriving Space, Time, and Uncollapsible Secrecy Without Numbers

## Abstract

Standard cryptographic theory presupposes a rich mathematical substrate: integers, finite algebraic groups, discrete bitstrings, Turing machines, and an external, step-counted parameter of time. This paper asks whether the essential architecture of cryptography can instead be derived from a minimal, pre-geometric, observer-based ontology containing no assumed numbers, coordinates, or background spacetime. Starting strictly from five relational axioms—an immaterial observer capable of creation, binary distinguishability, comparative dissimilarity, and coupled variation—we reconstruct continuous Euclidean geometry via metric-free betweenness and Eudoxean proportions, and relational time via a coupled oscillator paired with a geometric witness ray. We then show that five axioms alone generate dynamics without secrecy, and introduce two minimal cryptographic postulates: epistemic partitioning across multiple observers and bounded sequential evaluation. Within this number-free framework, we establish the *Hiding-the-Difference Principle* and the *Collapse Theorem* for monotonic, isometric, and proportion-preserving chains. Finally, we derive four minimal cryptographic constructions purely from synthetic geometry—culminating in the *Dual-Circle Chord-Swing Cipher*, a compass-and-straightedge reversible cipher uniting competing reference frames, non-monotonic folding, alternating cross-coupling, and cyclic wrapping—and prove why error amplification in continuous uncollapsible chains forces the emergence of threshold regions, dead zones, and active discretization.

---

## 1. Introduction

Modern cryptography is ordinarily built atop discrete mathematics. Claude Shannon's information-theoretic framework presupposes probability distributions over finite alphabets; computational cryptography presupposes Turing machines or Boolean circuits, integer complexity classes, and algebraic structures such as modular rings and elliptic curves. In all of these treatments, space, time, and number are taken as unexamined primitives.

A parallel tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach to Julian Barbour, Carlo Rovelli, and the Page–Wootters mechanism—takes the opposite stance: neither absolute space nor absolute time is fundamental. Geometry and duration emerge instead from internal relations among distinguishable states.

This paper bridges these two programs. We start from five minimal axioms describing a non-spatiotemporal observer who can create distinct entities, compare how different pairs of entities are from one another, and declare how one difference varies with another. Crucially, **we do not assume that numbers exist**. No real-valued metrics, coordinate grids, integer counts, or binary strings are permitted as primitives.

From this austere starting point, we pursue three goals:

1. **Synthetic Reconstruction:** Derive continuous Euclidean space (with arbitrarily fine, perpetually differentiated points), geometric proportions, and relational time strictly from comparative dissimilarity and coupled variation.
2. **Cryptographic Axiomatics:** Identify the exact additional postulates required to turn a relational universe into a cryptographic arena, and characterize security and cipher collapse in purely geometric terms.
3. **Minimal Constructions:** Derive the simplest possible forms of secrecy—unconditional possibilistic masking, one-way folding, reversible uncollapsible encryption, and difference-controlled modulation—using only synthetic geometry, and demonstrate how the tension between sensitivity and accuracy drives continuous ciphers toward discrete thresholding.

---

## 2. The Five Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our ontology begins with five axioms:

* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no space, energy, mass, or time.
* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a domain of creations $\mathcal{P}$.
* **Axiom 3 (Distinguishability):** For any two creations $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether they are identical ($a = b$) or distinct ($a \neq b$).
* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether the difference between $a$ and $b$ is strictly less than the difference between $c$ and $d$, written $(a, b) \prec (c, d)$.
* **Axiom 5 (Coupled Variation):** $\mathcal{O}$ can declare timeless relational laws specifying how one difference varies in conjunction with another difference.

*Note on notation:* Throughout this paper, subscripts (such as $k_a, k_b$ or $p_0, p_1, p_2$) are used strictly as distinct syntactic labels guaranteed by Axiom 3, never as presupposed numerical quantities.

### 2.1 Consistency Conditions on Axiom 4

As stated, Axiom 4 permits an observer to make arbitrary, shifting comparisons. To yield a stable geometry rather than an inconsistent set of labels, we require $\prec$ to satisfy four minimal coherence properties for all $a, b, c, d, e, f \in \mathcal{P}$:

1. **Irreflexivity and Asymmetry:** Never $(a, b) \prec (a, b)$; if $(a, b) \prec (c, d)$, then never $(c, d) \prec (a, b)$.
2. **Transitivity of Strict Difference and Incomparability:** If $(a, b) \prec (c, d)$ and $(c, d) \prec (e, f)$, then $(a, b) \prec (e, f)$. Define **equidifference (congruence)** by
   $$ab \equiv cd \iff \neg\bigl((a, b) \prec (c, d)\bigr) \land \neg\bigl((c, d) \prec (a, b)\bigr),$$
   and write $(a, b) \preceq (c, d)$ for $(a, b) \prec (c, d) \lor ab \equiv cd$. We require $\equiv$ to be transitive (making $\preceq$ a total preorder on pairs).
3. **Symmetry:** $ab \equiv ba$.
4. **Minimal Self-Difference:** $aa \equiv bb$, and for all $a \neq b$, $(a, a) \prec (a, b)$.

No numbers have been introduced. A pair $(a, b)$ does not have a "length" in $\mathbb{R}$; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs.

---

## 3. Synthetic Space Without Numbers

To obtain continuous space, geometry, and proportions without assuming coordinates or arithmetic, we reconstruct the primitives of Alfred Tarski's and Euclid's synthetic geometry directly from $\prec$.

### 3.1 Dissimilarity Balls and Spheres

Given a center creation $a \in \mathcal{P}$ and a boundary creation $b \in \mathcal{P}$, define the **closed dissimilarity ball** $D(a; b)$ and **dissimilarity sphere (circle)** $S(a; b)$ purely via Axiom 4:

$$D(a; b) = \{ x \in \mathcal{P} \mid (a, x) \preceq (a, b) \},$$
$$S(a; b) = \{ x \in \mathcal{P} \mid ax \equiv ab \}.$$

By Minimal Self-Difference, $D(a; a) = \{a\}$, while for any $b \neq a$, both $a$ and $b$ belong to $D(a; b)$.

### 3.2 Metric-Free Betweenness

In Tarski's axiomatization of Euclidean geometry, the entire edifice of lines, planes, angles, and congruence rests on just two primitives: congruence ($ab \equiv cd$) and **betweenness** ($B(a, b, c)$, read "$b$ lies on the closed segment joining $a$ and $c$"). Remarkable economy is achieved by observing that betweenness need not be added as a sixth axiom—it is definable directly from Axiom 4 via ball tangency.

**Definition 1 (Betweenness).** A creation $b$ lies *between* $a$ and $c$, denoted $B(a, b, c)$, if and only if $b$ is the unique point common to the closed dissimilarity balls centered at $a$ and $c$ passing through $b$:

$$B(a, b, c) \iff D(a; b) \cap D(c; b) = \{b\}.$$

**Proposition 1 (Elementary Properties of Betweenness).** Under the consistency conditions of Section 2.1:
1. $B(a, a, c)$ and $B(a, c, c)$ hold for all $a, c \in \mathcal{P}$.
2. $B(a, b, c) \iff B(c, b, a)$.
3. $B(a, b, a) \iff b = a$.

*Proof.* (1) Since $D(a; a) = \{a\}$ and $(c, a) \preceq (c, a)$ implies $a \in D(c; a)$, we have $D(a; a) \cap D(c; a) = \{a\}$. The second identity is symmetric. (2) Immediate from symmetry of set intersection. (3) If $B(a, b, a)$, then $D(a; b) = \{b\}$. Since $(a, a) \preceq (a, b)$ always gives $a \in D(a; b)$, it follows that $a = b$. Conversely, $D(a; a) = \{a\}$. $\blacksquare$

In Euclidean space of any dimension, the intersection $D(a; b) \cap D(c; b)$ collapses to the single point $\{b\}$ if and only if the two spheres $S(a; b)$ and $S(c; b)$ are externally tangent at $b$—which occurs precisely when $b$ lies on the straight segment between $a$ and $c$. Whenever $b$ deviates from the segment, either the orthogonal projection of $b$ onto the line $ac$ or one of the endpoints $a, c$ lies strictly closer to both centers and thus enters the intersection.

### 3.3 Lines, Planes, Continuity, and Euclidean Closure

From congruence ($\equiv$) and betweenness ($B$), every classical Euclidean concept follows synthetically:

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.
* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ is the unique **midpoint** $m(a, b)$. A line $L'$ is **perpendicular** to $L(a, b)$ at $m$ if every point of $L'$ belongs to $H(a, b)$ (or equivalently, is equidistant from symmetric points on $L(a, b)$).
* **Planes and Parallelism:** Given three non-collinear points $a, b, c$, the plane $\Pi(a, b, c)$ is generated by all lines meeting two sides of $\triangle abc$. Two coplanar lines are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

To guarantee that $\mathcal{P}$ forms a continuous Euclidean space—specifically, one containing arbitrarily close, always differentiated points with no discrete gaps—we impose the standard synthetic closure laws of Tarski and Euclid (segment extension along any ray, the five-segment congruence law, Pasch's planar intersection axiom, Euclid's parallel axiom, a dimension axiom fixing how many mutually perpendicular lines can meet at a point, and Dedekind cut continuity along lines: if every point of a nonempty subset $X$ precedes every point of a nonempty subset $Y$ along a ray, there exists a separating point $z$ with $B(x, z, y)$ for all $x \in X, y \in Y$).

By Tarski's representation theorem, these purely qualitative conditions lock down continuous Euclidean geometry uniquely up to uniform scaling. Crucially, while an external analyst could choose to assign real-number coordinates to $\mathcal{P}$, **our framework never introduces or uses numbers**. Every point remains an irreducible creation, and every pair of distinct points admits a strictly intermediate distinct point between them.

### 3.4 Proportions and Scaling Without Arithmetic

Euclidean geometry supports two number-free notions of proportion:

1. **Eudoxean Comparison (Euclid, Book V):** Given a segment $\overline{ab}$ and a ray starting at $o$, one constructs iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing the relative order of two such concatenated chains along a common ray compares the ratios of continuous differences without invoking numerical division.
2. **Thalesian Proportion and Homothety (Euclid, Book VI):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written
   $$(o, a) : (o, b) :: (o, c) : (o, d),$$
   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$.

---

## 4. Relational Time and Effort Without Numbers

Axioms 1–4 yield timeless synthetic space. Time and computational effort enter through Axiom 5 by adapting the relational mechanics of Mach, Rovelli, and Page–Wootters into our number-free setting.

### 4.1 The Elementary Oscillator

Designate a distinguished creation $\omega$ (the *clock*) constrained to occupy two distinguishable reference states $\alpha \neq \beta$ (for example, alternating between antipodal points on a reference circle $S(o_{\text{clk}}; r_{\text{clk}})$). By Axiom 5, any dynamical evolution of a working configuration $X \subset \mathcal{P}$ is declared as a timeless correlation coupling states of $X$ to transitions of $\omega$.

As established in relational mechanics, a pure two-state oscillator ($\alpha \leftrightarrow \beta$) supplies relative rhythm but neither an arrow of time nor a count of elapsed cycles: the oscillator is identical on its first visit to $\alpha$ and its thousandth. To compare the **duration** or **effort** of two processes without assuming integers, we attach a geometric memory trace.

### 4.2 The Witness Ray

Fix an auxiliary reference ray $R_\tau$ with origin $o_\tau$ and a fixed unit-difference segment $\overline{o_\tau u}$ (the *tick segment*). Couple the oscillator $\omega$ via Axiom 5 to a marker point $\tau \in R_\tau$ initialized at $o_\tau$: each complete cycle $\alpha \to \beta \to \alpha$ advances $\tau$ outward along $R_\tau$ to the unique point $\tau'$ satisfying $B(o_\tau, \tau, \tau')$ and $\tau \tau' \equiv o_\tau u$.

**Definition 2 (Relational Duration Comparison).** Process $\Pi_1$ requires strictly less relational time than process $\Pi_2$ if and only if the terminal witness point $\tau_1$ of $\Pi_1$ lies strictly between $o_\tau$ and the terminal witness point $\tau_2$ of $\Pi_2$:

$$\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.$$

Thus, duration comparison reduces entirely back to Axiom 4 betweenness—requiring zero numerical counting. An observer can distinguish linear growth (extending the witness ray by one congruent tick per trial) from exponential growth (doubling a witness segment via Thalesian homothety at every stage) purely by geometric dominance along $R_\tau$.

---

## 5. Extending the Axioms to Cryptography

### 5.1 Why the Five Axioms Alone Cannot Yield Cryptography

A single observer holding Axioms 1–5 possesses ontology, geometry, and dynamics, but cannot construct a secret. An observer cannot hide a creation from itself, and if an observer grasps a declared Axiom 5 bijection instantaneously as a timeless whole, reading the mapping backward is no harder than reading it forward. Cryptography therefore requires exactly two additional postulates restricting knowledge and evaluation.

### 5.2 The Two Cryptographic Postulates

* **Postulate E (Epistemic Horizon):** There exist at least two observers—an authorized group (e.g., $\mathcal{O}_A, \mathcal{O}_B$) and an adversary $\mathcal{O}_E$—such that a creation $k \in \mathcal{P}$ (a *secret key*) posited by $\mathcal{O}_A$ and shared with $\mathcal{O}_B$ is inaccessible to $\mathcal{O}_E$. Following Kerckhoffs's principle, the public *family* of Axiom 5 transformations $\mathcal{F} = \{T_k\}$ is known to $\mathcal{O}_E$, while the selected secret creation $k$ is withheld. We distinguish two grades of adversarial access: **known-pair access**, in which $\mathcal{O}_E$ passively observes matched pairs $(m_i, T_k(m_i))$, and **chosen-query access**, in which $\mathcal{O}_E$ may adaptively submit points of its own construction and observe their images. Secrecy is demanded against chosen-query access; each attack below states which grade it needs.
* **Postulate B (Bounded Relational Evaluation):** To determine the image of a creation under a composed chain of Axiom 5 rules $T = R_m \circ \dots \circ R_1$, an observer must evaluate elementary geometric constructions sequentially in coupling with the oscillator $\omega$. Each elementary comparison or construction advances the observer's witness point $\tau$ along $R_\tau$, and $\mathcal{O}_E$ operates within a bounded witness horizon $\tau_{\max} \in R_\tau$.

### 5.3 The Hiding-the-Difference Principle

In discrete cryptography, semantic security requires that ciphertexts reveal no computable property of plaintexts. In our pre-geometric framework, all properties of creations reduce to Axiom 3 distinctness and Axiom 4 comparative dissimilarity.

**Principle 1 (Hiding the Difference).** Let $T_k : \mathcal{M} \to \mathcal{C}$ be a transformation from a message locus $\mathcal{M} \subset \mathcal{P}$ to a ciphertext locus $\mathcal{C} \subset \mathcal{P}$. For $T_k$ to provide cryptographic secrecy against $\mathcal{O}_E$, observing outputs $c_a = T_k(m_a), c_b = T_k(m_b), c_c = T_k(m_c), c_d = T_k(m_d)$ must not allow $\mathcal{O}_E$ (within horizon $\tau_{\max}$) to recover any non-trivial Axiom 3 or Axiom 4 relation among the hidden plaintexts—neither:
1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,
2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, nor
3. **Collinear betweenness:** $B(m_a, m_b, m_c)$.

Hiding only the *exact* difference is strictly insufficient. If $T_k$ preserves ordinal proximity or betweenness, $\mathcal{O}_E$ (with chosen-query access) can localize an unknown plaintext using geometric bisection—cutting the candidate region in half at each test, collapsing search effort from linear traversal of the space to logarithmic witness length.

**Scale bound.** Principle 1 cannot hold at every scale when $T_k$ is continuous: continuity means that for any tolerance segment $\varepsilon$ in the ciphertext locus there is a segment $\delta$ such that plaintexts differing by less than $\delta$ have ciphertexts differing by less than $\varepsilon$, so sufficiently close plaintexts are always revealed as close. For continuous $T_k$ we therefore demand only the **Scale-Bounded Principle 1**: the relations above must be hidden among plaintexts that pairwise differ by more than a fixed *resolution segment* $\delta$, and the guarantee covers only messages kept at least that far apart. Section 7 returns to the consequences.

### 5.4 The Collapse Theorem

To build complex transformations from compact rules, $\mathcal{O}_A$ composes elementary Axiom 5 rules into a chain $T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the elementary family is closed under composition.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be any of the following classes of transformations on Euclidean space $\mathcal{P}$:
1. **Isometries** (maps preserving all congruences $ab \equiv cd$),
2. **Similitudes** (maps preserving all proportions $(a, b) : (c, d)$),
3. **Affinities** (maps preserving collinearity and parallelism), or
4. **One-dimensional monotonic maps** (maps on a line $L$ preserving betweenness $B(a, b, c)$).

Then any arbitrarily long chain $T = R_m \circ \dots \circ R_1$ of rules drawn from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$. Consequently, an adversary $\mathcal{O}_E$ with mere known-pair access, observing a minimal frame of input-output pairs (in a plane, three non-collinear pairs for affinities, or two pairs plus orientation for similitudes/isometries) can reconstruct $T$ directly—or, for monotonic maps and with chosen-query access, invert $T$ to within any chosen tolerance segment via midpoint bisection—bypassing the entire chain length.

*Proof.* Each class $\mathcal{G}$ forms a semigroup (indeed, a group for invertible maps) under composition: if $R_1, R_2$ preserve congruence, parallelism, proportions, or betweenness, then $R_2 \circ R_1$ preserves the same invariant. Because a planar affinity is uniquely determined by the images of any three non-collinear points (via parallel coordinate projection), and a planar isometry by three non-collinear points (via trilateration—the pre-image of $c$ is the common point of the three spheres $S(m_i; c c_i)$ centered at the known plaintexts $m_i$ with radii congruent to $\overline{c c_i}$), $\mathcal{O}_E$ constructs $T^{-1}(c)$ directly in a fixed, small number of compass-and-straightedge steps independent of the chain length $m$. For a monotonic map on $L$, preserving $B(a, b, c)$ guarantees that comparing a candidate image $T(x)$ against target $c$ tells $\mathcal{O}_E$ which ray from $x$ contains $T^{-1}(c)$ (once two distinct known pairs fix whether $T$ keeps or reverses the direction of $L$). Stepping outward by repeated doubling brackets the target, after which bisection closes in on it rapidly. $\blacksquare$

**Corollary (Necessary Conditions for Uncollapsible Chains).** An uncollapsible geometric cipher must break monotonicity and affine closure by combining at least two **geometrically incompatible** operations—for instance, non-linear folding, competing reference anchors, or bounded cyclic wrapping—with secret creations interleaved between rounds so the chain cannot be peeled from either end.

---

## 6. Deriving the Minimal Forms of Cryptography

We now derive the simplest possible cryptographic primitives strictly from Axioms 1–5 and Postulates E and B, using only Euclidean compass-and-straightedge constructions.

### 6.1 Form I: Parallelogram Displacement (Unconditional Possibilistic Secrecy)

The simplest possible cipher requires no chain at all—only a single secret creation per message.

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$. Given a plaintext point $m \in \Pi$ and a fresh secret key point $k \in \Pi$ shared by $\mathcal{O}_A$ and $\mathcal{O}_B$, define the ciphertext point $c = E_k(m)$ as the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point such that $\overline{oc}$ and $\overline{mk}$ share a midpoint (taking the midpoint of a degenerate segment to be the point itself):

$$m(o, c) = m(m, k).$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram $omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and $L(k, c) \parallel L(o, m)$; when they are collinear, $c$ is obtained by transferring segment $\overline{ok}$ along the line starting from $m$ in the direction $\overrightarrow{ok}$.) Decryption $D_k(c)$ reverses the displacement: $m$ is the reflection of $k$ across the midpoint of $\overline{oc}$.

**Theorem 2 (Possibilistic Single-Use Secrecy and Multi-Use Collapse).**
1. *Single use:* Given a single ciphertext $c$ and no knowledge of $k$, for every candidate plaintext $m' \in \Pi$ there exists a unique compatible key $k' \in \Pi$ such that $E_{k'}(m') = c$. Thus no candidate plaintext can be ruled out: $c$ alone excludes no Axiom 3 or Axiom 4 relation between $m$ and any other point (*possibilistic* secrecy).
2. *Reused key:* If the same key $k$ encrypts two distinct plaintexts $m_1, m_2$ to $c_1, c_2$, then $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$.

*Proof.* (1) For any $m'$ and $c$, reflecting $m'$ across the midpoint of $\overline{oc}$ uniquely determines $k'$, so the set of plaintexts consistent with $c$ is the entire plane $\Pi$. (2) Because parallelogram displacement is a rigid translation (an isometry), it preserves every pairwise congruence and direction, exposing the exact geometric difference between $m_1$ and $m_2$ directly to $\mathcal{O}_E$. $\blacksquare$

Parallelogram displacement achieves unconditional secrecy even against an adversary with an infinite witness horizon, but suffers the compactness barrier: it demands a fresh secret creation for every single message point. Note that this secrecy is possibilistic rather than probabilistic: the framework contains no probabilities, and the unbounded plane admits no even-handed choice of key, while confining $k$ to a bounded ball $D(o; r)$ would reveal $m \in D(c; r)$. The analogous construction on a circle (rotating $m$ by a secret arc) has no such boundary, and there every key stands on an equal footing under rotation.

### 6.2 Form II: Iterated Bisector Folding (Minimal One-Way Ambiguity)

To destroy Axiom 4 ordering with a compact rule, we introduce the simplest non-monotonic Euclidean operation: folding space onto itself.

**Construction (Half-Space Mirror Fold).** Fix a secret dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector of a public anchor $o$ and a secret creation $k$), which partitions $\Pi \setminus H_k$ into two open half-planes $\Pi^+$ and $\Pi^-$ (with $o \in \Pi^+$). Define the fold operator $F_k : \Pi \to \Pi^+ \cup H_k$ by:

$$F_k(x) = \begin{cases} x & \text{if } x \in \Pi^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in \Pi^-, \end{cases}$$

where $\rho_{H_k}(x)$ is the unique reflection of $x$ across $H_k$ (the point distinct from $x$ such that $H_k$ is the perpendicular bisector of $\overline{x \rho_{H_k}(x)}$).

**Properties:**
* **Non-Monotonicity:** As $x$ moves straight along a line crossing $H_k$, its image $F_k(x)$ approaches $H_k$, reaches a crease, and retraces its path back into $\Pi^+$. Betweenness is destroyed: triples with $B(x_a, x_b, x_c)$ map to folded triples whose relative proximity reverses.
* **Pre-Image Branching:** Every point $y \in \Pi^+$ has exactly two distinct pre-images ($y$ and $\rho_{H_k}(y)$). Composing $F_{k_1}, F_{k_2}, \dots$ across non-parallel secret bisectors splits an output point into a tree of scattered pre-images across $\Pi$ that can double at every fold (a branch dies out only where a candidate lies on the wrong side of the preceding crease).
* **Irreversibility:** Because $F_k$ is two-to-one, even an authorized observer holding $k$ cannot invert $F_k(x)$ without external information indicating which half-plane $x$ originally occupied. Iterated folding therefore yields a minimal geometric **one-way compression (hash) primitive**, not a reversible cipher. (One-way here means information-losing: the original input cannot be singled out among its pre-images. It is not preimage resistance—an observer holding the keys can construct *some* pre-image by unfolding, and under a single fold every output is its own pre-image.)

### 6.3 Form III: The Dual-Circle Chord-Swing Cipher (Minimal Reversible Uncollapsible Cipher)

How can a purely geometric chain achieve non-monotonic folding, non-linear stretching, cyclic wrapping, *and* exact reversibility for the insider—without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge architecture: **competing reference frames** (measuring distance to an off-center secret anchor), **alternating cross-coupling** (holding one component fixed to drive the other, as in a Feistel/Hénon round), and **cyclic wrapping** (moving along a closed circle so displacements wrap seamlessly without boundary collisions).

#### Setup
Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public reference circles with centers $o_1, o_2$ and congruent radii $o_1 r_1 \equiv o_2 r_2$. Equip each circle with a public cyclic orientation ("forward" vs. "backward", specified synthetically by three distinct reference points on each circle).

* **Message Space:** The geometric torus $C_1 \times C_2$; a plaintext is an ordered pair of points $(x, y)$ with $x \in C_1$ and $y \in C_2$.
* **Secret Key:** A finite sequence of secret anchor points $k_a, k_c, \dots$ lying strictly inside the open disk bounded by $C_1$ (and distinct from $o_1$), alternating with secret anchors $k_b, k_d, \dots$ lying strictly inside the open disk bounded by $C_2$ (and distinct from $o_2$).

#### The Elementary Chord-Swing Operator
Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment strictly shorter than the diameter of $C$ (i.e., strictly shorter than $\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with radius congruent to $s$. Because $s$ is strictly positive and strictly less than the diameter of $C$, the circles $C$ and $S(y; s)$ intersect in **exactly two distinct points**, lying on opposite sides of the diameter $\overline{y \bar{y}}$:

* Define $\sigma_+(y; s)$ as the unique point of $C \cap S(y; s)$ in the **forward** open half-plane of $\overline{y \bar{y}}$.
* Define $\sigma_-(y; s)$ as the unique point of $C \cap S(y; s)$ in the **backward** open half-plane of $\overline{y \bar{y}}$.

**Lemma 1 (Validity of Anchor Chords).** If $x \in C_1$ and $k$ lies strictly inside the open disk of $C_1$, then the segment $\overline{xk}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Since $x$ lies on the boundary $C_1$ and $k$ lies in the open interior, $x \neq k$. By the Euclidean triangle inequality applied to $\triangle x o_1 k$ (or collinearity if $x, o_1, k$ lie on a diameter), the segment $\overline{xk}$ is at most the concatenation of $\overline{x o_1}$ (a radius) and $\overline{o_1 k}$ (strictly less than a radius), hence strictly shorter than two radii—the diameter of $C_1$, which is congruent to the diameter of $C_2$. $\blacksquare$

**Lemma 2 (Exact Compass Reversibility).** For every $y \in C$ and every valid chord segment $s$,
$$\sigma_-\bigl(\sigma_+(y; s); \, s\bigr) = y \quad \text{and} \quad \sigma_+\bigl(\sigma_-(y; s); \, s\bigr) = y.$$

*Proof.* Let $y' = \sigma_+(y; s)$. By construction, $y' \in C$, $y y' \equiv s$, and $y'$ lies in the forward open half-plane of the diameter through $y$. Consequently, $y$ lies in the backward open half-plane of the diameter through $y'$. Since $y \in C \cap S(y'; s)$ and there is a unique intersection in each open half-plane of the diameter through $y'$, we conclude $\sigma_-(y'; s) = y$. The reverse identity follows by swapping orientations. $\blacksquare$

#### Amplified Swings and Alternating Rounds
To ensure that a single round can sweep completely around the target circle and cross the cyclic wrap seam, define the **double-swing** purely by self-composition:
$$\sigma_+^{\circ 2}(y; s) = \sigma_+\bigl(\sigma_+(y; s); \, s\bigr), \qquad \sigma_-^{\circ 2}(y; s) = \sigma_-\bigl(\sigma_-(y; s); \, s\bigr).$$
By Lemma 2, $\sigma_-^{\circ 2}(\sigma_+^{\circ 2}(y; s); s) = y$ holds identically.

Now define two complementary **alternating round transformations** on $C_1 \times C_2$:

* **Type-I Round** (secret anchor $k_a$ inside $C_1$):
  $$\Phi_{k_a}(x, y) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x k_a}\bigr)\Bigr).$$
* **Type-II Round** (secret anchor $k_b$ inside $C_2$):
  $$\Psi_{k_b}(x, y) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{y k_b}\bigr), \; y\Bigr).$$

An **alternating chain** composes Type-I and Type-II rounds with distinct secret anchors:
$$E_{k_a, k_b, k_c, k_d}(x, y) = \bigl(\Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\bigr)(x, y).$$

**Theorem 3 (Exact Insider Decryption).** An authorized observer holding $(k_a, k_b, k_c, k_d)$ recovers $(x, y)$ uniquely from the ciphertext $(x', y')$ using only compass swings, without ever inverting the anchor-distance function $x \mapsto \overline{x k}$.

*Proof.* In a Type-I round $\Phi_{k_a}(x, y) = (x_1, y_1)$, the driving component is preserved: $x_1 = x$. Hence the receiver directly reconstructs the exact chord segment $\overline{x_1 k_a} = \overline{x k_a}$ and applies $\sigma_-^{\circ 2}(y_1; \overline{x_1 k_a}) = y$ by Lemma 2. Type-II rounds invert identically by holding $y$ fixed. Reversing the sequence of rounds recovers $(x, y)$ uniquely. $\blacksquare$

#### Why the Chain Resists Collapse
The Dual-Circle Chord-Swing Cipher breaks every hypothesis of Theorem 1 simultaneously:

1. **Competing Reference Frames Produce Folding:** The center $o_1$ defines the locus $C_1$, while the off-center secret anchor $k_a \neq o_1$ defines the chord distance $\overline{x k_a}$. Let $D_{k_a}$ be the diameter of $C_1$ passing through $o_1$ and $k_a$. For any two points $x, \tilde{x} \in C_1$ symmetric across $D_{k_a}$, triangle congruence gives $x k_a \equiv \tilde{x} k_a$. Thus, as $x$ traverses $C_1$, the driving displacement is **folded** (two-to-one) around the hidden axis $D_{k_a}$, destroying monotonicity.
2. **Intrinsic Geometric Non-Linearity:** Even away from the fold axis, both the chord length $\overline{x k_a}$ as a function of position on $C_1$ and the mapping from a chord length $s$ to a circular rotation on $C_2$ are strictly non-linear (transcendental in analytic coordinates), preventing closure under affine or proportional composition.
3. **Cyclic Wrapping Eliminates Linear Asymptotes:** Unlike unbounded planar shifts, the double-swing wraps around $C_2$ without boundary stalls. When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$ ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly a half-turn and a double-swing up to nearly a full turn around $C_2$. Points with nearby $x$ are thereby sheared far apart around $C_2$ and across the seam—continuously, with no actual tear: each round remains a homeomorphism of the torus.
4. **Necessity of Multi-Round Alternation:** A single Type-I round is insecure: for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$, leaking $y'_1 y'_2 \equiv y_1 y_2$. Two rounds ($\Psi_{k_b} \circ \Phi_{k_a}$) do not repair this: $\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the second component untouched, so the output still exhibits $y'_1 y'_2 \equiv y_1 y_2$. At least three alternating rounds are required for an initial difference in *either* circle to fold nonlinearly into *both* circles, and four rounds are required to maintain symmetry against chosen-ciphertext (inverse) queries—directly paralleling the Luby–Rackoff round thresholds for discrete Feistel networks.

### 6.4 Form IV: Difference-Controlled Modulation (Adaptive Coupling)

In Form III, the secret anchors $k_a, k_b, \dots$ are fixed prior to encryption. A fourth minimal mechanism uses one difference inside the state itself to **modulate** the rule acting on another part of the state.

Extend the state to three circles $(C_1, C_2, C_3)$ with state $(x, y, z)$. Instead of measuring $\overline{x k_a}$ against a static anchor, construct an interior anchor $k^*(z)$ inside $C_1$ by taking the midpoint (or a fixed Thalesian contraction toward $o_1$) of a secret anchor $k_a$ and the transported image of $z$ on $C_1$. Then $z$ dynamically relocates the fold axis and non-linearity profile acting on $(x, y)$, while $(x, y)$ subsequently modulate the anchor acting on $z$. Because the rule's own geometric parameters vary with the state, algebraic relations among successive rounds cross-multiply rather than closing.

---

## 7. The Continuous Stability Barrier and the Emergence of Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$ can execute geometric constructions with exact precision on infinitesimally differentiated points. In any physically realizable or noise-bearing relational universe, this idealization runs into a fundamental theorem that connects continuous geometry to digital cryptography.

### 7.1 The Error-Amplification Theorem

Suppose $\mathcal{O}_B$ receives a perturbed ciphertext $(\tilde{x}', \tilde{y}')$ lying within a small observational precision ball of the true ciphertext—i.e., $\tilde{x}' \in D(x'; \varepsilon)$ and $\tilde{y}' \in D(y'; \varepsilon)$ for some small nonzero tolerance segment $\varepsilon$.

**Theorem 4 (Continuous Decryption Instability).** Let $E$ be any invertible, continuous, area-preserving transformation on a compact two-dimensional locus $\mathcal{M}$ (such as a chord-swing chain on the torus $C_1 \times C_2$) that achieves strong Axiom 4 mixing by stretching small input balls $D(m; \varepsilon)$ across a large fraction of $\mathcal{M}$ (so that nearby plaintexts map to widely separated ciphertexts). Then the inverse map $E^{-1}$ necessarily stretches small ciphertext perturbations, at the same rate at which $E$ stretches plaintext ones, along the directions that $E$ contracts; in an iterated uncollapsible chain of sufficient depth to destroy all local Axiom 4 proximity, arbitrarily small observational perturbations $\varepsilon$ in the ciphertext or secret anchor expand under $E^{-1}$ until the recovered point falls outside the authorized observer's distinguishability tolerance.

*Proof Sketch.* If $E$ is a homeomorphism (continuous bijection with continuous inverse) on a compact space $\mathcal{M}$, strong mixing demands exponential local expansion of nearby trajectories along at least one tangent direction (or rapid folding of distinct regions into overlapping neighborhoods in $E$). Because $E$ preserves total area on the torus $C_1 \times C_2$ (each chord-swing round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$ rigidly along itself—a shear, area-preserving in the same number-free sense as Euclid I.35), stretching a small ball by some proportion in one direction forces $E$ to contract it in the reciprocal proportion in a transverse direction, and any direction contracted forward by $E$ is **stretched backward by $E^{-1}$** in that same proportion. Unless $\mathcal{O}_B$ reproduces both the ciphertext and every secret anchor with zero error, generic perturbations have a nonzero component along the backward-expanding direction and diverge across the circle as the chain lengthens. $\blacksquare$

This reveals a sharp structural asymmetry between continuous and discrete cryptography: **in a continuous system, the exact same sensitivity that hides the plaintext from $\mathcal{O}_E$ destroys exact decryption for $\mathcal{O}_B$ whenever noise is present.**

A second, independent pressure comes from the security side. By the Scale-Bounded Principle 1 (Section 5.3), a continuous cipher leaks proximity among plaintexts closer than its resolution segment $\delta$, so admissible messages must themselves be kept more than $\delta$ apart. Decryption stability and continuity leakage thus push the same way: toward a set of mutually separated message regions rather than a continuum.

### 7.2 Threshold Regions, Dead Zones, and Active Contraction

To run arbitrarily long uncollapsible chains reliably in the presence of finite observation precision $\varepsilon$, the observer must deliberately abandon continuity *between* computational steps by carving continuous loci into discrete symbol regions.

1. **Threshold Regions:** Choose pairs of boundary points along a locus (such as disjoint open arcs $I_a, I_b$ on a circle $C$) and declare that any point inside $I_a$ represents symbol $A$, and any point inside $I_b$ represents symbol $B$.
2. **Dead Zones (Buffer Regions):** Separate valid symbol regions by nonempty **forbidden buffer arcs** wider than the observational error tolerance $\varepsilon$, so noise cannot push a valid state across a boundary into a rival symbol region.
3. **Active Contraction (Non-Invertible Snapping):** Passive labeling is insufficient—if the next round reacts to the exact continuous position inside $I_a$, sub-threshold variations leak forward and enable binary-search reconstruction (symbolic dynamics cryptanalysis). Between rounds, the observer must apply a **contractive Axiom 5 rule** that collapses the entire interior of $I_a$ onto a single canonical center point $p_a \in I_a$, erasing all sub-threshold analog history.

Even with dead zones, topological connectedness guarantees a zero-width **separatrix** inside every buffer region where a continuous transition rule cannot resolve in bounded witness time (the geometric origin of hardware *metastability* and Buridan's principle). Yet once active contraction is enforced on states promised to lie inside valid regions, the continuous substrate locks onto a finite set of canonical attractors—reproducing the exact discrete symbol spaces and noise-immune finite operations of standard cryptography as an *emergent regime* of the five relational axioms.

---

## 8. Relation to Existing Literature and Open Questions

The framework developed here unifies concepts previously scattered across four distinct traditions:

* **Synthetic Geometry:** Defining Euclidean space from comparative dissimilarity and equidistance follows the lineage of Euclid's *Elements* (Books I, V, and VI), Mario Pieri's point-and-sphere geometry (1908), and Alfred Tarski's number-free axiomatization of elementary geometry (1959).
* **Relational Physics:** Deriving time and effort from coupled state variations without a background clock follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian Barbour, and Carlo Rovelli's theory of partial observables.
* **Symmetric and Abstract Cryptography:** Preventing chain collapse through incompatible operations reflects Claude Shannon's product ciphers (1949), Horst Feistel's cross-coupled networks (1973), Michael Luby and Charles Rackoff's round bounds (1988), and Xuejia Lai and James Massey's incompatible-group principle (1991). Stripping away Turing machines parallels Ueli Maurer and Renato Renner's *Abstract Cryptography* (2011), though the present work replaces abstract algebraic converters with pre-geometric synthetic constructions.
* **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely synthetic, compass-only relative of area-preserving chaotic maps such as the Hénon map (1976), Smale's horseshoe (1967), and discretized Baker-map ciphers (Fridrich, 1998), while Theorem 4 formalizes the precision-sensitivity trade-off documented by Álvarez and Li (2006).

### Open Questions

1. **Geometric Cryptanalysis of the Dual-Circle Chord-Swing Cipher:** While three to four alternating rounds eliminate trivial single-axis distance preservation, determining the exact minimum round count required to defeat higher-order geometric differential attacks (tracking how tiny arcs deform across the torus) remains an open analytical problem.
2. **A Synthetic One-Wayness Conjecture:** Postulates E and B define computational hardness purely in terms of witness-ray length along $R_\tau$. Formulating and classifying a geometric analog of the existence of one-way functions—asking whether there exists an invertible compass-and-straightedge chain whose forward witness length grows linearly with round depth while every inverse construction requires witness length growing by iterated homothety—offers a coordinate-free reframing of foundational complexity theory.
3. **Non-Euclidean Relational Ciphers:** Our derivation imposed Euclid's parallel axiom to obtain flat space and Thalesian proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic exponential divergence of geodesics *for free*, raising the question of whether hyperbolic comparative dissimilarity simplifies uncollapsible mixing even further.

---

## 9. Conclusion

Cryptography does not fundamentally depend on integers, binary alphabets, or external clocks. Beginning solely from an immaterial observer capable of creation, distinguishability, comparative dissimilarity, and coupled variation, continuous Euclidean space emerges via ball-tangency betweenness, proportions emerge via parallelism, and duration emerges via a coupled oscillator driving a witness ray. Adding only epistemic partitioning and bounded sequential evaluation suffices to derive the core architecture of secrecy: the necessity of hiding all Axiom 4 differences, the collapse of monotonic and affine chains, possibilistic single-use secrecy via parallelogram displacement, one-way pre-image branching via bisector folding, and reversible uncollapsible encryption via the Dual-Circle Chord-Swing Cipher. Finally, the instability of continuous uncollapsible chains under small perturbations explains from first principles why practical, arbitrarily deep cryptography must partition continuous geometry into thresholded, actively contracted discrete states.