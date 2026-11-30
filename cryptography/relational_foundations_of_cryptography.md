# Relational Foundations of Cryptography: Deriving Space, Time, and Secrecy Without Numbers

## Abstract

Standard cryptographic theory presupposes integers, discrete alphabets, finite algebraic groups, probability measures, and abstract step-counting machinery. This paper traces how cryptographic architecture can arise constructively from seven pre-geometric, observer-based axioms—describing an observer capable of creation, binary distinguishability, comparative dissimilarity, ranking of differences at creation, variation of differences, and coupled variation—with no assumed numbers, coordinates, background spacetime, or uncreated continuum of points. Under the additional privacy assumption in Postulate E, we derive reversible four-row single-use secrecy from privately shared laws. We also show how to create any finite coherent comparison table. Within an ambient Archimedean Euclidean model we then generate a countable constructible plane and a geometric step count, prove a *Collapse Theorem* for affine and monotonic chains, and derive reversible compass-and-straightedge ciphers—culminating in the *Dual-Circle Chord-Swing Cipher* with exact compass reversal, a three-round chosen-inverse invariant, a sharp fixed-depth Lipschitz bound $L_m = O\bigl((1 + \sqrt{2})^m\bigr)$, and a proof that a single bounded-margin sequence of interior anchors can still drive antipodal plaintexts arbitrarily close. Proving bounded-work lower bounds for reusable geometric chains remains open, while a conditional discrete-permutation regime inside the seven axioms proves exact symbol recovery at arbitrary depth.

## 1. Introduction

Modern cryptography is ordinarily built atop discrete mathematics. Claude Shannon's information-theoretic framework presupposes probability distributions over finite alphabets (Shannon, 1949); computational cryptography presupposes Turing machines or Boolean circuits, integer complexity classes, and algebraic structures such as modular rings and elliptic curves. Although discrete models such as Boolean circuits do not presuppose Euclidean space or a physical clock—measuring computational work directly by gate count or circuit depth—all of these treatments presuppose numbers, discrete symbols, combinatorial structure, and an external step-counting or state-transition substrate as unexamined primitives.

A parallel tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz and Ernst Mach (1883) to Julian Barbour (1999), Carlo Rovelli (2002), and the Page–Wootters mechanism (1983)—takes the opposite stance: neither absolute space nor absolute time is fundamental. Geometry and duration emerge instead from internal relations among distinguishable states.

This paper bridges these two programs by tracing how cryptography evolves from seven minimal axioms describing a non-spatiotemporal observer who can posit entities, distinguish one creation from another, compare how different pairs of creations are from one another, choose how new differences rank at creation, vary the difference between creations, and declare how one difference varies in conjunction with another. Crucially, **"without numbers" describes what the observer needs as primitive data**: the observer manipulates neither numbers nor coordinates, nor is an uncreated continuum of points assumed to exist in advance of the observer's constructions. Where convenient in the author's metatheoretic proofs (such as finite induction over rounds or external real-coordinate analysis of covering lifts and tangent stretches), we explicitly mark the boundary between the observer's synthetic primitives and the external analytical lens.

At the outset, we distinguish two senses of *deriving* cryptography from these axioms:

* **Logical entailment:** Must every world satisfying the seven axioms contain a secret? The answer is no, as demonstrated immediately by an all-public world in which every observer perceives every creation and every declared Axiom 7 law.

* **Constructive derivation:** Can observers operating strictly with these primitives—supplemented by explicitly identified privacy, geometric generation, and sequential-evaluation assumptions—construct reversible encodings whose public outputs leave hidden messages either unconditionally unrecoverable or subject to a well-defined relational effort measure?

Our goal is to trace this constructive evolution with transparent accounting of every added ingredient and every boundary between proved results and open problems, ordered so that each new layer arrives precisely where the preceding layer reaches a concrete limit:

1. **Minimal Non-Geometric Secrecy (Section 3):** Prove immediately that creation, binary distinguishability, Axiom 6 variation, and privately shared Axiom 7 laws (Postulate E) suffice to construct reversible single-use ciphertext-only masking (*Form 0*)—even in the pre-geometric setting of Axiom 1, without geometry, clocks, or effort bounds—and identify the exact equality relation exposed when the same Axiom 7 law masks two messages.

2. **Constructive Synthetic Space Without Numbers (Section 4):** Construct an equilateral seed by ranking new differences, generate its plane by finite compass-and-straightedge constructions, and interpret proportions in a Euclidean model, proving that primitive dissimilarity agrees with segment transport and specifying minimal generation and Archimedean comparability so no uncreated points or infinitely remote separations enter the domain.

3. **Relational Time, Bounded-Work Secrecy, and Geometric Collapse (Section 5):** Specify an oscillator using Axioms 6–7, examine what its proposed time witness makes observable, use a finite ruler to represent inspection work, align oracle evaluation schedules with observable transcripts under Postulate B to formulate a testable definition of bounded-work possibilistic secrecy (keeping open whether any reusable family achieves a non-trivial lower bound), and establish the *Hiding-the-Difference Principle*, chosen-query structural invariants, and the *Collapse Theorem*.

4. **Minimal Geometric Constructions and Reliable Discretization (Sections 6–7):** Derive four purely compass-and-straightedge constructions—culminating in the reversible *Dual-Circle Chord-Swing Cipher* (with exact short-chain analyses at one, two, and three rounds) and a reversible three-circle *Difference-Controlled Modulation* cipher—prove a uniform fixed-depth Lipschitz bound (extending to joint state and anchor perturbations) alongside local principal reciprocal stretch, separate local stretch from the open finite-scale breakdown criterion, and prove a conditional arbitrary-depth reliability theorem for a constructive discrete-permutation regime inside the seven axioms.

## 2. The Seven Primitive Axioms

Let $\mathcal{O}$ denote a primitive observer (or class of observers). Our ontology begins with seven axioms:

<!-- DO NOT EDIT THE SEVEN AXIOMS BELOW without explicit authorization from the user approving specific wording changes. -->
* **Axiom 1 (Pre-Geometric Ground):** $\mathcal{O}$ possesses no background space, energy, mass, or metric time.

* **Axiom 2 (Creation):** $\mathcal{O}$ can posit entities, forming a nonempty domain of creations $\mathcal{P}$ permitting more than one entity. No uncreated entities are assumed to exist in advance of $\mathcal{O}$'s constructions.

* **Axiom 3 (Distinguishability):** Every creation is distinct from every other creation; given $a, b \in \mathcal{P}$, $\mathcal{O}$ can know whether $a$ and $b$ are the same creation ($a = b$) or different creations ($a \neq b$).

* **Axiom 4 (Comparative Dissimilarity):** For any two pairs of creations $(a, b)$ and $(c, d)$, $\mathcal{O}$ can decide whether $a$ and $b$ are strictly less different from each other than $c$ and $d$ are, written $(a, b) \prec (c, d)$. $\mathcal{O}$ can also directly decide whether the two differences are equal, written $ab \equiv cd$.

* **Axiom 5 (Dissimilarity at Creation):** When creating an entity, $\mathcal{O}$ chooses how each new pairwise difference ranks among all old and new differences, allowing ties and preserving the order among the old differences.

* **Axiom 6 (Variation):** $\mathcal{O}$ can change the difference between two creations.

* **Axiom 7 (Coupled Variation):** $\mathcal{O}$ can declare relational laws specifying how one difference varies in conjunction with another difference.
<!-- END PROTECTED AXIOMS: Never edit the text of the seven axioms above without explicit authorization from the user approving specific wording changes. -->

*Note on notation:* Letters and subscripts such as $a$, $k_b$, and $p_0$ are the author's notation for creations. Two expressions can denote the same creation, as when $c_1=c_2$. If an observer creates a name for an object, that name is itself a separate creation. The constructions below present the objects themselves and use no naming or lookup operation.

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

From (1)–(4) it follows immediately that $\equiv$ is an equivalence relation on pairs, that $ab \equiv cc$ implies $a = b$ (identity of congruence), and that congruent pairs are freely substitutable inside $\prec$: if $ab \equiv a'b'$, $cd \equiv c'd'$, and $(a, b) \prec (c, d)$, then $(a', b') \prec (c', d')$. Note that with only two distinct creations $a \neq b$, No Self-Difference gives $(a, a) \prec (a, b)$ while $ab \equiv ba$, so comparing degrees of difference among *distinct* creations—such as $(a, b) \prec (a, c)$—requires at least three distinct creations. No numbers have been introduced as primitive data. A pair $(a, b)$ does not carry a numerical length; it stands only in qualitative relations of *less different*, *equally different*, or *more different* relative to other pairs.

## 3. Minimal Non-Geometric Secrecy: Epistemic Partitioning and Form 0

Before invoking comparative dissimilarity, space, or clocks, we determine the smallest possible constructive route to secrecy and identify the exact assumption that makes secrecy possible.

**Observers’ views.** An observer knows the creations it has made. The seven axioms leave open what another observer learns about those creations. A protocol specifies which creations and actions each observer can observe. A creation is public to the participants when all of them can observe it. The geometric protocols here allow a sender to make a creation privately. In that case, everything the adversary knows is compatible both with the sender making that creation and with the sender omitting it.

**Plaintext and ciphertext.** The plaintext $m$ is the input creation or configuration of creations. The ciphertext $c=T(m)$ is the output configuration presented to the observer. The active Axiom 7 law $T$ specifies how the output varies with the input. In Form 0 the observer sees one of two public creations, $a$ or $b$. Seeing $a$ tells the observer exactly which creation was presented. The secret is whether the input was $a$ under the identity law or $b$ under the swap law.

In the geometric forms, positions are determined by differences from constructed reference points. For the displacement cipher (Section 6.1), the ciphertext is a point and the question is where its input point lay before displacement. If a creation moves, recognizing it in the final configuration still leaves open what its earlier differences from the reference points were. For the two-circle cipher (Section 6.3), the ciphertext is an ordered pair with one output point on each circle. Both roles matter. Decryption under a known invertible law recovers the input configuration. An observer who lacks the law can instead ask which inputs are compatible with the observed output, or whether all compatible inputs share a particular relation. The fold in Section 6.2 can take two different inputs to the same point even when the law is known.

**Communicating a geometric position.** The observers establish a common reference frame from creations whose roles they can recognize. At every stage, every observer, including the adversary, can observe enough of that frame to interpret public positions. To specify a point is to present enough context, through creations, for a recipient to construct or recognize the unique position in that frame. A recipient who already has a creation at that position reuses it. Recipients working in their own constructions can reproduce the same frame-relative position without sharing the sender's creation history.

This requirement applies to every auxiliary point the recipient needs to interpret the message. If the recipient cannot already identify such a point, the sender must specify it as part of the presentation. For example, “the midpoint of the public segment $AB$” specifies a compass center using two points the recipient already recognizes. If the sender instead uses an auxiliary point $K$ known only to the sender, the presentation must convey enough for the recipient to locate $K$ whenever the instruction depends on it. The same requirement applies to the points used to specify $K$, until the recipient can carry out the construction from creations it recognizes. Every auxiliary specification sent with a public ciphertext belongs to the public transcript (Section 5.3).

Three recognizable noncollinear frame points suffice to locate a point anywhere in the constructed plane when the recipient can reproduce the three segments giving its differences from them. The first two circle constraints can leave two positions. The third difference distinguishes them. A zero difference identifies the corresponding frame point directly. [Lean reconstruction and uniqueness proofs](lean/RelationalCrypto/Models/Communication.lean)

![Trilateration of a point from three noncollinear frame points](figures/trilateration_frame.svg)

*Figure 1.* Locating a point $p$ relative to three noncollinear frame points $A, B, C$: the first two spheres $S(A; \overline{Ap})$ and $S(B; \overline{Bp})$ intersect at $p$ and its reflection $p'$ across $L(A, B)$, and the third sphere $S(C; \overline{Cp})$ uniquely selects $p$.

To communicate a compass instruction, specify the center and the opening. The recipient can reproduce the center as a point and the opening as the difference between two reproducible points. For example, let $A,B,C$ be the distinguished vertices of the equilateral seed. Set the compass opening to $AB$ and draw one circle centered at $A$ and one at $B$. One intersection is $C$. The instruction “take the intersection different from $C$” identifies the point across the line $AB$, outside the seed triangle. That point can now serve as the center of the next circle. The same rule applies to constructed centers anywhere in the plane. When two intersections are possible, an instruction selecting one must distinguish it by a reproducible relation. When only the result is to be shared, the sender can present its position directly and keep auxiliary compass settings out of the instruction. Section 4.3 gives such a presentation for every point reached after a finite sequence of line and circle intersections. [Lean proof for reproducing intersections](lean/RelationalCrypto/Models/Communication.lean) · [Lean proof of exact position exchange](lean/RelationalCrypto/Models/PositionRecord.lean)

The same public frame also permits different private histories. Every observer can construct the midpoint of the seed’s base. The sender can privately create that midpoint. Every identity, strict comparison, and equality of differences on the three visible vertices has exactly the same answer in a history where the sender omits that creation. If the sender later presents the midpoint as a ciphertext, every recipient, including the adversary, can reproduce its position. [Lean example of both histories](lean/RelationalCrypto/Models/PrivateCreations.lean)

### 3.1 Constructive Derivation, the All-Public Counterexample, and Postulate E

A single observer holding Axioms 1–7 possesses ontology, variation, and coupled laws, but cannot hide a declared law from itself. Likewise, a world with multiple observers in which every observer perceives every creation and every declared Axiom 7 law satisfies all seven axioms yet contains no secrecy. Secrecy is therefore not *logically entailed* by Axioms 1–7; it requires an explicit epistemic boundary specifying that one group of observers knows which Axiom 7 law (or chain of Axiom 7 laws) is in force while an outsider does not.

* **Postulate E (Epistemic Horizon — Privately Shared Axiom 7 Laws):** There exist at least two observers—an authorized group (e.g., $\mathcal{O}_A, \mathcal{O}_B$) and an adversary $\mathcal{O}_E$—operating over a public message space $\mathcal{M}$ of creations or configurations of creations and a public family $\mathcal{F}$ of admissible Axiom 7 laws (or composed chains of Axiom 7 laws) $T : \mathcal{M} \to \mathcal{C}$. **The sole shared cryptographic secret is which Axiom 7 law (or chain of Axiom 7 laws)** $T \in \mathcal{F}$ **the authorized observers have declared and put into force:** $\mathcal{O}_A$ and $\mathcal{O}_B$ know the active law $T$, while $\mathcal{O}_E$ does not. Given the public setup and prior to observing any ciphertext, $\mathcal{O}_E$ regards every message–law pairing $(m, T) \in \mathcal{M} \times \mathcal{F}$ as possible (ruling out hidden prior constraints linking the message to the chosen law in advance). Following Kerckhoffs's principle, the public *family* $\mathcal{F}$ of candidate laws is known to $\mathcal{O}_E$, while the active instantiation $T \in \mathcal{F}$ is withheld.

No separate ontological category of "secret key objects" is added to the seven axioms. In later geometric constructions (Section 6), a law $T \in \mathcal{F}$ is indexed by constructed points—such as a displacement point $k$ or interior anchor points $(k_a, k_b, \dots)$—lying within the potential loci of the public geometric arena; those points serve strictly as geometric parameters specifying *which* Axiom 7 law or chain of laws is active.

When $\mathcal{O}_E$ observes or interacts with an active law $T \in \mathcal{F}$, we distinguish four grades of adversarial access:

1. **Ciphertext-only access:** $\mathcal{O}_E$ observes the public presentation of the target ciphertext output(s) $\vec{c} = T(\vec{m})$, including their frame context, with no passively supplied known pairs and no forward or inverse queries to $T$.
2. **Known-pair access:** $\mathcal{O}_E$ passively observes a finite initial list of matched pairs $(m_i, T(m_i))$ alongside target ciphertext(s), with no adaptive queries.
3. **Chosen-query access:** $\mathcal{O}_E$ may adaptively submit constructed plaintext points to $T$ and observe their images.
4. **Chosen-inverse access:** For invertible families, $\mathcal{O}_E$ may additionally submit constructed ciphertext points to $T^{-1}$ and observe their pre-images.

### 3.2 Form 0: Two-Creation Difference Mask

The smallest constructive secrecy result uses only Axioms 2, 3, 6, and 7 together with Postulate E under ciphertext-only access. Axiom 1 does not enter the proof—the same construction works equally well for an observer who occupies space—but it specifies the austere, pre-geometric setting in which the result still holds. Axioms 4 and 5 are unused, as are Euclidean space, relational duration, and computational bounds.

**Construction (Two-Creation Difference Mask).** Let $a, b \in \mathcal{P}$ be two distinct creations guaranteed by Axiom 2 and distinguished by Axiom 3, with public message and ciphertext space $\mathcal{M} = \mathcal{C} = \{a, b\}$. Here $m$ denotes the input and $c$ the public output. Each can be either $a$ or $b$. Under Axiom 6 the choice of input can vary while $a$ and $b$ remain fixed, distinct creations. No separate key creation is needed. Declare the public family $\mathcal{F}_0 = \{T_{\text{id}}, T_{\text{sw}}\}$ consisting of the two bijective Axiom 7 laws specifying how the Axiom 3 difference between the public output $c$ and the public reference creation $a$ varies in conjunction with the Axiom 3 difference between the message $m$ and $a$:

* **Identity coupling ($T_{\text{id}}$):** Couples $(c, a)$ to match $(m, a)$ in Axiom 3 distinguishability ($c = a \iff m = a$), so $T_{\text{id}}(a) = a$ and $T_{\text{id}}(b) = b$.

* **Swap coupling ($T_{\text{sw}}$):** Couples $(c, a)$ to oppose $(m, a)$ in Axiom 3 distinguishability ($c = a \iff m \neq a$), so $T_{\text{sw}}(a) = b$ and $T_{\text{sw}}(b) = a$.

Together, these two Axiom 7 laws yield the complete four-row relation:

| Message $m$ | Active Axiom 7 Law $T$ | Public output $c = T(m)$ |
| :--- | :--- | :--- |
| $a$ | $T_{\text{id}}$ | $a$ |
| $a$ | $T_{\text{sw}}$ | $b$ |
| $b$ | $T_{\text{id}}$ | $b$ |
| $b$ | $T_{\text{sw}}$ | $a$ |

![Form 0 two-creation difference mask](figures/form0_masking.svg)

*Figure 2.* Bipartite action of the Form 0 family $\mathcal{F}_0 = \{T_{\text{id}}, T_{\text{sw}}\}$ on $\mathcal{M} = \mathcal{C} = \{a, b\}$. Every single public output receives exactly one edge from $a$ and one edge from $b$ under distinct candidate laws.

**Proposition 1 (Single-Use Ciphertext-Only Possibilistic Masking Without Geometry).** Under Axioms 2, 3, 6, and 7 together with Postulate E (and hence in particular in the pre-geometric setting of Axiom 1):

1. *Exact reversibility for the insider:* Knowing the active Axiom 7 law $T \in \mathcal{F}_0$, applying $T$ twice recovers the message identically: $T(T(m)) = m$ for all $m \in \{a, b\}$ and $T \in \mathcal{F}_0$.

2. *Unconditional single-use ciphertext-only unrecoverability:* Under ciphertext-only access to a single public output $c \in \{a, b\}$ (with no other evaluations of $T$), every candidate message $m' \in \{a, b\}$ admits a unique compatible Axiom 7 law $T' \in \mathcal{F}_0$ such that $T'(m') = c$.

*Proof.* (1) $T_{\text{id}}$ fixes both creations, so $T_{\text{id}}(T_{\text{id}}(m)) = m$; $T_{\text{sw}}$ exchanges $a$ and $b$, so applying $T_{\text{sw}}$ twice restores $m$. (2) By Postulate E, before observing $c$, $\mathcal{O}_E$ regards all four $(m', T')$ rows of the table as possible. If $c = a$, both $(a, T_{\text{id}})$ and $(b, T_{\text{sw}})$ remain compatible; if $c = b$, both $(a, T_{\text{sw}})$ and $(b, T_{\text{id}})$ remain compatible. Thus, even if $\mathcal{O}_E$ inspects the entire table instantaneously with unlimited effort, $c$ alone rules out neither message. $\blacksquare$

Form 0 isolates the exact role of Postulate E. Both creations $a$ and $b$ and both candidate laws in $\mathcal{F}_0$ are public; the difference in what the authorized receiver and the outsider can infer comes entirely from whether the observer knows which Axiom 7 law is in force. It also shows directly how a two-symbol alphabet arises from distinguishable creations without assuming numerical bits.

At the same time, Form 0 immediately exposes the **law-reuse barrier**. If $\mathcal{O}_A$ reuses the same active Axiom 7 law $T \in \mathcal{F}_0$ to mask two messages $m_1, m_2$, then $c_1 = c_2 \iff m_1 = m_2$. For example, observing outputs $c_1 = a$ and $c_2 = b$ leaves both message sequences $(a, b)$ and $(b, a)$ possible (and both $T_{\text{id}}$ and $T_{\text{sw}}$ possible)—so neither message nor active law is uniquely determined—yet $\mathcal{O}_E$ learns with certainty that $m_1 \neq m_2$. Maintaining unconditional unrecoverability across multiple messages requires an unconstrained supply of independent private choices (for instance, an independent selection from $\mathcal{F}_0$ per message, even if packaged formally as a single indexed tuple over a fixed message horizon). Moving beyond single-use masking to rich message spaces and fixed chains of Axiom 7 laws reused across messages motivates introducing comparative dissimilarity (Section 4) and bounded sequential evaluation (Section 5).

## 4. Constructive Synthetic Space Without Numbers

To obtain Euclidean geometry and proportions without assuming numbers, coordinates, or an uncreated continuum of points, we reconstruct the primitives of synthetic geometry from Axiom 4 ($\prec$), with Axiom 5 governing how new differences rank at creation and Axiom 6 enabling the observer to vary differences across constructed loci. We separate what follows from Axioms 2–5 and Section 2.1 from the Euclidean plane rules, minimal generation, and Archimedean comparability that specify the observer's generated domain.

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

for the closed ball and sphere centered at $a$ with radius congruent to $s$. By No Self-Difference, $D(a; a) = \{a\}$, while for any $b \neq a$, both $a$ and $b$ belong to $D(a; b)$.

![Closed dissimilarity ball and boundary sphere](figures/dissimilarity_ball_sphere.svg)

*Figure 3.* Closed dissimilarity ball $D(a; b)$ and boundary sphere $S(a; b)$ defined purely from comparative dissimilarity $\prec$ and congruence $\equiv$, partitioning creations into interior ($x_1$), boundary ($x_2$), and exterior ($x_3$) points.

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

*Proof.* (1) Since $D(a; a) = \{a\}$ and $(c, a) \preceq (c, a)$ implies $a \in D(c; a)$, we have $D(a; a) \cap D(c; a) = \{a\}$. The second identity is symmetric. (2) Immediate from symmetry of set intersection. (3) If $B(a, b, a)$, then $D(a; b) = \{b\}$. Since $(a, a) \preceq (a, b)$ always gives $a \in D(a; b)$, it follows that $a = b$. Conversely, $D(a; a) = \{a\}$. (4) Suppose for contradiction that $(a, c) \preceq (a, b)$. Then $c \in D(a; b)$. By No Self-Difference, $(c, c) \preceq (c, b)$, so $c \in D(c; b)$ as well. Hence $c \in D(a; b) \cap D(c; b) = \{b\}$, forcing $c = b$, a contradiction. Because $\preceq$ is a total preorder (Section 2.1), it follows that $(a, b) \prec (a, c)$. $\blacksquare$

In Euclidean space, for any $b \notin \{a, c\}$, the intersection $D(a; b) \cap D(c; b)$ collapses to $\{b\}$ if and only if the two spheres $S(a; b)$ and $S(c; b)$ are externally tangent at $b$—which occurs precisely when $b$ lies strictly between $a$ and $c$ on the straight segment $\overline{ac}$ (at the endpoints $b = a$ or $b = c$, one of the two balls degenerates to $\{b\}$ itself).

![Metric-free betweenness via external tangency of dissimilarity balls](figures/betweenness_tangent.svg)

*Figure 4.* Betweenness $B(a, b, c)$ characterized by external tangency of the closed dissimilarity balls $D(a; b)$ and $D(c; b)$ at the unique common point $b$.

![Failure of betweenness when dissimilarity balls overlap](figures/betweenness_overlap.svg)

*Figure 5.* Non-betweenness ($\neg B(a, b, c)$): when $b$ lies off segment $\overline{ac}$, $D(a; b)$ and $D(c; b)$ intersect in a lens containing both $b$ and its reflection $b'$ across $L(a, c)$.

### 4.3 Constructive Euclidean Closure, Minimal Generation, and Archimedean Comparability

**Finite realization of comparison tables.** Given a nonempty finite set of labels and a ranking of its pairs satisfying Section 2.1, the observer can realize the table one creation at a time. Use Axiom 2 to create the first point. Its only pair is a self-pair. At each subsequent creation, use Axiom 5 to rank all pairs involving the new label as prescribed by the table. The restriction of the table to the earlier labels agrees with all comparisons already chosen. After the last creation every comparison agrees with the table.

In particular, starting with distinct $a,b$, create $c$ with $ac \equiv bc \equiv ab$. This gives an equilateral seed. None of the three points lies between the other two, since Proposition 2(4) would then require one side to rank strictly below another.

One choice also gives a straight ruler. The observer creates an origin and successive endpoints under Axiom 2 and chooses the rankings of their differences under Axiom 5. To exhibit a coherent choice for every finite stage, the proof assigns each endpoint a tally of the extensions made up to its creation. It ranks an interval by the number of extensions between its endpoints. Each new endpoint therefore preserves every earlier comparison, consecutive intervals tie, and Definition 1 agrees with the order of the endpoints along the chain. Given the endpoints of two intervals, the observer can inspect their differences directly under Axiom 4.

The same bookkeeping verifies bisection. In the proof, doubling each old tally preserves the rankings. The sum of the two original endpoint tallies then specifies the midpoint in the refined scale. If that position already has a creation, it serves as the midpoint. Otherwise Axioms 2 and 5 allow a fresh creation with the prescribed rankings. In either case it is the unique point between the endpoints whose two half-intervals tie. [Lean ruler proof](lean/RelationalCrypto/Models/Ruler.lean) · [Lean midpoint proof](lean/RelationalCrypto/Models/RulerGrid.lean)

A different choice illustrates why Definition 1 specifies a domain. Start with just two distinct points $a,c$ and create $b$ with $ab \equiv bc$ and $(a,b) \prec (a,c)$. Then $D(a;b)=\{a,b\}$ and $D(c;b)=\{c,b\}$, so $b$ is the unique equidifferent point between $a$ and $c$. Now create $d$ with $ad \equiv ab$, $cd \equiv cb$, and $bd \equiv ab$. Both balls now contain $d$ as well as $b$. Every old pair keeps its rank relative to every other old pair, yet $B(a,b,c)$ ceases to hold.

The **equidifferent (discrete-metric) counterexample** is another choice available at every creation. On a domain $\mathcal{P}$ with at least three distinct creations, declare $(x, x) \prec (y, z)$ whenever $y \neq z$, and declare all pairs of distinct creations equidifferent ($xy \equiv zw$ for all $x \neq y$ and $z \neq w$). Every condition of Section 2.1 is satisfied. Yet for any three distinct creations $a, b, c$, we have $D(a; b) = \mathcal{P}$ and $D(c; b) = \mathcal{P}$, so $D(a; b) \cap D(c; b) = \mathcal{P} \neq \{b\}$. No point lies strictly between two distinct points, so a segment with distinct endpoints has no midpoint. The degenerate segment still has $\mu(a,a)=a$.

To exhibit a planar extension of these rankings, the proof represents each creation by a pair of signed mark records relative to the two sides of the equilateral seed. Each signed record has two lists of marks, for opposite contributions, and a nonempty denominator list. Copying and cancelling blocks implements addition, multiplication, reciprocal of a nonzero record, strict comparison, and equality. For two points, let $u,v$ denote the differences of their respective records. The record for $u^2+uv+v^2$ specifies the ranking the observer can choose under Axiom 5. These symbols abbreviate operations on marks. On the original ruler this rule preserves every comparison. Turning a displacement $(u,v)$ into $(-v,u+v)$ and placing the tip on the same base makes both new arms tie the base. [Lean construction and comparison proofs](lean/RelationalCrypto/Models/MarkedPlane.lean)

The proof represents an element of a square root extension by a pair of earlier records. The sign of such a record is decidable by comparisons in the preceding stage, down to cancellation of marks. Each intersection instruction below takes previously created points as input. It solves a linear or quadratic relation on their records, reuses an existing creation at each matching position, and creates a point for each remaining result. In the real interpretation of the equilateral frame, the returned creations are exactly the common points of the specified loci. Finite runs from the equilateral seed reach exactly its least closure under the three operations. The same proof applies after any finite setup for which the observer has constructed the records. A public setup point acquires its position by such a construction. Communicating a point or a request to construct one uses the shared creations and the exact position specification of Section 3. The coordinates in (3) describe the constructed point. [Intersection procedures](lean/RelationalCrypto/Observer/Intersections.lean) · [Lean proof of exact generation](lean/RelationalCrypto/Models/GeneratedPlane.lean)

A sender can describe any such position by a finite ordered presentation of two distinguished frame creations. One serves as a mark and the other separates groups of marks. The groups describe the finite square-root extensions and the two final records along the ordered frame directions. A recipient can read this description using its own marks, reproduce the exact point, and preserve the rankings of all its existing creations. Several descriptions can give the same position. To keep private intermediate choices out of the public presentation, the sender tests descriptions in a fixed public order, shortest first, and sends the first match. Every reachable point has a finite description, so the search terminates as soon as it finds a match. The resulting sequence depends only on the output position in the shared frame. This is a construction for exact communication. Its search cost can be large. [Lean encoding of public creations](lean/RelationalCrypto/Observer/PositionMessage.lean) · [Lean proof of exact exchange](lean/RelationalCrypto/Models/PositionRecord.lean)

From congruence ($\equiv$) and betweenness ($B$), define the standard Euclidean loci:

* **Collinearity:** Three creations $a, b, c$ are collinear if $B(a, b, c) \lor B(b, c, a) \lor B(c, a, b)$. Two distinct points $a \neq b$ determine a **line** $L(a, b)$ consisting of all points collinear with $a$ and $b$, a **closed segment** $\overline{ab} = \{x \mid B(a, x, b)\}$, and a **ray** $\overrightarrow{ab} = \{x \mid B(a, x, b) \lor B(a, b, x)\}$.

* **Midpoints and Perpendicular Bisectors:** The **bisector locus** of $a \neq b$ is $H(a, b) = \{x \in \mathcal{P} \mid xa \equiv xb\}$. Its intersection with $\overline{ab}$ (when unique) is the **midpoint** $\mu(a, b)$ (with the convention $\mu(a, a) = a$). A line $L'$ is **perpendicular** to $L(a, b)$ at $\mu(a, b)$ if every point of $L'$ belongs to $H(a, b)$.

* **Planes and Parallelism:** Given three non-collinear points $a, b, c$, the plane $\Pi(a, b, c)$ is generated by all lines meeting two sides of $\triangle abc$ at distinct points. In the generated plane, every point lies on a line through one vertex and a distinct point on the opposite closed side. [Lean proof](lean/RelationalCrypto/Models/TrianglePlane.lean) Two coplanar lines are **parallel** ($L_1 \parallel L_2$) if they are identical or share no point.

![Equilateral seed, perpendicular bisector, and midpoint](figures/equilateral_seed_and_bisector.svg)

*Figure 6.* Equilateral seed $S_0 = \{o, e_1, e_2\}$ with congruent sides and compass circles $S(o; e_1)$ and $S(e_1; o)$, whose intersections $e_2, e_2'$ generate the perpendicular bisector $H(o, e_1)$ and midpoint $\mu(o, e_1)$.

We separate what is already derived from Axioms 2–5 and Section 2.1, what characterizes classical two-dimensional Euclidean geometry with circle-intersection closure (Tarski and Givant, 1999; cf. Beeson, 2015, for intuitionistic constructive variants), and how explicit finite-output compass-and-straightedge operations pin down the observer's countable constructible plane without uncreated transcendental points. Throughout, our metatheory uses classical logic (as in the trichotomy and proof by contradiction in Proposition 2(4)).

1. **Already derived from Axioms 2–4 and Section 2.1 (with Definition 1):** Reflexivity ($ab \equiv ba$), transitivity of congruence, identity of congruence ($ab \equiv cc \implies a = b$), and identity of betweenness ($B(a, b, a) \implies a = b$, Proposition 2(3)).

2. **Ambient Archimedean Euclidean rules:** Consider a classical two-dimensional Archimedean Euclidean model $\mathcal{E}$ satisfying the standard Tarski axioms with circle-intersection closure:

   * *Segment construction:* Given $a, b, c, d \in \mathcal{E}$, there exists $x \in \mathcal{E}$ with $B(a, b, x)$ and $bx \equiv cd$.

   * *Five-segment congruence:* If $a \neq b$, $B(a, b, c)$, $B(a', b', c')$, $ab \equiv a'b'$, $bc \equiv b'c'$, $ad \equiv a'd'$, and $bd \equiv b'd'$, then $cd \equiv c'd'$.

   * *Inner Pasch rule:* If $B(a, p, c)$ and $B(b, q, c)$, there exists $x \in \mathcal{E}$ with $B(p, x, b)$ and $B(q, x, a)$.

   * *Two-dimensionality ($d = 2$):* There exist three non-collinear points, and any three points equidistant from two distinct points $a \neq b$ are collinear.

   * *Euclid's parallel rule:* Given a line $L$ and a point $p \notin L$, there is at most one line through $p$ parallel to $L$.

   * *Line–circle and circle–circle intersection closure:* Whenever a segment $\overline{pq}$ (or a circle $C_1$) contains one point strictly inside a dissimilarity ball $D(o; s)$ and one point strictly outside $D(o; s)$, it meets the boundary circle $S(o; s)$.

   * *Archimedean (Eudoxean) comparability:* For any $a, b, c, d \in \mathcal{E}$ with $a \neq b$ and $c \neq d$, concatenating finitely many congruent copies of $\overline{ab}$ end-to-end along ray $\overrightarrow{cd}$ eventually produces a point $p$ with $B(c, d, p)$ (no nonzero difference is infinitely larger than another).

   By Tarski's classical representation theorem for elementary Euclidean geometry with circle-intersection closure (Tarski, 1959, Theorem 6; Tarski and Givant, 1999), any model of the first six rules is coordinatized over a Euclidean ordered field $K$ (an ordered field closed under positive square roots). Archimedean comparability forces $K$ to be Archimedean, so $K$ embeds uniquely as an ordered subfield of $\mathbb{R}$, and $\mathcal{E}$ embeds (up to uniform scaling of a reference segment) into $\mathbb{R}^2$.

3. **Explicit Finite-Output Generation of the Constructible Plane $\Pi$:** Existential axioms alone do not specify a unique "least" generated domain because degenerate hypotheses can admit infinitely many witnesses (for instance, in segment construction with $a = b$, Proposition 2(1) yields $B(a, a, x)$ for every point $x$ on the circle $S(a; \overline{cd})$, so closing under *all* witnesses would pull in an entire uncountable circle in one step, whereas picking a single witness requires an explicit selection rule). To match Axiom 2 (no uncreated points) unambiguously inside an ambient Archimedean Euclidean model $\mathcal{E}$ while ensuring all candidate secret laws under Postulate E share a single common public message space, realize the equilateral seed above as $S_0 = \{o, e_1, e_2\} \subset \mathcal{E}$ ($o e_1 \equiv o e_2 \equiv e_1 e_2$, all distinct), perform any finite sequence of public setup constructions using these records, let $S_{\text{pub}}$ consist of their designated outputs, and define the observer's common public plane $\Pi \subseteq \mathcal{E}$ as the **least** subset containing $S_0 \cup S_{\text{pub}}$ closed under the following three **finite-output compass-and-straightedge operations** applied to previously constructed points (requiring $a \neq b$ to define a line $L(a, b)$ and $p \neq q$ to define a circle $S(o; \overline{pq})$):

   * *Line–line intersection:* Given two distinct non-parallel lines $L(a, b)$ and $L(c, d)$, include their unique intersection point.

   * *Line–circle intersection:* Given a line $L(a, b)$ and a circle $S(o; \overline{pq})$, whenever $L(a, b) \cap S(o; \overline{pq}) \neq \emptyset$, include every point of that intersection (one point at tangency, or two distinct points at a transverse crossing).

   * *Circle–circle intersection:* Given two distinct circles $S(o_1; \overline{p_1 q_1})$ and $S(o_2; \overline{p_2 q_2})$ (meaning $o_1 \neq o_2$ or $\overline{p_1 q_1} \not\equiv \overline{p_2 q_2}$), whenever their intersection is nonempty, include every point of that intersection (one point at tangency, or two distinct points at a transverse crossing).

   These three operations use the ambient lines and circles. Because each operation adds at most two uniquely determined points per finite tuple of already-posited points, $\Pi$ is uniquely defined, countable, and coordinatized over the smallest Euclidean subfield $K_0 = \mathbb{Q}^{\text{eucl}}(S_{\text{pub}}) \subseteq \mathbb{R}$ generated by the coordinates of $S_{\text{pub}}$ relative to $S_0$ (in particular, $K_0 = \mathbb{Q}^{\text{eucl}}$ when $S_{\text{pub}} = \emptyset$). [Lean characterization of the coordinate field](lean/RelationalCrypto/Models/CoordinateField.lean) Every private geometric parameter indexing an Axiom 7 law in Sections 6–7 (such as a displacement point $k$ or interior anchors $k_a, k_b, \dots$) is chosen from within this fixed common plane $\Pi$—so every choice of secret law under Postulate E gives the same publicly constructible positions, while still hiding which points of $\Pi$ index the active law.

   In subsequent sections Definition 1 uses all of $\Pi$. Its betweenness agrees with ambient betweenness on points of $\Pi$. The observer can test this betweenness on three created points by checking collinearity in its records and comparing each distance to the middle point with the distance between the endpoints. [Lean equivalence with Euclidean betweenness](lean/RelationalCrypto/Models/PlaneGeometry.lean) An ambient singleton intersection of the two balls remains a singleton in $\Pi$ because it contains $b$. Conversely, suppose $b$ is off the ambient segment from $a$ to $c$. If $a=c$, then $a$ is a second common point. If $a,b,c$ are collinear with $a\ne c$, the endpoint nearer to $b$ lies in both balls. Otherwise the two circles centered at $a$ and $c$ through $b$ meet again at the reflection of $b$ across $L(a,c)$. Circle–circle closure includes that second point in $\Pi$, so the intersection there also fails to be a singleton.

   These facts give the Euclidean rules in (2) for $\Pi$. [Lean proofs of the Euclidean rules](lean/RelationalCrypto/Models/PlaneAxioms.lean) · [Lean proofs of incidence and parallelism](lean/RelationalCrypto/Models/PlaneIncidence.lean) Five-segment congruence and the dimension bound follow from agreement with ambient betweenness and congruence. The seed supplies three non-collinear points, and line–line closure gives the ambient parallelism relation. Archimedean comparability follows because each of the finitely many segment transports required in $\mathcal{E}$ can be performed in $\Pi$ by the segment construction below. Line–circle and circle–circle crossing closure follow immediately from the second and third operations (without requiring Dedekind completeness or non-quadratic roots). For *segment construction* on $a, b, c, d \in \Pi$, take $x = b$ if $c = d$, take the unique point of $L(a, b) \cap S(b; \overline{cd}) \subset \Pi$ satisfying $B(a, b, x)$ if $a \neq b$ and $c \neq d$, and if $a = b$ and $c \neq d$, pick any posited $u \in \Pi \setminus \{a\}$ (available from $S_0$) and take either point of $L(a, u) \cap S(a; \overline{cd}) \subset \Pi$. For *inner Pasch* on $B(a, p, c)$ and $B(b, q, c)$, either the configuration is degenerate (so an existing vertex or $p$ or $q$ in $\Pi$ witnesses $x$) or $L(p, b)$ and $L(q, a)$ are distinct non-parallel lines whose unique intersection lies in $\Pi$ by the first operation.

Because the Euclidean representation theorem governs $(B, \equiv)$ while our observer starts with a primitive comparison $\prec$ on *all* pairs, we verify directly that $\prec$ agrees identically with synthetic segment transport and hence with standard Euclidean distance under the embedding of $\Pi$ into $\mathbb{R}^2$.

**Proposition 3 (Order–Transport Compatibility).** Under Axioms 2–4, Section 2.1, Definition 1, and the constructive Euclidean plane rules above, let $a, b, c, d \in \Pi$ with $c \neq d$, and let $b'$ be the unique point on ray $\overrightarrow{cd}$ satisfying $cb' \equiv ab$. Then

$$
(a, b) \prec (c, d) \iff \bigl(B(c, b', d) \land b' \neq d\bigr).
$$

(When $c = d$, No Self-Difference gives $\neg((a, b) \prec (c, c))$ immediately.)

*Proof.* Because $b' \in \overrightarrow{cd}$, either $B(c, b', d)$ or $B(c, d, b')$.

* If $B(c, b', d)$ and $b' \neq d$, then Proposition 2(4) yields $(c, b') \prec (c, d)$. Since $ab \equiv cb'$, substitution of congruent pairs inside $\prec$ (Section 2.1) yields $(a, b) \prec (c, d)$.

* If $b' = d$, then $ab \equiv cd$, so $\neg((a, b) \prec (c, d))$.

* If $B(c, d, b')$ and $b' \neq d$, then Proposition 2(4) yields $(c, d) \prec (c, b')$, whence $(c, d) \prec (a, b)$ by congruence substitution and therefore $\neg((a, b) \prec (c, d))$ by asymmetry.

Hence $(a, b) \prec (c, d)$ holds if and only if $B(c, b', d) \land b' \neq d$. $\blacksquare$

![Order-transport compatibility via segment transfer](figures/order_transport.svg)

*Figure 7.* Order–transport compatibility (Proposition 3): transferring segment $\overline{ab}$ onto ray $\overrightarrow{cd}$ via $S(c; \overline{ab})$ locates $b'$ with $cb' \equiv ab$, so $(a, b) \prec (c, d)$ holds if and only if $b'$ lies strictly between $c$ and $d$.

Sending the sides of the equilateral seed to unit vectors at an angle of $60^\circ$ embeds the generated plane $\Pi$ in $\mathbb{R}^2$. In this embedding, the observer's strict order on pairs agrees in both directions with strict comparison of Euclidean distances, and Proposition 3 gives the same order by segment transport. [Lean embedding and countability proofs](lean/RelationalCrypto/Models/EuclideanPlane.lean) **Crucially, this embedding into $\mathbb{R}^2$ is strictly an external analytical lens** used in the author's proofs (covering-plane lifts in Section 6.3, Lipschitz bounds and tangent linearizations in Section 7.1): $\mathcal{O}$ itself manipulates only finitely posited points and qualitative relations inside $\Pi$, with circles and disks denoting potential loci where compass constructions may posit creations on demand.

**Product Dissimilarity on Multi-Creation States.** When a state consists of an ordered tuple of points on component loci—such as $(x, y) \in C_1 \times C_2$ in Section 6.3—the observer compares state differences purely via Axiom 4 using the **maximum component dissimilarity**: given $(x_1, y_1)$ and $(x_2, y_2)$, define their product dissimilarity to be the larger (under $\preceq$) of $(x_1, x_2)$ and $(y_1, y_2)$. A closed product dissimilarity neighborhood of radius segment $\varepsilon$ around $(x', y')$ is therefore exactly $(D(x'; \varepsilon) \cap C_1) \times (D(y'; \varepsilon) \cap C_2)$, matching the product neighborhoods used in Section 7.1.

### 4.4 Proportions and Scaling Without Arithmetic

Constructive Euclidean geometry supports two number-free notions of proportion (Euclid, *Elements*, Books V and VI):

1. **Eudoxean Comparison (Euclid, Book V):** Given a segment $\overline{ab}$ and a ray starting at $o$, $\mathcal{O}$ constructs finitely iterated congruent extensions $p_0 = o, p_1, p_2, \dots$ along the ray such that $B(p_i, p_{i+1}, p_{i+2})$ and $p_i p_{i+1} \equiv ab$. Comparing two such finite chains along a common ray yields a single comparison between multiples without numerical division; Eudoxean *equality* of two ratios (Euclid, *Elements*, Book V, Definition 5) requires matching order across *every* pair of positive multiplicities, whereas the Thalesian parallel-line test below gives $\mathcal{O}$ a finite procedure for deciding equality of ratios directly.

2. **Thalesian Proportion and Homothety (Euclid, Book VI):** Given two non-collinear rays $R_1, R_2$ emanating from an origin $o$, with points $a, b \in R_1 \setminus \{o\}$ and $c, d \in R_2 \setminus \{o\}$, the differences stand in equal proportion, written

   $$
   (o, a) : (o, b) :: (o, c) : (o, d),
   $$

   if and only if the connecting lines are parallel: $L(a, c) \parallel L(b, d)$.

For constructed segments, the finite comparison of signed mark records agrees with the Eudoxean test even for incommensurable lengths. On the two rays above the parallel-line test gives the same answer. Two lines with different directions have a unique crossing in the constructible domain, even when the observer has yet to create that crossing. [Lean proofs for equimultiples and Thalesian proportion](lean/RelationalCrypto/Models/Proportions.lean)

This yields **geometric stretching (homothety)** purely by straightedge parallelism: fixing a center $o$ and a reference scaling pair $(u, v)$ on a ray $R_0$, any point $x \notin L(o, u)$ is scaled to $x'$ by drawing the line through $v$ parallel to $L(u, x)$ and intersecting it with ray $\overrightarrow{ox}$ (if $x \in L(o, u) \setminus \{o\}$, one first scales an auxiliary point $w \notin L(o, u)$ to $w'$ using $(u, v)$, and then scales $x$ using $(w, w')$; the center $o$ itself remains fixed). [Lean proof of the parallel-line construction](lean/RelationalCrypto/Models/PlaneConstructions.lean)

![Thalesian proportion and homothety by parallel lines](figures/thalesian_homothety.svg)

*Figure 8.* Thalesian proportion and homothety without arithmetic: given center $o$ and reference pair $(u, v)$ on $R_0$, the line through $v$ parallel to $L(u, x)$ intersects $\overrightarrow{ox}$ at $x'$.

## 5. Relational Time, Bounded Evaluation, and Geometric Security

Axioms 1–6 and constructive Euclidean generation yield synthetic space and the capacity to vary differences. We now specify an oscillator using Axioms 6–7, examine a geometric model of a persistent time witness, represent finite inspection counts on a ruler, align oracle evaluation schedules with observable transcripts under Postulate B to formulate a testable bounded-work secrecy definition, and establish the core geometric security and collapse criteria.

### 5.1 The Elementary Oscillator, Its Witness, and Inspection Work

Use the equilateral frame $A,B,C$ constructed in Section 4.3. Create a fixed point $K$ strictly between $A$ and $C$, closer to $A$. The two differences $AK$ and $KC$ specify both turns of the clock hand $\omega$ on $AB$. At the first turn, $A\omega\equiv AK$ and $B\omega\equiv KC$. At the other, $A\omega\equiv KC$ and $B\omega\equiv AK$. Since $AB\equiv AC$, each pair of ties specifies a unique position on the base. Under Axioms 6–7 the hand can vary along the segment between these positions, reversing at each turn. Write $\alpha$ and $\beta$ for the two turns. The frame and $K$ remain fixed as the hand moves. [Lean proof that the fixed differences determine both turns](lean/RelationalCrypto/Models/PersistentWitness.lean)

**Proposed time witness.** Create a point $W$ on the line through $C$ parallel to $AB$. The frame distinguishes the two sides of $C$ on this line. On one side $BW\prec AW$, and on the other $AW\prec BW$. Choose the first side and start $W$ where $CW\equiv AB$. Throughout the motion require $AB\preceq CW$. These conditions specify the permitted part of the line entirely by the comparisons and incidence relations of Section 4.3.

Create an auxiliary point $G$ and keep $C$ midway between $W$ and $G$, so $CG\equiv CW$. The proposed coupling has two parts. While $A\omega$ increases, hold the difference $\omega W$ fixed. While $A\omega$ decreases, hold the difference $\omega G$ fixed. On the first leg, the unique position preserving $\omega W$ on the permitted part of the line carries $W$ along with the hand. On the return leg, $G$ moves back with the hand. Since $C$ stays midway between $G$ and $W$, this again carries $W$ farther from $C$. The law refers to the same creations throughout each leg. It requires no inspection of a past position. In the geometric model the witness travels as far as the hand on either leg. Subdividing a leg gives the same final position, and each genuine movement strictly increases the modeled separation $CW$. [Lean proof of the held differences and nonreturn](lean/RelationalCrypto/Models/PersistentWitness.lean)

**Rules that depend on the witness.** In the generated plane the position of $G$ is uniquely determined by $C$ and $W$. Another point $F$ can stay between $C$ and $W$ with $CF\equiv FW$. Both rules hold simultaneously with the clock law, and the frame and moving points have a single coherent ranking of their differences. Neither follower needs to read the clock phase or count its swings. [Lean proof of joint consistency and uniqueness](lean/RelationalCrypto/Models/PersistentWitness.lean)

**What the observer can read.** In the Lean example, consider the third and fourth returns of the hand. The modeled positions of $W$ differ, yet every strict comparison and every equality of differences among the eight clock creations has the same answer at these two returns. This includes comparisons involving $F$ and $G$. Even an observer who inspects every pair of differences at one of these instants cannot tell which return it is. More generally, a fixed finite set of creations admits only finitely many tables of comparison answers. Reading the exact position of $W$ from the coordinates used in the proof would grant the observer an operation beyond Axiom 4. A construction that uses additional reference creations to distinguish specified stages must show how those references are placed and which comparison distinguishes the stages. [Lean counterexample for the clock's complete comparison table](lean/RelationalCrypto/Models/PersistentWitness.lean)

**Measuring inspection work.** A finite run has a definite sequence of inspections whether anyone measures it or keeps a record. To represent its work geometrically, use $C$ as the origin $o_\tau$ of a ruler parallel to $AB$, directed from $A$ toward $B$. Throughout the cost analysis, $R_\tau$ denotes this ruler direction and $\tau_{\max}$ denotes a ruler endpoint representing an inspection budget. With only its origin marked, the ruler has no intervals. Each time the observer extends it, the observer creates a new endpoint $\tau'$ farther along the ray and chooses its rankings so that $\tau\tau'\equiv AB$, where $\tau$ is the preceding endpoint. Each interval between consecutive ruler points can then represent one inspection. At every finite stage the ruler has exactly as many such intervals as extensions the observer has made. A run can perform more inspections than a given ruler can represent, or proceed without anyone constructing a ruler at all. [Lean construction of finite rulers](lean/RelationalCrypto/Models/Ruler.lean)

![Two states of the oscillator and equal steps on the witness ruler](figures/clock_oscillator_witness_ray.svg)

*Figure 9.* The hand alternates between $\alpha$ and $\beta$. The marks belong to the inspection ruler, where one interval congruent to $AB$ represents one complete cycle. The distance $W$ travels in that cycle depends on the placement of $K$.

One full oscillator cycle can illustrate one inspection. The observer can perform the inspection without operating an oscillator, creating an endpoint, or reading a clock. If it chooses to ask whether $(A,\omega)\prec(B,\omega)$, that phase reading is itself one ordinary difference inspection. [Lean proof for execution with and without a ruler](lean/RelationalCrypto/Observer/Inspection.lean)

For every observer, one inspection comparing two differences costs one **witness tick**. The observer may ask whether $(a,b)\prec(c,d)$ or whether $ab\equiv cd$. Either question costs one tick. Axiom 3 already distinguishes separately created entities. Knowing that $a\ne b$ from their creation requires zero difference inspections, as does recognizing the same given creation twice. By contrast, even when $a,b,c,d$ are four distinct creations, $ab$ and $cd$ can be the same difference. For example, given a candidate point $x$, the observer can test membership in $S(o;\overline{pq})$ in one tick by asking whether $ox\equiv pq$. Section 2.1 characterizes when the answer is true.

The geometric schedules below use lines, circles, and their finite intersections as shorthand in the plane of Section 4.3. A circle $S(o;\overline{pq})$ specifies the condition $ox\equiv pq$ on a point $x$. To return the points common to two circles, an observer procedure must find existing points or create new ones under Axioms 2 and 5 with rankings consistent with the chosen plane. Its correctness proof must show that it returns every intersection point. The cost includes every inspection that procedure executes, including any checks to select a particular intersection. Section 4.3 proves that its construction returns all common points. For a finite presentation of candidate creations, one can first test each candidate against the first circle and test it against the second only if it passes. This uses one equality inspection per candidate and one more per candidate on the first circle. The same count holds when either condition is membership in a perpendicular bisector, tested by comparing the two differences from its defining points. Producing any missing intersection points is a separate part of the cost. [Lean proof for the candidate tests](lean/RelationalCrypto/Models/SwingInspections.lean)

**Evaluation Schedules and Oracle Query Cost.** For an implemented family member $T\in\mathcal F$, let $\mathcal S_T$ specify the procedure its oracle executes on a forward call, with a corresponding procedure $\mathcal S_{T^{-1}}$ for an inverse call when available. The cost of a completed call includes each inspection the oracle executed, including those inside geometric constructions. An observer who obtains the same answer by another permitted procedure counts the inspections that procedure executes.

If the number of inspections per forward or inverse call is proved to be public and constant across inputs and laws, the call type determines its witness cost. For Forms III and IV such a proof is still needed. The oracle experiment in Section 5.3 explicitly includes elapsed work in the public transcript $\mathcal{T}$. This specifies what the caller learns. The number of inspections an oracle performed, by itself, gives the caller no observation. A bounded-work claim reads the transcript through a specified inspection budget represented by $\tau_{\max}$. If a call is still in progress there, the transcript includes the query, elapsed ticks, and frame changes visible so far. Its answer enters the transcript when the call completes. An answer returned exactly at $\tau_{\max}$ is included.

**Definition 2 (Relational Duration Comparison).** Represent two finite runs $\Pi_1,\Pi_2$ on a common ruler with respective endpoints $\tau_1,\tau_2$. Run $\Pi_1$ takes strictly less relational time in the inspection metric exactly when $\tau_1$ lies between $o_\tau$ and $\tau_2$ and differs from $\tau_2$.

$$
\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.
$$

For any two finite runs, a common ruler long enough to represent both can be constructed. On it, the condition above holds exactly when the first run executed fewer inspections than the second. If the endpoints have been constructed, the observer can also decide their order by comparing the two differences from the origin under Axiom 4. Successive equal extensions illustrate linear growth. Successive doublings by the Thalesian construction illustrate exponential growth. [Lean proof of the finite-run correspondence](lean/RelationalCrypto/EvaluationCost.lean)

![Comparison of inspection work by betweenness on the ruler](figures/relational_duration_comparison.svg)

*Figure 10.* Relational duration comparison (Definition 2): process $\Pi_1$ takes strictly less relational time than $\Pi_2$ ($\Pi_1 \prec_{\text{time}} \Pi_2$) if and only if its terminal ruler endpoint $\tau_1$ satisfies $B(o_\tau, \tau_1, \tau_2)$ and $\tau_1 \neq \tau_2$ along $R_\tau$.

### 5.2 Law Reuse and Postulate B

Form 0 (Section 3.2) showed that single-use ciphertext-only possibilistic unrecoverability requires only Postulate E, with no resource bound. When a fixed Axiom 7 law—or a fixed finite chain of Axiom 7 laws $T = R_m \circ \dots \circ R_1$—is reused across multiple messages, what leaks depends on what the outsider is trying to learn: in Form 0, observing outputs $a, b$ under a reused law exposes $m_1 \neq m_2$ while still leaving both possible values of the first message compatible with the entire observation, even under unlimited effort. In richer geometric families, sufficiently many observations can likewise determine specific plaintext relations or sharply constrain the compatible laws in $\mathcal{F}$. Note that when a geometric family indexes its Axiom 7 laws by constructed points in $\Pi$, our framework does not assign a storage cost to an individual point (Section 5.1 counts inspections); the structural contrast between single-use masking (Section 6.1) and multi-use geometric ciphers (Section 6.3) is strictly whether authorized observers must draw an unconstrained supply of independent private choices across messages or can reuse a fixed finite chain of Axiom 7 laws across messages.

Reuse can reveal some plaintext relations while leaving others undetermined. Postulate B lets us ask a further, purely possibilistic question: once ciphertext observations logically determine a hidden plaintext relation across $\mathcal{F}$, how much relational work must any sound decision procedure expend to certify that relation?

* **Postulate B (Bounded Relational Evaluation):** Axiom 7 permits declaring a composed transformation $T = R_m \circ \dots \circ R_1$ as a coupled relational law. The cost is one tick for each inspection under Section 5.1 used to evaluate the law or deduce constraints from the public family $\mathcal F$. This includes inspections made by called procedures under the oracle accounting of Section 5.1. An adversary $\mathcal{O}_E$ executes a finite adaptive procedure starting from a designated finite set of public reference points $P_{\text{pub}} \subset \Pi$ (defining the seed frame, public loci, and family $\mathcal{F}$, with no secret-dependent precomputed points). For a bounded-work claim, fix a ruler endpoint $\tau_{\max} \in R_\tau$ and ask what the adversary can certify by that point.

A cryptographic **shortcut** (or collapse) is an alternative elementary procedure that computes $T(m)$, $T^{-1}(c)$, or a certified verdict on a hidden plaintext relation in substantially shorter witness length than executing the designated chain schedule step by step or searching the parameter space. Counting the inspections in one successful procedure gives an upper bound on the inspections needed for that instance. A worst-case lower bound must show that every procedure that correctly decides the relation on all admissible instances needs at least that many inspections on some instance under the stated access grade. For example, Theorem 1 shows how one geometric deduction can eliminate an entire infinite class of candidate laws in a fixed number of geometric instructions.

In Form 0 with a reused law, $c_1=c_2$ exactly when $m_1=m_2$. If the outputs presented are $a$ and $b$, the observer already knows they are distinct creations and hence that the messages differ. If $a$ is presented twice, the messages are equal. Both conclusions use the identities already observed and require zero difference inspections.

### 5.3 Possibilistic Secrecy Regimes, Formal Definitions, and Structural Invariants

The adversary $\mathcal{O}_E$ observes the ciphertext configurations themselves, alongside the public reference points $P_{\text{pub}}$ and any known pairs or public nonces supplied under its access grade. It can recognize the creations presented under Axiom 3, inspect strict order or equality of differences under Axiom 4, and observe any visible Axiom 6–7 variation or coupling. Each difference inspection executed costs one tick under Section 5.1. The access grade specifies which structural facts are supplied at the outset. Security is strictly directional: inspecting the complete web of relations on the **ciphertext** side must not allow $\mathcal{O}_E$ to recover target relations on the **plaintext** side. Because our ontology contains no external syntax, bit-parity, or semantics beyond Axioms 3–7, specifying security over plaintext Axioms 3, 4, and 7 relations defines the exact scope of perceptible plaintext structure without omitting hidden channels.

The intersection procedure in Section 4.3 uses the construction records of its inputs. Presenting a point and the finite public frame can give a receiver less information. For example, a sender can place a point at the first of three equal steps along the frame base, or at the first of five. Every identity and difference comparison among the point and the three frame vertices has the same answer in the two cases. After creation of the base midpoint, the sent point is closer to the midpoint than to the base origin in the first case only. In this example the sender can indicate the subdivision by presenting a record of marks for the equal steps. With the common base and its distinguished origin, the receiver can perform that subdivision and select its first endpoint. This supplies the context required by Section 3. [Lean proof for the two presentations](lean/RelationalCrypto/Models/PresentedPoint.lean)

All publicly presented creations used to specify a position, and any observable changes in the frame, belong to the transcript. Comparing two differences during reconstruction incurs the inspection cost of Section 5.1. The fixed-order presentation of Section 4.3 gives the same sequence of frame creations for the same position. More generally, for a claim that treats the public observation as the ciphertext position alone, the presentation must give the same observable information for the same output in the same public context across the candidate message–law pairs. If the choice of auxiliary creations reveals part of the encryption history, compatibility must also account for that observation.

#### Formalizing the Two Possibilistic Regimes

To keep quantifiers exact and make bounded-work secrecy testable, fix:

* a public family $\mathcal{F}$ of admissible Axiom 7 laws $T : \mathcal{M} \to \mathcal{C}$ (not necessarily bijective; each paired with its designated evaluation schedule $\mathcal{S}_T$, and $\mathcal{S}_{T^{-1}}$ when invertible) and finite public setup points $P_{\text{pub}}$,

* an adversarial access grade (ciphertext-only, known-pair, chosen-query, or chosen-inverse),

* an admissible set $\mathcal{I}$ of target plaintext tuples $\vec{m} = (m_a, m_b, \dots)$ (for example, distinct targets separated by at least a resolution segment $\delta$, or—for public-nonce unlinkability in Form IV—a domain containing both equal and unequal message pairs), and

* a Boolean target predicate $\Pi(\vec{m}) \in \{\text{true}, \text{false}\}$ expressing a specified Axiom 3 or Axiom 4 relation among the hidden plaintexts (or between hidden plaintexts and $P_{\text{pub}}$).

Let $\mathcal{A}$ be any adaptive procedure permitted under Postulate B, starting from the public reference points $P_{\text{pub}}$ and an initial transcript $\mathcal{T}_0$ consisting of the public presentations of the target ciphertexts $\vec{c} = T(\vec{m})$ (together with any public nonces and passively supplied known pairs $(m_i, T(m_i))$ permitted by the access grade, plus only those explicit structural facts—if any—specified by the access grade). During execution, $\mathcal{A}$ uses the identities of the creations it observes and inspects order or equality of differences, executes available constructions using the inspection accounting of Section 5.1, and issues allowed queries. Let $\mathcal{T}$ denote the **observable transcript** through the inspection budget under consideration, or the entire transcript for a completed run. It contains $\mathcal{T}_0$, the observer’s inspections and their answers, observable frame changes, the presentations of all queries issued and replies received by then, and the elapsed work made public for calls as specified in Section 5.1. A sound verdict at that point is a certified Boolean value, or $\bot$ for abstention. The observer can continue working after that point. Define the **compatible instance set**

$$
\mathcal{C}(\mathcal{T}) = \bigl\{\, (T', \vec{m}') \in \mathcal{F} \times \mathcal{I} \;\big|\; T'(\vec{m}') = \vec{c} \text{ and the instance matches the public presentations, known pairs, query responses, frame observations, and observable costs in } \mathcal{T} \,\bigr\},
$$

and let $\mathcal{F}(\mathcal{T}) = \{T' \in \mathcal{F} \mid \exists \vec{m}' \in \mathcal{I},\; (T', \vec{m}') \in \mathcal{C}(\mathcal{T})\}$ denote the corresponding projection onto compatible laws. Defining compatibility over pairs $(T', \vec{m}')$ handles both bijections (where each $T' \in \mathcal{F}(\mathcal{T})$ determines a unique $\vec{m}' = (T')^{-1}(\vec{c})$) and many-to-one maps (such as the half-space fold of Section 6.2) without ambiguity.

We say that $\mathcal{A}$ is **sound for $(\mathcal{F}, \mathcal{I}, \Pi)$** if, on every pair $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$, $\mathcal{A}$ never outputs the wrong Boolean value: whenever $\mathcal{A}$ outputs $v \in \{\text{true}, \text{false}\}$, we have $v = \Pi(\vec{m})$. Because $\mathcal{A}$'s execution depends solely on its complete observable transcript $\mathcal{T}$ (and $P_{\text{pub}}$), soundness across all $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ is **strictly equivalent** to requiring that $\mathcal{A}$ output $v \in \{\text{true}, \text{false}\}$ only when $\Pi(\vec{m}') = v$ holds identically for every $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$ (disallowing lucky guesses whenever rival compatible instances remain in $\mathcal{C}(\mathcal{T})$). Replaying the same answers reproduces the same later choices of an adaptive procedure. [Lean proof of transcript soundness](lean/RelationalCrypto/Observer/Transcript.lean)

**Definition 3 (Unconditional vs. Bounded-Work Possibilistic Secrecy).** Fix $(\mathcal{F}, \mathcal{I}, \Pi)$ and an access grade. For Regime 2 also fix a witness horizon $\tau_{\max} \in R_\tau$.

1. **Unconditional possibilistic unrecoverability (Regime 1):** For every admissible $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ and every transcript $\mathcal{T}$ obtainable under the access grade (even with unbounded witness length), both truth values of $\Pi(\vec{m}')$ occur across $(T', \vec{m}') \in \mathcal{C}(\mathcal{T})$. Hence *no* sound procedure can ever output a non-$\bot$ verdict on any admissible instance, regardless of effort.

2. **Bounded-work possibilistic secrecy (Regime 2, under Postulate B):** Requires **finite-work decidability**—there exists a single sound procedure $\mathcal{A}^*$ under the access grade (and respecting freshness on every admissible instance whenever the lower bound is restricted to fresh runs) that halts after finite, possibly instance-dependent witness length and outputs a Boolean verdict in $\{\text{true}, \text{false}\}$ on **every** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$—together with one of two explicit horizon-$\tau_{\max}$ lower-bound strengths:

   * *Worst-case bounded secrecy:* Every sound procedure $\mathcal{A}$ lacks a certified Boolean verdict by $\tau_{\max}$ on **at least one** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

   * *Uniform (all-instance) bounded secrecy:* Every sound procedure $\mathcal{A}$ lacks a certified Boolean verdict by $\tau_{\max}$ on **every** admissible instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

The two regimes are disjoint for any experiment with an admissible instance. Run the proposed finite-work decider on that instance. Its Boolean verdict would have to hold throughout its final transcript’s compatible set, where Regime 1 requires both truth values. If the admissible set is empty, the universal quantifiers in Regime 1 and the uniform version of Regime 2 are vacuous. [Lean proofs for the two regimes and query budgets](lean/RelationalCrypto/Models/Secrecy.lean) Note, however, that Regime 1 and Regime 2 do not exhaust all families: a predicate can be decidable on *part* of the ciphertext space and permanently undecidable on the rest (**partial unconditional unrecoverability**). For example, extend Form 0 to three public symbols $\{a, b, d\}$ with two candidate laws—the identity and the transposition swapping $a \leftrightarrow b$ while fixing $d$—under single-use ciphertext-only access and predicate $\Pi(m) \equiv (m = a)$:

| Observed ciphertext $c$ | Compatible plaintexts | Sound verdict on $m = a$ |
| :--- | :--- | :--- |
| $a$ or $b$ | $\{a, b\}$ | Both truth values remain possible ($\bot$) |
| $d$ | $\{d\}$ | $\text{false}$ |

Here Regime 1 fails (observing $d$ certifies $\text{false}$), and Regime 2 also fails (no finite work ever decides $m = a$ when $c \in \{a, b\}$), yet every sound procedure must abstain on at least one instance at *every* finite horizon. To avoid artificially excluding permanent partial ambiguity when stating operational secrecy requirements such as Principle 1 below, we refer simply to **worst-case** (respectively, **uniform**) **horizon-$\tau_{\max}$ abstention**—requiring every sound procedure within $\tau_{\max}$ to output $\bot$ on at least one (respectively, every) admissible instance, without presupposing finite-work decidability. Conversely, proving that a reusable geometric family achieves Regime 2 explicitly includes establishing finite-work decidability alongside a horizon-$\tau_{\max}$ lower bound. Separating worst-case from uniform quantifiers is equally essential: a family admitting one easy instance and one arbitrarily hard class of instances satisfies worst-case abstention while failing uniform abstention. Throughout this paper, **Regime 1 is proved constructively** in Form 0 (Proposition 1) and Form I (Theorem 2) under ciphertext-only access, whereas **Regime 2 is formulated here as a testable specification**: proving a **non-trivial** lower bound—worst-case or uniform—for any reusable geometric family such as Form III or Form IV remains an open problem (Section 8).

Suppose every oracle call executes $N$ extra inspections of differences. Before $N$ ticks have elapsed, the observer has received no answer. Whether the observer must abstain then depends on what it can infer without a response. For example, in Form I with one target ciphertext, no known pairs, and admissible plaintexts $m\ne o$, every admissible plaintext is compatible with that ciphertext (Theorem 2). For a disk-membership predicate taking both truth values on this domain, a sound observer must therefore abstain without a response. Once a forward query at $o$ can complete, it is fresh and reveals the translation parameter $k$. *(Notice also why excluding the public point $o$ from $\mathcal{I}$ matters under freshness: if $\mathcal{I}$ were the entire plane $\Pi$ with no known pairs, then whatever point $q$ a procedure queries first admits a compatible translation taking $q$ to the target ciphertext $c$, disqualifying that instance under freshness—so **no** procedure can return a fresh Boolean verdict on every instance even with unlimited work. Requiring $\mathcal{A}^*$ in Regime 2 to be fresh on every instance therefore separates abstention forced by freshness disqualification from work genuinely needed to infer a relation.)* By a **non-trivial** Regime 2 lower bound we therefore mean one that cannot be achieved by schedule padding alone—for example, a lower bound on the adversary's **own non-oracle inspections**, a lower bound on the **number of oracle queries** (charging one unit per call), or an elapsed witness horizon $\tau_{\max}$ growing super-linearly relative to the inspection count for a single evaluation of $\mathcal{S}_T$.

*(Contrast with probabilistic cryptography, predicate dependence, and the supply of private choices.)* In Form 0 and Form I, every candidate message maps to the observed ciphertext under a unique compatible law in $\mathcal{F}$ ("one compatible law per message"). That 1-to-1 structural symmetry eliminates unequal law-to-message multiplicities without invoking numbers, though in an external probabilistic setting a biased distribution over selecting the private law (for example, choosing $T_{\text{id}}$ far more often than $T_{\text{sw}}$) would preserve the 1-to-1 possibilistic support while skewing guessing probabilities. Note also that whether a reused law satisfies Regime 1 already depends on the target predicate $\Pi$: in Form 0 with a reused law under ciphertext-only access, every observed ciphertext tuple admits two compatible plaintext tuples related by swapping $a$ and $b$ everywhere, so the single-message predicate "$m_1 = a$" still satisfies Regime 1 even with unbounded work, whereas the inter-message equality predicate "$m_1 = m_2$" fails as soon as the two output identities are observed. Moreover, over any fixed finite message horizon, an unconstrained tuple of independent single-use laws can be formally packaged as a single composite law (especially since Section 5.2 assigns no storage cost to a constructed geometric parameter). What requires an **unconstrained supply of independent private choices across uses** is achieving Regime 1 uniformly across **all** non-trivial plaintext predicates (including inter-message equality and dissimilarity relations), versus reusing a fixed private law across more messages than its independent choices can mask.

#### Deterministic Leakage and Public Nonce Coupling

Within Regime 2, a bare reused deterministic bijection $T$ (such as bare Form III in Section 6.3) leaks Axiom 3 equality **deterministically with zero additional queries** (observing the same ciphertext creation or configuration twice certifies $m_i = m_j$), and any repeating or coupled Axiom 7 pattern across a stream of plaintexts manifests directly as a matching repetition or coupling pattern in the ciphertexts. Under chosen-query access, $\mathcal{O}_E$ can also test whether a guessed plaintext $m^*$ equals an unknown target $m_a$ by querying $T(m^*)$ and checking whether $T(m^*) = c_a$. Consequently, a bare deterministic primitive can hide Axiom 4 relations only on an admissible set $\mathcal{I}$ of *distinct* targets whose query histories respect the freshness rule below.

To prevent identical plaintexts from producing identical ciphertexts without drawing a fresh private choice for every message, one may couple each encryption under a reused private law $T$ to a fresh, non-repeating **public creation** (a *geometric nonce*). **Freshness of the nonce alone, however, never suffices to eliminate equality leakage.** For example, say that a nonce-based scheme $(n, c)$ is **publicly separable** if there exists a public family of bijections $\{\phi_n\}$ invertible from $n$ alone such that $\phi_n^{-1}(c) = T(m)$ depends only on $m$ and the reused private law $T$. On the Euclidean plane $\Pi$, transmitting $(n, E_n(T(m)))$ via parallelogram displacement $E_n$ uses a fresh nonce and changes the transmitted point on every invocation, yet is publicly separable: $\mathcal{O}_E$ immediately applies $E_n^{-1}$ to recover $T(m)$ and still certifies $m_1 = m_2$ with zero additional queries. Avoiding trivial equality leaks requires feeding the public nonce directly into the active private round parameters (as in Form IV, Section 6.4); proving that no admissible public reduction or bounded procedure can link ciphertexts across distinct nonces remains an explicit security obligation inside Regime 2.

We now separate the two distinct adversarial tasks that arise in the geometric setting: certifying hidden Axiom 4 relations among fresh, distinct plaintexts (*Task A*), and checking law-independent geometric identities on an interactive transcript (*Task B*).

#### Task A: Hiding Relations Among Hidden Plaintexts

To prevent trivial target-query cheats under adaptive chosen-query or chosen-inverse access without creating an artificial rejection side channel, we enforce **freshness** as a rule on adaptive query histories:

For geometric queries the rule applies to the position reproduced in the common frame. A second presentation of the same position is a query at that position.

* **Freshness Rule:** Since target ciphertexts $\vec{c} = (c_a, c_b, \dots)$ are public, $\mathcal{A}$ is syntactically forbidden from submitting any $c_j \in \vec{c}$ as an inverse query (and any passively supplied known pairs in $\mathcal{T}_0$ are disjoint from the target pairs). For forward queries, the oracle evaluates $T(q)$ normally on every submitted $q$ and **never returns a rejection signal** indicating whether $q$ coincides with a hidden target $m_j$ (since a rejection signal on a guessed plaintext would itself leak membership in $\vec{m}$). Instead, a completed run is **fresh** if and only if no target plaintext $m_j \in \vec{m}$ was submitted as a forward query; any non-fresh run is disqualified after halting (its verdict is replaced by $\bot$ and does not count as a valid certification). Because the oracle's responses do not depend on freshness, $\mathcal{F}(\mathcal{T})$ remains determined strictly by the observable transcript $\mathcal{T}$.

**Principle 1 (Hiding the Difference).** Fix a public family $\mathcal{F}$ of Axiom 7 laws $T : \mathcal{M} \to \mathcal{C}$, an access grade, an admissible set $\mathcal{I}$ of distinct plaintext tuples, and a witness horizon $\tau_{\max}$. The family $\mathcal{F}$ satisfies **uniform geometric secrecy** at horizon $\tau_{\max}$ (respectively, **worst-case geometric secrecy**) only if it achieves uniform horizon-$\tau_{\max}$ abstention (respectively, worst-case horizon-$\tau_{\max}$ abstention)—restricted to fresh runs under the Freshness Rule above—for every non-trivial Axiom 4 target predicate $\Pi(\vec{m})$ on $\mathcal{I}$ (covering Regime 1, partial unconditional unrecoverability, and Regime 2 alike), including:

1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,

2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, and

3. **Collinear betweenness:** $B(m_a, m_b, m_c)$.

Hiding only the *exact* difference is strictly insufficient. If $T$ preserves ordinal proximity or betweenness, $\mathcal{O}_E$ (with unrestricted chosen-query access, Theorem 1) can localize an unknown plaintext using geometric bisection—cutting the candidate region in half at each query rather than searching the locus linearly (noting that under the Freshness Rule above, an incidental exact hit on the hidden target disqualifies the run, whereas under unrestricted localization an exact hit recovers the target and every other completed search gives the stated tolerance).

**Scale bound and inverse continuity.** Forward continuity of $T$ alone guarantees only that sufficiently close plaintexts map to close ciphertexts; backward inference from ciphertexts to plaintexts relies on continuity of the *inverse* $T^{-1}$. If $\mathcal{O}_E$ knows an inverse-continuity bound valid for **every** law $T' \in \mathcal{F}(\mathcal{T})$ still compatible with its transcript—that is, a ciphertext segment $\varepsilon'$ such that $(T'(m_a), T'(m_b)) \prec \varepsilon'$ implies $(m_a, m_b) \prec \delta'$ across all $T' \in \mathcal{F}(\mathcal{T})$—then observing sufficiently close ciphertexts $(c_a, c_b) \prec \varepsilon'$ certifies plaintext proximity $(m_a, m_b) \prec \delta'$. As proved in Proposition 5 (Section 7.1), every fixed-depth-$m$ Form III chain admits a **uniform** Lipschitz bound on $T^{-1}$ across *all* interior anchor choices (even as anchors approach the boundary circle), supplying an explicit family-wide inverse-continuity bound directly. Under chosen-query access, finitely many probes near a reference plaintext $m_0$ can further narrow $\mathcal{F}(\mathcal{T})$ when the public family has known geometric regularity (continuity alone does not suffice for calibration, since distinct continuous maps can agree on every sampled point while varying arbitrarily steeply between them). For families admitting such a common or calibratable inverse-continuity bound, we therefore restrict the admissible input set $\mathcal{I}$ to the **Scale-Bounded Principle 1**: distinct plaintexts pairwise separated by more than a fixed *resolution segment* $\delta$, so the guarantee covers only messages kept at least that far apart. Section 7 returns to the consequences.

#### Task B: Chosen-Query Structural Invariants

Even before attacking fresh, hidden targets, an adversary with interactive access may test whether a black-box bijection $E$ on $\mathcal{M}$ obeys rigid, law-independent geometric identities that can falsify membership in a cipher family.

**Definition 4 (Chosen-Query Structural Invariant).** Let $\mathcal{F}$ be a public family of bijective Axiom 7 laws (or chains of laws) on a locus $\mathcal{M} \subset \Pi$. A **chosen-query structural invariant** for $\mathcal{F}$ is a finite adaptive procedure using forward queries (and, if granted, inverse queries) to a black-box bijection $E$ on $\mathcal{M}$, together with a verifiable Axiom 3 or Axiom 4 geometric predicate on its completed query–response transcript such that:

1. the predicate holds **identically for every** $E \in \mathcal{F}$, and

2. there exists at least one bijection $\tilde{E}$ on $\mathcal{M}$ whose transcript **violates** the predicate.

The cost includes all difference inspections used to complete the test. A uniform bound on that work is a separate claim.

Because no probability distribution over bijections is assumed, passing the check does not prove that a black box belongs to $\mathcal{F}$ (a bijection outside $\mathcal{F}$ can agree with a member of $\mathcal{F}$ on the finitely many queried points and differ elsewhere). Rather, an observed violation **conclusively falsifies** membership in $\mathcal{F}$.

Separating Definition 4 from Principle 1 keeps our claims exact: Principle 1 governs secrecy of unqueried targets on an explicit admissible set $\mathcal{I}$, while Definition 4 captures falsifiable structural identities in interactive transcripts (such as the short-chain invariants proved in Section 6.3).

### 5.4 The Collapse Theorem

To build complex transformations from a fixed finite sequence of elementary rules, $\mathcal{O}_A$ composes Axiom 7 laws into a chain $T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the elementary family is closed under composition. Under Postulate B, we must distinguish **query count** from **total witness length**, since each oracle query carries the active chain's sequential evaluation cost.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be any of the following classes of transformations on the constructible Archimedean Euclidean plane $\Pi$ (or a line $L \subset \Pi$):

1. **Isometries** on $\Pi$ (maps preserving the difference of every pair onto its own image: $T(a)T(b) \equiv ab$ for all $a, b \in \Pi$),

2. **Similitudes** on $\Pi$ (maps preserving all proportions $(a, b) : (c, d)$),

3. **Affinities** on $\Pi$ (invertible affine maps, which preserve collinearity, noncollinearity, and parallelism), or

4. **One-dimensional strictly monotonic maps** on a line $L$ (injective maps on $L$ preserving betweenness $B(a, b, c)$).

Then any finite chain $T = R_m \circ \dots \circ R_1$ of Axiom 7 rules drawn from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$, yielding two distinct structural shortcuts:

* *Reconstruction independent of chain depth for classes (1)–(3):* Given three known pairs whose plaintexts and ciphertexts each form a noncollinear triangle for affinities, or two distinct known pairs plus the law’s orientation for similitudes and isometries, an adversary $\mathcal{O}_E$ reconstructs $T^{-1}(c)$ for any target $c$ using **zero additional oracle queries** and a fixed constant number of compass-and-straightedge steps, independent of the chain depth $m$. The number of difference inspections inside these constructions is a separate cost.

* *Logarithmic-query bisection collapse for class (4) (unrestricted chosen-query localization):* Given two distinct known pairs on $L$ and **unrestricted** chosen-query access to $T$ (without Task A's freshness disqualification, since an intermediate doubling or midpoint query can coincide with the hidden target $T^{-1}(c)$ itself—for instance, on the identity map with known pairs $(0, 0)$ and $(2, 2)$ and target $c = 1$, the very first midpoint query hits $1$—in which case $T^{-1}(c)$ is recovered immediately), $\mathcal{O}_E$ can localize $T^{-1}(c)$ for any target $c$ in the image of $T$ to within any positional tolerance specified by creating the two endpoints of a segment $\delta$. Axiom 3 distinguishes these endpoints, so No Self-Difference (§2.1) makes $\delta$ positive. The observer uses outward doubling to bracket $T^{-1}(c)$ (which terminates in finitely many steps by Archimedean comparability, Section 4.3) followed by midpoint bisection. On a bracket of width $W$, the **query count** grows only logarithmically with the ratio of $W$ to $\delta$ (the number of midpoint halvings needed to reduce $W$ below $\delta$, plus the outward doublings needed to bracket $T^{-1}(c)$ on an unbounded line), avoiding linear search along $L$; to decide a Boolean target predicate $\Pi$ on $T^{-1}(c)$ in Definition 3 (when unrestricted queries are permitted), $\mathcal{O}_E$ halts and certifies the verdict as soon as $\Pi$ takes a single common truth value across the entire remaining bracket. Total witness length adds the inspections made by the oracle on each query and those made locally in bracketing, constructing midpoints, and testing the stopping condition. When each query has the same inspection cost, the oracle contribution is that cost times the number of queries.

*Proof.* Each class $\mathcal{G}$ forms a semigroup (indeed, a group for invertible maps) under composition: if $R_1, R_2$ preserve individual pair differences, proportions, parallelism, or injectivity and betweenness, then $R_2 \circ R_1$ preserves the same invariant. For an affinity, the observer reads the target’s two coefficients in the ciphertext triangle and constructs the point with those same coefficients in the plaintext triangle. Every invertible affine map takes a noncollinear triangle to a noncollinear triangle, so these known pairs determine the inverse everywhere. More generally, preservation of parallel directions suffices for this reconstruction whenever the known pairs form triangles on both sides. [Lean proof for the observer’s generated plane](lean/RelationalCrypto/Models/GeneratedReconstruction.lean) For an isometry or similitude, construct an equilateral tip on the plaintext base. The given orientation specifies which of the two equilateral tips on the ciphertext base is its image. The two bases give the scale ratio, which is the unit ratio for an isometry. Transferring the target’s three differences from the ciphertext vertices back at the inverse scale determines its plaintext by trilateration. [Lean proof for isometries and similitudes](lean/RelationalCrypto/Models/Similarity.lean) For a strictly monotonic map $T$ on $L$, injectivity and preservation of $B(a, b, c)$ ensure that distinct inputs have distinct images and that $B(a, b, c) \iff B(T(a), T(b), T(c))$ for all $a, b, c \in L$ (ruling out constant maps and flat intervals). Hence two distinct known pairs $(m_1, c_1), (m_2, c_2)$ fix whether $T$ preserves or reverses the direction of $L$, and for any target $c$ in the image of $T$, comparing a queried image $T(x)$ against $c$ unambiguously identifies which ray from $x$ contains $T^{-1}(c)$. By Archimedean comparability, stepping outward from $m_1$ by repeated doubling surpasses $T^{-1}(c)$ in finitely many steps, bracketing $T^{-1}(c)$ within a segment of width $W$; repeated midpoint bisection then halves the bracket at every query until it falls strictly below $\delta$. $\blacksquare$

![Affine collapse: zero-query reconstruction from three noncollinear known pairs](figures/collapse_affine_reconstruction.svg)

*Figure 11.* Depth-independent affine collapse (Theorem 1, classes 1–3): any finite chain $T = R_m \circ \dots \circ R_1$ of affinities preserves parallel projections, so three noncollinear known pairs $(m_i, c_i)$ reconstruct $m = T^{-1}(c)$ directly by transferring parallel-line ratios with zero additional oracle queries.

![Monotonic bisection collapse along a line](figures/collapse_monotonic_bisection.svg)

*Figure 12.* Logarithmic-query bisection collapse for one-dimensional strictly monotonic chains (Theorem 1, class 4): outward doubling from known points $m_1, m_2$ brackets $T^{-1}(c)$ within width $W$, and midpoint queries $q_1, q_2, q_3, \dots$ halve the bracket until its width falls strictly below tolerance $\delta$.

The tolerance can have any constructible length and direction. To make two fresh endpoints for a chosen positive difference, take its displacement, choose an existing creation furthest along that direction, and place two successive copies beyond it. Each new endpoint lies further along that direction than every old creation. At each bisection step the observer compares the actual bracket endpoints with these tolerance endpoints in the same frame. [Lean construction and localization proofs](lean/RelationalCrypto/Models/PlaneRuler.lean)

**Corollary 1 (Escaping the Collapsible Classes).** Any geometric chain of Axiom 7 laws evaluated on a common Euclidean domain (or lifted to a Euclidean covering plane) that avoids the specific reconstruction and bisection shortcuts of Theorem 1 must exit the isometric, similitude, affine, and one-dimensional strictly monotonic classes. As a constructive design strategy, a cipher can leave these four classes by combining geometrically incompatible operations—for instance, non-linear folding, competing reference anchors, or bounded cyclic wrapping (mirroring Shannon's product ciphers, 1949, and the incompatible-group principle of Lai and Massey, 1991)—with privately selected Axiom 7 round laws interleaved across the chain so it cannot be peeled from either end. (Theorem 1 does not establish that this strategy is the sole way to escape those classes, nor does exiting these four classes prove the absence of all other short-witness shortcuts; proving lower bounds for a specific family remains a separate open problem.)

## 6. Deriving the Minimal Geometric Forms of Cryptography

We now construct four elementary geometric cryptographic primitives strictly within our constructible Euclidean plane $\Pi$ of Section 4, using only compass-and-straightedge operations on finitely posited creations. *(Whereas Form 0 in Section 3.2 is strictly minimal in alphabet and family size—requiring at least two distinguishable creations and two reversible laws for both messages to remain compatible with every output—"minimal" in Forms I–IV is used in the architectural sense of elementary compass-and-straightedge realizations of each cryptographic mechanism rather than a proved lower bound on operation count.)* In each construction, geometric points (such as displacement targets or interior anchors) denote potential positions inside $\Pi$ serving solely as parameters identifying which Axiom 7 law (or chain of laws) from the public family $\mathcal{F}$ the authorized observers have placed in force.

### 6.1 Form I: Parallelogram Displacement (Unconditional Ciphertext-Only Unrecoverability)

The geometric counterpart to Form 0 requires no chain and no computational bound (only Postulate E under ciphertext-only access), extending single-use unconditional possibilistic masking to the constructible Euclidean plane.

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$ and let $\mathcal{M} = \mathcal{C} = \Pi$. Define the public family $\mathcal{F}_{\text{pad}} = \{E_k\}_{k \in \Pi}$ of all planar translation Axiom 7 laws, where each law $E_k$ is parameterized by a point $k \in \Pi$ specifying the displacement from $o$ to $k$: given a plaintext point $m \in \Pi$, $c = E_k(m)$ is the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point such that $\overline{oc}$ and $\overline{mk}$ share a midpoint:

$$
\mu(o, c) = \mu(m, k).
$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram $omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and $L(k, c) \parallel L(o, m)$; when $k=o$, the displacement fixes $m$; in the remaining collinear cases, $c$ is obtained by transferring segment $\overline{ok}$ along the line starting from $m$ in the direction $\overrightarrow{ok}$.) Knowing the active law $E_k \in \mathcal{F}_{\text{pad}}$, decryption $D_k(c) = E_k^{-1}(c)$ reverses the displacement: $m$ is the reflection of $k$ across $\mu(o, c)$.

![Form I parallelogram displacement c = E_k(m)](figures/form1_parallelogram_displacement.svg)

*Figure 13.* Form I (Parallelogram Displacement): given public origin $o$ and private parameter $k$, $c = E_k(m)$ is the unique point sharing diagonal midpoint $\mu(o, c) = \mu(m, k)$, completing parallelogram $omck$.

**Theorem 2 (Ciphertext-Only Single-Use Unrecoverability and Multi-Use Collapse).**

1. *Single use (Regime 1, ciphertext-only):* Under ciphertext-only access to a single public output $c \in \Pi$ (with no other evaluations of $E_k$) and Postulate E (so every pairing $(m', E_{k'}) \in \Pi \times \mathcal{F}_{\text{pad}}$ is initially possible for $\mathcal{O}_E$), for every candidate plaintext $m' \in \Pi$ there exists a unique compatible translation law $E_{k'} \in \mathcal{F}_{\text{pad}}$ such that $E_{k'}(m') = c$. Thus no candidate plaintext can be ruled out: $c$ alone excludes no Axiom 3 or Axiom 4 relation between $m$ and any other point (*unconditional possibilistic unrecoverability*).

2. *Reused law:* If the same translation law $E_k \in \mathcal{F}_{\text{pad}}$ encrypts two distinct plaintexts $m_1, m_2$ to $c_1, c_2$, then $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$.

*Proof.* (1) For any $m' \in \Pi$ and $c \in \Pi$, reflecting $m'$ across $\mu(o, c)$ uniquely constructs the parameter $k' \in \Pi$ specifying $E_{k'} \in \mathcal{F}_{\text{pad}}$, so every point of $\Pi$ remains consistent with $c$. (2) Because $E_k$ is a rigid translation (an isometry), it preserves every pairwise difference and direction, exposing the exact geometric difference between $m_1$ and $m_2$ directly to $\mathcal{O}_E$. [Lean proof of Theorem 2](lean/RelationalCrypto/Models/Translation.lean) $\blacksquare$

![Form I multi-use difference leak under a reused translation law](figures/form1_reuse_leak.svg)

*Figure 14.* Multi-use collapse of Form I (Theorem 2(2)): reusing the same translation law $E_k$ on two plaintexts $m_1, m_2$ yields $c_1, c_2$ with $c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$, exposing their exact pairwise difference and direction.

Parallelogram displacement achieves unconditional ciphertext-only possibilistic unrecoverability (Definition 3(1)) even against an adversary with an infinite witness horizon, but inherits the single-use barrier of Form 0: maintaining unconditional unrecoverability across messages demands an independent private translation choice for each message point. Note that this secrecy is possibilistic rather than probabilistic: the framework contains no probabilities, and the unbounded plane admits no even-handed choice of translation, while restricting $\mathcal{F}_{\text{pad}}$ to translations parameterized inside a bounded ball $D(o; s)$ for a fixed segment $s$ would reveal $m \in D(c; s)$. The analogous family on a circle (all circular rotation laws) has no such boundary, and there every law in the family stands on an equal footing under rotation.

### 6.2 Form II: Iterated Bisector Folding (Minimal One-Way Ambiguity)

To destroy Axiom 4 ordering with a single elementary geometric Axiom 7 law, we introduce the simplest non-monotonic Euclidean operation: folding space onto itself.

**Construction (Half-Space Mirror Fold).** Parameterize an Axiom 7 fold law $F_k$ by a dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector of a public anchor $o$ and a parameter point $k \in \Pi \setminus \{o\}$), which partitions $\Pi \setminus H_k$ into two open half-planes $\Pi^+$ and $\Pi^-$ (with $o \in \Pi^+$). Define $F_k : \Pi \to \Pi^+ \cup H_k$ by:

$$
F_k(x) = \begin{cases} x & \text{if } x \in \Pi^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in \Pi^-, \end{cases}
$$

where reflection $\rho_{H_k}$ fixes each point on $H_k$. For $x$ off $H_k$, it gives the distinct point such that $H_k$ is the perpendicular bisector of $\overline{x \rho_{H_k}(x)}$.

**Properties:**

* **Non-Monotonicity:** As $x$ varies along a line crossing $H_k$ (passing through the constructible intersection with $H_k$ inside $\Pi$, or continuously along a real line segment in the external completion $\mathbb{R}^2$), its image $F_k(x)$ approaches $H_k$, reaches a crease at $H_k$, and reflects back into $\Pi^+$ along a second ray meeting the crease (retracing its incoming path when the crossing is perpendicular). Betweenness is destroyed: triples with $B(x_a, x_b, x_c)$ map to folded triples whose relative proximity reverses.

![Form II half-space mirror fold across perpendicular bisector H_k](figures/form2_halfspace_fold.svg)

*Figure 15.* Form II (Half-Space Mirror Fold): reflection across $H_k = H(o, k)$ maps every $x \in \Pi^-$ onto $y = \rho_{H_k}(x) \in \Pi^+$ (creating two pre-images $\{y, x\}$ for every $y \in \Pi^+$) and creases collinear triples $(x_a, x_b, x_c)$ crossing $H_k$, destroying betweenness.

* **Pre-Image Branching:** Every point $y \in \Pi^+$ has exactly two distinct pre-images ($y$ and $\rho_{H_k}(y)$). A point on the crease has exactly one pre-image, itself. A point on the discarded open side has none. [Lean proof of the three cases](lean/RelationalCrypto/Models/Fold.lean) Composing a chain of fold laws $F_{k_1}, F_{k_2}, \dots$ across non-parallel bisectors splits an output point into a tree of scattered pre-images across $\Pi$ that can double at every fold (a branch dies out only where a candidate lies on the wrong side of the preceding crease).

* **Irreversibility:** For an output off the crease, even an authorized observer who knows the active law $F_k$ needs information about the original half-plane to distinguish its two pre-images. Iterated folding therefore yields a minimal geometric **information-losing compression primitive**, not a reversible cipher. (One-way here means information-losing: the original input cannot be singled out among its pre-images. It is not preimage resistance—an observer who knows the active fold laws can construct *some* pre-image by unfolding, and under a single fold every output is its own pre-image.)

### 6.3 Form III: The Dual-Circle Chord-Swing Cipher (Minimal Reversible Geometric Cipher)

How can a purely geometric chain of Axiom 7 laws combine non-monotonic folding, non-linear stretching, cyclic wrapping, *and* exact reversibility for the insider—reusing a fixed finite chain across messages without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge architecture: **distinct round anchors** (measuring distance to the off-center point specifying each round law within the common public frame), **alternating cross-coupling** (holding one component fixed to drive the other, as in a Feistel/Hénon round; Feistel, Notz, and Smith, 1975; Hénon, 1976), and **cyclic wrapping** (moving along a closed circle so displacements wrap seamlessly without boundary collisions). We construct Form III as a bare deterministic reversible core (analogous to a block cipher); as noted in Section 5.3, preventing repeated plaintexts from producing identical ciphertexts under a reused chain requires coupling a fresh public nonce into the active round parameters, which we specify explicitly in Form IV (Section 6.4).

#### Setup

Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public reference circles in $\Pi$ with centers $o_1, o_2$ and congruent radii $o_1 r_1 \equiv o_2 r_2$. Equip each circle $C_i$ with a public cyclic orientation specified synthetically by three distinct posited reference points in $P_{\text{pub}}$: a base point $e_0 \in C_i$, its forward quarter-turn $e_1 \in C_i$ (equidistant from $e_0$ and the antipode $\bar{e}_0$), and the antipode $\bar{e}_1 \in C_i$ of $e_1$.

* **Message Space:** The constructible geometric torus $C_1 \times C_2$ equipped with the maximum component dissimilarity of Section 4.3; a plaintext is an ordered pair of posited points $(x, y)$ with $x \in C_1$ and $y \in C_2$.

* **Active Axiom 7 Chain (Geometric Parameterization):** A fixed finite alternating chain of Type-I and Type-II round laws, specified by a sequence of interior anchor points $k_a, k_c, \dots$ lying strictly inside the open disk bounded by $C_1$ (and distinct from $o_1$), alternating with interior anchors $k_b, k_d, \dots$ lying strictly inside the open disk bounded by $C_2$ (and distinct from $o_2$). The circles and open disks represent potential compass loci; under Postulate E, the shared secret is which specific chain of Axiom 7 round laws is active, reused across messages.

#### The Elementary Chord-Swing Operator

Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment strictly shorter than the diameter of $C$ (i.e., strictly shorter than $\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with radius congruent to $s$. Because $s$ is strictly positive and strictly less than the diameter of $C$, the circles $C$ and $S(y; s)$ intersect (by circle–circle closure in Section 4.3) in **exactly two distinct constructible points**, lying on opposite sides of the diameter $\overline{y \bar{y}}$:

* Define $\sigma_+(y; s)$ as the unique point of $C \cap S(y; s)$ in the **forward** open half-plane of $\overline{y \bar{y}}$.

* Define $\sigma_-(y; s)$ as the unique point of $C \cap S(y; s)$ in the **backward** open half-plane of $\overline{y \bar{y}}$.

**Geometric Schedule for a Signed Chord Swing.** To count the instructions at the level of compass-and-straightedge geometry, fix the center $o$ and the public orientation reference points $e_0, e_1, \bar{e}_1$ on $C$. Given $y \in C$ and a valid chord segment $s = \overline{pq}$:

1. *Candidate intersections (2 instructions):* Construct $S(y; s)$ and intersect $C \cap S(y; s)$ to obtain the unordered pair of distinct points $\{w_1, w_2\}$.

2. *Forward quarter-turn marker $y_\perp \in C$ (11 instructions, including padding):* Check $y = e_0$. If $y = e_0$, set $y_\perp = e_1$ (and execute 10 dummy Axiom 3 checks on $P_{\text{pub}}$ to equalize the number of listed instructions). Otherwise ($y \neq e_0$), construct $S(e_0; \overline{e_0 y})$ and $S(y; \overline{e_0 y})$, intersect them to obtain $\{a_1, a_2\}$, construct the perpendicular bisector diameter $H = L(a_1, a_2)$, and intersect $H \cap C$ to obtain $\{h_1, h_2\}$. Because reflecting $\bar{e}_1$ across the diameter $H(e_0, y)$ yields the exact forward quarter-turn $\tau_{e_0 \to y}(e_1) = y_\perp$ for every $y \neq e_0$, check $\bar{e}_1 = h_1$ and $\bar{e}_1 = h_2$: if either holds (which occurs precisely when $y = \bar{e}_0$), set $y_\perp = \bar{e}_1$ (plus 3 dummy Axiom 3 checks); otherwise construct $S(h_1; \overline{h_1 \bar{e}_1})$, intersect it with $C$ to obtain $\{u_1, u_2\} = \{\bar{e}_1, y_\perp\}$, and check $u_1 = \bar{e}_1$ to isolate $y_\perp$. [Lean proof of the quarter-turn construction](lean/RelationalCrypto/Models/QuarterMarker.lean)

3. *Oriented branch selection (1 tick):* Because $w_+ = \sigma_+(y; s)$ lies in the open forward semicircle centered at $y_\perp$ while $w_- = \sigma_-(y; s)$ lies in the opposite semicircle, Euclidean chord monotonicity guarantees strictly $(w_+, y_\perp) \prec (w_-, y_\perp)$ for every valid chord $s$. Ask once whether $(w_1, y_\perp) \prec (w_2, y_\perp)$. For $\sigma_+$ take the nearer candidate, and for $\sigma_-$ take the farther. The same question works in either presentation order. [Lean proof of the selection and its single inspection](lean/RelationalCrypto/Models/SwingInspections.lean)

This schedule lists **14 instructions** per signed swing and **28 instructions** per Form III double swing, including padding. Every branch explicitly compares two differences once, in step 3. The other checks ask about point identity. Using identities already known, including the padding checks on the public reference points, contributes zero difference inspections. Any difference comparisons actually used to establish point identity or to carry out the geometric constructions must also be counted. A completed chain of $m$ Form III double swings therefore uses $2m$ selection inspections plus every inspection made in preparing those swings. The total preparation cost and its dependence on the input and law remain open, as do the costs of the translation $\iota_{i\to j}$ and midpoint $\mu$ in Form IV.

![Elementary signed chord-swing operator on circle C](figures/form3_chord_swing_operator.svg)

*Figure 16.* Elementary signed chord-swing operator on circle $C = S(o; r)$: compass circle $S(y; s)$ intersects $C$ at two points on opposite sides of diameter $\overline{y\bar{y}}$, and comparison against the forward quarter-turn marker $y_\perp$ uniquely selects $\sigma_+(y; s)$ in the forward open half-plane and $\sigma_-(y; s)$ in the backward open half-plane.

**Lemma 1 (Validity of Anchor Chords).** If $x \in C_1$ and $k$ lies strictly inside the open disk of $C_1$, then the segment $\overline{xk}$ is strictly positive and strictly shorter than the diameter of $C_2$.

*Proof.* Since $x$ lies on the boundary $C_1$ and $k$ lies in the open interior, $x \neq k$. By the Euclidean triangle inequality applied to $\triangle x o_1 k$ (or collinearity if $x, o_1, k$ lie on a diameter), the segment $\overline{xk}$ is at most the concatenation of $\overline{x o_1}$ (a radius) and $\overline{o_1 k}$ (strictly less than a radius), hence strictly shorter than two radii—the diameter of $C_1$, which is congruent to the diameter of $C_2$. $\blacksquare$

**Lemma 2 (Exact Compass Reversibility).** For every $y \in C$ and every valid chord segment $s$,

$$
\sigma_-\bigl(\sigma_+(y; s); \, s\bigr) = y \quad \text{and} \quad \sigma_+\bigl(\sigma_-(y; s); \, s\bigr) = y.
$$

*Proof.* Let $y' = \sigma_+(y; s)$. By construction, $y' \in C$, $y y' \equiv s$, and $y'$ lies in the forward open half-plane of the diameter through $y$. Consequently, $y$ lies in the backward open half-plane of the diameter through $y'$. Since $y \in C \cap S(y'; s)$ and there is a unique intersection in each open half-plane of the diameter through $y'$, we conclude $\sigma_-(y'; s) = y$. The reverse identity follows by swapping orientations. [Lean proof for the two constructible intersections, their orientation, and reversal](lean/RelationalCrypto/Models/ChordSwing.lean) $\blacksquare$

#### Amplified Swings and Alternating Rounds

To ensure that a single round can sweep across almost a full turn of the target circle, define the **double-swing** purely by self-composition:

$$
\sigma_+^{\circ 2}(y; s) = \sigma_+\bigl(\sigma_+(y; s); \, s\bigr), \qquad \sigma_-^{\circ 2}(y; s) = \sigma_-\bigl(\sigma_-(y; s); \, s\bigr).
$$

By Lemma 2, $\sigma_-^{\circ 2}(\sigma_+^{\circ 2}(y; s); s) = y$ holds identically.

Now define two complementary **alternating Axiom 7 round laws** on $C_1 \times C_2$:

* **Type-I Round** (parameterized by anchor $k_a$ inside $C_1$):

  $$
  \Phi_{k_a}(x, y) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x k_a}\bigr)\Bigr).
  $$

* **Type-II Round** (parameterized by anchor $k_b$ inside $C_2$):

  $$
  \Psi_{k_b}(x, y) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{y k_b}\bigr), \; y\Bigr).
  $$

![Form III Type-I double-swing round on congruent circles C1 and C2](figures/form3_dual_circle_round.svg)

*Figure 17.* Form III Type-I round $\Phi_{k_a}(x, y)$: the driving point $x \in C_1$ and strictly interior anchor $k_a$ determine chord $s = \overline{x k_a}$, which advances $y \in C_2$ by two consecutive forward swings to $y' = \sigma_+^{\circ 2}(y; \overline{x k_a})$ while holding $x$ fixed.

An **alternating chain** composes Type-I and Type-II round laws with distinct interior anchors; for example, a four-round chain takes the form

$$
E_{k_a, k_b, k_c, k_d}(x, y) = \bigl(\Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\bigr)(x, y).
$$

**Theorem 3 (Exact Insider Decryption).** An authorized observer who knows the active chain $(\Phi_{k_a}, \Psi_{k_b}, \Phi_{k_c}, \Psi_{k_d})$ recovers $(x, y)$ uniquely from the ciphertext $(x', y')$ using only compass swings, without ever inverting the many-to-one anchor-distance function $x \mapsto \overline{x k}$.

*Proof.* In a Type-I round $\Phi_{k_a}(x, y) = (x_1, y_1)$, the driving component is preserved: $x_1 = x$. Hence the receiver directly reconstructs the exact chord segment $\overline{x_1 k_a} = \overline{x k_a}$ and applies $\sigma_-^{\circ 2}(y_1; \overline{x_1 k_a}) = y$ by Lemma 2. Type-II rounds invert identically by holding $y$ fixed. Reversing the sequence of round laws recovers $(x, y)$ uniquely. [Lean proof for finite chains](lean/RelationalCrypto/Models/CircleCipher.lean) $\blacksquare$

![Four-round alternating Dual-Circle Chord-Swing chain architecture](figures/form3_alternating_feistel.svg)

*Figure 18.* Four-round alternating Form III chain $E_{k_a, k_b, k_c, k_d} = \Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$ on $C_1 \times C_2$. Because each round fixes its driving coordinate, authorized decryption (Theorem 3) reconstructs each chord in reverse order without inverting $x \mapsto \overline{xk}$.

#### Comparison with Theorem 1 on a Common Covering Plane

Because Theorem 1 classifies maps on a Euclidean plane $\Pi$ or line $L$ whereas Form III acts on the torus $C_1 \times C_2$, comparing them on a **common Euclidean space** uses the external real embedding of Section 4.3 to lift Form III to the universal covering plane $\widetilde{\Pi} \cong \mathbb{R}^2$ of the real torus completing $C_1 \times C_2$ (identifying each factor circle with a line modulo one circumference).

1. **Lifted Elementary Rounds Exit All Four Collapsible Classes:** On the covering plane $\widetilde{\Pi}$, a Type-I round $\Phi_{k_a}$ lifts to $(u, v) \mapsto (u, v + f_{k_a}(u))$, where the double-swing angular shift $f_{k_a}$ is periodic (with period one circumference of $C_1$) and strictly nonconstant whenever $k_a \neq o_1$. Because every periodic affine real function is constant, the lifted map $\widetilde{\Phi}_{k_a}$ is never affine (and hence never a similitude or an isometry). Moreover, letting $D_{k_a}$ be the diameter of $C_1$ through $o_1$ and $k_a$, points $x, \tilde{x} \in C_1$ symmetric across $D_{k_a}$ satisfy $x k_a \equiv \tilde{x} k_a$, so $f_{k_a}$ is folded two-to-one around the hidden axis $D_{k_a}$ and is never strictly monotonic on a full period. (Note on analytic coordinates: circle-intersection coordinates are algebraic in Cartesian coordinates on $\Pi$, while the lifted angular shift $f_{k_a}(u)$ on the covering plane is transcendental, involving inverse trigonometric functions of the chord length.)

2. **Multi-Round Lifts and Non-Cancellation:** Because non-affinity of individual factors does not automatically imply non-affinity of an arbitrary composition (for instance, composing a round with its own inverse collapses to the identity), multi-round lifts must be checked directly. Working in the external real completion $\mathbb{R}^2$ of the covering plane, continuously varying each interior anchor $k_a \to o_1$ (and $k_b \to o_2$) deforms every round $\Phi_{k_a}, \Psi_{k_b}$ continuously into a constant rotation of $C_1 \times C_2$, which is homotopic to the identity. Consequently, **every finite chain $E$ of chord-swing rounds is homotopic to the identity**, so any affine lift $\widetilde{E}$ on $\widetilde{\Pi}$ must have linear part equal to the identity matrix—i.e., $E$ would have to degenerate to a pure constant rotation $(x, y) \mapsto (R_1(x), R_2(y))$. For one, two, and three rounds with off-center anchors, constant rotation is ruled out immediately (the lifted coordinates depend periodically and nonconstantly on the transverse variable). The same holds unconditionally for **four rounds** $E_4 = \Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$ with off-center anchors: writing $f, g, h$ for the angular shift functions of the first three rounds, the fourth round leaves the second coordinate fixed, so at any fixed $u$ the net change in the second coordinate is $v' - v = f(u) + h\bigl(u + g(v + f(u))\bigr)$. As $v$ varies, the continuous nonconstant function $g$ sweeps over a nondegenerate interval of positive length, and an off-center anchor shift $h$ is strictly monotonic away from its two extrema and hence constant on no interval of positive length; thus $v' - v$ varies with $v$, ruling out a constant rotation and therefore ruling out *any* affine lift at depth four. (For five or more rounds, ruling out accidental affine degeneration requires excluding full cancellation along the chain.) [Lean proof for one through four rounds](lean/RelationalCrypto/Models/LiftNonaffinity.lean)

3. **Cyclic Wrapping Without Boundary Stalls:** Unlike unbounded planar shifts, the double-swing wraps seamlessly around $C_2$ without boundary collisions. When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$ ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly a half-turn and a double-swing up to nearly a full turn around $C_2$. Note that crossing any chosen angular coordinate cut changes only the displayed chart value abruptly while the underlying points on $C_2$ remain continuously adjacent—indeed, Proposition 5 (Section 7.1) proves that every single round and its inverse remain uniformly Lipschitz across the entire circle.

#### Short-Chain Structural Behavior and the Three-Round Invariant

Examining Form III at depths one, two, and three highlights the sharp distinction between recovering a relation among hidden targets (**Task A**) and falsifying membership in a cipher family via an interactive transcript identity (**Task B**), paralleling the round thresholds of Luby and Rackoff (1988) for discrete Feistel networks:

* *One round ($\Phi_{k_a}$):* Not only is the first coordinate left fixed, but for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$, preserving the shared-coordinate distance $y'_1 y'_2 \equiv y_1 y_2$.

* *Two rounds ($\Psi_{k_b} \circ \Phi_{k_a}$):* Does not repair this leak—$\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the second component untouched, so plaintexts $(x, y_1)$ and $(x, y_2)$ sharing $x$ still yield $y'_1 y'_2 \equiv y_1 y_2$. In **Task B** (chosen-query access), $\mathcal{O}_E$ directly chooses two inputs sharing $x$ to obtain a two-query structural invariant (Definition 4); in **Task A** (hidden targets), this identity certifies $y_1 y_2 \equiv y'_1 y'_2$ whenever the shared-$x$ premise is known or enforced by the admissible input set $\mathcal{I}$.

* *Three rounds ($\Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$):* Eliminates the shared-coordinate distance identity on forward outputs, yet still obeys an exact, falsifiable chosen-inverse structural identity in **Task B** (Proposition 4 below).

To state this three-round identity purely synthetically, recall that for any two points $p, q$ on a circle $C = S(o; r)$, there is a unique orientation-preserving **circle rotation** $\tau_{p \to q} : C \to C$ carrying $p$ to $q$: when $p \neq q$, it is constructed with compass and straightedge as reflection across the diameter $L(o, p)$ followed by reflection across the perpendicular bisector $H(p, q)$ (which passes through $o$); when $p = q$, $\tau_{p \to p}$ is the identity. Every chord-swing $\sigma_+^{\circ 2}(\cdot; s)$ is a circle rotation determined solely by $s$, and any two rotations of $C$ commute.

**Proposition 4 (Three-Round Chosen-Inverse Structural Invariant).** Let $\mathcal{F}_3 = \{E_3 = \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\}$ be the family of three-round Dual-Circle Chord-Swing chains. There exists a chosen-query structural invariant (Definition 4) for $\mathcal{F}_3$ using at most three forward queries (two generically) and one inverse query: its output identity holds identically for every chain $E_3 \in \mathcal{F}_3$, and there exists a bijection on the constructible torus $C_1 \times C_2$ whose transcript violates it. These bounds count calls. The total number of difference inspections needed to carry them out remains open. [Lean proof of the query bounds and completed test](lean/RelationalCrypto/Models/ThreeRounds.lean)

*Proof.* Given black-box forward and inverse access to an arbitrary bijection $E$ on $C_1 \times C_2$, fix $x \in C_1$ and three distinct constructible points $y_1, y_2^{(a)}, y_2^{(b)} \in C_2$. Query $(u_1, v_1) = E(x, y_1)$ and then $E(x, y_2^{(a)})$; if its first output coordinate equals $u_1$, also query $E(x, y_2^{(b)})$. If *neither* candidate yields a first output coordinate distinct from $u_1$, immediately halt and declare the membership predicate violated (falsifying $E \in \mathcal{F}_3$). Whenever $E = E_3 \in \mathcal{F}_3$, this preliminary test always succeeds: since the double-swing rotation angle is injective in the chord and $a \mapsto \overline{a k_b}$ is two-to-one on $C_2$, at most one choice of $y_2 \neq y_1$ can produce $u_1 = u_2$, so at least one of $y_2^{(a)}, y_2^{(b)}$ yields $(u_2, v_2) = E_3(x, y_2)$ with $u_1 \neq u_2$. Denote by $R_1(x)$, $R_2(a)$, and $R_3(u)$ the circle rotations induced by $\Phi_{k_a}$, $\Psi_{k_b}$, and $\Phi_{k_c}$, respectively, and let $a_1 = R_1(x)(y_1)$ and $a_2 = R_1(x)(y_2)$ be the intermediate $C_2$-points after Round 1. Because rotations on $C_2$ commute,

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

![Three-round chosen-inverse structural invariant in Form III](figures/form3_three_round_invariant.svg)

*Figure 19.* Three-round chosen-inverse structural invariant (Proposition 4): forward queries $(x, y_1)$ and $(x, y_2)$ share the same Round-1 rotation on $C_2$, so shifting $v_2$ by $\tau_{y_2 \to y_1}$ to $v_3$ and inverting $(u_2, v_3)$ recovers $a_3 = a_1$ and forces the chord congruence $x x_3 \equiv u_1 u_2$ on $C_1$.

*Interpreting Proposition 4 and open scope.* Notice the precise boundary illustrated by Proposition 4: the procedure does *not* recover a hidden unqueried plaintext (Task A), nor does passing the check prove a black box lies in $\mathcal{F}_3$; rather, it demonstrates an exact law-independent geometric law obeyed by every three-round chain that allows $\mathcal{O}_E$ to falsify membership in $\mathcal{F}_3$ with four queries. Conversely, escaping Theorem 1 on the covering plane and moving past one, two, and three rounds does *not* prove a bounded-work lower bound under Definition 3(2) for four or more rounds. Determining the shortest possible adversarial witness length—and proving whether any finite round count resists higher-order geometric differential or algebraic-representation attacks—remains open (Section 8).

### 6.4 Form IV: Difference-Controlled Modulation (Complete Three-Circle Reversible Cipher)

In Form III, the anchor parameters specifying each round's Axiom 7 law remain static across encryptions. We now construct a complete, purely compass-and-straightedge reversible primitive in which one circle component dynamically **modulates** the interior anchor governing the Axiom 7 round law acting on the remaining two circles, allowing a fresh public nonce to enter directly into the active round anchor rather than acting as an external post-encryption shift.

#### Setup and Synthetic Circle Transport

Let $C_1 = S(o_1; r_1)$, $C_2 = S(o_2; r_2)$, and $C_3 = S(o_3; r_3)$ be three congruent public reference circles in $\Pi$ with congruent radii, each equipped with a public cyclic orientation. For any distinct $i, j \in \{1, 2, 3\}$, define the public rigid translation $\iota_{i \to j} : C_i \to C_j$ synthetically by parallelogram displacement: for $p \in C_i$, $\iota_{i \to j}(p)$ is the unique point $q$ such that $\mu(o_i, q) = \mu(p, o_j)$ (reflection of $o_i$ across $\mu(p, o_j)$). Since $o_j q \equiv o_i p \equiv o_i r_i$, $\iota_{i \to j}$ maps $C_i$ bijectively onto $C_j$.

* **State Space:** The constructible three-circle torus $C_1 \times C_2 \times C_3$, with state $(x, y, z)$.

* **Active Axiom 7 Chain:** A fixed finite cyclic sequence of modulated round laws parameterized by strictly interior anchors $k_a$ inside the open disk of $C_1$, $k_b$ inside the open disk of $C_2$, $k_c$ inside the open disk of $C_3$, and so on.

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

![Form IV modulated interior anchor via circle transport and midpoint](figures/form4_modulated_anchor.svg)

*Figure 20.* Form IV modulated anchor construction (Lemma 3): rigid parallelogram transport $\iota_{3 \to 1}$ maps $z \in C_3$ to $w \in C_1$, and midpoint bisection yields $k_a^*(z) = \mu(k_a, w)$ strictly inside the open disk of $C_1$ and distinct from $o_1$, determining the modulated driving chord $\overline{x\, k_a^*(z)}$.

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

![Form IV three-circle cyclic round architecture](figures/form4_cyclic_rounds.svg)

*Figure 21.* One three-round cyclic block $\Theta^{(3)}_{k_c} \circ \Theta^{(2)}_{k_b} \circ \Theta^{(1)}_{k_a}$ of Form IV on $C_1 \times C_2 \times C_3$. In each round, one circle modulates the private anchor of the driving circle (dashed red), which determines the double-swing applied to the third circle (solid blue) while both modulating and driving coordinates stay fixed; in nonce mode, public nonce $n \in C_3$ enters Round 1 directly via $k_a^*(n)$.

**Theorem 4 (Exact Insider Decryption and Anchor-Modulated Nonce Mode).**

1. *Exact reversibility:* Every adaptive modulated chain $E_{\text{mod}}$ is a bijection on $C_1 \times C_2 \times C_3$. Knowing the active round anchors, an authorized observer recovers $(x, y, z)$ uniquely from $(x', y', z') = E_{\text{mod}}(x, y, z)$ by applying the inverse round laws $\bigl(\Theta^{(i)}_{k}\bigr)^{-1}$ in reverse order using only compass-and-straightedge constructions.

2. *Anchor-modulated public-nonce mode:* To encrypt a plaintext $(x, y) \in C_1 \times C_2$ using a fresh public geometric nonce $n \in C_3$, the sender initializes $(x_0, y_0, z_0) = (x, y, n)$ and transmits $(x', y', z') = E_{\text{mod}}(x, y, n)$ (treating $n$ as known to $\mathcal{O}_E$). The receiver inverts $E_{\text{mod}}$ on $(x', y', z')$ to recover $(x, y)$ identically and verify $z_0 = n$. Distinct nonces $n_1 \neq n_2$ yield distinct first-round interior anchors $k_a^*(n_1) \neq k_a^*(n_2)$ computed jointly from the private parameter $k_a$ and the public nonce (before subsequent Type-B and Type-C rounds update $z$ and $x$), and by injectivity of $E_{\text{mod}}$ yield distinct ciphertext triples $E_{\text{mod}}(x, y, n_1) \neq E_{\text{mod}}(x, y, n_2)$ for any fixed plaintext $(x, y)$.

*Proof.* (1) By Lemma 3, every modulated chord in every round is strictly positive and strictly shorter than the circle diameter. In $\Theta^{(1)}_{k_a}(x, y, z) = (x_1, y_1, z_1)$, both $x_1 = x$ and $z_1 = z$ are preserved, allowing the receiver to reconstruct $k_a^*(z_1) = k_a^*(z)$ and $\overline{x_1 k_a^*(z_1)}$ directly and invert $\sigma_+^{\circ 2}$ via Lemma 2. Type-B and Type-C rounds invert identically by holding $(x, y)$ and $(y, z)$ fixed, respectively. Composing bijections yields a bijection inverted by reversing the round sequence. (2) Distinctness of first-round anchors follows directly from Lemma 3(2), and distinctness of ciphertext triples follows immediately from injectivity of $E_{\text{mod}}$ on $C_1 \times C_2 \times C_3$. [Lean proofs of modulated-anchor dependence and decryption](lean/RelationalCrypto/Models/CircleCipher.lean) $\blacksquare$

*Open security status of Form IV and explicit Definition 3 instantiation.* Injectivity alone guarantees distinct outputs for distinct nonces (even the trivial map $(m, n) \mapsto (m, n)$ has that property), so Theorem 4 establishes exact synthetic reversibility together with joint private-parameter/public-nonce anchor dependence in Round 1. To state **cross-message unlinkability** precisely under Definition 3—without making equality vacuous as it would be on the distinct-message domain of Principle 1—fix a pair of distinct public nonces $n_1 \neq n_2 \in C_3$ in $P_{\text{pub}}$ and instantiate $(\mathcal{F}_{\text{IV}}, \mathcal{I}_{\text{eq}}, \Pi_{\text{eq}})$ as follows: $\mathcal{F}_{\text{IV}}$ is the family of fixed-depth adaptive modulated chains $E_{\text{mod}}$ mapping a plaintext pair $(m_1, m_2) \in (C_1 \times C_2)^2$ to the ciphertext pair $\vec{c} = \bigl(E_{\text{mod}}(m_1, n_1),\, E_{\text{mod}}(m_2, n_2)\bigr)$; $\mathcal{I}_{\text{eq}} \subseteq (C_1 \times C_2)^2$ is an admissible domain containing **both** equal pairs ($m_1 = m_2$) and unequal pairs ($m_1 \neq m_2$); and the target predicate is Axiom 3 plaintext equality, $\Pi_{\text{eq}}(m_1, m_2) \equiv (m_1 = m_2)$. Under interactive chosen-query and chosen-inverse access, we specify the oracle interface and freshness rule explicitly: forward queries submit a full plaintext–nonce pair $(m, n) \in (C_1 \times C_2) \times C_3$ and return $E_{\text{mod}}(m, n)$, with **pair-level forward freshness** disqualifying any run that queries either target pair $(m_1, n_1)$ or $(m_2, n_2)$ (while permitting queries under non-target nonces $n \notin \{n_1, n_2\}$); inverse queries forbid the target ciphertexts $c_1, c_2$ and follow either the **full-bijection inverse interface** (taking any triple $(x', y', z') \in C_1 \times C_2 \times C_3$ and returning $E_{\text{mod}}^{-1}(x', y', z') = (x, y, z)$) or the **nonce-checked decryption interface** (taking $(n, (x', y', z'))$, returning $(x, y)$ if the decrypted third coordinate equals $n$, and recording an explicit nonce-mismatch symbol in the transcript otherwise). Proving that no admissible public coordinate change can separate the nonce from the output—and more strongly, proving that $(\mathcal{F}_{\text{IV}}, \mathcal{I}_{\text{eq}}, \Pi_{\text{eq}})$ satisfies Definition 3(2) with a non-trivial lower bound (or Regime 1 under ciphertext-only access) under known-pair or fresh chosen-query/chosen-inverse access—remains an open proof obligation (Section 8).

## 7. Precision Sensitivity and Constructive Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$ can execute geometric constructions with exact precision on arbitrarily differentiated points. In any physically realizable or noise-bearing relational universe, however, geometric reversible chains confront observational perturbations. We prove a sharp uniform fixed-depth regularity bound for Form III (extending to joint state and anchor perturbations) alongside local principal reciprocal stretch for area-preserving shears, prove that even inside any prescribed margin from the circle boundary a single infinite sequence of interior anchors can drive antipodal plaintexts arbitrarily close, and then prove a conditional arbitrary-depth reliability theorem for a constructive discrete-permutation regime inside the seven axioms.

### 7.1 Uniform Fixed-Depth Regularity, Local Principal Stretch, and the Finite-Scale Criterion

We analyze Form III on $C_1 \times C_2$ using the external real embedding of Section 4.3, recalling that $C_1, C_2$ and their open disks represent potential compass loci. A remarkable geometric property of the double-swing operator is that its sensitivity stays uniformly bounded across **all** strictly interior anchors—even as an anchor approaches the circle boundary—supplying the family-wide inverse-continuity bound invoked in Section 5.3 without imposing a radial safety margin away from the boundary.

**Proposition 5 (Sharp Uniform Fixed-Depth Lipschitz Bound for Form III).** Let $C_1, C_2$ be congruent circles of common radius $R$ in the external real embedding of $\Pi$, equipped with the maximum component chord metric $d_{\text{chord}}$ (representing the product dissimilarity of Section 4.3) and the maximum intrinsic angular distance $d_{\angle}$ (shortest arc angle in $[0, \pi]$ on each circle). Define the Pell–Lucas sequence $(L_m)_{m \ge 0}$ by

$$
L_0 = 1, \qquad L_1 = 3, \qquad L_m = 2 L_{m-1} + L_{m-2} = \frac{(1 + \sqrt{2})^{m+1} + (1 - \sqrt{2})^{m+1}}{2} \quad (m \ge 2),
$$

giving $1, 3, 7, 17, 41, \dots$ and asymptotic growth $\frac{1 + \sqrt{2}}{2}(1 + \sqrt{2})^m$. Then for **every** depth $m \ge 0$, every choice of strictly interior anchors $(k_1, \dots, k_m)$, and the resulting depth-$m$ alternating Form III chain $E$ on $C_1 \times C_2$:

1. Both $E$ and $E^{-1}$ are Lipschitz with constant at most $L_m$ in the maximum angular distance $d_{\angle}$.

2. Both $E$ and $E^{-1}$ are Lipschitz with the **same** constant at most $L_m$ in the maximum chord metric $d_{\text{chord}}$ (independent of the radius $R$ and of all interior anchor locations):

   $$
   d_{\text{chord}}(p, q) \le L_m\, d_{\text{chord}}\bigl(E(p), E(q)\bigr) \quad \text{and} \quad d_{\text{chord}}\bigl(E(p), E(q)\bigr) \le L_m\, d_{\text{chord}}(p, q)
   $$

   for all $p, q \in C_1 \times C_2$.

3. *Sharpness:* For every depth $m \ge 1$, the constant $L_m$ is sharp over the depth-$m$ Form III family for both $E$ and $E^{-1}$ in both $d_{\angle}$ and $d_{\text{chord}}$: the supremum of $d(E(p), E(q)) / d(p, q)$ (and of $d(E^{-1}(p), E^{-1}(q)) / d(p, q)$) over valid chains with distinct constructible strictly interior anchors and distinct constructible points $p, q \in C_1 \times C_2$ equals $L_m$.

*Proof.* Because chord-swing constructions are homogeneous under uniform scaling, normalize both circles to unit radius ($R = 1$) centered at the origin, parameterize the driving circle by $x(u) = (\cos u, \sin u)$, and let $k$ be any strictly interior anchor ($|k| < 1$). Put $s(u) = |x(u) - k| \in (0, 2)$ and $e(u) = (x(u) - k)/s(u)$, so that $k = x - s e$ with $|e| = 1$. Expanding $|k|^2 = |x - s e|^2 < 1$ gives $1 - 2s(x \cdot e) + s^2 < 1$, whence $x \cdot e > s/2$. Because $x'(u)$ is a unit tangent vector orthogonal to $x(u)$, $\{x(u), x'(u)\}$ is an orthonormal basis, so

$$
|s'(u)| = |x'(u) \cdot e| = \sqrt{1 - (x(u) \cdot e)^2} < \sqrt{1 - s(u)^2/4}.
$$

A single swing of unit-circle chord length $s$ rotates by central angle $2\arcsin(s/2)$, so the double-swing angle is $f_k(u) = 4\arcsin(s(u)/2)$. Differentiating cancels the square-root singularity identically:

$$
|f_k'(u)| = \frac{2|s'(u)|}{\sqrt{1 - s(u)^2/4}} < 2.
$$

[Lean proof of the angular formula and derivative bound](lean/RelationalCrypto/Models/AngularSwing.lean)

Now track the two component angular gaps $(A_j, B_j)$ separately across rounds, starting from $A_0, B_0 \le e_0 = d_{\angle}(p, q)$. In a Type-I round $\Phi_k(u, v) = (u, v + f_k(u))$ (or its inverse $(u, v - f_k(u))$), the first component is unchanged while integrating along the shortest arc gives $|f_k(u_1) - f_k(u_2)| \le 2 A_j$, yielding $(A_{j+1}, B_{j+1}) \le (A_j,\, B_j + 2 A_j)$. Symmetrically, a Type-II round $\Psi_k$ (or $\Psi_k^{-1}$) yields $(A_{j+1}, B_{j+1}) \le (A_j + 2 B_j,\, B_j)$. Because Type-I and Type-II rounds alternate, induction on $j$ shows that after $j \ge 1$ rounds the updated component (which drives round $j + 1$) is bounded by $L_j e_0$ while the fixed component (to be updated in round $j + 1$) is bounded by $L_{j-1} e_0$: at $j = 1$ the bounds are $\{L_0 e_0, L_1 e_0\} = \{e_0, 3 e_0\}$, and at step $j + 1$ the updated bound becomes $L_{j-1} e_0 + 2 L_j e_0 = L_{j+1} e_0$. Thus $d_{\angle}(E(p), E(q)) \le L_m\, d_{\angle}(p, q)$, and the identical argument applies to $E^{-1}$, proving (1).

For (2), let $\theta = d_{\angle}(p, q) \in (0, \pi]$ and $\theta' = d_{\angle}(E(p), E(q)) \in [0, \pi]$, so $d_{\text{chord}}(p, q) = 2R\sin(\theta/2)$ and $d_{\text{chord}}(E(p), E(q)) = 2R\sin(\theta'/2)$ with $\theta' \le L_m \theta$. If $\theta' \le \theta$, then $\sin(\theta'/2) \le \sin(\theta/2) \le L_m \sin(\theta/2)$ immediately since $L_m \ge 1$. If $\theta' > \theta$, concavity of $\sin$ on $[0, \pi/2]$ implies that $\sin(\alpha)/\alpha$ is strictly decreasing on $(0, \pi/2]$, whence

$$
\frac{\sin(\theta'/2)}{\theta'/2} < \frac{\sin(\theta/2)}{\theta/2} \;\Longrightarrow\; 2R\sin(\theta'/2) < \frac{\theta'}{\theta}\, 2R\sin(\theta/2) \le L_m\, d_{\text{chord}}(p, q).
$$

Applying the same inequality to $E^{-1}$ yields the reverse bound, proving (2) without any $\pi/2$ loss. [Lean proof of the fixed-depth upper bounds](lean/RelationalCrypto/Models/FixedDepth.lean)

For (3), normalize $R = 1$ and consider the limiting boundary chain $E^{(0)}$ placing all $m$ driving anchors at a constructible angular zero on each circle, where $f_0(w) = 4\arcsin(|\sin(w/2)|) = 2|w|$ on $[-\pi, \pi]$. Starting at $p = (0, 0)$ (fixed by every round) and $q = (u, u)$ with $u > 0$ small enough that $L_m u < \pi$, every positive-branch shift equals $2w$, so after $m$ alternating rounds the coordinates of $E^{(0)}(q)$ are $\{L_m u, L_{m-1} u\}$, giving $d_{\angle}(E^{(0)}(p), E^{(0)}(q)) = L_m u = L_m d_{\angle}(p, q)$ and $d_{\text{chord}}(E^{(0)}(p), E^{(0)}(q)) / d_{\text{chord}}(p, q) = \sin(L_m u / 2)/\sin(u / 2) \to L_m$ as $u \to 0^+$. For any $\delta > 0$, pick $u > 0$ small enough that $\sin(L_m u / 2)/\sin(u / 2) > L_m - \delta/2$; by continuity of the depth-$m$ map in anchors and inputs up to the boundary (quantified in Corollary 2 below) and density of constructible points in the open disks and on the circles, perturbing all $m$ anchors inward to distinct constructible interior points and taking constructible points $p', q'$ sufficiently close to $p, q$ yields ratios strictly exceeding $L_m - \delta$ in both $d_{\angle}$ and $d_{\text{chord}}$. For $E^{-1}$, applying the limiting inverse chain $(E^{(0)})^{-1}$ to $(0, 0)$ and $(-u, -u)$ subtracts $2|w|$ from negative coordinates at each round, producing $\{-L_m u, -L_{m-1} u\}$ and the identical sharpness limit $L_m$. [Lean proof with constructible sharpness witnesses](lean/RelationalCrypto/Models/CircleCoordinates.lean) $\blacksquare$

![Double-swing angular shift function f_k(u) and uniform slope bound](figures/double_swing_angle_curve.svg)

*Figure 22.* Lifted double-swing angular shift $f_k(u) = 4\arcsin(|x(u) - k|/2)$ on a unit circle ($R = 1$) for interior anchor radii $|k| \in \{0.25, 0.60, 0.90\}$ alongside the sharp boundary limit $f_0(u) = 2|u|$ (Proposition 5). Every strictly interior anchor satisfies $|f_k'(u)| < 2$ uniformly while folding $C_1$ two-to-one around its anchor diameter ($u = 0$).

Proposition 5 settles the exact worst-case fixed-depth state sensitivity of Form III: across the entire anchor family, the sharp Lipschitz constant is $L_m \sim \frac{1+\sqrt{2}}{2}(1+\sqrt{2})^m$ in both angular and chord metrics, supplying the exact family-wide scale bound of Section 5.3 without imposing a radial safety margin. Tracking both coordinates separately also tightens the uniform fixed-depth bound when the *anchor parameters* themselves are perturbed.

**Corollary 2 (Uniform Fixed-Depth Joint State-and-Anchor Sensitivity for Form III).** Let $E$ and $E'$ be two depth-$m$ alternating Form III chains on congruent circles $C_1, C_2$ of common radius $R$, with strictly interior anchor sequences $(k_1, \dots, k_m)$ and $(k'_1, \dots, k'_m)$ satisfying $|k_j - k'_j| \le h R$ for each round $j$ (where $0 \le h \le 2$), and define the modulus

$$
\omega(h) = 4\arccos\!\left(1 - \frac{h}{2}\right), \qquad 0 \le h \le 2.
$$

Then for any states $p, p' \in C_1 \times C_2$ with initial angular separation $e_0 = d_{\angle}(p, p')$, both forward encryption and inverse decryption satisfy

$$
d_{\angle}\bigl(E(p), E'(p')\bigr) \le L_m\, e_0 + \frac{L_m - 1}{2}\,\omega(h) \quad \text{and} \quad d_{\angle}\bigl(E^{-1}(p), (E')^{-1}(p')\bigr) \le L_m\, e_0 + \frac{L_m - 1}{2}\,\omega(h),
$$

uniformly across all strictly interior anchor placements (including anchors arbitrarily close to the circle boundary).

*Proof.* Normalize to unit radius ($R = 1$). At any fixed driving point $x$, displacing an interior anchor from $k$ to $k'$ by at most $h$ changes the chord length $s = |x - k| \in (0, 2)$ by at most $|s - s'| \le |k - k'| \le h$ by the triangle inequality. On $[0, 2)$, the double-swing angle $g(s) = 4\arcsin(s/2)$ has positive, strictly increasing derivative $g'(s) = 2/\sqrt{1 - s^2/4}$. Consequently, for any $s_1, s_2 \in [0, 2]$ with $|s_1 - s_2| \le h$, the largest possible angular increment occurs at the right endpoint (where $g(2) = 2\pi$ is the limiting angle):

$$
|g(s_2) - g(s_1)| \le g(2) - g(2 - h) = 4\left(\frac{\pi}{2} - \arcsin\!\left(1 - \frac{h}{2}\right)\right) = 4\arccos\!\left(1 - \frac{h}{2}\right) = \omega(h).
$$

Set $C_j = \frac{L_j - 1}{2}$ (so $C_0 = 0$, $C_1 = 1$, and $2 C_j + C_{j-1} + 1 = \frac{2 L_j + L_{j-1} - 1}{2} = C_{j+1}$ for $j \ge 1$). Tracking the two component angular errors $(A_j, B_j)$ between $E$ and $E'$ across rounds, inserting the intermediate state evolved under round $j$ of $E$ gives $(A_{j+1}, B_{j+1}) \le (A_j,\, B_j + 2 A_j + \omega(h))$ for Type-I rounds and $(A_{j+1}, B_{j+1}) \le (A_j + 2 B_j + \omega(h),\, B_j)$ for Type-II rounds. By induction on $j$, after $j \ge 1$ alternating rounds the updated component is bounded by $L_j e_0 + C_j \omega(h)$ and the fixed component by $L_{j-1} e_0 + C_{j-1} \omega(h)$, yielding $d_{\angle}(E(p), E'(p')) \le L_m e_0 + \frac{L_m - 1}{2}\omega(h)$. Because inverse rounds simply reverse the sign of the swing angle, the identical bound holds in decryption order for $E^{-1}$ and $(E')^{-1}$. [Lean proof of Corollary 2](lean/RelationalCrypto/Models/AnchorSensitivity.lean) $\blacksquare$

To examine local sensitivity analytically via the external real embedding, equip the real torus completing $C_1 \times C_2$ with its **flat product tangent metric** (arc-length on each factor circle, reflecting synthetic circle tangents in Euclid, *Elements*, III.16–18) and its induced **Euclidean product area form** (reflecting synthetic shear area invariance in Euclid, *Elements*, I.35).

**Theorem 5 (Local Principal Reciprocal Stretch).** Let $E$ be any finite composition of Form III chord-swing shear rounds (or more generally, any smooth, area-preserving bijection on the flat real torus completing $C_1 \times C_2$ equipped with its flat product tangent metric and product area form; each chord-swing round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$ rigidly along itself and therefore preserves product area). At any point $p \in C_1 \times C_2$ where the differential $dE_p$ is non-isometric, let $v_+, v_-$ denote the two orthogonal **principal stretch directions** of $dE_p$ with respect to the tangent metric. If $dE_p$ stretches infinitesimal segments along $v_+$ in a Thalesian proportion $(o, v) : (o, u)$ strictly greater than congruence ($B(o, u, v)$ and $u \neq v$), then area preservation forces $dE_p$ to contract infinitesimal segments along the orthogonal principal direction $v_-$ in the exact reciprocal proportion $(o, u) : (o, v)$. Consequently, the inverse differential $d(E^{-1})_{E(p)}$ expands infinitesimal ciphertext perturbations along the image direction $dE_p(v_-)$ in the exact same stretching proportion $(o, v) : (o, u)$. [Lean proof using the forward and inverse differentials](lean/RelationalCrypto/Models/PrincipalStretch.lean)

*Proof.* Under the flat product tangent metric, the singular value decomposition of the linear map $dE_p$ maps an infinitesimal tangent disk to an ellipse whose orthogonal semi-axes are aligned with the image principal directions $dE_p(v_+)$ and $dE_p(v_-)$. Because $E$ preserves product area, the product of the two principal stretch ratios equals unity (congruence of area): expanding along $v_+$ by $(o, v) : (o, u)$ forces contraction along $v_-$ by $(o, u) : (o, v)$. Applying $d(E^{-1})_{E(p)} = (dE_p)^{-1}$ reverses the two principal ratios, expanding infinitesimal perturbations along $dE_p(v_-)$ by $(o, v) : (o, u)$. $\blacksquare$

![Local principal reciprocal stretch of an area-preserving differential](figures/local_reciprocal_stretch.svg)

*Figure 23.* Local principal reciprocal stretch (Theorem 5): an area-preserving differential $dE_p$ maps an infinitesimal tangent disk at $p$ to an equal-area ellipse stretched by $\lambda = (o, v):(o, u)$ along $v_+$ and contracted by $\lambda^{-1}$ along the orthogonal direction $v_-$, forcing $d(E^{-1})_{E(p)}$ to amplify perturbations along $dE_p(v_-)$ by $\lambda$.

**Why Infinitesimal Stretch Alone Does Not Force Finite-Scale Breakdown.** Theorem 5 is strictly local: large principal derivatives do *not* by themselves prove that uniform recovery breaks down at a fixed **finite** plaintext tolerance $\eta$ under a fixed worst-case ciphertext **error budget** $\varepsilon_0$. For a concrete analytic test on the flat torus, consider the family of smooth area-preserving shears $E_n(u, v) = (u, v + n^{-1}\sin(n^2 u))$ for positive integers $n$. Their maximum principal shear derivative grows unboundedly like $n$, yet $E_n^{-1}$ moves every point by at most $1/n$; hence two ciphertexts within $\varepsilon_0$ have pre-images within $\varepsilon_0 + 2/n$, so for any fixed $\eta > 0$, choosing $\varepsilon_0 = \eta / 2$ guarantees recovery within $\eta$ for all sufficiently large $n$.

**The Finite-Scale Recovery Guarantee and Breakdown Criterion.** Stated purely in terms of constructible points on the intrinsic ciphertext locus $C_1 \times C_2$ and the product dissimilarity $d$ of Section 4.3 (represented analytically by $d_{\text{chord}}$), let $\mathcal{E}$ be a family of bijective chains on $C_1 \times C_2$, fix a worst-case ciphertext **error budget** $\varepsilon_0$ and an inclusive plaintext tolerance $\eta$. Uniform worst-case recovery by the exact inverse decoder $E^{-1}$ across $\mathcal{E}$ is the quantified guarantee

$$
\forall E \in \mathcal{E},\; \forall m \in C_1 \times C_2,\; \forall \tilde{c} \in C_1 \times C_2,\qquad d\bigl(\tilde{c}, E(m)\bigr) \le \varepsilon_0 \;\Longrightarrow\; d\bigl(E^{-1}(\tilde{c}), m\bigr) \le \eta.
$$

Because every $E \in \mathcal{E}$ is a bijection on $C_1 \times C_2$ (putting $m_1 = m$ and $m_2 = E^{-1}(\tilde{c})$, so $\tilde{c} = E(m_2) \in C_1 \times C_2$), this guarantee fails **if and only if** the family produces macroscopic separation collapse—specifically, a chain $E \in \mathcal{E}$ and plaintexts $(m_1, m_2) \in (C_1 \times C_2)^2$ whose ciphertext separation is at most $\varepsilon_0$ while their plaintext separation is **strictly greater than $\eta$**:

$$
d\bigl(E(m_1), E(m_2)\bigr) \le \varepsilon_0 \quad \text{and} \quad d(m_1, m_2) > \eta.
$$

*(If one instead imposes a strict plaintext tolerance $< \eta$, the final two inequalities become $< \eta$ in the guarantee and $\ge \eta$ in its negation.)* Notice that even a single bad shallow chain suffices to violate a uniform bound over an entire family $\mathcal{E}$; to assert breakdown specifically at **arbitrarily large depths**, one requires that beyond every depth threshold $M$, there exist a chain $E \in \mathcal{E}$ of depth at least $M$ and plaintexts $(m_1, m_2)$ satisfying $d(E(m_1), E(m_2)) \le \varepsilon_0$ and $d(m_1, m_2) > \eta$. We now prove a strong positive collapse result for Form III: even when anchors are confined inside an arbitrarily small open disk around each circle center (keeping an arbitrary safety margin away from the circle boundary), a *single* infinite sequence of distinct constructible anchors drives a fixed pair of antipodal constructible plaintexts arbitrarily close together.

**Theorem 6 (Bounded-Margin Single-Sequence Antipodal Collapse in Form III).** Let $C_1, C_2$ be congruent circles of common radius $R$ in $\Pi$, and fix any allowable anchor radius $0 < r_{\max} < R$ around each center $o_1, o_2$ (leaving an arbitrary radial safety margin $R - r_{\max} > 0$ from the circle boundary). Then there exist a single fixed pair of antipodal constructible plaintexts $p, q \in C_1 \times C_2$ (with $d_{\text{chord}}(p, q) = 2R$) and a single infinite alternating sequence of pairwise distinct constructible anchors $k_1, k_2, \dots \in \Pi$ lying strictly inside the open disks of radius $r_{\max}$ around $o_1, o_2$ (and distinct from $o_1, o_2$) such that the depth-$m$ Form III prefix chains $E_m$ satisfy

$$
\lim_{m \to \infty} d_{\text{chord}}\bigl(E_m(p), E_m(q)\bigr) = 0.
$$

In particular, for **every** plaintext tolerance $0 < \eta < 2R$, every nonzero error budget $\varepsilon_0 > 0$, and every depth threshold $M$, all sufficiently deep prefixes $E_m$ ($m \ge M$) satisfy $d_{\text{chord}}(p, q) = 2R > \eta$ and $d_{\text{chord}}(E_m(p), E_m(q)) < \varepsilon_0$.

*Proof.* By homogeneity, normalize $R = 1$ (so $0 < r_{\max} < 1$) and fix $0 < r < r_{\max}$. On $[0, 2)$, the double-swing angle $g(s) = 4\arcsin(s/2)$ has derivative $g'(s) = 2/\sqrt{1 - s^2/4} \ge 2$. Consider any intermediate round whose two driving points $P, Q$ on the driving unit circle have shortest angular gap $a \in (0, \pi]$ and chord length $d = |Q - P| = 2\sin(a/2) > 0$. Working in coordinates centered on that circle, set $k_{\pm} = \pm r(Q - P)/d$ (each at distance $r < r_{\max}$ from the center). Putting $s_P = |P - k_+|$ and $s_Q = |Q - k_+|$, expanding squares gives $s_P^2 - s_Q^2 = 2((Q - P) \cdot k_+) = 2rd$, while the triangle inequality gives $s_P + s_Q \le 2(1 + r)$. Combined with $g'(s) \ge 2$ and $d = 2\sin(a/2) \ge 2a/\pi$ on $(0, \pi]$, this yields

$$
g(s_P) - g(s_Q) \ge 2(s_P - s_Q) = \frac{4rd}{s_P + s_Q} \ge \frac{2rd}{1 + r} \ge c a, \qquad c = \frac{4r}{\pi(1 + r)} > 0,
$$

and symmetrically $g(|Q - k_-|) - g(|P - k_-|) \ge c a$ at $k_-$. Because the rotation difference vanishes at the center, varying the anchor radially from the center to $k_+$ or $k_-$ varies the net change in the oriented angular gap on the target circle continuously from $0$ across at least $[0, c a]$ in either sign—so we can reduce the target gap by any prescribed amount in $(0, c a)$. Moreover, any anchor on the constructible perpendicular bisector $H(P, Q)$ satisfies $|P - k| = |Q - k|$ and leaves the target gap **identically unchanged** (a *neutral* anchor); repeated bisection along $H(P, Q)$ inside the open disk of radius $r_{\max}$ yields infinitely many distinct constructible neutral anchors avoiding all previously used anchors.

Initialize $p, q \in C_1 \times C_2$ as constructible antipodes on both circles, so both initial angular gaps equal $\pi$ ($d_{\text{chord}}(p, q) = 2$), and fix $0 < \lambda < \min(1/4, c/4)$. We construct the infinite anchor sequence inductively in two-round blocks (Type I followed by Type II), maintaining the invariant that at the start of each block the two current angular gaps $a_1, a_2 \in (0, \pi]$ satisfy $t \le 2a$, where $t = \max(a_1, a_2)$ and $a = \min(a_1, a_2)$ (initially $t = a = \pi$). Within each block:

1. In the round that updates the circle holding the larger gap $t$ (driven by the circle holding $a$), since $t \le 2a$ and $\lambda < c/4$ we have $2\lambda t \le 4\lambda a < c a$. By the Intermediate Value Theorem along the segment from the center to $k_+$ or $k_-$, there exists an interior point of radius $< r$ achieving a gap reduction of $\frac{3}{2}\lambda t \in (\lambda t, 2\lambda t)$, and hence by continuity a nonempty open ball inside the allowable open disk (avoiding the center) on which every anchor reduces $t$ by some $\delta \in (\lambda t, 2\lambda t)$. Density of constructible (rational) points in $\mathbb{R}^2$ supplies a constructible anchor in this open ball distinct from every previously chosen anchor.

2. In the other round of the block, pick a constructible neutral anchor on the perpendicular bisector of the driving pair inside the allowable disk, avoiding all previously used anchors; this leaves both angular gaps unchanged (whether executed first or second in the block).

Because $\lambda < 1/4$, the updated gap satisfies $t_{\text{new}} = t - \delta \in \bigl((1 - 2\lambda)t,\, (1 - \lambda)t\bigr) \subset (t/2,\, t) \subset (0, \pi]$. If $t_{\text{new}} \ge a$, then $t_{\text{new}} < t \le 2a$; if $t_{\text{new}} < a$, then $a \le t < 2 t_{\text{new}}$. In both cases the invariant $t' \le 2 a'$ is preserved for the next block, while the product of the two gaps shrinks by a factor strictly less than $1 - \lambda$: $a'_1 a'_2 < (1 - \lambda) a_1 a_2$. After $n$ blocks, $\max(a_1^{(n)}, a_2^{(n)})^2 \le 2 a_1^{(n)} a_2^{(n)} < 2(1 - \lambda)^n \pi^2 \to 0$, and odd-depth prefixes lie between consecutive even-depth gaps because each neutral round preserves both gaps and each active round shrinks the larger one. Thus $d_{\text{chord}}(E_m(p), E_m(q)) \le R\, d_{\angle}(E_m(p), E_m(q)) \to 0$ as $m \to \infty$. [Lean proof on the generated circles](lean/RelationalCrypto/Models/RealizedCircleChain.lean) $\blacksquare$

![Bounded-margin antipodal collapse step geometry](figures/antipodal_collapse_step.svg)

*Figure 24.* Bounded-margin single-sequence collapse geometry (Theorem 6): inside any prescribed open disk $D(o; r_{\max})$ ($r_{\max} < R$), anchors on the perpendicular bisector $H(P, Q)$ leave the target angular gap unchanged (neutral rounds), while active anchors along $\pm r(Q - P)/d$ create unequal chords $s_P > s_Q$ that contract the larger target gap by a bounded fraction in each block.

Theorem 6 is fully compatible with Proposition 5's sharp fixed-depth bound $L_m$ (each finite prefix $E_m$ remains uniformly Lipschitz, while the collapsing sequence grows deeper with a single fixed anchor sequence inside any prescribed safety margin). Crucially, Theorem 6 is an **existential** result constructing an anchor sequence tailored to the antipodal pair $(p, q)$; determining how separation behaves along an *independently prescribed* (or generic) infinite anchor sequence—as well as in Form IV—remains open (Section 8).

### 7.2 Constructive Discrete-Permutation Regime: Conditional Arbitrary-Depth Reliability

Whereas Section 7.1 asks when end-to-end recovery fails under a ciphertext error budget $\varepsilon_0$ without intermediate correction, guaranteeing exact symbol recovery at arbitrary round depth requires a complementary modeling assumption—a fixed nonzero **per-round error budget** $\varepsilon_{\max}$ within a specified **error locus**, paired with exact post-round snapping—together with a discrete-permutation structure constructed entirely inside the seven relational axioms. Note that raw Form III rounds on $C_1 \times C_2$ do not in general map a finite subset of points onto itself; rather, the construction below defines a **separate constructive discrete regime** embedded inside the constructible Euclidean loci of Section 4, illustrating how noise-immune digital cryptography arises inside our seven-axiom ontology.

Because Section 4.1 defines $D(p; \varepsilon_{\max})$ over $\Pi$, specify the admissible error neighborhood around a state $p$ on a circle $C \subset \Pi$ as $D(p; \varepsilon_{\max}) \cap C$ when perturbations remain constrained to $C$, or $D(p; \varepsilon_{\max}) \cap \Pi$ when observational noise can displace states off $C$ into the ambient plane $\Pi$.

**Construction (Discrete-Permutation Regime on $C$).** Fix a finite collection of distinct posited **canonical representatives** $\Sigma = \{p_1, p_2, \dots, p_N\} \subset C$ (syntactically labeled under Axiom 3, representing a finite symbol alphabet) together with pairwise disjoint open **decoding arcs** $I_1, I_2, \dots, I_N \subset C$ such that $p_i \in I_i$ for each label $i$, subject to three constructive conditions:

1. **Locus-Scoped Decoding Margins:** For every canonical representative $p_i \in \Sigma$, its entire intrinsic error neighborhood on $C$ lies strictly inside its own decoding arc:

   $$
   D(p_i; \varepsilon_{\max}) \cap C \subset I_i.
   $$

   Equivalently, each $p_i$ sits strictly farther than $\varepsilon_{\max}$ (in chord distance along $C$) from both endpoints of $I_i$. *(Ambient-plane noise: if observational perturbations may move states off $C$ into $\Pi$, replace the arcs $I_i \subset C$ by pairwise disjoint open neighborhoods $I_i \subset \Pi$ satisfying $D(p_i; \varepsilon_{\max}) \cap \Pi \subset I_i$.)*

2. **Active Contraction (Exact Snapping):** Declare a **contractive Axiom 7 snapping rule** $\kappa$ on $\bigcup_i I_i$ mapping every point $q \in I_i$ to its canonical representative $\kappa(q) = p_i$. (Passive labeling without snapping is insufficient: if the next round reacts to exact sub-threshold drift inside $I_i$, perturbations can accumulate across rounds and leak positional information.)

3. **Canonical Round Permutations:** Each noiseless Axiom 7 round law $R$ in the chain (and its inverse $R^{-1}$) restricts to a **bijection (permutation)** on the finite canonical set $\Sigma$: $R(\Sigma) = \Sigma$. (Snapping alone restores a symbol within its margin; permuting $\Sigma$ ensures no two distinct intended symbols ever merge into the same representative, preserving exact reversibility.)

![Constructive discrete-permutation regime and active snapping on circle C](figures/discrete_permutation_snapping.svg)

*Figure 25.* Constructive discrete-permutation regime on $C$ (Proposition 6): canonical representatives $\Sigma = \{p_1, \dots, p_N\}$ sit inside pairwise disjoint open decoding arcs $I_1, \dots, I_N$ with intrinsic error neighborhoods $D(p_i; \varepsilon_{\max}) \cap C \subset I_i$; active contraction $\kappa(\tilde{q}_j) = p_i$ snaps each post-round noisy state back to its exact representative prior to the next round permutation $R_{j+1}$.

**Proposition 6 (Conditional Arbitrary-Depth Reliable Discrete Recovery).** Consider any finite chain of Axiom 7 round laws $E = R_m \circ \dots \circ R_1$ satisfying conditions (1)–(3) above, conditional on each round's observed noisy output $\tilde{q}_j$ staying inside the designated error locus within the per-round error budget $\varepsilon_{\max}$ of the noiseless image $R_j(q_{j-1})$, followed immediately by exact active contraction $q_j = \kappa(\tilde{q}_j)$. Then:

1. For every initial canonical plaintext $q_0 = p \in \Sigma$ and every round step $j$, the contracted state $q_j$ equals the exact noiseless round image $(R_j \circ \dots \circ R_1)(p) \in \Sigma$ identically.

2. Executing the inverse chain $R_m^{-1}, \dots, R_1^{-1}$ in reverse order under the same per-round error budget $\varepsilon_{\max}$ and post-round snapping $\kappa$ recovers the original plaintext $p \in \Sigma$ identically, regardless of chain depth $m$.

*Proof.* We proceed by finite induction on the round step $j$. For $j = 0$, $q_0 = p \in \Sigma$ holds by initialization. Suppose after step $j - 1$ that $q_{j-1}$ equals the exact noiseless canonical representative $s_{j-1} = (R_{j-1} \circ \dots \circ R_1)(p) \in \Sigma$. By condition (3), the noiseless image $s_j = R_j(s_{j-1})$ belongs to $\Sigma$, say $s_j = p_i$. By the per-round error budget in the designated error locus, the noisy output $\tilde{q}_j$ belongs to $D(p_i; \varepsilon_{\max}) \cap C$ (or $\cap \Pi$ for ambient-plane noise). By condition (1), $\tilde{q}_j \in I_i$. By condition (2), active contraction yields $q_j = \kappa(\tilde{q}_j) = p_i = s_j$, completing the induction for (1). Because each $R_j^{-1}$ also permutes $\Sigma$ by condition (3), the identical induction applied to $R_m^{-1}, \dots, R_1^{-1}$ starting from $q_m = E(p) \in \Sigma$ recovers $p$ identically at every depth, establishing (2). $\blacksquare$

Note that Proposition 6 requires only pairwise disjoint open decoding arcs satisfying condition (1), even if two adjacent open arcs share an endpoint and leave no positive-width gap between them. If one further extends $\kappa$ to a continuous transition map across the real completion of $C$, one separately imposes **positive-width buffer arcs** separating the closures of adjacent decoding arcs $I_a, I_b$; traversing such a buffer arc must then pass through intermediate states between $p_a$ and $p_b$, whereas under the conditions of Proposition 6 no valid state ever leaves $\bigcup_i I_i$ or enters a buffer arc. Together, conditions (1)–(3) and Proposition 6 show constructively how discrete symbol alphabets, bijective round permutations, and noise-immune operations arise as a conditional regime inside the seven relational axioms.

## 8. Relation to Existing Literature and Open Questions

The framework developed here connects concepts from five distinct traditions:

* **Synthetic Geometry:** Defining Euclidean space from comparative dissimilarity and equidistance follows Euclid's *Elements* (Books I, III, V, and VI), Mario Pieri's point-and-sphere geometry (Pieri, 1908), Alfred Tarski's number-free axiomatization of elementary geometry (Tarski, 1959; Tarski and Givant, 1999), and constructive Tarski geometry (Beeson, 2015). Rather than adjoining second-order Dedekind continuity, our construction uses explicit finite-output compass-and-straightedge generation inside an Archimedean Euclidean model, providing line–circle and circle–circle crossing closure without uncreated transcendental points.

* **Relational Physics:** Deriving relational duration and step comparison from coupled state variations without a background clock follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian Barbour (1999), and Carlo Rovelli's theory of partial observables (Rovelli, 2002).

* **Symmetric, Epistemic, and Abstract Cryptography:** Preventing chain collapse through incompatible operations reflects Claude Shannon's product ciphers (Shannon, 1949), Horst Feistel's cross-coupled networks (Feistel, Notz, and Smith, 1975), Michael Luby and Charles Rackoff's round bounds (Luby and Rackoff, 1988), and Xuejia Lai and James L. Massey's incompatible-group principle (Lai and Massey, 1991; Lai, Massey, and Murphy, 1991). Because each chord-swing round slides one circle coordinate by an amount determined by the other, Form III has the shape of a Feistel network over a circle rather than over bit strings, and the three-round chosen-inverse invariant of Proposition 4 is the geometric counterpart of the known failure of three-round Feistel ciphers over abelian groups (Patel, Ramzan, and Sundaram, 2003) and over arbitrary groups (Hougaard, 2017) to resist chosen-inverse queries. The epistemic side of Definition 3—defining possibilistic secrecy by which hidden facts an adversary's local transcript cannot rule out—has a close precedent in Joseph Halpern and Kevin O'Neill's possibilistic framework for secrecy in multiagent systems (Halpern and O'Neill, 2008), to which Postulate B adds a synthetic geometric operation budget. Stripping away Turing machines parallels Ueli Maurer and Renato Renner's *Abstract Cryptography* (Maurer and Renner, 2011), though the present work replaces abstract algebraic converters with pre-geometric and synthetic compass-and-straightedge constructions.

* **Geometric Cryptography:** Performing cryptographic computation by ruler-and-compass construction on geometric quantities was proposed by Mike Burmester, Ronald Rivest, and Adi Shamir (1997), who built a zero-knowledge identification scheme on the impossibility of trisecting an angle. Edward Ruggeri (2007) surveys cryptographic primitives in that compass-and-straightedge model, including translation by a secret point as its one-time-pad analogue (compare Form I). David Woodruff and Marten van Dijk (2002) prove a shared-field impossibility theorem in an unbounded model allowing the four rational field operations and random sampling of real numbers—showing that any value computable by both parties over a public channel is also computable by an eavesdropper—while explicitly leaving the extension of their encryption and signature conclusions to ruler-and-compass square-root constructions conjectural; this aligns with our taking privately shared laws as an explicit assumption (Postulate E) while highlighting the algebraic role of square-root circle intersections in $\Pi$. Ruggeri also observes that secrets drawn from a countable set can be enumerated; in our setting this bears only on finitely decidable tasks, where it reduces to ordinary exhaustive search bounded by the construction depth of the private law, and not on Regime 1, where at least one compatible instance survives every admissible transcript for each truth value of the target predicate so exhaustive enumeration cannot certify a verdict. The present work differs in deriving finite comparison configurations from pre-geometric axioms and generating the public domain within an ambient Euclidean model, in using possibilistic rather than probabilistic secrecy, and in constructing reusable reversible round ciphers rather than identification protocols.

* **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely synthetic, compass-and-straightedge relative of stretch-and-fold chaotic maps such as Smale's horseshoe (Smale, 1967) and the Hénon map (Hénon, 1976), and of area-preserving discretized Baker-map ciphers (Fridrich, 1998), while Section 7 connects to the precision-sensitivity trade-offs documented by Álvarez and Li (2006).

### Open Questions

1. **Non-Trivial Bounded-Work Lower Bounds for Reusable Geometric Ciphers (Forms III and IV):** While Regime 1 (unconditional ciphertext-only single-use unrecoverability) is proved in Proposition 1 and Theorem 2, proving a **non-trivial** bounded-work lower bound under Definition 3(2)—establishing finite-work decidability (with a decider that is itself fresh on every admissible instance whenever freshness is enforced, specifying the admissible set $\mathcal{I}$ and access interface explicitly) together with a worst-case or uniform lower bound on the caller's own non-oracle inspections, on query count, or growing super-linearly relative to the single-evaluation inspection count $|\mathcal{S}_T|$ (ruling out dummy schedule padding, Section 5.3)—for *any* reusable finite-chain construction remains open. Specifically: (a) for Form III, whether four rounds (which exit the affine class by Section 6.3) or any higher finite round count resist all short-witness sound procedures against higher-order geometric differential or algebraic-representation attacks; and (b) for Form IV, whether a finite number of adaptive modulated cycles resists all public nonce-separating coordinate changes and achieves cross-message unlinkability for the instantiated equality task $(\mathcal{F}_{\text{IV}}, \mathcal{I}_{\text{eq}}, \Pi_{\text{eq}})$ under the pair-level freshness and chosen-inverse interfaces specified in Section 6.4.

2. **Generic-Sequence Breakdown and Anchor-Error Sharpness in Chord-Swing Chains:** Proposition 5 settles the exact sharp uniform state Lipschitz constant $L_m = O\bigl((1 + \sqrt{2})^m\bigr)$ for depth-$m$ Form III chains in both angular and chord metrics, Corollary 2 bounds joint state and anchor perturbations by $L_m e_0 + \frac{L_m - 1}{2}\,\omega(h)$, Theorem 5 proves local principal reciprocal stretch, and Theorem 6 proves that for *any* positive allowable disk radius $r_{\max} < R$, there exists a single infinite sequence of distinct constructible anchors inside those disks driving a fixed antipodal pair arbitrarily close along every prefix. What remains open is whether macroscopic collapse occurs along an **independently prescribed** (or generic) infinite anchor sequence not tailored to a specific plaintext pair, whether analogous collapse holds for Form IV, and whether the separate anchor-error term $\frac{L_m - 1}{2}\,\omega(h)$ in Corollary 2 is sharp across depths.

3. **A Synthetic One-Wayness Conjecture:** Postulate B measures computational effort by the Axiom 4 inspections performed. Each inspection corresponds to one step on $R_\tau$. Formulating and classifying a geometric analog of one-way functions—asking whether there exists an invertible synthetic chain whose forward witness length grows linearly with round depth while every sound inverse or relation-certifying procedure requires witness length growing by iterated homothety—offers a coordinate-free reframing of foundational complexity theory.

4. **Non-Euclidean Relational Ciphers:** Our derivation imposed Euclid's parallel rule to obtain flat space and Thalesian proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic exponential divergence of geodesics *for free*, raising the question of whether hyperbolic comparative dissimilarity simplifies geometric mixing even further.

## 9. Conclusion

Cryptography does not fundamentally require integers, discrete alphabets, probability measures, abstract step-counting machinery, or an uncreated continuum of points as observer primitives. Tracing how cryptographic architecture evolves constructively from seven minimal relational axioms clarifies the exact role of each added layer and draws a sharp boundary between proved results and open problems:

1. **Pre-geometric single-use secrecy (proved):** Creation, binary distinguishability, Axiom 6 variation, and privately shared Axiom 7 laws (Postulate E) already suffice for reversible, unconditional ciphertext-only unrecoverability (*Form 0*, Proposition 1) in four rows—even under Axiom 1, without geometry, clocks, or effort bounds—while immediately revealing the equality relation exposed when a single law is reused.

2. **Constructive space and geometric step representation:** Choosing the comparisons under Axioms 4–5 by finite mark records, then extending those records at line and circle intersections, generates the compass-and-straightedge closure of the created equilateral seed. Section 4.3 interprets this domain in classical Archimedean Euclidean geometry and identifies the finite public setup points with their constructed positions (with order–transport compatibility, Proposition 3). The geometric model admits a nonreturning witness and consistent follower positions. Distinct modeled returns can give identical answers to every inspection on the clock creations (§5.1). A finite ruler represents the inspections performed in a run (Postulate B). Definition 3 uses this measure to state bounded-work possibilistic secrecy for a specified observable transcript.

3. **Geometric collapse, reversible synthetic ciphers, and open lower bounds:** Theorem 1 characterizes reconstruction in a depth-independent number of geometric instructions for isometric, similitude, and affine chains alongside logarithmic-query bisection for monotonic chains. Escaping these classes yields the reversible *Dual-Circle Chord-Swing Cipher* (Theorem 3, with a geometric schedule of 28 instructions per round and proved non-affinity through four rounds)—for which one and two rounds preserve shared-coordinate distance and three rounds obey a falsifiable chosen-inverse structural identity (Proposition 4)—and the reversible three-circle *Difference-Controlled Modulation* cipher whose first-round anchor depends injectively on both the private parameter and a public nonce (Theorem 4). Proving non-trivial bounded-work lower bounds (ruling out schedule padding) for these reusable families, including four-round sufficiency in Form III and cross-message unlinkability for $(\mathcal{F}_{\text{IV}}, \mathcal{I}_{\text{eq}}, \Pi_{\text{eq}})$ in Form IV, remains open.

4. **Sharp fixed-depth regularity, bounded-margin collapse, and conditional discretization:** Proposition 5 and Corollary 2 establish the exact sharp fixed-depth Lipschitz constant $L_m = O\bigl((1 + \sqrt{2})^m\bigr)$ in both angular and chord metrics and the joint state-and-anchor bound $L_m e_0 + \frac{L_m - 1}{2}\,\omega(h)$ across all interior Form III anchors; Theorem 5 proves local principal reciprocal stretch, and Theorem 6 proves that even inside any prescribed margin from the circle boundary, a single infinite sequence of distinct constructible anchors can drive a fixed antipodal pair arbitrarily close along every prefix (leaving open independently prescribed anchor sequences, Form IV, and sharpness of the anchor-error term). Conversely, Proposition 6 proves conditionally by induction that a constructive discrete-permutation regime inside the seven axioms—combining locus-scoped decoding margins, canonical round permutations, and exact active contraction under a per-round error budget—guarantees exact symbol recovery at arbitrary depth, showing how noise-immune discrete cryptography emerges within the relational foundation.

## References

* Álvarez, G., & Li, S. (2006). Some basic cryptographic requirements for chaos-based cryptosystems. *International Journal of Bifurcation and Chaos*, 16(8), 2129–2151.
* Barbour, J. (1999). *The End of Time: The Next Revolution in Physics*. Oxford University Press.
* Beeson, M. (2015). A constructive version of Tarski's geometry. *Annals of Pure and Applied Logic*, 166(11), 1199–1273. https://doi.org/10.1016/j.apal.2015.07.006 (arXiv:1407.4399)
* Burmester, M., Rivest, R. L., & Shamir, A. (1997). Geometric cryptography: Identification by angle trisection. Unpublished manuscript (Draft 2, November 4, 1997). https://people.csail.mit.edu/rivest/pubs/BRS97.pdf
* Euclid. (c. 300 BCE). *Elements*, Books I, III, V, and VI. (Trans. T. L. Heath, Dover Publications, 1956.)
* Feistel, H., Notz, W. A., & Smith, J. L. (1975). Some cryptographic techniques for machine-to-machine data communications. *Proceedings of the IEEE*, 63(11), 1545–1554.
* Fridrich, J. (1998). Symmetric ciphers based on two-dimensional chaotic maps. *International Journal of Bifurcation and Chaos*, 8(6), 1259–1284.
* Halpern, J. Y., & O'Neill, K. R. (2008). Secrecy in multiagent systems. *ACM Transactions on Information and System Security (TISSEC)*, 12(1), Article 5, 1–47.
* Hénon, M. (1976). A two-dimensional mapping with a strange attractor. *Communications in Mathematical Physics*, 50(1), 69–77.
* Hougaard, H. B. (2017). *How to generate pseudorandom permutations over other groups* (Master's thesis, University of Copenhagen). arXiv:1710.05645
* Lai, X., & Massey, J. L. (1991). A proposal for a new block encryption standard. In *Advances in Cryptology — EUROCRYPT '90* (LNCS 473, pp. 389–404). Springer.
* Lai, X., Massey, J. L., & Murphy, S. (1991). Markov ciphers and differential cryptanalysis. In *Advances in Cryptology — EUROCRYPT '91* (LNCS 547, pp. 17–38). Springer.
* Luby, M., & Rackoff, C. (1988). How to construct pseudorandom permutations from pseudorandom functions. *SIAM Journal on Computing*, 17(2), 373–386.
* Mach, E. (1883). *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (*The Science of Mechanics*). Brockhaus.
* Maurer, U., & Renner, R. (2011). Abstract cryptography. In *Innovations in Computer Science (ICS 2011)* (pp. 1–21). Tsinghua University Press.
* Page, D. N., & Wootters, W. K. (1983). Evolution without evolution: Dynamics described by stationary observables. *Physical Review D*, 27(12), 2885–2892.
* Patel, S., Ramzan, Z., & Sundaram, G. S. (2003). Luby–Rackoff ciphers: Why XOR is not so exclusive. In *Selected Areas in Cryptography (SAC 2002)* (LNCS 2595, pp. 271–290). Springer.
* Pieri, M. (1908). La geometria elementare istituita sulle nozioni di 'punto' e 'sfera'. *Memorie di Matematica e di Fisica della Società Italiana delle Scienze*, Series 3, 15, 345–450.
* Rovelli, C. (2002). Partial observables. *Physical Review D*, 65(12), 124013.
* Ruggeri, E. (2007). Cryptography in an unconventional model. University of Chicago VIGRE REU paper. https://www.math.uchicago.edu/~may/VIGRE/VIGRE2007/REUPapers/FINALFULL/Ruggeri.pdf
* Shannon, C. E. (1949). Communication theory of secrecy systems. *Bell System Technical Journal*, 28(4), 656–715.
* Smale, S. (1967). Differentiable dynamical systems. *Bulletin of the American Mathematical Society*, 73(6), 747–817.
* Tarski, A. (1959). What is elementary geometry? In L. Henkin, P. Suppes, & A. Tarski (Eds.), *The Axiomatic Method, with Special Reference to Geometry and Physics* (pp. 16–29). North-Holland.
* Tarski, A., & Givant, S. (1999). Tarski's system of geometry. *Bulletin of Symbolic Logic*, 5(2), 175–214.
* Woodruff, D. P., & van Dijk, M. (2002). Cryptography in an unbounded computational model. In *Advances in Cryptology — EUROCRYPT 2002* (LNCS 2332, pp. 149–164). Springer.
