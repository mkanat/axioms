# Experiments for The Cost of Knowing What Must Be True

The [paper](../the_cost_of_knowing_what_must_be_true.md) gives the bounds and
the [Lean project](../lean/README.md) checks the formal statements. These
programs test the definitions, try to falsify proposed bounds and record what
the example algorithms actually build.

Run from the repository root with Python 3.12 or later. The saved results used
Python 3.14.10. The first three commands use only the standard library. The next
two require the executables `cadical` and `z3`, respectively, on the search
path. The batch test uses both, the restriction test uses CaDiCaL and the Walsh
test with `--slow` uses Z3.

```sh
python3 -m complexity.knowing.experiments.check
python3 -m complexity.knowing.experiments.check --slow
python3 -m complexity.knowing.experiments.bench
python3 -m complexity.knowing.experiments.against_sat
python3 -m complexity.knowing.experiments.against_smt --slow
python3 -m complexity.knowing.experiments.check_batch --slow
python3 -m complexity.knowing.experiments.check_shrink --slow
python3 -m complexity.knowing.experiments.check_walsh --slow
python3 -m complexity.knowing.experiments.check_feedback --slow
python3 -m complexity.knowing.experiments.check_implications --slow
python3 -m complexity.knowing.experiments.check_layers
python3 -m complexity.knowing.experiments.check_grid
python3 -m complexity.knowing.experiments.check_isolation
python3 -m complexity.knowing.experiments.check_advice
python3 -m complexity.knowing.experiments.check_shifts
python3 -m complexity.knowing.experiments.check_products
python3 -m complexity.knowing.experiments.check_evaluation
python3 -m complexity.knowing.experiments.check_probes
python3 -m complexity.knowing.experiments.check_sparse_parity
python3 -m complexity.knowing.experiments.check_two_layers
python3 -m complexity.knowing.experiments.check_rounds
python3 -m complexity.knowing.experiments.check_capacity
python3 -m complexity.knowing.experiments.check_thresholds
python3 -m complexity.knowing.experiments.check_compression
python3 -m complexity.knowing.experiments.check_sat_bits
python3 -m complexity.knowing.experiments.check_containers
python3 -m complexity.knowing.experiments.check_edge_bits
python3 -m complexity.knowing.experiments.check_guard_profile
python3 -m complexity.knowing.experiments.check_retained
python3 -m complexity.knowing.experiments.check_public_filter
python3 -m complexity.knowing.experiments.check_two_banks
python3 -m complexity.knowing.experiments.check_shift_padding
python3 -m complexity.knowing.experiments.check_random_compression
python3 -m complexity.clique.spectral.check
python3 -m complexity.knowing.experiments.check_hidden_rows
python3 -m complexity.knowing.experiments.check_prefix_proofs
python3 -m complexity.knowing.experiments.check_small_cores
python3 -m complexity.knowing.experiments.check_proof_shortening
python3 -m complexity.knowing.experiments.check_resolution_games
python3 -m complexity.knowing.experiments.check_signed_triples
python3 -m complexity.knowing.experiments.check_stored_proofs
python3 -m complexity.knowing.experiments.check_proof_codes
python3 -m complexity.knowing.experiments.check_sparse_quantum
python3 -m complexity.knowing.experiments.check_recurring_cells
python3 -m complexity.knowing.experiments.check_oracle_masks
python3 -m complexity.knowing.experiments.check_quantum_advice
python3 -m complexity.knowing.experiments.check_affine_advice
python3 -m complexity.knowing.experiments.check_proof_intervals
python3 -m complexity.knowing.experiments.check_clique
python3 -m complexity.knowing.experiments.check_split
python3 -m complexity.knowing.experiments.check_queries
python3 -m complexity.knowing.experiments.check_real
```

[check_clique.py](check_clique.py) tests
[Near-Optimal Negation Bounds for CLIQUE](../../clique/negations_for_clique.md).
It enumerates the 10,752 induced matchings for dimension three and checks every
required edge and cross edge. In four small graphs it compares the families of
input bits supporting a clique with all sets obtained from direct evaluation of
the polynomials.

[check_split.py](check_split.py) tests
[A Two-Thirds Exponent for Monotone CLIQUE](../../clique/split_symbols.md). It
searches a graph with 60 roles over the field of order four for all 256 possible
choices of the split symbols, for each degree bound from zero through five. It
checks the resulting answer on all 65,536 tables at each bound. It also checks
the recursion over fields of order eight and sixteen, and counts how many
polynomial graphs go through each attainable subset of cells over fields of
order four and eight.

The test for
[Can Smaller CLIQUE Queries Compute CLIQUE?](../../clique/smaller_cliques.md) is
[check_queries.py](check_queries.py). It checks the gate interpretation on all
graphs and all monotone Boolean functions on four positions. It tests all 25,104
families of distinct nonempty labels on four objects covering every ordered
pair. A four-gate example with shared answers tests the two error directions on
all 512 tables over three symbols on three rows. The error allowance in this
example is deliberately large so that both kinds of error occur.

[check_real.py](check_real.py) accompanies
[Monotone Real Circuits with Large Fan-in](../../clique/large_fan_in.md). It
checks 210 families with multiplicities, 175 of which have repeated residuals
after conditioning. On a five-gate network it tests 210 comparisons with exact
integer probabilities and checks the errors on all 512 tables. Finally it checks
the one-decrease simulation of all input complements for every bit string of
length at most twelve. All four CLIQUE programs use only the standard library
and the common helpers.

[check_probes.py](check_probes.py) accompanies the
[sparse oracle paper](../../comparability/sparse_oracles.md). It checks 73,728
individual histories in the three-question example. In 3,216 tree and table
pairs the local cap is smaller than the number of marks. It also checks the
two-step counterexample, all 128 Walsh scores in a two-bit table example (the
trace is 1,152) and 4,225 comparisons of the numbers of possible messages. It
uses only the standard library and the common test helpers.

[check_sparse_parity.py](check_sparse_parity.py) accompanies
[Eliminating Sparse Parity Oracles](../../comparability/sparse_parity.md). It
compares 153,664 predictions to direct evaluations. In a 2,048-row test with
smaller cutoffs it verifies the weighted bound at all 768 steps. A narrower band
breaks the bound at step 22. The program also checks every nonempty parity in
the eight-row obstruction and the sixteen-row hash example. It uses the standard
library and the common test helpers.

[check_two_layers.py](check_two_layers.py) accompanies
[How Many Wires Does Each Layer of an Encoder Need?](../../codes/two_layers.md).
It enumerates 8,192 translations, 704 allocations of changed cells and 24,025
pairs of budgets. It checks both layers of two smaller encoders against their
expanded matrices on all 4,096 messages. Fixed seeds make the examples
reproducible. It uses only the standard library and the common test helpers.

[check_rounds.py](check_rounds.py) accompanies
[Logarithmic Queries to Sparse Sets](../../comparability/logarithmic_queries.md).
It separates 240 pairs of overlapping pools. For three adaptive programs it
checks certificates with 4, 36 and 256 leaves against all 24, 92 and 12 allowed
tables, respectively. Negative controls cover the group count, shared varying
addresses and incorrect leaf predictions. The program uses only the standard
library and the common test helpers.

[check_capacity.py](check_capacity.py) tests
[The VC Dimension of Decision Trees on Sparse Inputs](../../comparability/sparse_decision_trees.md).
It compares 192,192 priority assignments, computes all classifications on 246
small samples and checks 8,385 pairs of budgets. It runs the constructions on
10,312 adaptive and 1,024 parallel classifications, then checks 4,096 block
parity answers. It prints the sizes of four larger constructions without
building their tables.

[check_compression.py](check_compression.py) accompanies
[OR and AND Compression Without Advice](../../comparability/instance_compression.md).
It tries 410,112 proposed exclusions, checks identifications of subsets through
eight positions and tests 50 SAT searches. A CaDiCaL simulation gives the parity
of the two SAT answers. This satisfies the promise for OR and AND. The packet
verifier only tests equality of the two output strings after checking the
positions and classes.

[check_sat_bits.py](check_sat_bits.py) and
[check_containers.py](check_containers.py) accompany
[One Bit per Triple for 3-SAT](../../comparability/sat_bits.md). The first uses
CaDiCaL on 1,206 formulas, checks 18,200 blocks and compares 26,917 assignment
values through the block codec. It checks representatives of all 43,146
exact-width 3-CNF functions on four variables. The second uses only the standard
library and the common helpers. It replays 4,950 searches, tests the two
doubling arguments, and checks finite weight bounds on 33,792 graphs and
hypergraphs.

[check_edge_bits.py](check_edge_bits.py) accompanies
[One Bit per Edge for CLIQUE](../../clique/edge_bits.md). A bitset clique solver
passes 7,605 exhaustive comparisons. It checks 272 graph constructions for empty
and single-output cases and 256 mixed tests. Additional tests cover 224
collision witnesses, 5,694 bin profiles, 4,672 tuples of addresses, 94 integer
size bounds and 41,664 triples of codewords. The script uses only the standard
library and common helpers.

[How Many Bits Can CLIQUE Forget?](../../clique/clique_savings.md) has an
[exact spectral encoder](../../clique/spectral/README.md) with its own tests.
The following lower-bound experiments use only the standard library and common
helpers.

- [check_guard_profile.py](check_guard_profile.py) checks 76 graphs and 3,960
  positive labels, then 35 rotations with 130,200 positive labels. The alignment
  test permits one identification with a rigid data graph and fourteen with a
  symmetric one.
- [check_retained.py](check_retained.py) computes the maximum clique size on all
  1,048,576 induced subsets of a small selector. Exactly 44,976 attain the cap
  of six. Removing the anchor permits oversized cliques in thirteen of sixteen
  ternary examples.
- [check_public_filter.py](check_public_filter.py) checks 516 functions and
  204,816 combinations of map, scale and exceptional set.
- [check_two_banks.py](check_two_banks.py) exercises an earlier version with
  address symbols in 81,920 tests and 196 three-row cases.
  [check_shift_padding.py](check_shift_padding.py) checks a different filling
  construction through 396,607 erasures at width four and tries 65,536
  correlation tests. These last two scripts illustrate the intermediate
  constructions.

[check_random_compression.py](check_random_compression.py) accompanies
[How Much Can Random Errors Save on SAT and CLIQUE?](../../clique/randomized_compression.md).
It checks 512 substitutions and compares 256 clique answers and 256 3-SAT
answers with all parities of four data bits. The formula check needs CaDiCaL.
For a two-coordinate sampler it enumerates all 16,384 tapes and checks the miss
inequality for each of 65,536 subsets. It also checks all 6,561 maps of four
inputs and one coin to three messages, with 209,952 decoder comparisons.

[check_thresholds.py](check_thresholds.py) tests
[How Many Numbers Can a Sparse Table Compare?](../../comparability/sparse_thresholds.md).
It checks alternating digit tests, the four-question examples, the staircase
partition and both list algorithms. The small search compares all possible truth
tables on two addresses at each of three thresholds. A separate example runs
both algorithms on an interval of length $2^{80}$.

[check_hidden_rows.py](check_hidden_rows.py) accompanies
[Finding Short Resolution Proofs One Row at a Time](../../comparability/finding_short_proofs.md).
It checks 1,052,736 exclusions against every possible board. The
[resolution checker](resolution.py) verifies 1,157,505 proof bytes and rejects
24 changed inputs. The test also checks 13,246 leaves in the separated proofs,
4,096 oracle functions for the adaptive transcript bound, 376 minimal
obstructions, 72,431 samples for the even moments, 1,485 arrays for the
two-batch query procedure and 3,339 bounds on overlap. It keeps the proofs in
memory.

[check_prefix_proofs.py](check_prefix_proofs.py) accompanies
[Linear or Nearly Exponential? Resolution on Fixed Incidence Graphs](../../comparability/short_or_long_resolution.md).
It requires CaDiCaL for the small satisfiability checks.
[prefix_proofs.py](prefix_proofs.py) generates the formula and an ordered proof.
[regular_proofs.py](regular_proofs.py) splits variables, pads to exact triples,
fills every signed count to two and recovers the original clauses by ordered
resolution. [analyze_prefix_proofs.py](analyze_prefix_proofs.py) projects the
proof, chooses a restriction, computes matchings and recovers a source witness.
The program checks 35 ordered refutations and witness recoveries, eight
independent switches both with and without control trees, a proof with an extra
unordered derivation and 6,750 matching and support cases. It measures width,
depth and the peak clause and literal counts during depth-first replay of the
unfolded proof. It replays the proof bytes with [resolution.py](resolution.py)
and keeps them in memory. The largest proof in the test has 273,369 lines and
10,373,630 bytes.

[check_small_cores.py](check_small_cores.py) accompanies
[How Hard Is It to Find a Small Contradiction?](../../comparability/small_unsatisfiable_cores.md).
It checks [route_codes.py](route_codes.py) on 133 polynomial root sets, 1,020
mixed address expansions and 64 partially observed lists. It checks 7,200 states
of [reserve_positions.py](reserve_positions.py) by enumeration.
[route_network.py](route_network.py) and [route_formula.py](route_formula.py)
construct the physical routes and guarded clauses. The
[ordered proof generator](route_refutation.py) can recover only the cited
clauses after the four-occurrence conversion.
[route_inspection.py](route_inspection.py) recovers witnesses from clause
numbers alone or by walking backward through the proof. Small inspection
fixtures scan the requests directly. The decoder is tested separately. The roomy
control permits a complete model. In a separate capacity test 32 words must fit
in 16 rows. No proof traces are saved.

[check_proof_shortening.py](check_proof_shortening.py) accompanies
[How Much Can We Shorten a Proof We Already Have?](../../comparability/shortening_a_given_proof.md).
It needs `cadical` on the executable path. [shown_proof.py](shown_proof.py)
writes both ordered trees and checks their printed bytes, pivot order, width and
coverage. [counterexample_rows.py](counterexample_rows.py) adds the private
counterexample tests and computes the sets of marked clauses. The program checks
all 256 unions on a four-word fixture and gives a 32-word example in which two
satisfiable sets cover a contradictory one. It also tests separation on every
binary plane in the field of size 256 and the query bound for all nonempty
winning sets on up to twelve candidates. These are finite fixtures outside the
asymptotic regime.

[check_resolution_games.py](check_resolution_games.py) accompanies
[The Time Needed to Estimate Resolution Width](../../comparability/estimating_resolution_width.md).
It requires CaDiCaL. [resolution_games.py](resolution_games.py) builds the
formula from a small transition table, and [game_proofs.py](game_proofs.py)
turns winning positions into resolution proofs. The test compares the attractor
with all closed target-free sets on 1,024 two-state games, replays 1,248
refutations and checks 128 local transitions. It checks all four starts of one
game after conversion to two occurrences of each sign and compares three choices
of block size on an eight-position game. No proof files are written.

Two standard-library checks accompany
[When Does One Bit per Triple Preserve Resolution Length?](../../comparability/resolution_storage.md).
[check_signed_triples.py](check_signed_triples.py) verifies (4) by integer
arithmetic on 1,068,554 cases using the 136 rows in
[resolution_weights.py](resolution_weights.py). It also tests all 4,896 sign
choices in the lower bound. [check_stored_proofs.py](check_stored_proofs.py)
encodes and decodes all 4,096 binary formulas on three variables with two
distinct variables per clause. It uses one query per level and phase to exercise
the search on small examples. It replays 3,612 replacements and 18,720 signed
triangle proofs, including 4,680 changes of target. No solver or saved proof
traces are required.

For
[One Bit per Triple for a Single Question About Proof Length](../../comparability/proof_length_bits.md),
[check_proof_codes.py](check_proof_codes.py) uses
[proof_code_gates.py](proof_code_gates.py) to enable a game at each of two
opposite label values. It tests 64 individual bit requests and 256 parity
requests. On a hit the script replays a full resolution proof, and on a miss it
checks satisfaction of the part outside the losing games. It uses CaDiCaL and
keeps the proof lines in memory.

For
[Quadratic Simulation of Sparse Quantum Queries](../../comparability/simulating_sparse_quantum_queries.md),
[check_sparse_quantum.py](check_sparse_quantum.py) tests
[sparse_quantum.py](sparse_quantum.py) using exact rational reflections. It
covers both sweeps on 2,304 cases, the estimate without the correction, the
final-state error, discounted products for each mask, 96 search probabilities
and 1,024 changes on unqueried rows. It needs only the Python standard library.

For
[When Any Improvement Requires One More Qubit](../../comparability/one_qubit_short.md),
[check_affine_advice.py](check_affine_advice.py) checks 4,608 three-qubit
predictions by Gaussian integer arithmetic, 2,048 predictions with the flag, 64
small decoders for the trace test, and 32,705 normalized cases for the classical
advice bound. It uses only the Python standard library.

For
[Independent P versus NP Questions with Oracles](../../comparability/one_entry_per_length.md),
[check_recurring_cells.py](check_recurring_cells.py) checks all 274 nonempty
supports of up to three bits with interleaved delays, including gaps after
transient events. It compares 16,715,572 pairs of truth tables.
[check_oracle_masks.py](check_oracle_masks.py) recovers all 555 preorders on up
to four positive indices and a specified least index. It checks 32,148 first
misses and what happens when the last gate is removed. Both use the standard
library.

[check_quantum_advice.py](check_quantum_advice.py) tests §§3.2 and 8 with
rational arithmetic. It checks the advice weights, 1,296 measurement choices,
six trace tests with 4,096 closed paths each and 108 query counts with advice
that can be a superposition of block indices.

For
[Which of Two Proof Problems Is Easy?](../../comparability/independent_proof_search.md),
[check_proof_intervals.py](check_proof_intervals.py) checks
[proof_intervals.py](proof_intervals.py) on 4,096 pairs of predictors and 65,536
error schedules. It compares two sign choices for four pairs of games and two
pairs of prefix formulas. CaDiCaL checks unsatisfiability and the proof checker
replays four game proofs and twelve ordered proofs in memory. These are tests of
the finite constructions.

Two programs accompany
[the shift paper](../../shifts/approximating_a_cyclic_shift.md).
[check_shifts.py](check_shifts.py) checks 1,785 cuts of weighted partial
matchings, 41,472 reconstructions with fixed masks, 9,604 second moment samples,
all distances and rotations of a 16-word code and 1,431,324 selector addresses
including 313,672 wraps. Of 487,168 proposed answers against adversarial runs,
7,936 passed the test. Every one was within the predicted radius.

[check_products.py](check_products.py) checks 1,536 collision counts on all
subsets of three-bit multipliers, 773,512 window comparisons in 437,250 fibers
and 74,070 subtractions with 13,992 incoming borrows. For both integers and
binary polynomials it also finds suitable quadruples for 36 shift instances in
tables of successes excluding all powers of two. These randomized examples use
seed 872412. The program uses only the standard library and the common test
helpers.

[check_evaluation.py](check_evaluation.py) accompanies
[Evaluating Integer Polynomials on Random Inputs](../../multiplication/polynomial_evaluation_on_random_inputs.md).
It finds common rows in 32 cases where a quadratic or cubic evaluator can fail
at every power of two. It checks 1,440 signed calculations through degree seven,
200 compositions with all 256 pairs of masks each, and 865 transposes using two
packed integer products in 13 fields. Seed 92531 makes these tests repeatable.

The [advice check](check_advice.py) accompanies
[Linear Advice from Membership Comparability](../../comparability/linear_advice.md).
It compares the prefix procedure with all 4,096 ternary exclusion tables on four
sites, tests 84,672 effects of dropping pair exclusions, and inverts 16,256 row
erasures. All the marking rules on two rows with two words each are included.

The [isolation check](check_isolation.py) accompanies
[Faster SAT Circuits from Witness Isolation](../../isolation/witness_isolation_and_sat_circuits.md).
It checks all 65,812 tag sets on one through four bits, all 8,264 choices of
one-bit witness tables with a prefix through three bits in the tested layouts
(44,584 source changes), and the exact Toeplitz isolation bound for all 273
nonempty sets on one through three bits.

The first two commands differ only in enumeration limits. The slow variant
includes all permutations through side six for the matching networks and all
exact covers of the cycle construction through side seven. The third compares
the deterministic output with four saved logs. Pass `--write` to replace those
files and sample fresh timings.

## What can one wrong answer sheet do?

[wrong.py](wrong.py) accepts a comparator for SAT. It compiles the questions
about parity of distinct, sorted, extendible prefixes into 3-CNF. When the count
is exact the output is unique even if its individual rows have many witnesses.
[affine.py](affine.py) constructs the linear maps for both the exclusion and
coverage steps. [shrink.py](shrink.py) takes a supplier of proposed lists,
prints the selector and affine gates, appends at most one gate per old gate,
then lifts a solution back through the selectors.

[check_shrink.py](check_shrink.py) uses two separate simulations. CaDiCaL
supplies the correct vector before the fixture changes it. The constructor
receives only the changed vector. Larger tests use truth tables to simulate the
list procedure directly, including malformed strings, repeated decoys and
guesses with no valid witnesses. Both simulations can be exponential. The
results with `--slow` are

| Test                                                                  |  Cases |
| --------------------------------------------------------------------- | -----: |
| Pairs of overlapping or identical four-element sets in three bits     |  2,485 |
| Fibers checked against every input, including free suffix bits        |    504 |
| Rank-deficient matrices rejected                                      |     22 |
| Hidden strings retained over 2,496 exclusion steps                    |    384 |
| Parity clauses checked independently against existential truth        |    416 |
| Comparator calls in the four-bit example of §15.7                     |    245 |
| Assignments evaluated through ten successive restrictions in two runs | 31,488 |

The four-bit example uses two restrictions and one selector bit. The first round
has no directly verified proposal. After composition, inputs 2, 6 and 7 work.
The solver returns 7, which lifts to 9. The larger runs use the full threshold
of §15.1 with 14 input bits, testing both outcomes.

## Tests with unknown weights

[walsh.py](walsh.py) implements the integer test from §§16.6–8. Its input is the
feature table. The selected column comes with an integer dependence among the
**original** rows. The checker verifies the prescribed signs, nonzero support
and zero sum by direct multiplication. The search uses Bird's determinant
recurrence and Cramer's rule. Only the independent cross-check uses a solver.

[check_walsh.py](check_walsh.py) checks 651 determinants against the permutation
formula with `--slow`. These include all binary matrices through side three,
including the empty one, and signed examples with entries up to 81 bits. It
hides the replies to 128 batches of parity questions behind two features and
checks that the rejected label always differs from the actual one. Another 297
tables test zero, repeated, dependent and arbitrary rows. Z3 independently
confirms that no separating vector exists for the rejected column on nine of
them. The random seed is 510696.

[feedback.py](feedback.py) implements binary row elimination and the recurrence
patterns of §§16.11–13. [check_feedback.py](check_feedback.py) compares the
addressed bits to a shift register and tests rotations up to 512-bit addresses.
With `--slow` it checks 34,587 positions and 4,165 binary tables, including all
hidden weight vectors. It tries 690 hidden parity scores with 8,370 ties. The
procedure gets only an acceptance bit. The seed is 701314.

The same test uses powers in fields of orders 16 and 32 to generate two
multisets. It independently finds recurrences for them and transforms their
histograms to check every nonempty parity. The greatest even-odd count
differences are 112 on 256 sheets of length eight and 224 on 1,024 sheets of
length ten.

The function `balanced(m, b)` prints a multiset of bias at most $1/b$ using only
those integers. The tests try all 198 nonempty parities across four examples of
lengths one, three, six and seven. For widths one through four they also try
every admissible cycle and choice of feedback for each element. All 2,085
combinations pass all 63 parity checks on six positions. The tests use only the
standard library.

[check_layers.py](check_layers.py) uses dynamic programming to optimize adaptive
query strategies in §18's counting problem. The two hidden bits, one location
and two wrong sheets give 144 worlds. The second sheet excludes a value
determined by the first sheet, position and hidden bits. With zero through five
queries the maximum numbers of exactly recovered tables are 36, 48, 60, 76, 92
and 108. The first query attains the upper bound of $4/3$ on the improvement
factor.

[implications.py](implications.py) checks §17's deletion rule using either a
signed substitution into another formula or a resolution refutation. A missing
or rejected packet invalidates the run.
[check_implications.py](check_implications.py) uses only the standard library.
With `--slow` it checks the 276 functions on up to three variables and 280,011
complete paths through the search using every sound choice of deletion. The two
concrete formats gave 2,100 completed runs, including the paper's example. They
failed to supply a proof in 297 other runs, all on satisfiable inputs. The
program rejected all 32 damaged or substituted transcripts. The proof supplier
uses exhaustive enumeration and resolution, with no polynomial bound claimed.

[dual.py](dual.py) checks every Boolean function on one, two and three inputs.
It finds the minimum number of NOT gates from the least monotone counter, then
uses the weighted test of §6.13 to print an actual circuit with that budget. It
stops the voting rounds once every pair reaches the required margin. The longest
run in the 276 cases uses 749 rounds. The test also recovers both monotone lists
from each generated circuit.

[batch.py](batch.py) implements §14's masks, two prefix filters and the binary
search. [batch_tape.py](batch_tape.py) prints both kinds of questions as 3-CNF.
[check_batch.py](check_batch.py) supplies **synthetic** threshold inputs by
solving the small instances. This tests the conditional algorithm. It gives no
polynomial method to produce such inputs for SAT.

The slow run covers all 31 answer sets for batches of zero through four
questions. Every yes has multiple witnesses and every no in the synthetic
majority test is a tie. CaDiCaL checks 1,370 mask questions and 282 comparisons,
each as a formula and as a selector book. Z3 checks the linear systems. The
feasibility filter returns 119 candidates over the 31 batches and the
sum-of-squares filter returns 212. Both always recover the right set.

## Two checks on the grid argument

[check_grid.py](check_grid.py) tests §§9.7–11 with just the standard library.
Over the field of eleven elements, it goes along a line from the Boolean square
to each of the 256 tables taking two bits to two bits. It interpolates the
determinant, checks it at two extra points and checks the information loss
inequality for every set of observed outputs at every field element. It also
enumerates the Hamming code example at lengths 1, 3, 7 and 15. For lengths 1 and
3 it computes the full determinants independently of the formula.

For the rectangle in Figure 8 the common message is the XOR of the two three-bit
assignments followed by an invertible nonlinear operation. Each side knows the
assignment on its own side. The script independently computes the target sum
from singleton pairs, then decodes it in both directions, for all 512 subsets,
nine outputs and eleven samples. This gives 101,376 comparisons. A cubic mixed
term fails the required identity as expected.

## How to read a case

[books.py](books.py) numbers original targets from 1. A negative number requires
a strict preference for B. Every clause has three slots, with the final entry
repeated to fill any empty slots. For example the book below asks whether a
completion with Q negative exists for each pair of permission masks.

```python
from itertools import product
from complexity.knowing.experiments.books import Formula
from complexity.knowing.experiments.compile import symbolic

f = Formula.padded(2, [(1, -2), (-1, 2)])
circuit, work = symbolic(f, (1, 2))
for pins in product(range(4), repeat=2):
    print(pins, circuit.evaluate(pins), circuit.witness(pins))
```

Mask 1 permits negative, 2 permits positive and 3 permits both. Mask 0 is
invalid and must give a false circuit output. A witness is a bit mask of
**positive targets**, starting with bit zero for target 1. A returned witness of
zero is valid. `None` means there is no witness. On a well-formed book with
legal pins, Q is forced positive precisely when this circuit returns false.

The [circuit printer](circuit.py) uses topologically ordered records. For `n`
targets, wires 0 and 1 are constants. Wires 2 through `2n+1` give the two flags
of each target in negative, positive order. Subsequent wires are AND, OR or NOT.
Every NOT record names its one parent twice. The printer removes temporary
assignment leaves and unreachable internal gates. `Circuit.replay` derives one
value flag per wire using explicit truth-table rows. The independent truth
oracle enumerates strict assignments before trying pins.

## Logs

Each line is a JSON object. The exact input to a constructor can be recovered
from `n` and `clauses`, independently of a random seed.

- [Circuits](results/circuits.jsonl) contains 88 runs of
  [the two constructors](compile.py) and their controls. `input_bits` and
  `book_bits` are unary-formula and row-tape lengths. `pins` supplies another
  two bits per target. `order_checks` counts greedy order search separately.
  `width` is the largest working bag or temporary target scope including the
  eliminated target. Zero also denotes an inapplicable counter. `entries` counts
  table branches inspected. `peak_rows` includes both the new message and its
  parents. `checks` counts inspections in the outer algorithm. `visits` counts
  restriction and export stack pops. `attempts` equals `rewrites` plus `reuse`
  plus `created`, and `created` equals `kept` plus `discarded`. A symbolic
  `profile` records reachable internal gates, cumulative attempts and cumulative
  creations initially and after each elimination. `profile_visits` is the extra
  traversal cost of those measurements. `and_overlap` records how many AND gates
  share input flags between children and the largest such intersection.
  `live_bits` is peak logical wire storage when a wire is freed at its last use.
  It excludes the interpreter, index storage and the printer. `circuit_bytes`
  and `sha256` refer to the full compact ASCII circuit including indices.
- [Proof search](results/proofs.jsonl) records the normalized CNF and
  [resolution](resolution.py) proof bytes as a string, or a null result. It
  counts states, pairs of parents, new proposals, cache hits and peak lines. A
  successful replay counts bytes, lines and the literal slots scanned in all
  premises and conclusions. A null result from bounded completion excludes only
  the requested budget. A width cap can exclude refutations. The experiment
  never changes the proof input to the selector book.
- [Cuts](results/cuts.jsonl) records the exact rational ranks, best variable
  orders and [shortest shared circuits](cuts.py). Integer truth tables put
  assignment zero at the least significant bit. Each gate records its operator,
  two input tables and result. The cuts for the 16 relations on two targets fix
  one complete mask to 1, 2 or 3. The XOR, XNOR, mux and majority examples fix a
  single bit. The joint objective requires all these functions and the original
  output to be available at once.
- [Traces](results/traces.jsonl) records, for each permutation in lexicographic
  order, the number of repeated positive edges, distinct absent edges and
  distinct positive edges in one [accepting trace](traces.py). A local choice of
  an OR child gives an upper bound on minimum cost. [matching.py](matching.py)
  prints the full algorithm, optionally with the first-neighbor shortcut.
- [Timings](results/timing.csv) are illustrative wall-clock nanoseconds for
  parsing, building with order selection and printing, and the mean of eleven
  evaluations. Family generation, tape creation, independent solvers,
  measurement after export and witness recovery are outside the timed intervals.
  Separate unweighted operation counts are diagnostics. The paper uses bit costs
  for asymptotic claims.

## Independent checks

[check.py](check.py) tests 1,771 small formulas, 31 full selector expansions,
2,187 drawings, 113,344 circuit queries and 8,721 [implication graph](binary.py)
decisions. It exercises all four masks at each target, including auxiliary flags
in the matching examples. Other controls include
[Horn and parity algorithms](tractable.py),
[families with fresh definitions and duplicated clauses](families.py), and 2,286
comparisons between [direct tape execution and an unrolled circuit](machine.py).
[algebra.py](algebra.py) interpolates 445 small incidence systems directly from
Boolean tables. A second check enumerates exact covers, retaining
multiplicities, and compares with directed cycles.

[paths.py](paths.py) searches for bypasses in the layered graph of §6.11. The
slow run checks the cuts at all 87,380 stages through eight-bit indices. Both
runs also build 168 single matching matrices through three-bit indices and
search for augmenting paths independently of the cut calculation. The random
permutations and stars use seed 75991 plus the number of bits. These examples
test the combinatorial construction. They do not assume a monotone size bound at
those small sizes.

[prefix.py](prefix.py) generates 1,772 Horn prefixes. Each shape has a common
ending. For satisfiable inputs the suite also replays the shorter resolution
proof. [pieces.py](pieces.py) checks all 512 subsets of the nine cells in a
three-by-three square against the simultaneous crossing test. The minimum cover
has one, two or three parts for 10, 42 or 460 subsets, respectively.

[saving.py](saving.py) prints single-output circuits. The
[tests](check_saving.py) cover every one-, two- and three-input Boolean
function, including all 627 valid cuts for the one- and three-input cases up to
values on bad vertices. The slow run also checks 272 pairs of truth functions on
one or two variables, using all inputs of the resulting seven- and fifteen-input
circuits. The 40 assignment searches use an exponential oracle to choose a
candidate on promised instances. Off the promise the oracle either fails or
returns a constant circuit.

[interpolate.py](interpolate.py) tries every row of one through three
transitions with one-bit interior states and one private bit per transition. Of
65,796 rows, 12,099 are impossible. The 21,057 valid sequences of interpolants
give closed sets of good vertices. Direct assignment enumeration and path search
agree for every row.

[depth.py](depth.py) prints the strict decisions in §12 and fills in auxiliary
scores. The suite checks 20,570 signs, including zero forms and a coefficient of
251 bits. It measures distances at the actual nested midpoints using integer
coordinates. It replays 126 drawings for [circuits](activate.py) and 153 for
[matching](mass.py) through side five.

[against_sat.py](against_sat.py) uses CaDiCaL 2.2.1 and seed 1357911. The
recorded run checked 316 requests, including 108 random or planted cases, 60
matching cases, 24 parity cases, 60 one-hot universal verifier programs and 64
machine executions. For the random and planted cases it also asks the solver
about the actual paired rows with Q negative. It validates returned assignments
and treats solver timeouts or unexpected exit codes as errors.

[against_smt.py](against_smt.py) reads the names and signs in those records and
asks Z3 4.16.0 about real linear feasibility. It discards the intermediate
arithmetic and the supplied scores. The slow run checked 182 circuit requests
and 7,117 matching requests, including all 6,561 legal requests on a two-by-two
square, all 512 three-by-three graphs and false positives when the threshold is
one too small on sides one, two and three. Without `--slow` it samples instead,
using seed 735231 plus the side.

Both versions ask for a nonpositive counterexample to each of 3,031
[necessity queries](forcing.py). There are 1,677 queries on all consistent
depth-one records on three individuals up to reordering and repetition, and
1,354 on monotone circuits, including two long chains. Every solver call has a
timeout and a memory limit. Only a definite answer counts.
