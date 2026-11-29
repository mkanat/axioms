# Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers

## Abstract

Standard cryptographic theory presupposes a rich mathematical substrate: integers, finite algebraic groups, numerical bit representations, Turing machines, and an external, step-counted parameter of time. This paper traces how the essential architecture of cryptography can instead evolve step by step from a minimal, pre-geometric, observer-based ontology containing no assumed numbers, coordinates, background spacetime, or uncreated continuum of points. Starting from six relational axioms—an immaterial observer capable of creation, binary distinguishability, comparative dissimilarity, variation of differences, and coupled variation—we distinguish constructive derivation from logical entailment and account transparently for every added ingredient across two probability-free, possibilistic regimes of secrecy. First, we prove that creation, distinguishability, discrete variation, and privately shared Axiom 6 coupling laws (Postulate E) already suffice for reversible, single-use possibilistic unrecoverability (*Form 0*) via two bijective coupling laws on two creations—even in the pre-geometric setting of Axiom 1, without geometry, clocks, or effort bounds—and pinpoint the exact equality relation exposed when a single law is reused. Next, combining Axiom 4 comparative dissimilarity and Axiom 5 no-skipping variation with constructive two-dimensional Euclidean closure yields the constructible Euclidean plane without postulating an uncreated continuum (with primitive dissimilarity proved compatible with segment transport), while Axiom 5 variation driving a two-state oscillator coupled via Axiom 6 to a witness ray yields number-free relational duration and explicit step-cost accounting (Postulate B) for evaluating chains of Axiom 6 laws. Within this geometric setting, we give a formal, quantifier-explicit definition of bounded-work possibilistic secrecy, formalize the *Hiding-the-Difference Principle* and chosen-query structural invariants, and prove the *Collapse Theorem* for isometric, proportional, affine, and strictly monotonic chains (distinguishing constant-witness affine collapse from logarithmic-query monotonic bisection). We then construct four purely compass-and-straightedge primitives—parallelogram displacement, iterated half-space folding, the reversible *Dual-Circle Chord-Swing Cipher* (whose lifted elementary rounds exit the collapsible classes, whose exact compass reversal is proved, and for which one and two rounds preserve a shared-coordinate distance while three rounds obey a falsifiable chosen-inverse structural identity), and a fully specified reversible three-circle *Difference-Controlled Modulation* cipher supporting non-separable public-nonce coupling. Crucially, while the framework establishes unconditional single-use unrecoverability, exact synthetic reversibility, and explicit short-chain vulnerabilities, proving non-trivial bounded-work lower bounds for any reusable finite-chain construction—including whether four or more rounds of Form III suffice or whether Form IV achieves cross-message unlinkability—remains open. Finally, we prove local principal reciprocal stretch for area-preserving geometric shear chains, formulate the open finite-scale breakdown criterion under observational noise, and prove by induction that a constructive discrete-permutation regime inside the six axioms—using locus-scoped decoding margins and active contraction—achieves exact symbol recovery at arbitrary depth.

## 1. Introduction

Modern cryptography is ordinarily built atop discrete mathematics. Claude Shannon's information-theoretic framework presupposes probability distributions over finite alphabets; computational cryptography presupposes Turing machines or Boolean circuits, integer complexity classes, and algebraic structures such as modular rings and elliptic curves. In all of these treatments, space, time, and number are taken as unexamined primitives.

A parallel tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach to Julian Barbour, Carlo Rovelli, and the Page–Wootters mechanism—takes the opposite stance: neither absolute space nor absolute time is fundamental. Geometry and duration emerge instead from internal relations among distinguishable states.

This paper bridges these two programs by tracing how cryptography evolves from six minimal axioms describing a non-spatiotemporal observer who can posit distinct entities, compare how different pairs of entities are from one another, vary the difference between creations, and declare how one variation couples to another. Crucially, **we do not assume that numbers exist as primitive data**, nor do we assume an uncreated continuum of points existing in advance of the observer's constructions.

At the outset, we distinguish two senses of *deriving* cryptography from these axioms:

* **Logical entailment:** Must every world satisfying the six axioms contain a secret? The answer is no, as demonstrated immediately by an all-public world in which every observer perceives every creation and every declared Axiom 6 law.

* **Constructive derivation:** Can observers operating strictly with these primitives—supplemented by explicitly identified privacy, geometric closure, and sequential-evaluation assumptions—construct reversible encodings whose public outputs leave hidden messages either unconditionally unrecoverable or subject to a well-defined relational effort measure?

Our goal is to trace this constructive evolution with transparent accounting of every added ingredient and every boundary between proved results and open problems, ordered so that each new layer arrives precisely where the preceding layer reaches a concrete limit:

1. **Minimal Non-Geometric Secrecy (Section 3):** Prove immediately that creation, binary distinguishability, discrete variation, and privately shared Axiom 6 laws (Postulate E) suffice to construct reversible single-use possibilistic masking (*Form 0*)—even in the pre-geometric setting of Axiom 1, without geometry, clocks, or effort bounds—and identify the exact relation exposed when the same Axiom 6 law masks two messages.

2. **Constructive Synthetic Space Without Numbers (Section 4):** Reconstruct the constructible Euclidean plane and proportions from comparative dissimilarity and Axiom 5 no-skipping variation, proving that primitive dissimilarity agrees with segment transport and identifying the exact constructive Euclidean closure rules needed to move beyond degenerate discrete spaces without postulating uncreated points.

3. **Relational Time, Bounded-Work Secrecy, and Geometric Collapse (Section 5):** Drive a coupled oscillator and witness ray directly from Axiom 5 variation and Axiom 6 coupling with explicit elementary tick costs, add bounded sequential evaluation (Postulate B) to define bounded-work possibilistic secrecy formally (keeping open whether any reusable family achieves a non-trivial lower bound), and establish the *Hiding-the-Difference Principle*, chosen-query structural invariants, and the *Collapse Theorem*.

4. **Minimal Geometric Constructions and Reliable Discretization (Sections 6–7):** Derive four purely synthetic constructions—culminating in the reversible *Dual-Circle Chord-Swing Cipher* (with exact short-chain analyses at one, two, and three rounds) and a complete reversible three-circle *Difference-Controlled Modulation* cipher—then separate local area-preserving stretch from finite-scale precision breakdown and prove that a constructive discrete-permutation regime inside the six axioms recovers symbols reliably at arbitrary depth.

## 2. The Six Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our ontology begins with six axioms:

* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no background space, energy, mass, or metric time. *(This denies an external spatial arena and external clock parameter, while leaving intact $\mathcal{O}$'s primitive capacity to act—positing entities, varying differences, and declaring relational laws.)*

* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a nonempty domain of creations $\mathcal{P}$ permitting at least two distinct entities. No uncreated entities are assumed to exist in advance of $\mathcal{O}$'s constructions.

* **Axiom 3 (Distinguishability):** For any two creations $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether they are identical ($a = b$) or distinct ($a \neq b$).

* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether the difference between $a$ and $b$ is strictly less than the difference between $c$ and $d$, written $(a, b) \prec (c, d)$.

* **Axiom 5 (Variation):** $\mathcal{O}$ can change the difference between two creations. In the purely discrete setting of Axiom 3, $\mathcal{O}$ can alter whether two creations coincide or differ; once Axiom 4 is invoked, $\mathcal{O}$ can vary a difference continuously without skipping intermediate differences—meaning that varying $(a, b)$ from $(a, b) \prec (c, d)$ to $(c, d) \prec (a, b)$ passes through an intermediate state satisfying $ab \equiv cd$, at which $\mathcal{O}$ may halt and posit a creation under Axiom 2.

* **Axiom 6 (Coupled Variation):** $\mathcal{O}$ can declare relational laws specifying how one variation of a difference varies in conjunction with another variation of a difference.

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

From (1)–(4) it follows immediately that $\equiv$ is an equivalence relation on pairs, that $ab \equiv cc$ implies $a = b$ (identity of congruence), and that congruent pairs are freely substitutable inside $\prec$: if $ab \equiv a'b'$, $cd \equiv c'd'$, and $(a, b) \prec (c, d)$, then $(a', b') \prec (c', d')$. No numbers have been introduced. A pair $(a, b)$ does not have a "length" in $\mathbb{R}$; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs.

## 3. Minimal Non-Geometric Secrecy: Epistemic Partitioning and Form 0

Before invoking comparative dissimilarity, space, or clocks, we determine the smallest possible constructive route to secrecy and identify the exact assumption that makes secrecy possible.

Throughout this paper, terms such as *message* (plaintext) and *ciphertext* import no external strings, numbers, or semantic content outside the six axioms. A message is strictly a creation $m \in \mathcal{P}$ (or a configuration of creations posited under Axiom 2), and everything an observer can perceive about creations consists exclusively of their Axiom 3 identity or distinctness, their Axiom 4 comparative dissimilarities (once invoked in Sections 4–7), and any Axiom 5–6 variations and couplings visible among observed configurations. Encryption is an Axiom 6 law coupling variations of a plaintext creation's differences to variations of an observable ciphertext creation's differences.

### 3.1 Constructive Derivation, the All-Public Counterexample, and Postulate E

A single observer holding Axioms 1–6 possesses ontology, variation, and coupled laws, but cannot hide a declared law from itself. Likewise, a world with multiple observers in which every observer perceives every creation and every declared Axiom 6 law satisfies all six axioms yet contains no secrecy. Secrecy is therefore not *logically entailed* by Axioms 1–6; it requires an explicit epistemic boundary specifying that one group of observers knows which Axiom 6 law (or chain of Axiom 6 laws) is in force while an outsider does not.

* **Postulate E (Epistemic Horizon — Private Axiom 6 Laws):** There exist at least two observers—an authorized group (e.g., $\mathcal{O}_A, \mathcal{O}_B$) and an adversary $\mathcal{O}_E$—operating over a public message locus $\mathcal{M} \subset \mathcal{P}$ and a public family $\mathcal{F}$ of admissible Axiom 6 laws (or composed chains of Axiom 6 laws) $T : \mathcal{M} \to \mathcal{C}$. **The sole shared cryptographic secret is which Axiom 6 law (or chain of Axiom 6 laws)** $T \in \mathcal{F}$ **the authorized observers have declared and put into force:** $\mathcal{O}_A$ and $\mathcal{O}_B$ know the active law $T$, while $\mathcal{O}_E$ does not. Prior to observing any public outputs, $\mathcal{O}_E$ regards every message–law pairing $(m, T) \in \mathcal{M} \times \mathcal{F}$ as possible (ruling out hidden prior constraints linking the message to the chosen law in advance). Following Kerckhoffs's principle, the public *family* $\mathcal{F}$ of candidate laws is known to $\mathcal{O}_E$, while the active instantiation $T \in \mathcal{F}$ is withheld.

No separate ontological category of "secret key objects" is added to the six axioms. In later geometric constructions (Section 6), a law $T \in \mathcal{F}$ is conveniently indexed by geometric handles—such as a displacement point $k$ or interior anchor points $(k_a, k_b, \dots)$—constructed inside the public geometric arena; those handles serve strictly as geometric parameters specifying *which* Axiom 6 law or chain of laws is active.

When $\mathcal{O}_E$ interacts with an active law $T \in \mathcal{F}$ across multiple inputs, we distinguish three grades of adversarial access: **known-pair access**, in which $\mathcal{O}_E$ passively observes matched pairs $(m_i, T(m_i))$; **chosen-query access**, in which $\mathcal{O}_E$ may adaptively submit plaintext points of its own construction and observe their images; and, for invertible families, **chosen-inverse access**, in which $\mathcal{O}_E$ may additionally query $T^{-1}$ on constructed ciphertext points.

### 3.2 Form 0: Two-Creation Difference Mask

The smallest constructive secrecy result uses only Axioms 2, 3, 5 (discrete variation), and 6 together with Postulate E. Axiom 1 does not enter the proof—the same construction works equally well for an observer who occupies space—but it specifies the austere, pre-geometric setting in which the result still holds. Neither Axiom 4, nor Euclidean space, nor relational duration, nor any computational bound is used.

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

**Proposition 1 (Single-Use Possibilistic Masking Without Geometry).** Under Axioms 2, 3, 5, and 6 together with Postulate E (and hence in particular in the pre-geometric setting of Axiom 1):

1. *Exact reversibility for the insider:* Knowing the active Axiom 6 law $T \in \mathcal{F}_0$, applying $T$ twice recovers the message identically: $T(T(m)) = m$ for all $m \in \{a, b\}$ and $T \in \mathcal{F}_0$.

2. *Unconditional single-use possibilistic unrecoverability:* Given a single public output $c \in \{a, b\}$, every candidate message $m' \in \{a, b\}$ admits a unique compatible Axiom 6 law $T' \in \mathcal{F}_0$ such that $T'(m') = c$.

*Proof.* (1) $T_{\text{id}}$ fixes both creations, so $T_{\text{id}}(T_{\text{id}}(m)) = m$; $T_{\text{sw}}$ exchanges $a$ and $b$, so applying $T_{\text{sw}}$ twice restores $m$. (2) By Postulate E, before observing $c$, $\mathcal{O}_E$ regards all four $(m', T')$ rows of the table as possible. If $c = a$, both $(a, T_{\text{id}})$ and $(b, T_{\text{sw}})$ remain compatible; if $c = b$, both $(a, T_{\text{sw}})$ and $(b, T_{\text{id}})$ remain compatible. Thus, even if $\mathcal{O}_E$ inspects the entire table instantaneously with unlimited effort, $c$ alone rules out neither message. $\blacksquare$

Form 0 isolates the exact role of Postulate E. Both creations $a$ and $b$ and both candidate laws in $\mathcal{F}_0$ are public; the difference in what the authorized receiver and the outsider can infer comes entirely from whether the observer knows which Axiom 6 law is in force. It also shows directly how a two-symbol alphabet arises from distinguishable creations without assuming numerical bits.

At the same time, Form 0 immediately exposes the **law-reuse barrier**. If $\mathcal{O}_A$ reuses the same active Axiom 6 law $T \in \mathcal{F}_0$ to mask two messages $m_1, m_2$, then $c_1 = c_2 \iff m_1 = m_2$. For example, observing outputs $c_1 = a$ and $c_2 = b$ leaves both message sequences $(a, b)$ and $(b, a)$ possible (and both $T_{\text{id}}$ and $T_{\text{sw}}$ possible)—so neither message nor active law is uniquely determined—yet $\mathcal{O}_E$ learns with certainty that $m_1 \neq m_2$. Maintaining unconditional unrecoverability across multiple messages requires an unconstrained supply of independent private choices (for instance, an independent selection from $\mathcal{F}_0$ per message, even if packaged formally as a single indexed tuple over a fixed message horizon). Moving beyond single-use masking to rich message spaces and fixed chains of Axiom 6 laws reused across messages motivates introducing comparative dissimilarity (Section 4) and bounded sequential evaluation (Section 5).

## 4. Constructive Synthetic Space Without Numbers

To obtain Euclidean geometry and proportions without assuming numbers, coordinates, or an uncreated continuum of points, we reconstruct the primitives of synthetic geometry from Axiom 4 ($\prec$) and Axiom 5 (no-skipping variation). We separate strictly what follows from Axioms 2–5 and Section 2.1 from the explicit constructive Euclidean closure rules adjoined to guarantee that compass-and-straightedge creations can be posited on demand.

### 4.1 Dissimilarity Balls and Spheres

Given a center creation $a \in \mathcal{P}$ and a boundary creation $b \in \mathcal{P}$, define the **closed dissimilarity ball** $D(a; b)$ and **dissimilarity sphere (circle)** $S(a; b)$ purely via Axiom 4 (ranging over creations posited or constructible by $\mathcal{O}$):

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

In Tarski's axiomatization of Euclidean geometry, lines, planes, angles, and congruence rest on just two primitives: congruence ($ab \equiv cd$) and **betweenness** ($B(a, b, c)$, read "$b$ lies on the closed segment joining $a$ and $c$"). Betweenness need not be added as an independent primitive—it is definable directly from Axiom 4 via ball tangency.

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

### 4.3 Constructive Euclidean Closure

The coherence conditions of Section 2.1 do not by themselves force $\mathcal{P}$ to be geometric. Consider the **equidifferent (discrete-metric) counterexample**: take any domain $\mathcal{P}$ with at least three distinct creations, declare $(x, x) \prec (y, z)$ whenever $y \neq z$, and declare all pairs of distinct creations equidifferent ($xy \equiv zw$ for all $x \neq y$ and $z \neq w$). Every condition of Section 2.1 is satisfied. Yet for any three distinct creations $a, b, c$, we have $D(a; b) = \mathcal{P}$ and $D(c; b) = \mathcal{P}$, so $D(a; b) \cap D(c; b) = \mathcal{P} \neq \{b\}$. No point lies strictly between any two distinct points, and no midpoints exist.

Rich geometric constructions therefore require explicit structural closure rules on $(\mathcal{P}, \prec)$. From congruence ($\equiv$) and betweenness ($B$), we first define the standard Euclidean loci:

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.

* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ (when unique) is the **midpoint** $\mu(a, b)$ (with the convention $\mu(a, a) = a$). A line $L'$ is **perpendicular** to $L(a, b)$ at $\mu(a, b)$ if every point of $L'$ belongs to $H(a, b)$.

* **Planes and Parallelism:** Given three non-collinear points $a, b, c$, the plane $\Pi(a, b, c)$ is generated by all lines meeting two sides of $\triangle abc$. Two coplanar lines are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

To keep our ontology faithful to Axiom 2, we do not adjoin second-order Dedekind continuity, which would quantify over arbitrary infinite cuts and posit uncountably many creations never constructed by $\mathcal{O}$. Instead, we separate what is already derived from Axioms 2–5 from the **constructive Euclidean closure rules** (read operationally as *potential creation*: whenever the inputs are posited, Axioms 2 and 5 permit $\mathcal{O}$ to construct and posit the resulting creation on demand):

1. **Already derived from Axioms 2–4 and Section 2.1 (with Definition 1):** Reflexivity ($ab \equiv ba$), transitivity of congruence, identity of congruence ($ab \equiv cc \implies a = b$), and identity of betweenness ($B(a, b, a) \implies a = b$, Proposition 2(3)).

2. **Explicitly adjoined constructive Euclidean plane rules ($\Pi = \mathcal{P}$):**

   * *Segment construction:* Given posited creations $a, b, c, d$, $\mathcal{O}$ can posit $x$ with $B(a, b, x)$ and $bx \equiv cd$ (operationally realized by varying a creation outward from $b$ along the line $L(a, b)$ via Axiom 5 until its difference from $b$ equals $cd$, then halting and positing $x$).

   * *Five-segment congruence:* If $a \neq b$, $B(a, b, c)$, $B(a', b', c')$, $ab \equiv a'b'$, $bc \equiv b'c'$, $ad \equiv a'd'$, and $bd \equiv b'd'$, then $cd \equiv c'd'$.

   * *Inner Pasch rule:* If $B(a, p, c)$ and $B(b, q, c)$, $\mathcal{O}$ can posit $x$ with $B(p, x, b)$ and $B(q, x, a)$.

   * *Two-dimensionality ($d = 2$):* $\mathcal{O}$ can posit three non-collinear points, and any three points equidistant from two distinct points $a \neq b$ are collinear (fixing the constructive arena as a single plane $\Pi$).

   * *Euclid's parallel rule:* Given a line $L$ and a point $p \notin L$, there is at most one line through $p$ parallel to $L$.

   * *Line–circle and circle–circle intersection closure (driven by Axiom 5):* Whenever a segment $\overline{pq}$ (or a circle $C_1$) contains one point strictly inside a dissimilarity ball $D(o; s)$ and one point strictly outside $D(o; s)$, Axiom 5's no-skipping variation along the line or circle passes through a boundary state on $S(o; s)$ where $\mathcal{O}$ halts and posits the intersection creation under Axiom 2.

By the representation theorem for Euclidean planes (Tarski's elementary Euclidean geometry with circle-intersection closure), the observer's constructible domain $(\mathcal{P}, B, \equiv)$ forms a **Euclidean constructible plane** (algebraically, a plane over a Euclidean ordered field closed under square roots—containing precisely the points reachable by finite compass-and-straightedge sequences from the initial reference creations). Every construction in Sections 5–7 uses strictly finitely posited points inside this constructible plane.

Because Euclidean representation theorems govern $(B, \equiv)$ while our observer starts with a primitive comparison $\prec$ on *all* pairs, we verify directly that $\prec$ agrees identically with synthetic segment transport.

**Proposition 3 (Order–Transport Compatibility).** Under Axioms 2–5, Section 2.1, Definition 1, and the constructive Euclidean plane rules above, let $a, b, c, d \in \mathcal{P}$ with $c \neq d$, and let $b'$ be the unique point on ray $\overrightarrow{cd}$ satisfying $cb' \equiv ab$. Then

$$
(a, b) \prec (c, d) \iff \bigl(B(c, b', d) \land b' \neq d\bigr).
$$

(When $c = d$, Minimal Self-Difference gives $\neg((a, b) \prec (c, c))$ immediately.)

*Proof.* Because $b' \in \overrightarrow{cd}$, either $B(c, b', d)$ or $B(c, d, b')$.

* If $B(c, b', d)$ and $b' \neq d$, then Proposition 2(4) yields $(c, b') \prec (c, d)$. Since $ab \equiv cb'$, substitution of congruent pairs inside $\prec$ (Section 2.1) yields $(a, b) \prec (c, d)$.

* If $b' = d$, then $ab \equiv cd$, so $\neg((a, b) \prec (c, d))$.

* If $B(c, d, b')$ and $b' \neq d$, then Proposition 2(4) yields $(c, d) \prec (c, b')$, whence $(c, d) \prec (a, b)$ by congruence substitution and therefore $\neg((a, b) \prec (c, d))$ by asymmetry.

Hence $(a, b) \prec (c, d)$ holds if and only if $B(c, b', d) \land b' \neq d$. $\blacksquare$

By Proposition 3, the constructible Euclidean plane embeds isometrically into the standard real plane $\mathbb{R}^2$ in a way that automatically represents $\prec$ as standard Euclidean distance comparison. **Crucially, that real embedding is strictly an external analytical lens** (used when verifying covering-plane lifts in Section 6.3 or local tangent linearizations in Section 7.1): the observer's own ontology contains no numbers, no coordinates, and no uncreated points.

**Product Dissimilarity on Multi-Creation States.** When a state consists of an ordered tuple of points on component loci—such as $(x, y) \in C_1 \times C_2$ in Section 6.3—the observer compares state differences purely via Axiom 4 using the **maximum component dissimilarity**: given $(x_1, y_1)$ and $(x_2, y_2)$, define their product dissimilarity to be the larger (under $\preceq$) of $(x_1, x_2)$ and $(y_1, y_2)$. A closed product dissimilarity neighborhood of radius segment $\varepsilon$ around $(x', y')$ is therefore exactly $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$, matching the error neighborhoods used in Section 7.1.

### 4.4 Proportions and Scaling Without Arithmetic

Constructive Euclidean geometry supports two number-free notions of proportion:

1. **Eudoxean Comparison (Euclid, Book V):** Given a segment $\overline{ab}$ and a ray starting at $o$, $\mathcal{O}$ constructs finitely iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing the relative order of two such concatenated chains along a common ray compares the ratios of differences without invoking numerical division.

2. **Thalesian Proportion and Homothety (Euclid, Book VI):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written

   $$
   (o, a) : (o, b) :: (o, c) : (o, d),
   $$

   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x \notin L(o, u)$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$ (if $x \in L(o, u) \setminus \{o\}$, one first scales an auxiliary point $w \notin L(o, u)$ to $w'$ using $(u, v)$, and then scales $x$ using $(w, w')$; the center $o$ itself remains fixed).

## 5. Relational Time, Bounded Evaluation, and Geometric Security

Axioms 1–5 and constructive Euclidean closure yield synthetic space and the capacity to vary differences. We now couple Axiom 5 variation via Axiom 6 to an oscillator and witness ray to construct relational duration, introduce Postulate B to formulate a testable bounded-work secrecy definition when a fixed Axiom 6 law (or finite chain of laws) is reused across messages, and establish the core geometric security and collapse criteria.

### 5.1 The Elementary Oscillator and the Witness Ray

Designate a distinguished creation $\omega$ (the *clock*) constrained to occupy two distinguishable reference states $\alpha \neq \beta$ (for example, alternating between antipodal points on a reference circle $S(o_{\text{clk}}; r_{\text{clk}})$). By **Axiom 5**, $\mathcal{O}$ actively varies $\omega$ between $\alpha$ and $\beta$; by **Axiom 6**, any dynamical evolution of a working configuration $X \subset \mathcal{P}$ is declared as a law coupling variations of $X$ to transitions of $\omega$.

A pure two-state oscillator ($\alpha \leftrightarrow \beta$) supplies relative rhythm through successive Axiom 5 transitions, but leaves no enduring record distinguishing its first visit to $\alpha$ from its thousandth. To record and compare the **duration** or **effort** of two processes without assuming integers, $\mathcal{O}$ attaches a geometric memory trace along a ray.

Fix an auxiliary reference ray $R_\tau$ with origin $o_\tau$ and a fixed unit-difference segment $\overline{o_\tau u}$ (the *tick segment*). Initialize a marker creation $\tau \in R_\tau$ at $o_\tau$, and declare via **Axiom 6** an oriented coupling law linking each complete Axiom 5 oscillation cycle $\alpha \to \beta \to \alpha$ to varying $\tau$ outward along $R_\tau$ to the unique point $\tau'$ satisfying $B(o_\tau, \tau, \tau')$ and $\tau \tau' \equiv o_\tau u$. Each finite execution of a construction procedure starts at $o_\tau$ and drives $\omega$ through finitely many Axiom 5 cycles, leaving a terminal witness point $\tau_{\text{end}} \in R_\tau$.

To make relational duration a well-defined measure of computational effort, we specify which **elementary operations** correspond to one oscillation cycle advancing $\tau$ by one tick segment:

1. A single Axiom 3 distinguishability check ($a = b$ vs. $a \neq b$) or Axiom 4 dissimilarity comparison ($(a, b) \prec (c, d)$).

2. A single elementary compass-and-straightedge construction: specifying the line $L(a, b)$ through two already-posited points, specifying the circle $S(a; \overline{pq})$ from already-posited points, or positing an intersection point of two already-constructed lines or circles via Axiom 5 variation and Axiom 2 creation.

Querying an active transformation (submitting a constructed point to an authorized observer or black box evaluating a composed chain $T = R_m \circ \dots \circ R_1$ or its inverse) is **not** a one-tick primitive: it advances the querying observer's witness point $\tau$ by the exact witness length required for an authorized observer to evaluate that chain sequentially through its elementary steps. Thus, neither an authorized observer nor an oracle can bypass step-by-step evaluation.

**Definition 2 (Relational Duration Comparison).** Process $\Pi_1$ requires strictly less relational time than process $\Pi_2$ if and only if the terminal witness point $\tau_1$ of $\Pi_1$ lies strictly between $o_\tau$ and the terminal witness point $\tau_2$ of $\Pi_2$:

$$
\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.
$$

Thus, duration comparison reduces entirely back to Axiom 4 betweenness—requiring zero numerical counting. An observer can distinguish linear growth (extending the witness ray by one congruent tick per step) from exponential growth (doubling a witness segment via Thalesian homothety at every stage) purely by geometric dominance along $R_\tau$.

### 5.2 Law Reuse and Postulate B

Form 0 (Section 3.2) showed that single-use possibilistic unrecoverability requires only Postulate E, with no resource bound. When a fixed Axiom 6 law—or a fixed finite chain of Axiom 6 laws $T = R_m \circ \dots \circ R_1$—is reused across multiple messages, what leaks depends on what the outsider is trying to learn: in Form 0, observing outputs $a, b$ under a reused law exposes $m_1 \neq m_2$ while still leaving both possible values of the first message compatible with the entire observation, even under unlimited effort. In richer geometric families, sufficiently many observations can likewise determine specific plaintext relations or sharply constrain the compatible laws in $\mathcal{F}$. Note that when a geometric family indexes its Axiom 6 laws by constructed points in $\Pi$, our framework does not assign a storage cost to an individual point (Section 5.1 charges only for elementary geometric operations); the structural contrast between single-use masking (Section 6.1) and multi-use geometric ciphers (Section 6.3) is strictly whether authorized observers must draw an unconstrained supply of independent private choices across messages or can reuse a fixed finite chain of Axiom 6 laws across messages.

Reuse can reveal some plaintext relations while leaving others undetermined. Postulate B lets us ask a further, purely possibilistic question: once ciphertext observations logically determine a hidden plaintext relation across $\mathcal{F}$, how much relational work must any sound decision procedure expend to certify that relation?

* **Postulate B (Bounded Relational Evaluation):** Although Axiom 6 permits declaring a composed transformation $T = R_m \circ \dots \circ R_1$ as a coupled relational law, an observer evaluating $T$ on a point cannot read off arbitrary composed outputs in a single act. Every elementary comparison or compass-and-straightedge step (Section 5.1) advances the observer's witness point $\tau$ along $R_\tau$ by one tick segment, including every geometric construction used to deduce constraints from the public family $\mathcal{F}$. An authorized observer computes $T(m)$ by executing the declared elementary steps sequentially, and each query submitted by $\mathcal{O}_E$ to an active encryption or decryption oracle advances $\mathcal{O}_E$'s witness point by that same sequential evaluation length—so relational duration remains uniform across all observers. An adversary $\mathcal{O}_E$ executes a finite adaptive procedure starting from a designated finite set of public reference points $P_{\text{pub}} \subset \mathcal{P}$ (defining the public loci and family $\mathcal{F}$, with no secret-dependent precomputed points) and operates within a bounded witness horizon $\tau_{\max} \in R_\tau$.

A cryptographic **shortcut** (or collapse) is an alternative elementary procedure that computes $T(m)$, $T^{-1}(c)$, or a certified verdict on a hidden plaintext relation in substantially shorter witness length than inverting the chain step by step or searching the parameter space. Crucially, however, counting the cost of enumerating individual candidate laws in $\mathcal{F}$ does *not* by itself yield a lower bound on the work required by $\mathcal{O}_E$: as Theorem 1 illustrates, a compact geometric deduction can eliminate an entire infinite class of candidate laws simultaneously in a handful of elementary steps.

### 5.3 Possibilistic Secrecy Regimes, Formal Definitions, and Structural Invariants

When an encrypted communication occurs, the adversary $\mathcal{O}_E$ fully observes the resulting ciphertexts—including every Axiom 3 identity, Axiom 4 comparative dissimilarity, and visible Axiom 5–6 variation or coupling among observed ciphertexts and public reference creations. Security is strictly directional: observing the complete web of relations on the **ciphertext** side must not allow $\mathcal{O}_E$ to recover target relations on the **plaintext** side. Because our ontology contains no external syntax, bit-parity, or semantics beyond Axioms 3–6, specifying security over plaintext Axiom 3, 4, and 6 relations defines the exact scope of perceptible plaintext structure without omitting hidden channels.

#### Formalizing the Two Possibilistic Regimes

To keep quantifiers exact and make bounded-work secrecy testable, fix:

* a public family $\mathcal{F}$ of admissible Axiom 6 laws $T : \mathcal{M} \to \mathcal{C}$ and finite public setup points $P_{\text{pub}}$,

* an adversarial access grade (known-pair, chosen-query, or chosen-inverse),

* an admissible set $\mathcal{I}$ of target plaintext tuples $\vec{m} = (m_a, m_b, \dots)$ (for example, distinct fresh targets separated by at least a resolution segment $\delta$), and

* a Boolean target predicate $\Pi(\vec{m}) \in \{\text{true}, \text{false}\}$ expressing a specified Axiom 3 or Axiom 4 relation among the hidden plaintexts (or between hidden plaintexts and $P_{\text{pub}}$).

Let $\mathcal{A}$ be any adaptive procedure permitted under Postulate B (starting solely from $P_{\text{pub}}$ and the public target ciphertexts $\vec{c} = T(\vec{m})$, issuing allowed queries, executing elementary steps from Section 5.1, and outputting a verdict in $\{\text{true}, \text{false}, \bot\}$, where $\bot$ denotes abstention). Let $\mathcal{T}$ denote the full public transcript observed by $\mathcal{A}$ upon halting (comprising $\vec{c}$ together with all issued query–response pairs), and let $\mathcal{F}(\mathcal{T})$ denote the set of all laws $T' \in \mathcal{F}$ consistent with $\mathcal{T}$ for which $\vec{c}$ admits pre-images $\vec{m}' = (T')^{-1}(\vec{c}) \in \mathcal{I}$.

We say that $\mathcal{A}$ is **sound for $(\mathcal{F}, \mathcal{I}, \Pi)$** if, on every pair $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$:

1. $\mathcal{A}$ never outputs the wrong Boolean value (whenever $\mathcal{A}$ outputs $v \in \{\text{true}, \text{false}\}$, we have $v = \Pi(\vec{m})$), and

2. equivalently, $\mathcal{A}$ outputs $v \in \{\text{true}, \text{false}\}$ only when $\Pi((T')^{-1}(\vec{c})) = v$ holds identically for every $T' \in \mathcal{F}(\mathcal{T})$ (so a lucky guess without ruling out rival compatible possibilities in $\mathcal{F}(\mathcal{T})$ is disallowed).

**Definition 3 (Unconditional vs. Bounded-Work Possibilistic Secrecy).** Fix $(\mathcal{F}, \mathcal{I}, \Pi)$, an access grade, and a witness horizon $\tau_{\max} \in R_\tau$:

1. **Unconditional possibilistic unrecoverability (Regime 1):** For every admissible $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ and every transcript $\mathcal{T}$ obtainable under the access grade (even with unbounded witness length), both truth values of $\Pi((T')^{-1}(\vec{c}))$ occur across $T' \in \mathcal{F}(\mathcal{T})$. Hence *no* sound procedure can ever output a non-$\bot$ verdict, regardless of effort.

2. **Bounded-work possibilistic secrecy (Regime 2, under Postulate B):** Even when transcripts eventually determine $\Pi(\vec{m})$ uniquely across $\mathcal{F}(\mathcal{T})$ in the limit of unbounded work, we distinguish two explicit quantifier strengths at horizon $\tau_{\max}$:

   * *Worst-case bounded secrecy:* Every sound procedure $\mathcal{A}$ running within witness horizon $\tau_{\max}$ outputs $\bot$ on **at least one** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

   * *Uniform (all-instance) bounded secrecy:* Every sound procedure $\mathcal{A}$ running within witness horizon $\tau_{\max}$ outputs $\bot$ on **every** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

Separating these two quantifiers is essential: a family admitting one easy instance and one arbitrarily hard class of instances satisfies worst-case bounded secrecy while failing uniform bounded secrecy. Throughout this paper, **Regime 1 is proved constructively** in Form 0 (Proposition 1) and Form I (Theorem 2), whereas **Regime 2 is formulated here as a testable specification**: proving a non-trivial lower bound—worst-case or uniform—for any reusable geometric family such as Form III or Form IV remains an open problem (Section 8).

*(Contrast with probabilistic cryptography and the supply of private choices.)* In Form 0 and Form I, every candidate message maps to the observed ciphertext under a unique compatible law in $\mathcal{F}$ ("one compatible law per message"). That 1-to-1 structural symmetry eliminates unequal law-to-message multiplicities without invoking numbers, though in an external probabilistic setting a biased distribution over selecting the private law (for example, choosing $T_{\text{id}}$ far more often than $T_{\text{sw}}$) would preserve the 1-to-1 possibilistic support while skewing guessing probabilities. Moreover, over any fixed finite message horizon, an unconstrained tuple of independent single-use laws can be formally packaged as a single composite law (especially since Section 5.2 assigns no storage cost to a constructed geometric parameter). What genuinely separates Regime 1 from Regime 2 is an **unconstrained supply of independent private choices across uses**, versus reusing a fixed private law across more messages than its independent choices can mask.

#### Deterministic Leakage and Non-Separable Public Nonces

Within Regime 2, a bare reused deterministic bijection $T$ (such as bare Form III in Section 6.3) leaks Axiom 3 equality **deterministically** in zero extra work: $c_i = c_j \iff m_i = m_j$, and any repeating or coupled Axiom 6 pattern across a stream of plaintexts manifests directly as a matching repetition or coupling pattern in the ciphertexts. Under chosen-query access, $\mathcal{O}_E$ can also test whether a guessed plaintext $m^*$ equals an unknown target $m_a$ by querying $T(m^*)$ and checking whether $T(m^*) = c_a$. Consequently, a bare deterministic primitive can hide Axiom 4 relations only on an admissible set $\mathcal{I}$ of *distinct, unqueried* plaintexts.

To hide equality across repeated plaintexts without drawing a fresh private choice for every message, one may couple each encryption under a reused private law $T$ to a fresh, non-repeating **public creation** (a *geometric nonce*). **Freshness of the nonce alone, however, never suffices to eliminate equality leakage.** For example, on the Euclidean plane $\Pi$, if $\mathcal{O}_A$ encrypts $m$ under a reused law $T$ and then translates the result by a fresh public nonce $n \in \Pi$ using parallelogram displacement $E_n$, transmitting $(n, E_n(T(m)))$, the transmitted point changes on every use, yet $\mathcal{O}_E$ immediately applies the public inverse displacement $E_n^{-1}$ to recover $T(m)$ and therefore still determines $m_1 = m_2$ in constant work. Closing deterministic equality leakage requires coupling the fresh public nonce **non-separably** into the active private chain (specified reversibly in Form IV, Section 6.4) so the nonce cannot be peeled off before comparing outputs. Even then, because the underlying private Axiom 6 law is reused and the nonces are public, a reused private law with a non-separable public nonce remains inside Regime 2 rather than returning to Regime 1.

We now separate the two distinct adversarial tasks that arise in the geometric setting: certifying hidden Axiom 4 relations among fresh, distinct plaintexts (*Task A*), and checking law-independent geometric identities on an interactive transcript (*Task B*).

#### Task A: Hiding Relations Among Hidden Plaintexts

**Principle 1 (Hiding the Difference).** Fix a public family $\mathcal{F}$ of Axiom 6 laws $T : \mathcal{M} \to \mathcal{C}$, an access grade, an admissible set $\mathcal{I}$ of fresh distinct plaintext tuples (none submitted as a forward query, and none of whose ciphertexts is submitted as an inverse query), and a witness horizon $\tau_{\max}$. The family $\mathcal{F}$ satisfies **uniform geometric secrecy** at horizon $\tau_{\max}$ (respectively, **worst-case geometric secrecy**) only if it achieves uniform bounded-work secrecy (respectively, worst-case bounded-work secrecy) under Definition 3(2) for every non-trivial Axiom 4 target predicate $\Pi(\vec{m})$ on $\mathcal{I}$—including:

1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,

2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, and

3. **Collinear betweenness:** $B(m_a, m_b, m_c)$.

Hiding only the *exact* difference is strictly insufficient. If $T$ preserves ordinal proximity or betweenness, $\mathcal{O}_E$ (with chosen-query access) can localize an unknown plaintext using geometric bisection—cutting the candidate region in half at each query rather than searching the locus linearly.

**Scale bound and inverse continuity.** Forward continuity of $T$ alone guarantees only that sufficiently close plaintexts map to close ciphertexts; backward inference from ciphertexts to plaintexts relies on continuity of the *inverse* $T^{-1}$. If $\mathcal{O}_E$ knows an inverse-continuity bound valid for **every** law $T' \in \mathcal{F}(\mathcal{T})$ still compatible with its transcript—that is, a ciphertext segment $\varepsilon'$ such that $(T'(m_a), T'(m_b)) \prec \varepsilon'$ implies $(m_a, m_b) \prec \delta'$ across all $T' \in \mathcal{F}(\mathcal{T})$—then observing sufficiently close ciphertexts $(c_a, c_b) \prec \varepsilon'$ certifies plaintext proximity $(m_a, m_b) \prec \delta'$. For explicit compass-and-straightedge families such as Form III (Section 6.3), every single round and its inverse have an explicit geometric Lipschitz bound whenever the anchor lies strictly inside the disk (Section 7.1), so any subfamily whose compatible anchors stay bounded away from the boundary circle admits a common inverse-continuity bound directly. Under chosen-query access, finitely many probes near a reference plaintext $m_0$ can further narrow $\mathcal{F}(\mathcal{T})$ and calibrate this bound when the public family has known geometric regularity (continuity alone does not suffice for calibration, since distinct continuous maps can agree on every sampled point while varying arbitrarily steeply between them). For families admitting such a common or calibratable inverse-continuity bound, we therefore restrict the admissible input set $\mathcal{I}$ to the **Scale-Bounded Principle 1**: distinct plaintexts pairwise separated by more than a fixed *resolution segment* $\delta$, so the guarantee covers only messages kept at least that far apart. Section 7 returns to the consequences.

#### Task B: Chosen-Query Structural Invariants

Even before attacking fresh, hidden targets, an adversary with interactive access may test whether a black-box bijection $E$ on $\mathcal{M}$ obeys rigid, law-independent geometric identities that can falsify membership in a cipher family.

**Definition 4 (Chosen-Query Structural Invariant).** Let $\mathcal{F}$ be a public family of bijective Axiom 6 laws (or chains of laws) on a locus $\mathcal{M} \subset \mathcal{P}$. A **chosen-query structural invariant** for $\mathcal{F}$ is a finite adaptive query procedure—running within witness horizon $\tau_{\max}$ using forward queries (and, if granted, inverse queries) to a black-box bijection $E$ on $\mathcal{M}$—together with a verifiable Axiom 3 or Axiom 4 geometric predicate on its query–response transcript such that:

1. the predicate holds **identically for every** $E \in \mathcal{F}$, and

2. there exists at least one bijection $\tilde{E}$ on $\mathcal{M}$ whose transcript **violates** the predicate.

Because no probability distribution over bijections is assumed, passing the check does not prove that a black box belongs to $\mathcal{F}$ (a bijection outside $\mathcal{F}$ can agree with a member of $\mathcal{F}$ on the finitely many queried points and differ elsewhere). Rather, an observed violation **conclusively falsifies** membership in $\mathcal{F}$.

Separating Definition 4 from Principle 1 keeps our claims exact: Principle 1 governs secrecy of unqueried targets on an explicit admissible set $\mathcal{I}$, while Definition 4 captures falsifiable structural identities in interactive transcripts (such as the short-chain invariants proved in Section 6.3).

### 5.4 The Collapse Theorem

To build complex transformations from a fixed finite sequence of elementary rules, $\mathcal{O}_A$ composes Axiom 6 laws into a chain $T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the elementary family is closed under composition. Under Postulate B, we must distinguish **query count** from **total witness length**, since each oracle query carries the active chain's sequential evaluation cost.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be any of the following classes of transformations on the constructible Euclidean plane $\Pi$ (or a line $L \subset \Pi$):

1. **Isometries** on $\Pi$ (maps preserving the difference of every pair onto its own image: $T(a)T(b) \equiv ab$ for all $a, b \in \Pi$),

2. **Similitudes** on $\Pi$ (maps preserving all proportions $(a, b) : (c, d)$),

3. **Affinities** on $\Pi$ (maps preserving collinearity and parallelism), or

4. **One-dimensional strictly monotonic maps** on a line $L$ (injective maps on $L$ preserving betweenness $B(a, b, c)$).

Then any finite chain $T = R_m \circ \dots \circ R_1$ of Axiom 6 rules drawn from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$, yielding two distinct structural shortcuts:

* *Depth-independent total witness collapse for classes (1)–(3):* Given a fixed minimal frame of passively observed known pairs (three non-collinear pairs for affinities, or two distinct pairs plus orientation for similitudes and isometries), an adversary $\mathcal{O}_E$ reconstructs $T^{-1}(c)$ for any target $c$ using **zero additional oracle queries** and a fixed constant number of compass-and-straightedge steps—so total witness length is completely independent of the chain depth $m$, eliminating every rival law in $\mathcal{G}$ at once.

* *Logarithmic-query bisection collapse for class (4):* Given two distinct known pairs on $L$ and chosen-query access to $T$, $\mathcal{O}_E$ can localize $T^{-1}(c)$ for any target $c$ in the image of $T$ to within any chosen positional tolerance segment $\delta$ via outward doubling to bracket $T^{-1}(c)$ followed by midpoint bisection. On a bracket of width $W$, the **query count** grows only logarithmically with the ratio of $W$ to $\delta$ (the number of midpoint halvings needed to reduce $W$ below $\delta$, plus the outward doublings needed to bracket $T^{-1}(c)$ on an unbounded line), avoiding linear search along $L$; under Postulate B, because each chosen query pays the active chain's sequential evaluation length, the **total witness length** scales as the product of this logarithmic query count and the single-chain evaluation length rather than being depth-independent.

*Proof.* Each class $\mathcal{G}$ forms a semigroup (indeed, a group for invertible maps) under composition: if $R_1, R_2$ preserve individual pair differences, proportions, parallelism, or injectivity and betweenness, then $R_2 \circ R_1$ preserves the same invariant. Because a planar affinity is uniquely determined by the images of any three non-collinear points (via parallel coordinate projection), and a planar isometry satisfies $m m_i \equiv c c_i$ for every known pair $(m_i, c_i)$ (so via trilateration, the pre-image $m$ of $c$ is the unique common point of the three circles $S(m_i; \overline{c c_i})$ centered at three non-collinear known plaintexts $m_i$ with radii congruent to $\overline{c c_i}$, while similitudes follow by first determining the uniform Thalesian scaling ratio from a single known pair of distinct points), $\mathcal{O}_E$ constructs $T^{-1}(c)$ directly in a fixed, small number of compass-and-straightedge steps with zero further queries, independent of chain depth $m$. For a strictly monotonic map $T$ on $L$, injectivity and preservation of $B(a, b, c)$ ensure that distinct inputs have distinct images and that $B(a, b, c) \iff B(T(a), T(b), T(c))$ for all $a, b, c \in L$ (ruling out constant maps and flat intervals). Hence two distinct known pairs $(m_1, c_1), (m_2, c_2)$ fix whether $T$ preserves or reverses the direction of $L$, and for any target $c$ in the image of $T$, comparing a queried image $T(x)$ against $c$ unambiguously identifies which ray from $x$ contains $T^{-1}(c)$. Stepping outward from $m_1$ by repeated doubling brackets $T^{-1}(c)$ within a segment of width $W$, after which repeated midpoint bisection halves the bracket at every query until it falls strictly below $\delta$. Each query advances $\tau$ by one sequential chain evaluation plus a fixed number of comparison and midpoint steps. $\blacksquare$

**Corollary (Escaping the Collapsible Classes).** Any geometric chain of Axiom 6 laws evaluated on a common Euclidean domain (or lifted to a Euclidean covering plane) that avoids the specific reconstruction and bisection shortcuts of Theorem 1 must exit the isometric, similitude, affine, and one-dimensional strictly monotonic classes. As a constructive design strategy, a cipher can leave these four classes by combining geometrically incompatible operations—for instance, non-linear folding, competing reference anchors, or bounded cyclic wrapping—with privately selected Axiom 6 round laws interleaved across the chain so it cannot be peeled from either end. (Theorem 1 does not establish that this strategy is the sole way to escape those classes, nor does exiting these four classes prove the absence of all other short-witness shortcuts; proving lower bounds for a specific family remains a separate open problem.)

## 6. Deriving the Minimal Geometric Forms of Cryptography

We now construct four minimal geometric cryptographic primitives strictly within our constructive Euclidean extension of Axioms 1–6, using only compass-and-straightedge operations on finitely posited creations. In each construction, geometric points (such as displacement targets or interior anchors) are posited inside the public Euclidean plane $\Pi$ and serve solely as parameters identifying which Axiom 6 law (or chain of laws) from the public family $\mathcal{F}$ the authorized observers have placed in force.

### 6.1 Form I: Parallelogram Displacement (Unconditional Possibilistic Unrecoverability)

The geometric counterpart to Form 0 requires no chain and no computational bound (only Postulate E), extending single-use unconditional possibilistic masking to the constructible Euclidean plane.

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$ and let $\mathcal{M} = \mathcal{C} = \Pi$. Define the public family $\mathcal{F}_{\text{pad}} = \{E_k\}_{k \in \Pi}$ of all planar translation Axiom 6 laws, where each law $E_k$ is parameterized by a point $k \in \Pi$ specifying the displacement from $o$ to $k$: given a plaintext point $m \in \Pi$, $c = E_k(m)$ is the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point such that $\overline{oc}$ and $\overline{mk}$ share a midpoint:

$$
\mu(o, c) = \mu(m, k).
$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram $omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and $L(k, c) \parallel L(o, m)$; when they are collinear, $c$ is obtained by transferring segment $\overline{ok}$ along the line starting from $m$ in the direction $\overrightarrow{ok}$.) Knowing the active law $E_k \in \mathcal{F}_{\text{pad}}$, decryption $D_k(c) = E_k^{-1}(c)$ reverses the displacement: $m$ is the reflection of $k$ across $\mu(o, c)$.

**Theorem 2 (Possibilistic Single-Use Unrecoverability and Multi-Use Collapse).**

1. *Single use (Regime 1):* Given a single ciphertext $c$ and Postulate E (so every pairing $(m', E_{k'}) \in \Pi \times \mathcal{F}_{\text{pad}}$ is initially possible for $\mathcal{O}_E$), for every candidate plaintext $m' \in \Pi$ there exists a unique compatible translation law $E_{k'} \in \mathcal{F}_{\text{pad}}$ such that $E_{k'}(m') = c$. Thus no candidate plaintext can be ruled out: $c$ alone excludes no Axiom 3 or Axiom 4 relation between $m$ and any other point (*unconditional possibilistic unrecoverability*).

2. *Reused law:* If the same translation law $E_k \in \mathcal{F}_{\text{pad}}$ encrypts two distinct plaintexts $m_1, m_2$ to $c_1, c_2$, then $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$.

*Proof.* (1) For any $m'$ and $c$, reflecting $m'$ across $\mu(o, c)$ uniquely constructs the parameter $k' \in \Pi$ specifying $E_{k'} \in \mathcal{F}_{\text{pad}}$, so every constructible point of $\Pi$ remains consistent with $c$. (2) Because $E_k$ is a rigid translation (an isometry), it preserves every pairwise difference and direction, exposing the exact geometric difference between $m_1$ and $m_2$ directly to $\mathcal{O}_E$. $\blacksquare$

Parallelogram displacement achieves unconditional possibilistic unrecoverability (Definition 3(1)) even against an adversary with an infinite witness horizon, but inherits the single-use barrier of Form 0: maintaining unconditional unrecoverability across messages demands an independent private translation choice for each message point. Note that this secrecy is possibilistic rather than probabilistic: the framework contains no probabilities, and the unbounded plane admits no even-handed choice of translation, while restricting $\mathcal{F}_{\text{pad}}$ to translations parameterized inside a bounded ball $D(o; s)$ for a fixed segment $s$ would reveal $m \in D(c; s)$. The analogous family on a circle (all circular rotation laws) has no such boundary, and there every law in the family stands on an equal footing under rotation.

### 6.2 Form II: Iterated Bisector Folding (Minimal One-Way Ambiguity)

To destroy Axiom 4 ordering with a single elementary geometric Axiom 6 law, we introduce the simplest non-monotonic Euclidean operation: folding space onto itself.

**Construction (Half-Space Mirror Fold).** Parameterize an Axiom 6 fold law $F_k$ by a dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector of a public anchor $o$ and a parameter point $k \in \Pi \setminus \{o\}$), which partitions $\Pi \setminus H_k$ into two open half-planes $\Pi^+$ and $\Pi^-$ (with $o \in \Pi^+$). Define $F_k : \Pi \to \Pi^+ \cup H_k$ by:

$$
F_k(x) = \begin{cases} x & \text{if } x \in \Pi^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in \Pi^-, \end{cases}
$$

where $\rho_{H_k}(x)$ is the unique reflection of $x$ across $H_k$ (the point distinct from $x$ such that $H_k$ is the perpendicular bisector of $\overline{x \rho_{H_k}(x)}$).

**Properties:**

* **Non-Monotonicity:** As $x$ varies continuously via Axiom 5 straight along a line crossing $H_k$, its image $F_k(x)$ approaches $H_k$, reaches a crease, and retraces its path back into $\Pi^+$. Betweenness is destroyed: triples with $B(x_a, x_b, x_c)$ map to folded triples whose relative proximity reverses.

* **Pre-Image Branching:** Every point $y \in \Pi^+$ has exactly two distinct pre-images ($y$ and $\rho_{H_k}(y)$). Composing a chain of fold laws $F_{k_1}, F_{k_2}, \dots$ across non-parallel bisectors splits an output point into a tree of scattered pre-images across $\Pi$ that can double at every fold (a branch dies out only where a candidate lies on the wrong side of the preceding crease).

* **Irreversibility:** Because $F_k$ is two-to-one, even an authorized observer who knows the active law $F_k$ cannot invert $F_k(x)$ without external information indicating which half-plane $x$ originally occupied. Iterated folding therefore yields a minimal geometric **information-losing compression primitive**, not a reversible cipher. (One-way here means information-losing: the original input cannot be singled out among its pre-images. It is not preimage resistance—an observer who knows the active fold laws can construct *some* pre-image by unfolding, and under a single fold every output is its own pre-image.)

### 6.3 Form III: The Dual-Circle Chord-Swing Cipher (Minimal Reversible Geometric Cipher)

How can a purely geometric chain of Axiom 6 laws combine non-monotonic folding, non-linear stretching, cyclic wrapping, *and* exact reversibility for the insider—reusing a fixed finite chain across messages without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge architecture: **competing reference frames** (measuring distance to an off-center anchor specifying each round law), **alternating cross-coupling** (holding one component fixed to drive the other, as in a Feistel/Hénon round), and **cyclic wrapping** (moving along a closed circle so displacements wrap seamlessly without boundary collisions). We construct Form III as a bare deterministic reversible core (analogous to a block cipher); as noted in Section 5.3, hiding Axiom 3 equality and sequential stream patterns across repeated encryptions under a reused chain requires non-separable nonce coupling, which we specify explicitly in Form IV (Section 6.4).

#### Setup

Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public reference circles in $\Pi$ with centers $o_1, o_2$ and congruent radii $o_1 r_1 \equiv o_2 r_2$. Equip each circle with a public cyclic orientation ("forward" vs. "backward", specified synthetically by three distinct posited reference points on each circle).

* **Message Space:** The constructible geometric torus $C_1 \times C_2$ equipped with the maximum component dissimilarity of Section 4.3; a plaintext is an ordered pair of posited points $(x, y)$ with $x \in C_1$ and $y \in C_2$.

* **Active Axiom 6 Chain (Geometric Parameterization):** A fixed finite alternating chain of Type-I and Type-II round laws, specified by a sequence of posited interior anchor points $k_a, k_c, \dots$ lying strictly inside the open disk bounded by $C_1$ (and distinct from $o_1$), alternating with interior anchors $k_b, k_d, \dots$ lying strictly inside the open disk bounded by $C_2$ (and distinct from $o_2$). The points themselves lie in the public disks; under Postulate E, the shared secret is which specific chain of Axiom 6 round laws is active, reused across messages.

#### The Elementary Chord-Swing Operator

Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment strictly shorter than the diameter of $C$ (i.e., strictly shorter than $\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with radius congruent to $s$. Because $s$ is strictly positive and strictly less than the diameter of $C$, the circles $C$ and $S(y; s)$ intersect (by circle–circle closure in Section 4.3) in **exactly two distinct constructible points**, lying on opposite sides of the diameter $\overline{y \bar{y}}$:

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

#### Comparison with Theorem 1 on a Common Covering Plane and Short-Chain Structural Results

Because Theorem 1 classifies maps on a Euclidean plane $\Pi$ or line $L$ whereas Form III acts on the torus $C_1 \times C_2$, comparing them on a **common Euclidean space** uses the external real embedding of Section 4.3 to lift Form III to the universal covering plane $\widetilde{\Pi} \cong \mathbb{R}^2$ of the real completion of $C_1 \times C_2$ (identifying each factor circle with a line modulo one circumference).

1. **Lifted Elementary Rounds Exit All Four Collapsible Classes:** On the covering plane $\widetilde{\Pi}$, a Type-I round $\Phi_{k_a}$ lifts to $(u, v) \mapsto (u, v + f_{k_a}(u))$, where the double-swing angular shift $f_{k_a}$ is periodic (with period one circumference of $C_1$) and strictly nonconstant whenever $k_a \neq o_1$. Because every periodic affine real function is constant, the lifted map $\widetilde{\Phi}_{k_a}$ is never affine (and hence never a similitude or an isometry). Moreover, letting $D_{k_a}$ be the diameter of $C_1$ through $o_1$ and $k_a$, points $x, \tilde{x} \in C_1$ symmetric across $D_{k_a}$ satisfy $x k_a \equiv \tilde{x} k_a$, so $f_{k_a}$ is folded two-to-one around the hidden axis $D_{k_a}$ and is never strictly monotonic on a full period. (Note on analytic coordinates: circle-intersection coordinates are algebraic in Cartesian coordinates on $\Pi$, while the lifted angular shift $f_{k_a}(u)$ on the covering plane is transcendental, involving inverse trigonometric functions of the chord length.)

2. **Multi-Round Lifts and Non-Cancellation:** Because non-affinity of individual factors does not automatically imply non-affinity of an arbitrary composition (for instance, composing a round with its own inverse collapses to the identity), multi-round lifts must be checked directly. Continuously varying each interior anchor $k_a \to o_1$ (and $k_b \to o_2$) deforms every round $\Phi_{k_a}, \Psi_{k_b}$ continuously into a constant rotation of $C_1 \times C_2$, which is homotopic to the identity. Consequently, **every finite chain $E$ of chord-swing rounds is homotopic to the identity**, so any affine lift $\widetilde{E}$ on $\widetilde{\Pi}$ must have linear part equal to the identity matrix—i.e., $E$ would have to degenerate to a pure constant rotation $(x, y) \mapsto (R_1(x), R_2(y))$. For one, two, and three rounds with off-center anchors, this is ruled out immediately (the lifted coordinates depend periodically and nonconstantly on the transverse variable); for four or more rounds, ruling out accidental affine degeneration requires excluding full cancellation along the chain.

3. **Cyclic Wrapping Eliminates Boundary Stalls:** Unlike unbounded planar shifts, the double-swing wraps around $C_2$ without boundary collisions. When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$ ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly a half-turn and a double-swing up to nearly a full turn around $C_2$. Points with nearby $x$ are thereby sheared far apart around $C_2$ and across the wrap seam—continuously, with no tear: each round remains a continuous bijection of the torus.

4. **Short-Chain Behavior at One, Two, and Three Rounds (Task A vs. Task B):** Each short depth exhibits an explicit structural vulnerability:

   * *One round ($\Phi_{k_a}$):* Not only is the first coordinate left fixed, but for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$, preserving the shared-coordinate distance $y'_1 y'_2 \equiv y_1 y_2$.

   * *Two rounds ($\Psi_{k_b} \circ \Phi_{k_a}$):* Does not repair this leak—$\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the second component untouched, so plaintexts $(x, y_1)$ and $(x, y_2)$ sharing $x$ still yield $y'_1 y'_2 \equiv y_1 y_2$. In **Task B** (chosen-query access), $\mathcal{O}_E$ directly chooses two inputs sharing $x$ to obtain a two-query structural invariant (Definition 4); in **Task A** (hidden targets), this identity certifies $y_1 y_2 \equiv y'_1 y'_2$ whenever the shared-$x$ premise is known or enforced by the admissible input set $\mathcal{I}$.

   * *Three rounds ($\Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$):* Removes the shared-coordinate distance leak, yet obeys a falsifiable chosen-inverse structural identity in Task B (Proposition 4 below).

   Thus one and two rounds preserve a shared-coordinate distance under a shared-$x$ premise, and three rounds obey a falsifiable chosen-inverse identity—paralleling the Luby–Rackoff round thresholds for discrete Feistel networks—while whether four rounds (or what higher round count) suffice for bounded-work secrecy under Definition 3(2) remains open.

To state the three-round invariant purely synthetically, recall that for any two points $p, q$ on a circle $C = S(o; r)$, there is a unique orientation-preserving **circle rotation** $\tau_{p \to q} : C \to C$ carrying $p$ to $q$: when $p \neq q$, it is constructed with compass and straightedge as reflection across the diameter $L(o, p)$ followed by reflection across the perpendicular bisector $H(p, q)$ (which passes through $o$); when $p = q$, $\tau_{p \to p}$ is the identity. Every chord-swing $\sigma_+^{\circ 2}(\cdot; s)$ is a circle rotation determined solely by $s$, and any two rotations of $C$ commute.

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

*Scope of the result.* Escaping Theorem 1 on the covering plane and moving past the one-, two-, and three-round behaviors above does not prove a bounded-work lower bound under Definition 3(2) for four or more rounds of the Dual-Circle Chord-Swing Cipher. Determining the shortest possible adversarial witness length—and proving whether any finite round count resists higher-order geometric differential or algebraic-representation attacks—remains open (Section 8).

### 6.4 Form IV: Difference-Controlled Modulation (Complete Three-Circle Reversible Nonce Cipher)

In Form III, the anchor parameters specifying each round's Axiom 6 law remain static across encryptions. We now construct a complete, purely compass-and-straightedge reversible primitive in which one circle component dynamically **modulates** the interior anchor governing the Axiom 6 round law acting on the remaining two circles, providing an explicit mechanism for non-separable public-nonce coupling.

#### Setup and Synthetic Circle Transport

Let $C_1 = S(o_1; r_1)$, $C_2 = S(o_2; r_2)$, and $C_3 = S(o_3; r_3)$ be three congruent public reference circles in $\Pi$ with congruent radii, each equipped with a public cyclic orientation. For any distinct $i, j \in \{1, 2, 3\}$, define the public rigid translation $\iota_{i \to j} : C_i \to C_j$ synthetically by parallelogram displacement: for $p \in C_i$, $\iota_{i \to j}(p)$ is the unique point $q$ such that $\mu(o_i, q) = \mu(p, o_j)$ (reflection of $o_i$ across $\mu(p, o_j)$). Since $o_j q \equiv o_i p \equiv o_i r_i$, $\iota_{i \to j}$ maps $C_i$ bijectively onto $C_j$.

* **State Space:** The constructible three-circle torus $C_1 \times C_2 \times C_3$, with state $(x, y, z)$.

* **Active Axiom 6 Chain:** A fixed finite cyclic sequence of modulated round laws parameterized by strictly interior anchors $k_a$ inside the open disk of $C_1$, $k_b$ inside the open disk of $C_2$, $k_c$ inside the open disk of $C_3$, and so on.

Given a strictly interior anchor $k_a$ inside $C_1$ and a modulating point $z \in C_3$, define the **modulated interior anchor** inside $C_1$ as the midpoint

$$
k_a^*(z) = \mu\bigl(k_a, \, \iota_{3 \to 1}(z)\bigr).
$$

Define $k_b^*(x) = \mu(k_b, \iota_{1 \to 2}(x))$ inside $C_2$ and $k_c^*(y) = \mu(k_c, \iota_{2 \to 3}(y))$ inside $C_3$ identically.

**Lemma 3 (Strict Interiority and Off-Center Validity of Modulated Anchors).** For every strictly interior point $k_a$ in the open disk of $C_1$ and every $z \in C_3$:

1. The modulated anchor $k_a^*(z)$ lies strictly inside the open disk bounded by $C_1$ and is strictly distinct from the center $o_1$.

2. Distinct modulating points $z_1 \neq z_2 \in C_3$ yield distinct modulated anchors $k_a^*(z_1) \neq k_a^*(z_2)$.

3. For every $x \in C_1$, the chord segment $\overline{x \, k_a^*(z)}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Let $w = \iota_{3 \to 1}(z) \in C_1$, so $o_1 w \equiv o_1 r_1$ while $(o_1, k_a) \prec (o_1, r_1)$. (1) Reflect $o_1$ across $k_a^*(z) = \mu(k_a, w)$ to obtain $o_1'$, so that $k_a^*(z) = \mu(o_1, o_1')$. Half-turn symmetry about $k_a^*(z)$ exchanges $o_1 \leftrightarrow o_1'$ and $k_a \leftrightarrow w$, giving $k_a o_1' \equiv w o_1 \equiv o_1 r_1$. By the Euclidean triangle inequality on $\triangle o_1 k_a o_1'$ (or segment addition if collinear), $\overline{o_1 o_1'}$ is at most the concatenation of $\overline{o_1 k_a}$ (strictly shorter than a radius) and $\overline{k_a o_1'}$ (congruent to a radius), hence strictly shorter than a diameter $\overline{r_1 \bar{r}_1}$. Since $k_a^*(z) = \mu(o_1, o_1')$ and $o_1 = \mu(r_1, \bar{r}_1)$, midpoint bisection preserves strict order, yielding $(o_1, k_a^*(z)) \prec (o_1, r_1)$—so $k_a^*(z)$ lies strictly inside the open disk of $C_1$. Moreover, if $k_a^*(z) = o_1$, then $o_1 = \mu(k_a, w)$ would force $o_1 k_a \equiv o_1 w \equiv o_1 r_1$, contradicting $(o_1, k_a) \prec (o_1, r_1)$. Thus $k_a^*(z) \neq o_1$. (2) Both the translation $\iota_{3 \to 1}$ and the map $w \mapsto \mu(k_a, w)$ (whose inverse reflects $k_a$ across the midpoint) are injective. (3) Follows directly from (1) and Lemma 1. $\blacksquare$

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

**Theorem 4 (Exact Insider Decryption and Non-Colliding Nonce Mode).**

1. *Exact reversibility:* Every adaptive modulated chain $E_{\text{mod}}$ is a bijection on $C_1 \times C_2 \times C_3$. Knowing the active round anchors, an authorized observer recovers $(x, y, z)$ uniquely from $(x', y', z') = E_{\text{mod}}(x, y, z)$ by applying the inverse round laws $\bigl(\Theta^{(i)}_{k}\bigr)^{-1}$ in reverse order using only compass-and-straightedge constructions.

2. *Public-nonce mode:* To encrypt a plaintext $(x, y) \in C_1 \times C_2$ using a fresh public geometric nonce $n \in C_3$, the sender initializes $(x_0, y_0, z_0) = (x, y, n)$ and transmits $(x', y', z') = E_{\text{mod}}(x, y, n)$ (treating $n$ as known to $\mathcal{O}_E$). The receiver inverts $E_{\text{mod}}$ on $(x', y', z')$ to recover $(x, y)$ identically (and verify $z_0 = n$). For any fixed plaintext $(x, y)$ and any two distinct nonces $n_1 \neq n_2$, the resulting ciphertexts are guaranteed distinct: $E_{\text{mod}}(x, y, n_1) \neq E_{\text{mod}}(x, y, n_2)$, and the nonce enters non-separably by relocating the off-center fold axis $D_{k_a^*(n)}$ inside the first private round rather than acting as an external post-encryption mask.

*Proof.* (1) By Lemma 3, every modulated chord in every round is strictly positive and strictly shorter than the circle diameter. In $\Theta^{(1)}_{k_a}(x, y, z) = (x_1, y_1, z_1)$, both $x_1 = x$ and $z_1 = z$ are preserved, allowing the receiver to reconstruct $k_a^*(z_1) = k_a^*(z)$ and $\overline{x_1 k_a^*(z_1)}$ directly and invert $\sigma_+^{\circ 2}$ via Lemma 2. Type-B and Type-C rounds invert identically by holding $(x, y)$ and $(y, z)$ fixed, respectively. Composing bijections yields a bijection inverted by reversing the round sequence. (2) Distinctness of $E_{\text{mod}}(x, y, n_1)$ and $E_{\text{mod}}(x, y, n_2)$ follows immediately from injectivity of $E_{\text{mod}}$ on $C_1 \times C_2 \times C_3$, while Lemma 3(2) ensures distinct nonces relocate the first-round anchor $k_a^*(n)$ inside $C_1$ before $z$ is itself mixed by subsequent Type-B and Type-C rounds. $\blacksquare$

*Open security status of Form IV.* Theorem 4 proves exact synthetic reversibility and shows that Form IV avoids the trivial equality collision and separable-mask flaws of Section 5.3. Proving **cross-message unlinkability**—namely, that no bounded-witness sound procedure under Definition 3(2) can certify whether two public-nonce encryptions $(n_1, E_{\text{mod}}(m_1, n_1))$ and $(n_2, E_{\text{mod}}(m_2, n_2))$ hide the same plaintext $m_1 = m_2$—remains an open problem (Section 8).

## 7. The Continuous Stability Barrier and Constructive Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$ can execute geometric constructions with exact precision on arbitrarily differentiated points. In any physically realizable or noise-bearing relational universe, however, geometric reversible chains confront observational perturbations. We separate what follows rigorously at the local level from the open finite-scale dynamical criterion, and then show how reliable discrete symbol recovery arises constructively inside the six relational axioms without introducing any additional foundational axioms.

### 7.1 Local Principal Reciprocal Stretch and the Finite-Scale Breakdown Criterion

For any **fixed** finite composition $E$ of Form III chord-swing rounds on the constructible torus $C_1 \times C_2$, every interior anchor $k$ lies strictly inside its circle's open disk, keeping the chord $\overline{x k}$ strictly bounded away from both zero (at least the radial margin $r - o_1 k$) and the full diameter (at most $r + o_1 k < 2r$). Because the intersecting circles $C_2$ and $S(y; \overline{x k})$ stay strictly bounded away from tangency across the entire locus, each elementary round and its compass inverse satisfy an explicit uniform geometric Lipschitz bound. Consequently, for any target plaintext recovery tolerance $\eta$, there exists a nonzero ciphertext tolerance $\varepsilon$ such that perturbations within the product neighborhood $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$ decrypt within $\eta$ of the true plaintext $(x, y)$. Geometric reversible encryption does not fail at fixed finite depth if the observer can achieve arbitrarily fine precision.

To examine local sensitivity analytically via the real embedding of Section 4.3, equip the real completion of $C_1 \times C_2$ with its **flat product tangent metric** (arc-length on each factor circle, reflecting synthetic circle tangents from Euclid III.16–18) and its induced **Euclidean product area form** (reflecting synthetic shear area invariance in Euclid I.35).

**Theorem 5 (Local Principal Reciprocal Stretch).** Let $E$ be any finite composition of Form III chord-swing shear rounds (or more generally, any smooth, area-preserving bijection on the real completion of $C_1 \times C_2$ equipped with its flat product tangent metric and product area form; each chord-swing round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$ rigidly along itself and therefore preserves product area). At any point $p \in C_1 \times C_2$ where the differential $dE_p$ is non-isometric, let $v_+, v_-$ denote the two orthogonal **principal stretch directions** of $dE_p$ with respect to the tangent metric. If $dE_p$ stretches infinitesimal segments along $v_+$ in a Thalesian proportion $(o, v) : (o, u)$ strictly greater than congruence ($B(o, u, v)$ and $u \neq v$), then area preservation forces $dE_p$ to contract infinitesimal segments along the orthogonal principal direction $v_-$ in the exact reciprocal proportion $(o, u) : (o, v)$. Consequently, the inverse differential $d(E^{-1})_{E(p)}$ expands infinitesimal ciphertext perturbations along the image direction $dE_p(v_-)$ in the exact same stretching proportion $(o, v) : (o, u)$.

*Proof.* Under the flat product tangent metric, the singular value decomposition of the linear map $dE_p$ maps an infinitesimal tangent disk to an ellipse whose orthogonal semi-axes are aligned with the image principal directions $dE_p(v_+)$ and $dE_p(v_-)$. Because $E$ preserves product area, the product of the two principal stretch ratios equals unity (congruence of area): expanding along $v_+$ by $(o, v) : (o, u)$ forces contraction along $v_-$ by $(o, u) : (o, v)$. Applying $d(E^{-1})_{E(p)} = (dE_p)^{-1}$ reverses the two principal ratios, expanding infinitesimal perturbations along $dE_p(v_-)$ by $(o, v) : (o, u)$. $\blacksquare$

**Why Infinitesimal Stretch Alone Does Not Force Finite-Scale Breakdown.** Theorem 5 is strictly local: large principal derivatives do *not* by themselves prove that uniform recovery breaks down at a fixed **finite** plaintext tolerance $\eta$ under a fixed observational noise floor $\varepsilon_0$. For a concrete analytic test on the flat torus, consider the family of smooth area-preserving shears $E_n(u, v) = (u, v + n^{-1}\sin(n^2 u))$ for positive integers $n$. Their maximum principal shear derivative grows unboundedly like $n$, yet $E_n^{-1}$ moves every point by at most $1/n$; hence two ciphertexts within $\varepsilon$ have pre-images within $\varepsilon + 2/n$, so for any fixed $\eta > 0$, choosing $\varepsilon = \eta / 2$ guarantees recovery within $\eta$ for all sufficiently large $n$.

**The Finite-Scale Breakdown Criterion.** Stated purely in terms of constructible points and the product dissimilarity of Section 4.3, uniform recovery for a family of increasingly deep chains $E_a, E_b, \dots$ on $C_1 \times C_2$ at a fixed plaintext tolerance $\eta$ under a fixed nonzero ciphertext **noise floor** $\varepsilon_0$ fails if and only if the family produces macroscopic separation collapse—specifically, pairs of plaintexts $(m_1, m_2)$ separated by at least $\eta$ whose ciphertexts $(E(m_1), E(m_2))$ fall within $\varepsilon_0$ (so an admissible perturbation within $\varepsilon_0$ can carry one ciphertext into the other, pushing decryption error beyond $\eta$). Accounting additionally for observational perturbations in the **anchor parameters** $(k_a, k_b, \dots)$ specifying the active round laws requires bounding how $E^{-1}$ varies jointly with state and anchor perturbations. Proving whether deep Form III or Form IV chains exhibit this macroscopic finite-scale collapse at fixed $\eta$ (and bounding their parameter sensitivity) is an open dynamical target (Section 8).

A second, independent pressure toward separated message regions comes from the security side. By the Scale-Bounded Principle 1 (Section 5.3), whenever a family of geometric bijections admits a common inverse-continuity bound across all laws in $\mathcal{F}(\mathcal{T})$ still compatible with $\mathcal{O}_E$'s transcript—or possesses enough known geometric regularity for chosen queries to calibrate the local inverse scale of the active law—sufficiently close ciphertexts expose plaintext proximity below a resolution segment $\delta$, requiring admissible messages in $\mathcal{I}$ to be kept more than $\delta$ apart. (The compatible-law qualification is essential: in analytic coordinates, $T_n(x) = x^n$ on $[0, 1]$ has a uniformly continuous inverse for each $n$, yet maps $0$ and $1/2$ arbitrarily close together as $n$ varies, preventing uniform backward inference unless the compatible family is constrained.)

### 7.2 Constructive Discrete-Permutation Regime: Decoding Margins and Active Contraction

Whereas finite-scale breakdown concerns a *noise floor* $\varepsilon_0$ (a lower limit on unavoidable error), guaranteeing exact symbol recovery at arbitrary round depth requires a complementary modeling assumption—a fixed nonzero **upper bound on per-round observational error** $\varepsilon_{\max}$ within a specified **error locus**—together with a discrete-permutation structure constructed entirely inside the six relational axioms. Note that raw Form III rounds on $C_1 \times C_2$ do not in general map a finite subset of points onto itself; rather, the construction below defines a **separate constructive discrete regime** embedded inside the constructible Euclidean loci of Section 4, showing how noise-immune digital cryptography emerges inside our six-axiom ontology.

Because Section 4.1 defines $D(p; \varepsilon_{\max})$ over $\Pi$, specify the admissible error neighborhood around a state $p$ on a circle $C \subset \Pi$ as $D(p; \varepsilon_{\max}) \cap C$ when perturbations remain constrained to $C$, or $D(p; \varepsilon_{\max}) \cap \Pi$ when observational noise can displace states off $C$ into the ambient plane $\Pi$.

**Construction (Discrete-Permutation Regime on $C$).** Fix a finite collection of distinct posited **canonical representatives** $\Sigma = \{p_1, p_2, \dots, p_N\} \subset C$ (syntactically labeled under Axiom 3, representing a finite symbol alphabet) together with pairwise disjoint open **decoding arcs** $I_1, I_2, \dots, I_N \subset C$ such that $p_i \in I_i$ for each label $i$, subject to three constructive conditions:

1. **Locus-Scoped Decoding Margins:** For every canonical representative $p_i \in \Sigma$, its entire intrinsic error neighborhood on $C$ lies strictly inside its own decoding arc:

   $$
   D(p_i; \varepsilon_{\max}) \cap C \subset I_i.
   $$

   Equivalently, each $p_i$ sits strictly farther than $\varepsilon_{\max}$ (in chord distance along $C$) from both endpoints of $I_i$ (and is therefore separated by buffer arcs outside $\bigcup_i I_i$ from every rival decoding region). *(Ambient-plane noise: if observational perturbations may move states off $C$ into $\Pi$, replace the arcs $I_i \subset C$ by pairwise disjoint open neighborhoods $I_i \subset \Pi$ satisfying $D(p_i; \varepsilon_{\max}) \cap \Pi \subset I_i$.)*

2. **Active Contraction (Non-Invertible Snapping):** Declare a **contractive Axiom 6 snapping rule** $\kappa$ on $\bigcup_i I_i$ mapping every point $q \in I_i$ to its canonical representative $\kappa(q) = p_i$. (Passive labeling without snapping is insufficient: if the next round reacts to exact sub-threshold drift inside $I_i$, perturbations can accumulate across rounds and leak positional information.)

3. **Canonical Round Permutations:** Each noiseless Axiom 6 round law $R$ in the chain (and its inverse $R^{-1}$) restricts to a **bijection (permutation)** on the finite canonical set $\Sigma$: $R(\Sigma) = \Sigma$. (Snapping alone restores a symbol within its margin; permuting $\Sigma$ ensures no two distinct intended symbols ever merge into the same representative, preserving exact reversibility.)

**Proposition 5 (Arbitrary-Depth Reliable Discrete Recovery).** Consider any finite chain of Axiom 6 round laws $E = R_m \circ \dots \circ R_1$ satisfying conditions (1)–(3) above, where each round's observed noisy output $\tilde{q}_j$ stays inside the designated error locus within $\varepsilon_{\max}$ of the noiseless image $R_j(q_{j-1})$, followed immediately by active contraction $q_j = \kappa(\tilde{q}_j)$. Then:

1. For every initial canonical plaintext $q_0 = p \in \Sigma$ and every round step $j$, the contracted state $q_j$ equals the exact noiseless round image $(R_j \circ \dots \circ R_1)(p) \in \Sigma$ identically.

2. Executing the inverse chain $R_1^{-1}, \dots, R_m^{-1}$ under the same per-round error bound $\varepsilon_{\max}$ and post-round snapping $\kappa$ recovers the original plaintext $p \in \Sigma$ identically, regardless of chain depth $m$.

*Proof.* We proceed by finite induction on the round step $j$. For $j = 0$, $q_0 = p \in \Sigma$ holds by initialization. Suppose after step $j - 1$ that $q_{j-1}$ equals the exact noiseless canonical representative $s_{j-1} = (R_{j-1} \circ \dots \circ R_1)(p) \in \Sigma$. By condition (3), the noiseless image $s_j = R_j(s_{j-1})$ belongs to $\Sigma$, say $s_j = p_i$. By the per-round error bound in the designated error locus, the noisy output $\tilde{q}_j$ belongs to $D(p_i; \varepsilon_{\max}) \cap C$ (or $\cap \Pi$ for ambient-plane noise). By condition (1), $\tilde{q}_j \in I_i$. By condition (2), active contraction yields $q_j = \kappa(\tilde{q}_j) = p_i = s_j$, completing the induction for (1). Because each $R_j^{-1}$ also permutes $\Sigma$ by condition (3), the identical induction applied to $R_m^{-1}, \dots, R_1^{-1}$ starting from $q_m = E(p) \in \Sigma$ recovers $p$ identically at every depth, establishing (2). $\blacksquare$

By Axiom 5's no-skipping variation, varying a point continuously along $C$ from $I_a$ across a separating buffer arc into $I_b$ under any no-skipping transition map carrying $I_a$ to $p_a$ and $I_b$ to $p_b$ must pass through intermediate differences between $p_a$ and $p_b$ inside the buffer arc rather than jumping directly from $p_a$ to $p_b$. Yet whenever every noiseless round permutes $\Sigma$ and per-round observational error within the designated error locus stays below $\varepsilon_{\max}$, Proposition 5 proves that no state ever enters a buffer arc and every round snaps cleanly back to its exact canonical representative—showing constructively how the discrete symbol alphabets, bijective round permutations, and noise-immune operations of standard cryptography evolve inside the six relational axioms.

## 8. Relation to Existing Literature and Open Questions

The framework developed here unifies concepts previously scattered across four distinct traditions:

* **Synthetic Geometry:** Defining Euclidean space from comparative dissimilarity and equidistance follows the lineage of Euclid's *Elements* (Books I, III, V, and VI), Mario Pieri's point-and-sphere geometry (1908), and Alfred Tarski's number-free axiomatization of elementary geometry (1959; see Tarski and Givant, 1999). Unlike second-order Dedekind continuity—which postulates an uncountable continuum of uncreated points—our construction uses strictly constructive compass-and-straightedge intersection closure driven operationally by Axiom 5 variation.

* **Relational Physics:** Deriving time and effort from coupled state variations without a background clock follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian Barbour, and Carlo Rovelli's theory of partial observables.

* **Symmetric and Abstract Cryptography:** Preventing chain collapse through incompatible operations reflects Claude Shannon's product ciphers (1949), Horst Feistel's cross-coupled networks (1973), Michael Luby and Charles Rackoff's round bounds (1988), and Xuejia Lai and James Massey's incompatible-group principle (1991). Stripping away Turing machines parallels Ueli Maurer and Renato Renner's *Abstract Cryptography* (2011), though the present work replaces abstract algebraic converters with pre-geometric and synthetic constructions.

* **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely synthetic, compass-only relative of area-preserving chaotic maps such as the Hénon map (1976), Smale's horseshoe (1967), and discretized Baker-map ciphers (Fridrich, 1998), while Section 7 connects to the precision-sensitivity trade-offs documented by Álvarez and Li (2006).

### Open Questions

1. **Bounded-Work Lower Bounds for Reusable Geometric Ciphers (Forms III and IV):** While Regime 1 (unconditional single-use unrecoverability) is proved in Proposition 1 and Theorem 2, proving a non-trivial bounded-work lower bound under Definition 3(2)—either worst-case or uniform—for *any* reusable finite-chain construction remains open. Specifically: (a) for Form III, whether four rounds (or any higher finite round count) resist all short-witness sound procedures against higher-order geometric differential or algebraic-representation attacks; and (b) for Form IV, whether a finite number of adaptive modulated cycles achieves cross-message unlinkability across distinct public nonces.

2. **Finite-Scale Breakdown and Parameter Sensitivity in Chord-Swing Chains:** Theorem 5 proves local principal reciprocal stretch, and Section 7.1 demonstrates via high-frequency shears that large infinitesimal derivatives alone do not force finite-scale breakdown. Determining rigorous conditions on anchor sequences $(k_a, k_b, \dots)$ under which deep Form III or Form IV chains produce macroscopic separation collapse (plaintext pairs separated by at least $\eta$ mapping within $\varepsilon_0$), together with quantifying sensitivity to perturbations in the anchor parameters themselves, remains an open dynamical question.

3. **A Synthetic One-Wayness Conjecture:** Postulates E and B define computational effort purely in terms of witness-ray length along $R_\tau$ for elementary compass-and-straightedge steps. Formulating and classifying a geometric analog of one-way functions—asking whether there exists an invertible synthetic chain whose forward witness length grows linearly with round depth while every sound inverse or relation-certifying procedure requires witness length growing by iterated homothety—offers a coordinate-free reframing of foundational complexity theory.

4. **Non-Euclidean Relational Ciphers:** Our derivation imposed Euclid's parallel rule to obtain flat space and Thalesian proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic exponential divergence of geodesics *for free*, raising the question of whether hyperbolic comparative dissimilarity simplifies geometric mixing even further.

## 9. Conclusion

Cryptography does not fundamentally depend on integers, numerical bit representations, probability measures, external clocks, or an uncreated continuum of points. Tracing how cryptographic architecture evolves constructively from six minimal relational axioms clarifies the exact contribution of every added layer and draws a sharp boundary between what is proved and what remains open:

1. **Pre-geometric single-use secrecy (proved):** Creation, binary distinguishability, discrete variation, and privately shared Axiom 6 laws (Postulate E) already suffice for reversible, unconditional possibilistic unrecoverability (*Form 0*, Proposition 1) in four rows—even under Axiom 1, without geometry, clocks, or effort bounds—while immediately revealing the equality relation exposed when a single law is reused.

2. **Constructive space and relational duration:** Combining Axiom 4 comparative dissimilarity and Axiom 5 no-skipping variation with constructive two-dimensional Euclidean closure yields the constructible Euclidean plane without postulating an uncreated continuum (with proved order–transport compatibility, Proposition 3), while Axiom 5 variation driving an oscillator coupled via Axiom 6 to a witness ray supplies number-free duration accounting (Postulate B) and a testable, quantifier-explicit definition of bounded-work possibilistic secrecy (Definition 3).

3. **Geometric collapse, reversible synthetic ciphers, and open lower bounds:** Theorem 1 characterizes constant-witness collapse for isometric, similitude, and affine chains alongside logarithmic-query bisection for monotonic chains. Escaping these classes yields the reversible *Dual-Circle Chord-Swing Cipher* (Theorem 3)—for which one and two rounds preserve shared-coordinate distance and three rounds obey a falsifiable chosen-inverse identity (Proposition 4)—and the complete reversible three-circle *Difference-Controlled Modulation* cipher supporting non-separable public-nonce coupling (Theorem 4). Establishing non-trivial bounded-work lower bounds for these reusable families, including four-round sufficiency in Form III and cross-message unlinkability in Form IV, remains open.

4. **Precision sensitivity and constructive discretization:** Theorem 5 proves local principal reciprocal stretch for area-preserving geometric shear chains while distinguishing infinitesimal stretch from the open finite-scale breakdown criterion under a fixed noise floor. Conversely, Proposition 5 proves by induction that a constructive discrete-permutation regime inside the six axioms—combining locus-scoped decoding margins, canonical round permutations, and active contraction—guarantees exact symbol recovery at arbitrary depth, showing how noise-immune discrete cryptography arises naturally within the relational foundation.