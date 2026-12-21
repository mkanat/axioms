# Checking The Cost of Knowing What Must Be True

The [paper](../the_cost_of_knowing_what_must_be_true.md) asks whether a
designated subject must favor A in every completion of a book. The answer to the
complexity question is open. Two of the checked results in
[Book.lean](Knowing/Book.lean) are

```lean
theorem forced_iff_p : P = NP ↔ necessary ∈ P
theorem short_iff : NP = coNP ↔ necessary ∈ NP
```

Here `P` and `NP` are the binary language classes in
[Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/c2d681a89b291440271c18c74b1748f5053cab96/FormalConjecturesForMathlib/Computability/Complexity.lean).
The code imports the definitions. It does **not** import the open Millennium
problem declaration. `necessary` is a total Boolean function on bit strings. The
occurrence of `decide` in its definition gives the semantics. Proving a
polynomial bound for some machine computing that function would settle the
question.

## The standalone paper on SAT

[Logarithmic Membership Comparability of SAT Implies P = NP](../../comparability/one_wrong_answer_sheet.md)
uses [FormulaSAT.lean](Knowing/FormulaSAT.lean). The namespace
`Knowing.FormulaSAT` defines `sat` on binary strings and proves `spec`, which
says that the accepted strings are exactly the encodings of satisfiable 3-CNFs.

```lean
theorem comparable_iff : LogComparable sat ↔ P = NP
theorem threshold_iff : LT1 sat ↔ P = NP
```

The same file contains `FormulaSAT.five` and the generalizations
`comparable_complete`, `threshold_complete` and `five_complete` for every
many-one NP-complete binary language. The logarithmic bound uses the longest
individual string. The polynomial-time hypotheses and conclusions are machine
statements. The general time estimate for larger batches is a paper proof.

## OR and AND compression

[OR and AND Compression Without Advice](../../comparability/instance_compression.md)
uses `Knowing.Compression`. [Distillation](Knowing/Distillation.lean) gives
`or_compression` and `and_compression` for NP-hard binary languages.
[KernelCompression](Knowing/KernelCompression.lean) gives the uniform collapse
under cross-composition and polynomial compression. `sat_kernel` uses the
ordinary binary 3-SAT language. The graph application uses a published
composition and is outside the formal proof.

[LogCompression](Knowing/LogCompression.lean) proves the stronger bound
$O(t\log n)$ and [ExactCompression](Knowing/ExactCompression.lean) allows an
exact length and a recognizable domain of lists.
[LengthClasses](Knowing/LengthClasses.lean) gives a family of negative instances
at one length on which the outputs distinguish all subsets of a given size,
simultaneously for every size, assuming $\mathrm{NP}\ne\mathrm{coNP}$.
[RecoveredImages](Knowing/RecoveredImages.lean) proves the binomial lower bound.
[CollisionCollapse](Knowing/CollisionCollapse.lean) reaches
[RefutePattern](Knowing/RefutePattern.lean) with a verifier that compares two
output strings and does not decode either.

## One bit per triple for 3-SAT

[The paper](../../comparability/sat_bits.md) treats a single SAT instance.
[Knowing.SATBits](Knowing/SATBits.lean) proves `SATBits.sat_compression`. For
any natural $K$ and $N$, a deterministic polynomial-time map on
`ThreeSATInstance` preserving satisfiability with respect to an arbitrary target
language implies $\mathrm{NP}=\mathrm{coNP}$ if $(K+1)|f(F)|\le K\binom n3$ on
unsatisfiable formulas on $n\ge N$ variables.

[PackingModel](Knowing/PackingModel.lean) relates its truth value to a choice of
six digits and [PackingCollision](Knowing/PackingCollision.lean) varies every
three-element support independently. [BoardCost](Knowing/BoardCost.lean) prints
the full formula and [EvidenceCost](Knowing/EvidenceCost.lean) checks the
collision. [NegativeTables](Knowing/NegativeTables.lean) proves recovery on a
common negative core under $\mathrm{NP}\ne\mathrm{coNP}$.
[AdditiveLoss](Knowing/AdditiveLoss.lean) proves the integer-power version of
the lower bound with deficit $O_\delta(n^{5/2+\delta})$. The results on larger
clause widths and the upper bounds are paper proofs.

## One bit per edge for CLIQUE

[The paper](../../clique/edge_bits.md) and
[Knowing.CliqueBits](Knowing/CliqueBits.lean) consider an arbitrary
deterministic polynomial-time bit string compressor for CLIQUE. If
$\mathrm{NP}\ne\mathrm{coNP}$, then on arbitrarily large graphs with $v$
vertices requesting a clique of size $t$ in the range $v\le t^2\le 9v$, some NO
input has length at least $\binom v2-10v^{3/2}$.
[GraphDual](Knowing/GraphDual.lean) transfers the bound to Independent Set and
Vertex Cover.

[ProbeEdge](Knowing/ProbeEdge.lean) proves the selection of the single addressed
edge. [GraphTape](Knowing/GraphTape.lean) writes the full matrix.
[PanelSize](Knowing/PanelSize.lean) counts vertices, guards, rows and
independent bits. [NegativeGraphs](Knowing/NegativeGraphs.lean) obtains one
negative test recovering all independent choices simultaneously.
[EdgeCeiling](Knowing/EdgeCeiling.lean) bounds their number using Turán's
theorem. [SearchEdges](Knowing/SearchEdges.lean) derives $\mathrm P=\mathrm{NP}$
if a polynomial-time algorithm can print a list containing a collision on each
negative test. The oracle corollary, affine example, higher uniformities and
certificates for random graphs are paper proofs.

## Graphs without vertex names

[The paper](../../clique/unlabeled_graphs.md) gives worst-case storage and
transmission algorithms with both code sizes within a factor $1+2^{-\Omega(n)}$
of the number of graph isomorphism classes. The Lean proofs cover the main
counting steps.

- [AlternatingColor](Knowing/AlternatingColor.lean) solves the prescribed color
  equations. [ParityCorrection](Knowing/ParityCorrection.lean) changes a single
  profile bit while preserving the colors. [CellCount](Knowing/CellCount.lean)
  gives the exact number of completions after prescribing those bits.
- [ProfileChoice](Knowing/ProfileChoice.lean) and
  [ProfileBlock](Knowing/ProfileBlock.lean) give the factorial saving for sorted
  rows, including both strict and weak order.
- [PaletteCharge](Knowing/PaletteCharge.lean),
  [PaletteBound](Knowing/PaletteBound.lean) and
  [PaletteSplit](Knowing/PaletteSplit.lean) account for discarded classes in the
  message interval. [IntegerWindow](Knowing/IntegerWindow.lean) verifies
  rounding and inverse location.
- [FactorialGap](Knowing/FactorialGap.lean) bounds the number of possible
  failures of whole-bit optimality in a short interval by two.
- [FactorMasks](Knowing/FactorMasks.lean) bounds the weighted discrepancy of
  subsets of factorial ratios. [FactorHeight](Knowing/FactorHeight.lean) gives
  the estimate for two subsets in the same length interval.
  [FactorSeparation](Knowing/FactorSeparation.lean) checks separation via a
  prime unique to each interval and the finite bound on the number of subsets.
  The short-interval prime theorem, bounds on sums over prime powers and
  asymptotic conclusion are used on paper.

The construction of the orders, the efficient rank algorithms, the exceptional
code, the asymptotics and the end-to-end guarantees are paper proofs.
[The executable tests](../../clique/codec/README.md) include a separate integer
check of optimality on a finite interval.

## One hundred vertices

[The paper](../../clique/hundred_vertices.md) gives zero-error algorithms for
the 4,425-bit message and 4,426-bit storage problems. In namespace
`Knowing.Unnamed` the main results are as follows.

- [UnorderedPairs](Knowing/UnorderedPairs.lean) defines simple graphs and the
  action of vertex permutations.
  [FixedAssignments](Knowing/FixedAssignments.lean),
  [MovedPairs](Knowing/MovedPairs.lean), [MoveClasses](Knowing/MoveClasses.lean)
  and [OrbitEstimate](Knowing/OrbitEstimate.lean) bound the number of orbits.
  [GraphMessages](Knowing/GraphMessages.lean) relates that count to the two
  tasks. [HundredVertices](Knowing/HundredVertices.lean) proves `exact_message`
  and `exact_storage`, including impossibility in each direction.
- [WalkEquations](Knowing/WalkEquations.lean) proves the parity equations.
  [FreeEdges](Knowing/FreeEdges.lean) gives `complete_free` with a left inverse
  supported on the pivots, `Clean.left_inverse` for the existence of a left
  inverse, and `realized` for the computed labels.
- [ParitySum](Knowing/ParitySum.lean) sums characters over a fiber.
  [TieCount](Knowing/TieCount.lean) and
  [FailedColumn](Knowing/FailedColumn.lean) count ties and forbidden
  predictions. [WalkBudget](Knowing/WalkBudget.lean) and
  [UsableColumn](Knowing/UsableColumn.lean) justify the scaled widths for a
  whole column. [WalkTree](Knowing/WalkTree.lean) iterates the bound.
  [HundredBudget](Knowing/HundredBudget.lean) proves `enough_with_edges`, the
  integer comparison for 939 label bits and 3,486 free edges.

The existence statements from the orbit count have no efficiency guarantee. The
split-by-split rank algorithms, storage bounds and guarantees for the
[programs](../../clique/codec/README.md) are proved in the paper.

## Adaptive graph probes

[The paper](../../clique/adaptive_graphs.md) supplies the interval from 28
through 999 vertices and a uniform relative error bound of $O(n^2 2^{-n/2})$.

- [PairShifts](Knowing/PairShifts.lean) shows that a feasible prediction with
  two flipped entries can flip only a tied pair.
  [TiePrice](Knowing/TiePrice.lean) proves the one-column budget, the charge
  recurrence and the integer inequality at 28 vertices.
- [SpanningRows](Knowing/SpanningRows.lean) finds a small set controlling all
  the singleton rows. [FreshProbes](Knowing/FreshProbes.lean) proves the rank
  and pair separation guarantees of the additional probes.
  [ProbeSupply](Knowing/ProbeSupply.lean) proves that there are enough
  singletons and checks the resulting width inequality.
- [ProbeStop](Knowing/ProbeStop.lean) proves the stopping criterion and the
  existence of a new independent class indicator while more classes remain.
  [RankHistories](Knowing/RankHistories.lean) bounds the recurrence counting
  histories of a restricted basis.

The split algorithms, summations and complexity estimates are paper proofs.
[The integer sweep](../../clique/codec/check_probes.py) checks all 972 sizes
outside Lean.

## The first symmetry correction

[The paper](../../clique/graph_symmetry.md) counts fixed graphs at intermediate
steps of both algorithms. The following results are formalized.

- [SwapEdges](Knowing/SwapEdges.lean) gives a bijection from graphs fixed by a
  swap to assignments of the remaining edge bits.
  [SwapLower](Knowing/SwapLower.lean) sums the contributions from the identity
  and all transpositions. [SwapTail](Knowing/SwapTail.lean) counts the changed
  pairs incident with fixed as well as moved vertices and proves the finite
  upper estimate (3).
- [TieReserve](Knowing/TieReserve.lean) proves the reserve recurrence (12) when
  the rank can decrease by one. [TieSurvival](Knowing/TieSurvival.lean) proves
  the two conditional counts on binary affine spaces and the bound on their
  combined cost in `SwapCode.pay_counts`.

The choice of a basis of tied differences, the resulting algorithm, the
fourth-moment bound and the estimates that yield the message guarantee from 400
vertices onward are paper proofs.

## How many bits can CLIQUE forget?

[The paper](../../clique/clique_savings.md) bounds the extra savings beyond
forgetting the names of the vertices. The complete asymptotic theorems are paper
arguments. The following endpoints isolate the checked parts.

- [SignProbability](Knowing/SignProbability.lean) proves the inequality for the
  log of the rational edge weight on the whole real line.
  [PriceEdges](Knowing/PriceEdges.lean) sums it.
  [CommonShift](Knowing/CommonShift.lean),
  [ShiftCosts](Knowing/ShiftCosts.lean),
  [RayleighError](Knowing/RayleighError.lean) and
  [MeanRayleigh](Knowing/MeanRayleigh.lean) give the cost of using the same
  shift on every coordinate, with no eigengap assumption.
- [GridTable](Knowing/GridTable.lean) evaluates the central masses with
  `decide +kernel`. [GridMass](Knowing/GridMass.lean) bounds all remaining terms
  and [GridPrice](Knowing/GridPrice.lean) bounds the log cost of every symbol.
  [BestShift](Knowing/BestShift.lean) and
  [ModelSaving](Knowing/ModelSaving.lean) prove the existence of a common shift
  meeting the joint bound (2) under the initial quadratic assumptions.
  [MassRounding](Knowing/MassRounding.lean) bounds frequency rounding and
  [RangeInteger](Knowing/RangeInteger.lean) proves the decoding and product
  inequalities for the integer state. The
  [encoder](../../clique/spectral/README.md) and its running time are separate.
- [EdgeShadows](Knowing/EdgeShadows.lean) and [BigStars](Knowing/BigStars.lean)
  recover edge labels and incident stars. [AlignViews](Knowing/AlignViews.lean)
  and [OrderedProfile](Knowing/OrderedProfile.lean) show why two views agree up
  to a common permutation, and why sorting removes even that ambiguity.
  [NoProfiles](Knowing/NoProfiles.lean) counts distinct compressed strings.
- [ChargeRows](Knowing/ChargeRows.lean) and [PaidBank](Knowing/PaidBank.lean)
  charge one row per false guard. [GuardSubsets](Knowing/GuardSubsets.lean)
  limits the number of outsiders. [OrdinaryCap](Knowing/OrdinaryCap.lean) and
  [BankCoherence](Knowing/BankCoherence.lean) give the deterministic core
  bounds. [SubsetClique](Knowing/SubsetClique.lean) checks the answers in the
  PaperLib language. Given a procedure producing the required collisions,
  [ProfileCollapse](Knowing/ProfileCollapse.lean) proves the two class
  consequences.
- [DropCapacity](Knowing/DropCapacity.lean) proves the cap on every marking.
  [RetainedLayer](Knowing/RetainedLayer.lean) constructs a full clique under the
  retention conditions. [DropWords](Knowing/DropWords.lean),
  [TwoFailures](Knowing/TwoFailures.lean),
  [RetentionBudget](Knowing/RetentionBudget.lean) and
  [LayerCount](Knowing/LayerCount.lean) check the agreement, double-failure,
  size and exponent bounds for the recursion.
- [AffineScreen](Knowing/AffineScreen.lean), [TwoDraws](Knowing/TwoDraws.lean),
  [PublicCollision](Knowing/PublicCollision.lean) and
  [ScaleUnion](Knowing/ScaleUnion.lean) verify the probability bounds by finite
  counting. [PublicReplies](Knowing/PublicReplies.lean) amplifies the two
  obligations simultaneously over a finite request set.

The graph sampling estimates, the full graph-building algorithm on the machine
model and the final public-coin class implication are outside these endpoints.
The [finite tests](../experiments/README.md) also include the earlier two-bank
construction using address symbols and a variant based on shift graphs.

## Randomized compression

[How Much Can Random Errors Save on SAT and CLIQUE?](../../clique/randomized_compression.md)
uses two finite estimates. All seven files use the namespace
`Knowing.RandomCode`.

- [CodeEnergy](Knowing/CodeEnergy.lean) bounds the sum of squared sign
  imbalances in any set of tapes. [MessageTail](Knowing/MessageTail.lean) sums
  over the short messages. [DecoderGap](Knowing/DecoderGap.lean) handles
  arbitrary acceptance sets, unequal errors and fresh coins conditional on a
  source. [ScoreOverlap](Knowing/ScoreOverlap.lean) characterizes the score by
  the total number of levels supported on both sides.
- [HalfNoise](Knowing/HalfNoise.lean) proves the product inequality for
  half-independent pairs. [MissCount](Knowing/MissCount.lean) gives the
  $1/(k\rho^2)$ miss estimate using conditional pairwise moments.
  [SampledTests](Knowing/SampledTests.lean) gives a label with high overlap
  given the bounds on invalid samples, missed changes, parity correlations,
  neighborhood sizes and short messages.

The public proof protocol, asymptotics, sampling implementation, existence of
the hard families and reductions to SAT and CLIQUE are paper arguments.

## A binomial bound for sparse oracles

[The paper](../../comparability/sparse_oracles.md) studies adaptive reductions.
[ProbeClass](Knowing/ProbeClass.lean) contains the two equivalences on 3-CNF.
`Probes.Via D q k` uses one polynomial-time machine on input and history to
write the next address, one to produce the output, and one hidden set of at most
$k(n)$ positive addresses shared by all inputs of length $n$. It uses the
distinct-address normalization on all histories.

[ThinSets](Knowing/ThinSets.lean) prints subsets under the binomial bound.
[SparsePaths](Knowing/SparsePaths.lean) and
[ProbeExpansion](Knowing/ProbeExpansion.lean) prove the cancellation identity.
[SignedAtoms](Knowing/SignedAtoms.lean) constructs an integer Gram matrix for
printed lists with repetitions. [ProbeSeries](Knowing/ProbeSeries.lean) and
[ProbeKernel](Knowing/ProbeKernel.lean) check its cost and hidden norm bound.
[ProbeFamilies](Knowing/ProbeFamilies.lean) needs bounds only on the addresses
reached when the simulation withholds some positive replies.
[SparseCodes](Knowing/SparseCodes.lean) compares the cost to the number of
possible sparse transcripts when $k\le q$. The infinite oracle construction and
the quantitative bound for superpolynomial time are on paper.

## Eliminating sparse parity oracles

[The paper](../../comparability/sparse_parity.md) allows a parallel list of
binary addresses and a known flip. The namespace is `Knowing.SparseParity`.
[XorTradeoff](Knowing/XorTradeoff.lean) proves `eliminate` and `sat_price_iff`
for $(\lfloor\sqrt q\rfloor+1)\lceil\log_2(q+k+2)\rceil$ bounded by a constant
times the input logarithm. [LogParity](Knowing/LogParity.lean) states
`sat_log_iff` for logarithmically many addresses and $2^{O(\sqrt{\log n})}$
marks.

[RareParity](Knowing/RareParity.lean) finds one cheap dependence.
[ParityFrequencies](Knowing/ParityFrequencies.lean) bounds how often each
address occurs. [CheckSchedule](Knowing/CheckSchedule.lean) checks the cost of
the full list. [SparseParity](Knowing/SparseParity.lean) uses the common
low-bias family from [AcceptedSheets](Knowing/AcceptedSheets.lean).
[BalancedRows](Knowing/BalancedRows.lean) proves `linear_obstruction` and
`upper_bound` on the number of rows needed for universal rejection. The time
bound for larger budgets is on paper.

## Two-layer encoders

[How Many Wires Does Each Layer of an Encoder Need?](../../codes/two_layers.md)
uses the namespace `Knowing.Encoder`.
[XorReplacement](Knowing/XorReplacement.lean) proves `replace_adaptive` and
`replace_boolean`. The new code has length $32(n+1)$ and both maximum degrees
are bounded by $2^{41}$ times the corresponding average budgets. The code itself
may change. [ShortInputs](Knowing/ShortInputs.lean) constructs one family by
hashing, [ShortOutputs](Knowing/ShortOutputs.lean) a second by independent bits.
[LayerProfile](Knowing/LayerProfile.lean) selects the parameters that make one
of the two fit the given budgets.

[BooleanEncoder](Knowing/BooleanEncoder.lean) bounds the average input fanout
and the average output fan-in separately. There is no restriction on gate truth
tables or the positive number of outputs. For distance at least a quarter, set
$\rho=1$. [WireWindow](Knowing/WireWindow.lean) finds a scale where five
simultaneous bounds hold. [DepthTwoBound](Knowing/DepthTwoBound.lean) uses
[SparseMessage](Knowing/SparseMessage.lean) to find a collision on the remaining
gates of large fanout.

[AdaptiveEncoder](Knowing/AdaptiveEncoder.lean) replaces each output by a
decision tree with a uniform finite random seed. The cost is the average number
of distinct bits read over messages, outputs and seeds. For $n\ge 2^{8br}$,
$b,r\ge1$ and $2^{20}qK\le 2^b r^2(br)$, the theorem gives $r^2<64q$ and
$r<512K$ at distance $1/4$ and average error at most $1/64$.
[ReadCertificates](Knowing/ReadCertificates.lean) needs only a common
conflicting read for any two different replies.
[VariableReads](Knowing/VariableReads.lean) translates the sparse messages by a
uniform string before comparing the prices of the reads on each run.

## Logarithmic queries to sparse sets

[The paper](../../comparability/logarithmic_queries.md) allows polynomially many
marked addresses and repeated questions.
[SparseEquality](Knowing/SparseEquality.lean) states `RoundProof.sat` with
conclusion NP $=$ coNP and `RoundProof.collapse` for any language to which
`Book.counter` reduces. The program gives the next address on any history and
the final output. The tables need no effectiveness assumption.

[RoundSupply](Knowing/RoundSupply.lean) proves existence of the tree.
[RoundCertificate](Knowing/RoundCertificate.lean) proves soundness on arbitrary
tables within the bound. [ProbeRounds](Knowing/ProbeRounds.lean) interprets the
adaptive questions. [GuessTables](Knowing/GuessTables.lean) encodes the trees.
[CheckSeparation](Knowing/CheckSeparation.lean) and
[CheckRounds](Knowing/CheckRounds.lean) check the verifier's cost.
[ColumnCost](Knowing/ColumnCost.lean) compiles one projection test without
listing all labels. [RoundSizes](Knowing/RoundSizes.lean) chooses the label
length after the other parameters. [CertifiedLabel](Knowing/CertifiedLabel.lean)
constructs a certified deletion, which feeds the same list procedure as
[RefutePattern](Knowing/RefutePattern.lean).

## Decision trees on sparse tables

[The paper](../../comparability/sparse_decision_trees.md) uses the namespace
`Knowing.Capacity`. [ReadTrees](Knowing/ReadTrees.lean) treats ordinary trees,
including repeated reads. [SparseDimension](Knowing/SparseDimension.lean) proves
`tight` by counting positive replies.
[QueryDimension](Knowing/QueryDimension.lean) proves `sharp` by bounding the
number of possible splits at each node.
[ParallelTable](Knowing/ParallelTable.lean) gives `parallel` for questions
chosen together. In [TenQueries](Knowing/TenQueries.lean), `ten_queries` checks
a finite separation using the actual number of tables at the nodes of the
adaptive tree. [ParityTable](Knowing/ParityTable.lean) proves that parities on
all hundred-bit strings fit the parallel budget in this example.

## Comparing numbers with a sparse table

[How Many Numbers Can a Sparse Table Compare?](../../comparability/sparse_thresholds.md)
uses `Knowing.Comparison`. [ComparisonBounds](Knowing/ComparisonBounds.lean)
proves both upper bounds and the binomial construction for every schedule.
[DigitCatalog](Knowing/DigitCatalog.lean) proves the digit lower bound with the
exponent from [ProbeRank](Knowing/ProbeRank.lean).

[CutLocate](Knowing/CutLocate.lean) proves `locate_complete` and `work_bound`
for a search that fixes addresses on simulated paths.
[FewMarks](Knowing/FewMarks.lean) proves `two_lists` using a second search that
tries a further mark after each failed guess. The list may include extra
positions. [ThresholdFeedback](Knowing/ThresholdFeedback.lean) checks witness
recovery, resistance to lists of corrections, and `four_queries` for the three
schedules at a common budget of 1,920 marks.

## Resolution on a fixed incidence graph

[Linear or Nearly Exponential? Resolution on Fixed Incidence Graphs](../../comparability/short_or_long_resolution.md)
uses the namespace `Knowing.PrefixProof`. In
[ProofThreshold](Knowing/ProofThreshold.lean), `short_implies_possible` takes
$r=d+2$, $p>8r^2+1$, $3a<p^d$ and a semantic clause refutation with at most
$2^a$ distinct derived clauses. It concludes that a single assignment satisfies
every enabled source clause. Under the same input projection hypothesis,
`wide_derived` guarantees a derived clause of width at least $p^d$ whenever the
source is unsatisfiable, regardless of proof length. The same file checks the
eight-variable enforcer.

- [ThickGrid](Knowing/ThickGrid.lean) and [LayerGrid](Knowing/LayerGrid.lean)
  prove expansion for the actual layered graph.
- [SupportMatching](Knowing/SupportMatching.lean),
  [PrefixExtension](Knowing/PrefixExtension.lean) and
  [LocalInference](Knowing/LocalInference.lean) prove existence of small
  supports with fresh matched children, extension of their states and
  preservation under sound two-premise inferences.
- [PairedRestriction](Knowing/PairedRestriction.lean) bounds the chance a line
  still needs many rows and derives the finite length inequality.
- [PrefixWires](Knowing/PrefixWires.lean),
  [ChoiceClauses](Knowing/ChoiceClauses.lean) and
  [PointerClauses](Knowing/PointerClauses.lean) check all forms of input clause.
  [PrefixGap](Knowing/PrefixGap.lean) gives the substitution rule and assembles
  the lower bound.

The ordered upper bound, the construction of the bounded-occurrence substitution
and of the switch pairs, running times and asymptotic estimates are paper
proofs. The [experiments](../experiments/check_prefix_proofs.py) generate and
check small instances.

## Small unsatisfiable cores

[How Hard Is It to Find a Small Contradiction?](../../comparability/small_unsatisfiable_cores.md)
uses `Knowing.CoreGap`. The finite lower bound has three parts.

- [SliceAtRoot](Knowing/SliceAtRoot.lean),
  [GridSpecialization](Knowing/GridSpecialization.lean) and
  [GridInterpolation](Knowing/GridInterpolation.lean) specialize the first
  nonzero coefficient of a polynomial relation at a point outside the seed
  field. [GridExpansion](Knowing/GridExpansion.lean) and
  [PowerDigits](Knowing/PowerDigits.lean) give expansion for any choice of which
  coordinates use the second seed, assuming the degree and power conditions on
  the field entries. [AddressBook](Knowing/AddressBook.lean) assembles the roles
  at one depth. [RecoverCatalog](Knowing/RecoverCatalog.lean) covers every
  heavily obstructed key with a list of nonzero polynomials of degree below $K$.
- [ReserveClosure](Knowing/ReserveClosure.lean),
  [ReserveHall](Knowing/ReserveHall.lean) and
  [ReserveGame](Knowing/ReserveGame.lean) give the matching invariant, both
  types of request and the release rule. [RouteJoin](Knowing/RouteJoin.lean)
  finds the meeting seed. [RouteBudget](Knowing/RouteBudget.lean) checks
  numerical slack. [ReservationState](Knowing/ReservationState.lean),
  [ReservationMoves](Knowing/ReservationMoves.lean) and
  [Inspection](Knowing/Inspection.lean) prove that inspections can be extended
  and forgotten, retaining at most three reservations per location plus the
  root.
- [CoreInspections](Knowing/CoreInspections.lean) proves `no_tiny_core`.
  [CoreProofCost](Knowing/CoreProofCost.lean) proves `refutation_cost`. Given a
  stable local reading with the literal and input properties in §7, every $w$
  triples have a common model. For $w\ge3$ any sound two-premise refutation
  needs width above $w$ and at least $(4/3)^w$ distinct derived clauses.

The construction of the field entries, instantiation of the local reading with
actual clauses, ordered upper bound and polynomial-time reduction are paper
arguments. The [small tests](../experiments/check_small_cores.py) exercise the
decoder, the clauses and both methods of witness recovery.

## Shortening a given proof

[How Much Can We Shorten a Proof We Already Have?](../../comparability/shortening_a_given_proof.md)
uses the namespace `Knowing.ProofCut`.

- [ProofArms](Knowing/ProofArms.lean) proves that breaking one link permits
  projection to the data. [ProofBlock](Knowing/ProofBlock.lean) defines ordered
  trees with their input lists and checks the four-clause block.
  [ProofChain](Knowing/ProofChain.lean) constructs an ordered tree using every
  input exactly once given the path and order conditions.
  [ProofPort](Knowing/ProofPort.lean) checks the enforcer's unit proof and
  model. [ProofCopies](Knowing/ProofCopies.lean) proves the two directions of
  propagation with leaf lists under the stated edge and order hypotheses.
- [LeafCounter](Knowing/LeafCounter.lean) checks the guarded counterexample
  test, including disabled rows and simultaneous assignments.
  [MarkedCores](Knowing/MarkedCores.lean) proves the list and union results from
  local readings and a descent rule.
  [SeparateLabels](Knowing/SeparateLabels.lean) finds a separating seed under
  expansion of the additive address map.
  [SupportCover](Knowing/SupportCover.lean) verifies the effect of separation
  and the obstruction when there are more labels than slots.
- [GroupQueries](Knowing/GroupQueries.lean) proves the halving bound and group
  test. [CoreQuestions](Knowing/CoreQuestions.lean) proves
  `collapse : SavesAnswer → P = NP`. Its hypothesis supplies a polynomial-time
  simulation on binary reply strings with success under a unique projection and
  $t2^q<d$.

The complete clause construction, bounds on total multiplicities, complexity
estimates and application of the simulation result to a given oracle algorithm
are paper arguments. The [tests](../experiments/check_proof_shortening.py)
replay both forms of the supplied proof.

## Games and resolution width

[The Time Needed to Estimate Resolution Width](../../comparability/estimating_resolution_width.md)
uses the namespace `Knowing.WidthGame`.
[GameThreshold](Knowing/GameThreshold.lean) proves that for a losing start,
every refutation has a derived clause of width at least $w$ and at least
$(4/3)^w$ distinct derived clauses. The assumptions in `losing_cost` include
$5rt\le q$, $2rq w+w<t^r$, positivity, and a projection `Fits` of each input to
a clause valid on a single row and its chosen children.

- [CyclicExtension](Knowing/CyclicExtension.lean) fills a matching even when it
  contains cycles, keeping every unmatched label fixed.
- [GameBoard](Knowing/GameBoard.lean) proves safe replies, defines the label
  transition and establishes expansion after excluding the root.
- [GameSignals](Knowing/GameSignals.lean) verifies the paired restriction and
  the local view at an enabled row.
- [GameInputs](Knowing/GameInputs.lean) checks selected successors, the initial
  enable bit and both clauses of a split triple.
- [GameThreshold](Knowing/GameThreshold.lean) also checks the clock obstruction
  and the specialization $r=d+2$, $q=5rp$, $w=p^d$ for $p>10r^2+1$.
- [BoundedBoard](Knowing/BoundedBoard.lean) proves that 34 closed neighborhood
  steps suffice for the second construction given degree at most nine including
  the starting point and a growth factor of $21/20$ up to half the points. The
  paper deduces that hypothesis from an external spectral bound.

The machine simulation, the full translation including construction of the
projection, proof generation and complexity bounds are paper arguments. The
[tests](../experiments/check_resolution_games.py) build small examples.

## Storing formulas for later proofs

[When Does One Bit per Triple Preserve Resolution Length?](../../comparability/resolution_storage.md)
uses the namespace `Knowing.ProofCode`.

- [ResolutionLines](Knowing/ResolutionLines.lean) counts every download and
  inference with unrestricted reuse. `Proves.core` extracts an unsatisfiable
  subset of at most $(l+1)/2$ inputs from a length-$l$ refutation.
- [OppositeClauses](Knowing/OppositeClauses.lean) and
  [QueryClause](Knowing/QueryClause.lean) check `query_iff`. For formulas made
  of independently chosen all-positive and all-negative $k$-clauses, length at
  most $2k$ after falsifying one such clause decides whether it is present.
- [SimulateLines](Knowing/SimulateLines.lean) and
  [TrimLines](Knowing/TrimLines.lean) replace lines by subclauses and restrict
  derivations. [StoredProofs](Knowing/StoredProofs.lean) proves `continued` and
  `original`. A local proof certificate for each omitted clause suffices for
  both directions, including width and length after any further clauses and
  partial assignment.
- [PairCertificate](Knowing/PairCertificate.lean) proves `pair_bound` from the
  pointwise inequality. The numerical premise is checked by a separate
  [integer program](../experiments/check_signed_triples.py).

The optimization over sign choices, the polynomial-time encoding and the
asymptotic bounds are proved in the paper.

## One question about proof length

The [paper](../../comparability/proof_length_bits.md) uses
[BatchErrors](Knowing/BatchErrors.lean) for majority predictions on a list.
[AdviceFromLists](Knowing/AdviceFromLists.lean) gives a vote against arbitrary
integer weights and [ExactVotes](Knowing/ExactVotes.lean) obtains pointwise
correctness. [VerifiedTable](Knowing/VerifiedTable.lean) checks a locally
specified computation table given at least one list routine working on every
batch. [RestrictedProof](Knowing/RestrictedProof.lean) projects a refutation to
a single component. [HardPieces](Knowing/HardPieces.lean) and
[HiddenSlot](Knowing/HiddenSlot.lean) give the budget gap and a certified wrong
label from a collision, given the game projections and short derivations. The
reductions, construction costs, complexity class consequences and randomized
assembly are paper proofs.

## Sparse quantum queries

[Quadratic Simulation of Sparse Quantum Queries](../../comparability/simulating_sparse_quantum_queries.md)
uses `Knowing.SparseQueries`. The principal theorems are
[`Circuit.simulate_probability`](Knowing/SimulateProbability.lean),
[`Circuit.simulate_state`](Knowing/SimulateState.lean) and
[`Lower.hard_probability` and `Lower.hard_state`](Knowing/SparseLower.lean). The
bounds use real coordinate spaces, a controlled phase query with an optional
inactive sector and orthogonal gates. They count bit probes.

- [`Online`](Knowing/OnlineWeights.lean) specifies what is known before the next
  weights are chosen. [`ProbeLedger`](Knowing/ProbeLedger.lean) bounds the cost.
  [`SparseTail`](Knowing/SparseTail.lean) proves the adaptive probability bound
  for every row mask.
- [`CorrectedSweep`](Knowing/CorrectedSweep.lean) proves the interference
  estimate. [`StreamingPhases`](Knowing/StreamingPhases.lean) constructs the
  schedule. [`SparseProbability`](Knowing/SparseProbability.lean) derives the
  reflected amplitude from a measurement.
- [`RowSearchCircuit`](Knowing/RowSearchCircuit.lean) defines the lower-bound
  algorithm using two real lanes per row.
  [`SparsePrediction`](Knowing/SparsePrediction.lean) allows an arbitrary
  prediction fixed on each input by a small set of probes. It proves the failure
  probability by counting alternative locations for the marks. The parameter `j`
  counts iterations before the final verification probe. The distinguished
  column is `none`.

The paper explains complex coordinates, model conversions, arbitrary coin
distributions, the zero-probe estimate, the logarithmic corollary and the
short-row obstruction. The Lean results concern finite query algorithms.

## Exact quantum advice thresholds

[When Any Improvement Requires One More Qubit](../../comparability/one_qubit_short.md)
uses the namespace `Knowing.AffineAdvice`.

- [AdviceMeasurement](Knowing/AdviceMeasurement.lean) turns an isometry and a
  bit measurement into a Hermitian contraction.
  [AffineBound](Knowing/AffineBound.lean) and
  [AdviceSlopes](Knowing/AdviceSlopes.lean) choose a hard target by two traces.
  [AdvicePadding](Knowing/AdvicePadding.lean) handles unused inputs.
- [AdviceHadamard](Knowing/AdviceHadamard.lean) gives the first decoder.
  [AdviceDiagonal](Knowing/AdviceDiagonal.lean) constructs the sequence of
  affine labels against arbitrary countable lists of finite experiments.
- [ThirdTable](Knowing/ThirdTable.lean) and
  [ThirdValues](Knowing/ThirdValues.lean) check the integer identities for all
  72 states and 64 inputs in the kernel.
  [ThirdObservable](Knowing/ThirdObservable.lean) and
  [ThirdDensity](Knowing/ThirdDensity.lean) prove the normalized complex result.
  [ThirdCode](Knowing/ThirdCode.lean) proves the sharp bound for $m\ge3$,
  [ThirdDiagonal](Knowing/ThirdDiagonal.lean) passes to a countable list, and
  [ThirdBranches](Knowing/ThirdBranches.lean) verifies the improvement on the
  three-qubit register with an extra flag.

The paper handles uniform gate synthesis, effective clocked enumeration, the
space bound and the classical comparison.

## Independent oracle questions

For
[Independent P versus NP Questions with Oracles](../../comparability/one_entry_per_length.md),
[RandomCompletion](Knowing/RandomCompletion.lean) proves conditional averaging
after revealing other entries. [OracleVisits](Knowing/OracleVisits.lean)
controls adaptive probes before a changed answer.
[HybridDistance](Knowing/HybridDistance.lean),
[HybridProbes](Knowing/HybridProbes.lean) and
[SparseSimulation](Knowing/SparseSimulation.lean) prove the finite state and
query estimates.

[AdvicePolynomial](Knowing/AdvicePolynomial.lean) proves the character
cancellation and root count. In §8, [AdviceFrame](Knowing/AdviceFrame.lean),
[AdviceTensor](Knowing/AdviceTensor.lean) and
[AdviceEnergy](Knowing/AdviceEnergy.lean) give the measurement weights and their
second moment. [QuantumAdvice](Knowing/QuantumAdvice.lean),
[AdviceCoordinates](Knowing/AdviceCoordinates.lean),
[AdviceObservables](Knowing/AdviceObservables.lean) and
[AdviceList](Knowing/AdviceList.lean) prove the dimension bound for arbitrary
real unit advice vectors and symmetric contractions, including the change of
basis. [AdviceAddresses](Knowing/AdviceAddresses.lean),
[AddressErrors](Knowing/AddressErrors.lean) and
[AdviceProbes](Knowing/AdviceProbes.lean) give the total change in probability.
[AdvisedPrediction](Knowing/AdvisedPrediction.lean) and
[AdvisedRun](Knowing/AdvisedRun.lean) combine both bounds. The last theorem
assumes reflected query paths with the specified linear maps when a row is
blank. The paper explains the circuit interpretation.

[RosserComparison](Knowing/RosserComparison.lean) proves descent for the
simultaneous proof comparison given models agreeing on standard checks.
[OracleClock](Knowing/OracleClock.lean) keeps the previous emission across gaps.
[RecurringPatterns](Knowing/RecurringPatterns.lean) proves which truth
assignments recur given the switch settings.
[ClosedPatterns](Knowing/ClosedPatterns.lean) proves existence and uniqueness of
the closed set described by a compatible tree.
[OracleDiagrams](Knowing/OracleDiagrams.lean) characterizes its implications
even for nonstandard linearly ordered times.

[FiniteOracleCuts](Knowing/FiniteOracleCuts.lean) and
[OracleLabels](Knowing/OracleLabels.lean) reduce path existence to almost
inclusion. [GatedPreorder](Knowing/GatedPreorder.lean) and
[UniversalMasks](Knowing/UniversalMasks.lean) verify the gate argument and
uniform test. The paper supplies the program implementations, fixed points,
model existence and complexity class reductions.

## Which of two proof problems is easy?

The [paper](../../comparability/independent_proof_search.md) concerns membership
in P for a fixed family. [SignChoice](Knowing/SignChoice.lean) and
[BalancedChallenge](Knowing/BalancedChallenge.lean) control squared errors
across predictors. [SelectedTables](Knowing/SelectedTables.lean) proves the
criterion for prediction on every sufficiently large table.
[VisibleEvents](Knowing/VisibleEvents.lean) and
[MachineEvents](Knowing/MachineEvents.lean) use the bounded evaluator for
mathlib's partial recursive programs. [FiniteClock](Knowing/FiniteClock.lean)
proves that a primitive recursive list of total codes gives a primitive
recursive stage test whose witness times escape every listed bound.
[ActiveSizes](Knowing/ActiveSizes.lean) and
[TwoBranches](Knowing/TwoBranches.lean) verify both branch choices and the
delayed selection of test sizes assuming arbitrarily late errors by each solver
and eventual detection. The logic of PA and ZFC, circuit and formula generation,
and time estimates are paper arguments.

## Finding short proofs from row queries

[The paper](../../comparability/finding_short_proofs.md) studies a board with
$q$ blocks, one address per block in each equation.
[HiddenRows](Knowing/HiddenRows.lean) proves `RowSearch.hidden_rows`
simultaneously for every right-hand side and all proof lengths below the bound.
[SharedProof](Knowing/SharedProof.lean) allows any sound two-parent clause
inference. [ShortRefutation](Knowing/ShortRefutation.lean) controls the rows
used in the proof. [AdaptivelyRead](Knowing/AdaptivelyRead.lean) counts
transcripts with no assumption on computation between queries.

[FindShort](Knowing/FindShort.lean) and
[OppositeRows](Knowing/OppositeRows.lean) give an upper bound in the same proof
format. [BlockRank](Knowing/BlockRank.lean) gives the exact cutoff with
unrestricted evidence. [CommonTuple](Knowing/CommonTuple.lean) checks when the
proof trees from [RoundCertificate](Knowing/RoundCertificate.lean) can certify a
wrong label.

## Linear advice for arbitrary languages

[Linear Advice from Membership Comparability](../../comparability/linear_advice.md)
uses [AdviceProgram.lean](Knowing/AdviceProgram.lean). Its theorem
`Knowing.Advice.common_advice` gives one program for both proposed bits on every
position. [AdviceTables](Knowing/AdviceTables.lean) shows why each recursive
test requires only positive evidence.
[MaskInjection](Knowing/MaskInjection.lean) and
[PanelErrors](Knowing/PanelErrors.lean) give the argument that a short list
works simultaneously. [AdviceLower](Knowing/AdviceLower.lean) proves the finite
counting lower bound. The running-time estimates and the language construction
by diagonalization are in the paper.

## The standalone paper on witness isolation

[Faster SAT Circuits from Witness Isolation](../../isolation/witness_isolation_and_sat_circuits.md)
uses the same project. The finite theorem
[`Isolation.decide_all`](Knowing/Toeplitz.lean) takes a filter and its assumed
success bound on inputs with a forced tag prefix. It gives fixed lists of
Toeplitz maps and a single threshold of votes deciding arbitrary inputs,
conditional on the encoding of the hash test.

1. [TagPrefixes](Knowing/TagPrefixes.lean) bounds the fraction of prefixes
   containing one retained tag. [TagCircuit](Knowing/TagCircuit.lean) and
   [TagSwitch](Knowing/TagSwitch.lean) replace source descriptions one at a time
   without using a witness from the changed position.
2. [HybridVotes](Knowing/HybridVotes.lean) and
   [Isolation](Knowing/Isolation.lean) turn a small difference of averages into
   a common threshold. [TagBlocks](Knowing/TagBlocks.lean) allows one block per
   digit and proves the affine identity when the digits are bits.
3. [Toeplitz](Knowing/Toeplitz.lean) applies Valiant–Vazirani with
   [pairwise independent Toeplitz hashing in Cslib Frontier](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Probability/BitString/ToeplitzHash.lean).
4. [SuccessScale](Knowing/SuccessScale.lean) checks the iteration estimates on
   both sides of Theorem 8. [ProbeCost](Knowing/ProbeCost.lean),
   [QueryBands](Knowing/QueryBands.lean) and
   [HiddenSelectors](Knowing/HiddenSelectors.lean) count adaptive transcripts
   with different costs, including the simulation of a selector by exhaustive
   search using shorter queries. The circuit-size recurrence and the actual
   oracle constructions are proved in the paper.

## Approximate shifts and multiplication

The [paper on shifts](../../shifts/approximating_a_cyclic_shift.md) uses Weak
#ETH to get a placement for any given wiring. Here we check the finite
inequalities given a suitable code, distance bounds and spectral prices. The
price and circuit hypotheses are in [ShiftBound](Knowing/ShiftBound.lean) and
[SparsePrice](Knowing/SparsePrice.lean). The use of Weak #ETH, code
construction, gate counts and asymptotic estimates are in the paper.

- [PriceTypes](Knowing/PriceTypes.lean) and [PriceBits](Knowing/PriceBits.lean)
  turn a copying estimate into a lower bound for a weighted partial matching.
  [Destinations](Knowing/Destinations.lean) sums over settings.
- [FlatErrors](Knowing/FlatErrors.lean) proves soundness of the deviation test.
  [FlatSamples](Knowing/FlatSamples.lean) and
  [FlatMatch](Knowing/FlatMatch.lean) give a common schedule and preserve many
  exact pairs. [BatchSlots](Knowing/BatchSlots.lean) proves the wiring formula
  and `batch_bound`.
- [CenterCap](Knowing/CenterCap.lean) and [PairCount](Knowing/PairCount.lean)
  allow false answers. [ClearSlice](Knowing/ClearSlice.lean) and
  [LocalSample](Knowing/LocalSample.lean) remove them by local restrictions.
  [NoisyBatch](Knowing/NoisyBatch.lean) proves `noisy_batch` starting from a
  total support bound and selected accurate pairs.
- [ProductUniform](Knowing/ProductUniform.lean) selects one rectangle.
  [ProductBoxes](Knowing/ProductBoxes.lean) and
  [ProductSlope](Knowing/ProductSlope.lean) count coincidences among the
  successful multipliers. [ProductFibers](Knowing/ProductFibers.lean) and
  [ProductWindow](Knowing/ProductWindow.lean) handle both halves of the product,
  the incoming borrow and each bit of the almost cyclic shift.
  [ProductPrice](Knowing/ProductPrice.lean) proves `product_bound` for ordinary
  integer multiplication, including lists of proposed answers. The binary
  polynomial version has a paper proof.

The full types and transitive axiom checks appear in
[KnowingAudit](KnowingAudit.lean). The paper uses base-two prices. Lean uses
natural logarithms, with the scale adjusted accordingly.

## Integer polynomials on random inputs

[Evaluating Integer Polynomials on Random Inputs](../../multiplication/polynomial_evaluation_on_random_inputs.md)
gives conditional lower bounds for Boolean circuits and multitape machines.
[PolynomialPrice](Knowing/PolynomialPrice.lean) proves the finite inequalities
`polynomial_shift_bound` and `polynomial_row_bound`.

- [StepCube](Knowing/StepCube.lean) proves the averaging lemma and finds common
  difference arguments from integer count inequalities.
  [CommonStep](Knowing/CommonStep.lean) and
  [ProductSlope](Knowing/ProductSlope.lean) give the two counts.
- [MixedSteps](Knowing/MixedSteps.lean) takes arbitrary positive steps on an
  integral polynomial. [SignedWindows](Knowing/SignedWindows.lean) tracks the
  borrow at every subtraction. [WindowTables](Knowing/WindowTables.lean) builds
  the finite tables for a prescribed multiplier from these partial answers. The
  precise input hypotheses are in `WindowOracle.Sample`.
- [UpperDigit](Knowing/UpperDigit.lean) bounds the three possible residuals.
  [MaskedProduct](Knowing/MaskedProduct.lean) translates the input, and
  [ListCompose](Knowing/ListCompose.lean) composes the resulting lists.
  [PricedLists](Knowing/PricedLists.lean) obtains a matching directly with local
  pins. [WordShift](Knowing/WordShift.lean) verifies a cyclic shift.
- [TwoTransforms](Knowing/TwoTransforms.lean) proves the Fourier identities.
  [PackedDigits](Knowing/PackedDigits.lean) implements strided transforms by
  modular integer multiplication. [WaveGrid](Knowing/WaveGrid.lean) proves the
  two-product transpose, with the packing functions and multipliers specified.
  [WavePrice](Knowing/WavePrice.lean) and [RowPrice](Knowing/RowPrice.lean)
  handle lists of answers and the price of sending whole rows.

The development starts with a univariate polynomial and a count of successful
trials. It takes suitable fields, codes and placement estimates as inputs. The
full-degree line, existence results, asymptotics, simulation of tapes, wiring
costs and passage from Weak #ETH to the placement are paper proofs.

## Negations for CLIQUE

[Near-Optimal Negation Bounds for CLIQUE](../../clique/negations_for_clique.md)
uses the namespace `Knowing.Packing`. The input has one bit for each unordered
pair. [CliquePad](Knowing/CliquePad.lean) defines correctness on all simple
graphs, so a gate reading an ordered pair can use the bit of its unordered pair.
`solves n k s b` counts $s$ gates, $b$ of them NOT. The rest are binary AND or
OR with arbitrary sharing.

- [Copies](Knowing/Copies.lean) gives Cruz's elimination argument for an OR of
  $2^b$ independent copies. [LogicLift](Knowing/LogicLift.lean) interprets
  monotone Boolean circuits as real circuits with the same gate count.
  [PositiveTable](Knowing/PositiveTable.lean) invokes
  [the verified Harnik–Raz bound](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L579).
- [CubeEdges](Knowing/CubeEdges.lean) and [CubeCount](Knowing/CubeCount.lean)
  prove the induced matching construction and its density.
  [GridCheck](Knowing/GridCheck.lean),
  [GridPolynomial](Knowing/GridPolynomial.lean) and
  [TableRows](Knowing/TableRows.lean) certify polynomial evaluations on the
  active rows. [CliqueCost](Knowing/CliqueCost.lean) combines the geometry,
  verifier and circuit bound. [CliqueLimit](Knowing/CliqueLimit.lean) proves
  `half_negations`, Theorem 1.
- [TableDraw](Knowing/TableDraw.lean) constructs the positive and repaired
  negative distributions. [Transcript](Knowing/Transcript.lean) decomposes the
  number recorded by the NOT gates, plus the circuit output, into monotone
  threshold tests. [GainStep](Knowing/GainStep.lean) sums their advantages.
  [RandomClique](Knowing/RandomClique.lean) proves the distribution bound for
  arbitrary finite mixtures. [RandomLimit](Knowing/RandomLimit.lean) gives
  `random_half`, Theorem 2, including the loss for small advantage.

The explicit dependence on a very slowly growing $k$ in §8 uses a separate paper
proof. Both formal asymptotic statements for $k=\lceil n/2\rceil$ quantify over
every fixed polynomial size exponent.

## Split symbols

[A Two-Thirds Exponent for Monotone CLIQUE](../../clique/split_symbols.md) uses
`Knowing.Packing.Split`. It uses the same input and gate conventions.

- [Horner](Knowing/Horner.lean) and [PairDomain](Knowing/PairDomain.lean) halve
  the degree and the evaluation domain. [BitMix](Knowing/BitMix.lean) and
  [FieldMix](Knowing/FieldMix.lean) implement the merge by checks on pairs of
  labels. [FourierCheck](Knowing/FourierCheck.lean) constructs the full test
  with at most $Q(1+v^2+v^3)$ roles over a field of size $Q=2^v$.
- [Halves](Knowing/Halves.lean), [CoverClique](Knowing/CoverClique.lean) and
  [FragmentSize](Knowing/FragmentSize.lean) split symbols between vertices.
  [SplitCost](Knowing/SplitCost.lean) proves Lemma 4 and the finite bounds
  `cost` and `cost_random`. [TwoThirds](Knowing/TwoThirds.lean) gives Theorem 5
  and `monotone_half`.
- [RealPull](Knowing/RealPull.lean) substitutes the input wires in Cslib
  Frontier's real circuits and proves that every gate keeps its value.
  [RealTable](Knowing/RealTable.lean) proves the bound for distributions of real
  circuits, with the threshold allowed to differ between circuits. In
  [MixedSize](Knowing/MixedSize.lean), `real_half` proves that if $n\ge2$,
  $t+2\le n$ and $2^{84}((t+2)L(n))^3\le n^2$, then more than $2^t$ gates are
  required even at acceptance gap $1/3$. Here $L(n)=2+\lfloor\log_2 n\rfloor$.
  The paper extracts $t=\Theta(n^{2/3}/\log n)$ from this finite condition.
- [CellEnds](Knowing/CellEnds.lean) recovers subsets of a minimal accepting
  input from their endpoints. [ReadCells](Knowing/ReadCells.lean) bounds
  multiplicities by polynomial interpolation.
  [CellPairs](Knowing/CellPairs.lean) and
  [VertexFloor](Knowing/VertexFloor.lean) give both inequalities of Theorem 7,
  even if the substitution may take a conjunction of any number of cells for
  each edge.

## Smaller CLIQUE queries

[Can Smaller CLIQUE Queries Compute CLIQUE?](../../clique/smaller_cliques.md)
uses `Knowing.Packing.Smaller`.

- [GateNetwork](Knowing/GateNetwork.lean) defines the available signals and the
  cost of a gate. [OracleModel](Knowing/OracleModel.lean) embeds both smaller
  ordinary CLIQUE queries and arbitrary monotone connectives of fan-in up to the
  number of positions. Each costs one gate.
- [WideCore](Knowing/WideCore.lean), [Multiplicity](Knowing/Multiplicity.lean),
  [Sprinkle](Knowing/Sprinkle.lean) and [ShortForce](Knowing/ShortForce.lean)
  prove Lemma 2, including repeated triggers and the stronger exponent $d+1$.
  [JointKey](Knowing/JointKey.lean) and [GraphKeys](Knowing/GraphKeys.lean)
  force the tests on each small set of endpoints.
  [TupleCover](Knowing/TupleCover.lean) proves Lemma 3.
  [WholeGate](Knowing/WholeGate.lean) and [GateBounds](Knowing/GateBounds.lean)
  bound both errors for one query.
- `Network.track` bounds the **union** of the exceptional events across a shared
  circuit. [LastKey](Knowing/LastKey.lean) removes the last cell of a trigger.
  [OracleGap](Knowing/OracleGap.lean), [OracleTable](Knowing/OracleTable.lean)
  and [OracleClique](Knowing/OracleClique.lean) give the distributional estimate
  of Lemma 4 and transfer it to randomized graph circuits.
- [SampleBounds](Knowing/SampleBounds.lean) checks the parameters in §6.
  [SmallerCliques](Knowing/SmallerCliques.lean) proves Lemma 5.
  [OracleTrade](Knowing/OracleTrade.lean) and
  [OracleRoot](Knowing/OracleRoot.lean) prove Theorem 1 without numerical side
  conditions on the sizes. The exact and randomized statements are `exact_price`
  and `oracle_price`. The paper converts the finite inequality to asymptotic
  notation.

[Monotone Real Circuits with Large Fan-in](../../clique/large_fan_in.md) keeps
the same polynomial table as the fan-in changes. Its declarations are in
`Knowing.Packing.Local`.

- [WeightedHit](Knowing/WeightedHit.lean) removes the multiplicity loss.
  [ConditionalCore](Knowing/ConditionalCore.lean),
  [ValueTrigger](Knowing/ValueTrigger.lean) and
  [ShortValues](Knowing/ShortValues.lean) bound the mean trigger length at
  different real thresholds. [AllInputs](Knowing/AllInputs.lean) and
  [CoreForce](Knowing/CoreForce.lean) find triggers for a whole gate.
- [Quantile](Knowing/Quantile.lean), [RealBudget](Knowing/RealBudget.lean) and
  [LocalNetwork](Knowing/LocalNetwork.lean) give simultaneous approximations.
  [NarrowDomination](Knowing/NarrowDomination.lean) controls the last threshold.
  [RealWiring](Knowing/RealWiring.lean) interprets Cslib Frontier circuits.
- [LocalTransfer](Knowing/LocalTransfer.lean) checks the probability gap for
  finite mixtures. [LocalSize](Knowing/LocalSize.lean) and
  [LocalClique](Knowing/LocalClique.lean) give the two size inequalities.
  [OneDrop](Knowing/OneDrop.lean) and [BothSigns](Knowing/BothSigns.lean)
  recover all complements with one application of $x\mapsto 1-x$ and check the
  cost of simulating an arbitrary Boolean circuit.

## Reproduction

This project uses Lean and mathlib 4.37.0. It builds its own copies of
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
modules from the sources in this repository. Their objects stay here so other
projects can use different compiler versions. [setup.sh](setup.sh) fetches the
pinned sources of Formal Conjectures,
[PaperLib](https://github.com/google-deepmind/formal-papers/tree/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib),
[Cslib](https://github.com/leanprover/cslib/tree/25276c4f91decbefca686493af028a1319b293a0)
and
[Cslib Frontier](https://github.com/cslib-community/cslib-frontier/tree/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf)
into `.lake/sources`. To reuse clean checkouts at those revisions, set
`FC_ROOT`, `PAPERLIB_ROOT`, `CSLIB_ROOT` or `FRONTIER_ROOT` to their absolute
paths before running setup. The Cslib sources supply the proofs of Forster's
theorem, Håstad's switching lemma and the monotone real circuit bound.
[stage.py](stage.py) copies the required Cslib Frontier modules to
`.lake/frontier`, adding an explicit import of
`Mathlib.Algebra.Order.Field.Basic` in `RaoEncodingStep`. The pinned checkouts
stay unchanged.

[stage.py](stage.py) prepares 21 PaperLib modules in `.lake/imports`. Seventeen
are copied unchanged, including the Cook–Levin proofs, CLIQUE and Vertex Cover.
For `NotAllEqualSAT.Defs` it selects the unary number codec. For
`NotAllEqualSAT.PolyTime` it selects the first two sections, on arithmetic and
reading unary tokens. For `StringGraph` it selects the finite graph carrier, its
encoding and injectivity proof. The selected declarations retain their original
statements and proofs. In `IndependentSet` it makes the graph import explicit.
This avoids the dependency on the separate development of topology for string
graphs.

From this directory on Linux with user systemd, run

```sh
bash setup.sh
bash check.sh cache
bash check.sh test
```

[check.sh](check.sh) sets a 6 GiB hard limit on the entire process tree,
disables swap for that group and uses one Lean worker. It checks the version
from [lean-toolchain](lean-toolchain). It uses a project-local
`.lake/toolchain/bin` if installed, otherwise the tools on the search path. The
first run needs network access unless the sources and caches are already
present. On other platforms use comparable resource limits for
`lake exe cache get Knowing.lean` followed by `lake test`.

[KnowingAudit.lean](KnowingAudit.lean) tests actual tapes including empty and
malformed ones, checks the types of the equivalences and reports their
dependencies. It checks transitive axiom dependencies of every safe definition
and theorem under `Knowing`, including private names, against `propext`,
`Classical.choice` and `Quot.sound`. The check applies to dependencies used by
these declarations. It doesn't certify every declaration in the external
repositories.

Optional kernel replay is best done one module at a time. Passing the whole
namespace can launch many simultaneous imports.

```sh
bash check.sh replay Book
```

## What the statements use

- [Geometry](Knowing/Geometry.lean) proves `permitted`, `answer_spec` and
  `realize` for a `Completion`, a relation on finite descriptions satisfying the
  space paper's
  [Rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean).
  The construction works for any finite set of subjects, including arbitrarily
  many ties. [Selectors](Knowing/Selectors.lean) proves `exact_answers`,
  `forced_iff` and `continuation_iff` with arbitrary partial pins. An unpinned
  variable and a subject who ties have different meanings.
- [Blocks](Knowing/Blocks.lean) and [Conversion](Knowing/Conversion.lean)
  convert the actual machine input and output conventions in both directions,
  including pairs of inputs and witnesses. `binary_classes` identifies the two
  binary complexity formulations. [Transfer](Knowing/Transfer.lean) connects the
  typed problem with PaperLib's
  [Cook–Levin reduction](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/Reduction.lean)
  and deals with malformed strings for any valid codec.
- [Reader](Knowing/Reader.lean) is the only use of private PaperLib
  declarations. It reuses a total decoder. [Tape](Knowing/Tape.lean) validates
  by reprinting and proves the polynomial cost of reading and checking.
  [Book](Knowing/Book.lean) implements the row format, proves the length formula
  and supplies both equivalences and NP-completeness of `counter`. The two
  languages both reject malformed strings.
- [Line](Knowing/Line.lean), [MatchBook](Knowing/MatchBook.lean) and
  [Matching](Knowing/Matching.lean) give the Boolean matching family, the
  reduction for all legal pins and the specialization to graphs.
  [Projection](Knowing/Projection.lean),
  [Restriction](Knowing/Restriction.lean), [Gates](Knowing/Gates.lean) and
  [Cover](Knowing/Cover.lean) prove the finite implication from monotone
  hardness on a smaller side to the row and column bound on inputs where no
  signal falls.
- [Trace](Knowing/Trace.lean), [Extract](Knowing/Extract.lean) and
  [CircuitCost](Knowing/CircuitCost.lean) extract three certificates at a shared
  conjunction. The cost uses a finite **set** of distinct pairs of children, so
  unfolding a gate multiple times doesn't charge it repeatedly.
  [Decomposable](Knowing/Decomposable.lean) specializes this to `dnnf`.
- [Tradeoff](Knowing/Tradeoff.lean), [Rate](Knowing/Rate.lean) and
  [Threshold](Knowing/Threshold.lean) give the finite counting bounds for
  arbitrary dictionaries. [Sharp](Knowing/Sharp.lean),
  [Escapes](Knowing/Escapes.lean) and [Repetition](Knowing/Repetition.lean) give
  the endpoint constructions and converses. These results use no external
  circuit lower bound.
- [Density](Knowing/Density.lean), [Amplify](Knowing/Amplify.lean) and
  [Width](Knowing/Width.lean) give the sampling and amplification inequalities.
  `Split.negative_width` explicitly takes a monotone size lower bound on the
  retained rows. The paper supplies it using
  [Rao's Theorem 1](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf).
  This external step and the asymptotic choice of parameters are written
  arguments.
- [Inversions](Knowing/Inversions.lean) and [Diagonal](Knowing/Diagonal.lean)
  count the NOT gates in the original circuit. `Inversions.remove` converts the
  circuit to a monotone one for a smaller square, preserving the total gate
  budget. [Counts](Knowing/Counts.lean) gives a different restriction in which
  the number of present edges selects a monotone circuit.
- [Incidence](Knowing/Incidence.lean) and
  [Multilinear](Knowing/Multilinear.lean) verify the Boolean values and exact
  coefficient extraction over any commutative ring. [One](Knowing/One.lean)
  checks uniqueness in the local exact-one constructions. The circuit layout,
  the Hamiltonian-cycle reduction and the use of the external algebraic lower
  bound are in the paper.
- [BinaryProof](Knowing/BinaryProof.lean) charges for using inputs and inferring
  any consequence of two lines. [HornTree](Knowing/HornTree.lean) and
  [HornCost](Knowing/HornCost.lean) compute the exact remaining cost on an
  acyclic Horn tree. [Prefix](Knowing/Prefix.lean) relates a saving of one line
  to satisfiability for any layout satisfying the tree conditions. The paper
  gives the actual resolution derivations and the byte-cost argument.
- [SignRow](Knowing/SignRow.lean) and [Piece](Knowing/Piece.lean) bound how many
  permutations one convex record with opposite signs can cover.
  [Crossing](Knowing/Crossing.lean) and [Packing](Knowing/Packing.lean) bound
  the number of sign patterns after normalization, using disjoint changes.
  [Tolerance](Knowing/Tolerance.lean), [Margin](Knowing/Margin.lean) and
  [TwoTests](Knowing/TwoTests.lean) prove the sharp threshold for the
  construction with two tests per target, including the prefix flags.
- [Scores](Knowing/Scores.lean) identifies the possible simultaneous replies in
  a space with the signs of real averages. [Order](Knowing/Order.lean) proves
  the path criterion at depth one. [MonotoneValue](Knowing/MonotoneValue.lean)
  verifies the depth-two reduction from circuit value, both its supplied
  completion and the signs in every completion that are forced by the gates.
- [Averages](Knowing/Averages.lean) verifies the translation of a network of
  signed leaves and averages into actual decisions for every set of activated
  outputs. [Activate](Knowing/Activate.lean) and [Offsets](Knowing/Offsets.lean)
  verify the strict linear inequalities simulating a circuit with a known total
  input weight. The bit cost of printing the networks and the complexity class
  results for the two depths are proved in the paper.

The paper also gives the general uniform simulation, algorithmic upper bounds,
resolution arguments and failure tests. The
[executable experiments](../experiments/README.md) are separate from these Lean
proofs.

## The NOT gates of one matching circuit

The finite form of Theorem 6B is
[`Inversions.lower`](Knowing/InversionBound.lean). It takes a worst-case
monotone size lower bound for separating perfect matchings from graphs without a
matching of size `q` on a smaller square. Its conclusion is `d * 2^k < 2^b`
where `b` is the number of actual NOT gates in a circuit on the large square,
`d` the number of phases and `k` the number of bits per word. The explicit size
constraints and the cost of the monotone separator are in the theorem and its
`testBudget` definition.

- [Transcript](Knowing/Transcript.lean) constructs a monotone circuit for each
  threshold of the binary number on the NOT inputs plus the output bit.
  [Stages](Knowing/Stages.lean) adds the gains over the whole sequence.
- [BlockFlow](Knowing/BlockFlow.lean) verifies both matching answers.
  [Routes](Knowing/Routes.lean) changes all blocks with the same last use
  together. [Switching](Knowing/Switching.lean) fixes independent samples
  outside a change and accounts for all copies of each sample.
- [Leading](Knowing/Leading.lean), [Turns](Knowing/Turns.lean),
  [Positions](Knowing/Positions.lean) and [Doors](Knowing/Doors.lean) locate the
  arcs that can cross the cut. [Schedule](Knowing/Schedule.lean) gives the
  actual addresses and sizes. [Single](Knowing/Single.lean) proves the cut bound
  and applies the construction to one square.
- [Votes](Knowing/Votes.lean), [Boost](Knowing/Boost.lean) and
  [Ballot](Knowing/Ballot.lean) turn a difference in acceptance frequencies into
  a threshold circuit with a gate count. [Stars](Knowing/Stars.lean) covers
  every small matching instance by a relabeling of one example.

[Rao's Theorem 1](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf)
provides the external lower bound. Section 6.12 chooses the parameters in
ordinary mathematics. Neither Rao's theorem nor an asymptotic claim is added as
an axiom to the Lean development.

## A distributional test for the number of NOT gates

For an output on a finite domain the two directions of Theorem 6C are
[`Dual.forward` and `Dual.reverse`](Knowing/Duality.lean) in
`Knowing.Inversions`. Put `M = 2^b`. The tests can be chosen anew for every
integer weighting of the yes/no pairs. The constructed circuit works on the
entire domain with exactly `b` NOT gates. The bounds include constant outputs.

- [SignedTests](Knowing/SignedTests.lean) and [Duel](Knowing/Duel.lean) extract
  two monotone lists of lengths `M` and `M-1` and prove the inequality against
  every weighting.
- [Update](Knowing/Update.lean) and [Aggregate](Knowing/Aggregate.lean) use only
  integer arithmetic to turn the responses into two lists with a simultaneous
  margin on every pair.
- [Bins](Knowing/Bins.lean) divides the second count into `M` ranges and
  constructs all thresholds of a counter. [Parity](Knowing/Parity.lean) gives
  the size of the final circuit reading the counter's low bit.

## Interpolation with a shared message

Sections 9.7–11 give two bounds for the complete grid of positive binary
clauses. A budget of $2^K$ covers separate charges for local assignments, shared
messages and a layer of Taylor subsets. The first bound also charges $n+1$. Both
models keep the grid and require recovery through degree $nR$.

- [OrderDet](Knowing/OrderDet.lean) expands a determinant row by row, finding
  one nonsingular choice with total cost at most the order of vanishing.
  [SparseLabels](Knowing/SparseLabels.lean) encodes the low-cost choices.
  [Deformation](Knowing/Deformation.lean) sums the information loss over all
  points, allowing a different set of observed positions at each.
- [MaskMoments](Knowing/MaskMoments.lean) and [Routing](Knowing/Routing.lean)
  count the fluctuations when a subset of the original bits stays at home.
  [Broadcast](Knowing/Broadcast.lean) charges each shared message once.
  [Grid](Knowing/Grid.lean) counts the crossings of the grid.
- [TaylorPrice](Knowing/TaylorPrice.lean) tests recovery on one product with
  prescribed roots and bounds the layer size. The theorem `Deform.cubic` in
  [GridCost](Knowing/GridCost.lean) gives $n^2\le 663552 K^3$.
- [Polar](Knowing/Polar.lean) takes mixed differences and verifies the
  hypothesis for affine replacements of the two inputs to each disjunction.
  [GridCut](Knowing/GridCut.lean) finds the rectangle.
  [RowCode](Knowing/RowCode.lean) and [CutMessage](Knowing/CutMessage.lean)
  compare encoding its subsets to the order of another determinant.
  [PairCostBound](Knowing/PairCostBound.lean) proves `Deform.linear`, namely
  $n\le 40K+8$. It requires one common message for the whole grid at a sample.

The counts are statements about these charges. The same formula can be counted
directly by deciding which side is all ones.

## Saving one NOT gate

A further equivalence on the actual binary machines is
[`OneLess.orientation_iff`](Knowing/Orientation.lean).

```lean
P = NP ↔ ∃ a : Decision, IsPolyTime a ∧ Orients a
```

The machine reads a book and an initial segment of strict choices. It must
return one bit compatible with a smaller circuit's counter at the specified
vertex whenever the budget is feasible and a variable remains. Its time bound
applies to **all** input pairs.

- [Parity](Knowing/Parity.lean) obtains a monotone counter from any shared
  program on monotone inputs. It also constructs a circuit by successively
  halving the range of a given counter.
- [GoodPath](Knowing/GoodPath.lean) proves `no_path_iff` for a cube of
  `2^(b+1)-1` bits. This part makes no restriction on size.
- [TwoLayers](Knowing/TwoLayers.lean) proves feasibility, the two candidate
  tests and the value that any valid counter must reveal for a unique
  satisfiable side. [Branch](Knowing/Branch.lean) uses the bit to decide
  `possible` and `forced` with arbitrary pins.
- [Extend](Knowing/Extend.lean) builds the polynomial-time verifier of prefix
  extension. [Follow](Knowing/Follow.lean) proves the running time and
  correctness of the assignment loop even if the machine gives arbitrary answers
  when both branches work.
- [Orientation](Knowing/Orientation.lean) supplies the actual row-tape
  conversions in both directions. Sections 10.7 through 10.10 of the paper give
  the polynomial bounds for printing full circuits and for converting path
  interpolants in ordinary mathematics.

## Recovering many answers together

The finite part of Theorem 15 is [`Batch.recover`](Knowing/Census.lean). Given
the feature maps of the masked questions and the hypothesis that some linear
threshold fits each map, it proves the decoder returns the set of yes indices.
The decoder uses no hidden weights. Each step of `locate` needs one existential
comparison, with `calls` bounding the total by a ceiling logarithm.
[`Batch.membership`](Knowing/Census.lean) specializes the individual answers to
the binary book tapes.

- [Columns](Knowing/Columns.lean) applies
  [Forster's theorem in Cslib Frontier](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Communication/Forster.lean)
  to rectangular sign matrices with orthogonal columns.
- [Masks](Knowing/Masks.lean) proves the greedy linear labeling is possible, and
  [Prune](Knowing/Prune.lean) proves the width bound at each stage and survival
  of the correct prefix. [Energy](Knowing/Energy.lean) gives the alternative
  test for scores with a known margin.

This first filter uses existence of a separating vector. The paper gives its
implementation using polynomial-time linear programming. The second proof below
supplies the complete class implication on binary tapes.

## One unknown threshold at each length

[ThresholdClass](Knowing/ThresholdClass.lean) proves

```lean
theorem lt1_iff : LT1 Book.counter ↔ P = NP
theorem printed_iff : PrintedTests Book.counter ↔ P = NP
```

[LT1](Knowing/LT1.lean) follows
[Buhrman, Fortnow, Hitchcock and Loff, Definition 1](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=3).
The reduction is a total polynomial-time binary function whose output length
depends only on the input length. One real threshold at each input length
decides membership. Ties count as no. The weights and thresholds are quantified
after the length and before the question.
[PrintedTests](Knowing/PrintedTests.lean) allows one bound for all lengths up to
$n$, given $n$ in unary. The proof shifts the cut strictly between the two
finite score sets and activates just one length block at a time.
`equal_of_lt1_hard` also works for any threshold language to which the
counterexample problem reduces.

The proof in §§16.6–8 has three parts.

1. [GramRows](Knowing/GramRows.lean) and
   [MissingColumn](Knowing/MissingColumn.lean) prove that the residual of a
   suitable Walsh column cannot have a positive dot product with a score vector.
   The residual vanishes on the auxiliary rows.
   [IntegerTest](Knowing/IntegerTest.lean) uses exact determinant comparisons.
   [Volume](Knowing/Volume.lean) proves that enough rows remain when the
   deletions stop. [WalshFilter](Knowing/WalshFilter.lean) combines these as
   `Table.cannot_fit`.
2. [BinaryInt](Knowing/BinaryInt.lean) and [BinaryBits](Knowing/BinaryBits.lean)
   give the signed bit representation. [BinaryAdd](Knowing/BinaryAdd.lean)
   carries two possible answers as it reads the high digits first.
   [BinaryMul](Knowing/BinaryMul.lean) and [BinarySum](Knowing/BinarySum.lean)
   prove the remaining arithmetic costs. [Bird](Knowing/Bird.lean) imports
   mathlib's proof of the division-free determinant recurrence.
   [BirdSize](Knowing/BirdSize.lean) and [BirdCost](Knowing/BirdCost.lean) give
   a tape clock including the intermediate bit lengths.
3. [DeleteCost](Knowing/DeleteCost.lean) iterates the deletion procedure and
   [TableCost](Knowing/TableCost.lean) computes a missing column.
   [WalshComparable](Knowing/WalshComparable.lean) holds the question-length
   bound fixed over all parity masks **before** choosing the size of the Walsh
   matrix. The missing column supplies the wrong label used in §16. This proof
   has no linear programming or sign-rank hypothesis.

The feature hypothesis itself remains open for SAT.

## Predicting agreement

[WalshComparable](Knowing/WalshComparable.lean) asks for one label $y$ such that
some true reply on a batch indexed by $z$ disagrees with $z\cdot y$ modulo two.
[PairScores](Knowing/PairScores.lean) permits the program to assign signed
integer weights to pairs of positions after seeing the entire batch. If its
guesses about agreement win more weight than they lose,
[PairCost](Knowing/PairCost.lean) obtains a forbidden label.

[PairMargin](Knowing/PairMargin.lean) and
[KernelClass](Knowing/KernelClass.lean) show that a polynomial margin with
computable pairwise inner products suffices.
[SparseVectors](Knowing/SparseVectors.lean) gives the vectors for counting hits
in a sparse set. [SparseVote](Knowing/SparseVote.lean) includes the cost of
computing the products and a bound uniform over the printed questions. The
program never queries the sparse set.

For `Book.counter` each of these conditions is equivalent to P $=$ NP. See
`walsh_iff`, `pairs_iff`, `kernel_iff`, `vote_iff`, `majority_iff` and
`disjunctive_iff`. We have no procedure satisfying the conditions for this
language.

## Which sheets might a quick test accept?

[Outputs](Knowing/Outputs.lean) separates the output of a verifier from the
witnesses accepted for that value. [PatternClass](Knowing/PatternClass.lean)
proves Theorem 18 for a rule $H_r(z,y)$ computable on two $r$-bit indices in
time polynomial in $r$. The service must rule out a column of this matrix on
every batch. [PatternQueries](Knowing/PatternQueries.lean) compiles one bit of a
pattern. [PatternSize](Knowing/PatternSize.lean) supplies a length cutoff that
still works after choosing the width from that cutoff.

- [SingleYes](Knowing/SingleYes.lean) uses columns of the identity. An unused
  position represents the all-no vector.
  [ChosenParity](Knowing/ChosenParity.lean) lets the program choose any nonempty
  set of questions and give their joint parity.
  [ParityClass](Knowing/ParityClass.lean) derives this service from a binary
  feature table with one fewer column than rows.
  [LinearRows](Knowing/LinearRows.lean) and
  [LinearCost](Knowing/LinearCost.lean) find a dependence in polynomial time.
- [LossTest](Knowing/LossTest.lean) uses the score condition in Theorem 19.
  [ParityScores](Knowing/ParityScores.lean) proves a strict loss using
  [ShiftRows](Knowing/ShiftRows.lean) and
  [PowerSeparation](Knowing/PowerSeparation.lean). The field element and the
  unknown coefficients have no computational role.
  [PowerAddress](Knowing/PowerAddress.lean),
  [BitMatrices](Knowing/BitMatrices.lean) and
  [PowerCost](Knowing/PowerCost.lean) give a polynomial clock on binary
  addresses, including positions much larger than the question length.
- [AllPatterns](Knowing/AllPatterns.lean) offsets the cutoff to handle
  arbitrarily large lengths. [Bias](Knowing/Bias.lean) uses all field elements
  to bound the parity bias. [FullCycle](Knowing/FullCycle.lean) justifies
  choosing the first recurrence that cycles through all nonzero vectors.
  [PrintFeedback](Knowing/PrintFeedback.lean) computes powers by following this
  cycle and proves that the chosen coefficient words give the required bias.
  [PrintFeedbackCost](Knowing/PrintFeedbackCost.lean) checks the time for
  printing the entire list, with repetitions.
  [AcceptedSheets](Knowing/AcceptedSheets.lean) checks Theorem 20. A single
  polynomial-time program chosen before the test prints the multisets. At
  arbitrarily large cutoffs a whole multiset must pass on a single batch.

```lean
theorem loss_test_iff : LossTest Book.counter ↔ P = NP
theorem accepted_iff : AcceptsSmallBias Book.counter ↔ P ≠ NP
```

## A batch with no yes answers

[Implications](Knowing/Implications.lean) checks Theorem 21. The argument allows
failure on inputs with any positive answers. Even then every successful response
must be sound. The Boolean parameter distinguishes the empty certificate from a
polynomial-length certificate. Quantifying a separate certificate for each
allowed objection is important.

```lean
theorem find_implication_iff : OneImplication false Book.counter ↔ P = NP
theorem certify_implication_iff : OneImplication true Book.counter ↔ NP = coNP
theorem all_tests_iff : HardAll false Book.counter ↔ P ≠ NP
theorem all_proofs_iff : HardAll true Book.counter ↔ NP ≠ coNP
theorem hard_tests_iff : HardLists false Book.counter ↔ P ≠ NP
theorem hard_proofs_iff : HardLists true Book.counter ↔ NP ≠ coNP
```

[AllSheets](Knowing/AllSheets.lean) and
[NegativeBatches](Knowing/NegativeBatches.lean) give Theorem 22. For logarithmic
batches every sheet can be a recurrence. For larger batches one family suffices
for the prescribed bias. [RefuteRecurrences](Knowing/RefuteRecurrences.lean)
searches all labels with a given objection.
[Objections](Knowing/Objections.lean) proves the converse by using just one
question.

The formal proof of Theorem 21 uses the more general mechanism in Theorem 22.

- [Certificates](Knowing/Certificates.lean) defines `Can cert e p R`. There are
  polynomial-time procedures for the candidate output and its acceptance. Every
  accepted run satisfies the relation R, and a run with an allowed certificate
  must exist under the promise p.
  [CertificateRows](Knowing/CertificateRows.lean),
  [CertificateTrail](Knowing/CertificateTrail.lean) and
  [CertificateLoop](Knowing/CertificateLoop.lean) collect the packets and check
  the total size and running time for adaptive uses.
- [CertificateDrop](Knowing/CertificateDrop.lean),
  [CertificatePrune](Knowing/CertificatePrune.lean) and
  [CertifiedLists](Knowing/CertifiedLists.lean) prove preservation and the width
  bound even though the verifier can refuse a reply.
  [RefutePattern](Knowing/RefutePattern.lean) uses the same one-bit compiler as
  Theorem 18.
- [CertifiedProposals](Knowing/CertifiedProposals.lean) handles count zero
  locally. [RequestedLevels](Knowing/RequestedLevels.lean) shows precisely which
  requests must be supported by the supplied certificates.
  [CheckedRestriction](Knowing/CheckedRestriction.lean) and
  [CheckedStage](Knowing/CheckedStage.lean) implement a step, including early
  termination. [CertifiedSearch](Knowing/CertifiedSearch.lean) proves
  sufficiency for arbitrary Boolean witness tests.
  [CertifiedClasses](Knowing/CertifiedClasses.lean) returns to the binary
  classes.

## Searching from a wrong answer sheet

Theorems 16 and 17 use two finite interfaces. For any encoding of circuits with
evaluation and input substitution, [`Shrink.System.search`](Knowing/Shrink.lean)
finds a satisfying assignment if given lists that include the output whenever
the projected output is unique. [`Shrink.System.compare`](Knowing/Shrink.lean)
derives the same conclusion given a procedure that excludes one simultaneous
answer to a batch of existential parity questions. The predicate `Found`
requires every returned assignment to work, and requires an assignment on every
satisfiable circuit.

1. [GreedyHash](Knowing/GreedyHash.lean) charges each pair of distinct strings
   to its last differing bit. [HashImage](Knowing/HashImage.lean) sums the
   collision count within each list, preserving multiplicities. `full` covers
   the whole label space for one large set. `majority` finds a label hitting
   more than half of a family of smaller sets.
2. [WrongReply](Knowing/WrongReply.lean) grows a list of possible outputs one
   bit at a time. Even arbitrary replies leave at most $4^m$ entries for $m$
   questions. [Canonical](Knowing/Canonical.lean) encodes a proposed set of $a$
   distinct prefixes in $ak$ bits, padding outside each prefix. The extension
   witnesses for each row are separate. The definition `Compares` requires just
   the inequality with the actual answer vector of the projected questions.
3. [Pivots](Knowing/Pivots.lean) and [Fiber](Knowing/Fiber.lean) build the table
   of pivot positions and prove both directions of the image equality for the
   selector. In Lean the number of selector bits is $r$ and each restriction has
   rank $r+1$. The paper denotes that **rank** by $r$.
4. [HitLists](Knowing/HitLists.lean) covers all proposed sets at one level.
   [PrefixCount](Knowing/PrefixCount.lean) finds the first sufficiently large
   level and proves that one of its proposals is genuine.
   [Collapse](Knowing/Collapse.lean) puts the levels together and proves one
   step of witness preservation. [Shrink](Knowing/Shrink.lean) iterates down to
   zero inputs. If the list count forces exhaustive search, the search space is
   no larger than the printed output.

## A polynomial-time machine for the entire reduction

[ComparableClass](Knowing/ComparableClass.lean) proves the equivalence

```lean
theorem comparable_iff : ComparableSAT ↔ P = NP
```

The definition [ComparableSAT](Knowing/Comparator.lean) refers to the Boolean
function `Book.counter`. Its arguments are a nonempty batch of raw binary
strings $w$ packaged by PaperLib's `encodeBitChunks`. One fixed positive integer
$c$ works for every batch. If $(|w|+2)^c ≤ 2^t$ for each of the $t$ strings, the
output is $t$ bits long and differs from the true answer sheet. The machine runs
in polynomial time on every input, even outside the promise. Since $c$ is
existential this is equivalent to an arity threshold of
$c\lceil\log_2(n+2)\rceil$ for the longest length $n$.

To audit the implication, start with [SearchCost](Knowing/SearchCost.lean). Its
`Fast.Point.exists_bits` decides whether there is **any** accepted assignment,
given polynomial access to the predicate and the input width in unary.
[ComparableClass](Knowing/ComparableClass.lean) applies it to the evaluator from
[Extend](Knowing/Extend.lean), with the tape validation from §2.

- **Machines.** [Fast](Knowing/Fast.lean) defines `E e a`. A single total
  polynomial-time machine reads the tape `e i` and returns the encoding of `a i`
  for every index `i`. Neither injectivity of the input representation nor a way
  to recognize its image is assumed. A
  [pointwise procedure](Knowing/Pointwise.lean) receives an additional argument.
  [Iteration](Knowing/Iteration.lean) requires a bound on every intermediate
  state and installs a clock even on malformed inputs.
- **Finite data.** The [chunk reader](Knowing/ChunkReader.lean),
  [array operations](Knowing/Arrays.lean),
  [normalization](Knowing/Normalize.lean),
  [finite sets](Knowing/FiniteCode.lean), [relations](Knowing/SetLogic.lean) and
  [tables](Knowing/FiniteMaps.lean) implement the encodings. The
  [power-set operation](Knowing/PowerTable.lean) requires a polynomial bound on
  the number of subsets. The order is fixed by
  [binary encodings](Knowing/Numbering.lean).
- **Parity.** [Queries](Knowing/Queries.lean) compiles an existential question
  to the actual row language. [ParityCost](Knowing/ParityCost.lean) takes a
  uniform bound over single masks and derives the logarithmic arity from it.
  [GreedyCost](Knowing/GreedyCost.lean) implements the column choices and
  [ListCost](Knowing/ListCost.lean) the shortlist. The result is
  `Fast.Small.list_unique`. [VectorList](Knowing/VectorList.lean) packages the
  result as `ListsProjections`. [ProjectCost](Knowing/ProjectCost.lean)
  specializes this to sets of prefixes with arbitrary completing witnesses.
- **Restrictions.** [GroupCost](Knowing/GroupCost.lean) trims explicit groups.
  [HitCost](Knowing/HitCost.lean) selects a label by testing only printed
  prefixes. [CoverCost](Knowing/CoverCost.lean) iterates it.
  [LevelCost](Knowing/LevelCost.lean) makes the exhaustive fallback available
  only when its size is bounded by the printed lists.
  [PivotCost](Knowing/PivotCost.lean) and [MenuCost](Knowing/MenuCost.lean)
  compute the maps, with [explicit length bounds](Knowing/MenuSize.lean).
- **Search.** [RestrictionCost](Knowing/RestrictionCost.lean) returns the
  decision or saves one bit. [MenuChain](Knowing/MenuChain.lean) stores one menu
  per continuing round. [ChainCost](Knowing/ChainCost.lean) applies the menus to
  a single assignment. [SearchStep](Knowing/SearchStep.lean) and
  [DecisionLoop](Knowing/DecisionLoop.lean) supply the invariant and clock used
  in [SearchCost](Knowing/SearchCost.lean).

## Why the logarithm matters with an oracle

Section 18 uses an oracle where every question and answer has an address. An
entry can depend on the choices at every lower level.
[Layers](Knowing/Layers.lean) bounds the number of compatible worlds after some
whole values have been revealed. This does not require any conditional
independence in the order the program reads them.

- [ProbeTree](Knowing/ProbeTree.lean) bounds the sum across adaptive branches. A
  probe can either read an entire value or try one designated value, including
  repeated guesses after a miss.
- [Tilt](Knowing/Tilt.lean) counts all truth tables on which a fixed prediction
  has a given advantage. [Advice](Knowing/Advice.lean) combines this count with
  the query bound.
- [OneLength](Knowing/OneLength.lean) allows a different clock for each
  description, with a finite bijection separating out the fixed data.
  [Shared](Knowing/Shared.lean) applies compactness to events depending on
  finitely many choices. [AllLengths](Knowing/AllLengths.lean) checks the
  simultaneous bound under the hypotheses of `Layers.Experiment`.

These are the counting lemmas for Theorem 23. The construction of a particular
oracle meeting the hypotheses and the statements about oracle complexity classes
are in the paper.

Theorem 24 uses [OneMark](Knowing/OneMark.lean). Its fixed random tape can
include all the verifier's coins in a conversation with a fixed prover. The
proof counts all the positions at which the transcript can change.

For Theorem 25 there is a separate oracle. The following finite arguments are
checked.

- [EmptyBlocks](Knowing/EmptyBlocks.lean) counts worlds in which tests with
  short certificates identify all the empty blocks. It includes both the
  counting induction for a line and the explicit family of lines.
- [Auxiliary](Knowing/Auxiliary.lean) uses
  [Cslib Frontier's switching lemma](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/DecisionTree/Switching.lean)
  to simplify a whole family of disjunctive normal forms. It bounds the
  probability of any fixed pattern on few positions after rare replacements. A
  double count over the distinct bits read on each decision tree path transfers
  this bound to adaptive queries.
- [NoAdvice](Knowing/NoAdvice.lean) combines these results for a single finite
  stage. The theorem `Auxiliary.escape` assumes that more than half of the draws
  meet the table requirements. Section 18.7 proves that premise and gives the
  argument over infinitely many stages.

## Five equivalent hypotheses

[Five](Knowing/Five.lean) gives the following conjunction.

```lean
theorem five :
    (P = NP ↔ ReducesToSelective) ∧
    (P = NP ↔ ReducesToBounded) ∧
    (P = NP ↔ FPparallel = FPlog) ∧
    (P = NP ↔ LogComparable Book.counter)
```

The common problem is the binary counterexample language. Theorems
`projections_iff` and `lists_answers_iff` also give P $=$ NP exactly when we can
list the possible unique outputs or list the possible answer sheets in
polynomial time.

- [LogWidth](Knowing/LogWidth.lean) proves the rounding argument above and
  transfers the comparator across polynomial-time many-one reductions. For any
  language hard for the counterexample problem, `equal_of_comparable_hard` needs
  only its comparator.
- [OracleClasses](Knowing/OracleClasses.lean) defines the parallel and
  logarithmically adaptive function classes with a language from NP, a final
  computation on the input and replies, and a polynomial clock on all tapes. The
  adaptive machine computes its budget from the input and can pad a short
  branch. [OracleCollapse](Knowing/OracleCollapse.lean) enumerates the
  transcripts. Containment alone implies `ListsAnswers` for each language in NP.
  In the converse direction both classes reduce to ordinary FP.
- [NarrowList](Knowing/NarrowList.lean) uses only the questions at unit vectors
  in a Walsh batch. [PaddedBatch](Knowing/PaddedBatch.lean) caps the number of
  parallel questions by a function $g$ of the raw input length. For any $g$
  computable in unary polynomial time and eventually exceeding every constant
  multiple of the logarithm, [SuperLog](Knowing/SuperLog.lean) proves
  `FPparallelUpTo g ⊆ FPlog ↔ P = NP`. The forward argument needs only a
  polynomial list for one padded function.
- [TruthTable](Knowing/TruthTable.lean) collects the target questions,
  translates each proposed sheet through every combining computation and proves
  that the correct sheet survives. The target need not be decidable.
  [Forbidden](Knowing/Forbidden.lean) rules out one pattern per subset of
  positions of a fixed positive size.
  [SmallPatterns](Knowing/SmallPatterns.lean) uses mathlib's Sauer–Shelah bound,
  [PatternCost](Knowing/PatternCost.lean) constructs the prefix families and
  [ApproxCost](Knowing/ApproxCost.lean) supplies `ListsAnswers`. A selector
  gives a forbidden pattern on two inputs.
- [VectorList](Knowing/VectorList.lean) makes one question for each bit of a
  projected output by choosing a mask of weight one. If the output is unique,
  its bits are the correct replies. Thus all routes lead to the same machine for
  the search.

The [executable checks](../experiments/check_shrink.py) test a separate
implementation that omits padding bits and stops directly at one input.
