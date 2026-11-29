# Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers

## Abstract

Standard cryptographic models rely on discrete algebraic structures, numerical bit representations, and machine or circuit models of computation. This paper asks which minimal operations and privacy assumptions let an observer express secrecy and compare computational work using only relations among constructed objects, tracing how cryptographic architecture evolves constructively from six pre-geometric relational axioms—creation, distinguishability, comparative dissimilarity, variation, and coupled variation—with no numbers, coordinates, or uncreated continuum assumed as observer primitives. First, we prove that creation, distinguishability, discrete variation, and privately shared Axiom 6 coupling laws (Postulate E) already suffice for reversible, single-use ciphertext-only unrecoverability in four rows (*Form 0*, Proposition 1), while immediately revealing equality when one law is reused. Second, iterating explicit compass-and-straightedge operations from a finite seed frame yields a countable constructible Euclidean plane (with primitive dissimilarity proved compatible with segment transport, Proposition 3) and a geometric witness-ray representation of step count (Postulate B); within this setting we prove the *Collapse Theorem* (Theorem 1) and construct the reversible *Dual-Circle Chord-Swing Cipher* (*Form III*, Theorem 3), proving both a uniform fixed-depth Lipschitz bound of $\frac{\pi}{2}\cdot 3^m$ across all interior anchors (Proposition 5) and an exact three-round chosen-inverse structural invariant (Proposition 4), alongside a reversible three-circle nonce-modulated cipher (*Form IV*, Theorem 4) and a conditional arbitrary-depth recovery theorem for discrete round permutations (Proposition 6). Third, we formalize a disjoint, testable bounded-work secrecy regime for eventually learnable predicates (Definition 3) and a quantified finite-noise recovery criterion, leaving explicitly open whether any reusable finite-chain family—including four or more rounds of Form III or nonce-coupled Form IV—achieves a non-trivial bounded-work lower bound or exhibits depth-driven finite-scale breakdown.

## 1. Introduction

Standard cryptographic theory builds on discrete mathematics and abstract computation models: Claude Shannon's information-theoretic framework presupposes probability distributions over finite alphabets (Shannon, 1949), while computational cryptography presupposes Turing machines or Boolean circuits (which measure step count or circuit depth without requiring a physical clock or Euclidean space), integer complexity classes, and finite algebraic structures such as modular rings and elliptic curves.

A parallel tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach (1883) to Julian Barbour (1999), Carlo Rovelli (2002), and the Page–Wootters mechanism (1983)—asks how geometry and duration arise solely from internal relations among distinguishable states. Bridging these traditions raises a sharper foundational question: **which minimal operations and privacy assumptions let an observer express secrecy and compare computational work using only relations among constructed objects?**

This paper traces how cryptography evolves constructively from six minimal axioms describing a pre-geometric observer who can posit distinct entities, compare how different pairs of entities are from one another, vary the difference between creations, and declare how one variation couples to another. Crucially, **"without numbers" describes what the observer needs as primitive data**: the observer manipulates neither numbers nor coordinates, nor is an uncreated continuum of points assumed to exist in advance of the observer's constructions. Where convenient in the author's metatheoretic proofs (such as finite induction over rounds or external real-coordinate analysis of covering lifts, Lipschitz bounds, and tangent stretches), we mark the boundary explicitly between the observer's synthetic primitives and the external analytical lens.

At the outset, we distinguish two senses of *deriving* cryptography from these axioms:

* **Logical entailment:** Must every world satisfying the six axioms contain a secret? The answer is no, as demonstrated immediately by an all-public world in which every observer perceives every creation and every declared Axiom 6 law.

* **Constructive derivation:** Can observers operating strictly with these primitives—supplemented by explicitly identified privacy, geometric construction, and sequential-evaluation assumptions—construct reversible encodings whose public outputs leave hidden messages either unconditionally unrecoverable or subject to a well-defined relational effort measure?

Our goal is to trace this constructive evolution with transparent accounting of every added ingredient and every boundary between proved results and open problems, ordered so that each new layer arrives precisely where the preceding layer reaches a concrete limit:

1. **Minimal Non-Geometric Secrecy (Section 3):** Prove immediately that creation, binary distinguishability, discrete variation, and privately shared Axiom 6 laws (Postulate E) suffice to construct reversible single-use ciphertext-only masking (*Form 0*, Proposition 1)—even in the pre-geometric setting of Axiom 1, without geometry, clocks, or effort bounds—and identify the exact equality relation exposed when the same Axiom 6 law masks two messages.

2. **Constructive Synthetic Space Without Numbers (Section 4):** Generate a countable constructible Euclidean plane from a finite seed frame by iterating explicit compass-and-straightedge operations grounded in Axiom 4 comparative dissimilarity and Axiom 5 crossing variation, proving that primitive dissimilarity agrees identically with segment transport (Proposition 3).

3. **Relational Step Representation, Bounded-Work Secrecy, and Geometric Collapse (Section 5):** Couple an Axiom 5 oscillator via Axiom 6 to a witness ray as a geometric representation of step count, specify explicit evaluation schedules (including a worked constant-cost schedule for signed chord swings) and observable transcripts under Postulate B to define two disjoint possibilistic secrecy regimes (Definition 3), and establish the *Hiding-the-Difference Principle*, chosen-query structural invariants, and the *Collapse Theorem* (Theorem 1).

4. **Minimal Geometric Constructions, Uniform Regularity, and Reliable Discretization (Sections 6–7):** Derive four purely compass-and-straightedge constructions—culminating in the reversible *Dual-Circle Chord-Swing Cipher* (Theorem 3, with exact short-chain analyses and Proposition 4 at three rounds) and a reversible three-circle *Difference-Controlled Modulation* cipher (Theorem 4)—prove a uniform fixed-depth Lipschitz bound across all interior Form III anchors (Proposition 5) alongside local principal reciprocal stretch (Theorem 5), formulate the quantified finite-noise recovery criterion, and prove a conditional arbitrary-depth reliability theorem for a constructive discrete-permutation regime inside the six axioms (Proposition 6).

## 2. The Six Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our ontology begins with six axioms:

* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no background space, energy, mass, or metric time. *(This denies an external spatial arena and external clock parameter, while leaving intact $\mathcal{O}$'s primitive capacity to act—positing entities, varying differences, and declaring relational laws.)*

* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a nonempty domain of creations $\mathcal{P}$ permitting at least two distinct entities. No uncreated entities are assumed to exist in advance of $\mathcal{O}$'s constructions.

* **Axiom 3 (Distinguishability):** For any two creations $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether they are identical ($a = b$) or distinct ($a \neq b$).

* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether the difference between $a$ and $b$ is strictly less than the difference between $c$ and $d$, written $(a, b) \prec (c, d)$.

* **Axiom 5 (Variation):** $\mathcal{O}$ can change the difference between two creations. In the purely discrete setting of Axiom 3, $\mathcal{O}$ can alter whether two creations coincide or differ; once Axiom 4 is invoked, $\mathcal{O}$ satisfies an operational **no-skipping crossing rule** at constructible thresholds—meaning that whenever a constructed locus (such as a line segment or circle) passes from a state strictly inside a dissimilarity ball $D(o; s)$ to a state strictly outside $D(o; s)$, varying the difference across the boundary yields an intermediate threshold creation satisfying $ox \equiv s$, which $\mathcal{O}$ may halt at and posit under Axiom 2. *(In a countable constructible plane generated from finitely many seeds, this operational rule posits witnesses at constructible thresholds rather than tracing an uncountable real-interval path inside $\mathcal{P}$; passages that use real-interval paths operate explicitly in the external real completion $\mathbb{E}^2 \cong \mathbb{R}^2$.)*

* **Axiom 6 (Coupled Variation):** $\mathcal{O}$ can declare relational laws specifying how one variation of a difference varies in conjunction with another variation of a difference.

*Note on notation:* Throughout this paper, subscripts (such as $k_a, k_b$ or $p_0, p_1, p_2$) are used strictly as distinct syntactic labels guaranteed by Axiom 3, never as presupposed numerical quantities inside $\mathcal{O}$'s primitive ontology.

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

From (1)–(4) it follows immediately that $\equiv$ is an equivalence relation on pairs, that $ab \equiv cc$ implies $a = b$ (identity of congruence), and that congruent pairs are freely substitutable inside $\prec$: if $ab \equiv a'b'$, $cd \equiv c'd'$, and $(a, b) \prec (c, d)$, then $(a', b') \prec (c', d')$. No numbers have been introduced as primitive data. A pair $(a, b)$ does not carry a numerical length; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs.

## 3. Minimal Non-Geometric Secrecy: Epistemic Partitioning and Form 0

Before invoking comparative dissimilarity, space, or clocks, we determine the smallest possible constructive route to secrecy and identify the exact assumption that makes secrecy possible.

Throughout this paper, terms such as *message* (plaintext) and *ciphertext* import no external strings, numbers, or semantic content outside the six axioms. A message is strictly a creation $m \in \mathcal{P}$ (or a configuration of creations posited under Axiom 2), and everything an observer can learn about creations consists exclusively of their Axiom 3 identity or distinctness, their Axiom 4 comparative dissimilarities (once invoked in Sections 4–7), and any Axiom 5–6 variations and couplings tested on observed configurations. Encryption is an Axiom 6 law coupling variations of a plaintext creation's differences to variations of an observable ciphertext creation's differences.

### 3.1 Constructive Derivation, the All-Public Counterexample, and Postulate E

A single observer holding Axioms 1–6 possesses ontology, variation, and coupled laws, but cannot hide a declared law from itself. Likewise, a world with multiple observers in which every observer perceives every creation and every declared Axiom 6 law satisfies all six axioms yet contains no secrecy. Secrecy is therefore not *logically entailed* by Axioms 1–6; it requires an explicit epistemic boundary specifying that one group of observers knows which Axiom 6 law (or chain of Axiom 6 laws) is in force while an outsider does not.

* **Postulate E (Epistemic Horizon — Private Axiom 6 Laws):** There exist at least two observers—an authorized group (e.g., $\mathcal{O}_A, \mathcal{O}_B$) and an adversary $\mathcal{O}_E$—operating over a public message locus $\mathcal{M} \subset \mathcal{P}$ and a public family $\mathcal{F}$ of admissible Axiom 6 laws (or composed chains of Axiom 6 laws) $T : \mathcal{M} \to \mathcal{C}$. **The sole shared cryptographic secret is which Axiom 6 law (or chain of Axiom 6 laws)** $T \in \mathcal{F}$ **the authorized observers have declared and put into force:** $\mathcal{O}_A$ and $\mathcal{O}_B$ know the active law $T$, while $\mathcal{O}_E$ does not. Prior to observing any public outputs, $\mathcal{O}_E$ regards every message–law pairing $(m, T) \in \mathcal{M} \times \mathcal{F}$ as possible (ruling out hidden prior constraints linking the message to the chosen law in advance). Following Kerckhoffs's principle, the public *family* $\mathcal{F}$ of candidate laws is known to $\mathcal{O}_E$, while the active instantiation $T \in \mathcal{F}$ is withheld.

No separate ontological category of "secret key objects" is added to the six axioms. In later geometric constructions (Section 6), a law $T \in \mathcal{F}$ is indexed by geometric handles—such as a displacement point $k$ or interior anchor points $(k_a, k_b, \dots)$—lying within the potential loci of the public geometric arena; those handles serve strictly as geometric parameters specifying *which* Axiom 6 law or chain of laws is active.

When $\mathcal{O}_E$ observes or interacts with an active law $T \in \mathcal{F}$, we distinguish four grades of adversarial access:

1. **Ciphertext-only access:** $\mathcal{O}_E$ receives only point handles for the target ciphertext output(s) $\vec{c} = T(\vec{m})$, with no passively supplied known pairs and no forward or inverse queries to $T$.
2. **Known-pair access:** $\mathcal{O}_E$ passively receives a finite initial list of matched point-handle pairs $(m_i, T(m_i))$ alongside target ciphertext(s), with no adaptive queries.
3. **Chosen-query access:** $\mathcal{O}_E$ may adaptively submit constructed plaintext points to $T$ and receive handles for their images.
4. **Chosen-inverse access:** For invertible families, $\mathcal{O}_E$ may additionally submit constructed ciphertext points to $T^{-1}$ and receive handles for their pre-images.

### 3.2 Form 0: Two-Creation Difference Mask

The smallest constructive secrecy result uses only Axioms 2, 3, 5 (discrete variation), and 6 together with Postulate E under ciphertext-only access. Axiom 1 does not enter the proof—the same construction works equally well for an observer who occupies space—but it specifies the austere, pre-geometric setting in which the result still holds. Neither Axiom 4, nor Euclidean space, nor relational duration, nor any computational bound is used.

**Construction (Two-Creation Difference Mask).** Let $a, b \in \mathcal{P}$ be two distinct creations guaranteed by Axiom 2 and distinguished by Axiom 3, with public message and ciphertext space $\mathcal{M} = \mathcal{C} = \{a, b\}$. No separate key creation is needed. Declare the public family $\mathcal{F}_0 = \{T_{\text{id}}, T_{\text{sw}}\}$ consisting of the two bijective Axiom 6 laws coupling the discrete Axiom 5 variation of the Axiom 3 difference between the message $m$ and the public reference creation $a$ directly to the Axiom 3 difference between the public output $c$ and $a$:

* **Identity coupling ($T_{\text{id}}$):** Couples $(c, a)$ to match $(m, a)$ in Axiom 3 distinguishability ($c = a \iff m = a$), so $T_{\text{id}}(a) = a$ and $T_{\text{id}}(b) = b$.

* **Swap coupling ($T_{\text{sw}}$):** Couples $(c, a)$ to oppose $(m, a)$ in Axiom 3 distinguishability ($c = a \iff m \neq a$), so $T_{\text{sw}}(a) = b$ and $T_{\text{sw}}(b) = a$.

Together, these two Axiom 6 laws yield the complete four-row relation:

| Message $m$ | Active Axiom 6 Law $T$ | Public output $c = T(m)$ |
| :--- | :--- | :--- |
| $a$ | $T_{\text{id}}$ | $a$ |
| $a$ | $T_{\text{sw}}$ | $b$ |
| $b$ | $T_{\text{id}}$ | $b$ |
| $b$ | $T_{\text{sw}}$ | $a$ |

**Proposition 1 (Single-Use Ciphertext-Only Possibilistic Masking Without Geometry).** Under Axioms 2, 3, 5, and 6 together with Postulate E (and hence in particular in the pre-geometric setting of Axiom 1):

1. *Exact reversibility for the insider:* Knowing the active Axiom 6 law $T \in \mathcal{F}_0$, applying $T$ twice recovers the message identically: $T(T(m)) = m$ for all $m \in \{a, b\}$ and $T \in \mathcal{F}_0$.

2. *Unconditional single-use ciphertext-only unrecoverability:* Under ciphertext-only access to a single public output $c \in \{a, b\}$ (with no other evaluations of $T$), every candidate message $m' \in \{a, b\}$ admits a unique compatible Axiom 6 law $T' \in \mathcal{F}_0$ such that $T'(m') = c$.

*Proof.* (1) $T_{\text{id}}$ fixes both creations, so $T_{\text{id}}(T_{\text{id}}(m)) = m$; $T_{\text{sw}}$ exchanges $a$ and $b$, so applying $T_{\text{sw}}$ twice restores $m$. (2) By Postulate E, before observing $c$, $\mathcal{O}_E$ regards all four $(m', T')$ rows of the table as possible. If $c = a$, both $(a, T_{\text{id}})$ and $(b, T_{\text{sw}})$ remain compatible; if $c = b$, both $(a, T_{\text{sw}})$ and $(b, T_{\text{id}})$ remain compatible. Thus, even if $\mathcal{O}_E$ inspects the entire table with unlimited effort, $c$ alone rules out neither message. $\blacksquare$

Form 0 isolates the exact role of Postulate E. Both creations $a$ and $b$ and both candidate laws in $\mathcal{F}_0$ are public; the difference in what the authorized receiver and the outsider can infer comes entirely from whether the observer knows which Axiom 6 law is in force. It also shows directly how a two-symbol alphabet arises from distinguishable creations without assuming numerical bits.

At the same time, Form 0 immediately exposes the **predicate-dependent law-reuse barrier**. Suppose $\mathcal{O}_A$ reuses the same active Axiom 6 law $T \in \mathcal{F}_0$ to mask a sequence of messages $m_1, m_2, \dots$ under ciphertext-only access. On the one hand, the equality predicate $\Pi_{\text{eq}}(m_1, m_2) \equiv (m_1 = m_2)$ is immediately determined by checking $c_1 = c_2$, since $c_1 = c_2 \iff m_1 = m_2$. On the other hand, the single-symbol predicate $\Pi_a(m_1, m_2, \dots) \equiv (m_1 = a)$ remains unconditionally unrecoverable even with unbounded effort: swapping $a \leftrightarrow b$ across the entire plaintext string while switching $T_{\text{id}} \leftrightarrow T_{\text{sw}}$ produces a rival compatible pairing yielding the exact same ciphertext string with the opposite truth value for $m_1 = a$. Keeping *every* non-trivial predicate unconditionally unrecoverable across multiple messages requires an unconstrained supply of independent private choices (for instance, an independent selection from $\mathcal{F}_0$ per message). Moving beyond single-use masking to rich message spaces and fixed chains of Axiom 6 laws reused across messages motivates introducing comparative dissimilarity (Section 4) and bounded sequential evaluation (Section 5).

## 4. Constructive Synthetic Space Without Numbers

To obtain Euclidean geometry and proportions without assuming numbers, coordinates, or an uncreated continuum of points as observer primitives, we construct the observer's plane from Axiom 4 ($\prec$) and Axiom 5 (constructible crossing variation) by iterating explicit compass-and-straightedge operations from a finite seed frame, and prove that primitive dissimilarity agrees identically with synthetic segment transport.

### 4.1 Dissimilarity Balls and Spheres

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

for the closed ball and sphere centered at $a$ with radius congruent to $s$. By Minimal Self-Difference, $D(a; a) = \{a\}$, while for any $b \neq a$, both $a$ and $b$ belong to $D(a; b)$.

### 4.2 Metric-Free Betweenness

In Tarski's axiomatization of Euclidean geometry (Tarski, 1959; Tarski and Givant, 1999), lines, planes, angles, and congruence rest on just two primitives: congruence ($ab \equiv cd$) and **betweenness** ($B(a, b, c)$, read "$b$ lies on the closed segment joining $a$ and $c$"). Betweenness need not be added as an independent primitive—it is definable directly from Axiom 4 via ball tangency.

**Definition 1 (Betweenness).** A creation $b$ lies *between* $a$ and $c$, denoted $B(a, b, c)$, if and only if $b$ is the unique point common to the closed dissimilarity balls centered at $a$ and $c$ passing through $b$:

$$
B(a, b, c) \iff D(a; b) \cap D(c; b) = \{b\}.
$$

**Proposition 2 (Elementary Properties of Betweenness).** Under the consistency conditions of Section 2.1:

1. $B(a, a, c)$ and $B(a, c, c)$ hold for all $a, c \in \mathcal{P}$.

2. $B(a, b, c) \iff B(c, b, a)$.

3. $B(a, b, a) \iff b = a$.

4. *Strict monotonicity along segments:* If $B(a, b, c)$ and $b \neq c$, then $(a, b) \prec (a, c)$.

*Proof.* (1) Since $D(a; a) = \{a\}$ and $(c, a) \preceq (c, a)$ implies $a \in D(c; a)$, we have $D(a; a) \cap D(c; a) = \{a\}$. The second identity is symmetric. (2) Immediate from symmetry of set intersection. (3) If $B(a, b, a)$, then $D(a; b) = \{b\}$. Since $(a, a) \preceq (a, b)$ always gives $a \in D(a; b)$, it follows that $a = b$. Conversely, $D(a; a) = \{a\}$. (4) Suppose for contradiction that $(a, c) \preceq (a, b)$. Then $c \in D(a; b)$. By Minimal Self-Difference, $(c, c) \preceq (c, b)$, so $c \in D(c; b)$ as well. Hence $c \in D(a; b) \cap D(c; b) = \{b\}$, forcing $c = b$, a contradiction. Because $\preceq$ is a total preorder (Section 2.1), it follows that $(a, b) \prec (a, c)$. $\blacksquare$

In Euclidean space, for any $b \notin \{a, c\}$, the intersection $D(a; b) \cap D(c; b)$ collapses to $\{b\}$ if and only if the two spheres $S(a; b)$ and $S(c; b)$ are externally tangent at $b$—which occurs precisely when $b$ lies strictly between $a$ and $c$ on the straight segment $\overline{ac}$ (at the endpoints $b = a$ or $b = c$, one of the two balls degenerates to $\{b\}$ itself).

### 4.3 Explicit Constructive Generation of the Euclidean Plane

The coherence conditions of Section 2.1 do not by themselves force $\mathcal{P}$ to be geometric. Consider the **equidifferent (discrete-metric) counterexample**: take any domain $\mathcal{P}$ with at least three distinct creations, declare $(x, x) \prec (y, z)$ whenever $y \neq z$, and declare all pairs of distinct creations equidifferent ($xy \equiv zw$ for all $x \neq y$ and $z \neq w$). Every condition of Section 2.1 is satisfied. Yet for any three distinct creations $a, b, c$, we have $D(a; b) = \mathcal{P}$ and $D(c; b) = \mathcal{P}$, so $D(a; b) \cap D(c; b) = \mathcal{P} \neq \{b\}$. No point lies strictly between any two distinct points, and no midpoints exist.

From congruence ($\equiv$) and betweenness ($B$), we define the standard Euclidean loci:

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.

* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ (when unique) is the **midpoint** $\mu(a, b)$ (with the convention $\mu(a, a) = a$). A line $L'$ is **perpendicular** to $L(a, b)$ at $\mu(a, b)$ if every point of $L'$ belongs to $H(a, b)$.

* **Parallelism:** Two lines in the plane are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

A subtle logical distinction arises when defining a minimally generated plane: closing a set under an *existential* axiom with infinitely many witnesses does not yield a small generated domain (for instance, Tarski's segment-construction axiom allows $a = b$, in which case $B(a, a, x)$ holds by Proposition 2(1) for every point $x$ on the circle $S(a; \overline{cd})$, admitting an entire real circle in a single step if all witnesses are included). To define the observer's generated plane unambiguously and keep the ontology faithful to Axiom 2 (no uncreated points), we generate the plane by iterating **explicit, finite-output compass-and-straightedge operations** inside a standard ambient Euclidean plane $\mathbb{E}^2$ (equipped with Euclidean comparative dissimilarity $\prec$):

1. **Finite Seed Set:** Fix an initial equilateral seed triangle $S_0 = \{o, e_1, e_2\} \subset \mathbb{E}^2$ satisfying $o e_1 \equiv o e_2 \equiv e_1 e_2$, together with any finite collection $S_{\text{ext}} \subset \mathbb{E}^2$ of explicitly posited public or private setup seeds (such as chosen geometric parameters or message seeds). Put $S = S_0 \cup S_{\text{ext}}$.

2. **Explicit Construction Operations:** Starting from $S$, define $\Pi \subset \mathbb{E}^2$ inductively as the **least** set containing $S$ and closed under the following three finite-output operations on previously constructed points:

   * *Line–line intersection:* Given $a \neq b$ and $c \neq d$ such that the lines $L(a, b)$ and $L(c, d)$ in $\mathbb{E}^2$ are distinct and non-parallel, posit their unique intersection point.

   * *Line–circle intersection:* Given $a \neq b$ and a circle $S(p; \overline{cd})$ with $c \neq d$ whose intersection with $L(a, b)$ in $\mathbb{E}^2$ is nonempty (consisting of one tangent point or two distinct points), posit those intersection point(s). *(Branch selection along a ray: for $a \neq b$ and $c \neq d$, intersecting $L(a, b)$ with $S(b; \overline{cd})$ yields two distinct points, and the unique point $x$ satisfying $B(a, b, x)$ selects segment extension cleanly.)*

   * *Circle–circle intersection:* Given two distinct circles $S(p_1; \overline{c_1 d_1})$ and $S(p_2; \overline{c_2 d_2})$ ($c_1 \neq d_1, c_2 \neq d_2$) whose intersection in $\mathbb{E}^2$ is nonempty (one tangent point or two distinct points), posit those intersection point(s). *(Branch selection for chord swings uses the explicit half-plane test constructed in Section 5.1.)*

Because $S$ is finite and each operation adds at most two points per finite tuple of already-constructed points, $\Pi$ is a **countable** constructible Euclidean plane: it is the minimal quadratic-closure Euclidean subplane of $\mathbb{E}^2$ generated by $S$ (when $S_{\text{ext}} = \emptyset$, $\Pi$ is coordinatized over the classical Euclidean constructible field $\mathbb{Q}^{\text{eucl}} \subset \mathbb{R}$). Every point of $\Pi$ is reachable by a finite sequence of compass-and-straightedge steps from $S$, and $\Pi$ automatically satisfies all elementary Euclidean plane axioms—including segment construction for $a \neq b$ (and for $a = b$ by intersecting $S(a; \overline{cd})$ with any constructed line through $a$), five-segment congruence, inner Pasch, two-dimensionality, Euclid's parallel axiom, line–circle and circle–circle intersection closure (Beeson, 2015; Tarski and Givant, 1999), and **Archimedean (Eudoxean) comparability** (since $\Pi \subset \mathbb{E}^2$, concatenating finitely many congruent copies of any nonzero segment $\overline{ab}$ along any ray $\overrightarrow{cd}$ eventually surpasses $d$; no creation sits at an infinite separation from another).

Conversely, in any abstract model of Axioms 2–5, Section 2.1, Definition 1, and these elementary Euclidean plane rules, primitive dissimilarity $\prec$ agrees identically with synthetic segment transport:

**Proposition 3 (Order–Transport Compatibility).** Under Axioms 2–5, Section 2.1, Definition 1, and the Euclidean plane properties satisfied by $\Pi$, let $a, b, c, d \in \Pi$ with $c \neq d$, and let $b'$ be the unique point on ray $\overrightarrow{cd}$ satisfying $cb' \equiv ab$. Then

$$
(a, b) \prec (c, d) \iff \bigl(B(c, b', d) \land b' \neq d\bigr).
$$

(When $c = d$, Minimal Self-Difference gives $\neg((a, b) \prec (c, c))$ immediately.)

*Proof.* Because $b' \in \overrightarrow{cd}$, either $B(c, b', d)$ or $B(c, d, b')$.

* If $B(c, b', d)$ and $b' \neq d$, then Proposition 2(4) yields $(c, b') \prec (c, d)$. Since $ab \equiv cb'$, substitution of congruent pairs inside $\prec$ (Section 2.1) yields $(a, b) \prec (c, d)$.

* If $b' = d$, then $ab \equiv cd$, so $\neg((a, b) \prec (c, d))$.

* If $B(c, d, b')$ and $b' \neq d$, then Proposition 2(4) yields $(c, d) \prec (c, b')$, whence $(c, d) \prec (a, b)$ by congruence substitution and therefore $\neg((a, b) \prec (c, d))$ by asymmetry.

Hence $(a, b) \prec (c, d)$ holds if and only if $B(c, b', d) \land b' \neq d$. $\blacksquare$

**Boundary between $\Pi$ and the external real completion $\mathbb{E}^2$.** The observer $\mathcal{O}$ operates strictly inside the countable constructible plane $\Pi$ using finitely posited points and qualitative relations, with circles and disks denoting potential loci of constructible positions. Whenever our metatheoretic proofs invoke a continuous path over a real interval, a universal covering plane $\widetilde{\Pi} \cong \mathbb{R}^2$, or derivatives on a tangent space (Sections 6.3, 7.1, and the continuous-extension remark in Section 7.2), we state explicitly that those arguments take place in the external real completion $\mathbb{E}^2 \cong \mathbb{R}^2$ containing $\Pi$.

**Product Dissimilarity on Multi-Creation States.** When a state consists of an ordered tuple of points on component loci—such as $(x, y) \in C_1 \times C_2$ in Section 6.3—the observer compares state differences purely via Axiom 4 using the **maximum component dissimilarity**: given $(x_1, y_1)$ and $(x_2, y_2)$, define their product dissimilarity to be the larger (under $\preceq$) of $(x_1, x_2)$ and $(y_1, y_2)$. A closed product dissimilarity neighborhood of radius segment $\varepsilon$ around $(x', y')$ is therefore exactly $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$, matching the product neighborhoods used in Section 7.1.

### 4.4 Proportions and Scaling Without Arithmetic

Constructive Euclidean geometry supports two number-free notions of proportion (Euclid, *Elements*, Books V and VI):

1. **Eudoxean Comparison (Euclid, Book V):** Given a segment $\overline{ab}$ and a ray starting at $o$, $\mathcal{O}$ constructs finitely iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing the relative order of two such concatenated chains along a common ray compares the ratios of differences without invoking numerical division.

2. **Thalesian Proportion and Homothety (Euclid, Book VI):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written

   $$
   (o, a) : (o, b) :: (o, c) : (o, d),
   $$

   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x \notin L(o, u)$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$ (if $x \in L(o, u) \setminus \{o\}$, one first scales an auxiliary point $w \notin L(o, u)$ to $w'$ using $(u, v)$, and then scales $x$ using $(w, w')$; the center $o$ itself remains fixed).

## 5. Relational Step Representation, Bounded Evaluation, and Geometric Security

Axioms 1–5 and explicit Euclidean generation yield the constructible plane $\Pi$ and the capacity to vary differences. We now couple Axiom 5 variation via Axiom 6 to an oscillator and witness ray to obtain a geometric representation of step count, tie elementary costs to observable point-handle transcripts and concrete evaluation schedules under Postulate B, define two disjoint possibilistic secrecy regimes, and prove the Collapse Theorem.

### 5.1 The Elementary Oscillator, the Witness Ray, and Concrete Schedules

Designate a distinguished creation $\omega$ (the *clock*) constrained to occupy two distinguishable reference states $\alpha \neq \beta$ (for example, alternating between antipodal points on a reference circle $S(o_{\text{clk}}; r_{\text{clk}})$). By **Axiom 5**, $\mathcal{O}$ actively varies $\omega$ between $\alpha$ and $\beta$; by **Axiom 6**, any dynamical evolution of a working configuration $X \subset \Pi$ is declared as a law coupling variations of $X$ to transitions of $\omega$.

A pure two-state oscillator ($\alpha \leftrightarrow \beta$) supplies relative rhythm through successive Axiom 5 transitions, but leaves no enduring record distinguishing its first visit to $\alpha$ from its thousandth. To obtain a **geometric representation of step count** without assuming integers as observer primitives, $\mathcal{O}$ attaches a geometric memory trace along a ray.

Fix an auxiliary reference ray $R_\tau$ with origin $o_\tau$ and a fixed unit-difference segment $\overline{o_\tau u}$ (the *tick segment*). Initialize a marker creation $\tau \in R_\tau$ at $o_\tau$, and declare via **Axiom 6** an oriented successor coupling linking each complete Axiom 5 oscillation cycle $\alpha \to \beta \to \alpha$ to varying $\tau$ outward along $R_\tau$ to the unique point $\tau'$ satisfying $B(o_\tau, \tau, \tau')$ and $\tau \tau' \equiv o_\tau u$. Each finite execution of a construction procedure begins at $o_\tau$ and drives $\omega$ through finitely many Axiom 5 cycles, leaving a terminal witness point $\tau_{\text{end}} \in R_\tau$.

To make witness length a completely unambiguous effort measure, we fix the **elementary operations** (each advancing $\tau$ by one tick segment) and their exact output conventions:

1. **Comparison primitives (1 tick each):** Given two held point handles $a, b$, an Axiom 3 distinguishability check returns the Boolean verdict $(a = b)$; given four held handles $a, b, c, d$, an Axiom 4 dissimilarity comparison returns the Boolean verdict $((a, b) \prec (c, d))$. Holding point handles does *not* supply unqueried equality or dissimilarity verdicts for free—each comparison verdict must be paid for explicitly.

2. **Compass-and-straightedge primitives (1 tick each):** Specifying a line $L(a, b)$ ($a \neq b$) from held handles; specifying a circle $S(p; \overline{cd})$ ($c \neq d$) from held handles; or invoking an intersection instruction from Section 4.3 on two already-constructed loci. A line–line intersection returns the unique intersection handle; a line–circle or circle–circle intersection returns an **unordered pair** of handles (or a singleton handle at tangency, or empty when disjoint). Selecting one branch from an unordered pair requires explicit subsequent comparison/construction ticks.

**Worked Constant-Cost Schedule for a Signed Chord Swing.** To make Postulate B concrete for Form III and Form IV (Section 6.3–6.4), equip a public circle $C = S(o; r)$ with four pre-constructed orthogonal orientation handles in $P_{\text{pub}}$: a reference point $q_0 \in C$, its antipode $\bar{q}_0 \in C$, the forward quarter-turn point $q_\perp \in C$ ($q_0 q_\perp \equiv \bar{q}_0 q_\perp$), and its antipode $\bar{q}_\perp \in C$. Given held handles for $y \in C$ and a valid chord segment $s = \overline{xk}$ ($0 \prec s \prec \overline{q_0 \bar{q}_0}$), the observer evaluates $\sigma_+(y; s)$ (and symmetrically $\sigma_-(y; s)$) in **exactly 12 ticks**, independent of $y$ and $s$:

1. Check $y = q_0$ and $y = \bar{q}_0$ (2 Axiom 3 ticks).
2. If $y \notin \{q_0, \bar{q}_0\}$, construct the forward quarter-turn point $y_\perp \in C$ of $y$ as follows: specify $S(q_0; \overline{q_0 y})$ and $S(y; \overline{y q_0})$ (2 ticks); intersect them to obtain the unordered pair $\{h_1, h_2\}$ lying on the perpendicular bisector $H(q_0, y)$ (1 tick); specify $S(h_1; \overline{h_1 \bar{q}_\perp})$ and $S(h_2; \overline{h_2 \bar{q}_\perp})$ (2 ticks); intersect them to obtain the unordered pair $\{\bar{q}_\perp, y_\perp\}$ (1 tick—since $y \notin \{q_0, \bar{q}_0\}$, $\bar{q}_\perp \notin H(q_0, y)$, so these two circles always meet in exactly two distinct points, namely $\bar{q}_\perp$ and its reflection $y_\perp = \tau_{q_0 \to y}(q_\perp)$ across $H(q_0, y)$); test which element equals $\bar{q}_\perp$ (1 Axiom 3 tick) to isolate $y_\perp$. *(If $y = q_0$, set $y_\perp = q_\perp$ and perform 7 dummy comparisons on $P_{\text{pub}}$; if $y = \bar{q}_0$, set $y_\perp = \bar{q}_\perp$ and perform 7 dummy comparisons, keeping total cost fixed at 7 ticks for Step 2.)*
3. Specify $S(y; s)$ (1 tick) and intersect it with $C$ to obtain the unordered pair $\{p_1, p_2\}$ (1 tick).
4. Compare $(p_1, y_\perp) \prec (p_2, y_\perp)$ (1 Axiom 4 tick): because $y_\perp$ is the midpoint of the forward open semicircle bounded by diameter $\overline{y \bar{y}}$, the forward point $\sigma_+(y; s)$ is always strictly closer to $y_\perp$ than the backward point $\sigma_-(y; s)$. Output the closer point for $\sigma_+$ (or the farther point for $\sigma_-$).

Every single swing $\sigma_\pm(y; s)$ therefore executes in exactly 12 ticks, and every Form III double-swing round $\Phi_k$ or $\Psi_k$ executes in **exactly 24 ticks**, completely independent of input points and interior anchors.

**Evaluation Schedules, Oracle Cost, and Budget Expiry.** Each family member $T \in \mathcal{F}$ is paired with a designated **evaluation schedule** $\mathcal{S}_T$ (and $\mathcal{S}_{T^{-1}}$ when invertible) built from the elementary operations above. Querying an active transformation (submitting a constructed handle to an authorized observer or black box evaluating $T$ or $T^{-1}$) is **not** a one-tick primitive: it advances $\tau$ by the exact witness length of $\mathcal{S}_T$ (or $\mathcal{S}_{T^{-1}}$). For fixed-depth Form III and Form IV chains using the worked schedule above, every law in $\mathcal{F}$ shares a **public, law-independent query cost**. For general families where schedule length may depend on $T$ or the input, the elapsed witness advancement of every completed query is recorded explicitly in the observable transcript $\mathcal{T}$ (Section 5.3); if an issued query's schedule cost would exceed the observer's remaining witness budget to $\tau_{\max}$, the oracle call aborts immediately upon reaching $\tau_{\max}$ without returning a point handle, and the procedure halts with $\bot$ (preventing timing leakage past the horizon).

**Definition 2 (Relational Duration Comparison).** Process $\Pi_1$ requires strictly less relational time than process $\Pi_2$ if and only if the terminal witness point $\tau_1$ of $\Pi_1$ lies strictly between $o_\tau$ and the terminal witness point $\tau_2$ of $\Pi_2$:

$$
\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.
$$

Thus, duration comparison reduces entirely back to Axiom 4 betweenness—requiring zero numerical counting by $\mathcal{O}$. An observer can distinguish linear growth (extending the witness ray by one congruent tick per step) from exponential growth (doubling a witness segment via Thalesian homothety at every stage) purely by geometric dominance along $R_\tau$.

### 5.2 Law Reuse and Postulate B

Form 0 (Section 3.2) showed that single-use ciphertext-only possibilistic unrecoverability requires only Postulate E, with no resource bound. When a fixed Axiom 6 law—or a fixed finite chain of Axiom 6 laws $T = R_m \circ \dots \circ R_1$—is reused across multiple messages, some plaintext predicates (such as $m_1 = m_2$ in Form 0) become learnable immediately while others (such as $m_1 = a$ in Form 0 under ciphertext-only access) remain unrecoverable even with unbounded effort. Note that when a geometric family indexes its Axiom 6 laws by constructed points in $\Pi$, our framework does not assign a storage cost to an individual point (Section 5.1 charges only for elementary geometric operations); the structural contrast between single-use masking (Section 6.1) and multi-use geometric ciphers (Section 6.3) is strictly whether authorized observers draw an unconstrained supply of independent private choices across messages or reuse a fixed finite chain of Axiom 6 laws across messages.

Once a predicate *is* eventually learnable from observations across $\mathcal{F}$, Postulate B lets us measure how much relational work any sound decision procedure must expend to certify it:

* **Postulate B (Bounded Relational Evaluation):** Although Axiom 6 permits declaring a composed transformation $T = R_m \circ \dots \circ R_1$ as a coupled relational law, an observer evaluating $T$ on a point cannot read off arbitrary composed outputs in a single act. Every elementary comparison or compass-and-straightedge step (Section 5.1) advances the observer's witness point $\tau$ along $R_\tau$ by one tick segment, including every geometric step used to deduce constraints from the public family $\mathcal{F}$. An authorized observer computes $T(m)$ by executing $\mathcal{S}_T$ sequentially, and each query submitted by $\mathcal{O}_E$ advances $\mathcal{O}_E$'s witness point by that same schedule length (aborting with $\bot$ if $\tau_{\max}$ would be exceeded)—so relational duration remains uniform across all observers. An adversary $\mathcal{O}_E$ executes a finite adaptive procedure starting from a designated finite set of public reference handles $P_{\text{pub}} \subset \Pi$ (defining the seed frame, public loci, orientation handles, and family $\mathcal{F}$, with no secret-dependent precomputed points) and operates within a bounded witness horizon $\tau_{\max} \in R_\tau$.

A cryptographic **shortcut** (or collapse) is an alternative elementary procedure that computes $T(m)$, $T^{-1}(c)$, or a certified verdict on a hidden plaintext relation in substantially shorter witness length than executing the designated chain schedule step by step or searching the parameter space. Crucially, however, counting the cost of enumerating individual candidate laws in $\mathcal{F}$ does *not* by itself yield a lower bound on the work required by $\mathcal{O}_E$: as Theorem 1 illustrates, a compact geometric deduction can eliminate an entire infinite class of candidate laws simultaneously in a handful of elementary steps.

### 5.3 Disjoint Possibilistic Secrecy Regimes, Formal Definitions, and Structural Invariants

When an encrypted communication occurs, $\mathcal{O}_E$ receives point handles for the resulting ciphertexts and may perform elementary Axiom 3, 4, and 5–6 tests and constructions on them under the cost accounting of Section 5.1. Security is strictly directional: testing relations on the **ciphertext** handles must not allow $\mathcal{O}_E$ to certify target relations on the **plaintext** side. Because our ontology contains no external syntax, bit-parity, or semantics beyond Axioms 3–6, specifying security over plaintext Axiom 3, 4, and 6 relations defines the exact scope of perceptible plaintext structure without omitting hidden channels.

#### Formalizing Two Disjoint Possibilistic Regimes

To keep quantifiers exact, handle both bijective and non-bijective laws (such as Form II's fold), and separate unlearnable predicates from learnable-but-expensive predicates, fix:

* a public family $\mathcal{F}$ of admissible Axiom 6 laws $T : \mathcal{M} \to \mathcal{C}$ (each paired with its designated evaluation schedule $\mathcal{S}_T$, and $\mathcal{S}_{T^{-1}}$ if invertible) and finite public setup handles $P_{\text{pub}}$ with declared public setup facts,

* an adversarial access grade (ciphertext-only, known-pair, chosen-query, or chosen-inverse),

* an admissible set $\mathcal{I}$ of target plaintext tuples $\vec{m} = (m_a, m_b, \dots)$, and

* a Boolean target predicate $\Pi(\vec{m}) \in \{\text{true}, \text{false}\}$ expressing a specified Axiom 3 or Axiom 4 relation among the hidden plaintexts (or between hidden plaintexts and $P_{\text{pub}}$).

Let $\mathcal{A}$ be any adaptive procedure permitted under Postulate B. Its **initial transcript** $\mathcal{T}_0$ consists strictly of point handles for $P_{\text{pub}}$, the target ciphertexts $\vec{c} = T(\vec{m})$, any passively supplied known-pair handles permitted by the access grade, and the declared public setup facts. During execution, every comparison instruction (Section 5.1) appends its Boolean verdict to the transcript, and every completed oracle query appends its input–output handle pair together with (whenever schedule lengths are not public and law-independent across $\mathcal{F}$) its elapsed witness advancement. Upon halting within horizon $\tau_{\max}$, $\mathcal{A}$ outputs a verdict in $\{\text{true}, \text{false}, \bot\}$ ($\bot$ denoting abstention).

Let $\mathcal{T}$ be the resulting **complete observable transcript**, and define the **compatible state set**

$$
\mathcal{C}(\mathcal{T}) = \bigl\{(T', \vec{m}') \in \mathcal{F} \times \mathcal{I} \;\big|\; T'(\vec{m}') = \vec{c} \text{ and } (T', \vec{m}') \text{ produces the identical transcript } \mathcal{T} \text{ under } \mathcal{A}\bigr\}.
$$

Writing compatibility in terms of pairs $(T', \vec{m}')$ rather than $(T')^{-1}(\vec{c})$ covers non-injective laws (such as Section 6.2) without ambiguity. We say that $\mathcal{A}$ is **sound for $(\mathcal{F}, \mathcal{I}, \Pi)$** if, on every $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$, whenever $\mathcal{A}$ outputs $v \in \{\text{true}, \text{false}\}$, we have $v = \Pi(\vec{m})$. Because $\mathcal{A}$'s deterministic behavior depends solely on its complete observable transcript $\mathcal{T}$, soundness across all $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ is **strictly equivalent** to requiring that $\mathcal{A}$ output $v \in \{\text{true}, \text{false}\}$ only when $\Pi(\vec{m}') = v$ holds identically for every $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$ (disallowing lucky guesses when rival compatible pairs remain in $\mathcal{C}(\mathcal{T})$).

**Definition 3 (Disjoint Unconditional vs. Bounded-Work Possibilistic Secrecy).** Fix $(\mathcal{F}, \mathcal{I}, \Pi)$, an access grade, and a witness horizon $\tau_{\max} \in R_\tau$:

1. **Unconditional possibilistic unrecoverability (Regime 1):** For every admissible $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ and every finite transcript $\mathcal{T}$ obtainable by any procedure under the access grade (with unbounded witness length), both truth values of $\Pi(\vec{m}')$ occur across $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$. Hence *no* sound procedure can ever output a non-$\bot$ verdict on any admissible instance, regardless of effort.

2. **Bounded-work possibilistic secrecy (Regime 2, under Postulate B):** Requires both **eventual learnability** and a **witness-horizon lower bound** at $\tau_{\max}$:

   * *(a) Eventual learnability:* There exists at least one sound procedure $\mathcal{A}^*$ (under the same $(\mathcal{F}, \mathcal{I}, \Pi)$ and access grade) that halts with the correct Boolean verdict $\Pi(\vec{m}) \in \{\text{true}, \text{false}\}$ on **every** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ in finite (possibly instance-dependent) witness length.

   * *(b) Lower bound at horizon $\tau_{\max}$:* We distinguish two explicit quantifier strengths:

     * *Worst-case bounded secrecy:* Every sound procedure $\mathcal{A}$ running within witness horizon $\tau_{\max}$ outputs $\bot$ on **at least one** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

     * *Uniform (all-instance) bounded secrecy:* Every sound procedure $\mathcal{A}$ running within witness horizon $\tau_{\max}$ outputs $\bot$ on **every** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

Because Regime 1 forbids any sound procedure from ever deciding $\Pi$ whereas Regime 2(a) requires $\Pi$ to be finitely decidable by a sound procedure on every admissible instance, **Regime 1 and Regime 2 are strictly disjoint** (eliminating vacuous lower bounds on unlearnable predicates). Notice also that whether a reused law falls in Regime 1 or Regime 2 depends on the **target predicate** $\Pi$ as well as the family and access grade: in Form 0 with a reused law under ciphertext-only access (Section 3.2), $\Pi_a \equiv (m_1 = a)$ stays in Regime 1, whereas $\Pi_{\text{eq}} \equiv (m_1 = m_2)$ is decided in 1 tick. Throughout this paper, **Regime 1 is proved constructively** in Form 0 (Proposition 1) and Form I (Theorem 2) under ciphertext-only access (where an unconstrained supply of independent private choices keeps *every* non-trivial predicate in Regime 1), whereas **Regime 2 supplies a sharp, testable target**: proving a non-trivial Regime 2 lower bound—worst-case or uniform—for any reusable geometric family such as Form III or Form IV remains open (Section 8).

*(Contrast with probabilistic cryptography.)* In Form 0 and Form I, every candidate message maps to the observed ciphertext under a unique compatible law in $\mathcal{F}$ ("one compatible law per message"). That 1-to-1 structural symmetry eliminates unequal law-to-message multiplicities without invoking numbers, though in an external probabilistic setting a biased selection distribution over $\mathcal{F}$ (for example, choosing $T_{\text{id}}$ far more often than $T_{\text{sw}}$) would preserve the 1-to-1 possibilistic support while skewing guessing probabilities.

#### Deterministic Leakage and Public Nonce Coupling

For a bare reused deterministic bijection $T$ (such as bare Form III in Section 6.3), Axiom 3 equality leaks **deterministically with zero additional queries** (a single one-tick Axiom 3 check $c_i = c_j$ on the target handles certifies $m_i = m_j$), and any repeating or coupled Axiom 6 pattern across a stream of plaintexts manifests directly as a matching repetition or coupling pattern in the ciphertexts. Under chosen-query access, $\mathcal{O}_E$ can also test whether a guessed plaintext $m^*$ equals an unknown target $m_a$ by querying $T(m^*)$ and checking whether $T(m^*) = c_a$. Consequently, a bare deterministic primitive can hide Axiom 4 relations only on an admissible set $\mathcal{I}$ of *distinct* targets whose query histories respect the freshness rule below.

To prevent identical plaintexts from producing identical ciphertexts without drawing a fresh private choice for every message, one may couple each encryption under a reused private law $T$ to a fresh, non-repeating **public creation** (a *geometric nonce*). **Freshness of the nonce alone, however, never suffices to eliminate equality leakage.** For example, say that a nonce-based scheme $(n, c)$ is **publicly separable** if there exists a public family of bijections $\{\phi_n\}$ invertible from $n$ alone such that $\phi_n^{-1}(c) = T(m)$ depends only on $m$ and the reused private law $T$. On $\Pi$, transmitting $(n, E_n(T(m)))$ via parallelogram displacement $E_n$ uses a fresh nonce and changes the transmitted point on every invocation, yet is publicly separable: $\mathcal{O}_E$ immediately applies $E_n^{-1}$ to recover $T(m)$ and still certifies $m_1 = m_2$ with zero additional queries. Avoiding trivial equality leaks requires feeding the public nonce directly into the active private round parameters (as in Form IV, Section 6.4, where we instantiate Definition 3 explicitly on a domain containing both equal and unequal message pairs).

We now separate the two distinct adversarial tasks that arise in the geometric setting: certifying hidden Axiom 4 relations among fresh, distinct plaintexts (*Task A*), and checking law-independent geometric identities on an interactive transcript (*Task B*).

#### Task A: Hiding Relations Among Hidden Plaintexts

To prevent trivial target-query cheats under adaptive chosen-query or chosen-inverse access without creating an artificial rejection side channel, we enforce **freshness** as a rule on adaptive query histories:

* **Freshness Rule:** Since target ciphertext handles $\vec{c} = (c_a, c_b, \dots)$ are public in $\mathcal{T}_0$, $\mathcal{A}$ is syntactically forbidden from submitting any $c_j \in \vec{c}$ as an inverse query (and any passively supplied known pairs in $\mathcal{T}_0$ are disjoint from the target pairs). For forward queries, the oracle evaluates $T(q)$ normally on every submitted $q$ and **never returns a rejection signal** indicating whether $q$ coincides with a hidden target $m_j$ (since a rejection signal on a guessed plaintext would itself leak membership in $\vec{m}$). Instead, a completed run is **fresh** if and only if no target plaintext $m_j \in \vec{m}$ was submitted as a forward query; any non-fresh run is disqualified after halting (its verdict is replaced by $\bot$ and does not count as a valid certification). Because the oracle's responses do not depend on freshness, $\mathcal{C}(\mathcal{T})$ remains determined strictly by the observable transcript $\mathcal{T}$.

**Principle 1 (Hiding the Difference).** Fix a public family $\mathcal{F}$ of Axiom 6 laws $T : \mathcal{M} \to \mathcal{C}$, an access grade, an admissible set $\mathcal{I}$ of distinct plaintext tuples, and a witness horizon $\tau_{\max}$. The family $\mathcal{F}$ satisfies **uniform geometric secrecy** at horizon $\tau_{\max}$ (respectively, **worst-case geometric secrecy**) only if it achieves uniform bounded-work secrecy (respectively, worst-case bounded-work secrecy) under Definition 3(2)—restricted to fresh runs under the Freshness Rule above—for every eventually learnable, non-trivial Axiom 4 target predicate $\Pi(\vec{m})$ on $\mathcal{I}$, including:

1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,

2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, and

3. **Collinear betweenness:** $B(m_a, m_b, m_c)$.

Hiding only the *exact* difference is strictly insufficient. If $T$ preserves ordinal proximity or betweenness, $\mathcal{O}_E$ (with chosen-query access) can localize an unknown plaintext using geometric bisection—cutting the candidate region in half at each query rather than searching the locus linearly.

**Scale bound and inverse continuity.** Forward continuity of $T$ alone guarantees only that sufficiently close plaintexts map to close ciphertexts; backward inference from ciphertexts to plaintexts relies on continuity of the *inverse* $T^{-1}$. If $\mathcal{O}_E$ knows an inverse-continuity bound valid for **every** compatible pair $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$—that is, a ciphertext segment $\varepsilon'$ such that $(c_a, c_b) \prec \varepsilon'$ implies $(m'_a, m'_b) \prec \delta'$ across all $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$—then testing $(c_a, c_b) \prec \varepsilon'$ (1 tick) certifies plaintext proximity $(m_a, m_b) \prec \delta'$. As proved in Proposition 5 (Section 7.1), every fixed-depth-$m$ Form III chain admits a **uniform** Lipschitz bound on $T^{-1}$ across *all* interior anchor choices (even as anchors approach the boundary circle), supplying an explicit family-wide inverse-continuity bound directly. Under chosen-query access, finitely many probes near a reference plaintext $m_0$ can further narrow $\mathcal{C}(\mathcal{T})$ when the public family has known geometric regularity (continuity alone does not suffice for calibration, since distinct continuous maps can agree on every sampled point while varying arbitrarily steeply between them). For families admitting such a common or calibratable inverse-continuity bound, we therefore restrict the admissible input set $\mathcal{I}$ to the **Scale-Bounded Principle 1**: distinct plaintexts pairwise separated by more than a fixed *resolution segment* $\delta$, so the guarantee covers only messages kept at least that far apart. Section 7 returns to the consequences.

#### Task B: Chosen-Query Structural Invariants

Even before attacking fresh, hidden targets, an adversary with interactive access may test whether a black-box bijection $E$ on $\mathcal{M}$ obeys rigid, law-independent geometric identities that can falsify membership in a cipher family.

**Definition 4 (Chosen-Query Structural Invariant).** Let $\mathcal{F}$ be a public family of bijective Axiom 6 laws (or chains of laws) on a locus $\mathcal{M} \subset \Pi$. A **chosen-query structural invariant** for $\mathcal{F}$ is a finite adaptive query procedure—running within witness horizon $\tau_{\max}$ using forward queries (and, if granted, inverse queries) to a black-box bijection $E$ on $\mathcal{M}$—together with a verifiable Axiom 3 or Axiom 4 geometric predicate on its query–response transcript such that:

1. the predicate holds **identically for every** $E \in \mathcal{F}$, and

2. there exists at least one bijection $\tilde{E}$ on $\mathcal{M}$ whose transcript **violates** the predicate.

Because no probability distribution over bijections is assumed, passing the check does not prove that a black box belongs to $\mathcal{F}$ (a bijection outside $\mathcal{F}$ can agree with a member of $\mathcal{F}$ on the finitely many queried points and differ elsewhere). Rather, an observed violation **conclusively falsifies** membership in $\mathcal{F}$.

Separating Definition 4 from Principle 1 keeps our claims exact: Principle 1 governs secrecy of unqueried targets on an explicit admissible set $\mathcal{I}$, while Definition 4 captures falsifiable structural identities in interactive transcripts (such as the short-chain invariants proved in Section 6.3).

### 5.4 The Collapse Theorem

To build complex transformations from a fixed finite sequence of elementary rules, $\mathcal{O}_A$ composes Axiom 6 laws into a chain $T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the elementary family is closed under composition. Under Postulate B, we must distinguish **query count** from **total witness length**, since each oracle query carries the active chain's sequential evaluation cost.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be any of the following classes of transformations on the constructible Archimedean Euclidean plane $\Pi$ (or a line $L \subset \Pi$):

1. **Isometries** on $\Pi$ (maps preserving the difference of every pair onto its own image: $T(a)T(b) \equiv ab$ for all $a, b \in \Pi$),

2. **Similitudes** on $\Pi$ (maps preserving all proportions $(a, b) : (c, d)$),

3. **Affinities** on $\Pi$ (maps preserving collinearity and parallelism), or

4. **One-dimensional strictly monotonic maps** on a line $L$ (injective maps on $L$ preserving betweenness $B(a, b, c)$).

Then any finite chain $T = R_m \circ \dots \circ R_1$ of Axiom 6 rules drawn from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$, yielding two distinct structural shortcuts:

* *Depth-independent total witness collapse for classes (1)–(3):* Given a fixed minimal frame of passively observed known pairs (three non-collinear pairs for affinities, or two distinct pairs plus orientation for similitudes and isometries), an adversary $\mathcal{O}_E$ reconstructs $T^{-1}(c)$ for any target $c$ using **zero additional oracle queries** and a fixed constant number of compass-and-straightedge steps—so total witness length is completely independent of the chain depth $m$, eliminating every rival law in $\mathcal{G}$ at once.

* *Logarithmic-query bisection collapse for class (4):* Given two distinct known pairs on $L$ and chosen-query access to $T$, $\mathcal{O}_E$ can localize $T^{-1}(c)$ for any target $c$ in the image of $T$ to within any chosen positional tolerance segment $\delta$ via outward doubling to bracket $T^{-1}(c)$ (which terminates in finitely many steps by Archimedean comparability, Section 4.3) followed by midpoint bisection. On a bracket of width $W$, the **query count** grows only logarithmically with the ratio of $W$ to $\delta$ (the number of midpoint halvings needed to reduce $W$ below $\delta$, plus the outward doublings needed to bracket $T^{-1}(c)$ on an unbounded line), avoiding linear search along $L$; under Postulate B, because each chosen query pays the active chain's sequential evaluation length, the **total witness length** scales as the product of this logarithmic query count and the single-chain evaluation length rather than being depth-independent.

*Proof.* Each class $\mathcal{G}$ forms a semigroup (indeed, a group for invertible maps) under composition: if $R_1, R_2$ preserve individual pair differences, proportions, parallelism, or injectivity and betweenness, then $R_2 \circ R_1$ preserves the same invariant. Because a planar affinity is uniquely determined by the images of any three non-collinear points (via parallel coordinate projection), and a planar isometry satisfies $m m_i \equiv c c_i$ for every known pair $(m_i, c_i)$ (so via trilateration, the pre-image $m$ of $c$ is the unique common point of the three circles $S(m_i; \overline{c c_i})$ centered at three non-collinear known plaintexts $m_i$ with radii congruent to $\overline{c c_i}$, while similitudes follow by first determining the uniform Thalesian scaling ratio from a single known pair of distinct points), $\mathcal{O}_E$ constructs $T^{-1}(c)$ directly in a fixed, small number of compass-and-straightedge steps with zero further queries, independent of chain depth $m$. For a strictly monotonic map $T$ on $L$, injectivity and preservation of $B(a, b, c)$ ensure that distinct inputs have distinct images and that $B(a, b, c) \iff B(T(a), T(b), T(c))$ for all $a, b, c \in L$ (ruling out constant maps and flat intervals). Hence two distinct known pairs $(m_1, c_1), (m_2, c_2)$ fix whether $T$ preserves or reverses the direction of $L$, and for any target $c$ in the image of $T$, comparing a queried image $T(x)$ against $c$ unambiguously identifies which ray from $x$ contains $T^{-1}(c)$. By Archimedean comparability, stepping outward from $m_1$ by repeated doubling surpasses $T^{-1}(c)$ in finitely many steps, bracketing $T^{-1}(c)$ within a segment of width $W$; repeated midpoint bisection then halves the bracket at every query until it falls strictly below $\delta$. Each query advances $\tau$ by one sequential chain evaluation plus a fixed number of comparison and midpoint steps. $\blacksquare$

**Corollary (Escaping the Collapsible Classes).** Any geometric chain of Axiom 6 laws evaluated on a common Euclidean domain (or lifted to a Euclidean covering plane) that avoids the specific reconstruction and bisection shortcuts of Theorem 1 must exit the isometric, similitude, affine, and one-dimensional strictly monotonic classes. As a constructive design strategy, a cipher can leave these four classes by combining geometrically incompatible operations—for instance, non-linear folding, competing reference anchors, or bounded cyclic wrapping (mirroring Shannon's product ciphers, 1949, and the incompatible-group principle of Lai and Massey, 1991)—with privately selected Axiom 6 round laws interleaved across the chain so it cannot be peeled from either end. (Theorem 1 does not establish that this strategy is the sole way to escape those classes, nor does exiting these four classes prove the absence of all other short-witness shortcuts; proving lower bounds for a specific family remains a separate open problem.)

## 6. Deriving the Minimal Geometric Forms of Cryptography

We now construct four minimal geometric cryptographic primitives strictly within our countable constructible Euclidean plane $\Pi$ of Section 4, using only compass-and-straightedge operations on finitely posited creations. In each construction, geometric points (such as displacement targets or interior anchors) denote potential positions inside $\Pi$ serving solely as parameters identifying which Axiom 6 law (or chain of laws) from the public family $\mathcal{F}$ the authorized observers have placed in force.

### 6.1 Form I: Parallelogram Displacement (Unconditional Ciphertext-Only Unrecoverability)

The geometric counterpart to Form 0 requires no chain and no computational bound (only Postulate E under ciphertext-only access), extending single-use unconditional possibilistic masking to the constructible Euclidean plane.

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$ and let $\mathcal{M} = \mathcal{C} = \Pi$. Define the public family $\mathcal{F}_{\text{pad}} = \{E_k\}_{k \in \Pi}$ of all planar translation Axiom 6 laws, where each law $E_k$ is parameterized by a point $k \in \Pi$ specifying the displacement from $o$ to $k$: given a plaintext point $m \in \Pi$, $c = E_k(m)$ is the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point such that $\overline{oc}$ and $\overline{mk}$ share a midpoint:

$$
\mu(o, c) = \mu(m, k).
$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram $omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and $L(k, c) \parallel L(o, m)$; when they are collinear, $c$ is obtained by transferring segment $\overline{ok}$ along the line starting from $m$ in the direction $\overrightarrow{ok}$.) Knowing the active law $E_k \in \mathcal{F}_{\text{pad}}$, decryption $D_k(c) = E_k^{-1}(c)$ reverses the displacement: $m$ is the reflection of $k$ across $\mu(o, c)$.

**Theorem 2 (Ciphertext-Only Single-Use Unrecoverability and Multi-Use Collapse).**

1. *Single use (Regime 1, ciphertext-only):* Under ciphertext-only access to a single public output $c \in \Pi$ (with no other evaluations of $E_k$) and Postulate E (so every pairing $(m', E_{k'}) \in \Pi \times \mathcal{F}_{\text{pad}}$ is initially possible for $\mathcal{O}_E$), for every candidate plaintext $m' \in \Pi$ there exists a unique compatible translation law $E_{k'} \in \mathcal{F}_{\text{pad}}$ such that $E_{k'}(m') = c$. Thus no candidate plaintext can be ruled out: $c$ alone excludes no Axiom 3 or Axiom 4 relation between $m$ and any other point (*unconditional possibilistic unrecoverability*).

2. *Reused law:* If the same translation law $E_k \in \mathcal{F}_{\text{pad}}$ encrypts two distinct plaintexts $m_1, m_2$ to $c_1, c_2$, then $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$.

*Proof.* (1) For any $m' \in \Pi$ and $c \in \Pi$, reflecting $m'$ across $\mu(o, c)$ uniquely constructs the parameter $k' \in \Pi$ specifying $E_{k'} \in \mathcal{F}_{\text{pad}}$, so every point of $\Pi$ remains consistent with $c$. (2) Because $E_k$ is a rigid translation (an isometry), it preserves every pairwise difference and direction, exposing the exact geometric difference between $m_1$ and $m_2$ directly to $\mathcal{O}_E$. $\blacksquare$

Parallelogram displacement achieves unconditional ciphertext-only possibilistic unrecoverability (Definition 3(1)) even against an adversary with an infinite witness horizon, but inherits the single-use barrier of Form 0: maintaining unconditional unrecoverability for every non-trivial predicate across messages demands an independent private translation choice for each message point. Note that this secrecy is possibilistic rather than probabilistic: the framework contains no probabilities, and the unbounded plane admits no even-handed choice of translation, while restricting $\mathcal{F}_{\text{pad}}$ to translations parameterized inside a bounded ball $D(o; s)$ for a fixed segment $s$ would reveal $m \in D(c; s)$. The analogous family on a circle (all circular rotation laws) has no such boundary, and there every law in the family stands on an equal footing under rotation.

### 6.2 Form II: Iterated Bisector Folding (Minimal One-Way Ambiguity)

To destroy Axiom 4 ordering with a single elementary geometric Axiom 6 law, we introduce the simplest non-monotonic Euclidean operation: folding space onto itself.

**Construction (Half-Space Mirror Fold).** Parameterize an Axiom 6 fold law $F_k$ by a dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector of a public anchor $o$ and a parameter point $k \in \Pi \setminus \{o\}$), which partitions $\Pi \setminus H_k$ into two open half-planes $\Pi^+$ and $\Pi^-$ (with $o \in \Pi^+$). Define $F_k : \Pi \to \Pi^+ \cup H_k$ by:

$$
F_k(x) = \begin{cases} x & \text{if } x \in \Pi^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in \Pi^-, \end{cases}
$$

where $\rho_{H_k}(x)$ is the unique reflection of $x$ across $H_k$ (the point distinct from $x$ such that $H_k$ is the perpendicular bisector of $\overline{x \rho_{H_k}(x)}$).

**Properties:**

* **Non-Monotonicity:** Consider any collinear triple $x_a, x_b, x_c$ crossing $H_k$ with $B(x_a, x_b, x_c)$, $x_a \in \Pi^+$, $x_b \in H_k$, and $x_c \in \Pi^-$: under $F_k$, the folded image $F_k(x_c) = \rho_{H_k}(x_c)$ re-enters $\Pi^+$, reversing relative proximity and destroying collinear betweenness.

* **Pre-Image Branching:** Every point $y \in \Pi^+$ has exactly two distinct pre-images ($y$ and $\rho_{H_k}(y)$). Composing a chain of fold laws $F_{k_1}, F_{k_2}, \dots$ across non-parallel bisectors splits an output point into a tree of scattered pre-images across $\Pi$ that can double at every fold (a branch dies out only where a candidate lies on the wrong side of the preceding crease).

* **Irreversibility:** Because $F_k$ is two-to-one, even an authorized observer who knows the active law $F_k$ cannot invert $F_k(x)$ without external information indicating which half-plane $x$ originally occupied. Iterated folding therefore yields a minimal geometric **information-losing compression primitive**, not a reversible cipher. (One-way here means information-losing: the original input cannot be singled out among its pre-images. It is not preimage resistance—an observer who knows the active fold laws can construct *some* pre-image by unfolding, and under a single fold every output is its own pre-image.)

### 6.3 Form III: The Dual-Circle Chord-Swing Cipher (Minimal Reversible Geometric Cipher)

How can a purely geometric chain of Axiom 6 laws combine non-monotonic folding, non-linear stretching, cyclic wrapping, *and* exact reversibility for the insider—reusing a fixed finite chain across messages without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge architecture: **competing reference frames** (measuring distance to an off-center anchor specifying each round law), **alternating cross-coupling** (holding one component fixed to drive the other, as in a Feistel/Hénon round; Feistel, 1973; Hénon, 1976), and **cyclic wrapping** (moving along a closed circle so displacements wrap seamlessly without boundary collisions). We construct Form III as a bare deterministic reversible core (analogous to a block cipher); as noted in Section 5.3, preventing repeated plaintexts from producing identical ciphertexts under a reused chain requires coupling a fresh public nonce into the active round parameters, which we specify explicitly in Form IV (Section 6.4).

#### Setup

Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public reference circles in $\Pi$ with centers $o_1, o_2$ and congruent radii $o_1 r_1 \equiv o_2 r_2$. Equip each circle with public orthogonal orientation handles $(q_0, \bar{q}_0, q_\perp, \bar{q}_\perp)$ in $P_{\text{pub}}$ as in Section 5.1.

* **Message Space:** The constructible geometric torus $C_1 \times C_2$ equipped with the maximum component dissimilarity of Section 4.3; a plaintext is an ordered pair of posited points $(x, y)$ with $x \in C_1$ and $y \in C_2$.

* **Active Axiom 6 Chain (Geometric Parameterization):** A fixed finite alternating chain of Type-I and Type-II round laws, specified by a sequence of interior anchor points $k_a, k_c, \dots$ lying strictly inside the open disk bounded by $C_1$ (and distinct from $o_1$), alternating with interior anchors $k_b, k_d, \dots$ lying strictly inside the open disk bounded by $C_2$ (and distinct from $o_2$). The circles and open disks represent potential compass loci; under Postulate E, the shared secret is which specific chain of Axiom 6 round laws is active, reused across messages using the constant-cost schedule of Section 5.1 (24 ticks per round).

#### The Elementary Chord-Swing Operator

Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment strictly shorter than the diameter of $C$ (i.e., strictly shorter than $\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with radius congruent to $s$. Because $s$ is strictly positive and strictly less than the diameter of $C$, the circles $C$ and $S(y; s)$ intersect (by circle–circle intersection in Section 4.3) in **exactly two distinct constructible points**, lying on opposite sides of the diameter $\overline{y \bar{y}}$:

* Define $\sigma_+(y; s)$ as the unique point of $C \cap S(y; s)$ in the **forward** open half-plane of $\overline{y \bar{y}}$ (isolated deterministically in 12 ticks by the worked schedule of Section 5.1).

* Define $\sigma_-(y; s)$ as the unique point of $C \cap S(y; s)$ in the **backward** open half-plane of $\overline{y \bar{y}}$.

**Lemma 1 (Validity of Anchor Chords).** If $x \in C_1$ and $k$ lies strictly inside the open disk of $C_1$, then the segment $\overline{xk}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Since $x$ lies on the boundary $C_1$ and $k$ lies in the open interior, $x \neq k$. By the Euclidean triangle inequality applied to $\triangle x o_1 k$ (or collinearity if $x, o_1, k$ lie on a diameter), the segment $\overline{xk}$ is at most the concatenation of $\overline{x o_1}$ (a radius) and $\overline{o_1 k}$ (strictly less than a radius), hence strictly shorter than two radii—the diameter of $C_1$, which is congruent to the diameter of $C_2$. $\blacksquare$

**Lemma 2 (Exact Compass Reversibility).** For every $y \in C$ and every valid chord segment $s$,

$$
\sigma_-\bigl(\sigma_+(y; s); \, s\bigr) = y \quad \text{and} \quad \sigma_+\bigl(\sigma_-(y; s); \, s\bigr) = y.
$$

*Proof.* Let $y' = \sigma_+(y; s)$. By construction, $y' \in C$, $y y' \equiv s$, and $y'$ lies in the forward open half-plane of the diameter through $y$. Consequently, $y$ lies in the backward open half-plane of the diameter through $y'$. Since $y \in C \cap S(y'; s)$ and there is a unique intersection in each open half-plane of the diameter through $y'$, we conclude $\sigma_-(y'; s) = y$. The reverse identity follows by swapping orientations. $\blacksquare$

#### Amplified Swings and Alternating Rounds

To ensure that a single round can sweep across almost a full turn of the target circle, define the **double-swing** purely by self-composition:

$$
\sigma_+^{\circ 2}(y; s) = \sigma_+\bigl(\sigma_+(y; s); \, s\bigr), \qquad \sigma_-^{\circ 2}(y; s) = \sigma_-\bigl(\sigma_-(y; s); \, s\bigr).
$$

By Lemma 2, $\sigma_-^{\circ 2}(\sigma_+^{\circ 2}(y; s); s) = y$ holds identically.

Now define two complementary **alternating Axiom 6 round laws** on $C_1 \times C_2$:

* **Type-I Round** (parameterized by anchor $k_a$ inside $C_1$):

  $$
  \Phi_{k_a}(x, y) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x k_a}\bigr)\Bigr).
  $$

* **Type-II Round** (parameterized by anchor $k_b$ inside $C_2$):

  $$
  \Psi_{k_b}(x, y) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{y k_b}\bigr), \; y\Bigr).
  $$

An **alternating chain** composes Type-I and Type-II round laws with distinct interior anchors; for example, a four-round chain takes the form

$$
E_{k_a, k_b, k_c, k_d}(x, y) = \bigl(\Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\bigr)(x, y).
$$

**Theorem 3 (Exact Insider Decryption).** An authorized observer who knows the active chain $(\Phi_{k_a}, \Psi_{k_b}, \Phi_{k_c}, \Psi_{k_d})$ recovers $(x, y)$ uniquely from the ciphertext $(x', y')$ using only compass swings, without ever inverting the many-to-one anchor-distance function $x \mapsto \overline{x k}$.

*Proof.* In a Type-I round $\Phi_{k_a}(x, y) = (x_1, y_1)$, the driving component is preserved: $x_1 = x$. Hence the receiver directly reconstructs the exact chord segment $\overline{x_1 k_a} = \overline{x k_a}$ and applies $\sigma_-^{\circ 2}(y_1; \overline{x_1 k_a}) = y$ by Lemma 2. Type-II rounds invert identically by holding $y$ fixed. Reversing the sequence of round laws recovers $(x, y)$ uniquely. $\blacksquare$

#### Comparison with Theorem 1 on a Common Covering Plane

Because Theorem 1 classifies maps on a Euclidean plane $\Pi$ or line $L$ whereas Form III acts on the torus $C_1 \times C_2$, comparing them on a **common Euclidean space** operates explicitly in the external real completion $\mathbb{E}^2 \cong \mathbb{R}^2$ (Section 4.3), lifting Form III to the universal covering plane $\widetilde{\Pi} \cong \mathbb{R}^2$ of the real torus completing $C_1 \times C_2$ (identifying each factor circle with a line modulo one circumference).

1. **Lifted Elementary Rounds Exit All Four Collapsible Classes:** On the covering plane $\widetilde{\Pi}$, a Type-I round $\Phi_{k_a}$ lifts to $(u, v) \mapsto (u, v + f_{k_a}(u))$, where the double-swing angular shift $f_{k_a}$ is periodic (with period one circumference of $C_1$) and strictly nonconstant whenever $k_a \neq o_1$. Because every periodic affine real function is constant, the lifted map $\widetilde{\Phi}_{k_a}$ is never affine (and hence never a similitude or an isometry). Moreover, letting $D_{k_a}$ be the diameter of $C_1$ through $o_1$ and $k_a$, points $x, \tilde{x} \in C_1$ symmetric across $D_{k_a}$ satisfy $x k_a \equiv \tilde{x} k_a$, so $f_{k_a}$ is folded two-to-one around the hidden axis $D_{k_a}$ and is never strictly monotonic on a full period. (Note on analytic coordinates: circle-intersection coordinates are algebraic in Cartesian coordinates on $\Pi$, while the lifted angular shift $f_{k_a}(u)$ on the covering plane is transcendental, involving inverse trigonometric functions of the chord length.)

2. **Multi-Round Lifts and Non-Cancellation:** Because non-affinity of individual factors does not automatically imply non-affinity of an arbitrary composition (for instance, composing a round with its own inverse collapses to the identity), multi-round lifts must be checked directly. In the external real completion $\mathbb{E}^2$, deforming each interior anchor along the real segment $k_a \to o_1$ (and $k_b \to o_2$) deforms every round $\Phi_{k_a}, \Psi_{k_b}$ continuously into a constant rotation of the real torus, which is homotopic to the identity. Consequently, **every finite chain $E$ of chord-swing rounds is homotopic to the identity**, so any affine lift $\widetilde{E}$ on $\widetilde{\Pi}$ must have linear part equal to the identity matrix—i.e., $E$ would have to degenerate to a pure constant rotation $(x, y) \mapsto (R_1(x), R_2(y))$. For one, two, and three rounds with off-center anchors, this is ruled out immediately (the lifted coordinates depend periodically and nonconstantly on the transverse variable); for four or more rounds, ruling out accidental affine degeneration requires excluding full cancellation along the chain.

3. **Cyclic Wrapping Without Boundary Stalls:** Unlike unbounded planar shifts, the double-swing wraps seamlessly around $C_2$ without boundary collisions. When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$ ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly a half-turn and a double-swing up to nearly a full turn around $C_2$. Note that crossing any chosen angular coordinate cut changes only the displayed chart value abruptly while the underlying points on $C_2$ remain continuously adjacent—indeed, Proposition 5 (Section 7.1) proves that every single round and its inverse remain uniformly Lipschitz across the entire circle.

#### Short-Chain Structural Behavior and the Three-Round Invariant

Examining Form III at depths one, two, and three highlights the sharp distinction between recovering a relation among hidden targets (**Task A**) and falsifying membership in a cipher family via an interactive transcript identity (**Task B**), paralleling the round thresholds of Luby and Rackoff (1988) for discrete Feistel networks:

* *One round ($\Phi_{k_a}$):* Not only is the first coordinate left fixed, but for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$, preserving the shared-coordinate distance $y'_1 y'_2 \equiv y_1 y_2$.

* *Two rounds ($\Psi_{k_b} \circ \Phi_{k_a}$):* Does not repair this leak—$\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the second component untouched, so plaintexts $(x, y_1)$ and $(x, y_2)$ sharing $x$ still yield $y'_1 y'_2 \equiv y_1 y_2$. In **Task B** (chosen-query access), $\mathcal{O}_E$ directly chooses two inputs sharing $x$ to obtain a two-query structural invariant (Definition 4); in **Task A** (hidden targets), this identity certifies $y_1 y_2 \equiv y'_1 y'_2$ whenever the shared-$x$ premise is known or enforced by the admissible input set $\mathcal{I}$.

* *Three rounds ($\Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$):* Eliminates the shared-coordinate distance identity on forward outputs, yet still obeys an exact, falsifiable chosen-inverse structural identity in **Task B** (Proposition 4 below).

To state this three-round identity purely synthetically, recall that for any two points $p, q$ on a circle $C = S(o; r)$, there is a unique orientation-preserving **circle rotation** $\tau_{p \to q} : C \to C$ carrying $p$ to $q$: when $p \neq q$, it is constructed with compass and straightedge as reflection across the diameter $L(o, p)$ followed by reflection across the perpendicular bisector $H(p, q)$ (which passes through $o$); when $p = q$, $\tau_{p \to p}$ is the identity. Every chord-swing $\sigma_+^{\circ 2}(\cdot; s)$ is a circle rotation determined solely by $s$, and any two rotations of $C$ commute.

**Proposition 4 (Three-Round Chosen-Inverse Structural Invariant).** Let $\mathcal{F}_3 = \{E_3 = \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\}$ be the family of three-round Dual-Circle Chord-Swing chains. There exists a chosen-query structural invariant (Definition 4) for $\mathcal{F}_3$ using at most three forward queries (two generically) and one inverse query: its output identity holds identically for every chain $E_3 \in \mathcal{F}_3$, and there exists a bijection on the constructible torus $C_1 \times C_2$ whose transcript violates it.

*Proof.* Given black-box forward and inverse access to $E_3 \in \mathcal{F}_3$, fix $x \in C_1$ and choose distinct constructible points $y_1, y_2 \in C_2$ whose ciphertexts $(u_1, v_1) = E_3(x, y_1)$ and $(u_2, v_2) = E_3(x, y_2)$ satisfy $u_1 \neq u_2$ (since the double-swing rotation angle is injective in the chord and $a \mapsto \overline{a k_b}$ is two-to-one on $C_2$, at most one choice of $y_2 \neq y_1$ can produce $u_1 = u_2$, so testing at most two candidates for $y_2$ guarantees $u_1 \neq u_2$). Denote by $R_1(x)$, $R_2(a)$, and $R_3(u)$ the circle rotations induced by $\Phi_{k_a}$, $\Psi_{k_b}$, and $\Phi_{k_c}$, respectively, and let $a_1 = R_1(x)(y_1)$ and $a_2 = R_1(x)(y_2)$ be the intermediate $C_2$-points after Round 1. Because rotations on $C_2$ commute,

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

Consequently, the Axiom 4 chord congruence $x x_3 \equiv u_1 u_2$ (together with matching orientation on $C_1$) holds identically on the query–response transcript for every $E_3 \in \mathcal{F}_3$, establishing condition (1) of Definition 4.

To verify condition (2), fix any $E_3 \in \mathcal{F}_3$ and let $Q \subset C_1 \times C_2$ be the finite set of forward queries (at most three points) issued when running the procedure on $E_3$, with inverse query $(u_2, v_3)$ and inverse output $(x_3, y_3) = E_3^{-1}(u_2, v_3)$. Every point in $Q$ either maps to a ciphertext with first coordinate $u_1 \neq u_2$ (namely $(x, y_1)$ and any discarded candidate $(x, y_2')$) or maps to $(u_2, v_2)$ with $v_2 \neq v_3$ (since $y_1 \neq y_2$). Hence $(u_2, v_3) \notin E_3(Q)$, and by bijectivity $(x_3, y_3) \notin Q$. Because repeated arc bisection yields arbitrarily many distinct constructible points on $C_1$ while $S(x; \overline{u_1 u_2}) \cap C_1$ contains at most two, $\mathcal{O}$ can posit a point $(x_4, y_4) \in (C_1 \times C_2) \setminus (Q \cup \{(x_3, y_3)\})$ satisfying $x x_4 \not\equiv u_1 u_2$. Let $\pi : C_1 \times C_2 \to C_1 \times C_2$ be the transposition swapping $(x_3, y_3)$ and $(x_4, y_4)$ while fixing all other points, and define the bijection $\tilde{E} = E_3 \circ \pi$. Since $\pi$ fixes every point of $Q$, $\tilde{E}$ agrees with $E_3$ on all forward queries, causing the procedure to issue the same inverse query $(u_2, v_3)$ and receive $\tilde{E}^{-1}(u_2, v_3) = \pi(E_3^{-1}(u_2, v_3)) = (x_4, y_4)$. Because $x x_4 \not\equiv u_1 u_2$, the transcript of $\tilde{E}$ violates the identity, so any observed violation conclusively rules out $\mathcal{F}_3$. $\blacksquare$

*Interpreting Proposition 4 and open scope.* Notice the precise boundary illustrated by Proposition 4: the procedure does *not* recover a hidden unqueried plaintext (Task A), nor does passing the check prove a black box lies in $\mathcal{F}_3$; rather, it demonstrates an exact law-independent geometric law obeyed by every three-round chain that allows $\mathcal{O}_E$ to falsify membership in $\mathcal{F}_3$ with four queries. Conversely, escaping Theorem 1 on the covering plane and moving past one, two, and three rounds does *not* prove a Regime 2 lower bound under Definition 3(2) for four or more rounds. Determining whether any finite round count satisfies eventual learnability together with a non-trivial witness-horizon lower bound remains open (Section 8).

### 6.4 Form IV: Difference-Controlled Modulation (Complete Three-Circle Reversible Cipher)

In Form III, the anchor parameters specifying each round's Axiom 6 law remain static across encryptions. We now construct a complete, purely compass-and-straightedge reversible primitive in which one circle component dynamically **modulates** the interior anchor governing the Axiom 6 round law acting on the remaining two circles, allowing a fresh public nonce to enter directly into the active round anchor rather than acting as an external post-encryption shift.

#### Setup and Synthetic Circle Transport

Let $C_1 = S(o_1; r_1)$, $C_2 = S(o_2; r_2)$, and $C_3 = S(o_3; r_3)$ be three congruent public reference circles in $\Pi$ with congruent radii, each equipped with public orthogonal orientation handles as in Section 5.1. For any distinct $i, j \in \{1, 2, 3\}$, define the public rigid translation $\iota_{i \to j} : C_i \to C_j$ synthetically by parallelogram displacement: for $p \in C_i$, $\iota_{i \to j}(p)$ is the unique point $q$ such that $\mu(o_i, q) = \mu(p, o_j)$ (reflection of $o_i$ across $\mu(p, o_j)$). Since $o_j q \equiv o_i p \equiv o_i r_i$, $\iota_{i \to j}$ maps $C_i$ bijectively onto $C_j$.

* **State Space:** The constructible three-circle torus $C_1 \times C_2 \times C_3$, with state $(x, y, z)$.

* **Active Axiom 6 Chain:** A fixed finite cyclic sequence of modulated round laws parameterized by strictly interior anchors $k_a$ inside the open disk of $C_1$, $k_b$ inside the open disk of $C_2$, $k_c$ inside the open disk of $C_3$, and so on, executed with a public, law-independent step schedule per round (the fixed-cost circle transport and midpoint construction followed by the 24-tick double-swing schedule of Section 5.1).

Given a strictly interior anchor $k_a$ inside $C_1$ and a modulating point $z \in C_3$, define the **modulated interior anchor** inside $C_1$ as the midpoint

$$
k_a^*(z) = \mu\bigl(k_a, \, \iota_{3 \to 1}(z)\bigr).
$$

Define $k_b^*(x) = \mu(k_b, \iota_{1 \to 2}(x))$ inside $C_2$ and $k_c^*(y) = \mu(k_c, \iota_{2 \to 3}(y))$ inside $C_3$ identically.

**Lemma 3 (Strict Interiority and Injective Dependence of Modulated Anchors).** For every strictly interior point $k_a$ in the open disk of $C_1$ and every $z \in C_3$:

1. The modulated anchor $k_a^*(z)$ lies strictly inside the open disk bounded by $C_1$ and is strictly distinct from the center $o_1$.

2. Distinct modulating points $z_1 \neq z_2 \in C_3$ yield distinct modulated anchors $k_a^*(z_1) \neq k_a^*(z_2)$ (and for fixed $z$, distinct private parameters $k_a \neq k_a'$ likewise yield distinct modulated anchors).

3. For every $x \in C_1$, the chord segment $\overline{x \, k_a^*(z)}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Let $w = \iota_{3 \to 1}(z) \in C_1$, so $o_1 w \equiv o_1 r_1$ while $(o_1, k_a) \prec (o_1, r_1)$. (1) Reflect $o_1$ across $k_a^*(z) = \mu(k_a, w)$ to obtain $o_1'$, so that $k_a^*(z) = \mu(o_1, o_1')$. Half-turn symmetry about $k_a^*(z)$ exchanges $o_1 \leftrightarrow o_1'$ and $k_a \leftrightarrow w$, giving $k_a o_1' \equiv w o_1 \equiv o_1 r_1$. By the Euclidean triangle inequality on $\triangle o_1 k_a o_1'$ (or segment addition if collinear), $\overline{o_1 o_1'}$ is at most the concatenation of $\overline{o_1 k_a}$ (strictly shorter than a radius) and $\overline{k_a o_1'}$ (congruent to a radius), hence strictly shorter than a diameter $\overline{r_1 \bar{r}_1}$. Since $k_a^*(z) = \mu(o_1, o_1')$ and $o_1 = \mu(r_1, \bar{r}_1)$, midpoint bisection preserves strict order, yielding $(o_1, k_a^*(z)) \prec (o_1, r_1)$—so $k_a^*(z)$ lies strictly inside the open disk of $C_1$. Moreover, if $k_a^*(z) = o_1$, then $o_1 = \mu(k_a, w)$ would force $o_1 k_a \equiv o_1 w \equiv o_1 r_1$, contradicting $(o_1, k_a) \prec (o_1, r_1)$. Thus $k_a^*(z) \neq o_1$. (2) Both the translation $\iota_{3 \to 1}$ and the midpoint map $w \mapsto \mu(k_a, w)$ (whose inverse reflects $k_a$ across the midpoint) are injective, as is $k_a \mapsto \mu(k_a, w)$ for fixed $w$. (3) Follows directly from (1) and Lemma 1. $\blacksquare$

*(Geometric note: while Lemma 3(2) proves that distinct nonces always produce distinct interior anchors $k_a^*(z_1) \neq k_a^*(z_2)$, they do not always change the line $L(o_1, k_a^*(z))$ defining the fold axis—if $\iota_{3 \to 1}(z_1)$ and $\iota_{3 \to 1}(z_2)$ are opposite endpoints of the diameter through $o_1$ and $k_a$, both distinct anchors lie along that same diameter.)*

#### Explicit Forward and Inverse Round Laws

Define the three cyclic **Adaptive Modulated Round Laws** on $C_1 \times C_2 \times C_3$:

* **Type-A Round** (modulating $k_a$ by $z$ to drive $y$ from $x$):

  $$
  \Theta^{(1)}_{k_a}(x, y, z) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x \, k_a^*(z)}\bigr), \; z\Bigr),
  $$

  with inverse $\bigl(\Theta^{(1)}_{k_a}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(x_1, \; \sigma_-^{\circ 2}\bigl(y_1; \, \overline{x_1 \, k_a^*(z_1)}\bigr), \; z_1\Bigr)$.

* **Type-B Round** (modulating $k_b$ by $x$ to drive $z$ from $y$):

  $$
  \Theta^{(2)}_{k_b}(x, y, z) = \Bigl(x, \; y, \; \sigma_+^{\circ 2}\bigl(z; \, \overline{y \, k_b^*(x)}\bigr)\Bigr),
  $$

  with inverse $\bigl(\Theta^{(2)}_{k_b}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(x_1, \; y_1, \; \sigma_-^{\circ 2}\bigl(z_1; \, \overline{y_1 \, k_b^*(x_1)}\bigr)\Bigr)$.

* **Type-C Round** (modulating $k_c$ by $y$ to drive $x$ from $z$):

  $$
  \Theta^{(3)}_{k_c}(x, y, z) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{z \, k_c^*(y)}\bigr), \; y, \; z\Bigr),
  $$

  with inverse $\bigl(\Theta^{(3)}_{k_c}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(\sigma_-^{\circ 2}\bigl(x_1; \, \overline{z_1 \, k_c^*(y_1)}\bigr), \; y_1, \; z_1\Bigr)$.

An adaptive modulated chain $E_{\text{mod}}$ composes cyclic blocks of Type-A, Type-B, and Type-C rounds (e.g., $\Theta^{(3)}_{k_f} \circ \Theta^{(2)}_{k_e} \circ \Theta^{(1)}_{k_d} \circ \Theta^{(3)}_{k_c} \circ \Theta^{(2)}_{k_b} \circ \Theta^{(1)}_{k_a}$).

**Theorem 4 (Exact Insider Decryption and Anchor-Modulated Nonce Mode).**

1. *Exact reversibility:* Every adaptive modulated chain $E_{\text{mod}}$ is a bijection on $C_1 \times C_2 \times C_3$. Knowing the active round anchors, an authorized observer recovers $(x, y, z)$ uniquely from $(x', y', z') = E_{\text{mod}}(x, y, z)$ by applying the inverse round laws $\bigl(\Theta^{(i)}_{k}\bigr)^{-1}$ in reverse order using only compass-and-straightedge constructions.

2. *Anchor-modulated public-nonce mode:* To encrypt a plaintext $(x, y) \in C_1 \times C_2$ using a fresh public geometric nonce $n \in C_3$, the sender initializes $(x_0, y_0, z_0) = (x, y, n)$ and transmits $(x', y', z') = E_{\text{mod}}(x, y, n)$ (treating $n$ as known to $\mathcal{O}_E$). The receiver inverts $E_{\text{mod}}$ on $(x', y', z')$ to recover $(x, y)$ identically and verify $z_0 = n$. Distinct nonces $n_1 \neq n_2$ yield distinct first-round interior anchors $k_a^*(n_1) \neq k_a^*(n_2)$ computed jointly from the private parameter $k_a$ and the public nonce (before subsequent Type-B and Type-C rounds update $z$ and $x$), and by injectivity of $E_{\text{mod}}$ yield distinct ciphertext triples $E_{\text{mod}}(x, y, n_1) \neq E_{\text{mod}}(x, y, n_2)$ for any fixed plaintext $(x, y)$.

*Proof.* (1) By Lemma 3, every modulated chord in every round is strictly positive and strictly shorter than the circle diameter. In $\Theta^{(1)}_{k_a}(x, y, z) = (x_1, y_1, z_1)$, both $x_1 = x$ and $z_1 = z$ are preserved, allowing the receiver to reconstruct $k_a^*(z_1) = k_a^*(z)$ and $\overline{x_1 k_a^*(z_1)}$ directly and invert $\sigma_+^{\circ 2}$ via Lemma 2. Type-B and Type-C rounds invert identically by holding $(x, y)$ and $(y, z)$ fixed, respectively. Composing bijections yields a bijection inverted by reversing the round sequence. (2) Distinctness of first-round anchors follows directly from Lemma 3(2), and distinctness of ciphertext triples follows immediately from injectivity of $E_{\text{mod}}$ on $C_1 \times C_2 \times C_3$. $\blacksquare$

*Formal unlinkability instantiation and open status.* Injectivity alone guarantees distinct outputs for distinct nonces (even the trivial map $(m, n) \mapsto (m, n)$ has that property), so Theorem 4 establishes exact synthetic reversibility together with joint private-parameter/public-nonce anchor dependence in Round 1. To pose **cross-message unlinkability** non-vacuously under Definition 3, fix a fixed-depth Form IV family $\mathcal{F}_{\text{mod}}$ together with two distinct public nonces $n_1 \neq n_2 \in C_3$ in $\mathcal{T}_0$, set the admissible target set $\mathcal{I}_{\text{unlink}} \subset (C_1 \times C_2)^2$ to include **both** equal message pairs ($m_1 = m_2$) and unequal message pairs ($m_1 \neq m_2$, in contrast to Principle 1's distinct-message domain), give $\mathcal{O}_E$ the ciphertext handles $E_{\text{mod}}(m_1, n_1)$ and $E_{\text{mod}}(m_2, n_2)$ under the chosen access grade, and take the equality predicate $\Pi_{\text{eq}}(m_1, m_2) \equiv (m_1 = m_2)$. Proving that no admissible public coordinate change can separate the nonce from the output—and establishing whether $\mathcal{F}_{\text{mod}}$ achieves a non-trivial Regime 2 lower bound for $(\mathcal{F}_{\text{mod}}, \mathcal{I}_{\text{unlink}}, \Pi_{\text{eq}})$—remains open (Section 8).

## 7. Precision Sensitivity and Constructive Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$ can execute geometric constructions with exact precision on arbitrarily differentiated points. In any physically realizable or noise-bearing relational universe, however, geometric reversible chains confront observational perturbations. We prove a uniform fixed-depth regularity bound for Form III and local principal reciprocal stretch for area-preserving shears, formulate a quantified finite-noise recovery guarantee and its depth-driven breakdown criterion, and then prove a conditional arbitrary-depth reliability theorem for a constructive discrete-permutation regime inside the six axioms.

### 7.1 Uniform Fixed-Depth Regularity, Local Principal Stretch, and the Quantified Finite-Noise Criterion

We analyze Form III on $C_1 \times C_2$ using the external real completion $\mathbb{E}^2$ of Section 4.3, recalling that $C_1, C_2$ and their open disks represent potential compass loci. A remarkable geometric property of the double-swing operator is that as an interior anchor approaches the circle boundary, differentiating the swing angle introduces an apparently singular denominator that is compensated identically by the geometry of the driving chord—yielding one uniform Lipschitz bound across **all** strictly interior anchors without imposing a radial safety margin away from the boundary.

**Proposition 5 (Uniform Fixed-Depth Lipschitz Bound for Form III).** Let $C_1, C_2$ be congruent circles of common radius $R$ in the external real completion $\mathbb{E}^2$ containing $\Pi$, equipped with the maximum component chord metric $d_{\text{chord}}$ (representing the product dissimilarity of Section 4.3) and the maximum intrinsic angular distance $d_{\angle}$ (shortest arc angle in $[0, \pi]$ on each circle). Then for **every** choice of strictly interior anchors $(k_1, \dots, k_m)$ and the resulting depth-$m$ alternating Form III chain $E$ on $C_1 \times C_2$:

1. Both $E$ and $E^{-1}$ are Lipschitz with constant at most $3^m$ in the maximum angular distance $d_{\angle}$.

2. Both $E$ and $E^{-1}$ are Lipschitz with constant at most $\frac{\pi}{2}\cdot 3^m$ in the maximum chord metric $d_{\text{chord}}$ (independent of the radius $R$ and of all interior anchor locations):

   $$
   d_{\text{chord}}(p, q) \le \frac{\pi}{2}\cdot 3^m\, d_{\text{chord}}\bigl(E(p), E(q)\bigr)
   $$

   and symmetrically $d_{\text{chord}}(E(p), E(q)) \le \frac{\pi}{2}\cdot 3^m\, d_{\text{chord}}(p, q)$ for all $p, q \in C_1 \times C_2$.

*Proof.* Because chord-swing constructions are homogeneous under uniform scaling, normalize both circles to unit radius ($R = 1$) centered at the origin, parameterize the driving circle by $x(u) = (\cos u, \sin u)$, and let $k$ be any strictly interior anchor ($|k| < 1$). Put $s(u) = |x(u) - k| \in (0, 2)$ and $e(u) = (x(u) - k)/s(u)$, so that $k = x - s e$ with $|e| = 1$. Expanding $|k|^2 = |x - s e|^2 < 1$ gives $1 - 2s(x \cdot e) + s^2 < 1$, whence $x \cdot e > s/2$. Because $x'(u)$ is a unit tangent vector orthogonal to $x(u)$, $\{x(u), x'(u)\}$ is an orthonormal basis, so

$$
|s'(u)| = |x'(u) \cdot e| = \sqrt{1 - (x(u) \cdot e)^2} < \sqrt{1 - s(u)^2/4}.
$$

A single swing of unit-circle chord length $s$ rotates by central angle $2\arcsin(s/2)$, so the double-swing angle is $f_k(u) = 4\arcsin(s(u)/2)$. Differentiating cancels the square-root singularity identically:

$$
|f_k'(u)| = \frac{2|s'(u)|}{\sqrt{1 - s(u)^2/4}} < 2.
$$

For a single Type-I round $\Phi_k(u, v) = (u, v + f_k(u))$ (or its inverse $(u, v - f_k(u))$), integrating along the shortest arc between $u_1$ and $u_2$ gives $|f_k(u_1) - f_k(u_2)| \le 2\, d_{\angle}(u_1, u_2)$, whence

$$
d_{\angle}\bigl(v_1 \pm f_k(u_1), \, v_2 \pm f_k(u_2)\bigr) \le d_{\angle}(v_1, v_2) + 2\, d_{\angle}(u_1, u_2) \le 3\, d_{\angle}\bigl((u_1, v_1), (u_2, v_2)\bigr).
$$

The identical bound holds for Type-II rounds $\Psi_k$ and $\Psi_k^{-1}$. Composing $m$ rounds yields constant at most $3^m$ for both $E$ and $E^{-1}$ in $d_{\angle}$, proving (1). For (2), on a circle of radius $R$ any shortest angle $\theta \in [0, \pi]$ has chord length $c(\theta) = 2R\sin(\theta/2)$ satisfying $\frac{2}{\pi} R\theta \le c(\theta) \le R\theta$. Therefore

$$
d_{\text{chord}}(p, q) \le R\, d_{\angle}(p, q) \le R \cdot 3^m\, d_{\angle}\bigl(E(p), E(q)\bigr) \le \frac{\pi}{2}\cdot 3^m\, d_{\text{chord}}\bigl(E(p), E(q)\bigr),
$$

with $R$ canceling identically, and the forward inequality follows symmetrically by applying (1) to $E$. $\blacksquare$

Proposition 5 proves two complementary facts: for any **fixed** depth $m$, Form III admits an explicit uniform inverse-continuity bound valid across the entire interior-anchor family (supplying the exact scale bound of Section 5.3) and guarantees exact recovery within any tolerance $\eta$ whenever the ciphertext error budget $\varepsilon_0$ is at most $\frac{2}{\pi}\cdot 3^{-m}\eta$; at the same time, the upper bound grows exponentially with depth $m$ as $3^m$, leaving open how quickly actual worst-case recovery degrades as chains grow deeper.

To examine local sensitivity analytically in the external real completion $\mathbb{E}^2$, equip the real torus completing $C_1 \times C_2$ with its **flat product tangent metric** (arc-length on each factor circle, reflecting synthetic circle tangents in Euclid, *Elements*, III.16–18) and its induced **Euclidean product area form** (reflecting synthetic shear area invariance in Euclid, *Elements*, I.35).

**Theorem 5 (Local Principal Reciprocal Stretch).** Let $E$ be any finite composition of Form III chord-swing shear rounds (or more generally, any smooth, area-preserving bijection on the flat real torus completing $C_1 \times C_2$ equipped with its flat product tangent metric and product area form; each chord-swing round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$ rigidly along itself and therefore preserves product area). At any point $p \in C_1 \times C_2$ where the differential $dE_p$ is non-isometric, let $v_+, v_-$ denote the two orthogonal **principal stretch directions** of $dE_p$ with respect to the tangent metric. If $dE_p$ stretches infinitesimal segments along $v_+$ in a Thalesian proportion $(o, v) : (o, u)$ strictly greater than congruence ($B(o, u, v)$ and $u \neq v$), then area preservation forces $dE_p$ to contract infinitesimal segments along the orthogonal principal direction $v_-$ in the exact reciprocal proportion $(o, u) : (o, v)$. Consequently, the inverse differential $d(E^{-1})_{E(p)}$ expands infinitesimal ciphertext perturbations along the image direction $dE_p(v_-)$ in the exact same stretching proportion $(o, v) : (o, u)$.

*Proof.* Under the flat product tangent metric, the singular value decomposition of the linear map $dE_p$ maps an infinitesimal tangent disk to an ellipse whose orthogonal semi-axes are aligned with the image principal directions $dE_p(v_+)$ and $dE_p(v_-)$. Because $E$ preserves product area, the product of the two principal stretch ratios equals unity (congruence of area): expanding along $v_+$ by $(o, v) : (o, u)$ forces contraction along $v_-$ by $(o, u) : (o, v)$. Applying $d(E^{-1})_{E(p)} = (dE_p)^{-1}$ reverses the two principal ratios, expanding infinitesimal perturbations along $dE_p(v_-)$ by $(o, v) : (o, u)$. $\blacksquare$

**Why Infinitesimal Stretch Alone Does Not Force Finite-Scale Breakdown.** Theorem 5 is strictly local: large principal derivatives do *not* by themselves prove that worst-case recovery breaks down at a fixed **finite** plaintext tolerance $\eta$ under a fixed ciphertext error budget $\varepsilon_0$. For a concrete analytic test on the flat torus, consider the family of smooth area-preserving shears $E_n(u, v) = (u, v + n^{-1}\sin(n^2 u))$ for positive integers $n$. Their maximum principal shear derivative grows unboundedly like $n$, yet $E_n^{-1}$ moves every point by at most $1/n$; hence two ciphertexts within $\varepsilon_0$ have pre-images within $\varepsilon_0 + 2/n$, so for any fixed $\eta > 0$, choosing $\varepsilon_0 = \eta / 2$ guarantees recovery within $\eta$ for all sufficiently large $n$.

**Quantified Finite-Noise Recovery Guarantee and Depth-Driven Breakdown.** Let $\mathcal{E}$ be a family of bijective chains on the observation locus $C_1 \times C_2$ (using the product chord dissimilarity $d_{\text{chord}}$ of Section 4.3), let $\varepsilon_0$ be an inclusive **ciphertext error budget** on $C_1 \times C_2$, and let $\eta$ be an inclusive **plaintext recovery tolerance**. Worst-case uniform recovery across $\mathcal{E}$ under the inverse decoder $E^{-1}$ is the quantified guarantee:

$$
\forall E \in \mathcal{E},\; \forall m \in C_1 \times C_2,\; \forall \tilde{c} \in C_1 \times C_2, \qquad d_{\text{chord}}\bigl(\tilde{c}, E(m)\bigr) \le \varepsilon_0 \implies d_{\text{chord}}\bigl(E^{-1}(\tilde{c}), m\bigr) \le \eta.
$$

*(Written purely synthetically via Axiom 4, $(\tilde{c}, E(m)) \preceq \varepsilon_0 \implies (E^{-1}(\tilde{c}), m) \preceq \eta$.)* By bijectivity of $E$ (setting $m' = E^{-1}(\tilde{c})$), failure of this guarantee for a given chain $E$ is **logically equivalent** to the existence of a plaintext pair $(m, m')$ satisfying

$$
d_{\text{chord}}\bigl(E(m), E(m')\bigr) \le \varepsilon_0 \quad \text{and} \quad d_{\text{chord}}(m, m') > \eta
$$

(with strict inequality on the plaintext side; if strict recovery tolerance $d_{\text{chord}}(E^{-1}(\tilde{c}), m) < \eta$ is required instead, failure becomes $d_{\text{chord}}(m, m') \ge \eta$). Note that a single poorly chosen shallow chain can violate a bound uniform over an entire family; **depth-driven finite-scale breakdown** for $\mathcal{E}$ at fixed $(\varepsilon_0, \eta)$ requires more strongly that beyond *every* depth threshold $m_0$, there exists a chain $E \in \mathcal{E}$ of depth at least $m_0$ admitting a pair $(m, m')$ with $d_{\text{chord}}(E(m), E(m')) \le \varepsilon_0$ and $d_{\text{chord}}(m, m') > \eta$. Accounting additionally for perturbations in the **anchor parameters** $(k_a, k_b, \dots)$ specifying the active round laws requires bounding how $E^{-1}$ varies jointly with state and anchor perturbations. Proving whether deep Form III or Form IV chains exhibit depth-driven finite-scale breakdown at fixed $(\varepsilon_0, \eta)$—and bounding their anchor-parameter sensitivity—is an open dynamical target (Section 8).

### 7.2 Constructive Discrete-Permutation Regime: Conditional Arbitrary-Depth Reliability

To guarantee exact symbol recovery at arbitrary round depth without tolerance degradation, we combine the same **error-budget** formulation—fixing a nonzero **per-round error budget** $\varepsilon_{\max}$ within a specified **observation locus**—with exact per-round snapping and a discrete-permutation structure constructed entirely inside the six relational axioms. Note that raw Form III rounds on $C_1 \times C_2$ do not in general map a finite subset of points onto itself; rather, the construction below defines a **separate constructive discrete regime** embedded inside the constructible Euclidean loci of Section 4, illustrating how noise-immune digital cryptography arises inside our six-axiom ontology.

Because Section 4.1 defines $D(p; \varepsilon_{\max})$ over $\Pi$, specify the admissible error neighborhood around a state $p$ on a circle $C \subset \Pi$ as $D(p; \varepsilon_{\max}) \cap C$ when perturbations remain constrained to $C$, or $D(p; \varepsilon_{\max}) \cap \Pi$ when observational noise can displace states off $C$ into the ambient plane $\Pi$.

**Construction (Discrete-Permutation Regime on $C$).** Fix a finite collection of distinct posited **canonical representatives** $\Sigma = \{p_1, p_2, \dots, p_N\} \subset C$ (syntactically labeled under Axiom 3, representing a finite symbol alphabet) together with pairwise disjoint open **decoding arcs** $I_1, I_2, \dots, I_N \subset C$ such that $p_i \in I_i$ for each label $i$, subject to three constructive conditions:

1. **Locus-Scoped Decoding Margins:** For every canonical representative $p_i \in \Sigma$, its entire intrinsic error-budget neighborhood on $C$ lies strictly inside its own decoding arc:

   $$
   D(p_i; \varepsilon_{\max}) \cap C \subset I_i.
   $$

   Equivalently, each $p_i$ sits strictly farther than $\varepsilon_{\max}$ (in chord distance along $C$) from both endpoints of $I_i$. *(Ambient-plane noise: if observational perturbations may move states off $C$ into $\Pi$, replace the arcs $I_i \subset C$ by pairwise disjoint open neighborhoods $I_i \subset \Pi$ satisfying $D(p_i; \varepsilon_{\max}) \cap \Pi \subset I_i$.)*

2. **Active Contraction (Exact Snapping):** Declare a **contractive Axiom 6 snapping rule** $\kappa$ on $\bigcup_i I_i$ mapping every point $q \in I_i$ to its canonical representative $\kappa(q) = p_i$. (Passive labeling without snapping is insufficient: if the next round reacts to exact sub-threshold drift inside $I_i$, perturbations can accumulate across rounds and leak positional information.)

3. **Canonical Round Permutations:** Each noiseless Axiom 6 round law $R$ in the chain (and its inverse $R^{-1}$) restricts to a **bijection (permutation)** on the finite canonical set $\Sigma$: $R(\Sigma) = \Sigma$. (Snapping alone restores a symbol within its margin; permuting $\Sigma$ ensures no two distinct intended symbols ever merge into the same representative, preserving exact reversibility.)

**Proposition 6 (Conditional Arbitrary-Depth Reliable Discrete Recovery).** Consider any finite chain of Axiom 6 round laws $E = R_m \circ \dots \circ R_1$ satisfying conditions (1)–(3) above, conditional on each round's observed noisy output $\tilde{q}_j$ staying within the per-round error budget $\varepsilon_{\max}$ inside the designated observation locus around the noiseless image $R_j(q_{j-1})$, followed immediately by exact active contraction $q_j = \kappa(\tilde{q}_j)$. Then:

1. For every initial canonical plaintext $q_0 = p \in \Sigma$ and every round step $j$, the contracted state $q_j$ equals the exact noiseless round image $(R_j \circ \dots \circ R_1)(p) \in \Sigma$ identically.

2. Executing the inverse chain $R_m^{-1}, \dots, R_1^{-1}$ in reverse order under the same per-round error budget $\varepsilon_{\max}$ and post-round snapping $\kappa$ recovers the original plaintext $p \in \Sigma$ identically, regardless of chain depth $m$.

*Proof.* We proceed by finite induction on the round step $j$. For $j = 0$, $q_0 = p \in \Sigma$ holds by initialization. Suppose after step $j - 1$ that $q_{j-1}$ equals the exact noiseless canonical representative $s_{j-1} = (R_{j-1} \circ \dots \circ R_1)(p) \in \Sigma$. By condition (3), the noiseless image $s_j = R_j(s_{j-1})$ belongs to $\Sigma$, say $s_j = p_i$. By the per-round error budget in the designated observation locus, the noisy output $\tilde{q}_j$ belongs to $D(p_i; \varepsilon_{\max}) \cap C$ (or $\cap \Pi$ for ambient-plane noise). By condition (1), $\tilde{q}_j \in I_i$. By condition (2), active contraction yields $q_j = \kappa(\tilde{q}_j) = p_i = s_j$, completing the induction for (1). Because each $R_j^{-1}$ also permutes $\Sigma$ by condition (3), the identical induction applied to $R_m^{-1}, \dots, R_1^{-1}$ starting from $q_m = E(p) \in \Sigma$ recovers $p$ identically at every depth, establishing (2). $\blacksquare$

Note that Proposition 6 requires only pairwise disjoint open decoding arcs satisfying condition (1), even if two adjacent open arcs share an endpoint and leave no positive-width gap between them. If one further models $\kappa$ in the external real completion $\mathbb{E}^2$ as extending to a continuous map across the entire real circle $C$, one separately imposes **positive-width buffer arcs** separating the closures of adjacent decoding arcs $I_a, I_b$; any continuous real-interval transition across such a buffer arc must then pass through intermediate points between $p_a$ and $p_b$, whereas under the conditions of Proposition 6 no valid state ever leaves $\bigcup_i I_i$ or enters a buffer arc. Together, conditions (1)–(3) and Proposition 6 show constructively how discrete symbol alphabets, bijective round permutations, and noise-immune operations arise as a conditional regime inside the six relational axioms.

## 8. Relation to Existing Literature and Open Questions

The framework developed here connects concepts from four distinct traditions:

* **Synthetic Geometry:** Defining Euclidean space from comparative dissimilarity and equidistance follows Euclid's *Elements* (Books I, III, V, and VI), Mario Pieri's point-and-sphere geometry (Pieri, 1908), Alfred Tarski's number-free axiomatization of elementary geometry (Tarski, 1959; Tarski and Givant, 1999), and constructive Tarski geometry (Beeson, 2015). Rather than adjoining second-order Dedekind continuity, our construction generates a countable Archimedean constructible plane by iterating explicit compass-and-straightedge intersection operations from a finite seed frame.

* **Relational Physics:** Deriving relational duration and step comparison from coupled state variations without a background clock follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian Barbour (1999), and Carlo Rovelli's theory of partial observables (Rovelli, 2002).

* **Symmetric and Abstract Cryptography:** Preventing chain collapse through incompatible operations reflects Claude Shannon's product ciphers (Shannon, 1949), Horst Feistel's cross-coupled networks (Feistel, 1973), Michael Luby and Charles Rackoff's round bounds (Luby and Rackoff, 1988), and Xuejia Lai and James Massey's incompatible-group principle (Lai and Massey, 1991). Replacing abstract algebraic converters or circuit primitives with pre-geometric and synthetic compass-and-straightedge constructions parallels Ueli Maurer and Renato Renner's *Abstract Cryptography* (Maurer and Renner, 2011).

* **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely synthetic, compass-only relative of area-preserving chaotic maps such as Smale's horseshoe (Smale, 1967), the Hénon map (Hénon, 1976), and discretized Baker-map ciphers (Fridrich, 1998), while Section 7 connects to the precision-sensitivity trade-offs documented by Álvarez and Li (2006).

### Open Questions

1. **Regime 2 Bounded-Work Lower Bounds for Reusable Geometric Ciphers (Forms III and IV):** While Regime 1 (unconditional ciphertext-only single-use unrecoverability) is proved in Proposition 1 and Theorem 2, proving a non-trivial Regime 2 lower bound under Definition 3(2)—establishing both eventual learnability and a worst-case or uniform witness-horizon lower bound—for *any* reusable finite-chain construction remains open. Specifically: (a) for Form III, whether four rounds (or any higher finite round count) resist all short-witness sound procedures against higher-order geometric differential or algebraic-representation attacks; and (b) for Form IV, whether a finite number of adaptive modulated cycles resists all public nonce-separating coordinate changes and achieves a Regime 2 lower bound for cross-message unlinkability $(\mathcal{F}_{\text{mod}}, \mathcal{I}_{\text{unlink}}, \Pi_{\text{eq}})$.

2. **Depth-Driven Finite-Scale Breakdown and Parameter Sensitivity in Chord-Swing Chains:** Proposition 5 proves a uniform fixed-depth Lipschitz bound of $\frac{\pi}{2}\cdot 3^m$ for Form III, Theorem 5 proves local principal reciprocal stretch, and Section 7.1 demonstrates via high-frequency shears that large infinitesimal derivatives alone do not force finite-scale breakdown. Determining rigorous conditions on anchor sequences $(k_a, k_b, \dots)$ under which deep Form III or Form IV chains exhibit depth-driven finite-scale breakdown at fixed $(\varepsilon_0, \eta)$ (pairs with $d_{\text{chord}}(E(m), E(m')) \le \varepsilon_0$ and $d_{\text{chord}}(m, m') > \eta$ beyond every depth threshold $m_0$), together with quantifying sensitivity to perturbations in the anchor parameters themselves, remains an open dynamical question.

3. **A Synthetic One-Wayness Conjecture:** Postulates E and B define computational effort purely through the geometric step representation on $R_\tau$ for elementary compass-and-straightedge operations. Formulating and classifying a geometric analog of one-way functions—asking whether there exists an invertible synthetic chain whose forward witness length grows linearly with round depth while every sound inverse or relation-certifying procedure requires witness length growing by iterated homothety—offers a coordinate-free reframing of foundational complexity theory.

4. **Non-Euclidean Relational Ciphers:** Our derivation imposed Euclid's parallel rule to obtain flat space and Thalesian proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic exponential divergence of geodesics *for free*, raising the question of whether hyperbolic comparative dissimilarity simplifies geometric mixing even further.

## 9. Conclusion

Expressing secrecy and comparing computational work purely through relations among constructed objects requires neither numbers, coordinates, probability measures, external clocks, nor an uncreated continuum of points as observer primitives. Tracing how cryptographic architecture evolves constructively from six minimal relational axioms clarifies the exact role of each added layer and draws a sharp boundary between proved results and open problems:

1. **Pre-geometric single-use secrecy (proved):** Creation, binary distinguishability, discrete variation, and privately shared Axiom 6 laws (Postulate E) already suffice for reversible, unconditional ciphertext-only unrecoverability (*Form 0*, Proposition 1) in four rows—even under Axiom 1, without geometry, clocks, or effort bounds—while immediately exposing the predicate-dependent boundary of law reuse.

2. **Constructible space and geometric step representation:** Iterating explicit finite-output compass-and-straightedge operations from a finite seed frame yields a countable, Archimedean constructible Euclidean plane without uncreated points (with proved order–transport compatibility, Proposition 3). Coupling an Axiom 5 oscillator via Axiom 6 to a witness ray then supplies a geometric representation of step count tied to point-handle transcripts and concrete evaluation schedules (Postulate B), supporting a clean separation between unconditional unrecoverability and bounded-work secrecy for eventually learnable predicates (Definition 3).

3. **Geometric collapse, reversible synthetic ciphers, and open lower bounds:** Theorem 1 characterizes depth-independent constant-witness collapse for isometric, similitude, and affine chains alongside logarithmic-query bisection for monotonic chains. Escaping these classes yields the reversible *Dual-Circle Chord-Swing Cipher* (Theorem 3)—for which one and two rounds preserve shared-coordinate distance and three rounds obey a falsifiable chosen-inverse structural identity (Proposition 4)—and the reversible three-circle *Difference-Controlled Modulation* cipher whose first-round anchor depends injectively on both the private parameter and a public nonce (Theorem 4). Proving non-trivial Regime 2 lower bounds for these reusable families, including four-round sufficiency in Form III and cross-message unlinkability in Form IV, remains open.

4. **Uniform fixed-depth regularity, quantified finite-noise recovery, and conditional discretization:** Proposition 5 proves a uniform fixed-depth Lipschitz bound of $\frac{\pi}{2}\cdot 3^m$ across all interior Form III anchors, while Theorem 5 proves local principal reciprocal stretch and Section 7.1 states the quantified finite-noise recovery guarantee and its open depth-driven breakdown criterion. Conversely, Proposition 6 proves conditionally by induction that a constructive discrete-permutation regime inside the six axioms—combining locus-scoped decoding margins, canonical round permutations, and exact active contraction under a per-round error budget—guarantees exact symbol recovery at arbitrary depth, showing how noise-immune discrete cryptography emerges within the relational foundation.

## References

* Álvarez, G., & Li, S. (2006). Some basic cryptographic requirements for chaos-based cryptosystems. *International Journal of Bifurcation and Chaos*, 16(8), 2129–2151.
* Barbour, J. (1999). *The End of Time: The Next Revolution in Physics*. Oxford University Press.
* Beeson, M. (2015). A constructive version of Tarski's geometry. *Annals of Pure and Applied Logic*, 166(11), 1199–1273. (arXiv:1407.4399)
* Euclid. (c. 300 BCE). *Elements*, Books I, III, V, and VI. (Trans. T. L. Heath, Dover Publications, 1956.)
* Feistel, H. (1973). Cryptography and computer privacy. *Scientific American*, 228(5), 15–23.
* Fridrich, J. (1998). Symmetric ciphers based on two-dimensional chaotic maps. *International Journal of Bifurcation and Chaos*, 8(6), 1259–1284.
* Hénon, M. (1976). A two-dimensional mapping with a strange attractor. *Communications in Mathematical Physics*, 50(1), 69–77.
* Lai, X., & Massey, J. L. (1991). Markov ciphers and differential cryptanalysis. In *Advances in Cryptology — EUROCRYPT '91* (LNCS 547, pp. 17–38). Springer.
* Luby, M., & Rackoff, C. (1988). How to construct pseudorandom permutations from pseudorandom functions. *SIAM Journal on Computing*, 17(2), 373–386.
* Mach, E. (1883). *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (*The Science of Mechanics*). Brockhaus.
* Maurer, U., & Renner, R. (2011). Abstract cryptography. In *Innovations in Computer Science (ICS 2011)* (pp. 1–21). Tsinghua University Press.
* Page, D. N., & Wootters, W. K. (1983). Evolution without evolution: Dynamics described by stationary observables. *Physical Review D*, 27(12), 2885–2892.
* Pieri, M. (1908). La geometria elementare istituita sulle nozioni di 'punto' e 'sfera'. *Memorie di Matematica e di Fisica della Società Italiana delle Scienze*, Series 3, 15, 345–450.
* Rovelli, C. (2002). Partial observables. *Physical Review D*, 65(12), 124013.
* Shannon, C. E. (1949). Communication theory of secrecy systems. *Bell System Technical Journal*, 28(4), 656–715.
* Smale, S. (1967). Differentiable dynamical systems. *Bulletin of the American Mathematical Society*, 73(6), 747–817.
* Tarski, A. (1959). What is elementary geometry? In L. Henkin, P. Suppes, & A. Tarski (Eds.), *The Axiomatic Method* (pp. 16–29). North-Holland.
* Tarski, A., & Givant, S. (1999). Tarski's system of geometry. *Bulletin of Symbolic Logic*, 5(2), 175–214.