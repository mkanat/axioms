# Relational Foundations of Cryptography: Deriving Secrecy Without Numbers

_Max Kanat-Alexander, with extensive assistance from Gemini 4 Neon, GPT-6.2
Astra, and Fable 5.2._

_December 1, 2026_

## Abstract

Suppose a sender moves a point by a private displacement and shows only where it
lands. Every starting position can explain that output. Use the same
displacement twice, and the two outputs reveal exactly how far and in which
direction one message lay from the other. Either message alone can still have
started anywhere.

We derive these statements for observers who create entities and compare
differences, with a shared reference frame and an explicitly private choice of
rule. Even before constructing space, keeping or swapping two creations can hide
one message. Secrecy here concerns which messages the observations leave
possible. It requires no probability distribution on keys.

On the constructible Euclidean plane we give reversible compass-and-straightedge
procedures and prove what their public outputs disclose. Three suitable known
input–output pairs determine all the anchors of one three-circle block, even
with distinct public nonces. For the two-circle construction, every fixed depth
has a sharp bound on how far nearby positions can separate. This lets some
ciphertext triples disclose which plaintext was closer to another. Yet a single
sequence of interior anchors can bring a fixed antipodal pair arbitrarily close
as depth grows. With a reused translation, exactly one call to the encryptor
suffices to decide whether a repeated hidden point lay inside a public disk when
the center is excluded. Growing worst-case bounds for the circle ciphers remain
open.

## 1. Introduction

Modern cryptography is ordinarily built atop discrete mathematics. Claude
Shannon's information-theoretic framework presupposes probability distributions
over finite alphabets (Shannon, 1949); computational cryptography presupposes
Turing machines or Boolean circuits, integer complexity classes, and algebraic
structures such as modular rings and elliptic curves. Although discrete models
such as Boolean circuits do not presuppose Euclidean space or a physical
clock—measuring computational work directly by gate count or circuit depth—all
of these treatments presuppose numbers, discrete symbols, combinatorial
structure, and an external step-counting or state-transition substrate as
unexamined primitives.

A parallel tradition in the foundations of physics—stretching from Gottfried
Wilhelm Leibniz and Ernst Mach (1883) to Julian Barbour (1999), Carlo Rovelli
(2002), and the Page–Wootters mechanism (1983)—takes the opposite stance:
neither absolute space nor absolute time is fundamental. Geometry and duration
emerge instead from internal relations among distinguishable states.

This paper bridges these two programs by building on two companion foundations:
[Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md),
which introduces five static minimal axioms (Axioms 1–5) describing a
non-spatiotemporal observer—capable of positing entities, distinguishing
creations, comparing pairwise differences, and choosing how new differences rank
at creation—and derives constructive synthetic space without numbers; and
[Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md),
which adjoins Axioms 6–7 for varying differences and setting rules for the
observer’s own actions and derives relational clocks and finite-set
observability limits. Axiom 7 supplies a causal rule for the observer’s actions.
Section 4.1 defines the separate measure of cryptographic work. Crucially, as in
[Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md)
and
[Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md),
**"without numbers" describes what the observer needs as primitive data**: the
observer manipulates neither numbers nor coordinates, nor is an uncreated
continuum of points assumed to exist in advance of the observer's constructions.
Where convenient in the author's metatheoretic proofs (such as finite induction
over rounds or external real-coordinate analysis of covering lifts and tangent
stretches), we explicitly mark the boundary between the observer's synthetic
primitives and the external analytical lens.

At the outset, we distinguish two senses of _deriving_ cryptography from these
axioms:

- **Logical entailment:** Must every world satisfying the seven axioms contain a
  secret? The answer is no, as demonstrated immediately by an all-public world
  in which every observer perceives every creation and every declared Axiom 7
  law.

- **Constructive derivation:** Can observers operating strictly with these
  primitives—supplemented by explicitly identified privacy, geometric
  generation, and sequential-evaluation assumptions—construct reversible
  encodings whose public outputs leave hidden messages either unconditionally
  unrecoverable or subject to a well-defined relational effort measure?

After briefly summarizing the seven axioms, named space hierarchy of
[Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md),
and relational duration framework of
[Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md)
in Section 2, our goal is to trace this constructive evolution with transparent
accounting of every added ingredient and every boundary between proved results
and open problems, ordered so that each new layer arrives precisely where the
preceding layer reaches a concrete limit:

1. **Minimal Non-Geometric Secrecy (Section 3):** With two distinguishable
   creations and the private choice supplied by Postulate E, the sender can mask
   one message reversibly (_Form 0_). We prove that either input is compatible
   with each output and identify exactly what equality reveals when the choice
   is reused.

2. **Bounded Evaluation, Possibilistic Secrecy, and Geometric Collapse (Section
   4):** Using the inspection accounting and finite inspection rulers of
   [Section 4.1](#41-geometric-schedules-and-oracle-query-cost) over the
   constructible Euclidean plane $\Pi$ of
   [Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
   (while noting where weaker spaces—such as a comparative dissimilarity space
   or an Archimedean line—already suffice), align geometric oracle evaluation
   schedules with observable transcripts under Postulate B to formulate a
   testable definition of bounded-work possibilistic secrecy, give an exact
   one-call bound for a reused translation, and establish the
   _Hiding-the-Difference Principle_, chosen-query structural invariants, and
   the _Collapse Theorem_.

3. **Geometric Constructions and Reliable Discretization (Sections 5–6):**
   Derive four purely compass-and-straightedge constructions—culminating in the
   reversible _Dual-Circle Chord-Swing Cipher_ (with exact short-chain analyses
   at one, two, and three rounds) and a reversible three-circle
   _Difference-Controlled Modulation_ cipher—prove a uniform fixed-depth
   Lipschitz bound (extending to joint state and anchor perturbations) alongside
   local principal reciprocal stretch, exhibit a sequence that brings a fixed
   pair within any positive error tolerance at every sufficiently long prefix,
   and prove a conditional arbitrary-depth reliability theorem for a
   constructive discrete-permutation regime inside the seven axioms.

## 2. Relational Foundations: Space and Time

We use the five static observer-based axioms (Axioms 1–5), their comparison
consistency conditions, and the hierarchy of spaces developed in
[Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md),
together with the axioms of variation and rule-governed action (Axioms 6–7) and
the relational clocks of
[Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md)
([shared Lean formalization](../../lean/ObserverAxioms.lean)). The geometric and
temporal results enter below where each construction uses them.

- **The Seven Primitive Axioms and Comparison Consistency** (Axioms 1–5 and
  consistency conditions in
  [Kanat-Alexander, 2026a, Section 2](../../space/archived/relational_foundations_of_space.md#2-the-five-primitive-axioms)
  and
  [Section 2.1](../../space/archived/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5);
  Axioms 6–7 in
  [Kanat-Alexander, 2026b, Section 2.2](../../time/relational_foundations_of_observable_time.md#22-variation-and-rule-governed-creation)):
  An observer $\mathcal{O}$ operates over a domain of creations $\mathcal{P}$
  starting from a **pre-geometric ground** with no background space, energy,
  mass, or metric time (**Axiom 1**); can posit entities without assuming
  uncreated entities in advance (**Axiom 2**); can decide identity or
  distinctness $a = b$ vs. $a \neq b$ (**Axiom 3**); can decide, for any two
  distinct pairs of creations (which may share a creation, while $ab$ and $ba$
  are the same pair and may not be compared), strict comparative dissimilarity
  $(a, b) \prec (c, d)$ and direct equidifference/congruence $ab \equiv cd$
  (**Axiom 4**); chooses how new pairwise differences rank at creation while
  allowing ties and preserving the order among old differences (**Axiom 5**);
  can vary the difference between two creations (**Axiom 6**); and can set a
  rule for its own actions under which a specified change in a difference causes
  it to create an entity or vary a difference (**Axiom 7**). The comparisons of
  Axioms 4–5 satisfy irreflexivity and asymmetry of $\prec$, transitivity of
  $\prec$ and $\equiv$ (making $(a, b) \preceq (c, d)$ a total preorder and
  $\equiv$ an equivalence relation substitutable inside $\prec$), symmetry
  ($ab \equiv ba$), and No Self-Difference ($aa \equiv bb$, and
  $(a, a) \prec (a, b)$ for $a \neq b$).

_Note on notation:_ Letters and subscripts such as $a$, $k_b$, and $p_0$ are the
author's notation for creations. Two expressions can denote the same creation,
as when $c_1=c_2$. If an observer creates a name for an object, that name is
itself a separate creation. The constructions below present the objects
themselves and use no naming or lookup operation.

- **Common Public Plane under Postulate E (Why We Choose $\Pi$, and Where Weaker
  Spaces Suffice):** Neither Axioms 1–7 nor secrecy itself forces space to be
  Euclidean. Single-use masking (Form 0, Section 3.2) operates in the
  **pre-geometric ground** with no space at all, several security and
  discretization results below need only a **comparative dissimilarity space**,
  an **Archimedean line**, or a **neutral plane** (as noted inline at each
  result), and non-Euclidean arenas such as hyperbolic geometry remain open for
  geometric ciphers (Open Question 4, Section 7). Where full flat
  two-dimensional compass-and-straightedge geometry is needed, we adopt the
  **constructible Euclidean plane** $\Pi$ of
  [Kanat-Alexander (2026a, Section 4)](../../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)
  as our common arena, specializing the finite setup of
  [Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
  to the designated outputs $S_{\text{pub}}$ of a finite sequence of public
  setup constructions from $S_0 = \{o, e_1, e_2\}$. Every such output is already
  constructible from $S_0$. A nonempty public setup makes particular creations
  available from the start and leaves both the reachable plane and its
  coordinate field $K_0 = \mathbb{Q}^{\text{eucl}}$ unchanged. Every private
  geometric parameter indexing an encryption map in Sections 5–6 (such as a
  displacement point $k$ or interior anchors $k_a, k_b, \dots$) is chosen from
  within this fixed common plane $\Pi$—so every choice of secret law under
  Postulate E gives the same publicly constructible positions, while still
  hiding which points of $\Pi$ index the active law.
  [Lean proof for any public subset of a finite setup](lean/RelationalCrypto/Models/Communication.lean)

- **Relational clocks and inspection work.** The time paper shows how a rule
  makes the observer create a mark at each completed return of a hand. The marks
  let an arriving observer order those returns. On a fixed finite stock, current
  identities and difference comparisons can distinguish only finitely many
  readings. Here we count the comparisons performed by a cryptographic
  procedure, whether or not anyone operates a clock. A sender can carry out each
  encryption by hand, creating its output with Axioms 1–5 in the geometry
  specified for that form. Axiom 6 permits an observer to change existing
  differences. An automatic implementation under Axiom 7 must specify a change
  that triggers the observer’s action. Neither clock readings nor automatic
  triggers enter the reversibility proofs.
  [Observable return marks](../../time/relational_foundations_of_observable_time.md#34-an-automatic-creation-rule-for-readable-returns)
  · [Inspection cost](#41-geometric-schedules-and-oracle-query-cost)

## 3. Minimal Non-Geometric Secrecy: Epistemic Partitioning and Form 0

We begin with two distinguishable creations and ask what the sender and receiver
must share to hide which one was the input.

**Observers’ views.** An observer knows the creations it has made. The seven
axioms leave open what another observer learns about those creations. A protocol
specifies which creations and actions each observer can observe. A creation is
public to the participants when all of them can observe it. The geometric
protocols here allow a sender to make a creation privately. In that case,
everything the adversary knows is compatible both with the sender making that
creation and with the sender omitting it.

**Plaintext and ciphertext.** The plaintext $m$ is the input creation or
configuration of creations. The ciphertext $c=T(m)$ is the output configuration
presented to the observer. The encryption map $T$ records which output the
sender presents for each input under the privately shared choice. In Form 0 the
observer sees one of two public creations, $a$ or $b$. Seeing $a$ tells the
observer exactly which creation was presented. The secret is whether the input
was $a$ under the identity law or $b$ under the swap law.

In the geometric forms, positions are determined by differences from constructed
reference points. For the displacement cipher (Section 5.1), the ciphertext is a
point and the question is where its input point lay before displacement. If a
creation moves, recognizing it in the final configuration still leaves open what
its earlier differences from the reference points were. For the two-circle
cipher (Section 5.3), the ciphertext is an ordered pair with one output point on
each circle. Both roles matter. Decryption under a known invertible law recovers
the input configuration. An observer who lacks the law can instead ask which
inputs are compatible with the observed output, or whether all compatible inputs
share a particular relation. The fold in Section 5.2 can take two different
inputs to the same point even when the law is known.

**Communicating a geometric position.** For the planar protocols of Sections 5–6
(which operate in the **constructible Euclidean plane** $\Pi$), the observers
establish a common reference frame from creations whose roles they can
recognize. At every stage, every observer, including the adversary, can observe
enough of that frame to interpret public positions. To specify a point is to
present enough context, through creations, for a recipient to construct or
recognize the unique position in that frame. A recipient who already has a
creation at that position reuses it. Recipients working in their own
constructions can reproduce the same frame-relative position without sharing the
sender's creation history.

This requirement applies to every auxiliary point the recipient needs to
interpret the message. If the recipient cannot already identify such a point,
the sender must specify it as part of the presentation. For example, “the
midpoint of the public segment $AB$” specifies a compass center using two points
the recipient already recognizes. If the sender instead uses an auxiliary point
$K$ known only to the sender, the presentation must convey enough for the
recipient to locate $K$ whenever the instruction depends on it. The same
requirement applies to the points used to specify $K$, until the recipient can
carry out the construction from creations it recognizes. Every auxiliary
specification sent with a public ciphertext belongs to the public transcript
(Section 4.3).

Three recognizable noncollinear frame points suffice to locate a point anywhere
in the constructed plane when the recipient can reproduce the three segments
giving its differences from them. The first two circle constraints can leave two
positions. The third difference distinguishes them. A zero difference identifies
the corresponding frame point directly.
[Lean reconstruction and uniqueness proofs](lean/RelationalCrypto/Models/Communication.lean)

![Trilateration of a point from three noncollinear frame points](figures/trilateration_frame.svg)

_Figure 1._ Locating a point $p$ relative to three noncollinear frame points
$A, B, C$: the first two spheres $S(A; \overline{Ap})$ and $S(B; \overline{Bp})$
intersect at $p$ and its reflection $p'$ across $L(A, B)$, and the third sphere
$S(C; \overline{Cp})$ uniquely selects $p$.

To communicate a compass instruction, specify the center and the opening. The
recipient can reproduce the center as a point and the opening as the difference
between two reproducible points. For example, let $A,B,C$ be the distinguished
vertices of the equilateral seed. Set the compass opening to $AB$ and draw one
circle centered at $A$ and one at $B$. One intersection is $C$. The instruction
“take the intersection different from $C$” identifies the point across the line
$AB$, outside the seed triangle. That point can now serve as the center of the
next circle. The same rule applies to constructed centers anywhere in the plane.
When two intersections are possible, an instruction selecting one must
distinguish it by a reproducible relation. When only the result is to be shared,
the sender can present its position directly and keep auxiliary compass settings
out of the instruction.
[Lean proof for reproducing intersections](lean/RelationalCrypto/Models/Communication.lean)

Encoding the proof's signed mark records and square-root extensions of
[Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
via creations, a sender can describe any point reached after a finite sequence
of line and circle intersections by a finite ordered presentation of two
distinguished frame creations. One creation serves as a mark and the other
separates groups of marks. The groups describe the finite square-root extensions
and the two final records along the ordered frame directions. A recipient can
read this description using its own corresponding frame creations, reproduce the
exact point, and preserve the rankings of all its existing creations. Several
descriptions can give the same position. To keep private intermediate choices
out of the public presentation, the sender tests descriptions in a fixed public
order, shortest first, and sends the first match. Every reachable point has a
finite description, so the search terminates as soon as it finds a match. The
resulting sequence depends only on the output position in the shared frame. This
is a construction for exact communication. Its search cost can be large.
[Lean encoding of public creations](lean/RelationalCrypto/Observer/PositionMessage.lean)
·
[Lean proof of exact exchange](lean/RelationalCrypto/Models/PositionRecord.lean)

The same public frame also permits different private histories. Every observer
can construct the midpoint of the seed’s base. The sender can privately create
that midpoint. Every identity, strict comparison, and equality of differences on
the three visible vertices has exactly the same answer in a history where the
sender omits that creation. If the sender later presents the midpoint as a
ciphertext, every recipient, including the adversary, can reproduce its
position.
[Lean example of both histories](lean/RelationalCrypto/Models/PrivateCreations.lean)

### 3.1 Constructive Derivation, the All-Public Counterexample, and Postulate E

A world in which every observer knows every creation and every declared rule
satisfies the seven axioms. In such a world, an outsider who knows the
encryption rule can reverse any reversible encoding just as the receiver can.
Secrecy therefore requires a distinction between the authorized observers’
knowledge and the outsider’s.

- **Postulate E (Epistemic Horizon — Privately Shared Laws).** The authorized
  observers know which admissible Axiom 7 rule or finite chain they have
  privately selected from a public family. The adversary is a different observer
  who knows the family and the public setup but does not know the choice. The
  active choice is the sole shared cryptographic secret. Write
  $T : \mathcal{M} \to \mathcal{C}$ for the encryption map associated with that
  choice, and $\mathcal{F}$ for the public family of such maps. Before any
  ciphertext is presented, the adversary regards every
  $(m,T) \in \mathcal{M}\times\mathcal{F}$ as possible.

Postulate E specifies who knows the choice. Each protocol specifies how the
sender uses it. A sender can use its knowledge of the selected rule to choose
which existing creation to present. For automatic execution under Axiom 7, the
protocol must also identify a change in a difference between creations and the
act of creation or variation that change causes. In the time paper, for example,
the hand enters a tie and this causes the observer to create a return mark. In
Sections 5–6, constructed points such as displacement points or interior anchors
specify the geometric procedure the authorized observers use.
[Rule-governed creation and variation](../../time/relational_foundations_of_observable_time.md#22-variation-and-rule-governed-creation)

When $\mathcal{O}_E$ observes or interacts with an active law
$T \in \mathcal{F}$, we distinguish four grades of adversarial access:

1. **Ciphertext-only access:** $\mathcal{O}_E$ observes the public presentation
   of the target ciphertext output(s) $\vec{c} = T(\vec{m})$, including their
   frame context, with no passively supplied known pairs and no forward or
   inverse queries to $T$.
2. **Known-pair access:** $\mathcal{O}_E$ passively observes a finite initial
   list of matched pairs $(m_i, T(m_i))$ alongside target ciphertext(s), with no
   adaptive queries.
3. **Chosen-query access:** $\mathcal{O}_E$ may adaptively submit constructed
   plaintext points to $T$ and observe their images.
4. **Chosen-inverse access:** For invertible families, $\mathcal{O}_E$ may
   additionally submit constructed ciphertext points to $T^{-1}$ and observe
   their pre-images.

### 3.2 Form 0: Two-Creation Difference Mask

Form 0 concerns a single public output. Axiom 2 lets the observer create two
entities, Axiom 3 lets it recognize each one, and Postulate E supplies the
private choice. The ciphertext-only observer sees which entity the sender
presents. This example works in the pre-geometric setting of Axiom 1.

**Construction (Two-Creation Difference Mask).** Let $a$ and $b$ be distinct
public creations. The message and ciphertext each belong to $\{a,b\}$. The
public family is $\mathcal{F}_0=\{T_{\text{id}},T_{\text{sw}}\}$. The protocol
assigns keep to one of the two possible private law choices and swap to the
other. The sender follows the corresponding instruction.

- **Keep ($T_{\text{id}}$).** Present the input creation itself.

- **Swap ($T_{\text{sw}}$).** If the input is $a$, present $b$. If it is $b$,
  present $a$.

The sender can follow either instruction using the identities of the creations.
Selecting a different message does not itself change a difference between the
fixed creations $a$ and $b$. An automatic device for presenting successive
outputs would also require a specified trigger and response, including when the
same message is presented twice. The two-creation claim here concerns the
message alphabet and the selection of the output.
[Lean output selection and masking proof](lean/RelationalCrypto/Mask.lean)

| Message $m$ | Shared instruction $T$ | Public output $c = T(m)$ |
| :---------- | :--------------------- | :----------------------- |
| $a$         | $T_{\text{id}}$        | $a$                      |
| $a$         | $T_{\text{sw}}$        | $b$                      |
| $b$         | $T_{\text{id}}$        | $b$                      |
| $b$         | $T_{\text{sw}}$        | $a$                      |

![Form 0 two-creation difference mask](figures/form0_masking.svg)

_Figure 2._ Bipartite action of the Form 0 family
$\mathcal{F}_0 = \{T_{\text{id}}, T_{\text{sw}}\}$ on
$\mathcal{M} = \mathcal{C} = \{a, b\}$. Every single public output receives
exactly one edge from $a$ and one edge from $b$ under distinct candidate laws.

**Proposition 1 (Single-Use Ciphertext-Only Possibilistic Masking Without
Geometry).** For the two distinct creations and the keep and swap instructions
above, with all four rows possible under Postulate E:

1. _Exact reversibility for the insider:_ Knowing the active instruction
   $T \in \mathcal{F}_0$, applying $T$ twice recovers the message identically:
   $T(T(m)) = m$ for all $m \in \{a, b\}$ and $T \in \mathcal{F}_0$.

2. _Unconditional single-use ciphertext-only unrecoverability:_ Under
   ciphertext-only access to a single public output $c \in \{a, b\}$ (with no
   other evaluations of $T$), every candidate message $m' \in \{a, b\}$ admits a
   unique compatible instruction $T' \in \mathcal{F}_0$ such that $T'(m') = c$.

_Proof._ (1) $T_{\text{id}}$ fixes both creations, so
$T_{\text{id}}(T_{\text{id}}(m)) = m$; $T_{\text{sw}}$ exchanges $a$ and $b$, so
applying $T_{\text{sw}}$ twice restores $m$. (2) By Postulate E, before
observing $c$, $\mathcal{O}_E$ regards all four $(m', T')$ rows of the table as
possible. If $c = a$, both $(a, T_{\text{id}})$ and $(b, T_{\text{sw}})$ remain
compatible; if $c = b$, both $(a, T_{\text{sw}})$ and $(b, T_{\text{id}})$
remain compatible. Thus, even if $\mathcal{O}_E$ inspects the entire table
instantaneously with unlimited effort, $c$ alone rules out neither message.
$\blacksquare$

Form 0 isolates the exact role of Postulate E. Both creations $a$ and $b$ and
both candidate laws in $\mathcal{F}_0$ are public; the difference in what the
authorized receiver and the outsider can infer comes entirely from whether the
observer knows whether the shared instruction is keep or swap. A bias toward one
instruction could make a guess more likely to succeed while leaving both
messages possible. Form 0 also shows how a two-symbol alphabet arises from
distinguishable creations without assuming numerical bits.

At the same time, Form 0 immediately exposes the **law-reuse barrier**. If
$\mathcal{O}_A$ reuses the same instruction $T \in \mathcal{F}_0$ to mask two
messages $m_1, m_2$, then $c_1 = c_2 \iff m_1 = m_2$. For example, observing
outputs $c_1 = a$ and $c_2 = b$ leaves both message sequences $(a, b)$ and
$(b, a)$ possible (and both $T_{\text{id}}$ and $T_{\text{sw}}$ possible)—so
neither message nor active law is uniquely determined—yet $\mathcal{O}_E$ learns
with certainty that $m_1 \neq m_2$. To hide every predicate of a message
history, the same public output history must admit every possible input history.
Each compatible key decrypts it to just one input history. Section 4.3 derives
the resulting key requirement and gives an example in which the sender chooses
the key once. Moving beyond single-use masking to rich message spaces and fixed
chains of encryption rules reused across messages motivates working over the
constructible Euclidean plane $\Pi$ of
[Kanat-Alexander (2026a, Section 4)](../../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)
(summarized in Section 2) and introducing bounded sequential evaluation (Section
4).

## 4. Bounded Evaluation and Geometric Security

The geometric procedures below take place in the constructible Euclidean plane
$\Pi$ of the space paper. We measure the work of evaluating them by counting the
difference comparisons each procedure actually executes. Sections 4.1–4.3
specify what the observer can learn about an oracle call at a given work budget.
[Spatial construction](../../space/archived/relational_foundations_of_space.md)

### 4.1 Geometric Schedules and Oracle Query Cost

**Inspection work.** An execution incurs one unit of **inspection work**
whenever it asks whether one pair of creations differs less than another, or
whether their differences are equal (Axiom 4). Recognizing the identity of given
creations (Axiom 3) uses zero difference inspections. For example, testing a
candidate for membership in a circle takes one equality inspection. A geometric
construction incurs the inspections its implementation actually performs.
[Lean execution and equality test](lean/RelationalCrypto/Observer/InspectionWork.lean)

To compare two finite executions $\mathcal R_1,\mathcal R_2$, start both at the
origin $o_\tau$ of a common one-dimensional inspection ruler $R_\tau$. Give each
successive inspection one interval congruent to the first. Their terminal marks
$\tau_1$ and $\tau_2$ then satisfy

$$
\mathcal R_1 \prec_{\mathrm{work}} \mathcal R_2 \quad\Longleftrightarrow\quad B(o_\tau,\tau_1,\tau_2)\land \tau_1\ne\tau_2.
$$

The first execution performed fewer inspections exactly when its terminal mark
lies strictly before the second on this ruler. Equal endpoints mean equal
counts, and the origin represents an empty execution. Any two finite runs fit on
a common ruler. A chosen endpoint $\tau_{\max}$ represents an inspection budget.
The proof can compare these counts even if no ruler was present during either
execution.
[Finite ruler construction](../../space/archived/lean/RelationalSpace/Finite/RulerGeometry.lean)
·
[Lean proof for finite runs](lean/RelationalCrypto/Models/InspectionRuler.lean)

![Comparison of two finite runs on a common inspection ruler](figures/relational_duration_comparison.svg)

_Inspection ruler._ Both runs start at the same origin. The farther endpoint
belongs to the run that inspected more differences.

The inspection ruler uses only the finite ruler construction in a comparative
dissimilarity space. An observer could illustrate a count by moving the time
paper’s hand through one full return for each inspection. Under that schedule
the clock would leave one mark per inspection. The clock measures its own
completed returns, and the axioms prescribe no synchronization between those
returns and the steps of an encryption.
[The clock’s marking rule](../../time/relational_foundations_of_observable_time.md#34-an-automatic-creation-rule-for-readable-returns)
·
[Lean correspondence under this schedule](lean/RelationalCrypto/Models/InspectionRuler.lean)

The geometric schedules below use lines, circles, and their finite intersections
as shorthand in the **constructible Euclidean plane** $\Pi$ of
[Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane).
A circle $S(o;\overline{pq})$ specifies the condition $ox\equiv pq$ on a point
$x$. To return the points common to two circles, an observer procedure must find
existing points or create new ones under Axioms 2 and 5 with rankings consistent
with the chosen plane. Its correctness proof must show that it returns every
intersection point. The cost includes every inspection that procedure executes,
including any checks to select a particular intersection.
[Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
proves that its construction returns all common points. For a finite
presentation of candidate creations, one can first test each candidate against
the first circle and test it against the second only if it passes. This uses one
equality inspection per candidate and one more per candidate on the first
circle. The same count holds when either condition is membership in a
perpendicular bisector, tested by comparing the two differences from its
defining points. Producing any missing intersection points is a separate part of
the cost.
[Lean proof for the candidate tests](lean/RelationalCrypto/Models/SwingInspections.lean)

For example, a recipient can reconstruct two compass settings from the six
positions presented under Section 3, one center and two opening endpoints per
circle. From those construction records it can specify which existing creations
to reuse and the full ranking for each missing intersection point. Each new
ranking preserves every strict comparison and tie on the earlier creations. This
works if the circles cross, touch, or miss. Executing prepared placement
instructions and obtaining those instructions are distinct parts of the
procedure.
[Lean proof from presented compass settings](lean/RelationalCrypto/Models/IntersectionPlacement.lean)

**Evaluation Schedules and Oracle Query Cost.** For an implemented family member
$T\in\mathcal F$, let $\mathcal S_T$ specify the procedure its oracle executes
on a forward call, with a corresponding procedure $\mathcal S_{T^{-1}}$ for an
inverse call when available. The cost of a completed call includes each
inspection the oracle executed, including those inside geometric constructions.
An observer who obtains the same answer by another permitted procedure counts
the inspections that procedure executes.

For example, let $M$ be the public midpoint of a nonzero radius $OB$. To
establish $MO\equiv MB$, the recipient can ask the equality question about those
two differences. This uses one local inspection. Suppose instead that the public
presentation specifies $M$ by the midpoint instruction on the already identified
endpoints $O,B$. The same conclusion follows from the midpoint specification,
with zero additional difference inspections and no additional point to create.
Finding the canonical presentation, transmitting its creations, and executing
any construction it requests are distinct steps. When only the final positions
are supplied, this argument gives the recipient no midpoint instruction to read.

More generally, a local procedure may use the public creations and their
specified roles, follow the supplied finite construction instructions, and
branch on an answered comparison. Any temporary record it needs must be
available in the presentation or implemented with creations. Given exact words
for four points, the recipient can compute a record for each squared separation:
for a displacement with frame components $u,v$ this record represents
$u^2+uv+v^2$. Testing the sign of the difference of the two records gives the
ordering. For constructible coordinates the sign test reduces through the
successive square roots to operations on finite lists of marks. If the
presentation supplies exact words in a common frame, and copying and recognizing
the marks suffices to carry out the calculation, it uses **zero local difference
inspections**. The same holds for any verdict computable in this way from the
supplied records. It can still require arbitrarily many actions on the records
and the creation of temporary marks. A held point with only its location visible
supplies different data from a word specifying its construction.

A work claim must therefore specify the presentation of targets and replies, the
allowed local operations, and whose work is being counted. Oracle calls,
inspections inside the oracle, the caller's own inspections, creations, and the
maximum number of creations needed at once answer different questions. In
Section 4.4 the designated evaluator reads the side test from the reply and
directly inspects the bracket width. The compass schedule scans its catalog of
geometric candidates. These are upper bounds for specified implementations.
[Lean proofs for midpoint instructions and exact records of four points](lean/RelationalCrypto/Models/PositionRecord.lean)
·
[Arithmetic on supplied records](../../space/archived/lean/RelationalSpace/Constructible/MarkArithmetic.lean)
·
[Exact sign tests through square-root extensions](../../space/archived/lean/RelationalSpace/Constructible/QuadraticArithmetic.lean)
· [Metered bisection](lean/RelationalCrypto/Models/SearchWork.lean)

If the number of inspections per forward or inverse call is proved to be public
and constant across inputs and laws, the call type determines its inspection
cost. Sections 5.3–5.4 give a measured evaluator for Forms III and IV and a
padded version with equal completed counts at a public depth and number of input
positions. The oracle experiment in Section 4.3 explicitly includes the oracle’s
inspection count in the public transcript $\mathcal{T}$. This specifies what the
caller learns. The number of inspections an oracle performed, by itself, gives
the caller no observation. A bounded-work claim reads the transcript through a
specified inspection budget represented by $\tau_{\max}$. If a call is still in
progress there, the transcript includes the query, the publicly reported
inspection count so far, and any visible frame changes. Its answer enters the
transcript when the call completes. An answer returned exactly at $\tau_{\max}$
is included.

### 4.2 Law Reuse and Postulate B

Form 0 (Section 3.2) proved single-use ciphertext-only possibilistic
unrecoverability for the two-creation mask under Postulate E, with no resource
bound. When a fixed encryption rule—or a fixed finite chain of encryption rules
$T = R_m \circ \dots \circ R_1$—is reused across multiple messages, what leaks
depends on what the outsider is trying to learn: in Form 0, observing outputs
$a, b$ under a reused law exposes $m_1 \neq m_2$ while still leaving both
possible values of the first message compatible with the entire observation,
even under unlimited effort. In richer geometric families, sufficiently many
observations can likewise determine specific plaintext relations or sharply
constrain the compatible laws in $\mathcal{F}$. Note that when a geometric
family indexes its encryption rules by constructed points in $\Pi$, our
framework does not assign a storage cost to an individual point
([Section 4.1](#41-geometric-schedules-and-oracle-query-cost) counts
inspections); our key-supply result below counts which plaintext histories
remain possible for a fixed public transcript. The storage or work required to
implement a particular law is a separate question.

Reuse can reveal some plaintext relations while leaving others undetermined.
Postulate B lets us ask a further, purely possibilistic question: once
ciphertext observations logically determine a hidden plaintext relation across
$\mathcal{F}$, how much relational work must any sound decision procedure expend
to certify that relation?

- **Postulate B (Bounded Relational Evaluation):** For a finite chain
  $T = R_m \circ \dots \circ R_1$, the evaluator applies the chosen round
  procedures in sequence. Composition specifies the input–output map. An
  automatic implementation must supply the relational changes that trigger the
  observer’s actions. Charge one unit of work
  ([Section 4.1](#41-geometric-schedules-and-oracle-query-cost)) for each Axiom
  4 inspection used to evaluate the law or deduce constraints from the public
  family $\mathcal F$. This includes inspections made by called procedures under
  the oracle accounting of Section 4.1. An adversary $\mathcal{O}_E$ executes a
  finite adaptive procedure starting from a designated finite set of public
  reference points $P_{\text{pub}} \subset \Pi$ (defining the seed frame, public
  loci, and family $\mathcal{F}$, with no secret-dependent precomputed points).
  For a bounded-work claim, fix a ruler endpoint $\tau_{\max} \in R_\tau$
  ([Section 4.1](#41-geometric-schedules-and-oracle-query-cost)) and ask what
  the adversary can certify by that point.

A cryptographic **shortcut** (or collapse) is an alternative elementary
procedure that computes $T(m)$, $T^{-1}(c)$, or a certified verdict on a hidden
plaintext relation using substantially fewer inspections than executing the
designated chain schedule step by step or searching the parameter space.
Counting the inspections in one successful procedure gives an upper bound on the
inspections needed for that instance. A worst-case lower bound must show that
every procedure that correctly decides the relation on all admissible instances
needs at least that many inspections on some instance under the stated access
grade. For example, Theorem 1 shows how one geometric deduction can eliminate an
entire infinite class of candidate laws in a fixed number of geometric
instructions.

### 4.3 Possibilistic Secrecy Regimes, Formal Definitions, and Structural Invariants

The adversary $\mathcal{O}_E$ observes the ciphertext configurations themselves,
alongside the public reference points $P_{\text{pub}}$ and any known pairs or
public nonces supplied under its access grade. It can recognize the creations
presented under Axiom 3, inspect strict order or equality of differences under
Axiom 4, and observe any publicly visible creations or variations, including
those caused by a rule. Each executed difference inspection costs one unit of
work ([Section 4.1](#41-geometric-schedules-and-oracle-query-cost)). The access
grade specifies which structural facts are supplied at the outset. Security is
strictly directional: inspecting the complete web of relations on the
**ciphertext** side must not allow $\mathcal{O}_E$ to recover target relations
on the **plaintext** side. Because our ontology contains no external syntax,
bit-parity, or semantics beyond Axioms 3–7, specifying security over plaintext
Axioms 3, 4, and 7 relations defines the exact scope of perceptible plaintext
structure without omitting hidden channels.

The proof's intersection procedure in
[Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
uses the construction records of its inputs. Presenting a point and the finite
public frame can give a receiver less information. For example, a sender can
place a point at the first of three equal steps along the frame base, or at the
first of five. Every identity and difference comparison among the point and the
three frame vertices has the same answer in the two cases. After creation of the
base midpoint, the sent point is closer to the midpoint than to the base origin
in the first case only. In this example the sender can indicate the subdivision
by presenting a finite sequence of creations marking the equal steps. With the
common base and its distinguished origin, the receiver can perform that
subdivision and select its first endpoint. This supplies the context required by
Section 3.
[Lean proof for the two presentations](lean/RelationalCrypto/Models/PresentedPoint.lean)

All publicly presented creations used to specify a position, and any observable
changes in the frame, belong to the transcript. Comparing two differences during
reconstruction incurs the inspection cost of
[Section 4.1](#41-geometric-schedules-and-oracle-query-cost). The fixed-order
presentation of Section 3 gives the same sequence of frame creations for the
same position. More generally, for a claim that treats the public observation as
the ciphertext position alone, the presentation must give the same observable
information for the same output in the same public context across the candidate
message–law pairs. If the choice of auxiliary creations reveals part of the
encryption history, compatibility must also account for that observation.

#### Formalizing the Two Possibilistic Regimes

To keep quantifiers exact and make bounded-work secrecy testable, fix:

- a public family $\mathcal{F}$ of admissible encryption rules
  $T : \mathcal{M} \to \mathcal{C}$ (not necessarily bijective; each paired with
  its designated evaluation schedule $\mathcal{S}_T$, and $\mathcal{S}_{T^{-1}}$
  when invertible) and finite public setup points $P_{\text{pub}}$,

- an adversarial access grade (ciphertext-only, known-pair, chosen-query, or
  chosen-inverse),

- an admissible set $\mathcal{I}$ of target plaintext tuples
  $\vec{m} = (m_a, m_b, \dots)$ (for example, distinct targets separated by at
  least a resolution segment $\delta$, or—for public-nonce unlinkability in Form
  IV—a domain containing both equal and unequal message pairs), and

- a Boolean target predicate $P(\vec{m}) \in \{\text{true}, \text{false}\}$
  expressing a specified Axiom 3 or Axiom 4 relation among the hidden plaintexts
  (or between hidden plaintexts and $P_{\text{pub}}$).

Let $\mathcal{A}$ be any adaptive procedure permitted under Postulate B,
starting from the public reference points $P_{\text{pub}}$ and an initial
transcript $\mathcal{T}_0$ consisting of the public presentations of the target
ciphertexts $\vec{c} = T(\vec{m})$ (together with any public nonces and
passively supplied known pairs $(m_i, T(m_i))$ permitted by the access grade,
plus only those explicit structural facts—if any—specified by the access grade).
During execution, $\mathcal{A}$ uses the identities of the creations it observes
and inspects order or equality of differences, executes available constructions
using the inspection accounting of
[Section 4.1](#41-geometric-schedules-and-oracle-query-cost), and issues allowed
queries. Let $\mathcal{T}$ denote the **observable transcript** through the
inspection budget under consideration, or the entire transcript for a completed
run. It contains $\mathcal{T}_0$, the observer’s inspections and their answers,
publicly visible creations and frame changes, the presentations of all queries
issued and replies received by then, and the inspection counts made public for
calls as specified in Section 4.1. A sound verdict at that point is a certified
Boolean value, or $\bot$ for abstention. The observer can continue working after
that point. Define the **compatible instance set**

$$
\mathcal{W}(\mathcal{T}) = \bigl\{\, (T', \vec{m}') \in \mathcal{F} \times \mathcal{I} \;\big|\; T'(\vec{m}') = \vec{c} \text{ and the instance yields } \mathcal{T} \,\bigr\},
$$

and let
$\mathcal{F}(\mathcal{T}) = \{T' \in \mathcal{F} \mid \exists \vec{m}' \in \mathcal{I},\; (T', \vec{m}') \in \mathcal{W}(\mathcal{T})\}$
denote the corresponding projection onto compatible laws. Defining compatibility
over pairs $(T', \vec{m}')$ handles both bijections (where each
$T' \in \mathcal{F}(\mathcal{T})$ determines a unique
$\vec{m}' = (T')^{-1}(\vec{c})$) and many-to-one maps (such as the half-space
fold of Section 5.2) without ambiguity.

We say that $\mathcal{A}$ is **sound for $(\mathcal{F}, \mathcal{I}, P)$** if,
on every pair $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$, $\mathcal{A}$
never outputs the wrong Boolean value: whenever $\mathcal{A}$ outputs
$v \in \{\text{true}, \text{false}\}$, we have $v = P(\vec{m})$. Because
$\mathcal{A}$'s execution depends solely on its complete observable transcript
$\mathcal{T}$ (and $P_{\text{pub}}$), soundness across all
$(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ is **strictly equivalent** to
requiring that $\mathcal{A}$ output $v \in \{\text{true}, \text{false}\}$ only
when $P(\vec{m}') = v$ holds identically for every
$(T', \vec{m}') \in \mathcal{W}(\mathcal{T})$ (disallowing lucky guesses
whenever rival compatible instances remain in $\mathcal{W}(\mathcal{T})$).
Replaying the same answers reproduces the same later choices of an adaptive
procedure.
[Lean proof of transcript soundness](lean/RelationalCrypto/Observer/Transcript.lean)

**Definition 1 (Unconditional vs. Bounded-Work Possibilistic Secrecy).** Fix
$(\mathcal{F}, \mathcal{I}, P)$ and an access grade. _(Note that Regime 1
requires no space beyond the **pre-geometric ground**, while Regime 2 requires
only a one-dimensional inspection ruler in a **comparative dissimilarity
space**—neither regime presupposes Euclidean geometry.)_ For Regime 2 also fix
an inspection budget $\tau_{\max} \in R_\tau$.

1. **Unconditional possibilistic unrecoverability (Regime 1):** For every
   admissible $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$ and every
   transcript $\mathcal{T}$ obtainable under the access grade (even with
   unlimited inspections), both truth values of $P(\vec{m}')$ occur across
   $(T', \vec{m}') \in \mathcal{W}(\mathcal{T})$. Hence _no_ sound procedure can
   ever output a non-$\bot$ verdict on any admissible instance, regardless of
   effort.

2. **Bounded-work possibilistic secrecy (Regime 2, under Postulate B):**
   Requires **finite-work decidability**—there exists a single sound procedure
   $\mathcal{A}^*$ under the access grade (and respecting freshness on every
   admissible instance whenever the lower bound is restricted to fresh runs, as
   defined in Task A below) that halts after finitely many inspections (possibly
   depending on the instance) and outputs a Boolean verdict in
   $\{\text{true}, \text{false}\}$ on **every** admissible instance
   $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$—together with one of two
   explicit horizon-$\tau_{\max}$ lower-bound strengths:

   - _Worst-case bounded secrecy:_ Every sound procedure $\mathcal{A}$ lacks a
     certified Boolean verdict by $\tau_{\max}$ on **at least one** admissible
     instance $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

   - _Uniform (all-instance) bounded secrecy:_ Every sound procedure
     $\mathcal{A}$ lacks a certified Boolean verdict by $\tau_{\max}$ on
     **every** admissible instance
     $(T, \vec{m}) \in \mathcal{F} \times \mathcal{I}$.

The two regimes are disjoint for any experiment with an admissible instance. Run
the proposed finite-work decider on that instance. Its Boolean verdict would
have to hold throughout its final transcript’s compatible set, where Regime 1
requires both truth values. If the admissible set is empty, the universal
quantifiers in Regime 1 and the uniform version of Regime 2 are vacuous.
[Lean proofs for the two regimes and query budgets](lean/RelationalCrypto/Models/Secrecy.lean)
Note, however, that Regime 1 and Regime 2 do not exhaust all families: a
predicate can be decidable on _part_ of the ciphertext space and permanently
undecidable on the rest (**partial unconditional unrecoverability**). For
example, extend Form 0 to three public symbols $\{a, b, d\}$ with two candidate
laws—the identity and the transposition swapping $a \leftrightarrow b$ while
fixing $d$—under single-use ciphertext-only access and predicate
$P(m) \equiv (m = a)$:

| Observed ciphertext $c$ | Compatible plaintexts | Sound verdict on $m = a$                   |
| :---------------------- | :-------------------- | :----------------------------------------- |
| $a$ or $b$              | $\{a, b\}$            | Both truth values remain possible ($\bot$) |
| $d$                     | $\{d\}$               | $\text{false}$                             |

Here Regime 1 fails (observing $d$ certifies $\text{false}$), and Regime 2 also
fails (no finite work ever decides $m = a$ when $c \in \{a, b\}$), yet every
sound procedure must abstain on at least one instance at _every_ finite horizon.
To avoid artificially excluding permanent partial ambiguity when stating
operational secrecy requirements such as Principle 1 below, we refer simply to
**worst-case** (respectively, **uniform**) **horizon-$\tau_{\max}$
abstention**—requiring every sound procedure within $\tau_{\max}$ to output
$\bot$ on at least one (respectively, every) admissible instance, without
presupposing finite-work decidability. Conversely, proving that a reusable
geometric family achieves Regime 2 explicitly includes establishing finite-work
decidability alongside a horizon-$\tau_{\max}$ lower bound. Separating
worst-case from uniform quantifiers is equally essential: a family admitting one
easy instance and one arbitrarily hard class of instances satisfies worst-case
abstention while failing uniform abstention. Throughout this paper, **Regime 1
is proved constructively** in Form 0 (Proposition 1) and Form I (Theorem 2)
under ciphertext-only access. The repeated-translation example below gives an
exact call bound for one Form I task. For Forms III and IV, growing worst-case
lower bounds under specified access grades remain open (Section 7).

**What an outsider can learn while a reply is pending.** Here the outsider has a
ciphertext and can ask the encryptor to evaluate a point of its choice. At a
given inspection budget, a pending call matches a candidate instance exactly
when the call would still be pending and would have produced the same public
observations through that budget. The outsider must abstain on a yes-or-no
question if two instances still match its whole transcript and give opposite
answers. If all matching instances give the same answer, the transcript
determines that answer. The work needed to deduce it is a further question. An
observation can rule out some keys while leaving both answers possible.
[Lean criterion for a pending call](lean/RelationalCrypto/Models/Secrecy.lean)

Consider two implementations of Form I. In both, the outsider sees one
ciphertext at the public origin $o$, has no known pairs, and asks for the
encryption of $o$. The target plaintext $m$ may be any constructible point other
than $o$, so the query is fresh. The question is whether $m$ lies strictly
inside a public disk centered at $o$. For example, the midpoint of a radius lies
inside, and its rim endpoint lies outside. Either could have produced the
observed ciphertext under a suitable shift (Theorem 2).

- **A delay that preserves uncertainty.** Before using the private shift, the
  encryptor compares the same public radius with itself a fixed number of times.
  Everyone may see every comparison, its answer, and the count so far. At every
  budget before those comparisons finish, the call is pending under every shift
  and the public observations are identical. Both candidate messages therefore
  remain possible. When the reply arrives, it gives the image of $o$, which is
  the shift point $k$. Knowing $k$ lets the outsider reverse the translation and
  test disk membership.

- **A delay that gives the answer away.** The encryptor first compares the
  length of its shift with the public radius. Depending on the answer, it
  presents one of two distinguishable public creations. It then performs the
  remaining public comparisons and finishes the query as usual. Since the target
  was translated to $o$, its distance from $o$ equals the length of the shift.
  The outsider can therefore settle the disk question as soon as it sees which
  creation was presented. Recognizing that creation costs zero difference
  inspections. Even this marker leaves the translation undetermined. Exchange
  the nonorigin plaintext and its shift point. They lie on opposite sides of the
  origin at equal distances, so the two translations are different, send their
  respective plaintexts to the origin, and present the same marker. This works
  for either disk verdict. Replacing just the first public comparison in the
  previous example this way keeps the inspection count the same on that call. It
  changes when the outsider can answer the disk question.
  [Lean proofs for both translation examples](lean/RelationalCrypto/Models/Translation.lean)

A completed reply in one candidate instance and a still-pending call in another
can also distinguish them, even if neither shows an intermediate creation. A
wait on a clock with no difference comparisons adds no work under Section 4.1.
Delaying one call gives no lower bound against procedures that can settle the
question another way.

Excluding $o$ from the admissible plaintexts makes the forward query at $o$
fresh on every instance, even for two repeated targets. If every plaintext
position is admissible and there are no known pairs, any first forward query $q$
could itself be the hidden plaintext, since some translation takes $q$ to the
observed $c$. This obstruction is specific to forward queries. With
chosen-inverse access, an outsider can ask for the preimage of a different
ciphertext. The completed reply supplies a known pair and determines the
translation.
[Lean proofs for both query grades](lean/RelationalCrypto/Models/Translation.lean)

**Exact forward-call bound for a reused translation.** Take a repeated hidden
target $(p,p)$ with $p\ne o$, a public disk centered at $o$, and no known pairs.
The task is to decide whether $p$ lies strictly inside the disk. For every
ciphertext $(c,c)$, one translation takes the midpoint of a public radius to $c$
and another takes its rim endpoint to $c$. The public presentations coincide,
and the two disk verdicts differ. A sound procedure cannot decide from these
observations alone. One forward call at $o$ is fresh on every admissible
instance and reveals the shift. The caller can then undo the translation and
inspect disk membership. Thus exactly one forward call is necessary and
sufficient for this task. Its local inspections and the work of executing the
call are accounted for separately.
[Lean proof for every repeated ciphertext](lean/RelationalCrypto/Models/Translation.lean)

By a **non-trivial** Regime 2 lower bound we therefore mean one that cannot be
achieved by schedule padding alone—for example, a lower bound on the adversary's
**own non-oracle inspections**, a lower bound on the **number of oracle
queries** (charging one unit per call), or an inspection budget $\tau_{\max}$
growing super-linearly relative to the inspection count for a single evaluation
of $\mathcal{S}_T$.

_(Contrast with probabilistic cryptography, predicate dependence, and the supply
of private choices.)_ In Form 0 and Form I, every candidate message maps to the
observed ciphertext under a unique compatible law in $\mathcal{F}$ ("one
compatible law per message"). That 1-to-1 structural symmetry eliminates unequal
law-to-message multiplicities without invoking numbers, though in an external
probabilistic setting a biased distribution over selecting the private law (for
example, choosing $T_{\text{id}}$ far more often than $T_{\text{sw}}$) would
preserve the 1-to-1 possibilistic support while skewing guessing probabilities.
Note also that whether a reused law satisfies Regime 1 already depends on the
target predicate $P$: in Form 0 with a reused law under ciphertext-only access,
every observed ciphertext tuple admits two compatible plaintext tuples related
by swapping $a$ and $b$ everywhere, so the single-message predicate "$m_1 = a$"
still satisfies Regime 1 even with unbounded work, whereas the inter-message
equality predicate "$m_1 = m_2$" fails as soon as the two output identities are
observed.

**Key supply over repeated uses.** Fix the public nonces, public ciphertexts and
access grade. To hide every nontrivial predicate on the full binary history
space, every candidate history must remain possible: apply Regime 1 to the
predicate “the history is this particular tuple.” With exact decryption, a key
gives just one history for this transcript. Hence distinct histories require
distinct compatible keys. For $t$ uses this gives at least $2^t$ compatible
keys, an external count of the alternatives.

For example, use distinguishable public creations as nonces. The sender and
receiver privately select one finite set of nonce identities. At each use they
swap the two symbols if its nonce is in the set and keep them otherwise. For any
finite sequence of distinct nonces, any proposed plaintext history and its
observed ciphertext history determine a compatible set: include precisely the
observed nonces at which the two symbols differ. This single family of finite
keys supports every finite horizon when key size has no uniform bound. Nothing
in this argument requires a fresh private decision during encryption or a
probability distribution on keys. Reusing one keep/swap instruction on the
message alone still reveals equality.
[Lean proofs of key supply and the finite-set example](lean/RelationalCrypto/Models/KeySupport.lean)

#### Deterministic Leakage and Public Nonce Coupling

**When do the observations determine the bijection?** Fix what the outsider has
actually seen, including any public changes or reported work during a query. The
whole bijection is determined exactly when every law in
$\mathcal{F}(\mathcal{T})$ gives the same output at every input. A particular
ciphertext $c$ has a determined plaintext exactly when the surviving laws agree
on $T^{-1}(c)$. A question about that plaintext has a determined answer exactly
when it has the same answer at all those possible preimages. If two compatible
instances give different answers, an outsider sees the same transcript in both
and cannot soundly choose between them. These criteria say what the current
evidence determines. Constructing the point or computing the verdict can still
require inspections.
[Lean proof for a reached transcript](lean/RelationalCrypto/Models/LawRecovery.lean)

With **ciphertext positions alone**, a candidate bijection survives exactly when
applying its inverse to each observed position gives an admissible plaintext
tuple. If all tuples of that length are admissible, every bijection in the
family survives, however many ciphertexts are supplied. Repetition still reveals
a relation immediately. Since $T$ is injective, $c_i=c_j$ exactly when
$m_i=m_j$. Recognizing repeated creations uses Axiom 3 and costs zero difference
inspections. For example, two equal Form I ciphertexts reveal that the
plaintexts coincide. Their common position could be the midpoint of a public
radius or its rim endpoint. In either case the shift carrying that point to the
observed ciphertext reproduces both outputs. Only the midpoint lies strictly
inside the disk. Principle 1 restricts its targets to distinct plaintexts to
remove the equality information.
[Ciphertext compatibility](lean/RelationalCrypto/Models/LawRecovery.lean) ·
[Lean proof for the disk predicate, including repeated outputs](lean/RelationalCrypto/Models/Translation.lean)

With **known input–output pairs**, the pairs alone identify the law exactly when
each different bijection in the public family gives a wrong output on at least
one of the known inputs. In Form 0, one pair suffices. If the two creations are
identical the law is keep, and if they differ it is swap. In Form I, one pair
$a\mapsto b$ also suffices. The displacement from $a$ to $b$ encrypts every
point, and the displacement from $b$ to $a$ decrypts every ciphertext. Both
procedures use zero additional oracle queries. For the family of _all_
bijections between two fixed domains, the same criterion has a different
consequence. If two inputs are unobserved, exchanging their images gives a
second bijection consistent with every pair. If just one input remains,
bijectivity forces its image to be the sole unused output.
[Known-pair criterion and proof for unrestricted bijections](lean/RelationalCrypto/Models/LawRecovery.lean)
· [Form 0 recognition](lean/RelationalCrypto/Mask.lean) ·
[Form I reconstruction](lean/RelationalCrypto/Models/Translation.lean)

A completed forward query at $a$ supplies the known pair $a\mapsto T(a)$. A
completed permitted inverse query at $b$ supplies $T^{-1}(b)\mapsto b$. A
forward query at a guessed target can therefore test the guess by output
identity, but a correct guess disqualifies that run under the Task A freshness
rule below.

To prevent identical plaintexts from producing identical ciphertexts without
drawing a fresh private choice for every message, one may couple each encryption
under a reused private law $T$ to a fresh, non-repeating **public creation** (a
_geometric nonce_). **A fresh nonce can still leave plaintext equality
visible.** For example, say that a nonce-based scheme $(n, c)$ is **publicly
separable** if there exists a public family of bijections $\{\phi_n\}$
invertible from $n$ alone such that $\phi_n^{-1}(c) = T(m)$ depends only on $m$
and the reused private law $T$. On the Euclidean plane $\Pi$, transmitting
$(n, E_n(T(m)))$ via parallelogram displacement $E_n$ uses a fresh nonce and
changes the transmitted point on every invocation, yet is publicly separable:
$\mathcal{O}_E$ immediately applies $E_n^{-1}$ to recover $T(m)$ and still
certifies $m_1 = m_2$ with zero additional queries. Form IV feeds the nonce into
the private round parameters (Section 5.4). For sufficiently close distinct
nonces, some ciphertexts already certify unequal messages. Section 5.4 proves
this without a public reduction of the law.
[Lean proof of equality leakage under a removable public transformation](lean/RelationalCrypto/Models/LawRecovery.lean)

We now separate the two distinct adversarial tasks that arise in the geometric
setting: certifying hidden Axiom 4 relations among fresh, distinct plaintexts
(_Task A_), and checking law-independent geometric identities on an interactive
transcript (_Task B_).

#### Task A: Hiding Relations Among Hidden Plaintexts

To prevent trivial target-query cheats under adaptive chosen-query or
chosen-inverse access without creating an artificial rejection side channel, we
enforce **freshness** as a rule on adaptive query histories:

For geometric queries the rule applies to the position reproduced in the common
frame. A second presentation of the same position is a query at that position.

- **Freshness Rule:** Since target ciphertexts $\vec{c} = (c_a, c_b, \dots)$ are
  public, $\mathcal{A}$ is syntactically forbidden from submitting any
  $c_j \in \vec{c}$ as an inverse query (and any passively supplied known pairs
  in $\mathcal{T}_0$ are disjoint from the target pairs). For forward queries,
  the oracle evaluates $T(q)$ normally on every submitted $q$ and **never
  returns a rejection signal** indicating whether $q$ coincides with a hidden
  target $m_j$ (since a rejection signal on a guessed plaintext would itself
  leak membership in $\vec{m}$). Instead, a completed run is **fresh** if and
  only if no target plaintext $m_j \in \vec{m}$ was submitted as a forward
  query; any non-fresh run is disqualified after halting (its verdict is
  replaced by $\bot$ and does not count as a valid certification). Because the
  oracle's responses do not depend on freshness, $\mathcal{F}(\mathcal{T})$
  remains determined strictly by the observable transcript $\mathcal{T}$.

**Principle 1 (Hiding the Difference).** Fix a public family $\mathcal{F}$ of
encryption rules $T : \mathcal{M} \to \mathcal{C}$ over a **comparative
dissimilarity space** (using the comparisons of Axiom 4 and the domain-relative
betweenness of the space paper), an access grade, an admissible set
$\mathcal{I}$ of distinct plaintext tuples, and an inspection budget
$\tau_{\max}$. **Uniform geometric secrecy requires** that every sound procedure
abstain through this horizon on every admissible instance, for each nontrivial
target relation. **Worst-case geometric secrecy requires** that, for each such
relation, every sound procedure abstain through the horizon on at least one
admissible instance. Apply these requirements to fresh runs under the rule just
given. The target relations include:

1. **Exact congruence:** $m_a m_b \equiv m_c m_d$,

2. **Ordinal proximity:** $(m_a, m_b) \prec (m_a, m_c)$, and

3. **Collinear betweenness:** $B(m_a, m_b, m_c)$ in the specified domain. For a
   planar protocol this is betweenness in $\Pi$. A test limited to the visible
   creations can give a different answer.
   [Betweenness in finite stages and in the constructed plane](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)

Preservation of an observable relation can reveal it even when exact differences
remain hidden. The localization result in Theorem 1 uses more structure. On an
Archimedean ordered line with constructible midpoints and outward doubling, two
distinct known pairs and unrestricted queries let the observer bracket and
bisect the preimage of a target under a strictly monotonic map. A general
comparative dissimilarity space can lack even a midpoint between distinct
creations. Under the Freshness Rule an incidental exact hit disqualifies that
run. Under unrestricted localization it recovers the target.
[Counterexample without midpoints](../../space/archived/relational_foundations_of_space.md#33-finite-comparison-tables-rulers-and-non-euclidean-countermodels)

**Scale bound and inverse continuity.** Forward continuity of $T$ alone
guarantees only that sufficiently close plaintexts map to close ciphertexts;
backward inference from ciphertexts to plaintexts relies on continuity of the
_inverse_ $T^{-1}$. If $\mathcal{O}_E$ knows an inverse-continuity bound valid
for **every** law $T' \in \mathcal{F}(\mathcal{T})$ still compatible with its
transcript—that is, a ciphertext segment $\varepsilon'$ such that
$(T'(m_a), T'(m_b)) \prec \varepsilon'$ implies $(m_a, m_b) \prec \delta'$
across all $T' \in \mathcal{F}(\mathcal{T})$—then observing sufficiently close
ciphertexts $(c_a, c_b) \prec \varepsilon'$ certifies plaintext proximity
$(m_a, m_b) \prec \delta'$. As proved in Proposition 3 (Section 6.1), every
fixed-depth-$m$ Form III chain admits a **uniform** Lipschitz bound on $T^{-1}$
across _all_ interior anchor choices (even as anchors approach the boundary
circle), supplying an explicit family-wide inverse-continuity bound directly.
Under chosen-query access, finitely many probes near a reference plaintext $m_0$
can further narrow $\mathcal{F}(\mathcal{T})$ when the public family has known
geometric regularity (continuity alone does not suffice for calibration, since
distinct continuous maps can agree on every sampled point while varying
arbitrarily steeply between them). For families admitting such a common or
calibratable inverse-continuity bound, we therefore restrict the admissible
input set $\mathcal{I}$ to the **Scale-Bounded Principle 1**: distinct
plaintexts pairwise separated by more than a fixed _resolution segment_
$\delta$, so the guarantee covers only messages kept at least that far apart.
Section 6 returns to the consequences.

#### Task B: Chosen-Query Structural Invariants

Even before attacking fresh, hidden targets, an adversary with interactive
access may test whether a black-box bijection $E$ on $\mathcal{M}$ obeys rigid,
law-independent geometric identities that can falsify membership in a cipher
family.

**Definition 2 (Chosen-Query Structural Invariant).** Let $\mathcal{F}$ be a
public family of bijective encryption rules (or chains of laws) on a locus
$\mathcal{M}$ in a **comparative dissimilarity space** (including a product of
constructible circles in Forms III and IV). A **chosen-query structural
invariant** for $\mathcal{F}$ is a finite adaptive procedure using forward
queries (and, if granted, inverse queries) to a black-box bijection $E$ on
$\mathcal{M}$, together with a verifiable Axiom 3 or Axiom 4 geometric predicate
on its completed query–response transcript such that:

1. the predicate holds **identically for every** $E \in \mathcal{F}$, and

2. there exists at least one bijection $\tilde{E}$ on $\mathcal{M}$ whose
   transcript **violates** the predicate.

The cost includes all difference inspections used to complete the test. A
uniform bound on that work is a separate claim.

A failed check rules out every member of $\mathcal F$. A passing transcript
certifies membership exactly when every admissible bijection that could have
produced the whole transcript belongs to $\mathcal F$. If a member and an
outsider can produce the same transcript, membership remains undecided.

For example, let $a,b,c$ be three public creations and allow any bijection on
them as the black box. Ask for the image of $a$ and check whether the reply is
$a$. The identity and the swap of $b$ with $c$ are the only laws that pass. If
those two laws form the tested family, the reply $a$ certifies membership while
leaving both laws possible. If the tested family contains only the identity, the
same reply leaves an outsider possible. A reply of $b$ rules out membership in
either family. The test uses one forward query. Recognizing its reply uses Axiom
3 and costs zero difference inspections.
[Lean proofs of membership and the three-creation test](lean/RelationalCrypto/Models/LawRecovery.lean)

Separating Definition 2 from Principle 1 keeps our claims exact: Principle 1
governs secrecy of unqueried targets on an explicit admissible set
$\mathcal{I}$, while Definition 2 captures falsifiable structural identities in
interactive transcripts (such as the short-chain invariants proved in Section
5.3).

### 4.4 The Collapse Theorem

To build complex transformations from a fixed finite sequence of elementary
rules, $\mathcal{O}_A$ composes encryption rules into a chain
$T = R_m \circ \dots \circ R_1$. However, naive chaining fails whenever the
elementary family is closed under composition. Under Postulate B, we must
distinguish **query count** from **total inspection count**, since each oracle
query carries the active chain's sequential evaluation cost.

**Theorem 1 (Geometric Collapse).** Let $\mathcal{G}$ be one of the four classes
below. Classes (1)–(3) act on the **constructible Euclidean plane** $\Pi$, which
supplies parallel projections, proportions, and equilateral trilateration. Class
(4) acts on an **Archimedean ordered line** $L$ on which the observer can
construct midpoints and double a segment outward. Lines in $\Pi$ supply both
operations.

1. **Isometries** on $\Pi$ (maps preserving the difference of every pair onto
   its own image: $T(a)T(b) \equiv ab$ for all $a, b \in \Pi$),

2. **Similitudes** on $\Pi$ (maps preserving all proportions $(a, b) : (c, d)$),

3. **Affinities** on $\Pi$ (invertible affine maps, which preserve collinearity,
   noncollinearity, and parallelism), or

4. **One-dimensional strictly monotonic maps** on an Archimedean line $L$
   (injective maps on $L$ preserving betweenness $B(a, b, c)$).

Then any finite chain $T = R_m \circ \dots \circ R_1$ of transformations drawn
from $\mathcal{G}$ collapses into a single transformation $T \in \mathcal{G}$,
yielding two distinct structural shortcuts:

- _Reconstruction independent of chain depth for classes (1)–(3):_ Given three
  known pairs whose plaintexts and ciphertexts each form a noncollinear triangle
  for affinities, or two distinct known pairs plus the law’s orientation for
  similitudes and isometries, an adversary $\mathcal{O}_E$ reconstructs
  $T^{-1}(c)$ for any target $c$ using **zero additional oracle queries** and a
  fixed constant number of compass-and-straightedge steps, independent of the
  chain depth $m$. The number of difference inspections inside these
  constructions is a separate cost.

- _Logarithmic-query bisection collapse for class (4) (unrestricted chosen-query
  localization):_ Given two distinct known pairs on $L$ and unrestricted
  chosen-query access to $T$, the observer can localize $T^{-1}(c)$ for any
  target $c$ in the image of $T$ to within a positive tolerance. A query can
  land on the target itself. For example, with the identity law and two known
  fixed endpoints, a target at their midpoint is recovered on the first midpoint
  query. This result therefore uses unrestricted queries. The observer specifies
  the tolerance by creating the two endpoints of a segment $\delta$. Axiom 3
  distinguishes these endpoints, so No Self-Difference
  ([Kanat-Alexander, 2026a, Section 2.1](../../space/archived/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5))
  makes $\delta$ positive. The observer uses outward doubling to bracket
  $T^{-1}(c)$ (which terminates in finitely many steps by Archimedean
  comparability,
  [Kanat-Alexander, 2026a, Section 4.1](../../space/archived/relational_foundations_of_space.md#41-breakpoints-from-comparative-dissimilarity-space-to-an-archimedean-euclidean-plane))
  followed by midpoint bisection. On a bracket of width $W$, the **query count**
  grows only logarithmically with the ratio of $W$ to $\delta$ (the number of
  midpoint halvings needed to reduce $W$ below $\delta$, plus the outward
  doublings needed to bracket $T^{-1}(c)$ on an unbounded line), avoiding linear
  search along $L$. This proves finite localization. To certify a Boolean
  predicate by bisection, the observer must reach a bracket on which the
  predicate is constant and be able to recognize that fact from the available
  evidence. For example, trisect the initial segment and ask whether the
  preimage is its first trisection point. With the identity law and that point
  as the ciphertext, every midpoint bracket contains the point strictly inside
  it: no fraction with denominator a power of two equals one third. Every
  bracket by itself still permits both verdicts. Under unrestricted access a
  direct query at the trisection point settles this equality. The work for
  localization includes the inspections made by the oracle on each query and
  those made locally in bracketing, constructing midpoints, and testing the
  stopping condition. When each query has the same inspection cost, the oracle
  contribution is that cost times the number of queries. For the plane-ruler
  implementation, each reply supplies construction records on the oriented
  output line, so the caller can read which side contains the preimage from
  those records. It inspects the bracket width against the tolerance once before
  each halving and once more when it stops. With $h$ halvings, the total is
  therefore the sum of the actual oracle inspection counts for all outward and
  midpoint queries, plus $h+1$ local inspections. When the initial bracket
  already fits, there is still one tolerance check. The $h+1$ count covers the
  width test. A predicate-specific stopping test needs its own accounting.
  [Metered search](lean/RelationalCrypto/Models/SearchWork.lean) ·
  [Trisection counterexample](lean/RelationalCrypto/Bisection.lean)

_Proof._ Each class $\mathcal{G}$ forms a semigroup (indeed, a group for
invertible maps) under composition: if $R_1, R_2$ preserve individual pair
differences, proportions, parallelism, or injectivity and betweenness, then
$R_2 \circ R_1$ preserves the same invariant. For an affinity, the observer
reads the target’s two coefficients in the ciphertext triangle and constructs
the point with those same coefficients in the plaintext triangle. Every
invertible affine map takes a noncollinear triangle to a noncollinear triangle,
so these known pairs determine the inverse everywhere. More generally,
preservation of parallel directions suffices for this reconstruction whenever
the known pairs form triangles on both sides. To see why there is no extra
freedom to transform the coefficients, the induced map on the generated
coordinate field fixes rational numbers and preserves squares. Positive elements
there are nonzero squares, so the map preserves strict order. A rational between
two distinct real coefficients then separates them, forcing the map to fix each
coefficient.
[Proof for the square-root-closed coordinate field](lean/RelationalCrypto/Models/AffineCollapse.lean)
[Lean proof for the observer’s generated plane](lean/RelationalCrypto/Models/GeneratedReconstruction.lean)
For an isometry or similitude, construct an equilateral tip on the plaintext
base. The given orientation specifies which of the two equilateral tips on the
ciphertext base is its image. The two bases give the scale ratio, which is the
unit ratio for an isometry. Transferring the target’s three differences from the
ciphertext vertices back at the inverse scale determines its plaintext by
trilateration.
[Spatial proportion proof](../../space/archived/lean/RelationalSpace/Proportions/Geometry.lean)
·
[Lean proof for isometries and similitudes](lean/RelationalCrypto/Models/Similarity.lean)
For a strictly monotonic map $T$ on $L$, injectivity and preservation of
$B(a, b, c)$ ensure that distinct inputs have distinct images and that
$B(a, b, c) \iff B(T(a), T(b), T(c))$ for all $a, b, c \in L$ (ruling out
constant maps and flat intervals). Hence two distinct known pairs
$(m_1, c_1), (m_2, c_2)$ fix whether $T$ preserves or reverses the direction of
$L$, and for any target $c$ in the image of $T$, comparing a queried image
$T(x)$ against $c$ unambiguously identifies which ray from $x$ contains
$T^{-1}(c)$. By Archimedean comparability, stepping outward from $m_1$ by
repeated doubling surpasses $T^{-1}(c)$ in finitely many steps, bracketing
$T^{-1}(c)$ within a segment of width $W$; repeated midpoint bisection then
halves the bracket at every query until it falls strictly below $\delta$.
$\blacksquare$

![Affine collapse: zero-query reconstruction from three noncollinear known pairs](figures/collapse_affine_reconstruction.svg)

_Figure 3._ Depth-independent affine collapse (Theorem 1, classes 1–3): any
finite chain $T = R_m \circ \dots \circ R_1$ of affinities preserves parallel
projections, so three noncollinear known pairs $(m_i, c_i)$ reconstruct
$m = T^{-1}(c)$ directly by transferring parallel-line ratios with zero
additional oracle queries.

![Monotonic bisection collapse along a line](figures/collapse_monotonic_bisection.svg)

_Figure 4._ Logarithmic-query bisection collapse for one-dimensional strictly
monotonic chains (Theorem 1, class 4): outward doubling from known points
$m_1, m_2$ brackets $T^{-1}(c)$ within width $W$, and midpoint queries
$q_1, q_2, q_3, \dots$ halve the bracket until its width falls strictly below
tolerance $\delta$.

The tolerance can have any constructible length and direction. To make two fresh
endpoints for a chosen positive difference, take its displacement, choose an
existing creation furthest along that direction, and place two successive copies
beyond it. Each new endpoint lies further along that direction than every old
creation. At each bisection step the observer compares the actual bracket
endpoints with these tolerance endpoints in the same frame.
[Lean construction and localization proofs](lean/RelationalCrypto/Models/PlaneRuler.lean)

**Corollary 1 (Escaping the Collapsible Classes).** Any geometric chain of
encryption rules evaluated on a common Euclidean domain (or lifted to a
Euclidean covering plane) that avoids the specific reconstruction and bisection
shortcuts of Theorem 1 must exit the isometric, similitude, affine, and
one-dimensional strictly monotonic classes. As a constructive design strategy, a
cipher can leave these four classes by combining geometrically incompatible
operations—for instance, non-linear folding, competing reference anchors, or
bounded cyclic wrapping (mirroring Shannon's product ciphers, 1949, and the
incompatible-group principle of Lai and Massey, 1991)—with privately selected
round laws interleaved across the chain so it cannot be peeled from either end.
(Theorem 1 does not establish that this strategy is the sole way to escape those
classes, nor does exiting these four classes prove the absence of all other
procedures using few inspections; proving lower bounds for a specific family
remains a separate open problem.)

## 5. Geometric Constructions

We now construct four elementary geometric cryptographic primitives strictly
within our constructible Euclidean plane $\Pi$ of
[Kanat-Alexander (2026a, Section 4)](../../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)
(summarized in Section 2), using only compass-and-straightedge operations on
finitely posited creations. Form 0 needs two distinguishable messages and two
reversible laws to hide either message behind either output. For the geometric
forms below, we give explicit constructions and count the work of specified
procedures. In each construction, geometric points (such as displacement targets
or interior anchors) denote potential positions inside $\Pi$ serving solely as
parameters identifying which rule (or chain of rules) from the public family
$\mathcal{F}$ the authorized observers have placed in force.

### 5.1 Form I: Parallelogram Displacement (Unconditional Ciphertext-Only Unrecoverability)

The geometric counterpart to Form 0 requires no chain and no computational bound
(only Postulate E under ciphertext-only access), extending single-use
unconditional possibilistic masking to the **constructible Euclidean plane**
$\Pi$. _(Specifically, parallelogram translation relies on flat parallelism from
a **Euclidean plane**, whereas the abstract single-use Regime 1 property holds
for any transitive bijection family—such as circular rotations.)_

**Construction (Geometric One-Time Pad).** Fix a public origin $o \in \Pi$ and
let $\mathcal{M} = \mathcal{C} = \Pi$. Define the public family
$\mathcal{F}_{\text{pad}} = \{E_k\}_{k \in \Pi}$ of all planar translations,
where each law $E_k$ is parameterized by a point $k \in \Pi$ specifying the
displacement from $o$ to $k$: given a plaintext point $m \in \Pi$, $c = E_k(m)$
is the reflection of $o$ across the midpoint of $\overline{mk}$—the unique point
such that $\overline{oc}$ and $\overline{mk}$ share a midpoint:

$$
\mu(o, c) = \mu(m, k).
$$

(When $o, m, k$ are non-collinear, $c$ is the point completing the parallelogram
$omck$, so that $mc \equiv ok$, $kc \equiv om$, $L(m, c) \parallel L(o, k)$, and
$L(k, c) \parallel L(o, m)$; when $k=o$, the displacement fixes $m$; in the
remaining collinear cases, $c$ is obtained by transferring segment
$\overline{ok}$ along the line starting from $m$ in the direction
$\overrightarrow{ok}$.) Knowing the active law
$E_k \in \mathcal{F}_{\text{pad}}$, decryption $D_k(c) = E_k^{-1}(c)$ reverses
the displacement: $m$ is the reflection of $k$ across $\mu(o, c)$.

![Form I parallelogram displacement c = E_k(m)](figures/form1_parallelogram_displacement.svg)

_Figure 5._ Form I (Parallelogram Displacement): given public origin $o$ and
private parameter $k$, $c = E_k(m)$ is the unique point sharing diagonal
midpoint $\mu(o, c) = \mu(m, k)$, completing parallelogram $omck$.

**Theorem 2 (Ciphertext-Only Single-Use Unrecoverability and Multi-Use
Collapse).**

1. _Single use (Regime 1, ciphertext-only):_ Under ciphertext-only access to a
   single public output $c \in \Pi$ (with no other evaluations of $E_k$) and
   Postulate E (so every pairing
   $(m', E_{k'}) \in \Pi \times \mathcal{F}_{\text{pad}}$ is initially possible
   for $\mathcal{O}_E$), for every candidate plaintext $m' \in \Pi$ there exists
   a unique compatible translation law $E_{k'} \in \mathcal{F}_{\text{pad}}$
   such that $E_{k'}(m') = c$. Every initially nonconstant predicate of the
   plaintext and fixed public references therefore retains both truth values.
   The private parameter can still satisfy a relation with the message. For
   example, if $c=o$, then $o$ is the midpoint of $m$ and $k$, so $om\equiv ok$
   in every compatible explanation.

2. _Reused law._ A candidate plaintext pair $m_1,m_2$ is compatible with the
   ciphertext positions $c_1,c_2$ exactly when its directed displacement equals
   that from $c_1$ to $c_2$. Equal outputs therefore allow every pair of the
   form $(m,m)$. For distinct outputs, $c_1 c_2 \equiv m_1 m_2$ and
   $L(c_1, c_2) \parallel L(m_1, m_2)$. One known input–output pair determines
   the entire translation.

_Proof._ (1) For any $m' \in \Pi$ and $c \in \Pi$, reflecting $m'$ across
$\mu(o, c)$ uniquely constructs the parameter $k' \in \Pi$ specifying
$E_{k'} \in \mathcal{F}_{\text{pad}}$, so every point of $\Pi$ remains
consistent with $c$. (2) Applying the same displacement to both inputs preserves
their directed displacement. Conversely, choose the shift carrying $m_1$ to
$c_1$ as in (1). If both pairs have the same directed displacement, that shift
also carries $m_2$ to $c_2$. Once one input and its output are known, applying
their displacement at any other input evaluates the law there. Reversing it
decrypts any output.
[Spatial midpoint and reflection proofs](../../space/archived/lean/RelationalSpace/Constructible/PlaneConstructions.lean)
· [Lean proof of Theorem 2](lean/RelationalCrypto/Models/Translation.lean)
$\blacksquare$

![Form I multi-use difference leak under a reused translation law](figures/form1_reuse_leak.svg)

_Figure 6._ Multi-use collapse of Form I (Theorem 2(2)): reusing the same
translation law $E_k$ on two plaintexts $m_1, m_2$ yields $c_1, c_2$ with
$c_1 c_2 \equiv m_1 m_2$ and $L(c_1, c_2) \parallel L(m_1, m_2)$, exposing their
exact pairwise difference and direction.

Parallelogram displacement achieves unconditional ciphertext-only possibilistic
unrecoverability (Definition 1(1)) even against an adversary with an unlimited
inspection budget, but inherits the single-use barrier of Form 0: reusing a
shift exposes the displacement between messages. Independent private shifts
suffice to keep every plaintext tuple compatible with every ciphertext tuple of
the same length. Under reuse, the first plaintext’s location relative to a
public disk can still take either verdict, as proved in Section 4.3. Note that
the theorem describes which explanations exist. No distribution on the private
shift is supplied. Restricting the shifts to a public ball $D(o;s)$ would
already reveal $m\in D(c;s)$. On the constructible circle every point can rotate
to every other. Its countably infinite group of rotations still admits no
countably additive uniform probability on individual rotations: equal positive
masses would have infinite sum, and zero masses would sum to zero.

### 5.2 Form II: Iterated Bisector Folding

To destroy Axiom 4 ordering with a single elementary geometric rule, we
introduce the simplest non-monotonic planar operation: folding space onto
itself. _(Although instantiated here inside the **constructible Euclidean
plane** $\Pi$, folding across a perpendicular bisector uses only perpendicular
bisectors and mirror reflections—requiring just a **neutral plane** with
constructible reflections, not Euclid's parallel rule.)_

**Construction (Half-Space Mirror Fold).** Parameterize the fold $F_k$ by a
dividing line $H_k$ in the plane $\Pi$ (for instance, the perpendicular bisector
of a public anchor $o$ and a parameter point $k \in \Pi \setminus \{o\}$), which
partitions $\Pi \setminus H_k$ into two open half-planes $H_k^+$ and $H_k^-$
(with $o \in H_k^+$). Define $F_k : \Pi \to \Pi$ with image $H_k^+ \cup H_k$ by:

$$
F_k(x) = \begin{cases} x & \text{if } x \in H_k^+ \cup H_k, \\ \rho_{H_k}(x) & \text{if } x \in H_k^-, \end{cases}
$$

where reflection $\rho_{H_k}$ fixes each point on $H_k$. For $x$ off $H_k$, it
gives the distinct point such that $H_k$ is the perpendicular bisector of
$\overline{x \rho_{H_k}(x)}$.

**Properties:**

- **Non-Monotonicity:** As $x$ varies along a line crossing $H_k$ (passing
  through the constructible intersection with $H_k$ inside $\Pi$, or
  continuously along a real line segment in the external completion
  $\mathbb{R}^2$), its image $F_k(x)$ approaches $H_k$, reaches a crease at
  $H_k$, and reflects back into $H_k^+$ along a second ray meeting the crease
  (retracing its incoming path when the crossing is perpendicular). Betweenness
  is destroyed: triples with $B(x_a, x_b, x_c)$ map to folded triples whose
  relative proximity reverses.

![Form II half-space mirror fold across perpendicular bisector H_k](figures/form2_halfspace_fold.svg)

_Figure 7._ Form II (Half-Space Mirror Fold): reflection across $H_k = H(o, k)$
maps every $x \in H_k^-$ onto $y = \rho_{H_k}(x) \in H_k^+$ (creating two
pre-images $\{y, x\}$ for every $y \in H_k^+$) and creases collinear triples
$(x_a, x_b, x_c)$ crossing $H_k$, destroying betweenness.

- **Pre-Image Branching:** Every point $y \in H_k^+$ has exactly two distinct
  pre-images ($y$ and $\rho_{H_k}(y)$). A point on the crease has exactly one
  pre-image, itself. A point on the discarded open side has none.
  [Lean proof of the three cases](lean/RelationalCrypto/Models/Fold.lean)
  Composing a chain of fold laws $F_{k_1}, F_{k_2}, \dots$ across non-parallel
  bisectors splits an output point into a tree of scattered pre-images across
  $\Pi$ that can double at every fold (a branch dies out only where a candidate
  lies on the wrong side of the preceding crease).

- **Irreversibility:** For an output off the crease, even an authorized observer
  who knows the active law $F_k$ needs information about the original half-plane
  to distinguish its two pre-images. Iterated folding therefore yields a
  geometric **information-losing operation**, not a reversible cipher. (One-way
  here means information-losing: the original input cannot be singled out among
  its pre-images. It is not preimage resistance—an observer who knows the active
  fold laws can construct _some_ pre-image by unfolding, and under a single fold
  every output is its own pre-image.)

### 5.3 Form III: The Dual-Circle Chord-Swing Cipher

How can a purely geometric chain of encryption rules in the **constructible
Euclidean plane** $\Pi$ combine non-monotonic folding, non-linear stretching,
cyclic wrapping, _and_ exact reversibility for the insider—reusing a fixed
finite chain across messages without numbers, coordinates, or arithmetic?

The solution unites three mechanisms into a single compass-and-straightedge
architecture inside $\Pi$ (using congruent circles, circle–circle intersections,
perpendicular bisectors, and commuting circle rotations, with its covering-plane
non-affinity analysis below further relying on $\Pi$'s external $\mathbb{R}^2$
embedding from an **Archimedean Euclidean plane**): **distinct round anchors**
(measuring distance to the off-center point specifying each round law within the
common public frame), **alternating cross-coupling** (holding one component
fixed to drive the other, as in a Feistel/Hénon round; Feistel, Notz, and Smith,
1975; Hénon, 1976), and **cyclic wrapping** (moving along a closed circle so
displacements wrap seamlessly without boundary collisions). We construct Form
III as a bare deterministic reversible core (analogous to a block cipher); as
noted in Section 4.3, preventing repeated plaintexts from producing identical
ciphertexts under a reused chain requires coupling a fresh public nonce into the
active round parameters, which we specify explicitly in Form IV (Section 5.4).

#### Setup

Let $C_1 = S(o_1; r_1)$ and $C_2 = S(o_2; r_2)$ be two congruent public
reference circles in $\Pi$ with centers $o_1, o_2$ and congruent radii
$o_1 r_1 \equiv o_2 r_2$. Equip each circle $C_i$ with a public cyclic
orientation specified synthetically by three distinct posited reference points
in $P_{\text{pub}}$: a base point $e_0 \in C_i$, its forward quarter-turn
$e_1 \in C_i$ (equidistant from $e_0$ and the antipode $\bar{e}_0$), and the
antipode $\bar{e}_1 \in C_i$ of $e_1$.

- **Message Space:** The constructible geometric torus $C_1 \times C_2$ equipped
  with the maximum component dissimilarity of
  [Kanat-Alexander (2026a, Section 3.1)](../../space/archived/relational_foundations_of_space.md#31-dissimilarity-balls-spheres-and-product-dissimilarity).
  A plaintext is an ordered pair of posited points $(x, y)$ with $x \in C_1$ and
  $y \in C_2$.
  [Lean proof of the product-ball identity](../../space/archived/lean/RelationalSpace/Comparison/Loci.lean)

- **Active Round Chain (Geometric Parameterization):** A fixed finite
  alternating chain of Type-I and Type-II round laws, specified by a sequence of
  interior anchor points $k_a, k_c, \dots$ lying strictly inside the open disk
  bounded by $C_1$ (and distinct from $o_1$), alternating with interior anchors
  $k_b, k_d, \dots$ lying strictly inside the open disk bounded by $C_2$ (and
  distinct from $o_2$). The circles and open disks represent potential compass
  loci; under Postulate E, the shared secret is which specific chain of round
  laws is active, reused across messages.

#### The Elementary Chord-Swing Operator

Let $C = S(o; r)$ be a circle, and let $s = \overline{pq}$ be any segment
strictly shorter than the diameter of $C$ (i.e., strictly shorter than
$\overline{r \bar{r}}$, where $\bar{r}$ is the antipode of $r$ on $C$) and
strictly greater than zero ($p \neq q$).

For any point $y \in C$, construct the circle $S(y; s)$ centered at $y$ with
radius congruent to $s$. Because $s$ is strictly positive and strictly less than
the diameter of $C$, the circles $C$ and $S(y; s)$ intersect (by circle–circle
closure in
[Kanat-Alexander, 2026a, Section 4.2](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane))
in **exactly two distinct constructible points**, lying on opposite sides of the
diameter $\overline{y \bar{y}}$:

- Define $\sigma_+(y; s)$ as the unique point of $C \cap S(y; s)$ in the
  **forward** open half-plane of $\overline{y \bar{y}}$.

- Define $\sigma_-(y; s)$ as the unique point of $C \cap S(y; s)$ in the
  **backward** open half-plane of $\overline{y \bar{y}}$.

**Geometric schedule for a signed chord swing.** Fix the center $o$ and the
public orientation reference points $e_0,e_1,\bar e_1$ on $C$. Given $y\in C$
and a valid opening $s=\overline{pq}$:

1. _Candidate intersections._ Construct $S(y;s)$ and intersect it with $C$ to
   obtain the two candidates $\{w_1,w_2\}$.

2. _Forward quarter-turn marker._ If $y=e_0$, take $y_\perp=e_1$. Otherwise
   construct $S(e_0;\overline{e_0y})$ and $S(y; \overline{e_0 y})$, intersect
   them to obtain $\{a_1, a_2\}$, construct the perpendicular bisector diameter
   $H = L(a_1, a_2)$, and intersect $H \cap C$ to obtain $\{h_1, h_2\}$. Because
   reflecting $\bar{e}_1$ across the diameter $H(e_0, y)$ yields the exact
   forward quarter-turn $\tau_{e_0 \to y}(e_1) = y_\perp$ for every
   $y \neq e_0$, check $\bar{e}_1 = h_1$ and $\bar{e}_1 = h_2$: if either holds
   (which occurs precisely when $y = \bar{e}_0$), set $y_\perp = \bar{e}_1$.
   Otherwise construct $S(h_1; \overline{h_1 \bar{e}_1})$, intersect it with $C$
   to obtain $\{u_1, u_2\} = \{\bar{e}_1, y_\perp\}$, and check
   $u_1 = \bar{e}_1$ to isolate $y_\perp$.
   [Lean proof of the quarter-turn construction](lean/RelationalCrypto/Models/QuarterMarker.lean)

3. _Oriented branch selection (one difference comparison):_ Because
   $w_+ = \sigma_+(y; s)$ lies in the open forward semicircle centered at
   $y_\perp$ while $w_- = \sigma_-(y; s)$ lies in the opposite semicircle,
   Euclidean chord monotonicity guarantees strictly
   $(w_+, y_\perp) \prec (w_-, y_\perp)$ for every valid chord $s$. Ask once
   whether $(w_1, y_\perp) \prec (w_2, y_\perp)$. For $\sigma_+$ take the nearer
   candidate, and for $\sigma_-$ take the farther. The same question works in
   either presentation order.
   [Lean proof of the selection and its single inspection](lean/RelationalCrypto/Models/SwingInspections.lean)

Step 3 explicitly compares two differences once. Recognizing the identities of
given creations uses zero difference inspections. Comparisons used inside the
geometric constructions must also be counted. Section 5.4 shows how to make a
reported inspection count independent of the chosen branch. A completed chain of
$m$ Form III double swings therefore uses $2m$ selection inspections plus every
inspection made in preparing those swings. The following implementation gives an
inspection count for each signed swing. Section 5.4 accounts for complete
chains, including the translation and midpoint in Form IV.

For a complete example, start at the public base $e_0$ with the compass open
from $e_0$ to its forward quarter $e_1$. Scan the four public creations
$o,e_0,e_1,\bar e_1$. The original circle contains three of them, so testing
that circle first costs four equality inspections followed by three on the
survivors. The circle centered at $e_0$ contains only $e_1$ and $\bar e_1$ among
the four. Testing it first costs four inspections followed by two. Both scans
return exactly the same two endpoints, and the marker is already $e_1$. With the
final comparison included, one evaluation costs **eight inspections** and the
other costs **seven**, for either sign of the swing.
[Lean proof of both executions](lean/RelationalCrypto/Models/SwingInspections.lean)

For a general starting point, an evaluator can first reproduce the seven input
positions $o,e_0,e_1,\bar e_1,y,p,q$ from the presentations of Section 3. It
uses their local construction records to create or reuse the candidate
intersections and the auxiliary points on the branch it takes. It then scans the
resulting stock to identify the intersections. At $e_0$ it needs only the
candidate scan. At the antipode of $e_0$ it also scans for the equilateral tips
and for the ends of their diameter. At any other start it performs a fourth scan
for the reflection of $\bar e_1$. Testing a point for membership in the tips'
line asks whether its differences from $e_0$ and $y$ are equal. The evaluator
can use either end of the diameter as the center of the auxiliary circle.
[Lean construction and proof for all three branches](lean/RelationalCrypto/Models/ScheduledSwing.lean)

The scanned stock is the evaluator's catalog of positioned candidates. Temporary
marks used only to process records have no entry in that catalog. If the catalog
contains $N$ creations, each scan asks $N$ equality questions for its first
locus and one more for each point that passes. The final selection asks one
strict question. Thus the base start costs at most $2N+1$ inspections, while
every other start costs at least $3N+1$. If an observer is told both $N$ and the
count for this individual swing, those two reports decide whether the swing
started at $e_0$. A report giving only the total for a whole chain supplies
different information. For a recipient starting from just the equilateral seed,
the seven presentations add at most seven creations, even when a presentation is
long. Each of at most four intersections adds at most two more. That gives
$N\le18$ and a uniform upper bound of **145 inspections** for this recipient’s
signed swing, for either sign. The bound counts inspections of differences.
Message length and the work of processing construction records are separate
quantities.
[Lean proof of the uniform upper bound](lean/RelationalCrypto/Models/ScheduledWork.lean)

![Elementary signed chord-swing operator on circle C](figures/form3_chord_swing_operator.svg)

_Figure 8._ Elementary signed chord-swing operator on circle $C = S(o; r)$:
compass circle $S(y; s)$ intersects $C$ at two points on opposite sides of
diameter $\overline{y\bar{y}}$, and comparison against the forward quarter-turn
marker $y_\perp$ uniquely selects $\sigma_+(y; s)$ in the forward open
half-plane and $\sigma_-(y; s)$ in the backward open half-plane.

**Lemma 1 (Validity of Anchor Chords).** If $x \in C_1$ and $k$ lies strictly
inside the open disk of $C_1$, then the segment $\overline{xk}$ is strictly
positive and strictly shorter than the diameter of $C_2$.

_Proof._ Since $x$ lies on the boundary $C_1$ and $k$ lies in the open interior,
$x \neq k$. By the Euclidean triangle inequality applied to $\triangle x o_1 k$
(or collinearity if $x, o_1, k$ lie on a diameter), the segment $\overline{xk}$
is at most the concatenation of $\overline{x o_1}$ (a radius) and
$\overline{o_1 k}$ (strictly less than a radius), hence strictly shorter than
two radii—the diameter of $C_1$, which is congruent to the diameter of $C_2$.
$\blacksquare$

**Lemma 2 (Exact Compass Reversibility).** For every $y \in C$ and every valid
chord segment $s$,

$$
\sigma_-\bigl(\sigma_+(y; s); \, s\bigr) = y \quad \text{and} \quad \sigma_+\bigl(\sigma_-(y; s); \, s\bigr) = y.
$$

_Proof._ Let $y' = \sigma_+(y; s)$. By construction, $y' \in C$,
$y y' \equiv s$, and $y'$ lies in the forward open half-plane of the diameter
through $y$. Consequently, $y$ lies in the backward open half-plane of the
diameter through $y'$. Since $y \in C \cap S(y'; s)$ and there is a unique
intersection in each open half-plane of the diameter through $y'$, we conclude
$\sigma_-(y'; s) = y$. The reverse identity follows by swapping orientations.
[Lean proof for the two constructible intersections, their orientation, and reversal](lean/RelationalCrypto/Models/ChordSwing.lean)
$\blacksquare$

#### Amplified Swings and Alternating Rounds

To ensure that a single round can sweep across almost a full turn of the target
circle, define the **double-swing** purely by self-composition:

$$
\sigma_+^{\circ 2}(y; s) = \sigma_+\bigl(\sigma_+(y; s); \, s\bigr), \qquad \sigma_-^{\circ 2}(y; s) = \sigma_-\bigl(\sigma_-(y; s); \, s\bigr).
$$

By Lemma 2, $\sigma_-^{\circ 2}(\sigma_+^{\circ 2}(y; s); s) = y$ holds
identically.

Now define two complementary **alternating round laws** on $C_1 \times C_2$:

- **Type-I Round** (parameterized by anchor $k_a$ inside $C_1$):

  $$
  \Phi_{k_a}(x, y) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x k_a}\bigr)\Bigr).
  $$

- **Type-II Round** (parameterized by anchor $k_b$ inside $C_2$):

  $$
  \Psi_{k_b}(x, y) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{y k_b}\bigr), \; y\Bigr).
  $$

![Form III Type-I double-swing round on congruent circles C1 and C2](figures/form3_dual_circle_round.svg)

_Figure 9._ Form III Type-I round $\Phi_{k_a}(x, y)$: the driving point
$x \in C_1$ and strictly interior anchor $k_a$ determine chord
$s = \overline{x k_a}$, which advances $y \in C_2$ by two consecutive forward
swings to $y' = \sigma_+^{\circ 2}(y; \overline{x k_a})$ while holding $x$
fixed.

An **alternating chain** composes Type-I and Type-II round laws with distinct
interior anchors; for example, a four-round chain takes the form

$$
E_{k_a, k_b, k_c, k_d}(x, y) = \bigl(\Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\bigr)(x, y).
$$

**Theorem 3 (Exact Insider Decryption).** An authorized observer who knows the
ordered anchors of any finite alternating chain recovers $(x, y)$ uniquely from
the ciphertext $(x', y')$ using only compass swings, without ever inverting the
many-to-one anchor-distance function $x \mapsto \overline{x k}$.

_Proof._ In a Type-I round $\Phi_{k_a}(x, y) = (x_1, y_1)$, the driving
component is preserved: $x_1 = x$. Hence the receiver directly reconstructs the
exact chord segment $\overline{x_1 k_a} = \overline{x k_a}$ and applies
$\sigma_-^{\circ 2}(y_1; \overline{x_1 k_a}) = y$ by Lemma 2. Type-II rounds
invert identically by holding $y$ fixed. Reversing the sequence of round laws
recovers $(x, y)$ uniquely.
[Lean proof for finite chains](lean/RelationalCrypto/Models/CircleCipher.lean)
$\blacksquare$

![Four-round alternating Dual-Circle Chord-Swing chain architecture](figures/form3_alternating_feistel.svg)

_Figure 10._ Four-round alternating Form III chain
$E_{k_a, k_b, k_c, k_d} = \Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$
on $C_1 \times C_2$. Because each round fixes its driving coordinate, authorized
decryption (Theorem 3) reconstructs each chord in reverse order without
inverting $x \mapsto \overline{xk}$.

#### Comparison with Theorem 1 on a Common Covering Plane

Because Theorem 1 classifies maps on a Euclidean plane $\Pi$ or line $L$ whereas
Form III acts on the torus $C_1 \times C_2$, comparing them on a **common
Euclidean space** uses the external real embedding of
[Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
to lift Form III to the universal covering plane
$\widetilde{\Pi} \cong \mathbb{R}^2$ of the real torus completing
$C_1 \times C_2$ (identifying each factor circle with a line modulo one
circumference).

1. **Lifted Elementary Rounds Exit All Four Collapsible Classes:** On the
   covering plane $\widetilde{\Pi}$, a Type-I round $\Phi_{k_a}$ lifts to
   $(u, v) \mapsto (u, v + f_{k_a}(u))$, where the double-swing angular shift
   $f_{k_a}$ is periodic (with period one circumference of $C_1$) and strictly
   nonconstant whenever $k_a \neq o_1$. Because every periodic affine real
   function is constant, the lifted map $\widetilde{\Phi}_{k_a}$ is never affine
   (and hence never a similitude or an isometry). Moreover, letting $D_{k_a}$ be
   the diameter of $C_1$ through $o_1$ and $k_a$, points $x, \tilde{x} \in C_1$
   symmetric across $D_{k_a}$ satisfy $x k_a \equiv \tilde{x} k_a$, so $f_{k_a}$
   is folded two-to-one around the hidden axis $D_{k_a}$ and is never strictly
   monotonic on a full period. (Note on analytic coordinates:
   circle-intersection coordinates are algebraic in Cartesian coordinates on
   $\Pi$, while the lifted angular shift $f_{k_a}(u)$ on the covering plane is
   transcendental, involving inverse trigonometric functions of the chord
   length.)

2. **Multi-Round Lifts and Non-Cancellation:** Because non-affinity of
   individual factors does not automatically imply non-affinity of an arbitrary
   composition (for instance, composing a round with its own inverse collapses
   to the identity), multi-round lifts must be checked directly. Working in the
   external real completion $\mathbb{R}^2$, every round commutes with adding a
   full turn in either input coordinate. Every finite chain inherits these two
   identities. If its lift were affine, its linear part would therefore fix two
   independent period vectors and would be the identity. The lift would have to
   be a translation, inducing a constant rotation of each circle. For one, two,
   and three rounds with off-center anchors, constant rotation is ruled out
   immediately (the lifted coordinates depend periodically and nonconstantly on
   the transverse variable). The same holds unconditionally for **four rounds**
   $E_4 = \Psi_{k_d} \circ \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$ with
   off-center anchors: writing $f, g, h$ for the angular shift functions of the
   first three rounds, the fourth round leaves the second coordinate fixed, so
   at any fixed $u$ the net change in the second coordinate is
   $v' - v = f(u) + h\bigl(u + g(v + f(u))\bigr)$. As $v$ varies, the continuous
   nonconstant function $g$ sweeps over a nondegenerate interval of positive
   length, and an off-center anchor shift $h$ is strictly monotonic away from
   its two extrema and hence constant on no interval of positive length; thus
   $v' - v$ varies with $v$, ruling out a constant rotation and therefore ruling
   out _any_ affine lift at depth four. (For five or more rounds, ruling out
   accidental affine degeneration requires excluding full cancellation along the
   chain.)
   [Lean proof for one through four rounds](lean/RelationalCrypto/Models/LiftNonaffinity.lean)

3. **Cyclic Wrapping Without Boundary Stalls:** Unlike unbounded planar shifts,
   the double-swing wraps seamlessly around $C_2$ without boundary collisions.
   When $k_a$ lies near the periphery of $C_1$, the chord $\overline{x k_a}$
   ranges from nearly zero (for $x$ nearest $k_a$) to nearly the full diameter
   of $C_2$ (for $x$ farthest from $k_a$), so a single swing ranges up to nearly
   a half-turn and a double-swing up to nearly a full turn around $C_2$. Note
   that crossing any chosen angular coordinate cut changes only the displayed
   chart value abruptly while the underlying points on $C_2$ remain continuously
   adjacent—indeed, Proposition 3 (Section 6.1) proves that every single round
   and its inverse remain uniformly Lipschitz across the entire circle.

#### Short-Chain Structural Behavior and the Three-Round Invariant

Examining Form III at depths one, two, and three highlights the sharp
distinction between recovering a relation among hidden targets (**Task A**) and
falsifying membership in a cipher family via an interactive transcript identity
(**Task B**), paralleling the round thresholds of Luby and Rackoff (1988) for
discrete Feistel networks:

- _One round ($\Phi_{k_a}$):_ Not only is the first coordinate left fixed, but
  for any two plaintexts $(x, y_1)$ and $(x, y_2)$ sharing the same first point
  $x$, both $y_1$ and $y_2$ undergo the exact same rigid rotation on $C_2$,
  preserving the shared-coordinate distance $y_1' y_2' \equiv y_1 y_2$.

- _Two rounds ($\Psi_{k_b} \circ \Phi_{k_a}$):_ Does not repair this
  leak—$\Psi_{k_b}$ feeds the rotated $y$-difference into $x$ but leaves the
  second component untouched, so plaintexts $(x, y_1)$ and $(x, y_2)$ sharing
  $x$ still yield $y_1' y_2' \equiv y_1 y_2$. In **Task B** (chosen-query
  access), $\mathcal{O}_E$ directly chooses two inputs sharing $x$ to obtain a
  two-query structural invariant (Definition 2); in **Task A** (hidden targets),
  this identity certifies $y_1 y_2 \equiv y_1' y_2'$ whenever the shared-$x$
  premise is known or enforced by the admissible input set $\mathcal{I}$.

- _Three rounds ($\Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}$):_ Eliminates
  the shared-coordinate distance identity on forward outputs, yet still obeys an
  exact, falsifiable chosen-inverse structural identity in **Task B**
  (Proposition 2 below). There is also a one-forward-call test. Only the middle
  round moves the first component. Its opening lies strictly between zero and a
  diameter, so its positive double swing turns by strictly less than one
  revolution and by more than zero. Every first component moves. The identity
  bijection fails this test on any input. Proposition 2 gives a further identity
  relating several forward and inverse replies.
  [Lean proof of the moving first component](lean/RelationalCrypto/Models/ThreeRounds.lean)

**Known pairs at one and two rounds.** A positive double swing from $y$ to $y'$
determines its compass opening. The intermediate point is equidistant from $y$
and $y'$, so it lies where their perpendicular bisector meets the target circle.
The two intersections are antipodal. Exactly one lies in the forward open
semicircle from $y$, since a single admissible swing turns strictly between zero
and a half-turn. Its chord from $y$ gives the opening, including when $y'$ is
antipodal to $y$. A positive double swing never returns to $y$, so the bisector
is always defined.

In one round, three known pairs with noncollinear first components $x_i$
therefore give the distances of the private anchor from three known centers.
Intersecting the first two distance circles and testing the third recovers the
anchor. In two rounds the visible change from $y_i$ to $y'_i$ is still the
entire first swing pair. The change from $x_i$ to $x'_i$ is driven by $y'_i$. If
the $x_i$ form a triangle and the $y'_i$ also form a triangle, the same
construction determines both anchors. For any fixed anchors, such pairs exist:
choose a triangle of first inputs and a triangle of desired second outputs, then
undo the first round to get the second inputs. The recovery itself uses only the
known pairs supplied.
[Opening and anchor uniqueness](lean/RelationalCrypto/Models/ShortChainObservations.lean)
·
[Constructing a position from three distances](lean/RelationalCrypto/Models/Communication.lean)

To state the three-round identity purely synthetically, recall that for any two
points $p, q$ on a circle $C = S(o; r)$, there is a unique
orientation-preserving **circle rotation** $\tau_{p \to q} : C \to C$ carrying
$p$ to $q$: when $p \neq q$, it is constructed with compass and straightedge as
reflection across the diameter $L(o, p)$ followed by reflection across the
perpendicular bisector $H(p, q)$ (which passes through $o$); when $p = q$,
$\tau_{p \to p}$ is the identity. Every chord-swing
$\sigma_+^{\circ 2}(\cdot; s)$ is a circle rotation determined solely by $s$,
and any two rotations of $C$ commute.

**Proposition 2 (Three-Round Chosen-Inverse Structural Invariant).** Let
$\mathcal{F}_3 = \{E_3 = \Phi_{k_c} \circ \Psi_{k_b} \circ \Phi_{k_a}\}$ be the
family of three-round Dual-Circle Chord-Swing chains. There exists a
chosen-query structural invariant (Definition 2) for $\mathcal{F}_3$ using at
most three forward queries (two generically) and one inverse query: its output
identity holds identically for every chain $E_3 \in \mathcal{F}_3$, and there
exists a bijection on the constructible torus $C_1 \times C_2$ whose transcript
violates it. These bounds count calls. The total number of difference
inspections needed to carry them out remains open.
[Lean proof of the query bounds and completed test](lean/RelationalCrypto/Models/ThreeRounds.lean)

_Proof._ Given black-box forward and inverse access to an arbitrary bijection
$E$ on $C_1 \times C_2$, fix $x \in C_1$ and three distinct constructible points
$y_1, y_2^{(a)}, y_2^{(b)} \in C_2$. Query $(u_1, v_1) = E(x, y_1)$ and then
$E(x, y_2^{(a)})$; if its first output coordinate equals $u_1$, also query
$E(x, y_2^{(b)})$. If _neither_ candidate yields a first output coordinate
distinct from $u_1$, immediately halt and declare the membership predicate
violated (falsifying $E \in \mathcal{F}_3$). Whenever
$E = E_3 \in \mathcal{F}_3$, this preliminary test always succeeds: since the
double-swing rotation angle is injective in the chord and
$a \mapsto \overline{a k_b}$ is two-to-one on $C_2$, at most one choice of
$y_2 \neq y_1$ can produce $u_1 = u_2$, so at least one of
$y_2^{(a)}, y_2^{(b)}$ yields $(u_2, v_2) = E_3(x, y_2)$ with $u_1 \neq u_2$.
Denote by $R_1(x)$, $R_2(a)$, and $R_3(u)$ the circle rotations induced by
$\Phi_{k_a}$, $\Psi_{k_b}$, and $\Phi_{k_c}$, respectively, and let
$a_1 = R_1(x)(y_1)$ and $a_2 = R_1(x)(y_2)$ be the intermediate $C_2$-points
after Round 1. Because rotations on $C_2$ commute,

$$
\tau_{y_2 \to y_1}(a_2) = \tau_{y_2 \to y_1}\bigl(R_1(x)(y_2)\bigr) = R_1(x)\bigl(\tau_{y_2 \to y_1}(y_2)\bigr) = R_1(x)(y_1) = a_1.
$$

Now construct $v_3 = \tau_{y_2 \to y_1}(v_2) \in C_2$ (since $y_1 \neq y_2$ and
$u_2 \neq u_1$, the point $(u_2, v_3)$ is distinct from both $(u_1, v_1)$ and
$(u_2, v_2)$) and query the inverse $(x_3, y_3) = E_3^{-1}(u_2, v_3)$:

1. Inverting Round 3 ($\Phi_{k_c}^{-1}$) applies $R_3(u_2)^{-1}$ to $v_3$. By
   commutativity of rotations on $C_2$, the recovered intermediate $C_2$-point
   is

   $$
   a_3 = R_3(u_2)^{-1}\bigl(\tau_{y_2 \to y_1}(v_2)\bigr) = \tau_{y_2 \to y_1}\bigl(R_3(u_2)^{-1}(v_2)\bigr) = \tau_{y_2 \to y_1}(a_2) = a_1.
   $$

2. Inverting Round 2 ($\Psi_{k_b}^{-1}$) therefore applies $R_2(a_1)^{-1}$ to
   $u_2$, producing $x_3 = R_2(a_1)^{-1}(u_2)$, which Round 1's inverse leaves
   untouched.

3. Because $u_1 = R_2(a_1)(x)$, we have $R_2(a_1) = \tau_{x \to u_1}$, hence
   $x_3 = \tau_{u_1 \to x}(u_2) = \tau_{u_1 \to u_2}(x)$.

Consequently, the Axiom 4 chord congruence $x x_3 \equiv u_1 u_2$ (together with
matching orientation on $C_1$) holds identically on the query–response
transcript for every $E_3 \in \mathcal{F}_3$, establishing condition (1) of
Definition 2.

To verify condition (2), fix any $E_3 \in \mathcal{F}_3$ and let
$Q \subset C_1 \times C_2$ be the finite set of forward queries (at most three
points) issued when running the procedure on $E_3$, with inverse query
$(u_2, v_3)$ and inverse output $(x_3, y_3) = E_3^{-1}(u_2, v_3)$. Every point
in $Q$ either maps to a ciphertext with first coordinate $u_1 \neq u_2$ (namely
$(x, y_1)$ and any discarded candidate $(x, y_2')$) or maps to $(u_2, v_2)$ with
$v_2 \neq v_3$ (since $y_1 \neq y_2$). Hence $(u_2, v_3) \notin E_3(Q)$, and by
bijectivity $(x_3, y_3) \notin Q$. Because repeated arc bisection yields
arbitrarily many distinct constructible points on $C_1$ while
$S(x; \overline{u_1 u_2}) \cap C_1$ contains at most two, $\mathcal{O}$ can
posit a point
$(x_4, y_4) \in (C_1 \times C_2) \setminus (Q \cup \{(x_3, y_3)\})$ satisfying
$x x_4 \not\equiv u_1 u_2$. Let $\pi : C_1 \times C_2 \to C_1 \times C_2$ be the
transposition swapping $(x_3, y_3)$ and $(x_4, y_4)$ while fixing all other
points, and define the bijection $\tilde{E} = E_3 \circ \pi$. Since $\pi$ fixes
every point of $Q$, $\tilde{E}$ agrees with $E_3$ on all forward queries,
causing the procedure to issue the same inverse query $(u_2, v_3)$ and receive
$\tilde{E}^{-1}(u_2, v_3) = \pi(E_3^{-1}(u_2, v_3)) = (x_4, y_4)$. Because
$x x_4 \not\equiv u_1 u_2$, the transcript of $\tilde{E}$ violates the identity,
so any observed violation conclusively rules out $\mathcal{F}_3$. The identity
bijection gives a second witness for Definition 2(2): it fails the preliminary
forward check. This is the witness used in Lean. $\blacksquare$

![Three-round chosen-inverse structural invariant in Form III](figures/form3_three_round_invariant.svg)

_Figure 11._ Three-round chosen-inverse structural invariant (Proposition 2):
forward queries $(x, y_1)$ and $(x, y_2)$ share the same Round-1 rotation on
$C_2$, so shifting $v_2$ by $\tau_{y_2 \to y_1}$ to $v_3$ and inverting
$(u_2, v_3)$ recovers $a_3 = a_1$ and forces the chord congruence
$x x_3 \equiv u_1 u_2$ on $C_1$.

_Interpreting Proposition 2 and open scope._ Proposition 2 gives $\mathcal{O}_E$
a test of the three-round family using at most four queries. Every family member
passes, and a violation certifies that the black box lies outside
$\mathcal F_3$. For this particular family, even the full sequence of forward
and inverse input–output pairs from any finite test on a member is compatible
with an outsider. To see why, match those finitely many pairs by successive
swaps, leaving every point outside a finite set fixed. Choose a first coordinate
$x$ outside the first coordinates of that set. The new bijection fixes $(x,y)$
for every $y$ on the second circle, so it fails the preliminary test at $x$ for
any three distinct choices of $y$. Every member passes that test. This
conclusion concerns the observed pairs. If the experiment also reports call
costs or intermediate creations, compatibility must include those observations.
[Lean proof for finite adaptive tests](lean/RelationalCrypto/Models/FamilyMembership.lean)
Conversely, escaping Theorem 1 on the covering plane and moving past one, two,
and three rounds does _not_ prove a bounded-work lower bound under Definition
1(2) for four or more rounds. Determining the fewest inspections an adversarial
procedure could require—and proving whether any finite round count resists
higher-order geometric differential or algebraic-representation attacks—remains
open (Section 7).

### 5.4 Form IV: Difference-Controlled Modulation (Complete Three-Circle Reversible Cipher)

In Form III, the anchor parameters specifying each round remain static across
encryptions. Working in the **constructible Euclidean plane** $\Pi$—relying
specifically on flat parallelism for rigid circle transport $\iota_{i \to j}$
between distinct congruent circles and Euclidean half-turn symmetry for
modulated-anchor interiority (Lemma 3)—we now construct a complete, purely
compass-and-straightedge reversible primitive in which one circle component
dynamically **modulates** the interior anchor governing the round law acting on
the remaining two circles, allowing a fresh public nonce to enter directly into
the active round anchor rather than acting as an external post-encryption shift.

#### Setup and Synthetic Circle Transport

Let $C_1 = S(o_1; r_1)$, $C_2 = S(o_2; r_2)$, and $C_3 = S(o_3; r_3)$ be three
congruent public reference circles in $\Pi$ with congruent radii, each equipped
with a public cyclic orientation. For any distinct $i, j \in \{1, 2, 3\}$,
define the public rigid translation $\iota_{i \to j} : C_i \to C_j$
synthetically by parallelogram displacement: for $p \in C_i$,
$\iota_{i \to j}(p)$ is the unique point $q$ such that
$\mu(o_i, q) = \mu(p, o_j)$ (reflection of $o_i$ across $\mu(p, o_j)$). Since
$o_j q \equiv o_i p \equiv o_i r_i$, $\iota_{i \to j}$ maps $C_i$ bijectively
onto $C_j$.

- **State Space:** The constructible three-circle torus
  $C_1 \times C_2 \times C_3$, with state $(x, y, z)$.

- **Active Round Chain:** A fixed finite cyclic sequence of modulated round laws
  parameterized by strictly interior anchors $k_a$ inside the open disk of
  $C_1$, $k_b$ inside the open disk of $C_2$, $k_c$ inside the open disk of
  $C_3$, and so on.

Given a strictly interior anchor $k_a$ inside $C_1$ and a modulating point
$z \in C_3$, define the **modulated interior anchor** inside $C_1$ as the
midpoint

$$
k_a^*(z) = \mu\bigl(k_a, \, \iota_{3 \to 1}(z)\bigr).
$$

Define $k_b^*(x) = \mu(k_b, \iota_{1 \to 2}(x))$ inside $C_2$ and
$k_c^*(y) = \mu(k_c, \iota_{2 \to 3}(y))$ inside $C_3$ identically.

**Lemma 3 (Strict Interiority and Injective Dependence of Modulated Anchors).**
For every strictly interior point $k_a$ in the open disk of $C_1$ and every
$z \in C_3$:

1. The modulated anchor $k_a^*(z)$ lies strictly inside the open disk bounded by
   $C_1$ and is strictly distinct from the center $o_1$.

2. Distinct modulating points $z_1 \neq z_2 \in C_3$ yield distinct modulated
   anchors $k_a^*(z_1) \neq k_a^*(z_2)$ (and for fixed $z$, distinct private
   parameters $k_a \neq k_a'$ likewise yield distinct modulated anchors).

3. For every $x \in C_1$, the chord segment $\overline{x \, k_a^*(z)}$ is
   strictly positive and strictly shorter than the diameter of $C_2$.

_Proof._ Let $w = \iota_{3 \to 1}(z) \in C_1$, so $o_1 w \equiv o_1 r_1$ while
$(o_1, k_a) \prec (o_1, r_1)$. (1) Reflect $o_1$ across $k_a^*(z) = \mu(k_a, w)$
to obtain $o_1'$, so that $k_a^*(z) = \mu(o_1, o_1')$. Half-turn symmetry about
$k_a^*(z)$ exchanges $o_1 \leftrightarrow o_1'$ and $k_a \leftrightarrow w$,
giving $k_a o_1' \equiv w o_1 \equiv o_1 r_1$. By the Euclidean triangle
inequality on $\triangle o_1 k_a o_1'$ (or segment addition if collinear),
$\overline{o_1 o_1'}$ is at most the concatenation of $\overline{o_1 k_a}$
(strictly shorter than a radius) and $\overline{k_a o_1'}$ (congruent to a
radius), hence strictly shorter than a diameter $\overline{r_1 \bar{r}_1}$.
Since $k_a^*(z) = \mu(o_1, o_1')$ and $o_1 = \mu(r_1, \bar{r}_1)$, midpoint
bisection preserves strict order, yielding $(o_1, k_a^*(z)) \prec (o_1, r_1)$—so
$k_a^*(z)$ lies strictly inside the open disk of $C_1$. Moreover, if
$k_a^*(z) = o_1$, then $o_1 = \mu(k_a, w)$ would force
$o_1 k_a \equiv o_1 w \equiv o_1 r_1$, contradicting
$(o_1, k_a) \prec (o_1, r_1)$. Thus $k_a^*(z) \neq o_1$. (2) Both the
translation $\iota_{3 \to 1}$ and the midpoint map $w \mapsto \mu(k_a, w)$
(whose inverse reflects $k_a$ across the midpoint) are injective, as is
$k_a \mapsto \mu(k_a, w)$ for fixed $w$. (3) Follows directly from (1) and
Lemma 1. $\blacksquare$

![Form IV modulated interior anchor via circle transport and midpoint](figures/form4_modulated_anchor.svg)

_Figure 12._ Form IV modulated anchor construction (Lemma 3): rigid
parallelogram transport $\iota_{3 \to 1}$ maps $z \in C_3$ to $w \in C_1$, and
midpoint bisection yields $k_a^*(z) = \mu(k_a, w)$ strictly inside the open disk
of $C_1$ and distinct from $o_1$, determining the modulated driving chord
$\overline{x\, k_a^*(z)}$.

_(Geometric note: while Lemma 3(2) proves that distinct nonces always produce
distinct interior anchors $k_a^*(z_1) \neq k_a^*(z_2)$, they do not always
change the line $L(o_1, k_a^*(z))$ defining the fold axis—if
$\iota_{3 \to 1}(z_1)$ and $\iota_{3 \to 1}(z_2)$ are opposite endpoints of the
diameter through $o_1$ and $k_a$, both distinct anchors lie along that same
diameter.)_

#### Explicit Forward and Inverse Round Laws

Define the three cyclic **Adaptive Modulated Round Laws** on
$C_1 \times C_2 \times C_3$:

- **Type-A Round** (modulating $k_a$ by $z$ to drive $y$ from $x$):

  $$
  \Theta^{(1)}_{k_a}(x, y, z) = \Bigl(x, \; \sigma_+^{\circ 2}\bigl(y; \, \overline{x \, k_a^*(z)}\bigr), \; z\Bigr),
  $$

  with inverse
  $\bigl(\Theta^{(1)}_{k_a}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(x_1, \; \sigma_-^{\circ 2}\bigl(y_1; \, \overline{x_1 \, k_a^*(z_1)}\bigr), \; z_1\Bigr)$.

- **Type-B Round** (modulating $k_b$ by $x$ to drive $z$ from $y$):

  $$
  \Theta^{(2)}_{k_b}(x, y, z) = \Bigl(x, \; y, \; \sigma_+^{\circ 2}\bigl(z; \, \overline{y \, k_b^*(x)}\bigr)\Bigr),
  $$

  with inverse
  $\bigl(\Theta^{(2)}_{k_b}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(x_1, \; y_1, \; \sigma_-^{\circ 2}\bigl(z_1; \, \overline{y_1 \, k_b^*(x_1)}\bigr)\Bigr)$.

- **Type-C Round** (modulating $k_c$ by $y$ to drive $x$ from $z$):

  $$
  \Theta^{(3)}_{k_c}(x, y, z) = \Bigl(\sigma_+^{\circ 2}\bigl(x; \, \overline{z \, k_c^*(y)}\bigr), \; y, \; z\Bigr),
  $$

  with inverse
  $\bigl(\Theta^{(3)}_{k_c}\bigr)^{-1}(x_1, y_1, z_1) = \Bigl(\sigma_-^{\circ 2}\bigl(x_1; \, \overline{z_1 \, k_c^*(y_1)}\bigr), \; y_1, \; z_1\Bigr)$.

An adaptive modulated chain $E_{\text{mod}}$ composes cyclic blocks of Type-A,
Type-B, and Type-C rounds (e.g.,
$\Theta^{(3)}_{k_f} \circ \Theta^{(2)}_{k_e} \circ \Theta^{(1)}_{k_d} \circ \Theta^{(3)}_{k_c} \circ \Theta^{(2)}_{k_b} \circ \Theta^{(1)}_{k_a}$).

![Form IV three-circle cyclic round architecture](figures/form4_cyclic_rounds.svg)

_Figure 13._ One three-round cyclic block
$\Theta^{(3)}_{k_c} \circ \Theta^{(2)}_{k_b} \circ \Theta^{(1)}_{k_a}$ of Form
IV on $C_1 \times C_2 \times C_3$. In each round, one circle modulates the
private anchor of the driving circle (dashed red), which determines the
double-swing applied to the third circle (solid blue) while both modulating and
driving coordinates stay fixed; in nonce mode, public nonce $n \in C_3$ enters
Round 1 directly via $k_a^*(n)$.

**Theorem 4 (Exact Insider Decryption and Anchor-Modulated Nonce Mode).**

1. _Exact reversibility:_ Every adaptive modulated chain $E_{\text{mod}}$ is a
   bijection on $C_1 \times C_2 \times C_3$. Knowing the active round anchors,
   an authorized observer recovers $(x, y, z)$ uniquely from
   $(x', y', z') = E_{\text{mod}}(x, y, z)$ by applying the inverse round laws
   $\bigl(\Theta^{(i)}_{k}\bigr)^{-1}$ in reverse order using only
   compass-and-straightedge constructions.

2. _Anchor-modulated public-nonce mode:_ To encrypt a plaintext
   $(x, y) \in C_1 \times C_2$ using a fresh public geometric nonce $n \in C_3$,
   the sender initializes $(x_0, y_0, z_0) = (x, y, n)$ and transmits
   $(x', y', z') = E_{\text{mod}}(x, y, n)$ (treating $n$ as known to
   $\mathcal{O}_E$). The receiver inverts $E_{\text{mod}}$ on $(x', y', z')$ to
   recover $(x, y)$ identically and verify $z_0 = n$. A Type-B round moves the
   third point, so the receiver needs its terminal position $z'$ to reverse the
   chain. Comparing the recovered starting position with $n$ checks consistency
   with that nonce. A matching position supplies no proof of who sent the
   message. Distinct nonces $n_1 \neq n_2$ yield distinct first-round interior
   anchors $k_a^*(n_1) \neq k_a^*(n_2)$ computed jointly from the private
   parameter $k_a$ and the public nonce (before subsequent Type-B and Type-C
   rounds update $z$ and $x$), and by injectivity of $E_{\text{mod}}$ yield
   distinct ciphertext triples
   $E_{\text{mod}}(x, y, n_1) \neq E_{\text{mod}}(x, y, n_2)$ for any fixed
   plaintext $(x, y)$.

_Proof._ (1) By Lemma 3, every modulated chord in every round is strictly
positive and strictly shorter than the circle diameter. In
$\Theta^{(1)}_{k_a}(x, y, z) = (x_1, y_1, z_1)$, both $x_1 = x$ and $z_1 = z$
are preserved, allowing the receiver to reconstruct $k_a^*(z_1) = k_a^*(z)$ and
$\overline{x_1 k_a^*(z_1)}$ directly and invert $\sigma_+^{\circ 2}$ via
Lemma 2. Type-B and Type-C rounds invert identically by holding $(x, y)$ and
$(y, z)$ fixed, respectively. Composing bijections yields a bijection inverted
by reversing the round sequence. (2) Distinctness of first-round anchors follows
directly from Lemma 3(2), and distinctness of ciphertext triples follows
immediately from injectivity of $E_{\text{mod}}$ on $C_1 \times C_2 \times C_3$.
[Lean proofs of modulated-anchor dependence and decryption](lean/RelationalCrypto/Models/CircleCipher.lean)
$\blacksquare$

**What three known pairs reveal about one block.** If evaluation stops after A
or after A–B, the first plaintext coordinate $x$ is still visible unchanged. A
complete block moves each coordinate once. For one A–B–C block, a known input
$(x,y,n)$ and output $(x',y',z')$ expose all three transitions. Round A alone
moves $y$ to $y'$, round B alone moves $n$ to $z'$, and round C alone moves $x$
to $x'$. Each gives an opening by the perpendicular-bisector construction in
Section 5.3.

For each transition, write $u$ for its driver and $w$ for its modulator
transported to the driver's circle. Reflect $w$ across $u$ to obtain $v$. The
distance from $v$ to the unknown private anchor $k$ is twice the observed
opening: the segment from $u$ to the midpoint of $w,k$ joins the midpoints of
two sides of the triangle with vertices $w,v,k$. The identity also holds for
collinear vertices. The observer can construct these references directly from
the known pair:

| Round | Driver $u$ | Transported modulator $w$ | Observed transition |
| ----- | ---------- | ------------------------- | ------------------- |
| A     | $x$        | $\iota_{3\to1}(n)$        | $y\to y'$           |
| B     | $y'$       | $\iota_{1\to2}(x)$        | $n\to z'$           |
| C     | $z'$       | $\iota_{2\to3}(y')$       | $x\to x'$           |

Given three known pairs, construct the three references for each row. **If each
row's references form a triangle, all three private anchors are uniquely
recoverable.** For each row, those references and the three doubled openings are
exactly the distances needed to locate that anchor. Thus the condition can be
checked from the observations themselves.

For every admissible key these three tests can succeed together with distinct
public nonces. Fix $x$ and $z'$. Choose three $y'$ on the second circle at
different distances from its modulated anchor for $x$. This is possible because
that anchor is off-center and each distance occurs at most twice. Undo B to get
the three nonces, then undo A to get the initial $y$'s. The nonces are distinct:
from the same nonce to the same $z'$ there could be only one opening. Within
each row the three references are translates of a reflection or a dilation of
three distinct points on a circle, hence form a triangle. This existence proof
uses the fixed key to exhibit inputs. An observer receiving arbitrary known
pairs must still check the triangles.
[Lean proofs of uniqueness and attainable known pairs](lean/RelationalCrypto/Models/ShortChainObservations.lean)

**Inspection work of a complete chain.** An evaluator can retain its drawing
throughout encryption or decryption. The second swing starts at the first
swing's returned creation, and later rounds can reuse earlier creations. In Form
IV the evaluator constructs the translated point from the local records of the
two centers and the nonce component. It then places the midpoint between that
point and the anchor. Each placement reuses the point if already held. These
record operations introduce at most two creations and ask no question about a
pair of held differences. The evaluator still performs and counts every equality
and strict comparison in its swing scans.
[Observer implementation](lean/RelationalCrypto/Observer/CompassProgram.lean) ·
[Lean proof for both signs and every finite round sequence](lean/RelationalCrypto/Models/CompassChains.lean)

Suppose the evaluator starts with $N$ local creations, including the input and
the key, and executes $m$ rounds. Each round adds at most eighteen creations,
allowing eight per swing and two for the optional modulation. Each of the $2m$
swings makes at most four scans, with at most two inspections per creation per
scan, and one final selection. The entire chain therefore uses **at most
$2m[8(N+18m)+1]$ difference inspections**. This upper bound applies to the
specified evaluator for either form. Establishing a lower bound on an outsider's
work requires quantifying over the outsider's permitted procedures.
[Lean proof of the chain bound](lean/RelationalCrypto/Models/CompassChains.lean)

A protocol that reports its completed inspection count can also make that count
public in advance. Starting from the three seed creations, a presentation with
$k$ position roles gives $N\le 3+k$. The authorized evaluator can use its
private key records for the anchor roles. Only the number of roles and the round
depth need to be public to specify the allowance. The evaluator reserves the
corresponding upper bound and, after computing its output, asks whether the
public origin's self-difference equals itself for each unused place. Every added
question costs one inspection. With $k$ and $m$ fixed, the completed count is
exactly $2m[8(3+k+18m)+1]$ for every admissible input and key. The evaluator can
implement the allowance by copying finite lists of public marks. If the caller
can also see intermediate creations, the separate transcript conditions of
Section 4.3 still apply.
[Lean proof of the padded execution from presented inputs](lean/RelationalCrypto/Models/CompassAllowance.lean)

_Open security status of Form IV and explicit Definition 1 instantiation._
Injectivity alone guarantees distinct outputs for distinct nonces (even the
trivial map $(m, n) \mapsto (m, n)$ has that property), so Theorem 4 establishes
exact synthetic reversibility together with joint private-parameter/public-nonce
anchor dependence in Round 1. To state **cross-message unlinkability** precisely
under Definition 1—without making equality vacuous as it would be on the
distinct-message domain of Principle 1—fix a pair of distinct public nonces
$n_1 \neq n_2 \in C_3$ in $P_{\text{pub}}$ and instantiate
$(\mathcal{F}_{\text{IV}}, \mathcal{I}_{\text{eq}}, P_{\text{eq}})$ as follows:
$\mathcal{F}_{\text{IV}}$ is the family of fixed-depth adaptive modulated chains
$E_{\text{mod}}$ mapping a plaintext pair $(m_1, m_2) \in (C_1 \times C_2)^2$ to
the ciphertext pair
$\vec{c} = \bigl(E_{\text{mod}}(m_1, n_1),\, E_{\text{mod}}(m_2, n_2)\bigr)$;
$\mathcal{I}_{\text{eq}} \subseteq (C_1 \times C_2)^2$ is an admissible domain
containing **both** equal pairs ($m_1 = m_2$) and unequal pairs
($m_1 \neq m_2$); and the target predicate is Axiom 3 plaintext equality,
$P_{\text{eq}}(m_1, m_2) \equiv (m_1 = m_2)$. Under interactive chosen-query and
chosen-inverse access, we specify the oracle interface and freshness rule
explicitly: forward queries submit a full plaintext–nonce pair
$(m, n) \in (C_1 \times C_2) \times C_3$ and return $E_{\text{mod}}(m, n)$, with
**pair-level forward freshness** disqualifying any run that queries either
target pair $(m_1, n_1)$ or $(m_2, n_2)$ (while permitting queries under
non-target nonces $n \notin \{n_1, n_2\}$); inverse queries forbid the target
ciphertexts $c_1, c_2$ and follow either the **full-bijection inverse
interface** (taking any triple $(x', y', z') \in C_1 \times C_2 \times C_3$ and
returning $E_{\text{mod}}^{-1}(x', y', z') = (x, y, z)$) or the **nonce-checked
decryption interface** (taking $(n, (x', y', z'))$, returning $(x, y)$ if the
decrypted third coordinate equals $n$, and recording an explicit nonce-mismatch
symbol in the transcript otherwise).

**Corollary to Theorem 4 (Close public nonces can certify unequal messages).**
Fix the public circles and any finite Form IV round schedule. On the full
message-pair domain, for each constructible first nonce $n$ all sufficiently
close distinct constructible second nonces $n'$ admit a ciphertext-only
transcript whose plaintexts must differ.

_Proof._ Work in the external plane used to verify the compass constructions.
Allow each key point to range over the closed disk while studying continuity.
The transported midpoint depends continuously on its endpoints. The double swing
extends continuously to openings of zero and a diameter: at zero it makes no
turn, and at a diameter the two half-turns make a full revolution. The formulas
therefore extend the finite chain continuously in the key, message and nonce.
The product of the closed parameter disks and input circles is compact, giving
uniform continuity over all admissible keys. The encryptions used below have
interior constructible anchors.

Choose one publicly describable member of the family as a witness, and two
distinct constructible messages $a,b$. At the same nonce $n$ their outputs have
a positive maximum component chord by injectivity. Choose a positive rational
length $s$ in frame units shorter than half this separation. For all
sufficiently close $n'$, the two outputs from $a$ at $n$ and $b$ at $n'$ remain
farther apart than $s$. By uniform continuity we can choose the same nonce
neighborhood small enough that **every** admissible key sends **every** repeated
message at $n,n'$ to outputs less than $s$ apart. There are distinct
constructible nonces in every such neighborhood: a rationally specified rotation
of the first nonce can move it by an arbitrarily small positive chord.
Consequently the observed far-apart outputs exclude all equal-message
explanations. $\blacksquare$
[Lean proof for the three modulated rounds](lean/RelationalCrypto/Models/NonceSeparation.lean)
·
[Constructible nearby circle points](lean/RelationalCrypto/Models/CircleTests.lean)

Regime 1 requires both verdicts at every attainable transcript. The example
therefore rules it out on the full domain, and on any restricted domain
containing the witness and admitting both verdicts. The existence proof does not
give an inspection budget for finding the nonce neighborhood. Unlinkability at
other specified nonce spacings, the possible public separation of the nonce, and
worst-case decision costs remain distinct questions.

## 6. Precision Sensitivity and Constructive Discretization

Up to this point, we have assumed that the authorized observer $\mathcal{O}_B$
can execute geometric constructions with exact precision on arbitrarily
differentiated points. In any physically realizable or noise-bearing relational
universe, however, geometric reversible chains confront observational
perturbations. We prove a sharp uniform fixed-depth regularity bound for Form
III (extending to joint state and anchor perturbations) alongside local
principal reciprocal stretch for area-preserving shears, prove that even inside
any prescribed margin from the circle boundary a single infinite sequence of
interior anchors can drive antipodal plaintexts arbitrarily close, and then
prove a conditional arbitrary-depth reliability theorem for a constructive
discrete-permutation regime inside the seven axioms.

### 6.1 Uniform Fixed-Depth Regularity, Local Principal Stretch, and the Finite-Scale Criterion

The regularity, reciprocal-stretch, and antipodal-collapse analyses in this
section operate in the **constructible Euclidean plane** $\Pi$ and its external
real $\mathbb{R}^2$ embedding from an **Archimedean Euclidean plane**
([Kanat-Alexander, 2026a, Section 4.2](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)),
recalling that $C_1, C_2$ and their open disks represent potential compass loci
(with Theorem 5 further equipping the real completion of $C_1 \times C_2$ with
its flat product tangent metric and Euclidean product area form). A remarkable
geometric property of the double-swing operator is that its sensitivity stays
uniformly bounded across **all** strictly interior anchors—even as an anchor
approaches the circle boundary—supplying the family-wide inverse-continuity
bound invoked in Section 4.3 without imposing a radial safety margin away from
the boundary.

**Proposition 3 (Sharp Uniform Fixed-Depth Lipschitz Bound for Form III).** Let
$C_1, C_2$ be congruent circles of common radius $R$ in the external real
embedding of $\Pi$, equipped with the maximum component chord metric
$d_{\text{chord}}$ (representing the product dissimilarity of
[Kanat-Alexander, 2026a, Section 3.1](../../space/archived/relational_foundations_of_space.md#31-dissimilarity-balls-spheres-and-product-dissimilarity))
and the maximum intrinsic angular distance $d_{\angle}$ (shortest arc angle in
$[0, \pi]$ on each circle). Define the sequence of bounds $(L_m)_{m \ge 0}$ by

$$
L_0 = 1, \qquad L_1 = 3, \qquad L_m = 2 L_{m-1} + L_{m-2} = \frac{(1 + \sqrt{2})^{m+1} + (1 - \sqrt{2})^{m+1}}{2} \quad (m \ge 2),
$$

giving $1, 3, 7, 17, 41, \dots$ and asymptotic growth
$\frac{1 + \sqrt{2}}{2}(1 + \sqrt{2})^m$. Then for **every** depth $m \ge 0$,
every choice of strictly interior anchors $(k_1, \dots, k_m)$, and the resulting
depth-$m$ alternating Form III chain $E$ on $C_1 \times C_2$:

1. Both $E$ and $E^{-1}$ are Lipschitz with constant at most $L_m$ in the
   maximum angular distance $d_{\angle}$.

2. Both $E$ and $E^{-1}$ are Lipschitz with the **same** constant at most $L_m$
   in the maximum chord metric $d_{\text{chord}}$ (independent of the radius $R$
   and of all interior anchor locations):

   $$
   d_{\text{chord}}(p, q) \le L_m\, d_{\text{chord}}\bigl(E(p), E(q)\bigr) \quad \text{and} \quad d_{\text{chord}}\bigl(E(p), E(q)\bigr) \le L_m\, d_{\text{chord}}(p, q)
   $$

   for all $p, q \in C_1 \times C_2$.

3. _Sharpness:_ For every depth $m \ge 1$, the constant $L_m$ is sharp over the
   depth-$m$ Form III family for both $E$ and $E^{-1}$ in both $d_{\angle}$ and
   $d_{\text{chord}}$: the supremum of $d(E(p), E(q)) / d(p, q)$ (and of
   $d(E^{-1}(p), E^{-1}(q)) / d(p, q)$) over valid chains with distinct
   constructible strictly interior anchors and distinct constructible points
   $p, q \in C_1 \times C_2$ equals $L_m$.

_Proof._ Because chord-swing constructions are homogeneous under uniform
scaling, normalize both circles to unit radius ($R = 1$) centered at the origin,
parameterize the driving circle by $x(u) = (\cos u, \sin u)$, and let $k$ be any
strictly interior anchor ($|k| < 1$). Put $s(u) = |x(u) - k| \in (0, 2)$ and
$e(u) = (x(u) - k)/s(u)$, so that $k = x - s e$ with $|e| = 1$. Expanding
$|k|^2 = |x - s e|^2 < 1$ gives $1 - 2s(x \cdot e) + s^2 < 1$, whence
$x \cdot e > s/2$. Because $x'(u)$ is a unit tangent vector orthogonal to
$x(u)$, $\{x(u), x'(u)\}$ is an orthonormal basis, so

$$
|s'(u)| = |x'(u) \cdot e| = \sqrt{1 - (x(u) \cdot e)^2} < \sqrt{1 - s(u)^2/4}.
$$

A single swing of unit-circle chord length $s$ rotates by central angle
$2\arcsin(s/2)$, so the double-swing angle is $f_k(u) = 4\arcsin(s(u)/2)$.
Differentiating cancels the square-root singularity identically:

$$
|f_k'(u)| = \frac{2|s'(u)|}{\sqrt{1 - s(u)^2/4}} < 2.
$$

[Lean proof of the angular formula and derivative bound](lean/RelationalCrypto/Models/AngularSwing.lean)

Now track the two component angular gaps $(A_j, B_j)$ separately across rounds,
starting from $A_0, B_0 \le e_0 = d_{\angle}(p, q)$. In a Type-I round
$\Phi_k(u, v) = (u, v + f_k(u))$ (or its inverse $(u, v - f_k(u))$), the first
component is unchanged while integrating along the shortest arc gives
$|f_k(u_1) - f_k(u_2)| \le 2 A_j$, yielding
$(A_{j+1}, B_{j+1}) \le (A_j,\, B_j + 2 A_j)$. Symmetrically, a Type-II round
$\Psi_k$ (or $\Psi_k^{-1}$) yields
$(A_{j+1}, B_{j+1}) \le (A_j + 2 B_j,\, B_j)$. Because Type-I and Type-II rounds
alternate, induction on $j$ shows that after $j \ge 1$ rounds the updated
component (which drives round $j + 1$) is bounded by $L_j e_0$ while the fixed
component (to be updated in round $j + 1$) is bounded by $L_{j-1} e_0$: at
$j = 1$ the bounds are $\{L_0 e_0, L_1 e_0\} = \{e_0, 3 e_0\}$, and at step
$j + 1$ the updated bound becomes $L_{j-1} e_0 + 2 L_j e_0 = L_{j+1} e_0$. Thus
$d_{\angle}(E(p), E(q)) \le L_m\, d_{\angle}(p, q)$, and the identical argument
applies to $E^{-1}$, proving (1).

For (2), let $\theta = d_{\angle}(p, q) \in (0, \pi]$ and
$\theta' = d_{\angle}(E(p), E(q)) \in [0, \pi]$, so
$d_{\text{chord}}(p, q) = 2R\sin(\theta/2)$ and
$d_{\text{chord}}(E(p), E(q)) = 2R\sin(\theta'/2)$ with
$\theta' \le L_m \theta$. If $\theta' \le \theta$, then
$\sin(\theta'/2) \le \sin(\theta/2) \le L_m \sin(\theta/2)$ immediately since
$L_m \ge 1$. If $\theta' > \theta$, concavity of $\sin$ on $[0, \pi/2]$ implies
that $\sin(\alpha)/\alpha$ is strictly decreasing on $(0, \pi/2]$, whence

$$
\frac{\sin(\theta'/2)}{\theta'/2} < \frac{\sin(\theta/2)}{\theta/2} \;\Longrightarrow\; 2R\sin(\theta'/2) < \frac{\theta'}{\theta}\, 2R\sin(\theta/2) \le L_m\, d_{\text{chord}}(p, q).
$$

Applying the same inequality to $E^{-1}$ yields the reverse bound, proving (2)
without any $\pi/2$ loss.
[Lean proof of the fixed-depth upper bounds](lean/RelationalCrypto/Models/FixedDepth.lean)

For (3), normalize $R = 1$ and consider the limiting boundary chain $E^{(0)}$
placing all $m$ driving anchors at a constructible angular zero on each circle,
where $f_0(w) = 4\arcsin(|\sin(w/2)|) = 2|w|$ on $[-\pi, \pi]$. Starting at
$p = (0, 0)$ (fixed by every round) and $q = (u, u)$ with $u > 0$ small enough
that $L_m u < \pi$, every positive-branch shift equals $2w$, so after $m$
alternating rounds the coordinates of $E^{(0)}(q)$ are $\{L_m u, L_{m-1} u\}$,
giving $d_{\angle}(E^{(0)}(p), E^{(0)}(q)) = L_m u = L_m d_{\angle}(p, q)$ and
$d_{\text{chord}}(E^{(0)}(p), E^{(0)}(q)) / d_{\text{chord}}(p, q) = \sin(L_m u / 2)/\sin(u / 2) \to L_m$
as $u \to 0^+$. For any $\delta > 0$, pick $u > 0$ small enough that
$\sin(L_m u / 2)/\sin(u / 2) > L_m - \delta/2$; by continuity of the depth-$m$
map in anchors and inputs up to the boundary (quantified in Corollary 2 below)
and density of constructible points in the open disks and on the circles,
perturbing all $m$ anchors inward to distinct constructible interior points and
taking constructible points $p', q'$ sufficiently close to $p, q$ yields ratios
strictly exceeding $L_m - \delta$ in both $d_{\angle}$ and $d_{\text{chord}}$.
For $E^{-1}$, applying the limiting inverse chain $(E^{(0)})^{-1}$ to $(0, 0)$
and $(-u, -u)$ subtracts $2|w|$ from negative coordinates at each round,
producing $\{-L_m u, -L_{m-1} u\}$ and the identical sharpness limit $L_m$.
[Lean proof with constructible sharpness witnesses](lean/RelationalCrypto/Models/CircleCoordinates.lean)
$\blacksquare$

![Double-swing angular shift function f_k(u) and uniform slope bound](figures/double_swing_angle_curve.svg)

_Figure 14._ Lifted double-swing angular shift $f_k(u) = 4\arcsin(|x(u) - k|/2)$
on a unit circle ($R = 1$) for interior anchor radii
$|k| \in \{0.25, 0.60, 0.90\}$ alongside the sharp boundary limit
$f_0(u) = 2|u|$ (Proposition 3). Every strictly interior anchor satisfies
$|f_k'(u)| < 2$ uniformly while folding $C_1$ two-to-one around its anchor
diameter ($u = 0$).

Proposition 3 settles the exact worst-case fixed-depth state sensitivity of Form
III: across the entire anchor family, the sharp Lipschitz constant is
$L_m \sim \frac{1+\sqrt{2}}{2}(1+\sqrt{2})^m$ in both angular and chord metrics,
supplying the exact family-wide scale bound of Section 4.3 without imposing a
radial safety margin. Tracking both coordinates separately also tightens the
uniform fixed-depth bound when the _anchor parameters_ themselves are perturbed.

**Corollary to Proposition 3 (What fixed-depth regularity reveals).** Let $d$
denote the maximum component chord. Two consequences hold for every key at
public depth $m$.

1. **Two forward calls can rule out family membership (Task B).** Hold the
   second component fixed and choose distinct constructible $p,q$ with
   $L_m d(p,q)<R$. Proposition 3 gives $d(Ep,Eq)<R$. The caller can check the
   two returned component chords against the public radius with at most two
   direct comparisons after the replies. A bijection that fixes $p$ and
   exchanges $q$ with the point antipodal to $p$ in the first component fails
   the test. Passing this test leaves family membership undecided.
2. **Some ciphertext triples reveal plaintext order (Task A).** If the observed
   positions satisfy $L_m^2 d(c_a,c_b)<d(c_a,c_c)$, then every key compatible
   with them satisfies $$
   L_m d(m_a,m_b)\le L_m^2 d(c_a,c_b)<d(c_a,c_c)\le L_m d(m_a,m_c).
   $$ Thus $m_b$ was closer to $m_a$ than $m_c$ was. No oracle call is needed.
   For an attainable example, choose $c_c$ antipodal to $c_a$ in one component
   and $c_b$ sufficiently close but distinct from $c_a$. Any one admissible key
   decrypts these to three distinct points. Every resolution segment shorter
   than their minimum pairwise separation admits the example and the tuple with
   the last two plaintexts exchanged, so the predicate is nontrivial on that
   scale-bounded domain.

Here the depth is fixed before the resolution is chosen. If the protocol instead
fixes a minimum plaintext separation $\delta$ in advance, the inverse bound and
the diameter of the circles require $$
L_m\delta \le L_m^2 d(c_a,c_b) < d(c_a,c_c) \le 2R.
$$ Thus this certificate can apply only while $L_m\delta<2R$. At any fixed
positive resolution it eventually has no admissible witness as depth grows. At a
depth where it applies, a procedure that completes the certificate by a
specified inspection horizon rules out uniform abstention at that horizon.

In the Lean chain the new driver is listed first, so the output factors exchange
order at odd depths. Taking the maximum of the two chord lengths gives the same
distance in either order.

The integer factor here counts copies of a segment in the external proof. A
public construction can lay off that many congruent copies before comparing
lengths. Neither the two final chord tests in Task B nor the absence of oracle
calls in Task A gives the total cost of preparing the test. The latter
certificate settles some instances and leaves worst-case abstention open.
[Lean proofs of the bounds and constructible probes](lean/RelationalCrypto/Models/CircleTests.lean)

**Corollary 2 (Uniform Fixed-Depth Joint State-and-Anchor Sensitivity for Form
III).** Let $E$ and $E'$ be two depth-$m$ alternating Form III chains on
congruent circles $C_1, C_2$ of common radius $R$, with strictly interior anchor
sequences $(k_1, \dots, k_m)$ and $(k_1', \dots, k_m')$ satisfying
$|k_j - k_j'| \le h R$ for each round $j$ (where $0 \le h \le 2$), and define
the modulus

$$
\omega(h) = 4\arccos\!\left(1 - \frac{h}{2}\right), \qquad 0 \le h \le 2.
$$

Then for any states $p, p' \in C_1 \times C_2$ with initial angular separation
$e_0 = d_{\angle}(p, p')$, both forward encryption and inverse decryption
satisfy

$$
d_{\angle}\bigl(E(p), E'(p')\bigr) \le L_m\, e_0 + \frac{L_m - 1}{2}\,\omega(h) \quad \text{and} \quad d_{\angle}\bigl(E^{-1}(p), (E')^{-1}(p')\bigr) \le L_m\, e_0 + \frac{L_m - 1}{2}\,\omega(h),
$$

uniformly across all strictly interior anchor placements (including anchors
arbitrarily close to the circle boundary).

_Proof._ Normalize to unit radius ($R = 1$). At any fixed driving point $x$,
displacing an interior anchor from $k$ to $k'$ by at most $h$ changes the chord
length $s = |x - k| \in (0, 2)$ by at most $|s - s'| \le |k - k'| \le h$ by the
triangle inequality. On $[0, 2)$, the double-swing angle $g(s) = 4\arcsin(s/2)$
has positive, strictly increasing derivative $g'(s) = 2/\sqrt{1 - s^2/4}$.
Consequently, for any $s_1, s_2 \in [0, 2]$ with $|s_1 - s_2| \le h$, the
largest possible angular increment occurs at the right endpoint (where
$g(2) = 2\pi$ is the limiting angle):

$$
|g(s_2) - g(s_1)| \le g(2) - g(2 - h) = 4\left(\frac{\pi}{2} - \arcsin\!\left(1 - \frac{h}{2}\right)\right) = 4\arccos\!\left(1 - \frac{h}{2}\right) = \omega(h).
$$

Set $C_j = \frac{L_j - 1}{2}$ (so $C_0 = 0$, $C_1 = 1$, and
$2 C_j + C_{j-1} + 1 = \frac{2 L_j + L_{j-1} - 1}{2} = C_{j+1}$ for $j \ge 1$).
Tracking the two component angular errors $(A_j, B_j)$ between $E$ and $E'$
across rounds, inserting the intermediate state evolved under round $j$ of $E$
gives $(A_{j+1}, B_{j+1}) \le (A_j,\, B_j + 2 A_j + \omega(h))$ for Type-I
rounds and $(A_{j+1}, B_{j+1}) \le (A_j + 2 B_j + \omega(h),\, B_j)$ for Type-II
rounds. By induction on $j$, after $j \ge 1$ alternating rounds the updated
component is bounded by $L_j e_0 + C_j \omega(h)$ and the fixed component by
$L_{j-1} e_0 + C_{j-1} \omega(h)$, yielding
$d_{\angle}(E(p), E'(p')) \le L_m e_0 + \frac{L_m - 1}{2}\omega(h)$. Because
inverse rounds simply reverse the sign of the swing angle, the identical bound
holds in decryption order for $E^{-1}$ and $(E')^{-1}$.
[Lean proof of Corollary 2](lean/RelationalCrypto/Models/AnchorSensitivity.lean)
$\blacksquare$

**Exact one-round anchor error.** For identical starting states, the supremum of
the shortest angular error after one round, over anchor displacements at most
$hR$, is $\min\{\pi,\omega(h)\}$. Corollary 2 gives the second bound and the
angular diameter gives the first. For sharpness, normalize the radius to one,
use the base point $(1,0)$ as driver, and set $t=\min\{h,2-\sqrt{2}\}$. For
$h>0$, take interior anchors on the opposite radius tending to $(-1,0)$ and
$(-1+t,0)$, with separation at most $t$. Their openings tend to $2$ and $2-t$.
The difference of the double-swing angles tends to
$4\arccos(1-t/2)=\min\{\pi,\omega(h)\}$. This limit is at most a half-turn, so
shortest angular distance has the same limit. Rational positions approaching
both endpoints from inside the interval suffice. Thus the supremum already holds
on the generated plane. For $h=0$ identical anchors give zero error.
[Lean proof of the constructible one-round supremum](lean/RelationalCrypto/Models/OneRoundAnchorError.lean)

To examine local sensitivity analytically via the external real embedding, equip
the real torus completing $C_1 \times C_2$ with its **flat product tangent
metric** (arc-length on each factor circle, reflecting synthetic circle tangents
in Euclid, _Elements_, III.16–18) and its induced **Euclidean product area
form** (reflecting synthetic shear area invariance in Euclid, _Elements_, I.35).

**Theorem 5 (Local Principal Reciprocal Stretch).** Let $E$ be any finite
composition of Form III chord-swing shear rounds (or more generally, any smooth,
area-preserving bijection on the flat real torus completing $C_1 \times C_2$
equipped with its flat product tangent metric and product area form; each
chord-swing round slides every fiber $\{x\} \times C_2$ or $C_1 \times \{y\}$
rigidly along itself and therefore preserves product area). At any point
$p \in C_1 \times C_2$ where the differential $dE_p$ is non-isometric, let
$v_+, v_-$ denote the two orthogonal **principal stretch directions** of $dE_p$
with respect to the tangent metric. If $dE_p$ stretches infinitesimal segments
along $v_+$ in a Thalesian proportion $(o, v) : (o, u)$ strictly greater than
congruence ($B(o, u, v)$ and $u \neq v$), then area preservation forces $dE_p$
to contract infinitesimal segments along the orthogonal principal direction
$v_-$ in the exact reciprocal proportion $(o, u) : (o, v)$. Consequently, the
inverse differential $d(E^{-1})_{E(p)}$ expands infinitesimal ciphertext
perturbations along the image direction $dE_p(v_-)$ in the exact same stretching
proportion $(o, v) : (o, u)$.
[Lean proof using the forward and inverse differentials](lean/RelationalCrypto/Models/PrincipalStretch.lean)

_Proof._ Under the flat product tangent metric, the singular value decomposition
of the linear map $dE_p$ maps an infinitesimal tangent disk to an ellipse whose
orthogonal semi-axes are aligned with the image principal directions $dE_p(v_+)$
and $dE_p(v_-)$. Because $E$ preserves product area, the product of the two
principal stretch ratios equals unity (congruence of area): expanding along
$v_+$ by $(o, v) : (o, u)$ forces contraction along $v_-$ by $(o, u) : (o, v)$.
Applying $d(E^{-1})_{E(p)} = (dE_p)^{-1}$ reverses the two principal ratios,
expanding infinitesimal perturbations along $dE_p(v_-)$ by $(o, v) : (o, u)$.
$\blacksquare$

![Local principal reciprocal stretch of an area-preserving differential](figures/local_reciprocal_stretch.svg)

_Figure 15._ Local principal reciprocal stretch (Theorem 5): an area-preserving
differential $dE_p$ maps an infinitesimal tangent disk at $p$ to an equal-area
ellipse stretched by $\lambda = (o, v):(o, u)$ along $v_+$ and contracted by
$\lambda^{-1}$ along the orthogonal direction $v_-$, forcing $d(E^{-1})_{E(p)}$
to amplify perturbations along $dE_p(v_-)$ by $\lambda$.

**Why Infinitesimal Stretch Alone Does Not Force Finite-Scale Breakdown.**
Theorem 5 is strictly local: large principal derivatives do _not_ by themselves
prove that uniform recovery breaks down at a fixed **finite** plaintext
tolerance $\eta$ under a fixed worst-case ciphertext **error budget**
$\varepsilon_0$. For a concrete analytic test on the flat torus, consider the
family of smooth area-preserving shears $E_n(u, v) = (u, v + n^{-1}\sin(n^2 u))$
for positive integers $n$. Their maximum principal shear derivative grows
unboundedly like $n$, yet $E_n^{-1}$ moves every point by at most $1/n$; hence
two ciphertexts within $\varepsilon_0$ have pre-images within
$\varepsilon_0 + 2/n$, so for any fixed $\eta > 0$, choosing
$\varepsilon_0 = \eta / 2$ guarantees recovery within $\eta$ for all
sufficiently large $n$.

**The Finite-Scale Recovery Guarantee and Breakdown Criterion.** Stated purely
in terms of constructible points on the intrinsic ciphertext locus
$C_1 \times C_2$ and the product dissimilarity $d$ of
[Kanat-Alexander (2026a, Section 3.1)](../../space/archived/relational_foundations_of_space.md#31-dissimilarity-balls-spheres-and-product-dissimilarity)
(represented analytically by $d_{\text{chord}}$), let $\mathcal{E}$ be a family
of bijective chains on $C_1 \times C_2$, fix a worst-case ciphertext **error
budget** $\varepsilon_0$ and an inclusive plaintext tolerance $\eta$. Uniform
worst-case recovery by the exact inverse decoder $E^{-1}$ across $\mathcal{E}$
is the quantified guarantee

$$
\forall E \in \mathcal{E},\; \forall m \in C_1 \times C_2,\; \forall \tilde{c} \in C_1 \times C_2,\qquad d\bigl(\tilde{c}, E(m)\bigr) \le \varepsilon_0 \;\Longrightarrow\; d\bigl(E^{-1}(\tilde{c}), m\bigr) \le \eta.
$$

Because every $E \in \mathcal{E}$ is a bijection on $C_1 \times C_2$ (putting
$m_1 = m$ and $m_2 = E^{-1}(\tilde{c})$, so
$\tilde{c} = E(m_2) \in C_1 \times C_2$), this guarantee fails **if and only
if** the family produces macroscopic separation collapse—specifically, a chain
$E \in \mathcal{E}$ and plaintexts $(m_1, m_2) \in (C_1 \times C_2)^2$ whose
ciphertext separation is at most $\varepsilon_0$ while their plaintext
separation is **strictly greater than $\eta$**:

$$
d\bigl(E(m_1), E(m_2)\bigr) \le \varepsilon_0 \quad \text{and} \quad d(m_1, m_2) > \eta.
$$

_(If one instead imposes a strict plaintext tolerance $< \eta$, the final two
inequalities become $< \eta$ in the guarantee and $\ge \eta$ in its negation.)_
Notice that even a single bad shallow chain suffices to violate a uniform bound
over an entire family $\mathcal{E}$; to assert breakdown specifically at
**arbitrarily large depths**, one requires that beyond every depth threshold
$M$, there exist a chain $E \in \mathcal{E}$ of depth at least $M$ and
plaintexts $(m_1, m_2)$ satisfying $d(E(m_1), E(m_2)) \le \varepsilon_0$ and
$d(m_1, m_2) > \eta$. We now prove a strong positive collapse result for Form
III: even when anchors are confined inside an arbitrarily small open disk around
each circle center (keeping an arbitrary safety margin away from the circle
boundary), a _single_ infinite sequence of distinct constructible anchors drives
a fixed pair of antipodal constructible plaintexts arbitrarily close together.

**Theorem 6 (Bounded-Margin Single-Sequence Antipodal Collapse in Form III).**
Let $C_1, C_2$ be congruent circles of common radius $R$ in $\Pi$, and fix any
allowable anchor radius $0 < r_{\max} < R$ around each center $o_1, o_2$
(leaving an arbitrary radial safety margin $R - r_{\max} > 0$ from the circle
boundary). Then there exist a single fixed pair of antipodal constructible
plaintexts $p, q \in C_1 \times C_2$ (with $d_{\text{chord}}(p, q) = 2R$) and a
single infinite alternating sequence of pairwise distinct constructible anchors
$k_1, k_2, \dots \in \Pi$ lying strictly inside the open disks of radius
$r_{\max}$ around $o_1, o_2$ (and distinct from $o_1, o_2$) such that the
depth-$m$ Form III prefix chains $E_m$ satisfy

$$
\lim_{m \to \infty} d_{\text{chord}}\bigl(E_m(p), E_m(q)\bigr) = 0.
$$

The construction chooses the sequence for this pair. A different sequence below
preserves a positive separation for every fixed pair.

In particular, for **every** plaintext tolerance $0 < \eta < 2R$, every nonzero
error budget $\varepsilon_0 > 0$, and every depth threshold $M$, all
sufficiently deep prefixes $E_m$ ($m \ge M$) satisfy
$d_{\text{chord}}(p, q) = 2R > \eta$ and
$d_{\text{chord}}(E_m(p), E_m(q)) < \varepsilon_0$.

_Proof._ By homogeneity, normalize $R = 1$ (so $0 < r_{\max} < 1$) and fix
$0 < r < r_{\max}$. On $[0, 2)$, the double-swing angle $g(s) = 4\arcsin(s/2)$
has derivative $g'(s) = 2/\sqrt{1 - s^2/4} \ge 2$. Consider any intermediate
round whose two driving points $P, Q$ on the driving unit circle have shortest
angular gap $a \in (0, \pi]$ and chord length $d = |Q - P| = 2\sin(a/2) > 0$.
Working in coordinates centered on that circle, set $k_{\pm} = \pm r(Q - P)/d$
(each at distance $r < r_{\max}$ from the center). Putting $s_P = |P - k_+|$ and
$s_Q = |Q - k_+|$, expanding squares gives
$s_P^2 - s_Q^2 = 2((Q - P) \cdot k_+) = 2rd$, while the triangle inequality
gives $s_P + s_Q \le 2(1 + r)$. Combined with $g'(s) \ge 2$ and
$d = 2\sin(a/2) \ge 2a/\pi$ on $(0, \pi]$, this yields

$$
g(s_P) - g(s_Q) \ge 2(s_P - s_Q) = \frac{4rd}{s_P + s_Q} \ge \frac{2rd}{1 + r} \ge c a, \qquad c = \frac{4r}{\pi(1 + r)} > 0,
$$

and symmetrically $g(|Q - k_-|) - g(|P - k_-|) \ge c a$ at $k_-$. Because the
rotation difference vanishes at the center, varying the anchor radially from the
center to $k_+$ or $k_-$ varies the net change in the oriented angular gap on
the target circle continuously from $0$ across at least $[0, c a]$ in either
sign—so we can reduce the target gap by any prescribed amount in $(0, c a)$.
Moreover, any anchor on the constructible perpendicular bisector $H(P, Q)$
satisfies $|P - k| = |Q - k|$ and leaves the target gap **identically
unchanged** (a _neutral_ anchor); repeated bisection along $H(P, Q)$ inside the
open disk of radius $r_{\max}$ yields infinitely many distinct constructible
neutral anchors avoiding all previously used anchors.

Initialize $p, q \in C_1 \times C_2$ as constructible antipodes on both circles,
so both initial angular gaps equal $\pi$ ($d_{\text{chord}}(p, q) = 2$), and fix
$0 < \lambda < \min(1/4, c/4)$. We construct the infinite anchor sequence
inductively in two-round blocks (Type I followed by Type II), maintaining the
invariant that at the start of each block the two current angular gaps
$a_1, a_2 \in (0, \pi]$ satisfy $t \le 2a$, where $t = \max(a_1, a_2)$ and
$a = \min(a_1, a_2)$ (initially $t = a = \pi$). Within each block:

1. In the round that updates the circle holding the larger gap $t$ (driven by
   the circle holding $a$), since $t \le 2a$ and $\lambda < c/4$ we have
   $2\lambda t \le 4\lambda a < c a$. By the Intermediate Value Theorem along
   the segment from the center to $k_+$ or $k_-$, there exists an interior point
   of radius $< r$ achieving a gap reduction of
   $\frac{3}{2}\lambda t \in (\lambda t, 2\lambda t)$, and hence by continuity a
   nonempty open ball inside the allowable open disk (avoiding the center) on
   which every anchor reduces $t$ by some $\delta \in (\lambda t, 2\lambda t)$.
   Density of constructible (rational) points in $\mathbb{R}^2$ supplies a
   constructible anchor in this open ball distinct from every previously chosen
   anchor.

2. In the other round of the block, pick a constructible neutral anchor on the
   perpendicular bisector of the driving pair inside the allowable disk,
   avoiding all previously used anchors; this leaves both angular gaps unchanged
   (whether executed first or second in the block).

Because $\lambda < 1/4$, the updated gap satisfies
$t_{\text{new}} = t - \delta \in \bigl((1 - 2\lambda)t,\, (1 - \lambda)t\bigr) \subset (t/2,\, t) \subset (0, \pi]$.
If $t_{\text{new}} \ge a$, then $t_{\text{new}} < t \le 2a$; if
$t_{\text{new}} < a$, then $a \le t < 2 t_{\text{new}}$. In both cases the
invariant $t' \le 2 a'$ is preserved for the next block, while the product of
the two gaps shrinks by a factor strictly less than $1 - \lambda$:
$a_1' a_2' < (1 - \lambda) a_1 a_2$. After $n$ blocks,
$\max(a_1^{(n)}, a_2^{(n)})^2 \le 2 a_1^{(n)} a_2^{(n)} < 2(1 - \lambda)^n \pi^2 \to 0$,
and odd-depth prefixes lie between consecutive even-depth gaps because each
neutral round preserves both gaps and each active round shrinks the larger one.
Thus $d_{\text{chord}}(E_m(p), E_m(q)) \le R\, d_{\angle}(E_m(p), E_m(q)) \to 0$
as $m \to \infty$.
[Lean proof on the generated circles](lean/RelationalCrypto/Models/RealizedCircleChain.lean)
$\blacksquare$

![Bounded-margin antipodal collapse step geometry](figures/antipodal_collapse_step.svg)

_Figure 16._ Bounded-margin single-sequence collapse geometry (Theorem 6):
inside any prescribed open disk $D(o; r_{\max})$ ($r_{\max} < R$), anchors on
the perpendicular bisector $H(P, Q)$ leave the target angular gap unchanged
(neutral rounds), while active anchors along $\pm r(Q - P)/d$ create unequal
chords $s_P > s_Q$ that contract the larger target gap by a bounded fraction in
each block.

Theorem 6 is fully compatible with Proposition 3's sharp fixed-depth bound $L_m$
(each finite prefix $E_m$ remains uniformly Lipschitz, while the collapsing
sequence grows deeper with a single fixed anchor sequence inside any prescribed
safety margin). For its tailored sequence, every positive tolerance contains the
output separation of the fixed pair at every sufficiently long prefix.

**Example (A prescribed sequence that preserves separation).** Instead, use each
circle's public base radius. For the first anchor, halve that radius four times.
Halve the same fraction for each subsequent round, measuring it on that round’s
public driving radius. These anchors are constructible independently of the
plaintext. In normalized units the radii are $r_j=2^{-j}/16$ for $j=0,1,\ldots$.
For $r\le 1/8$, the cosine of the single-swing angle lies between $-3/4$ and
$3/4$. The derivative formula of Proposition 3 then bounds the double swing's
angular slope by $4r$. A round and its inverse thus expand maximum angular
separation by at most $1+4r$. Inductively, the inverse of the first $j$ rounds
expands it by at most $2-2^{-j}$: putting $t=2^{-j}$, the next bound follows
from $(2-t)(1+t/4)\le 2-t/2$. Every pair therefore retains at least half its
initial angular separation at every depth. Since chord length increases with the
shortest angular gap, each distinct pair also has a positive lower bound on its
chord separation. This is a statement about exact states. Proposition 4
addresses errors introduced anew at each round.
[Lean proof and realization on constructible circles](lean/RelationalCrypto/Models/PrescribedAnchors.lean)

### 6.2 Constructive Discrete-Permutation Regime: Conditional Arbitrary-Depth Reliability

Whereas Section 6.1 asks when end-to-end recovery fails under a ciphertext error
budget $\varepsilon_0$ without intermediate correction, guaranteeing exact
symbol recovery at arbitrary round depth requires a complementary modeling
assumption—a fixed nonzero **per-round error budget** $\varepsilon_{\max}$
within a specified **error locus**, paired with exact post-round
snapping—together with a discrete-permutation structure constructed entirely
inside the seven relational axioms. Note that raw Form III rounds on
$C_1 \times C_2$ do not in general map a finite subset of points onto itself;
rather, the construction below defines a **separate constructive discrete
regime**—illustrated on a circle $C \subset \Pi$ inside the **constructible
Euclidean plane** of
[Kanat-Alexander (2026a, Section 4)](../../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane),
though **Proposition 4 itself requires only a comparative dissimilarity space**
([Kanat-Alexander, 2026a, Section 3.1](../../space/archived/relational_foundations_of_space.md#31-dissimilarity-balls-spheres-and-product-dissimilarity)),
using solely dissimilarity balls $D(p_i; \varepsilon_{\max})$ and the stated
snapping and permutation procedures to recover the intended symbols.

Because
[Kanat-Alexander (2026a, Section 3.1)](../../space/archived/relational_foundations_of_space.md#31-dissimilarity-balls-spheres-and-product-dissimilarity)
defines $D(p; \varepsilon_{\max})$ over $\Pi$, specify the admissible error
neighborhood around a state $p$ on a circle $C \subset \Pi$ as
$D(p; \varepsilon_{\max}) \cap C$ when perturbations remain constrained to $C$,
or $D(p; \varepsilon_{\max}) \cap \Pi$ when observational noise can displace
states off $C$ into the ambient plane $\Pi$.

**Construction (Discrete-Permutation Regime on $C$).** Fix a finite collection
of distinct posited **canonical representatives**
$\Sigma = \{p_1, p_2, \dots, p_N\} \subset C$ (syntactically labeled under Axiom
3, representing a finite symbol alphabet) together with pairwise disjoint open
**decoding arcs** $I_1, I_2, \dots, I_N \subset C$ such that $p_i \in I_i$ for
each label $i$, subject to three constructive conditions:

1. **Locus-Scoped Decoding Margins:** For every canonical representative
   $p_i \in \Sigma$, its entire intrinsic error neighborhood on $C$ lies
   strictly inside its own decoding arc:

   $$
   D(p_i; \varepsilon_{\max}) \cap C \subset I_i.
   $$

   Equivalently, each $p_i$ sits strictly farther than $\varepsilon_{\max}$ (in
   chord distance along $C$) from both endpoints of $I_i$. _(Ambient-plane
   noise: if observational perturbations may move states off $C$ into $\Pi$,
   replace the arcs $I_i \subset C$ by pairwise disjoint open neighborhoods
   $I_i \subset \Pi$ satisfying
   $D(p_i; \varepsilon_{\max}) \cap \Pi \subset I_i$.)_

2. **Active Contraction (Exact Snapping):** Apply an **exact snapping
   procedure** $\kappa$ on $\bigcup_i I_i$ mapping every point $q \in I_i$ to
   its canonical representative $\kappa(q) = p_i$. (Passive labeling without
   snapping is insufficient: if the next round reacts to exact sub-threshold
   drift inside $I_i$, perturbations can accumulate across rounds and leak
   positional information.)

3. **Canonical Round Permutations:** Each noiseless round law $R$ in the chain
   (and its inverse $R^{-1}$) restricts to a **bijection (permutation)** on the
   finite canonical set $\Sigma$: $R(\Sigma) = \Sigma$. (Snapping alone restores
   a symbol within its margin; permuting $\Sigma$ ensures no two distinct
   intended symbols ever merge into the same representative, preserving exact
   reversibility.)

![Constructive discrete-permutation regime and active snapping on circle C](figures/discrete_permutation_snapping.svg)

_Figure 17._ Constructive discrete-permutation regime on $C$ (Proposition 4):
canonical representatives $\Sigma = \{p_1, \dots, p_N\}$ sit inside pairwise
disjoint open decoding arcs $I_1, \dots, I_N$ with intrinsic error neighborhoods
$D(p_i; \varepsilon_{\max}) \cap C \subset I_i$; active contraction
$\kappa(\tilde{q}_j) = p_i$ snaps each post-round noisy state back to its exact
representative prior to the next round permutation $R_{j+1}$.

**Proposition 4 (Conditional Arbitrary-Depth Reliable Discrete Recovery).**
Consider any finite chain of round laws $E = R_m \circ \dots \circ R_1$
satisfying conditions (1)–(3) above, conditional on each round's observed noisy
output $\tilde{q}_j$ staying inside the designated error locus within the
per-round error budget $\varepsilon_{\max}$ of the noiseless image
$R_j(q_{j-1})$, followed immediately by exact active contraction
$q_j = \kappa(\tilde{q}_j)$. Then:

1. For every initial canonical plaintext $q_0 = p \in \Sigma$ and every round
   step $j$, the contracted state $q_j$ equals the exact noiseless round image
   $(R_j \circ \dots \circ R_1)(p) \in \Sigma$ identically.

2. Executing the inverse chain $R_m^{-1}, \dots, R_1^{-1}$ in reverse order
   under the same per-round error budget $\varepsilon_{\max}$ and post-round
   snapping $\kappa$ recovers the original plaintext $p \in \Sigma$ identically,
   regardless of chain depth $m$.

_Proof._ We proceed by finite induction on the round step $j$. For $j = 0$,
$q_0 = p \in \Sigma$ holds by initialization. Suppose after step $j - 1$ that
$q_{j-1}$ equals the exact noiseless canonical representative
$s_{j-1} = (R_{j-1} \circ \dots \circ R_1)(p) \in \Sigma$. By condition (3), the
noiseless image $s_j = R_j(s_{j-1})$ belongs to $\Sigma$, say $s_j = p_i$. By
the per-round error budget in the designated error locus, the noisy output
$\tilde{q}_j$ belongs to $D(p_i; \varepsilon_{\max}) \cap C$ (or $\cap \Pi$ for
ambient-plane noise). By condition (1), $\tilde{q}_j \in I_i$. By condition (2),
active contraction yields $q_j = \kappa(\tilde{q}_j) = p_i = s_j$, completing
the induction for (1). Because each $R_j^{-1}$ also permutes $\Sigma$ by
condition (3), the identical induction applied to $R_m^{-1}, \dots, R_1^{-1}$
starting from $q_m = E(p) \in \Sigma$ recovers $p$ identically at every depth,
establishing (2). $\blacksquare$

For a concrete instance, take a diameter and its perpendicular diameter. Their
four endpoints are the representatives. A quarter-turn permutes them, and the
inverse turns in the opposite direction. Give each representative the open
decoding arc of points less than $R/2$ away in chord distance. Two distinct
representatives are at least $\sqrt{2}R$ apart, so these arcs are disjoint by
the triangle inequality. With a per-round error of at most $R/4$ on the circle,
the noisy point lies in the intended arc. Test arc membership against the public
half-radius and use the unique matching endpoint as the input to the next round.
This implements the snap in both directions.
[Lean verification of the quarter-turn and decoder](lean/RelationalCrypto/Models/QuarterDecoder.lean)

Note that Proposition 4 requires only pairwise disjoint open decoding arcs
satisfying condition (1), even if two adjacent open arcs share an endpoint and
leave no positive-width gap between them. If one further extends $\kappa$ to a
continuous transition map across the real completion of $C$, one separately
imposes **positive-width buffer arcs** separating the closures of adjacent
decoding arcs $I_a, I_b$; traversing such a buffer arc must then pass through
intermediate states between $p_a$ and $p_b$, whereas under the conditions of
Proposition 4 no valid state ever leaves $\bigcup_i I_i$ or enters a buffer arc.
The four-marker example uses a public quarter-turn. Anyone who sees the output
can undo it. What Proposition 4 establishes is reliability: if each round
permutes the designated markers and the error stays inside the correct decoding
region, snapping recovers the intended symbol at every depth. A keyed protocol
on these markers would need its own secrecy analysis.

## 7. Relation to Existing Literature and Open Questions

The framework developed here connects concepts from five distinct traditions:

- **Synthetic Geometry:** Our geometric arena imports the constructive Euclidean
  plane $\Pi$ of
  [Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md),
  which defines Euclidean space from comparative dissimilarity and equidistance
  following Euclid's _Elements_ (Books I, III, V, and VI), Mario Pieri's
  point-and-sphere geometry (Pieri, 1908), Alfred Tarski's number-free
  axiomatization of elementary geometry (Tarski, 1959; Tarski and Givant, 1999),
  and constructive Tarski geometry (Beeson, 2015), using explicit finite-output
  compass-and-straightedge generation inside an Archimedean Euclidean model
  rather than adjoining second-order Dedekind continuity.

- **Relational Physics:** The illustrative schedule in Section 4.1 uses the
  return-marking clock of
  [Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md),
  which follows Ernst Mach (1883), Don Page and William Wootters (1983), Julian
  Barbour (1999), and Carlo Rovelli's theory of partial observables (Rovelli,
  2002).

- **Measuring computational work.** Hartmanis and Stearns (1965) classify
  computations by the number of machine operations, independently of component
  speed. Here the charged operation is a comparison of two differences.
  Poincaré (1898) discussed the convention needed to equate durations. Our
  inspection ruler fixes its unit by copying a single reference interval.
  Lamport (1978) orders events in distributed systems through logical clocks.
  The present ruler orders finite runs by their inspection counts. Ben-Or (1983)
  bounds from below the height of algebraic computation trees, whose steps are
  arithmetic operations and tests comparing a computed result to zero, by the
  number of connected components of the set being decided or of its complement.
  He extends the model to square roots and so to ruler-and-compass procedures
  that draw lines and circles, intersect them, and test a point's side of a
  directed line or its position relative to a circle, and proves that deciding
  whether $n$ given points are all vertices of their convex hull takes
  $\Omega(n\log n)$ such operations in the worst case. His model charges every
  construction and test and works in real coordinates, where ours charges only
  comparisons of differences. Whether his component-counting method yields the
  lower bounds sought in Open Question 1 is not established here.

- **Symmetric, Epistemic, and Abstract Cryptography:** Preventing chain collapse
  through incompatible operations reflects Claude Shannon's product ciphers
  (Shannon, 1949), Horst Feistel's cross-coupled networks (Feistel, Notz, and
  Smith, 1975), Michael Luby and Charles Rackoff's round bounds (Luby and
  Rackoff, 1988), and Xuejia Lai and James L. Massey's incompatible-group
  principle (Lai and Massey, 1991; Lai, Massey, and Murphy, 1991). Because each
  chord-swing round slides one circle coordinate by an amount determined by the
  other, Form III has the shape of a Feistel network over a circle rather than
  over bit strings, and the three-round chosen-inverse invariant of Proposition
  2 is the geometric counterpart of the known failure of three-round Feistel
  ciphers over abelian groups (Patel, Ramzan, and Sundaram, 2003) and over
  arbitrary groups (Hougaard, 2017) to resist chosen-inverse queries. The
  epistemic side of Definition 1—defining possibilistic secrecy by which hidden
  facts an adversary's local transcript cannot rule out—has a close precedent in
  Joseph Halpern and Kevin O'Neill's possibilistic framework for secrecy in
  multiagent systems (Halpern and O'Neill, 2008), to which Postulate B adds a
  synthetic geometric operation budget. Stripping away Turing machines parallels
  Ueli Maurer and Renato Renner's _Abstract Cryptography_ (Maurer and Renner,
  2011), though the present work replaces abstract algebraic converters with
  pre-geometric and synthetic compass-and-straightedge constructions.

- **Geometric Cryptography:** Performing cryptographic computation by
  ruler-and-compass construction on geometric quantities was proposed by Mike
  Burmester, Ronald Rivest, and Adi Shamir (1997), who built a zero-knowledge
  identification scheme on the impossibility of trisecting an angle. Edward
  Ruggeri (2007) surveys cryptographic primitives in that
  compass-and-straightedge model, including translation by a secret point as its
  one-time-pad analogue (compare Form I). David Woodruff and Marten van
  Dijk (2002) prove a shared-field impossibility theorem in an unbounded model
  allowing the four rational field operations and random sampling of real
  numbers—showing that any value computable by both parties over a public
  channel is also computable by an eavesdropper—while explicitly leaving the
  extension of their encryption and signature conclusions to ruler-and-compass
  square-root constructions conjectural; this aligns with our taking privately
  shared laws as an explicit assumption (Postulate E) while highlighting the
  algebraic role of square-root circle intersections in $\Pi$. Ruggeri also
  observes that secrets drawn from a countable set can be enumerated. Reaching
  the actual key in an enumeration does not identify it to the observer. If
  compatibility with the transcript is decidable and a public promise ensures
  that every compatible key gives the same verdict, the first match suffices.
  For keep or swap with a reused key, both candidates can match the same outputs
  and give opposite first messages. The private description's depth alone
  supplies no recognizable stopping condition. The present work differs in
  building over the pre-geometric axioms and generated Euclidean domain of
  [Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md)
  and the inspection metric of
  [Section 4.1](#41-geometric-schedules-and-oracle-query-cost), in using
  possibilistic rather than probabilistic secrecy, and in constructing reusable
  reversible round ciphers rather than identification protocols.

- **Dynamical Chaos Ciphers:** The Dual-Circle Chord-Swing Cipher is a purely
  synthetic, compass-and-straightedge relative of stretch-and-fold chaotic maps
  such as Smale's horseshoe (Smale, 1967) and the Hénon map (Hénon, 1976), and
  of area-preserving discretized Baker-map ciphers (Fridrich, 1998), while
  Section 6 connects to the precision-sensitivity trade-offs documented by
  Álvarez and Li (2006).

### Open Questions

1. **Non-Trivial Bounded-Work Lower Bounds for Reusable Geometric Ciphers (Forms
   III and IV):** Section 4.3 settles a constant one-call bound for the reused
   translation. For the two compass families, can one prove a worst-case lower
   bound that grows with a public parameter? For example, fix the scale-bounded
   Form III ordinal-proximity task, a resolution relative to the public radius,
   and fresh forward-query access. Give the caller the canonical public words of
   Section 3 for the target ciphertexts and each completed reply in a common
   frame. Allow arbitrary effective local processing of those words, and specify
   any observations available during a pending call. How many calls must every
   total correct procedure make on some admissible instance as depth grows?
   Finite-work decidability is itself open. For a local inspection bound, a
   separate experiment can present held geometric points and just the shared
   frame needed to locate them. It must state precisely which records accompany
   them. An inspection bound must hold for every permitted use of those records.
   Section 6.1 gives the resolution limit of one ciphertext-only certificate.
   For Form IV, specify the distinct nonce pair, admissible message pairs and
   access interface of Section 5.4. Sufficiently close nonces rule out
   ciphertext-only Regime 1 on the full domain. Which other nonce pairs admit
   such a certificate, can a public coordinate change separate the nonce, and
   what worst-case work does a total equality decision require under the stated
   interface?

2. **Generic-Sequence Breakdown and Anchor-Error Sharpness in Chord-Swing
   Chains:** Proposition 3 settles the exact sharp uniform state Lipschitz
   constant $L_m$ for depth-$m$ Form III chains in both angular and chord
   metrics, Corollary 2 bounds joint state and anchor perturbations by
   $L_m e_0 + \frac{L_m - 1}{2}\,\omega(h)$, Theorem 5 proves local principal
   reciprocal stretch, and Theorem 6 proves that for _any_ positive allowable
   disk radius $r_{\max} < R$, there exists a single infinite sequence of
   distinct constructible anchors inside those disks driving a fixed antipodal
   pair within any positive tolerance at every sufficiently long prefix. Section
   6.1 also gives a prescribed sequence that preserves a positive separation for
   every fixed pair. A genericity question must specify, for example, a topology
   on sequences and whether the pair is chosen before the sequence. Other
   questions include whether analogous collapse holds for Form IV. For identical
   inputs the exact one-round anchor-error supremum is $\min\{\pi,\omega(h)\}$.
   From two rounds onward, what is the sharp dependence on depth and small
   anchor error? At every depth the angular diameter also caps the error at
   $\pi$.

3. **Synthetic one-wayness.** Fix how the map and its inputs are presented, what
   the observer may do, and which actions are counted. If a public injective map
   on an effectively enumerable domain and its target have exact records, the
   observer can enumerate input records until one maps to that target, provided
   equality is decidable on the records and the target is promised to be in the
   image. When this calculation uses only mark operations it incurs zero local
   difference inspections, however long it runs. Can a geometric family separate
   forward and inverse work under a specified presentation of held points, or
   when creations and other record operations are counted as well?

4. **Non-Euclidean Relational Ciphers:** The **constructible Euclidean plane**
   of
   [Kanat-Alexander (2026a, Section 4.1)](../../space/archived/relational_foundations_of_space.md#41-breakpoints-from-comparative-dissimilarity-space-to-an-archimedean-euclidean-plane)
   adopted Euclid's parallel rule (Breakpoint 3, branching from a **neutral
   plane** to a **Euclidean plane**) to obtain flat space and Thalesian
   proportions. Relaxing parallelism to hyperbolic geometry introduces intrinsic
   exponential divergence of geodesics _for free_, raising the question of
   whether hyperbolic comparative dissimilarity simplifies geometric mixing even
   further.

## 8. Conclusion

With a privately selected rule, observers can hide a single message before they
have numbers or even a geometric frame. Once the same law is used twice, the
relation between the hidden messages can be visible in the outputs. Tracing how
cryptographic architecture evolves constructively over the five static axioms
and named space hierarchy of
[Kanat-Alexander (2026a)](../../space/archived/relational_foundations_of_space.md)
and the axioms of variation and rule-governed action and the observable clocks
of
[Kanat-Alexander (2026b)](../../time/relational_foundations_of_observable_time.md)
clarifies the exact role of each added layer and draws a sharp boundary between
proved results and open problems:

1. **Pre-geometric single-use secrecy (proved).** For two distinguishable
   creations and a privately shared choice of keep or swap, either output is
   compatible with either input. The receiver reverses the instruction using
   identity alone. Reusing the instruction reveals which messages were equal.
   Proposition 1 proves these facts about the publicly presented outputs.

2. **Bounded evaluation and possibilistic secrecy:** Combining the countable
   **constructible Euclidean plane** $\Pi$ of
   [Kanat-Alexander (2026a, Section 4.2)](../../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)
   and its order–transport compatibility
   ([the space paper’s Proposition 2](../../space/archived/relational_foundations_of_space.md#32-metric-free-betweenness-and-elementary-loci))
   (specialized to finite public setup points $S_{\text{pub}}$) with the
   inspection accounting and finite inspection rulers of
   [Section 4.1](#41-geometric-schedules-and-oracle-query-cost) (which require
   only a **comparative dissimilarity space**), Section 4.1 accounts for
   geometric schedule and oracle costs and Definition 1 uses this measure under
   Postulate B to state bounded-work possibilistic secrecy for a specified
   observable transcript.

3. **Geometric collapse, reversible synthetic ciphers, and open lower bounds:**
   Theorem 1 characterizes reconstruction in a depth-independent number of
   geometric instructions for isometric, similitude, and affine chains alongside
   logarithmic-query bisection for monotonic chains. Escaping these classes
   yields the reversible _Dual-Circle Chord-Swing Cipher_ (Theorem 3, with a
   specified compass schedule and proved non-affinity through four rounds).
   Three suitable known pairs recover the anchors of its one- and two-round
   versions. At three rounds a chosen-inverse identity tests family membership
   (Proposition 2). For the reversible three-circle cipher (Theorem 4), three
   suitable known pairs with distinct public nonces can determine all anchors of
   one block. Every fixed Form III depth has a two-call test and some ciphertext
   triples reveal plaintext order, subject to the resolution condition in
   Section 6.1. At sufficiently close distinct Form IV nonces, some ciphertext
   pairs certify unequal plaintexts. Growing worst-case decision bounds for
   these families remain open.

4. **Sharp fixed-depth regularity, bounded-margin collapse, and conditional
   discretization:** Proposition 3 and Corollary 2 establish the exact sharp
   fixed-depth Lipschitz constant $L_m$ in both angular and chord metrics and
   the joint state-and-anchor bound $L_m e_0 + \frac{L_m - 1}{2}\,\omega(h)$
   across all interior Form III anchors; Theorem 5 proves local principal
   reciprocal stretch, and Theorem 6 proves that even inside any prescribed
   margin from the circle boundary, a single infinite sequence of distinct
   constructible anchors can drive a fixed antipodal pair within every positive
   tolerance at all sufficiently long prefixes. A prescribed sequence of
   shrinking anchor radii preserves at least half of every pair's initial
   angular separation. Generic sequences, Form IV collapse, and sharp
   anchor-error bounds beyond the first round remain open. Proposition 4 proves
   exact symbol recovery at arbitrary depth when each round permutes the
   canonical markers and its error stays within the decoding margin. The public
   four-marker example illustrates this reliability guarantee.

## References

- Álvarez, G., & Li, S. (2006). Some basic cryptographic requirements for
  chaos-based cryptosystems. _International Journal of Bifurcation and Chaos_,
  16(8), 2129–2151.
- Barbour, J. (1999). _The End of Time: The Next Revolution in Physics_. Oxford
  University Press.
- Beeson, M. (2015). A constructive version of Tarski's geometry. _Annals of
  Pure and Applied Logic_, 166(11), 1199–1273.
  https://doi.org/10.1016/j.apal.2015.07.006 (arXiv:1407.4399)
- Ben-Or, M. (1983). Lower bounds for algebraic computation trees. In
  _Proceedings of the Fifteenth Annual ACM Symposium on Theory of Computing
  (STOC '83)_ (pp. 80–86). ACM. https://doi.org/10.1145/800061.808735
- Burmester, M., Rivest, R. L., & Shamir, A. (1997). Geometric cryptography:
  Identification by angle trisection. Unpublished manuscript (Draft 2, November
  4, 1997). https://people.csail.mit.edu/rivest/pubs/BRS97.pdf
- Euclid. (c. 300 BCE). _Elements_, Books I, III, V, and VI. (Trans. T. L.
  Heath, Dover Publications, 1956.)
- Feistel, H., Notz, W. A., & Smith, J. L. (1975). Some cryptographic techniques
  for machine-to-machine data communications. _Proceedings of the IEEE_, 63(11),
  1545–1554.
- Fridrich, J. (1998). Symmetric ciphers based on two-dimensional chaotic maps.
  _International Journal of Bifurcation and Chaos_, 8(6), 1259–1284.
- Halpern, J. Y., & O'Neill, K. R. (2008). Secrecy in multiagent systems. _ACM
  Transactions on Information and System Security (TISSEC)_, 12(1), Article 5,
  1–47.
- Hartmanis, J., & Stearns, R. E. (1965). On the computational complexity of
  algorithms. _Transactions of the American Mathematical Society_, 117, 285–306.
  https://doi.org/10.1090/S0002-9947-1965-0170805-7
- Hénon, M. (1976). A two-dimensional mapping with a strange attractor.
  _Communications in Mathematical Physics_, 50(1), 69–77.
- Hougaard, H. B. (2017). _How to generate pseudorandom permutations over other
  groups_ (Master's thesis, University of Copenhagen). arXiv:1710.05645
- Kanat-Alexander, M. (2026a). _Relational Foundations of Space: Constructive
  Synthetic Geometry Without Numbers_.
  [relational_foundations_of_space.md](../../space/archived/relational_foundations_of_space.md)
- Kanat-Alexander, M. (2026b). _Relational Foundations of Observable Time: How
  Can We Tell Which Event Came First?_
  [relational_foundations_of_observable_time.md](../../time/relational_foundations_of_observable_time.md)
- Lai, X., & Massey, J. L. (1991). A proposal for a new block encryption
  standard. In _Advances in Cryptology — EUROCRYPT '90_ (LNCS 473, pp. 389–404).
  Springer.
- Lai, X., Massey, J. L., & Murphy, S. (1991). Markov ciphers and differential
  cryptanalysis. In _Advances in Cryptology — EUROCRYPT '91_ (LNCS 547,
  pp. 17–38). Springer.
- Lamport, L. (1978). Time, clocks, and the ordering of events in a distributed
  system. _Communications of the ACM_, 21(7), 558–565.
  https://doi.org/10.1145/359545.359563
- Luby, M., & Rackoff, C. (1988). How to construct pseudorandom permutations
  from pseudorandom functions. _SIAM Journal on Computing_, 17(2), 373–386.
- Mach, E. (1883). _Die Mechanik in ihrer Entwickelung historisch-kritisch
  dargestellt_ (_The Science of Mechanics_). Brockhaus.
- Maurer, U., & Renner, R. (2011). Abstract cryptography. In _Innovations in
  Computer Science (ICS 2011)_ (pp. 1–21). Tsinghua University Press.
- Page, D. N., & Wootters, W. K. (1983). Evolution without evolution: Dynamics
  described by stationary observables. _Physical Review D_, 27(12), 2885–2892.
- Patel, S., Ramzan, Z., & Sundaram, G. S. (2003). Luby–Rackoff ciphers: Why XOR
  is not so exclusive. In _Selected Areas in Cryptography (SAC 2002)_ (LNCS
  2595, pp. 271–290). Springer.
- Pieri, M. (1908). La geometria elementare istituita sulle nozioni di 'punto' e
  'sfera'. _Memorie di Matematica e di Fisica della Società Italiana delle
  Scienze_, Series 3, 15, 345–450.
- Poincaré, H. (1898). La mesure du temps. _Revue de métaphysique et de morale_,
  6(1), 1–13.
- Rovelli, C. (2002). Partial observables. _Physical Review D_, 65(12), 124013.
- Ruggeri, E. (2007). Cryptography in an unconventional model. University of
  Chicago VIGRE REU paper.
  https://www.math.uchicago.edu/~may/VIGRE/VIGRE2007/REUPapers/FINALFULL/Ruggeri.pdf
- Shannon, C. E. (1949). Communication theory of secrecy systems. _Bell System
  Technical Journal_, 28(4), 656–715.
- Smale, S. (1967). Differentiable dynamical systems. _Bulletin of the American
  Mathematical Society_, 73(6), 747–817.
- Tarski, A. (1959). What is elementary geometry? In L. Henkin, P. Suppes, & A.
  Tarski (Eds.), _The Axiomatic Method, with Special Reference to Geometry and
  Physics_ (pp. 16–29). North-Holland.
- Tarski, A., & Givant, S. (1999). Tarski's system of geometry. _Bulletin of
  Symbolic Logic_, 5(2), 175–214.
- Woodruff, D. P., & van Dijk, M. (2002). Cryptography in an unbounded
  computational model. In _Advances in Cryptology — EUROCRYPT 2002_ (LNCS 2332,
  pp. 149–164). Springer.
