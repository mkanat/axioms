# Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers

## Abstract

Standard cryptographic theory presupposes a rich mathematical substrate: integers, finite algebraic groups, numerical bit representations, Turing machines, and an external, step-counted parameter of time. This paper investigates whether the essential architecture of cryptography can instead be constructed from a minimal, pre-geometric, observer-based ontology containing no assumed numbers, coordinates, or background spacetime. Starting from five relational axioms—an immaterial observer capable of creation, binary distinguishability, comparative dissimilarity, and coupled variation—we distinguish constructive derivation from logical entailment and trace the exact contribution of each additional assumption. First, we show that creation, distinguishability, coupled variation, and private key selection (Postulate E) already suffice to construct reversible single-use possibilistic masking (*Form 0*) in four rows—even in the pre-geometric setting of Axiom 1, without geometry, time, or computational bounds. Next, adjoining Tarski–Euclid closure to comparative dissimilarity yields continuous Euclidean space via ball-tangency betweenness and Eudoxean proportions, while a coupled oscillator driving a witness ray yields number-free relational duration and explicit step-cost accounting (Postulate B) for ciphers that reuse a fixed finite sequence of private creations across messages. Within this framework, we formalize the *Hiding-the-Difference Principle*, chosen-query structural invariants, and the *Collapse Theorem* for isometric, proportional, affine, and strictly monotonic chains. We then construct four minimal geometric primitives—parallelogram displacement, iterated half-space folding, the *Dual-Circle Chord-Swing Cipher* (a compass-and-straightedge reversible cipher escaping all four collapsible classes, for which one and two rounds preserve a shared-coordinate distance, three rounds obey a falsifiable chosen-inverse structural identity, and whether four rounds suffice remains open), and difference-controlled modulation—and analyze how local area-preserving stretch creates a worst-case depth-versus-precision trade-off under observational noise, motivating threshold regions, locus-scoped decoding margins, buffer arcs, and active contraction as a constructive route to reliable discrete symbol recovery.

## 1. Introduction

Modern cryptography is ordinarily built atop discrete mathematics. Claude Shannon's information-theoretic framework presupposes probability distributions over finite alphabets; computational cryptography presupposes Turing machines or Boolean circuits, integer complexity classes, and algebraic structures such as modular rings and elliptic curves. In all of these treatments, space, time, and number are taken as unexamined primitives.

A parallel tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach to Julian Barbour, Carlo Rovelli, and the Page–Wootters mechanism—takes the opposite stance: neither absolute space nor absolute time is fundamental. Geometry and duration emerge instead from internal relations among distinguishable states.

This paper bridges these two programs. We begin with five minimal axioms describing a non-spatiotemporal observer who can create distinct entities, compare how different pairs of entities are from one another, and declare how one difference varies with another. Crucially, **we do not assume that numbers exist**. No real-valued metrics, coordinate grids, integer counts, or numerical bit representations are permitted as primitives.

At the outset, we distinguish two senses of *deriving* cryptography from these axioms:

* **Logical entailment:** Must every world satisfying the five axioms contain a secret? The answer is no, as demonstrated immediately by an all-public world in which every observer perceives every creation, every selection, and every relation.

* **Constructive derivation:** Can observers operating strictly with these primitives—supplemented by explicitly identified privacy and resource assumptions—construct reversible encodings whose public outputs leave hidden messages undetermined or infeasible to recover?

Our goal is constructive derivation with transparent accounting of every added ingredient, ordered so that each new assumption arrives precisely where the preceding layer reaches a concrete limit:

1. **Minimal Non-Geometric Secrecy (Section 3):** Show immediately that creation, binary distinguishability, coupled variation, and private key selection (Postulate E) suffice to construct reversible single-use possibilistic masking (*Form 0*)—even in the pre-geometric setting of Axiom 1, without geometry, clocks, or effort bounds—and pinpoint why key reuse forces richer structure.

2. **Synthetic Space Without Numbers (Section 4):** Reconstruct continuous Euclidean geometry and proportions from comparative dissimilarity, identifying the exact Tarski–Euclid closure axioms needed to move beyond degenerate discrete spaces.

3. **Relational Time, Effort, and Geometric Security (Section 5):** Introduce a coupled oscillator and witness ray with explicit elementary tick costs, add bounded sequential evaluation (Postulate B) for reusing a fixed finite sequence of private creations across multiple messages, and establish the *Hiding-the-Difference Principle*, chosen-query structural invariants, and the *Collapse Theorem*.

4. **Minimal Geometric Constructions and Precision Trade-Offs (Sections 6–7):** Derive four purely synthetic constructions culminating in the *Dual-Circle Chord-Swing Cipher*, characterize its exact short-chain vulnerabilities at one, two, and three rounds, and examine how local area-preserving reciprocal stretching under observational noise motivates thresholded, actively contracted discrete regimes with explicit locus-scoped decoding margins.

## 2. The Five Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our ontology begins with five axioms:

* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no space, energy, mass, or time.

* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a nonempty domain of creations $\mathcal{P}$ permitting at least two distinct entities.

* **Axiom 3 (Distinguishability):** For any two creations $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether they are identical ($a = b$) or distinct ($a \neq b$).

* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether the difference between $a$ and $b$ is strictly less than the difference between $c$ and $d$, written $(a, b) \prec (c, d)$.

* **Axiom 5 (Coupled Variation):** $\mathcal{O}$ can declare timeless relational laws specifying how one difference varies in conjunction with another difference.

*Note on notation:* Throughout this paper, subscripts (such as $k_a, k_b$ or $p_0, p_1, p_2$) are used strictly as distinct syntactic labels guaranteed by Axiom 3, never as presupposed numerical quantities.

### 2.1 Consistency Conditions on Axiom 4

As stated, Axiom 4 permits an observer to make arbitrary, shifting comparisons. To yield a stable ordering when comparative dissimilarity is invoked (Sections 4–7), we require $\prec$ to satisfy four minimal coherence properties for all $a, b, c, d, e, f \in \mathcal{P}$:

1. **Irreflexivity and Asymmetry:** Never $(a, b) \prec (a, b)$; if $(a, b) \prec (c, d)$, then never $(c, d) \prec (a, b)$.

2. **Transitivity of Strict Difference and Incomparability:** If $(a, b) \prec (c, d)$ and $(c, d) \prec (e, f)$, then $(a, b) \prec (e, f)$. Define **equidifference (congruence)** by

   $$
   ab \equiv cd \iff \neg\bigl((a, b) \prec (c, d)\bigr) \land \neg\bigl((c, d) \prec (a, b)\bigr),
   $$

   and write $(a, b) \preceq (c, d)$ for $(a, b) \prec (c, d) \lor ab \equiv cd$. We require $\equiv$ to be transitive (making $\preceq$ a total preorder on pairs).

3. **Symmetry:** $ab \equiv ba$.

4. **Minimal Self-Difference:** $aa \equiv bb$, and for all $a \neq b$, $(a, a) \prec (a, b)$.

No numbers have been introduced. A pair $(a, b)$ does not have a "length" in $\mathbb{R}$; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs.

## 3. Minimal Non-Geometric Secrecy: Epistemic Partitioning and Form 0

Before invoking comparative dissimilarity, space, or time, we determine the smallest possible constructive route to secrecy and identify the exact assumption that makes secrecy possible.

### 3.1 Constructive Derivation, the All-Public Counterexample, and Postulate E

A single observer holding Axioms 1–5 possesses ontology and coupled laws, but cannot hide a selection from itself. Likewise, a world with multiple observers in which every observer perceives every creation, every key selection, and every Axiom 5 law satisfies all five axioms yet contains no secrecy. Secrecy is therefore not *logically entailed* by Axioms 1–5; it requires an explicit epistemic boundary specifying what is shared privately among authorized observers and what possibilities remain open to an outsider.

* **Postulate E (Epistemic Horizon and Private Selection):** There exist at least two observers—an authorized group (e.g., $\mathcal{O}_A, \mathcal{O}_B$) and an adversary $\mathcal{O}_E$—and a public space of candidate messages and keys $\mathcal{M} \times \mathcal{K} \subset \mathcal{P} \times \mathcal{P}$ (the candidate creations themselves may be publicly known). What is private is **which creation** $k \in \mathcal{K}$ the authorized observers select as the key for a given use: $\mathcal{O}_A$ and $\mathcal{O}_B$ know the selected key $k$, while $\mathcal{O}_E$ does not. Prior to observing any public outputs, $\mathcal{O}_E$ regards every message–key pairing $(m, k) \in \mathcal{M} \times \mathcal{K}$ as possible (ruling out hidden prior constraints such as knowing $k = m$ in advance). Following Kerckhoffs's principle, the public *family* of Axiom 5 transformations $\mathcal{F} = \{T_k\}_{k \in \mathcal{K}}$ is known to $\mathcal{O}_E$, while the active selection $k$ is withheld.

When $\mathcal{O}_E$ interacts with an active transformation $T_k$ across multiple inputs, we distinguish three grades of adversarial access: **known-pair access**, in which $\mathcal{O}_E$ passively observes matched pairs $(m_i, T_k(m_i))$; **chosen-query access**, in which $\mathcal{O}_E$ may adaptively submit plaintext points of its own construction and observe their images; and, for invertible families, **chosen-inverse access**, in which $\mathcal{O}_E$ may additionally query $T_k^{-1}$ on constructed ciphertext points.

### 3.2 Form 0: Two-Creation Difference Mask

The smallest constructive secrecy result uses only Axioms 2, 3, and 5 together with Postulate E. Axiom 1 does not enter the proof—the same construction works equally well for an observer who occupies space—but it specifies the austere, pre-geometric setting in which the result still holds. Neither Axiom 4, nor Euclidean space, nor relational time, nor any computational bound is used.

**Construction (Two-Creation Difference Mask).** Let $a, b \in \mathcal{P}$ be two distinct creations guaranteed by Axiom 2 and distinguished by Axiom 3, with public message and key spaces $\mathcal{M} = \mathcal{K} = \{a, b\}$. Declare an Axiom 5 law $M : \{a, b\} \times \{a, b\} \to \{a, b\}$ that couples the Axiom 3 difference between the message $m$ and the selected key $k$ directly to the Axiom 3 difference between the public reference creation $a$ and the public output $c$:

$$
c = M_k(m) = \begin{cases} a & \text{if } m = k, \\ b & \text{if } m \neq k. \end{cases}
$$

Equivalently, $a = c \iff m = k$, yielding the complete four-row relation:

| Message $m$ | Key $k$ | Public output $c = M_k(m)$ | 
| ----- | ----- | ----- | 
| $a$ | $a$ | $a$ | 
| $a$ | $b$ | $b$ | 
| $b$ | $a$ | $b$ | 
| $b$ | $b$ | $a$ | 

**Proposition 1 (Single-Use Possibilistic Masking Without Geometry).** Under Axioms 2, 3, and 5 together with Postulate E (and hence in particular in the pre-geometric setting of Axiom 1):

1. *Exact reversibility for the insider:* Applying the same keyed rule twice recovers the message identically: $M_k(M_k(m)) = m$ for all $m, k \in \{a, b\}$.

2. *Unconditional single-use possibilistic secrecy:* Given a single public output $c \in \{a, b\}$, every candidate message $m' \in \{a, b\}$ admits a unique compatible key $k' \in \{a, b\}$ such that $M_{k'}(m') = c$.

*Proof.* (1) If $k = a$, then $M_a(m) = m$, so $M_a(M_a(m)) = m$. If $k = b$, then $M_b$ exchanges $a$ and $b$, so applying $M_b$ twice restores $m$. (2) By Postulate E, before observing $c$, $\mathcal{O}_E$ regards all four rows of the table as possible. If $c = a$, both $(m', k') = (a, a)$ and $(b, b)$ remain compatible; if $c = b$, both $(a, b)$ and $(b, a)$ remain compatible. Thus, even if $\mathcal{O}_E$ inspects the entire table instantaneously with unlimited effort, $c$ alone rules out neither message. $\blacksquare$

Form 0 isolates the exact role of Postulate E. The transformation $M$ is identical for the authorized receiver and the outsider; the difference in what each can infer comes entirely from whether the selected key $k$ is known. It also shows directly how a two-symbol alphabet arises from distinguishable creations without assuming numerical bits.

At the same time, Form 0 immediately exposes the **key-reuse barrier**. If $\mathcal{O}_A$ reuses the same key $k$ to mask two messages $m_1, m_2$, then $c_1 = c_2 \iff m_1 = m_2$. For example, observing outputs $c_1 = a$ and $c_2 = b$ leaves both message sequences $(a, b)$ and $(b, a)$ possible—so neither message nor key is uniquely determined—yet $\mathcal{O}_E$ learns with certainty that $m_1 \neq m_2$. Moving beyond single-use lookup tables to rich message spaces and a fixed finite sequence of private creations reused across messages motivates introducing comparative dissimilarity (Section 4) and bounded sequential evaluation (Section 5).

## 4. Synthetic Space Without Numbers

To obtain continuous space, geometry, and proportions without assuming coordinates or arithmetic, we reconstruct the primitives of Alfred Tarski's and Euclid's synthetic geometry from $\prec$, explicitly noting where additional Euclidean closure assumptions enter.

### 4.1 Dissimilarity Balls and Spheres

Given a center creation $a \in \mathcal{P}$ and a boundary creation $b \in \mathcal{P}$, define the **closed dissimilarity ball** $D(a; b)$ and **dissimilarity sphere (circle)** $S(a; b)$ purely via Axiom 4:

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

for the closed ball and sphere centered at $a$ with radius congruent to $s$. By Minimal Self-Difference, $D(a; a) = \{a\}$, while for any $b \neq a$, both $a$ and $b$ belong to $D(a; b)$.

### 4.2 Metric-Free Betweenness

In Tarski's axiomatization of Euclidean geometry, the entire edifice of lines, planes, angles, and congruence rests on just two primitives: congruence ($ab \equiv cd$) and **betweenness** ($B(a, b, c)$, read "$b$ lies on the closed segment joining $a$ and $c$"). Betweenness need not be added as an independent primitive—it is definable directly from Axiom 4 via ball tangency.

**Definition 1 (Betweenness).** A creation $b$ lies *between* $a$ and $c$, denoted $B(a, b, c)$, if and only if $b$ is the unique point common to the closed dissimilarity balls centered at $a$ and $c$ passing through $b$:

$$
B(a, b, c) \iff D(a; b) \cap D(c; b) = \{b\}.
$$

**Proposition 2 (Elementary Properties of Betweenness).** Under the consistency conditions of Section 2.1:

1. $B(a, a, c)$ and $B(a, c, c)$ hold for all $a, c \in \mathcal{P}$.

2. $B(a, b, c) \iff B(c, b, a)$.

3. $B(a, b, a) \iff b = a$.

*Proof.* (1) Since $D(a; a) = \{a\}$ and $(c, a) \preceq (c, a)$ implies $a \in D(c; a)$, we have $D(a; a) \cap D(c; a) = \{a\}$. The second identity is symmetric. (2) Immediate from symmetry of set intersection. (3) If $B(a, b, a)$, then $D(a; b) = \{b\}$. Since $(a, a) \preceq (a, b)$ always gives $a \in D(a; b)$, it follows that $a = b$. Conversely, $D(a; a) = \{a\}$. $\blacksquare$

In Euclidean space of any dimension, for any $b \notin \{a, c\}$, the intersection $D(a; b) \cap D(c; b)$ collapses to the single point $\{b\}$ if and only if the two spheres $S(a; b)$ and $S(c; b)$ are externally tangent at $b$—which occurs precisely when $b$ lies strictly between $a$ and $c$ on the straight segment $\overline{ac}$ (at the endpoints $b = a$ or $b = c$, one of the two balls degenerates to $\{b\}$ itself). Whenever $b$ deviates from the segment, either the orthogonal projection of $b$ onto the line $ac$ or one of the endpoints $a, c$ lies strictly closer to both centers and thus enters the intersection.

### 4.3 Lines, Planes, Continuity, and Euclidean Closure

The coherence conditions of Section 2.1 do not by themselves force $\mathcal{P}$ to be geometric. Consider the **equidifferent (discrete-metric) counterexample**: take any domain $\mathcal{P}$ with at least three distinct creations, declare $(x, x) \prec (y, z)$ whenever $y \neq z$, and declare all pairs of distinct creations equidifferent ($xy \equiv zw$ for all $x \neq y$ and $z \neq w$). Every condition of Section 2.1 is satisfied. Yet for any three distinct creations $a, b, c$, we have $D(a; b) = \mathcal{P}$ and $D(c; b) = \mathcal{P}$, so $D(a; b) \cap D(c; b) = \mathcal{P} \neq \{b\}$. No point lies strictly between any two distinct points, and no midpoints exist.

Rich geometric constructions therefore require genuine additional structural assumptions on $(\mathcal{P}, \prec)$. From congruence ($\equiv$) and betweenness ($B$), we first define the standard Euclidean loci:

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.

* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ (when unique) is the **midpoint** $\mu(a, b)$ (with the convention $\mu(a, a) = a$). A line $L'$ is **perpendicular** to $L(a, b)$ at $\mu(a, b)$ if every point of $L'$ belongs to $H(a, b)$.

* **Planes and Parallelism:** Given three non-collinear points $a, b, c$, the plane $\Pi(a, b, c)$ is generated by all lines meeting two sides of $\triangle abc$. Two coplanar lines are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

To rule out degenerate models like the equidifferent counterexample and guarantee that $\mathcal{P}$ forms a continuous Euclidean space—one containing arbitrarily close, perpetually differentiated points with no discrete gaps—we explicitly adjoin the synthetic closure axioms of Tarski and Euclid: segment extension along any ray, the five-segment congruence law, Pasch's planar intersection axiom, Euclid's parallel axiom, a dimension axiom fixing how many mutually perpendicular lines can meet at a point, and Dedekind cut continuity along lines (if every point of a nonempty subset $X$ precedes every point of a nonempty subset $Y$ along a ray, there exists a separating point $z$ with $B(x, z, y)$ for all $x \in X, y \in Y$).

By Tarski's representation theorem, these purely qualitative assumptions lock down continuous Euclidean geometry uniquely up to uniform scaling. Crucially, while an external analyst could assign real-number coordinates to $\mathcal{P}$, **our framework never introduces or uses numbers**. Every point remains an irreducible creation, and every pair of distinct points admits a strictly intermediate distinct point between them.

### 4.4 Proportions and Scaling Without Arithmetic

Euclidean geometry supports two number-free notions of proportion:

1. **Eudoxean Comparison (Euclid, Book V):** Given a segment $\overline{ab}$ and a ray starting at $o$, one constructs iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing the relative order of two such concatenated chains along a common ray compares the ratios of continuous differences without invoking numerical division.

2. **Thalesian Proportion and Homothety (Euclid, Book VI):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written

   $$
   (o, a) : (o, b) :: (o, c) : (o, d),
   $$

   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x \notin L(o, u)$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$ (if $x \in L(o, u) \setminus \{o\}$, one first scales an auxiliary point $w \notin L(o, u)$ to $w'$ using $(u, v)$, and then scales $x$ using $(w, w')$; the center $o$ itself remains fixed).

## 5. Relational Time, Bounded Evaluation, and Geometric Security

Axioms 1–4 and Euclidean closure yield timeless synthetic space. We now introduce relational duration via Axiom 5, specify the bounded-evaluation postulate needed when a fixed finite sequence of private creations is reused across messages, and establish the core geometric security and collapse criteria.

### 5.1 The Elementary Oscillator and the Witness Ray

Designate a distinguished creation $\omega$ (the *clock*) constrained to occupy two distinguishable reference states $\alpha \neq \beta$ (for example, alternating between antipodal points on a reference circle $S(o_{\text{clk}}; r_{\text{clk}})$). By Axiom 5, any dynamical evolution of a working configuration $X \subset \mathcal{P}$ is declared as a timeless correlation coupling states of $X$ to transitions of $\omega$.

As established in relational mechanics, a pure two-state oscillator ($\alpha \leftrightarrow \beta$) supplies relative rhythm but neither an arrow of time nor a count of elapsed cycles: the oscillator is identical on its first visit to $\alpha$ and its thousandth. To compare the **duration** or **effort** of two processes without assuming integers, we attach a geometric memory trace.

Fix an auxiliary reference ray $R_\tau$ with origin $o_\tau$ and a fixed unit-difference segment $\overline{o_\tau u}$ (the *tick segment*). Couple the oscillator $\omega$ via Axiom 5 to a marker point $\tau \in R_\tau$ initialized at $o_\tau$: each complete cycle $\alpha \to \beta \to \alpha$ advances $\tau$ outward along $R_\tau$ to the unique point $\tau'$ satisfying $B(o_\tau, \tau, \tau')$ and $\tau \tau' \equiv o_\tau u$.

To make relational duration a well-defined measure of computational effort, we specify which **elementary operations** advance the witness point $\tau$ by one tick segment:

1. A single Axiom 3 distinguishability check ($a = b$ vs. $a \neq b$) or Axiom 4 dissimilarity comparison ($(a, b) \prec (c, d)$).

2. A single elementary compass-and-straightedge step: specifying the line $L(a, b)$ through two already-constructed points, specifying the circle $S(a; \overline{pq})$ from already-constructed points, or identifying an intersection point of two already-constructed lines or circles.

3. A single oracle query to an active transformation (submitting a constructed point to an encryption or decryption black box and receiving its image).

**Definition 2 (Relational Duration Comparison).** Process $\Pi_1$ requires strictly less relational time than process $\Pi_2$ if and only if the terminal witness point $\tau_1$ of $\Pi_1$ lies strictly between $o_\tau$ and the terminal witness point $\tau_2$ of $\Pi_2$:

$$
\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.
$$

Thus, duration comparison reduces entirely back to Axiom 4 betweenness—requiring zero numerical counting. An observer can distinguish linear growth (extending the witness ray by one congruent tick per trial) from exponential growth (doubling a witness segment via Thalesian homothety at every stage) purely by geometric dominance along $R_\tau$.

### 5.2 Key Reuse and Postulate B

Form 0 (Section 3.2) showed that single-use possibilistic secrecy requires only Postulate E, with no resource bound. When a fixed finite sequence of private creations is reused across multiple messages, what leaks depends on what the outsider is trying to learn: in Form 0, observing outputs $a, b$ under a reused key exposes $m_1 \neq m_2$ while still leaving both possible values of the first message compatible with the entire observation, even under unlimited effort. In richer geometric families, sufficiently many observations can likewise determine specific plaintext relations or sharply constrain the compatible keys. Note that our framework does not assign a storage cost to an individual continuous point (an exact point in a disk can encode arbitrarily many discrete choices, and Section 5.1 charges only for geometric operations); the structural contrast between single-use masking (Section 6.1) and multi-use geometric ciphers (Section 6.3) is strictly whether authorized observers must draw a fresh private creation for every message or can reuse a fixed finite sequence of private anchors across messages.

Reuse can reveal some plaintext relations while leaving others undetermined. Postulate B lets us ask a further question: when the observations determine a relation, how much **relational work** does an observer need to recover it?

* **Postulate B (Bounded Relational Evaluation):** Although Axiom 5 permits declaring a composed transformation $T = R_m \circ \dots \circ R_1$ as a timeless relational law, an observer evaluating $T$ on a point cannot read off arbitrary composed outputs in a single step. Every elementary comparison, compass-and-straightedge step, or oracle query (Section 5.1) advances the observer's witness point $\tau$ along $R_\tau$ by one tick segment. An authorized observer computes $T(m)$ by executing the declared elementary steps sequentially; an adversary $\mathcal{O}_E$ operates within a bounded witness horizon $\tau_{\max} \in R_\tau$ and can defeat $T$ only by finding an elementary construction sequence that achieves its task within $\tau_{\max}$.

A cryptographic **shortcut** (or collapse) is precisely an alternative sequence of elementary constructions that recovers $T(m)$, $T^{-1}(c)$, or a hidden relation among plaintexts in substantially shorter witness length than traversing the key space or inverting the full chain step by step.

### 5.3 The Hiding-the-Difference Principle and Structural Invariants

Once Axiom 4 and Euclidean space are present, creations carry geometric structure far richer than binary equality. We separate two distinct adversarial tasks that arise in this setting: inferring relations among fresh, hidden plaintexts (*secrecy*), and checking key-independent geometric identities on an interactive transcript (*structural falsification*).

#### Task A: Hiding Relations Among Hidden Plaintexts

Fix the public family $\mathcal{F} = \{T_k\}_{k \in \mathcal{K}}$ and an access grade granted to $\mathcal{O}_E$ under Postulate E. Suppose $\mathcal{O}_E$ receives fresh target ciphertexts $c_a = T_k(m_a), c_b = T_k(m_b), c_c = T_k(m_c), c_d = T_k(m_d)$ corresponding to unknown distinct plaintexts $m_a, m_b, m_c, m_d$ that are **fresh**: none of $m_a, m_b, m_c, m_d$ was submitted as a forward query, and none of $c_a, c_b, c_c, c_d$ is submitted as an inverse query. Within witness horizon $\tau_{\max}$, $\mathcal{O}_E$ attempts to decide whether a specified Axiom 4 relation holds among those hidden plaintexts.

**Principle 1 (Hiding the Difference).** A transformation $T_k : \mathcal{M} \to \mathcal{C}$ from a message locus $\mathcal{M} \subset \mathcal{P}$ to a ciphertext locus $\mathcal{C} \subset \mathcal{P}$ satisfies geometric secrecy against $\mathcal{O}_E$ only if, in the fresh-target task above, $\mathcal{O}_E$ cannot reliably recover any non-trivial Axiom 4 relation among distinct hidden plaintexts—neither:

1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,

2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, nor

3. **Collinear betweenness:** $B(m_a, m_b, m_c)$.

Hiding only the *exact* difference is strictly insufficient. If $T_k$ preserves ordinal proximity or betweenness, $\mathcal{O}_E$ (with chosen-query access) can localize an unknown plaintext using geometric bisection—cutting the candidate region in half at each test, collapsing search effort from linear traversal of the space to logarithmic witness length.

**Deterministic equality.** Any deterministic bijection $T_k$ necessarily reveals Axiom 3 equality on repeated inputs, since $c_a = c_b \iff m_a = m_b$. Under chosen-query access, $\mathcal{O}_E$ can also test whether a specific guessed plaintext $m^*$ equals an unknown target $m_a$ by querying $T_k(m^*)$ and checking whether $T_k(m^*) = c_a$, even when $m^*$ is far from other queries. Principle 1 therefore governs distinct, unqueried plaintexts; hiding Axiom 3 equality across repeated encryptions of the same message requires coupling each encryption to a fresh, non-repeating auxiliary creation (a geometric nonce).

**Scale bound and inverse continuity.** Forward continuity of $T_k$ alone guarantees only that sufficiently close plaintexts map to close ciphertexts; backward inference from ciphertexts to plaintexts relies on continuity of the *inverse* $T_k^{-1}$. If $\mathcal{O}_E$ knows an inverse-continuity bound valid for **every** key $k'$ still compatible with its observations—that is, a ciphertext segment $\varepsilon'$ such that $(T_{k'}(m_a), T_{k'}(m_b)) \prec \varepsilon'$ implies $(m_a, m_b) \prec \delta'$ across all compatible $k'$—then observing sufficiently close ciphertexts $(c_a, c_b) \prec \varepsilon'$ certifies plaintext proximity $(m_a, m_b) \prec \delta'$. On a compact locus $\mathcal{M}$, each individual continuous bijection $T_k$ has a uniformly continuous inverse $T_k^{-1}$, so any family whose compatible keys share a common inverse-continuity bound violates Principle 1 below that scale. Under chosen-query access, finitely many probes near a reference plaintext $m_0$ can further narrow the compatible key set and calibrate this bound when the public family has additional known structural regularity (continuity alone does not suffice for calibration, since distinct continuous maps can agree on every sampled point while varying arbitrarily steeply between them). For continuous families admitting such a common or calibratable inverse-continuity bound, we therefore demand only the **Scale-Bounded Principle 1**: Axiom 4 relations must be hidden among distinct plaintexts pairwise separated by more than a fixed *resolution segment* $\delta$, and the guarantee covers only messages kept at least that far apart. Section 7 returns to the consequences.

#### Task B: Chosen-Query Structural Invariants

Even before attacking fresh, hidden targets, an adversary with interactive access may test whether a black-box bijection $E$ on $\mathcal{M}$ obeys rigid, key-independent geometric identities that can falsify membership in a cipher family.

**Definition 3 (Chosen-Query Structural Invariant).** Let $\mathcal{F} = \{E_k\}_{k \in \mathcal{K}}$ be a family of bijections on a locus $\mathcal{M} \subset \mathcal{P}$. A **chosen-query structural invariant** for $\mathcal{F}$ is a finite adaptive query procedure—running within witness horizon $\tau_{\max}$ using forward queries (and, if granted, inverse queries) to a black-box bijection $E$ on $\mathcal{M}$—together with a verifiable Axiom 3 or Axiom 4 geometric predicate on its query–response transcript such that:

1. the predicate holds **identically for every** $E_k \in \mathcal{F}$, and

2. there exists at least one bijection $\tilde{E}$ on $\mathcal{M}$ whose transcript **violates** the predicate.

Because no probability distribution over bijections is assumed, passing the check does not prove that a black box belongs to $\mathcal{F}$ (a bijection outside $\mathcal{F}$ can agree with a member of $\mathcal{F}$ on the finitely many queried points and differ elsewhere). Rather, an observed violation **conclusively falsifies** membership in $\mathcal{F}$.

Separating Definition 3 from Principle 1 keeps our claims exact: Principle 1 governs secrecy of unqueried targets, while Definition 3 captures falsifiable structural identities in interactive transcripts (such as the three-round chosen-inverse invariant proved in Section 6.3).

### 5.4 The Collapse Theorem

To build complex transformations from a fixed finite set of elementary rules, $\mathcal{O}_A$ composes Axiom 5 rules into a chain $T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the elementary family is closed under composition.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be any of the following classes of transformations on Euclidean space $\mathcal{P}$:

1. **Isometries** (maps preserving the difference of every pair onto its own image: $T(a)T(b) \equiv ab$ for all $a, b \in \mathcal{P}$),

2. **Similitudes** (maps preserving all proportions $(a, b) : (c, d)$),

3. **Affinities** (maps preserving collinearity and parallelism), or

4. **One-dimensional strictly monotonic maps** (injective maps on a line $L$ preserving betweenness $B(a, b, c)$).

Then any arbitrarily long chain $T = R_m \circ \dots \circ R_1$ of rules drawn from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$. Consequently, an adversary $\mathcal{O}_E$ with mere known-pair access, observing a minimal frame of input-output pairs (in a plane, three non-collinear pairs for affinities, or two pairs plus orientation for similitudes and isometries) can reconstruct $T$ directly—or, for strictly monotonic maps and with chosen-query access, invert $T$ at any target $c$ in the image of $T$ to within any chosen tolerance segment via midpoint bisection—bypassing the entire chain length.

*Proof.* Each class $\mathcal{G}$ forms a semigroup (indeed, a group for invertible maps) under composition: if $R_1, R_2$ preserve individual pair differences, proportions, parallelism, or injectivity and betweenness, then $R_2 \circ R_1$ preserves the same invariant. Because a planar affinity is uniquely determined by the images of any three non-collinear points (via parallel coordinate projection), and a planar isometry satisfies $m m_i \equiv c c_i$ for every known pair $(m_i, c_i)$ (so via trilateration, the pre-image $m$ of $c$ is the unique common point of the three spheres $S(m_i; \overline{c c_i})$ centered at three non-collinear known plaintexts $m_i$ with radii congruent to $\overline{c c_i}$, while similitudes follow by first determining the uniform Thalesian scaling ratio from a single known pair of distinct points), $\mathcal{O}_E$ constructs $T^{-1}(c)$ directly in a fixed, small number of compass-and-straightedge steps independent of the chain length $m$. For a strictly monotonic map $T$ on $L$, injectivity and preservation of $B(a, b, c)$ ensure that distinct inputs have distinct images and that $B(a, b, c) \iff B(T(a), T(b), T(c))$ for all $a, b, c \in L$ (ruling out constant maps and flat intervals). Hence two distinct known pairs fix whether $T$ preserves or reverses the direction of $L$, and for any target $c$ in the image of $T$, comparing a candidate image $T(x)$ against $c$ unambiguously identifies which ray from $x$ contains $T^{-1}(c)$. Stepping outward by repeated doubling brackets $T^{-1}(c)$, after which midpoint bisection narrows the bracket to within any chosen tolerance segment. $\blacksquare$

**Corollary (Escaping the Collapsible Classes).** Any geometric chain that avoids the specific reconstruction and bisection shortcuts of Theorem 1 must exit the isometric, similitude, affine, and one-dimensional strictly monotonic classes. As a constructive design strategy, a cipher can leave these four classes by combining geometrically incompatible operations—for instance, non-linear folding, competing reference anchors, or bounded cyclic wrapping—with secret creations interleaved between rounds so the chain cannot be peeled from either end. (Theorem 1 does not establish that this strategy is the sole way to escape those classes, nor does exiting these four classes guarantee the absence of all other short-witness shortcuts; ruling out shortcuts for a specific family remains a separate cryptanalytic problem.)

## 6. Deriving the Minimal Geometric Forms of Cryptography

We now construct four minimal geometric cryptographic primitives strictly within our Euclidean extension of Axioms 1–5, using only compass-and-straightedge operations.

### 6.1 Form I: Parallelogram Displacement (Unconditional Possibilistic Secrecy)

The geometric counterpart to Form 0 requires no chain and no computational bound (only Postulate E), extending single-use possibilistic masking to an entire continuous plane.

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$, and let $\mathcal{M} = \mathcal{K} = \Pi$. Given a plaintext point $m \in \Pi$ and a fresh secret key point $k \in \Pi$ selected by $\mathcal{O}_A$ and shared with $\mathcal{O}_B$, define the ciphertext point $c = E_k(m)$ as the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point such that $\overline{oc}$ and $\overline{mk}$ share a midpoint:

$$
\mu(o, c) = \mu(m, k).
$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram $omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and $L(k, c) \parallel L(o, m)$; when they are collinear, $c$ is obtained by transferring segment $\overline{ok}$ along the line starting from $m$ in the direction $\overrightarrow{ok}$.) Decryption $D_k(c)$ reverses the displacement: $m$ is the reflection of $k$ across $\mu(o, c)$.

**Theorem 2 (Possibilistic Single-Use Secrecy and Multi-Use Collapse).**

1. *Single use:* Given a single ciphertext $c$ and Postulate E (so every $(m', k') \in \Pi \times \Pi$ is initially possible for $\mathcal{O}_E$), for every candidate plaintext $m' \in \Pi$ there exists a unique compatible key $k' \in \Pi$ such that $E_{k'}(m') = c$. Thus no candidate plaintext can be ruled out: $c$ alone excludes no Axiom 3 or Axiom 4 relation between $m$ and any other point (*possibilistic* secrecy).

2. *Reused key:* If the same key $k$ encrypts two distinct plaintexts $m_1, m_2$ to $c_1, c_2$, then $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$.

*Proof.* (1) For any $m'$ and $c$, reflecting $m'$ across $\mu(o, c)$ uniquely constructs $k' \in \Pi$, so the set of plaintexts consistent with $c$ is the entire plane $\Pi$. (2) Because parallelogram displacement is a rigid translation (an isometry), it preserves every pairwise difference and direction, exposing the exact geometric difference between $m_1$ and $m_2$ directly to $\mathcal{O}_E$. $\blacksquare$

Parallelogram displacement achieves unconditional possibilistic secrecy even against an adversary with an infinite witness horizon, but inherits the single-use barrier of Form 0: it demands a fresh private selection for every single message point. Note that this secrecy is possibilistic rather than probabilistic: the framework contains no probabilities, and the unbounded plane admits no even-handed choice of key, while confining $k$ to a bounded ball $D(o; s)$ for a fixed segment $s$ would reveal $m \in D(c; s)$. The analogous construction on a circle (rotating $m$ by a secret arc) has no such boundary, and there every key stands on an equal footing under rotation.

### 6.2 Form II: Iterated Bisector Folding (Minimal One-Way Ambiguity)

To destroy Axiom 4 ordering with a single elementary geometric rule, we introduce the simplest non-monotonic Euclidean operation: folding space onto itself.

**Construction (Half-Space Mirror Fold).** Fix a secret dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector of a public anchor $o$ and a secret creation $k$), which partitions $\Pi \setminus H_k$ into two open half-planes $\Pi^+$ and $\Pi^-$ (with $o \in \Pi^+$). Define the fold operator $F_k : \Pi \to \Pi^+ \cup H_k$ by:

$$
F_k(x) = \begin{cases} x & \text{if } x \in \Pi^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in \Pi^-, \end{cases}
$$

where $\rho_{H_k}(x)$ is the unique reflection of $x$ across $H_k$ (the point distinct from $x$ such that $H_k$ is the perpendicular bisector of $\overline{x \rho_{H_k}(x)}$).

**Properties:**

* **Non-Monotonicity:** As $x$ moves straight along a line crossing $H_k$, its image $F_k(x)$ approaches $H_k$, reaches a crease, and retraces its path back into $\Pi^+$. Betweenness is destroyed: triples with $B(x_a, x_b, x_c)$ map to folded triples whose relative proximity reverses.

* **Pre-Image Branching:** Every point $y \in \Pi^+$ has exactly two distinct pre-images ($y$ and $\rho_{H_k}(y)$). Composing $F_{k_1}, F_{k_2}, \dots$ across non-parallel secret bisectors splits an output point into a tree of scattered pre-images across $\Pi$ that can double at every fold (a branch dies out only where a candidate lies on the wrong side of the preceding crease).

* **Irreversibility:** Because $F_k$ is two-to-one, even an authorized observer holding $k$ cannot invert $F_k(x)$ without external information indicating which half-plane $x$ originally occupied. Iterated folding therefore yields a minimal geometric **information-losing compression primitive**, not a reversible cipher. (One-way here means information-losing: the original input cannot be singled out among its pre-images. It is not preimage resistance—an observer holding the keys can construct *some* pre-image by unfolding, and under a single fold every output is its own pre-image.)

### 6.3 Form III: The Dual-Circle Chord-Swing Cipher (Minimal Reversible Geometric Cipher)

How can a purely geometric chain combine non-monotonic folding, non-linear stretching, cyclic wrapping, *and* exact reversibility for the insider—reusing a fixed finite sequence of private anchors across messages without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge architecture: **competing reference frames** (measuring distance to an off-center secret anchor), **alternating cross-coupling** (holding one component fixed to drive the other, as in a Feistel/Hénon round), and **cyclic wrapping** (moving along a closed circle so displacements wrap seamlessly without boundary collisions).

#### Setup

Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public reference circles with centers $o_1, o_2$ and congruent radii $o_1 r_1 \equiv o_2 r_2$. Equip each circle with a public cyclic orientation ("forward" vs. "backward", specified synthetically by three distinct reference points on each circle).

* **Message Space:** The geometric torus $C_1 \times C_2$; a plaintext is an ordered pair of points $(x, y)$ with $x \in C_1$ and $y \in C_2$.

* **Secret Key:** A fixed finite sequence of private anchor points $k_a, k_c, \dots$ selected strictly inside the open disk bounded by $C_1$ (and distinct from $o_1$), alternating with private anchors $k_b, k_d, \dots$ selected strictly inside the open disk bounded by $C_2$ (and distinct from $o_2$), reused across messages.

#### The Elementary Chord-Swing Operator

Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment strictly shorter than the diameter of $C$ (i.e., strictly shorter than $\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with radius congruent to $s$. Because $s$ is strictly positive and strictly less than the diameter of $C$, the circles $C$ and $S(y; s)$ intersect in **exactly two distinct points**, lying on opposite sides of the diameter $\overline{y \bar{y}}$:

* Define $\sigma_+(y; s)$ as the unique point of $C \cap S(y; s)$ in the **forward** open half-plane of $\overline{y \bar{y}}$.

* Define $\sigma_-(y; s)$ as the unique point of $C \cap S(y; s)$ in the **backward** open half-plane of $\overline{y \bar{y}}$.

**Lemma 1 (Validity of Anchor Chords).** If $x \in C_1$ and $k$ lies strictly inside the open disk of $C_1$, then the segment $\overline{xk}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Since $x$ lies on the boundary $C_1$ and $k$ lies in the open interior, $x \neq k$. By the Euclidean triangle inequality applied to $\triangle x o_1 k$ (or collinearity if $x, o_1, k$ lie on a diameter), the segment $\overline{xk}$ is at most the concatenation of $\overline{x o_1}$ (a radius) and $\overline{o_1 k}$ (strictly less than a radius), hence strictly shorter than two radii—the diameter of $C_1$, which is congruent to the diameter of $C_2$. $\blacksquare$

**Lemma 2 (Exact Compass Reversibility).** For every $y \in C$ and every valid chord segment $s$,

$$
\sigma_-\bigl(\sigma_+(y; s); \, s\bigr) = y \quad \text{and} \quad \sigma_+\bigl(\sigma_-(y; s); \, s\bigr) = y.
$$

*Proof.* Let $y' = \sigma_+(y; s)$. By construction, $y' \in C$, $y y' \equiv s$, and $y'$ lies in the forward open half-plane of the diameter through $y$. Consequently, $y$ lies in the backward open half-plane of the diameter through $y'$. Since $y \in C \cap S(y'; s)$ and there is a unique intersection in each open half-plane of the diameter through $y'$, we conclude $\sigma_-(y'; s) = y$. The reverse identity follows by swapping orientations. $\blacksquare$

#### Amplified Swings and Alternating Rounds

To ensure that a single round can sweep completely around the target circle and cross the cyclic wrap seam, define the **double-swing** purely by self-composition:

$$
\sigma_+^{\circ 2}(y; s) = \sigma_+\bigl(\sigma_+(y; s); \, s\bigr), \qquad \sigma_-^{\circ 2}(y; s) = \sigma_-\bigl(\sigma_-(y; s); \, s\bigr).
$$

By Lemma 2, $\sigma_-^{\circ 2}(\sigma_+^{\circ 2}(y; s); s) = y$ holds identically.

Now define two complementary **alternating round transformations** on $C_1 \times C_2$:

* **Type-I Round** (secret anchor $k_a$ inside $C_1$):

  $$
  \Phi_{k_a}(x, y) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x k_a}\bigr)\Bigr).
  $$

* **Type-II Round** (secret anchor $k_b$ inside $C_2$):

  $$
  \Psi_{k_b}(x, y) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{y k_b}\bigr), \; y\Bigr).
  $$

An **alternating chain** composes Type-I and Type-II rounds with distinct secret anchors; for example, a four-round chain takes the form

$$
E_{k_a, k_b, k_c, k_d}(x, y) = \bigl(\Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\bigr)(x, y).
$$

**Theorem 3 (Exact Insider Decryption).** An authorized observer holding $(k_a, k_b, k_c, k_d)$ recovers $(x, y)$ uniquely from the ciphertext $(x', y')$ using only compass swings, without ever inverting the many-to-one anchor-distance function $x \mapsto \overline{x k}$.

*Proof.* In a Type-I round $\Phi_{k_a}(x, y) = (x_1, y_1)$, the driving component is preserved: $x_1 = x$. Hence the receiver directly reconstructs the exact chord segment $\overline{x_1 k_a} = \overline{x k_a}$ and applies $\sigma_-^{\circ 2}(y_1; \overline{x_1 k_a}) = y$ by Lemma 2. Type-II rounds invert identically by holding $y$ fixed. Reversing the sequence of rounds recovers $(x, y)$ uniquely. $\blacksquare$

#### Escaping Theorem 1 and Short-Chain Structural Results

The Dual-Circle Chord-Swing Cipher escapes all four collapsible classes of Theorem 1 simultaneously:

1. **Competing Reference Frames Produce Folding:** The center $o_1$ defines the locus $C_1$, while the off-center secret anchor $k_a \neq o_1$ defines the chord distance $\overline{x k_a}$. Let $D_{k_a}$ be the diameter of $C_1$ passing through $o_1$ and $k_a$. For any two points $x, \tilde{x} \in C_1$ symmetric across $D_{k_a}$, triangle congruence gives $x k_a \equiv \tilde{x} k_a$. Thus, as $x$ traverses $C_1$, the driving displacement is **folded** (two-to-one) around the hidden axis $D_{k_a}$, breaking monotonicity.

2. **Intrinsic Geometric Non-Linearity:** Even away from the fold axis, both the chord length $\overline{x k_a}$ as a function of position on $C_1$ and the mapping from a chord length $s$ to a circular rotation on $C_2$ are strictly non-linear (transcendental in analytic coordinates), exiting the isometric, similitude, and affine classes of Theorem 1.

3. **Cyclic Wrapping Eliminates Boundary Stalls:** Unlike unbounded planar shifts, the double-swing wraps around $C_2$ without boundary collisions. When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$ ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly a half-turn and a double-swing up to nearly a full turn around $C_2$. Points with nearby $x$ are thereby sheared far apart around $C_2$ and across the wrap seam—continuously, with no tear: each round remains a homeomorphism of the torus.

4. **Short-Chain Behavior at One, Two, and Three Rounds:** Each short depth exhibits an explicit vulnerability:

   * *One round (*$\Phi_{k_a}$*):* Fails Principle 1 immediately—not only is the first coordinate left fixed, but for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$, preserving the shared-coordinate distance $y'_1 y'_2 \equiv y_1 y_2$.

   * *Two rounds (*$\Psi_{k_b} \circ \Phi_{k_a}$*):* Does not repair this leak—$\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the second component untouched, so plaintexts $(x, y_1)$ and $(x, y_2)$ still yield $y'_1 y'_2 \equiv y_1 y_2$.

   * *Three rounds (*$\Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$*):* Removes the shared-coordinate distance leak, yet obeys a falsifiable chosen-inverse structural identity (Proposition 3 below).

   Thus one and two rounds preserve a shared-coordinate distance, and three rounds obey a falsifiable chosen-inverse identity—paralleling the Luby–Rackoff round thresholds for discrete Feistel networks—while whether four rounds (or what higher round count) suffice for the proposed security goal remains open.

To state the three-round invariant purely synthetically, recall that for any two points $p, q$ on a circle $C = S(o; r)$, there is a unique orientation-preserving **circle rotation** $\tau_{p \to q} : C \to C$ carrying $p$ to $q$: when $p \neq q$, it is constructed with compass and straightedge as reflection across the diameter $L(o, p)$ followed by reflection across the perpendicular bisector $H(p, q)$ (which passes through $o$); when $p = q$, $\tau_{p \to p}$ is the identity. Every chord-swing $\sigma_+^{\circ 2}(\cdot; s)$ is a circle rotation determined solely by $s$, and any two rotations of $C$ commute.

**Proposition 3 (Three-Round Chosen-Inverse Structural Invariant).** Let $\mathcal{F}_3 = \{E_3 = \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\}$ be the family of three-round Dual-Circle Chord-Swing ciphers. There exists a chosen-query structural invariant (Definition 3) for $\mathcal{F}_3$ using at most three forward queries (two generically) and one inverse query: its output identity holds identically for every choice of secret anchors $(k_a, k_b, k_c)$, and there exists a bijection on $C_1 \times C_2$ whose transcript violates it.

*Proof.* Given black-box forward and inverse access to $E_3 \in \mathcal{F}_3$, fix $x \in C_1$ and choose distinct $y_1, y_2 \in C_2$ whose ciphertexts $(u_1, v_1) = E_3(x, y_1)$ and $(u_2, v_2) = E_3(x, y_2)$ satisfy $u_1 \neq u_2$ (since the double-swing rotation angle is injective in the chord and $a \mapsto \overline{a k_b}$ is two-to-one on $C_2$, at most one choice of $y_2 \neq y_1$ can produce $u_1 = u_2$, so testing at most two candidates for $y_2$ guarantees $u_1 \neq u_2$). Denote by $R_1(x)$, $R_2(a)$, and $R_3(u)$ the circle rotations induced by $\Phi_{k_a}$, $\Psi_{k_b}$, and $\Phi_{k_c}$, respectively, and let $a_1 = R_1(x)(y_1)$ and $a_2 = R_1(x)(y_2)$ be the intermediate $C_2$-points after Round 1. Because rotations on $C_2$ commute,

$$
\tau_{y_2 \to y_1}(a_2) = \tau_{y_2 \to y_1}\bigl(R_1(x)(y_2)\bigr) = R_1(x)\bigl(\tau_{y_2 \to y_1}(y_2)\bigr) = R_1(x)(y_1) = a_1.
$$

Now construct $v_3 = \tau_{y_2 \to y_1}(v_2) \in C_2$ (since $y_1 \neq y_2$ and $u_2 \neq u_1$, the point $(u_2, v_3)$ is distinct from both $(u_1, v_1)$ and $(u_2, v_2)$) and query the inverse $(x_3, y_3) = E_3^{-1}(u_2, v_3)$:

1. Inverting Round 3 ($\Phi_{k_c}^{-1}$) applies $R_3(u_2)^{-1}$ to $v_3$. By commutativity of rotations on $C_2$, the recovered intermediate $C_2$-point is

   $$
   a_3 = R_3(u_2)^{-1}\bigl(\tau_{y_2 \to y_1}(v_2)\bigr) = \tau_{y_2 \to y_1}\bigl(R_3(u_2)^{-1}(v_2)\bigr) = \tau_{y_2 \to y_1}(a_2) = a_1.
   $$

2. Inverting Round 2 ($\Psi_{k_b}^{-1}$) therefore applies $R_2(a_1)^{-1}$ to $u_2$, producing $x_3 = R_2(a_1)^{-1}(u_2)$, which Round 1's inverse leaves untouched.

3. Because $u_1 = R_2(a_1)(x)$, we have $R_2(a_1) = \tau_{x \to u_1}$, hence $x_3 = \tau_{u_1 \to x}(u_2) = \tau_{u_1 \to u_2}(x)$.

Consequently, the Axiom 4 chord congruence $x x_3 \equiv u_1 u_2$ (together with matching orientation on $C_1$) holds identically on the query–response transcript for every $E_3 \in \mathcal{F}_3$, establishing condition (1) of Definition 3.

To verify condition (2), fix any $E_3 \in \mathcal{F}_3$ and let $Q \subset C_1 \times C_2$ be the finite set of forward queries (at most three points) issued when running the procedure on $E_3$, with inverse query $(u_2, v_3)$ and inverse output $(x_3, y_3) = E_3^{-1}(u_2, v_3)$. Every point in $Q$ either maps to a ciphertext with first coordinate $u_1 \neq u_2$ (namely $(x, y_1)$ and any discarded candidate $(x, y_2')$) or maps to $(u_2, v_2)$ with $v_2 \neq v_3$ (since $y_1 \neq y_2$). Hence $(u_2, v_3) \notin E_3(Q)$, and by bijectivity $(x_3, y_3) \notin Q$. Because $C_1$ contains infinitely many points while $S(x; \overline{u_1 u_2}) \cap C_1$ contains at most two, there exists a point $(x_4, y_4) \in (C_1 \times C_2) \setminus (Q \cup \{(x_3, y_3)\})$ satisfying $x x_4 \not\equiv u_1 u_2$. Let $\pi : C_1 \times C_2 \to C_1 \times C_2$ be the transposition swapping $(x_3, y_3)$ and $(x_4, y_4)$ while fixing all other points, and define the bijection $\tilde{E} = E_3 \circ \pi$. Since $\pi$ fixes every point of $Q$, $\tilde{E}$ agrees with $E_3$ on all forward queries, causing the procedure to issue the same inverse query $(u_2, v_3)$ and receive $\tilde{E}^{-1}(u_2, v_3) = \pi(E_3^{-1}(u_2, v_3)) = (x_4, y_4)$. Because $x x_4 \not\equiv u_1 u_2$, the transcript of $\tilde{E}$ violates the identity, so any observed violation conclusively rules out $\mathcal{F}_3$. $\blacksquare$

*Scope of the result.* Escaping Theorem 1 and moving past the one-, two-, and three-round behaviors above does not prove that no short-witness shortcut exists for four or more rounds of the Dual-Circle Chord-Swing Cipher. Determining the shortest possible adversarial witness length—and proving whether any specific round depth suffices against higher-order geometric differential or algebraic-representation attacks—remains open (Section 8).

### 6.4 Form IV: Difference-Controlled Modulation (Adaptive Coupling)

In Form III, the secret anchors $k_a, k_b, \dots$ are fixed prior to encryption. A fourth minimal mechanism uses one difference inside the state itself to **modulate** the rule acting on another part of the state.

Extend the state to three circles $(C_1, C_2, C_3)$ with state $(x, y, z)$. Instead of measuring $\overline{x k_a}$ against a static anchor, construct an interior anchor $k^*(z)$ inside $C_1$ by taking the midpoint (or a fixed Thalesian contraction toward $o_1$) of a secret anchor $k_a$ and the transported image of $z$ on $C_1$. Then $z$ dynamically relocates the fold axis and non-linearity profile acting on $(x, y)$, while $(x, y)$ subsequently modulate the anchor acting on $z$. Because the rule's own geometric parameters vary with the state, successive rounds couple state differences multiplicatively rather than fixing a static shear profile.

## 7. The Continuous Stability Barrier and the Emergence of Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$ can execute geometric constructions with exact precision on infinitesimally differentiated points. In any physically realizable or noise-bearing relational universe, however, continuous reversible chains encounter a sharp trade-off between mixing depth and observational precision.

### 7.1 Local Reciprocal Stretch and the Depth-Precision Trade-Off

For any **fixed** finite composition $E$ of continuous chord-swing rounds on the compact torus $C_1 \times C_2$, the inverse $E^{-1}$ is itself uniformly continuous. Consequently, for any target plaintext recovery tolerance $\eta$, there always exists some sufficiently small nonzero ciphertext tolerance $\varepsilon$ such that perturbations within $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$ decrypt within $\eta$ of the true plaintext $(x, y)$. Continuous reversible encryption does not fail at fixed finite depth if the observer can achieve arbitrarily fine precision.

The structural problem is **how rapidly the maximum uniformly safe ciphertext precision** $\varepsilon$ **shrinks as chain depth increases** when the observer faces a fixed lower limit on achievable precision.

**Theorem 4 (Local Reciprocal Stretch and Conditional Depth-Precision Breakdown).**

1. *Local reciprocal stretch:* Let $E$ be a smooth, area-preserving bijection on a compact two-dimensional locus $\mathcal{M}$ (such as a finite composition of chord-swing shear rounds on $C_1 \times C_2$, where each round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$ rigidly along itself and therefore preserves Euclidean area in the number-free sense of Euclid I.35). At any point where the local linear approximation of $E$ stretches infinitesimal segments along one tangent direction in a proportion strictly greater than congruence—mapping a reference segment $\overline{ou}$ to $\overline{ov}$ with $B(o, u, v)$ and $u \neq v$—area preservation forces $E$ to contract infinitesimal segments along a transverse direction in the exact reciprocal proportion. Consequently, the inverse $E^{-1}$ expands infinitesimal ciphertext perturbations along that contracted direction in the same stretching proportion $(o, v) : (o, u)$.

2. *Conditional loss of uniform recovery under a fixed noise floor:* Consider a family of increasingly deep chains $E_a, E_b, \dots$ on $\mathcal{M}$ whose local forward-expanding directions compound across successive rounds (rather than rotating into contracting directions and canceling), so that the maximum uniformly safe ciphertext tolerance $\varepsilon$ compatible with a fixed plaintext recovery tolerance $\eta$ shrinks toward zero with depth. Suppose further that $\mathcal{O}_B$ operates under a fixed nonzero observational **noise floor** $\varepsilon_0$—a lower limit on achievable precision below which perturbations of points or secret anchors cannot be eliminated. Then beyond a finite critical depth, the required uniform tolerance $\varepsilon$ falls strictly below $\varepsilon_0$: there exist admissible observational perturbations within $\varepsilon_0$ that expand under $E^{-1}$ beyond $\mathcal{O}_B$'s distinguishability tolerance $\eta$, destroying any uniform guarantee of reliable recovery.

*Proof Sketch.* (1) Under local affine approximation of a smooth bijection $E$ at a point $p \in \mathcal{M}$, an infinitesimal disk maps to an ellipse of equal area. If the semi-major axis expands by the Thalesian proportion $(o, v) : (o, u)$, area invariance forces the semi-minor axis to contract by the exact reciprocal proportion $(o, u) : (o, v)$. Applying $E^{-1}$ reverses the two axes, mapping the contracted semi-minor direction back to its original length—an expansion by $(o, v) : (o, u)$. (2) When forward stretching compounds across rounds without alignment cancellation, the backward-expanding direction of $E^{-1}$ at expanding points stretches perturbations directed along the contracted axis by an arbitrarily large proportion as depth increases. Thus the largest tolerance $\varepsilon$ guaranteeing recovery within $\eta$ across all states and perturbations shrinks below any fixed positive noise floor $\varepsilon_0$, so admissible perturbations within $\varepsilon_0$ can push the decrypted output outside $\eta$. $\blacksquare$

*(Note on worst-case versus typical failure:* Theorem 4(2) establishes the breakdown of a *uniform* recovery guarantee without invoking probability or measure; characterizing how large a fraction of states or perturbations experience failure at a given depth would require an additional measure or density structure outside our number-free framework.)

This exposes a fundamental tension for deep continuous ciphers under finite precision: **the exact same compounding sensitivity that separates plaintexts above scale** $\delta$ **for** $\mathcal{O}_E$ **erodes uniform decryption stability for** $\mathcal{O}_B$ **under a fixed noise floor.**

A second, independent pressure comes from the security side. By the Scale-Bounded Principle 1 (Section 5.3), whenever a family of continuous bijections on a compact locus admits a common inverse-continuity bound across all keys still compatible with $\mathcal{O}_E$'s observations—or possesses enough known structural regularity for chosen queries to calibrate the local inverse scale of the active key—sufficiently close ciphertexts expose plaintext proximity below a resolution segment $\delta$, so admissible messages must be kept more than $\delta$ apart. (The compatible-key qualification is essential: in analytic coordinates, the family $T_n(x) = x^n$ on $[0, 1]$ has a uniformly continuous inverse for each $n$, yet maps $0$ and $1/2$ arbitrarily close together as $n$ varies, preventing uniform backward inference unless the key is constrained.) Under a fixed noise floor, compounding mixing, and uniformly bounded or calibratable inverse continuity, uniform recovery stability and continuity leakage push in the same direction: away from an unpartitioned continuum and toward mutually separated message regions.

### 7.2 Threshold Regions, Decoding Margins, and Active Contraction

Whereas the breakdown argument in Section 7.1 depends on a *noise floor* $\varepsilon_0$ (a lower limit on unavoidable error), guaranteeing correct symbol recovery at every round requires a complementary assumption: a fixed nonzero **upper bound on observational error** $\varepsilon_{\max}$ bounding the maximum perturbation that can occur during any single round, together with an explicit specification of the **error locus** in which perturbed observations lie. Because Section 4.1 defines $D(p; \varepsilon_{\max})$ over the entire domain $\mathcal{P}$, the admissible error neighborhood around a state $p$ on a circle $C \subset \Pi$ is $D(p; \varepsilon_{\max}) \cap C$ when perturbations are constrained to remain on $C$, or $D(p; \varepsilon_{\max}) \cap \Pi$ when observational noise can displace states off $C$ into the ambient plane $\Pi$.

Given $\varepsilon_{\max}$ for perturbations constrained to a circle locus $C$, an observer can run arbitrarily deep chains reliably by constructively partitioning $C$ into discrete symbol regimes between rounds:

1. **Threshold (Decoding) Regions and Canonical Representatives:** Choose pairwise disjoint open decoding arcs $I_a, I_b \subset C$, each containing a designated **canonical center point** $p_a \in I_a, p_b \in I_b$ representing symbols $A$ and $B$, respectively. Every intended noiseless round output is required to land on one of these canonical representatives.

2. **Locus-Scoped Decoding Margins and Buffer Regions:** Separating $I_a$ and $I_b$ along $C$ by a **buffer arc** wider than $\varepsilon_{\max}$ prevents an error from pushing a point in $I_a$ directly into the rival region $I_b$, but it is not enough by itself: a point near the edge of $I_a$ could still be perturbed into the buffer arc, where the decoding rule makes no promise. To guarantee unambiguous recovery at every round, require that the entire intrinsic error neighborhood on $C$ around each canonical representative lies strictly inside its own decoding arc:

   $$
   D(p_a; \varepsilon_{\max}) \cap C \subset I_a, \qquad D(p_b; \varepsilon_{\max}) \cap C \subset I_b.
   $$

   Equivalently, each canonical output $p_a$ must sit strictly farther than $\varepsilon_{\max}$ (in chord distance along $C$) from both endpoints of $I_a$. Any perturbation along $C$ of magnitude at most $\varepsilon_{\max}$ therefore keeps the observed round output strictly inside its intended decoding arc, never escaping into a buffer arc or rival region. *(Ambient-plane noise: if observational perturbations may move states off* $C$ *into the ambient plane* $\Pi$*, the one-dimensional arcs are replaced by pairwise disjoint open decoding neighborhoods* $I_a, I_b \subset \Pi$ *satisfying* $D(p_a; \varepsilon_{\max}) \cap \Pi \subset I_a$ *and* $D(p_b; \varepsilon_{\max}) \cap \Pi \subset I_b$*.)*

3. **Active Contraction (Non-Invertible Snapping):** Passive labeling is insufficient—if the next round reacts to the exact perturbed position inside $I_a$, sub-threshold variations carry forward, accumulate across rounds, and can enable binary-search reconstruction (symbolic dynamics cryptanalysis). Between rounds, the observer applies a **contractive Axiom 5 rule** that collapses the entire decoding region $I_a$ onto its canonical center $p_a$ (and $I_b$ onto $p_b$), erasing per-round analog drift before it can compound.

Topological connectedness implies that any continuous transition map sending $I_a$ to $p_a$ and $I_b$ to $p_b$ must map some points inside the separating buffer region to intermediate values between $p_a$ and $p_b$, rather than snapping every buffer point cleanly onto one attractor. Yet whenever each round's noiseless output is canonical and per-round observational error within the designated error locus is bounded above by $\varepsilon_{\max}$, the decoding margin ensures every perturbed state lands inside its intended decoding region and is snapped cleanly back to its canonical attractor—showing how the discrete symbol spaces and noise-immune operations of standard cryptography arise as a constructive regime inside the five relational axioms.

## 8. Relation to Existing Literature and Open Questions

The framework developed here unifies concepts previously scattered across four distinct traditions:

* **Synthetic Geometry:** Defining Euclidean space from comparative dissimilarity and equidistance follows the lineage of Euclid's *Elements* (Books I, V, and VI), Mario Pieri's point-and-sphere geometry (1908), and Alfred Tarski's number-free axiomatization of elementary geometry (1959).

* **Relational Physics:** Deriving time and effort from coupled state variations without a background clock follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian Barbour, and Carlo Rovelli's theory of partial observables.

* **Symmetric and Abstract Cryptography:** Preventing chain collapse through incompatible operations reflects Claude Shannon's product ciphers (1949), Horst Feistel's cross-coupled networks (1973), Michael Luby and Charles Rackoff's round bounds (1988), and Xuejia Lai and James Massey's incompatible-group principle (1991). Stripping away Turing machines parallels Ueli Maurer and Renato Renner's *Abstract Cryptography* (2011), though the present work replaces abstract algebraic converters with pre-geometric and synthetic constructions.

* **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely synthetic, compass-only relative of area-preserving chaotic maps such as the Hénon map (1976), Smale's horseshoe (1967), and discretized Baker-map ciphers (Fridrich, 1998), while Section 7 formalizes the precision-sensitivity trade-off documented by Álvarez and Li (2006).

### Open Questions

1. **Shortcut Resistance and Sufficient Round Counts for the Chord-Swing Cipher:** While Theorem 1 rules out four specific collapsible classes, one and two rounds preserve a shared-coordinate distance, and Proposition 3 proves a falsifiable chosen-inverse structural invariant at three rounds, establishing the shortest possible witness-length shortcut for four or more rounds—and determining whether four rounds (or any higher finite round count) suffice to defeat higher-order geometric differential or algebraic-representation attacks—remains open.

2. **Compounding Expansion Across Chord-Swing Rounds:** Theorem 4(2) establishes the loss of uniform recovery guarantees conditionally on compounding forward expansion across rounds. Proving rigorous conditions on anchor placements $(k_a, k_b, \dots)$ under which the Dual-Circle Chord-Swing family exhibits positive Lyapunov-type compounding stretch (rather than periodic or quasi-periodic cancellation) is an open dynamical question.

3. **A Synthetic One-Wayness Conjecture:** Postulates E and B define computational hardness purely in terms of witness-ray length along $R_\tau$ for elementary compass-and-straightedge steps. Formulating and classifying a geometric analog of one-way functions—asking whether there exists an invertible synthetic chain whose forward witness length grows linearly with round depth while every inverse construction requires witness length growing by iterated homothety—offers a coordinate-free reframing of foundational complexity theory.

4. **Non-Euclidean Relational Ciphers:** Our derivation imposed Euclid's parallel axiom to obtain flat space and Thalesian proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic exponential divergence of geodesics *for free*, raising the question of whether hyperbolic comparative dissimilarity simplifies geometric mixing even further.

## 9. Conclusion

Cryptography does not fundamentally depend on integers, numerical bit representations, or external clocks. Carefully distinguishing constructive derivation from logical entailment clarifies the exact role of each primitive. Creation, binary distinguishability, coupled variation, and private key selection (Postulate E) already suffice to construct reversible single-use possibilistic masking (*Form 0*) in four rows—even in the pre-geometric setting of Axiom 1, without geometry, time, or computational bounds. Moving beyond single-use lookup tables, comparative dissimilarity and Tarski–Euclid closure reconstruct continuous space and proportions without numbers, while a coupled oscillator driving a witness ray provides relational effort accounting (Postulate B) for reusing a fixed finite sequence of private creations across messages. Within this geometric arena, we obtain the *Hiding-the-Difference Principle*, chosen-query structural invariants, the *Collapse Theorem*, parallelogram masking, bisector folding, and the reversible *Dual-Circle Chord-Swing Cipher*, for which one and two rounds preserve a shared-coordinate distance, three rounds obey a falsifiable chosen-inverse structural identity, and four-round sufficiency remains open. Finally, local area-preserving reciprocal stretch exposes a worst-case depth-versus-precision trade-off under a fixed observational noise floor, while explicit locus-scoped decoding margins under a per-round error upper bound show how thresholded, actively contracted discrete symbol spaces arise naturally as a constructive regime for deep, reliable secrecy.