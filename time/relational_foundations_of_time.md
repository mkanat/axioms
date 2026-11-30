# Relational Foundations of Time: Instants and Duration Without Numbers

*Max Kanat-Alexander, with extensive assistance from Gemini 4 Neon, GPT-6.2 Astra, and Fable 5.2.*

## Abstract

Building on the five static pre-geometric axioms and space hierarchy of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md), this paper adjoins two axioms of change (**Axiom 6: Variation** and **Axiom 7: Coupled Variation**) to derive relational clocks, instants, and duration comparison without numbers or a background clock. In the *constructible Euclidean plane* $\Pi$ of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane), we couple an elementary oscillator to a nonreturning time witness, yet prove by counterexample that any fixed finite set of clock creations can leave distinct returns indistinguishable to the observer. Separating clock snapshots from operational effort, we then charge one *witness tick* per difference inspection, map finite runs onto a growing one-dimensional ruler in a *comparative dissimilarity space*, and compare durations purely via betweenness.

## 1. Introduction

A long tradition in the foundations of physics—stretching from Gottfried Wilhelm Leibniz (Leibniz & Clarke, 1717) and Ernst Mach (1883) to Barbour and Bertotti (1982), the Page–Wootters mechanism (1983), Julian Barbour (1999), and Carlo Rovelli's theory of partial observables (2002)—holds that absolute metric time is not fundamental. Duration and temporal ordering emerge instead from internal relations and coupled changes among distinguishable states.

This paper develops a constructive foundation for relational time starting from the five static observer-based axioms and space hierarchy of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md) and adjoining two axioms of variation (Axioms 6 and 7) enabling differences to change and to vary in conjunction with one another. Crucially, as in [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md), **"without numbers" describes what the observer needs as primitive data**: the observer manipulates neither numbers, coordinates, nor integer step counters, nor is a background clock assumed to exist in advance of the observer's constructions. Where convenient in metatheoretic proofs (such as verifying geometric coordinates of a modeled witness or proving finite-run correspondences), we explicitly mark the boundary between what the observer can read through Axioms 3–4 and what belongs to the external analytical lens.

Our derivation proceeds in two main stages after summarizing the imported static foundations and introducing Axioms 6–7 in Section 2:

1. **Oscillators, Persistent Witnesses, and Finite-Set Observability Limits (Section 3):** Working in the *constructible Euclidean plane* $\Pi$, specify an elementary oscillator and a coupled persistent time witness $W$ with consistent follower rules under Axioms 6–7, prove monotonic nonreturn in the geometric model, and prove by concrete counterexample that distinct modeled returns can yield identical answers to every Axiom 4 comparison among a fixed finite set of clock creations.

2. **Inspection Work and Relational Duration Comparison (Section 4):** Define one *witness tick* per Axiom 4 difference inspection, represent finite runs geometrically on a growing one-dimensional ruler inside a *comparative dissimilarity space* (avoiding the fixed-finite-set ceiling because each extension posits a fresh creation under Axiom 2), and define *Relational Duration Comparison* ($\prec_{\text{time}}$) purely via metric-free betweenness.

## 2. Static Spatial Preliminaries and the Axioms of Variation

### 2.1 Imported Static Foundations (Axioms 1–5 and Space Hierarchy)

We adopt verbatim the five static observer-based axioms, their comparison consistency conditions, and the named space hierarchy of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md) ([shared Lean formalization](../lean/ObserverAxioms.lean)):

* **The Five Primitive Static Axioms and Comparison Consistency** ([Kanat-Alexander, 2026, Section 2](../space/relational_foundations_of_space.md#2-the-five-primitive-axioms) and [Section 2.1](../space/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5)): An observer $\mathcal{O}$ operates over a domain of creations $\mathcal{P}$ starting from a **pre-geometric ground** with no background space, energy, mass, or metric time (**Axiom 1**); can posit entities without assuming uncreated entities in advance (**Axiom 2**); can decide identity or distinctness $a = b$ vs. $a \neq b$ (**Axiom 3**); can decide strict comparative dissimilarity $(a, b) \prec (c, d)$ and direct equidifference/congruence $ab \equiv cd$ (**Axiom 4**); and chooses how new pairwise differences rank at creation while allowing ties and preserving the order among old differences (**Axiom 5**). The comparisons of Axioms 4–5 satisfy irreflexivity and asymmetry of $\prec$, transitivity of $\prec$ and $\equiv$ (making $\preceq$ a total preorder and $\equiv$ an equivalence relation), symmetry ($ab \equiv ba$), and No Self-Difference.

* **Named Space Requirements** ([Kanat-Alexander, 2026, Section 3](../space/relational_foundations_of_space.md#3-comparative-dissimilarity-space-loci-betweenness-and-finite-realizations) and [Section 4](../space/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)): Different parts of this paper require different levels of spatial structure:
  * **Comparative dissimilarity space** ([Section 3](../space/relational_foundations_of_space.md#3-comparative-dissimilarity-space-loci-betweenness-and-finite-realizations)): Axioms 2–5 and Section 2.1 alone already supply dissimilarity balls $D(a; b)$, spheres $S(a; b)$, metric-free betweenness $B(a, b, c) \iff D(a; b) \cap D(c; b) = \{b\}$, and finite one-dimensional rulers ([Section 3.3](../space/relational_foundations_of_space.md#33-finite-comparison-tables-rulers-and-non-euclidean-countermodels)). This suffices for witness ticks, finite inspection rulers, and Relational Duration Comparison (Section 4).
  * **Constructible Euclidean plane** $\Pi$ ([Section 4.2](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)): Passing through the five structural breakpoints of [Kanat-Alexander (2026, Section 4)](../space/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane) (*neutral space* → *neutral plane* → *Euclidean plane* → *Archimedean Euclidean plane* → *constructible Euclidean plane* $\Pi$) supplies the equilateral frame, parallel lines, midpoints, and incidence relations used to construct the planar oscillator, persistent time witness, and followers of Section 3 (as well as the **Euclidean plane** Thalesian doubling illustrating exponential growth in Section 4.2).

### 2.2 Axioms 6 and 7: Variation and Coupled Variation

Static space alone requires only Axioms 1–5. To allow configurations to change and changes to drive one another without introducing a background clock or numerical time parameter, we adjoin two axioms of variation ([shared Lean formalization](../lean/ObserverAxioms.lean)):

<!-- DO NOT EDIT AXIOMS 6 AND 7 BELOW without explicit authorization from the user approving specific wording changes. -->
* **Axiom 6 (Variation):** $\mathcal{O}$ can change the difference between two creations.

* **Axiom 7 (Coupled Variation):** $\mathcal{O}$ can declare relational laws specifying how one difference varies in conjunction with another difference.
<!-- END PROTECTED AXIOMS: Never edit the text of Axioms 6 and 7 above without explicit authorization from the user approving specific wording changes. -->

## 3. Oscillators and Persistent Time Witnesses

The planar oscillator and parallel time witness below are built in the **constructible Euclidean plane** $\Pi$ of [Kanat-Alexander (2026, Section 4.2)](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane), using Axioms 6 and 7 to vary differences and couple motion.

### 3.1 The Elementary Oscillator

Use the equilateral frame $A,B,C$ constructed in [Kanat-Alexander (2026, Section 4.2)](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane). Create a fixed point $K$ strictly between $A$ and $C$, closer to $A$. The two differences $AK$ and $KC$ specify both turns of the clock hand $\omega$ on $AB$. At the first turn, $A\omega\equiv AK$ and $B\omega\equiv KC$. At the other, $A\omega\equiv KC$ and $B\omega\equiv AK$. Since $AB\equiv AC$, each pair of ties specifies a unique position on the base. Under Axioms 6–7 the hand can vary along the segment between these positions, reversing at each turn. Write $\alpha$ and $\beta$ for the two turns. The frame and $K$ remain fixed as the hand moves. [Lean proof that the fixed differences determine both turns](../cryptography/lean/RelationalCrypto/Models/PersistentWitness.lean)

### 3.2 A Persistent Time Witness and Dependent Rules

**Proposed time witness.** Create a point $W$ on the line through $C$ parallel to $AB$. The frame distinguishes the two sides of $C$ on this line. On one side $BW\prec AW$, and on the other $AW\prec BW$. Choose the first side and start $W$ where $CW\equiv AB$. Throughout the motion require $AB\preceq CW$. These conditions specify the permitted part of the line entirely by the comparisons and incidence relations of [Kanat-Alexander (2026, Section 4.2)](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane).

Create an auxiliary point $G$ and keep $C$ midway between $W$ and $G$, so $CG\equiv CW$. The proposed coupling has two parts. While $A\omega$ increases, hold the difference $\omega W$ fixed. While $A\omega$ decreases, hold the difference $\omega G$ fixed. On the first leg, the unique position preserving $\omega W$ on the permitted part of the line carries $W$ along with the hand. On the return leg, $G$ moves back with the hand. Since $C$ stays midway between $G$ and $W$, this again carries $W$ farther from $C$. The law refers to the same creations throughout each leg. It requires no inspection of a past position. In the geometric model the witness travels as far as the hand on either leg. Subdividing a leg gives the same final position, and each genuine movement strictly increases the modeled separation $CW$. [Lean proof of the held differences and nonreturn](../cryptography/lean/RelationalCrypto/Models/PersistentWitness.lean)

**Rules that depend on the witness.** In the generated plane the position of $G$ is uniquely determined by $C$ and $W$. Another point $F$ can stay between $C$ and $W$ with $CF\equiv FW$. Both rules hold simultaneously with the clock law, and the frame and moving points have a single coherent ranking of their differences. Neither follower needs to read the clock phase or count its swings. [Lean proof of joint consistency and uniqueness](../cryptography/lean/RelationalCrypto/Models/PersistentWitness.lean)

### 3.3 Limits of Finite-Set Observability

**What the observer can read.** In the Lean example, consider the third and fourth returns of the hand. The modeled positions of $W$ differ, yet every strict comparison and every equality of differences among the eight clock creations has the same answer at these two returns. This includes comparisons involving $F$ and $G$. Even an observer who inspects every pair of differences at one of these instants cannot tell which return it is. More generally, a fixed finite set of creations admits only finitely many tables of comparison answers. Reading the exact position of $W$ from the coordinates used in the proof would grant the observer an operation beyond Axiom 4. A construction that uses additional reference creations to distinguish specified stages must show how those references are placed and which comparison distinguishes the stages. [Lean counterexample for the clock's complete comparison table](../cryptography/lean/RelationalCrypto/Models/PersistentWitness.lean)

## 4. Inspection Work and Relational Duration Comparison

While a fixed finite set of creations cannot distinguish arbitrarily many returns via Axiom 4 alone (Section 3.3), representing the elapsed work of a finite run by positing a growing sequence of ruler endpoints under Axiom 2 avoids that ceiling—and requires only a one-dimensional ruler inside a **comparative dissimilarity space** ([Kanat-Alexander, 2026, Section 3.3](../space/relational_foundations_of_space.md#33-finite-comparison-tables-rulers-and-non-euclidean-countermodels)).

### 4.1 Witness Ticks and Finite Inspection Rulers

**Measuring inspection work.** A finite run has a definite sequence of inspections whether anyone measures it or keeps a record. To represent its work geometrically in the planar setup of Section 3, use $C$ as the origin $o_\tau$ of a ruler parallel to $AB$, directed from $A$ toward $B$ (or, without any planar geometry at all, use a standalone one-dimensional ruler in a **comparative dissimilarity space**). Throughout duration and cost analyses, $R_\tau$ denotes this ruler direction and $\tau_{\max}$ denotes a ruler endpoint representing an inspection budget. With only its origin marked, the ruler has no intervals. Each time the observer extends it, the observer creates a new endpoint $\tau'$ farther along the ray and chooses its rankings so that $\tau\tau'\equiv AB$, where $\tau$ is the preceding endpoint. Each interval between consecutive ruler points can then represent one inspection. At every finite stage the ruler has exactly as many such intervals as extensions the observer has made. A run can perform more inspections than a given ruler can represent, or proceed without anyone constructing a ruler at all. [Lean construction of finite rulers](../space/lean/RelationalSpace/Finite/RulerGeometry.lean)

![Two states of the oscillator and equal steps on the witness ruler](figures/clock_oscillator_witness_ray.svg)

*Figure 1.* The hand alternates between $\alpha$ and $\beta$. The marks belong to the inspection ruler, where one interval congruent to $AB$ represents one complete cycle. The distance $W$ travels in that cycle depends on the placement of $K$.

One full oscillator cycle can illustrate one inspection. The observer can perform the inspection without operating an oscillator, creating an endpoint, or reading a clock. If it chooses to ask whether $(A,\omega)\prec(B,\omega)$, that phase reading is itself one ordinary difference inspection. [Inspection execution](../cryptography/lean/RelationalCrypto/Observer/Inspection.lean) · [Lean proof of the ruler illustration](../cryptography/lean/RelationalCrypto/Observer/Clock.lean)

**Witness ticks.** For every observer, one inspection comparing two differences costs one **witness tick**. The observer may ask whether $(a,b)\prec(c,d)$ or whether $ab\equiv cd$. Either question costs one tick. Axiom 3 already distinguishes separately created entities. Knowing that $a\ne b$ from their creation requires zero difference inspections, as does recognizing the same given creation twice. By contrast, even when $a,b,c,d$ are four distinct creations, $ab$ and $cd$ can be the same difference. For example, given a candidate point $x$, the observer can test membership in $S(o;\overline{pq})$ in one tick by asking whether $ox\equiv pq$. [Kanat-Alexander (2026, Section 2.1)](../space/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5) characterizes when the answer is true.

### 4.2 Relational Duration Comparison

**Definition 1 (Relational Duration Comparison).** Represent two finite runs $\Pi_1,\Pi_2$ on a common ruler with respective endpoints $\tau_1,\tau_2$. Run $\Pi_1$ takes strictly less relational time in the inspection metric exactly when $\tau_1$ lies between $o_\tau$ and $\tau_2$ and differs from $\tau_2$.

$$
\Pi_1 \prec_{\text{time}} \Pi_2 \iff B(o_\tau, \tau_1, \tau_2) \land \tau_1 \neq \tau_2.
$$

For any two finite runs, a common ruler long enough to represent both can be constructed (using only a one-dimensional ruler in a **comparative dissimilarity space**). On it, the condition above holds exactly when the first run executed fewer inspections than the second. If the endpoints have been constructed, the observer can also decide their order by comparing the two differences from the origin under Axiom 4. Successive equal extensions illustrate linear growth; successive doublings by the Thalesian construction (which uses a **Euclidean plane**; [Kanat-Alexander, 2026, Section 4.3](../space/relational_foundations_of_space.md#43-proportions-and-scaling-without-arithmetic)) illustrate exponential growth. [Lean proof of the finite-run correspondence](../cryptography/lean/RelationalCrypto/EvaluationCost.lean)

![Comparison of inspection work by betweenness on the ruler](figures/relational_duration_comparison.svg)

*Figure 2.* Relational duration comparison (Definition 1): process $\Pi_1$ takes strictly less relational time than $\Pi_2$ ($\Pi_1 \prec_{\text{time}} \Pi_2$) if and only if its terminal ruler endpoint $\tau_1$ satisfies $B(o_\tau, \tau_1, \tau_2)$ and $\tau_1 \neq \tau_2$ along $R_\tau$.

## 5. Relation to Existing Literature and Conclusion

Deriving relational clocks, instants, and duration comparison from coupled state variations without a background clock follows the relational physics tradition of Leibniz, who called time an order of successions (Leibniz & Clarke, 1717), Ernst Mach (1883), Barbour and Bertotti (1982), who formulated dynamics with no absolute time and recovered duration from the changes of relative configurations, Don Page and William Wootters (1983), Julian Barbour (1999), and Carlo Rovelli's theory of partial observables (Rovelli, 2002), while building constructively atop the five static axioms and space hierarchy of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md).

Three further bodies of work bear on specific results here. First, the observability boundary of Section 3.3 is a comparison-theoretic counterpart of the resolution limits known for physical clocks: Salecker and Wigner (1958) bounded how finely a clock of limited size can register time, and Peres (1980) modeled a clock with finitely many distinguishable states, which can resolve only that many instants. Second, Poincaré (1898) argued that we have no direct intuition of the equality of two durations, so that any such equality rests on a chosen rule; for the inspection ruler of Section 4.1 the rule is the observer's Axiom 5 choice $\tau\tau'\equiv AB$ at each extension. Third, charging time by operations performed instead of by a physical clock parallels the logical clocks of Lamport (1978), which order the events of a distributed system by counting them, although the witness tick is compared on a ruler and never read as an integer.

In summary, adjoining Axioms 6–7 (Variation and Coupled Variation, Section 2.2) to the **constructible Euclidean plane** $\Pi$ of [Kanat-Alexander (2026)](../space/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane) supports an elementary oscillator coupled to a nonreturning persistent time witness $W$ and simultaneously consistent followers $G$ and $F$ (Sections 3.1–3.2). At the same time, examining what the observer can read through Axiom 4 reveals a sharp observability boundary: distinct modeled returns of the clock can produce identical complete comparison tables among all fixed clock creations, because any fixed finite set admits only finitely many comparison tables (Section 3.3). Separating internal clock snapshots from operational step counting, charging one **witness tick** per Axiom 4 difference inspection and representing finite runs on a growing one-dimensional ruler (requiring only a **comparative dissimilarity space**) yields a clean, number-free **Relational Duration Comparison** via metric-free betweenness (Definition 1, Section 4), with linear growth represented by equal extensions and exponential growth represented by Thalesian doublings in a **Euclidean plane**.

## References

* Barbour, J. (1999). *The End of Time: The Next Revolution in Physics*. Oxford University Press.
* Barbour, J. B., & Bertotti, B. (1982). Mach's principle and the structure of dynamical theories. *Proceedings of the Royal Society of London A*, 382(1783), 295–306. https://doi.org/10.1098/rspa.1982.0102
* Kanat-Alexander, M. (2026). *Relational Foundations of Space: Constructive Synthetic Geometry Without Numbers*. [relational_foundations_of_space.md](../space/relational_foundations_of_space.md)
* Lamport, L. (1978). Time, clocks, and the ordering of events in a distributed system. *Communications of the ACM*, 21(7), 558–565. https://doi.org/10.1145/359545.359563
* Leibniz, G. W., & Clarke, S. (1717). *A Collection of Papers, Which Passed Between the Late Learned Mr. Leibnitz and Dr. Clarke*. (Ed. H. G. Alexander, *The Leibniz–Clarke Correspondence*, Manchester University Press, 1956.)
* Mach, E. (1883). *Die Mechanik in ihrer Entwickelung historisch-kritisch dargestellt* (*The Science of Mechanics*). Brockhaus.
* Page, D. N., & Wootters, W. K. (1983). Evolution without evolution: Dynamics described by stationary observables. *Physical Review D*, 27(12), 2885–2892.
* Peres, A. (1980). Measurement of time by quantum clocks. *American Journal of Physics*, 48(7), 552–557. https://doi.org/10.1119/1.12061
* Poincaré, H. (1898). La mesure du temps. *Revue de métaphysique et de morale*, 6(1), 1–13.
* Rovelli, C. (2002). Partial observables. *Physical Review D*, 65(12), 124013.
* Salecker, H., & Wigner, E. P. (1958). Quantum limitations of the measurement of space-time distances. *Physical Review*, 109(2), 571–577. https://doi.org/10.1103/PhysRev.109.571
