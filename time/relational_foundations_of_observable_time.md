# Relational Foundations of Observable Time: How Can We Tell Which Event Came First?

_Max Kanat-Alexander, with extensive assistance from Gemini 4 Neon, GPT-6.2
Astra, and Fable 5.2._

_November 30, 2026_

## Abstract

How can an observer tell which of two events came later using only what it can
observe now? Consider a point that moves farther from a fixed origin each time a
clock hand returns to its stop. The point never revisits a position, yet two
returns can give the same answer to every comparison the observer can make.
Under the observer axioms, a fixed finite collection of things offers only
finitely many ways to rank the differences between them, whatever rules govern
change. If only finitely many things have been created by each event, the
observer must keep creating for its reading to advance at every event
indefinitely.

In the constructible Euclidean plane, the observer can set a rule that adds one
mark to a row at each return of the hand, always one equal step beyond the
previous mark. Of any two return marks, the one farther from the start
identifies the later return. A wider gap between marks means more returns
elapsed. If the observer uses a single mark to show the present, starting at
setup and advancing at every return, only the newest mark works.

## 1. Introduction

Imagine watching a clock hand leave its stop and come back. You saw a swing. Now
imagine arriving just as the hand comes back. Its position alone cannot tell you
which return you are seeing. Suppose each return leaves a mark one step beyond
the previous one. You can look at two marks now and tell which return came later
by seeing which mark lies farther from the start. In the first case you
witnessed a change. In the second you recognize its passage from a trace you can
still see.

The argument applies to any _observer_ with the abilities stated in the axioms.
We ask what present comparisons can tell such an observer about the order of
events. For the clock constructed here, we can also ask which interval spans
more returns of the hand.

A long tradition in the foundations of physics—stretching from Gottfried Wilhelm
Leibniz (Leibniz & Clarke, 1717) and Ernst Mach (1883) to Barbour and Bertotti
(1982), the Page–Wootters mechanism (1983), Julian Barbour (1999), and Carlo
Rovelli's theory of partial observables (2002)—holds that absolute metric time
is not fundamental. Duration and temporal ordering emerge instead from internal
relations and coupled changes among distinguishable states.

We build on the five static observer axioms of
[the space paper](../space/archived/relational_foundations_of_space.md). Axiom 6
permits variation. Axiom 7 permits the observer to set a rule for how it will
act when a difference changes. The distinction matters even for a clock with a
single hand. A rule that only moves existing creations can drive a witness ever
farther. A rule that also directs the observer to create can leave successive
returns distinguishable from the present configuration.

Section 3 asks two questions. What must the observer create for successive
returns to remain distinguishable? How can a rule set at setup use the resulting
clock to position another creation? We first examine an oscillator whose hand
drives a persistent witness and two followers. We then give a deterministic rule
under which the observer adds one creation per return. The time track resolves
one completed return of the hand per tick. The observer can order two completed
returns by comparing their marks in a single configuration.

Section 4 uses the marks of the same clock to compare intervals between
completed returns.

## 2. Static Spatial Preliminaries and the Axioms of Change

### 2.1 Imported Static Foundations (Axioms 1–5 and Space Hierarchy)

We adopt verbatim the five static observer-based axioms, their comparison
consistency conditions, and the named space hierarchy of
[Kanat-Alexander (2026)](../space/archived/relational_foundations_of_space.md)
([shared Lean formalization](../lean/ObserverAxioms.lean)):

- **The Five Primitive Static Axioms and Comparison Consistency**
  ([Kanat-Alexander, 2026, Section 2](../space/archived/relational_foundations_of_space.md#2-the-five-primitive-axioms)
  and
  [Section 2.1](../space/archived/relational_foundations_of_space.md#21-consistency-conditions-on-axioms-4-and-5)):
  An observer $\mathcal{O}$ operates over a domain of creations $\mathcal{P}$
  under five static principles:
  - **Axiom 1** (_pre-geometric ground_): no background space, energy, mass, or
    metric time is assumed.
  - **Axiom 2** (_creation_): $\mathcal{O}$ can posit new entities without
    assuming uncreated entities in advance.
  - **Axiom 3** (_distinguishability_): $\mathcal{O}$ can decide whether two
    creations are identical ($a = b$) or distinct ($a \neq b$).
  - **Axiom 4** (_comparative dissimilarity_): for any two distinct pairs of
    creations (which may share a creation, while $ab$ and $ba$ are the same pair
    and may not be compared), $\mathcal{O}$ can decide whether one pair is
    strictly less different than the other or equally different. For brevity we
    write $ab \equiv cd$ for equal differences and either $(a, b) \prec (c, d)$
    or $ab \prec cd$ for strict order (with $ab \preceq cd$ meaning less than or
    equal).
  - **Axiom 5** (_ranking at creation_): $\mathcal{O}$ chooses how new pairwise
    differences rank at creation, allowing ties while preserving the order among
    old differences.

  The comparisons of Axioms 4–5 satisfy irreflexivity and asymmetry of $\prec$,
  transitivity of $\prec$ and $\equiv$ (making $\preceq$ a total preorder and
  $\equiv$ an equivalence relation), symmetry ($ab \equiv ba$), and **No
  Self-Difference** (nothing differs from itself: $aa \equiv bb$, and
  $aa \prec ab$ whenever $a \neq b$).

- **Named Space Requirements**
  ([Kanat-Alexander, 2026, Section 3](../space/archived/relational_foundations_of_space.md#3-comparative-dissimilarity-space-loci-betweenness-and-finite-realizations)
  and
  [Section 4](../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)):
  Different parts of this paper require different levels of spatial structure:
  - **Comparative dissimilarity space**
    ([Section 3](../space/archived/relational_foundations_of_space.md#3-comparative-dissimilarity-space-loci-betweenness-and-finite-realizations)):
    Axioms 2–5 and Section 2.1 alone already supply dissimilarity balls,
    spheres/circles, metric-free betweenness, and finite one-dimensional rulers
    ([Section 3.3](../space/archived/relational_foundations_of_space.md#33-finite-comparison-tables-rulers-and-non-euclidean-countermodels)).
    The fixed-domain observability bound in Section 3.3 already holds at this
    level.
  - **Constructible Euclidean plane** $\Pi$
    ([Section 4.2](../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)):
    Passing through the five structural breakpoints of
    [Kanat-Alexander (2026, Section 4)](../space/archived/relational_foundations_of_space.md#4-constraining-space-to-a-constructible-euclidean-plane)
    (_neutral space_ → _neutral plane_ → _Euclidean plane_ → _Archimedean
    Euclidean plane_ → _constructible Euclidean plane_ $\Pi$) supplies the
    equilateral frame, parallel lines, midpoints, and line–circle intersections
    used to construct the planar oscillator, persistent time witness, and return
    track of Section 3.

<a id="22-axioms-6-and-7-variation-and-coupled-variation"></a>

### 2.2 Variation and Rule-Governed Creation

The [base axioms](../README.md) state variation and automatic rules as informal
Axioms 5 and 6. In the papers these are Axioms 6 and 7, following the five
static axioms of space. [Shared Lean formalization](../lean/ObserverAxioms.lean)

<!-- DO NOT EDIT AXIOMS 6 AND 7 BELOW without explicit authorization from the user approving specific wording changes. -->

- **Axiom 6 (Variation):** $\mathcal{O}$ can change the difference between two
  creations.

- **Axiom 7 (Rule-governed creation and variation).** The observer $\mathcal{O}$
  can set a rule for its own actions under which a specified change in the
  difference between two creations automatically causes $\mathcal{O}$ to create
  a new entity or to vary the difference between two creations as the rule
  specifies.

<!-- END PROTECTED AXIOMS: Never edit the text of Axioms 6 and 7 above without explicit authorization from the user approving specific wording changes. -->

Axiom 7 specifies cause and effect. For example, in the clock built in Section
3.4, a moving hand’s difference from a fixed point can change from unequal to
equal to a reference difference. Under the marking rule there, entry into that
tie causes the observer to create a mark, so the hand’s return and the creation
of its mark occur together as one change; holding the tie creates no further
mark. Formally, the proof describes entry by distinguishing the configuration in
which the two differences are unequal from the configuration in which they tie.
“Earlier” and “later” acquire their observable meaning for distinct returns when
the observer compares the marks they leave. Each new mark and its rankings obey
Axioms 2–5.

In the constructions below the observer recognizes creations and compares
differences. When a proof uses coordinates to verify a placement or numbers to
distinguish successive returns, those belong to the description of the
construction. The clock runs and can be read using the creations themselves.
[Observer rules](lean/RelationalTime/Observer.lean)

## 3. Oscillators and Persistent Time Witnesses

The planar oscillator and parallel time witness below are built in the
**constructible Euclidean plane** $\Pi$ of
[Kanat-Alexander (2026, Section 4.2)](../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane),
using Axioms 6 and 7 to vary differences and couple motion.

### 3.1 The Elementary Oscillator

Use the equilateral frame $A,B,C$ constructed in
[Kanat-Alexander (2026, Section 4.2)](../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane).
Create a fixed point $K$ strictly between $A$ and $C$, closer to $A$. Placing
$K$ off-center along $AC$ gives two unequal reference differences, $AK$ and
$KC$, which specify two distinct turning stops for the clock hand $\omega$
strictly inside the base $AB$ (keeping $\omega$ distinct from the frame vertices
$A$ and $B$). At the near stop (closer to $A$), $A\omega\equiv AK$ and
$B\omega\equiv KC$; at the far stop, $A\omega\equiv KC$ and $B\omega\equiv AK$
(Figure 1). Since $AB\equiv AC$, each pair of ties specifies a unique position
on the base. Under Axiom 6 the observer can move the hand along the segment to
the far stop and back to the near stop while keeping the frame and $K$ fixed.
Each return puts the hand in position for another swing. The observer can repeat
these movements or leave the hand at rest; the automatic rule in Section 3.4
specifies what the observer does whenever the hand returns.
[Lean proof for every permitted stop mark](lean/RelationalTime/Models/ClockStops.lean)
·
[Concrete oscillator used in the counterexample](lean/RelationalTime/Models/PersistentWitness.lean)

![Elementary oscillator on equilateral frame A, B, C with fixed stop mark K setting the near and far turning stops on base AB](figures/oscillator_stops.svg)

_Figure 1._ The elementary oscillator on the equilateral frame $A, B, C$. The
fixed stop mark $K$ on $AC$ with $(A, K) \prec (K, C)$ determines both turning
stops of the swinging hand $\omega$ on the base $AB$ purely through congruence
ties: $A\omega \equiv AK, B\omega \equiv KC$ at the near stop and
$A\omega \equiv KC, B\omega \equiv AK$ at the far stop.

### 3.2 A Persistent Time Witness and Dependent Rules

**Proposed time witness.** Could a single point record the passage of time by
moving farther from a fixed reference on every swing? Create a point $W$ on the
line through $C$ parallel to $AB$. The frame distinguishes the two sides of $C$
on this line: on one side $BW\prec AW$, and on the other $AW\prec BW$. Choose
the first side and start $W$ where $CW\equiv AB$. Throughout the motion require
$AB\preceq CW$. These conditions specify the permitted ray of the line entirely
by the comparisons and incidence relations of
[Kanat-Alexander (2026, Section 4.2)](../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane).

Create an auxiliary mirror point $G$ and keep $C$ midway between $W$ and $G$, so
$CG\equiv CW$. The proposed coupling has two legs (Figure 2). While $A\omega$
increases (the outward leg), hold the difference $\omega W$ fixed: a circle
centered at $\omega$ with radius $\omega W$ cuts the parallel line in two
points, only one of which stays on the permitted side $AB\preceq CW$, so $W$ is
carried uniquely rightward along with the hand. While $A\omega$ decreases (the
return leg), hold the difference $\omega G$ fixed: $G$ moves leftward with the
hand, and because $C$ stays midway between $G$ and $W$, $W$ is again pushed
farther rightward from $C$.

Notice that each leg refers only to the same existing creations and requires no
inspection of a past position. In the geometric model, the witness travels the
same distance as the hand on either leg—the excess of $KC$ over $AK$.
Subdividing a leg into smaller steps produces the same final position, and every
genuine movement strictly increases the modeled separation $CW$.
[Leg length for every permitted stop mark](lean/RelationalTime/Models/ClockStops.lean)
·
[Lean proof of the held differences and nonreturn](lean/RelationalTime/Models/PersistentWitness.lean)

**Rules that depend on the witness.** To test whether coupling additional
creations to the witness helps—and to see how downstream rules can ride along
with $W$ without reading the clock phase—note that in the generated plane $G$ is
uniquely determined by $C$ and $W$, and another follower point $F$ can stay
between $C$ and $W$ with $CF\equiv FW$ (Figure 2). Both rules hold
simultaneously with the clock law, and all eight creations have a single
coherent ranking of their differences. Neither follower needs to read the hand’s
direction or count its swings.
[Lean proof of joint consistency and uniqueness](lean/RelationalTime/Models/PersistentWitness.lean)

![Two-leg ratchet motion advancing the witness W strictly farther from C on both outward and return swings via auxiliary reflection G and midpoint follower F](figures/witness_ratchet_motion.svg)

_Figure 2._ The two-leg ratchet driving the persistent witness $W$ along the
line through $C$ parallel to $AB$, with $CG \equiv CW$ and midpoint follower
$CF \equiv FW$. _(a)_ On the outward leg ($A\omega$ increasing), holding
$\omega W$ fixed carries $W$ rightward. _(b)_ On the return leg ($A\omega$
decreasing), holding $\omega G$ fixed pulls $G$ leftward while keeping $C$
midway between $G$ and $W$, pushing $W$ even farther right without ever
consulting a past position.

### 3.3 Limits of Finite-Set Observability

A reader arriving at a return can identify the creations then presented and ask
how their differences compare, even if it never witnessed the hand moving. A
_reading at a return_ uses only these current identities and Axiom 4 answers.
The same reading procedure applies at every return. A clock gives a _strictly
later reading_ if its readings lie in an ordered set and every later return has
a strictly greater reading. Any persistent record supplied to the reader must be
included among the observable resources of the clock.

**Theorem (last creation).** Consider a single run with infinitely many returns
and only finitely many creations by each return. If the reading from the current
configuration is different at every return, creation must continue. In
particular, this holds for readings that get strictly later at every return.

**Proof.** Suppose creation stops. The stock of creations is then finite. Even
if the reader sees a different subset at each return, there are only finitely
many subsets it could see. For each subset there are finitely many pairs of
creations, hence finitely many questions asking whether two differences tie or
one is smaller. Each answer is yes or no. Somewhere along the run two returns
must therefore present exactly the same identities and the same answers (Figure
3). An adaptive reader asks the same first question at both, receives the same
answer, and follows the same branch at every subsequent question. Its reading
therefore repeats. This already rules out giving every return a distinct
reading, even before we ask whether those readings are ordered. The argument
uses no planar geometry and prescribes no minimum frequency of creation.
[Lean proof for every finite domain and every snapshot reading](lean/RelationalTime/Models/FiniteReadings.lean)

**What about branching rules or finite runs?** What if a clock does not follow a
single unending path—for instance, a branching rule set that can halt after any
finite number of returns, so its runs can be arbitrarily long even though each
one ends? To guarantee that a clock can always keep giving strictly later
readings across all reachable configurations, two conditions are both necessary
and sufficient: every reachable configuration must admit a next return, and
every permitted next return must strictly raise the reading. Repeatedly taking
one more return then generates advancing runs of every finite length, with any
two returns ordered by transitivity; conversely, if even a single reachable run
ever revisits the same observable configuration, no snapshot reader can tell the
two visits apart.

On a fixed finite stock of observable creations, this yields a uniform ceiling
even across finite runs and arbitrary branching. Because a run with strictly
increasing readings must present a distinct comparison table at every snapshot
(including setup), its length cannot exceed the finite number of possible answer
tables (Figure 3). This bound holds even if the underlying rules branch or
consult a hidden history unavailable to the reader; it depends solely on the
creations and comparisons the reader can inspect. To show that a particular
clock overcomes this ceiling, we must also exhibit its permitted changes—which
Section 3.4 does for the return-marking rule.
[Lean proofs of the one-return tests and the finite bound](lean/RelationalTime/Models/FiniteReadings.lean)

![Pigeonhole proof of the Last-Creation Theorem showing an infinite run of returns colliding on a finite pool of Axiom 4 comparison tables](figures/finite_table_pigeonhole.svg)

_Figure 3._ Finite-domain observability bound (Last-Creation Theorem). Once
creation stops, the remaining finite stock $\mathcal{P}$ admits only finitely
many subsets and complete Axiom 3 and 4 comparison tables. Along any unending
run of returns, two returns $i < j$ must collide on the same table $T^*$,
forcing any fixed or adaptive snapshot reader to follow identical question
branches and output $\mathrm{reading}(i) = \mathrm{reading}(j)$.

**First counterexample. A witness that never returns.** The general stop
construction permits any $K$ as in Section 3.1. For the concrete geometric model
of the witness and the return marks, place $K$ one-third of the way from $A$ to
$C$ and specify the hand’s stops by the ties of Section 3.1. At the third and
fourth returns of the hand, $W$ occupies genuinely different modeled positions
(Figure 5, left), yet every strict comparison and every tie among all eight
creations—including both followers $G$ and $F$—gives the exact same answer at
both returns. Intuitively, once $W$ and $G$ have ratcheted sufficiently far
beyond the fixed equilateral frame, every long stretch involving $W$, $G$, or
$F$ already outranks every short distance inside the frame, and the relative
ordering among those long stretches settles into a fixed pattern that no longer
changes as $W$ slides even farther out. Even an adaptive reader that chooses
each next question in light of all previous answers therefore obtains the same
reading. The choice of $K$ sets which particular pair of returns collides first,
but for every permitted stop placement the finite-domain theorem guarantees a
collision if the clock keeps running without new creations. Indefinitely many
strictly advancing _observable_ ticks require fresh creations, which under the
axioms the observer supplies.
[Lean counterexample and adaptive-reader proof](lean/RelationalTime/Models/Observability.lean)

### 3.4 An Automatic Creation Rule for Readable Returns

Section 3.3 shows why a clock that starts with finitely many creations and keeps
giving distinguishably later readings needs fresh creations. Under Axioms 1–6,
the one primitive act that introduces an entity is the observer’s act of
creation (Axiom 2); changing a difference (Axiom 6) acts only on entities that
already exist. Giving the universe an independent power to create a mark when
the hand returns would therefore introduce a second source of creation. Axiom 7
instead lets the observer set the response in advance: when the hand returns,
the observer creates the mark according to that rule, without having to decide
afresh. The clock theorem establishes the need for ongoing creation; the power
to make that response automatic is what Axiom 7 adds.

**The rule.** Continue with the one-third stop placement of Section 3.3 and keep
all eight creations. The hand and its fixed references trigger the marking rule
independently of the moving witness. Use $A$ as the initial mark and $CA$ as the
reference interval. Whenever $A\omega$ _becomes tied_ to $AK$, create a fresh
mark on the line from $C$ through $A$, beyond the current last mark and one copy
of $CA$ from it, and keep each mark fixed. The initial tie at setup creates
nothing, leaving the stop creates nothing, and re-entering it creates exactly
one mark. The observer sets this rule once without supplying a cycle number, a
previous position of $W$, or an instruction to count.
[Observer rule](lean/RelationalTime/Observer/ReturnMarkers.lean)

**Placing the mark.** At a return, the observer finds the current last mark by
comparing the track creations with $A$ and keeping the one farthest from it (at
setup, the only choice is $A$ itself). The observer then intersects the line
through $C$ and $A$ with the circle centered at that last mark whose radius
copies $CA$ (Figure 4). Of the two intersections, one is already held—$C$ on the
first return, and the preceding track mark on every subsequent return—so the
other intersection is the fresh mark. This is a single finite line–circle
construction from the space paper. Note that testing betweenness only over the
finitely many creations on hand would not guarantee collinearity, since an
off-line point can still satisfy ball-tangency vacuously when no existing
creation falls inside the overlap; specifying the line directly from its two
held points $C$ and $A$ avoids that pitfall and obtains the exact intersections.
[Finite construction and proof](lean/RelationalTime/Models/MarkConstruction.lean)
·
[Betweenness and finite constructions in the plane](../space/archived/relational_foundations_of_space.md#42-breakpoint-5-constructible-euclidean-plane)

**Why the rule works.** Because the hand stays on $AB$, the tie
$A\omega\equiv AK$ uniquely selects the near stop, so the trigger depends
entirely on the hand and fixed frame creations. The new marks lie along line
$CA$ beyond $A$ on the side opposite $C$, completely clear of the hand, witness,
and followers (Figure 4). Reaching the stop changes the hand’s comparisons, and
adding the new mark at that return position preserves every comparison among the
old creations (Figure 5, right). In this setup the endpoint is always
unoccupied; if an unrelated creation had already been placed at that spot, the
same intersection would recover that existing identity rather than creating a
fresh mark.
[Joint construction and trigger](lean/RelationalTime/Models/ReturnMarkers.lean)
·
[Occupied endpoint on this track](lean/RelationalTime/Models/MarkConstruction.lean)

![Planar line-circle construction of the automatic return-marking track along line CA extended past A](figures/return_mark_construction.svg)

_Figure 4._ Planar line–circle construction of the automatic Axiom 7 return
rule. When $\omega$ re-enters the near stop ($A\omega \equiv AK$), the observer
takes the farthest existing track mark from $A$ (here $m_2$) and intersects the
line through $C$ and $A$ with the circle $S(m_2; \overline{CA})$. One
intersection is already held ($m_1$, or $C$ on the first return); the other
intersection is the fresh mark $m_3$, lying cleanly off the horizontal witness
line $G, F, W$.

![A moving witness and a growing row of return marks at the third and fourth returns](figures/witness_and_return_marks.svg)

_Figure 5._ At left, the witness $W$ moves farther from $C$ while all
comparisons among the eight creations keep the same answers at these two
returns. The two drawings at left share a scale so the reader can see the
displacement. The arriving observer has only one configuration. At right, the
same two returns with the marking rule active. Only the track and its reference
$C$ are shown. At the fourth return both the third and fourth marks are present,
and the observer can compare their differences from $A$.

**Reading the clock.** The time track consists of $A$ and the creations added by
the return rule. To read it on arrival, an observer who recognizes the setup can
recover the track from a presentation of all the clock’s parts in any order (if
unrelated creations are also present, the reader must know which ones belong to
the apparatus): simply set aside every original creation other than $A$ by
identity, leaving precisely $A$ and the return marks, then compare their
differences from $A$ and keep the farther one at each step. At setup this
selects $A$, and at every subsequent return the farthest mark is unique. Because
every earlier return’s mark remains in place, the observer can compare any two
completed returns within a single configuration, and between returns the reading
holds steady while the hand moves.
[Lean proofs of the reader and the order of any two returns](lean/RelationalTime/Models/ReturnMarkers.lean)

### 3.5 Using the Time Track to Set Positions

**Second counterexample. A rule that keeps its first time reference.** At the
first return, let $P$ be the newly created mark, whose difference from $A$ ties
the reference interval $CA$. Consider a rule that waits to move another creation
until $AP$ becomes greater than $CA$ (Figure 6a). At the second return the
observer adds a new mark farther from $A$, yet $AP$ still ties $CA$—and that tie
persists at the third return and every return thereafter, so the rule never sees
the change it is watching for. More generally, because every retained track
creation stays fixed as the hand moves and the track grows, every comparison
restricted to old track creations keeps its answer even while the clock acquires
readable new ticks.
[Lean proof for every retained track creation](lean/RelationalTime/Models/ReturnMarkers.lean)

**Theorem (the present as a track creation).** On the track of Section 3.4,
suppose the reading at setup and at each return is one of the track creations
then held. Require that at every next return the observer can compare the
previous reading with the new one and find the new one strictly farther from
$A$. This holds exactly when the reading is the newest track creation at every
return, with $A$ as the reading at setup.

**Proof.** Initially the observer can select only $A$. Suppose its previous
reading was the latest creation; every retained track creation is then at most
that far from $A$. The next return adds exactly one creation, and it lies
strictly farther from $A$ than all retained ones, making it the only possible
next reading. Induction covers every finite succession of returns. Conversely,
selecting the new creation always yields the required strict comparison with its
predecessor.
[Lean proof of both directions](lean/RelationalTime/Models/ReturnMarkers.lean)

**Remark.** Starting the reading at setup matters: a reader that first picks $A$
at the _first_ return can keep advancing while lagging one mark behind. Section
3.3 also allows readings that are not single points—for example, the whole
collection of held track creations, ordered by proper inclusion, grows strictly
at each return without singling out one member.

**A position rule set once.** Give each of a finite group of moving creations
its own fixed reference, placed beyond $B$ on the line from $A$ through $B$, one
further copy of $AB$ at a time—clear of the return track along $CA$, so each
driven creation receives distinct targets on every departure (Figure 6b). The
observer sets this rule once for each moving creation:

> When the hand leaves its near stop, find the track creation farthest from $A$.
> Move the chosen creation so that this track creation lies midway between it
> and its fixed reference.

At the first departure the position rule uses $A$. At the first return the
observer creates a mark while the driven point remains at the position
determined by $A$. On departure from that return, the same rule moves the point
to the new position determined by the fresh mark; each rule acts in the change
that triggers it.

“Midway” requires betweenness and equal differences to the two ends, which
specify a unique target for each driven creation. An arriving reader can scan
the whole assembly in the same way as before by also setting aside the fixed
references and driven creations recognized from setup. The same creations
persist through every cycle: adding the new mark at the hand’s return position
preserves every comparison among the existing creations (including the driven
points), and on each departure each driven point moves to a distinct new target
determined by the reference placements above.
[Lean proofs for the combined assembly](lean/RelationalTime/Models/ClockDriven.lean)

![Why watching a fixed early mark stalls while referencing the newest track mark drives a point to a fresh midpoint-defined position each cycle](figures/clock_driven_positions.svg)

_Figure 6._ Driving positions from the return track. _(a)_ Second
counterexample: watching a fixed earlier mark $P$ stalls forever because
$AP \equiv CA$ never changes as later marks $m_2, m_3, \dots$ are added. _(b)_ A
rule set once referencing the newest track mark $m_k$ as the midpoint between a
fixed reference $R_1$ on line $AB$ and a driven point $D$ moves $D$ through a
distinct target $D^{(0)}, D^{(1)}, D^{(2)}, \dots$ on each departure.

## 4. Elapsed Time on the Return Track

Suppose two intervals began and ended at marked returns, and the observer knows
the endpoint marks for each interval (to use the clock for an outside event, the
observer must also be able to identify the mark associated with that event). At
any later return all four endpoint marks are still present, so the observer can
directly ask which pair differs more or whether the two differences tie (Figure
7). Because each successive return extended the track by one congruent copy of
the same reference interval $CA$, the pair with the greater difference spans
more completed returns. Intervals may overlap, an interval whose ends coincide
spans no returns, and the observer needs neither a count nor a record of where
the moving hand used to be.
[Lean proof for arbitrary intervals on the held track](lean/RelationalTime/Models/ReturnMarkers.lean)

Notice what this clock’s unit of duration does—and does not—measure. The unit is
one completed return of this clock: two events occurring during the same swing
receive the same return reading. Likewise, if the hand pauses at its far stop
while another clock continues to tick, this clock still adds just one mark when
the hand returns. Equal gaps on this track establish equal numbers of _this
clock’s_ own completed returns, without assuming any background metric rate.

![Comparing elapsed intervals directly on the retained return track without counting or coordinates](figures/elapsed_intervals_track.svg)

_Figure 7._ Elapsed time on the retained return track. Because every return
extends the track by one congruent copy of $CA$ and all earlier marks stay
fixed, an observer at $m_5$ can directly compare arbitrary—even
overlapping—intervals by Axiom 4 alone: $m_1 m_3 \equiv m_2 m_4$ establishes two
equal 2-return durations, while $(m_1, m_3) \prec (m_1, m_4)$ establishes that
$m_1$ to $m_4$ spans more returns.

## 5. Relation to Existing Literature and Scope

Deriving relational clocks, instants, and duration comparison from coupled state
variations without a background clock follows the relational physics tradition
of Leibniz, who called time an order of successions (Leibniz & Clarke, 1717),
Ernst Mach (1883), Barbour and Bertotti (1982), who formulated dynamics with no
absolute time and recovered duration from the changes of relative
configurations, Don Page and William Wootters (1983), Julian Barbour (1999), and
Carlo Rovelli's theory of partial observables (Rovelli, 2002), while building
constructively atop the five static axioms and space hierarchy of
[Kanat-Alexander (2026)](../space/archived/relational_foundations_of_space.md).
The idea that time is change as counted is older still: Aristotle (_Physics_
IV.11) defined time as the “number of motion in respect of ‘before’ and
‘after’.” Barbour (1994, 1999) calls a single configuration containing mutually
consistent records of a past a “time capsule,” holding that the past is never
more than what can be inferred from present records. The return track of Section
3.4 is such a record, built by a rule the observer sets, and Section 3.3 adds a
structural condition on it: a record whose reading keeps advancing indefinitely
must keep gaining creations.

Three further bodies of work bear on specific results here.

**Finite automata, recurrence, and physical clock limits.** The last-creation
theorem of Section 3.3 is the repeated-state argument of finite automata theory.
Rabin and Scott (1959, Theorem 7 and Corollary 7.1) decide whether an automaton
accepts any tape by observing that a run longer than the number of internal
states must visit some state twice. Moore (1956) asked what an external
experimenter can learn about a finite machine, called two states
indistinguishable when every experiment has the same outcome from both, and
allowed the experimenter to choose each input in light of earlier outputs (which
can change the machine’s state). In Section 3.3 an adaptive reader chooses which
comparison to ask next while the configuration stays fixed, so equal comparison
tables settle what it can distinguish. An experiment that moves existing
creations is further variation under Axiom 6. If its result is read from the
configuration it leaves, that result comes from a table over the same stock, and
the bound of Section 3.3 applies unchanged. A tally the reader keeps of its own
steps is a persistent record, which Section 3.3 counts among the resources of
the clock. An experiment that creates a probe enlarges the stock, which is the
case the theorem requires.
[Lean proof for arbitrary rules on a fixed stock](lean/RelationalTime/Models/FiniteReadings.lean)

In dynamics the corresponding result is the recurrence theorem of Poincaré
(1890): a volume-preserving system confined to a bounded region returns
arbitrarily close to its starting state infinitely often (apart from exceptional
starting states of probability zero), from which Zermelo (1896) concluded that
no continuous function of the state can increase forever. A finite comparison
table repeats _exactly_, and does so without any spatial bound on the modeled
motion—the first counterexample shows that repetition occurs even while a
modeled position never returns. The same boundary is a comparison-theoretic
counterpart to resolution limits for physical clocks: Salecker and Wigner (1958)
bounded how finely a clock of limited size can register time, and Peres (1980)
modeled a clock with finitely many distinguishable states, which can resolve
only that many instants.

**Operational quantum clocks and distributed timestamps.** The creation rule of
Section 3.4 has a counterpart in operational models of quantum clocks. Ranković,
Liang, and Renner (2015) define a clock as a clockwork that interacts with a
fresh tick register at every step and take the time scale to be the cumulative
content of those registers. Erker et al. (2017) likewise separate a clock's
pointer from the register recording its ticks, require the transfer between them
to be effectively irreversible, and find a trade-off between heat dissipation
and clock accuracy and resolution. Our return marks play the role of tick
registers: whereas Ranković and colleagues supply a fresh register at each step
by definition, Section 3.3 proves that creations must continue along any
unending run with strictly advancing observable readings from a finite start
(leaving open how frequently they occur), and Section 3.4 constructs one clock
for which a single mark per return suffices.

Distributed computing draws the same line between bounded and unbounded records.
Lamport (1978) orders events across processes using counters incremented at each
step. Israeli and Li (1993) and Dolev and Shavit (1997) showed that labels from
a fixed finite set suffice when only the _current_ labels of a fixed number of
processes must be ordered—a setting that does not order every labeling ever
performed. This agrees with Section 3.3, which concerns a reading that stays
distinct across _every_ return of an unending run: over such a run any finite
pool of labels must be reused, and a reused label is a repeated reading.

**Growing-block time, causal sets, and intuitionism.** Reading the present as
the newest creation (Section 3.5) shares the structure of Broad’s growing-block
account of time (1923, Chapter II), in which “the sum total of existence is
always increasing,” a later moment includes an earlier one together with
something more, and a present event is preceded by earlier ones while preceding
none. The last-creation theorem gives this accumulation a functional role Broad
did not claim: if the stock of creations stopped growing, comparison tables
would repeat and no reading could keep advancing. What accumulates here is
creations, not past configurations, which survive only in the creations and
differences currently held.

In sequential growth dynamics (Rideout & Sorkin, 1999), a causal set gains one
element per step and the passage of time is associated with that growth. Earlier
still, Brouwer (1913) traced finite ordinals to an agent’s successive acts
generated from an intuition of time; our direction is the reverse, since acts of
creation are primitive and the time track is built from them. Under Axiom 2 the
observer can compare a track creation only once it has been made, giving the
construction a growing domain at each return. Note that our positive
construction follows a single observer and its deterministic rule; comparing
observers in relative motion would require a further argument.

**What can a present observer distinguish?** Axiom 1 gives the observer no
background metric time, and Section 3 shows how a clock supplies its own
observable order. Even if an external description assigns different times to two
returns, a reader given the same creations and the same comparison answers at
both must give the same reading; an inaccessible background time therefore
cannot account for indefinitely advancing _observable_ time on a fixed finite
stock. Shoemaker (1969) argued that an interval in which nothing changes is
conceivable, and that observers could infer one from a regular pattern of local
freezes seen from elsewhere—drawing that inference from records of the freezes
they did observe. Nothing here excludes such an interval: a reader simply gives
it no reading of its own unless something it can compare has changed. If an
external clock instead moves a hand or leaves a mark the observer can inspect,
that change enters the current comparison table and falls under the same
theorem. The growing track supplies such evidence at each return.
[Lean proof for repeated observations](lean/RelationalTime/Models/FiniteReadings.lean)

Presentism holds that only what is present exists, whereas eternalism grants
reality to past and future events as well. At the second return, the observer
sees the first mark and a second mark farther from the origin. A presentist can
take both marks to exist now; an eternalist can describe a history in which the
first return contains one mark and the second contains two. On either
interpretation the observer makes the exact same comparison, and eternalism
itself requires no separate metric clock. The two views disagree about what
exists beyond the current configuration, and the clock supplies no comparison
that decides that disagreement.
[Ingram and Tallant on temporal ontology](https://plato.stanford.edu/archives/fall2025/entries/presentism/)

## 6. Conclusion

An observer can recognize which return came later by comparing the marks
available now. For successive readings to keep advancing from a finite start,
the observer must keep acquiring fresh creations, and a deterministic Axiom 7
rule can supply them automatically. The two counterexamples explain why both
creation and the choice of time reference matter: with fixed creations, a
witness can move forever while an entire comparison table repeats; even with a
growing track, a rule watching two old creations sees a frozen tie forever. On
the one-creation-per-return track, any single-mark reading that starts at setup
and advances at every return must always select the newest mark—giving position
rules a common reference they can find at each tick, while differences between
retained marks directly compare elapsed intervals in that clock’s own ticks.

**A conservation analogy.** Variation by itself conserves the stock of created
spatial references: the distance between two creations can grow while the same
creations remain available. In this limited sense one might speak of
“conservation of space”—rearranging existing creations supplies no additional
reference creation. Only an act of creation enlarges that stock, including an
act performed under an automatic rule. This statement concerns only which
entities exist; a physical conservation-of-energy theorem would require a
definition of energy and a law governing its value under change, neither of
which enters the clock proof.

## References

- Aristotle. (c. 350 BCE). _Physics_, Book IV, Chapters 10–14. (Trans. R. P.
  Hardie & R. K. Gaye, in W. D. Ross (Ed.), _The Works of Aristotle_, Vol. 2,
  Clarendon Press, 1930.)
- Barbour, J. B. (1994). The emergence of time and its arrow from timelessness.
  In J. J. Halliwell, J. Pérez-Mercader, & W. H. Zurek (Eds.), _Physical Origins
  of Time Asymmetry_ (pp. 405–414). Cambridge University Press.
- Barbour, J. (1999). _The End of Time: The Next Revolution in Physics_. Oxford
  University Press.
- Barbour, J. B., & Bertotti, B. (1982). Mach's principle and the structure of
  dynamical theories. _Proceedings of the Royal Society of London A_, 382(1783),
  295–306. https://doi.org/10.1098/rspa.1982.0102
- Broad, C. D. (1923). _Scientific Thought_. Kegan Paul, Trench, Trubner &
  Co. (Chapter II, “The General Problem of Time and Change.”)
- Brouwer, L. E. J. (1913). Intuitionism and formalism (A. Dresden, Trans.).
  _Bulletin of the American Mathematical Society_, 20(2), 81–96.
  https://doi.org/10.1090/S0002-9904-1913-02440-6
- Dolev, D., & Shavit, N. (1997). Bounded concurrent time-stamping. _SIAM
  Journal on Computing_, 26(2), 418–455.
  https://doi.org/10.1137/S0097539790192647
- Erker, P., Mitchison, M. T., Silva, R., Woods, M. P., Brunner, N., & Huber, M.
  (2017). Autonomous quantum clocks: Does thermodynamics limit our ability to
  measure time? _Physical Review X_, 7(3), 031022.
  https://doi.org/10.1103/PhysRevX.7.031022 (arXiv:1609.06704)
- Ingram, D., & Tallant, J. (2025 edition).
  [Presentism](https://plato.stanford.edu/archives/fall2025/entries/presentism/).
  _Stanford Encyclopedia of Philosophy_.
- Israeli, A., & Li, M. (1993). Bounded time-stamps. _Distributed Computing_,
  6(4), 205–209. https://doi.org/10.1007/BF02242708
- Kanat-Alexander, M. (2026). _Relational Foundations of Space: Constructive
  Synthetic Geometry Without Numbers_.
  [relational_foundations_of_space.md](../space/archived/relational_foundations_of_space.md)
- Lamport, L. (1978). Time, clocks, and the ordering of events in a distributed
  system. _Communications of the ACM_, 21(7), 558–565.
  https://doi.org/10.1145/359545.359563
- Leibniz, G. W., & Clarke, S. (1717). _A Collection of Papers, Which Passed
  Between the Late Learned Mr. Leibnitz and Dr. Clarke_. (Ed. H. G. Alexander,
  _The Leibniz–Clarke Correspondence_, Manchester University Press, 1956.)
- Mach, E. (1883). _Die Mechanik in ihrer Entwickelung historisch-kritisch
  dargestellt_ (_The Science of Mechanics_). Brockhaus.
- Moore, E. F. (1956). Gedanken-experiments on sequential machines. In C. E.
  Shannon & J. McCarthy (Eds.), _Automata Studies_ (Annals of Mathematics
  Studies, No. 34, pp. 129–153). Princeton University Press.
- Page, D. N., & Wootters, W. K. (1983). Evolution without evolution: Dynamics
  described by stationary observables. _Physical Review D_, 27(12), 2885–2892.
- Peres, A. (1980). Measurement of time by quantum clocks. _American Journal of
  Physics_, 48(7), 552–557. https://doi.org/10.1119/1.12061
- Poincaré, H. (1890). Sur le problème des trois corps et les équations de la
  dynamique. _Acta Mathematica_, 13, 1–270.
- Rabin, M. O., & Scott, D. (1959). Finite automata and their decision problems.
  _IBM Journal of Research and Development_, 3(2), 114–125.
  https://doi.org/10.1147/rd.32.0114
- Ranković, S., Liang, Y.-C., & Renner, R. (2015). _Quantum clocks and their
  synchronisation — the Alternate Ticks Game_. arXiv:1506.01373.
- Rideout, D. P., & Sorkin, R. D. (1999). Classical sequential growth dynamics
  for causal sets. _Physical Review D_, 61(2), 024002.
  https://doi.org/10.1103/PhysRevD.61.024002 (arXiv:gr-qc/9904062)
- Rovelli, C. (2002). Partial observables. _Physical Review D_, 65(12), 124013.
- Salecker, H., & Wigner, E. P. (1958). Quantum limitations of the measurement
  of space-time distances. _Physical Review_, 109(2), 571–577.
  https://doi.org/10.1103/PhysRev.109.571
- Shoemaker, S. (1969). Time without change. _The Journal of Philosophy_,
  66(12), 363–381. https://doi.org/10.2307/2023892
- Zermelo, E. (1896). Ueber einen Satz der Dynamik und die mechanische
  Wärmetheorie. _Annalen der Physik_, 293(3), 485–494.
  https://doi.org/10.1002/andp.18962930314
