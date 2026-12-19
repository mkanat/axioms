# Complexity

## What Is Minimal About Computation on a Line?

[Read the paper](minimality/what_is_minimal_about_computation.md) ·
[PDF](minimality/what_is_minimal_about_computation.pdf) ·
[TeX](minimality/what_is_minimal_about_computation.tex) ·
[Lean proofs](minimality/lean/README.md)

If a task requires a certain amount of work in
[Computation on a Line](../computation/computation_on_a_line.md), what does that
tell us about the least work **any other computer** must do?

Suppose a command creates eight individuals. If another computer counts it as
one step, what factor do we need to translate its work into the Observer's work?
Exactly eight. If we count every creation, we can preserve the entire cost
vector.

[When do individual instructions settle the question for every task?](minimality/what_is_minimal_about_computation.md#3-how-much-of-the-translator-is-necessary)
For finite instruction sets with the same visible state, the best work
multiplier across all tasks is the largest of the best multipliers for their
individual instructions. The tasks must be able to require the reply and state
that an instruction leaves behind.

[Does universality guarantee an efficient translation?](minimality/what_is_minimal_about_computation.md#5-how-much-does-universality-buy-us)
We prove a computable bound for each effective model we translate to the book on
the line. If models can give an arbitrary computable operation a price of one,
no polynomial guarantee survives, even when we can rewrite the algorithm.

## Traditional Complexity Theory Results

### Logarithmic Membership Comparability of SAT Implies P = NP

[Read the paper](comparability/one_wrong_answer_sheet.md) ·
[PDF](comparability/one_wrong_answer_sheet.pdf) ·
[TeX](comparability/one_wrong_answer_sheet.tex) ·
[Lean theorems for 3-CNF](knowing/lean/Knowing/FormulaSAT.lean) ·
[Check the proofs](knowing/lean/README.md)

Can we answer a logarithmic number of SAT questions with a guarantee that **at
least one answer is wrong**? A deterministic polynomial-time algorithm for this
task would give a deterministic polynomial-time algorithm for SAT.

The
[key step](comparability/one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment)
uses a list of guesses. If all satisfying assignments agree on a specified set
of bits, one guess must give their common value. How can we use such a list when
we don't know which guess is right or even which bits are fixed?

![Five prefixes at depth three account for six satisfying assignments. The highlighted prefix extends to assignment 8.](comparability/figures/prefixes.svg)

The paper gives a self-contained proof, derives
[five equivalent hypotheses](comparability/one_wrong_answer_sheet.md#5-five-equivalent-hypotheses)
and treats
[a single unknown linear threshold](comparability/one_wrong_answer_sheet.md#6-one-unknown-linear-threshold).
Whether the algorithm exists remains open.

### OR and AND Compression Without Advice

[Read the paper](comparability/instance_compression.md) ·
[PDF](comparability/instance_compression.pdf) ·
[TeX](comparability/instance_compression.tex) ·
[Lean proof](knowing/lean/Knowing/ExactCompression.lean) ·
[Tests](knowing/experiments/check_compression.py)

Suppose we can compress $t$ SAT instances of length $n$ into $O(t\log n)$ bits,
preserving whether any one is satisfiable. Then $\mathrm{NP}=\mathrm{coNP}$. The
same holds for preserving whether all are satisfiable. We use one deterministic
polynomial-time compressor and a polynomially bounded arity. The decoder may be
an arbitrary language.

The key is a pair of different sets with the same compressed output. Checking
the pair rules out a particular answer vector. The
[consequence for polynomial kernels](comparability/instance_compression.md#52-cross-composition)
also applies to Directed Feedback Vertex Set.

### One Bit per Triple for 3-SAT

[Read the paper](comparability/sat_bits.md) · [PDF](comparability/sat_bits.pdf)
· [TeX](comparability/sat_bits.tex) ·
[Lean proof](knowing/lean/Knowing/SATBits.lean) ·
[Tests](knowing/experiments/check_sat_bits.py)

How many bits must a polynomial-time compressor keep from one 3-CNF formula on
$n$ variables? A saving of even one percent below $\binom n3$ bits would imply
$\mathrm{NP}=\mathrm{coNP}$. The size guarantee need only hold on unsatisfiable
formulas. The decoder can be any language.

In the other direction, $\binom n3+o(n^3)$ bits suffice to preserve every
assignment, with polynomial-time encoding and decoding. The
[additive lower bound](knowing/lean/Knowing/AdditiveLoss.lean) and the
[upper bound](comparability/sat_bits.md#8-paying-for-the-double-choices) leave
different lower-order terms. The paper gives the leading term $\binom nk$ for
every fixed $k\ge3$.

### One Bit per Edge for CLIQUE

[Read the paper](clique/edge_bits.md) · [PDF](clique/edge_bits.pdf) ·
[TeX](clique/edge_bits.tex) · [Lean proof](knowing/lean/Knowing/CliqueBits.lean)
· [Tests](knowing/experiments/check_edge_bits.py)

If $\mathrm{NP}\ne\mathrm{coNP}$, a polynomial-time compressor for CLIQUE
sometimes needs at least $\binom v2-10v^{3/2}$ bits on a graph with $v$
vertices. There is a family of graphs, all with answer NO, in which that many
edges vary independently and every change gives a different compressed string.
The same length bound holds for Independent Set and Vertex Cover.

[Finding the collision](knowing/lean/Knowing/SearchEdges.lean) on each negative
test would imply $\mathrm P=\mathrm{NP}$. The paper also treats uniform
hypergraphs and connects smaller savings to the cost of certifying upper bounds
on the clique number of a random graph.

### Optimal Storage and Zero-Error Communication for Almost All Graph Sizes

[Read the paper](clique/unlabeled_graphs.md) ·
[PDF](clique/unlabeled_graphs.pdf) · [TeX](clique/unlabeled_graphs.tex) ·
[Run the algorithms](clique/codec/README.md) ·
[Lean counting lemmas](knowing/lean/README.md#graphs-without-vertex-names)

Store any graph up to a renaming of its vertices, or carry any bit string
through a graph whose vertices can be renamed in transit. At 2,048 vertices the
best possible fixed lengths are 2,076,548 bits for storage and 2,076,547 for
messages. The polynomial-time algorithms attain both counting limits for all but
$O(\log N\log\log N)$ vertex counts through $N$. The
[factorial spacing argument](clique/unlabeled_graphs.md#comparing-whole-sets-of-factorials)
controls how often rounding could cost a bit. The paper also gives a
reproducible integer check covering every size from 1,000 to 100,000,000. With
the [adaptive code](clique/adaptive_graphs.md), the two verified optima hold at
every vertex count from 28 through 100 million.

### Graph Storage and Zero-Error Communication with Walk Parities

[Read the paper](clique/hundred_vertices.md) ·
[PDF](clique/hundred_vertices.pdf) · [TeX](clique/hundred_vertices.tex) ·
[Run both algorithms](clique/codec/README.md) ·
[Lean proofs](knowing/lean/README.md#one-hundred-vertices)

Walk counts modulo two give labels that travel with vertices when they are
renamed. We can encode the labels of any graph or choose the labels and build a
graph that realizes them. Both methods come within $O(n^2 2^{-n/3})$ of the
number of graph shapes in relative terms. At 100 vertices they attain both
fixed-length limits, **4,425 bits** for messages and **4,426 bits** for storage.

### Optimal Graph Codes from 28 to 100 Million Vertices

[Read the paper](clique/adaptive_graphs.md) · [PDF](clique/adaptive_graphs.pdf)
· [TeX](clique/adaptive_graphs.tex) ·
[Run the algorithms](clique/codec/README.md#adaptive-probes) ·
[Lean proofs](knowing/lean/README.md#adaptive-graph-probes)

At 28 vertices a graph can carry 280 arbitrary bits. Storing any such graph up
to renaming takes 281 bits. Adaptive choices of which vertices to probe extend
the two optimal lengths to every size through 999. Together with the large-size
code this gives one continuous interval through 100 million vertices.

### The First Symmetry Correction in Graph Codes

[Read the paper](clique/graph_symmetry.md) · [PDF](clique/graph_symmetry.pdf) ·
[TeX](clique/graph_symmetry.tex) ·
[Run the algorithms](clique/codec/README.md#the-first-symmetry-correction) ·
[Lean proofs](knowing/lean/README.md#the-first-symmetry-correction)

Divide the number of labeled graphs by $n!$ and you undercount the shapes
because some vertices can be swapped without changing a single edge. For every
$n\ge400$ the polynomial-time sender captures more than 99.9% of the extra space
above that estimate. Transmission and worst-case storage both come within
$O(2^{-n})$ of the true count in relative terms.

### How Many Bits Can CLIQUE Forget?

[Read the paper](clique/clique_savings.md) · [PDF](clique/clique_savings.pdf) ·
[TeX](clique/clique_savings.tex) · [Run the encoder](clique/spectral/README.md)
· [Lean proofs](knowing/lean/README.md#how-many-bits-can-clique-forget)

Forgetting the names of $v$ vertices saves about $\log_2(v!)$ bits. If we only
need the answer to CLIQUE at threshold $\lceil3\sqrt v\rceil$, a polynomial-time
algorithm can save a further linear number of bits on every sufficiently large
graph. Under $\mathrm{NP}\ne\mathrm{coNP}$ this is the right order even if we
charge only for NO answers.

For $3\sqrt v\le t=o(v)$ the additional saving has order $t^2$. The proof
combines a spectral code for the upper bound with a family of graphs whose edge
settings can be recovered from answers to a collection of tests. The
[public-coin argument](clique/clique_savings.md#8-public-coins-and-smaller-thresholds)
also gives a conditional lower bound at smaller thresholds.

### How Much Can Random Errors Save on SAT and CLIQUE?

[Read the paper](clique/randomized_compression.md) ·
[PDF](clique/randomized_compression.pdf) ·
[TeX](clique/randomized_compression.tex) ·
[Lean proofs](knowing/lean/README.md#randomized-compression) ·
[Tests](knowing/experiments/check_random_compression.py)

With error at most one in three per input, a polynomial-time compressor for
3-SAT needs one bit per triple in the worst case and one third of a bit per
triple in expectation, to leading order. The same holds per possible edge for
CLIQUE at thresholds $n^\alpha\le t=o(n)$ for any fixed $\alpha>0$.

The lower bounds assume $\mathrm{NP}\not\subseteq\mathrm{coAM}$. They allow an
arbitrary decoder and charge only for NO instances. The matching expected length
comes from sending a full code one third of the time and guessing on the other
runs. The proof also covers different error rates on YES and NO instances, wider
clauses and uniform hypergraphs.

### A Binomial Bound for Sparse Oracles

[Read the paper](comparability/sparse_oracles.md) ·
[PDF](comparability/sparse_oracles.pdf) ·
[TeX](comparability/sparse_oracles.tex) ·
[Lean statements on 3-CNF](knowing/lean/Knowing/ProbeClass.lean)

Suppose a SAT solver could consult a hidden table with $k$ yes entries shared
across all inputs of a given length. It asks $q$ questions, choosing each one
after seeing the earlier answers. How much can this help when it has to write
every address?

If $\binom{q+k}{k}$ is polynomial in the input length, the table can be
eliminated and P $=$ NP follows. This includes logarithmic $q$ and $k$ together.
For $k\le q$ the paper also gives an oracle obstruction beyond that bound.

### Eliminating Sparse Parity Oracles

[Read the paper](comparability/sparse_parity.md) ·
[PDF](comparability/sparse_parity.pdf) · [TeX](comparability/sparse_parity.tex)
· [Lean theorem](knowing/lean/Knowing/XorTradeoff.lean) ·
[Finite checks](knowing/experiments/check_sparse_parity.py)

What if the program combines the answers by XOR? We can then eliminate
$O(\log n)$ parallel questions even with $2^{O(\sqrt{\log n})}$ yes entries. The
program may also flip the answer based on the input. The proof finds many parity
equations that almost always hold, whatever the marks are. A second theorem
exhibits a limit to this method using binary codes.

### Quadratic Simulation of Sparse Quantum Queries

[Read the paper](comparability/simulating_sparse_quantum_queries.md) ·
[PDF](comparability/simulating_sparse_quantum_queries.pdf) ·
[TeX](comparability/simulating_sparse_quantum_queries.tex) ·
[Lean proofs](knowing/lean/README.md#sparse-quantum-queries) ·
[Tests](knowing/experiments/check_sparse_quantum.py)

A quantum algorithm reads a table in superposition $T$ times. Each row is empty
or has one randomly placed mark. How many individual bits must a classical
computer read to estimate the quantum algorithm's acceptance probability on the
actual table?

We reduce the fifth power of $T$ to the optimal square, answering a question of
Aaronson, Ingram and Kretschmer. For sufficiently sparse tables we also give
matching bounds on the cost of accuracy and high confidence. Both bounds measure
queries, with unrestricted computation between them.

### How Many Wires Does Each Layer of an Encoder Need?

[Read the paper](codes/two_layers.md) · [PDF](codes/two_layers.pdf) ·
[TeX](codes/two_layers.tex) ·
[Lean theorem](knowing/lean/Knowing/XorReplacement.lean) ·
[Finite checks](knowing/experiments/check_two_layers.py)

Suppose the reader of each output bit of an error-correcting code can choose
which cells to read based on earlier replies. Even with randomness and a small
average error, $O(\log n)$ reads force $\Omega(\log^2 n)$ wires per input. Two
layers of XOR gates attain this pair. More generally, allowing the choice of
code to change, they can match both average budgets up to absolute factors, with
worst-case bounds and zero error.

### Logarithmic Queries to Sparse Sets

[Read the paper](comparability/logarithmic_queries.md) ·
[PDF](comparability/logarithmic_queries.pdf) ·
[TeX](comparability/logarithmic_queries.tex) ·
[Lean theorem](knowing/lean/Knowing/SparseEquality.lean) ·
[Finite checks](knowing/experiments/check_rounds.py)

Keep the logarithmic query limit and allow the table to have polynomially many
yes entries. If a program like this decides SAT, then NP $=$ coNP. To verify a
proof of unsatisfiability we can compare addresses across runs of the program.
We never have to identify the yes entries. Can we find these proofs in
polynomial time?

### The VC Dimension of Decision Trees on Sparse Inputs

[Read the paper](comparability/sparse_decision_trees.md) ·
[PDF](comparability/sparse_decision_trees.pdf) ·
[TeX](comparability/sparse_decision_trees.tex) ·
[Lean bounds](knowing/lean/Knowing/QueryDimension.lean) ·
[Finite checks](knowing/experiments/check_capacity.py)

Choose a catalog of tables. Someone colors each entry red or blue and gives us a
table without telling us which one. We know all the colors. How large can the
catalog be if ten questions must suffice to tell us the color, however the
catalog was colored?

With at most 10,240 marks per table, 10,902 entries are possible. If we have to
write all ten questions before seeing any answers, at most 1,494 are possible.
The paper proves bounds for all query and storage budgets and shows why parity
questions alone can miss the obstruction.

### How Many Numbers Can a Sparse Table Compare?

[Read the paper](comparability/sparse_thresholds.md) ·
[PDF](comparability/sparse_thresholds.pdf) ·
[TeX](comparability/sparse_thresholds.tex) ·
[Lean bounds](knowing/lean/Knowing/ComparisonBounds.lean) ·
[Finite checks](knowing/experiments/check_thresholds.py)

Mark at most 1,920 addresses to represent a number. For any number I give you,
can you tell me which is larger by asking four membership questions? Four
questions chosen together cannot handle every 52-bit number. Choose the
questions one at a time and even 105 bits are possible.

For fixed batch sizes $p_1,\ldots,p_d$, increasing the mark budget $k$ lets us
compare $\Theta(k^L)$ numbers with $L=\prod_i(1+p_i)-1$. Two algorithms list the
possible numbers without seeing any marks. The paper shows what can go wrong if
a SAT solver can learn only that two successive thresholds have the same answer.

### Finding Short Resolution Proofs One Row at a Time

[Read the paper](comparability/finding_short_proofs.md) ·
[PDF](comparability/finding_short_proofs.pdf) ·
[TeX](comparability/finding_short_proofs.tex) ·
[Lean lower bound](knowing/lean/Knowing/HiddenRows.lean) ·
[Finite checks](knowing/experiments/check_hidden_rows.py)

Which proposed answers are inconsistent with the equations in a table? We can
read any row by name. In this family, adding equations gives a contradiction
after $k-q+2$ inspections, where $q$ is the number of cells in a row and
$k=q2^q$ is the total number of cells.

Just two rows give a short resolution proof. Finding a short proof by resolution
takes $2^{(1/2+o(1))q^2}$ inspections with randomization, even allowing
unrestricted reuse of earlier lines. This bound depends on seeing the input one
row at a time.

### Linear or Nearly Exponential? Resolution on Fixed Incidence Graphs

[Read the paper](comparability/short_or_long_resolution.md) ·
[PDF](comparability/short_or_long_resolution.pdf) ·
[TeX](comparability/short_or_long_resolution.tex) ·
[Lean lower bound](knowing/lean/Knowing/ProofThreshold.lean) ·
[Proof generator and tests](knowing/experiments/check_prefix_proofs.py)

Exchange a plus and a minus on one variable. An unsatisfiable 3-CNF can stay
unsatisfiable while the length of a shortest resolution proof jumps from $O(N)$
to more than $2^{N^{1-\epsilon}}$ for any fixed $\epsilon>0$. Every variable
occurs twice with each sign.

With a family of these switches, telling the two cases apart is NP-hard even
when the entire incidence graph and a variable order are fixed at each input
size. A short proof lets us recover a satisfying assignment of the 3-SAT
instance that set the switches.

### How Hard Is It to Find a Small Contradiction?

[Read the paper](comparability/small_unsatisfiable_cores.md) ·
[PDF](comparability/small_unsatisfiable_cores.pdf) ·
[TeX](comparability/small_unsatisfiable_cores.tex) ·
[Lean lower bound](knowing/lean/Knowing/CoreProofCost.lean) ·
[Proofs and tests](knowing/experiments/check_small_cores.py)

An unsatisfiable formula on $N$ variables has a resolution proof of at most
$N^{0.01}$ bits. Just point to $N^{0.99}$ or fewer clauses that contradict one
another. A polynomial-time algorithm for this task exists exactly when
$\mathrm P=\mathrm{NP}$.

The reduction lets us recover a SAT witness from the clause numbers alone. When
the source has no solution, every set that small is satisfiable and any
resolution proof needs more than $2^{N^{0.99}}$ lines. The exponents can be any
fixed $\epsilon$ and $1-\epsilon$ with $0<\epsilon<1/2$.

### How Much Can We Shorten a Proof We Already Have?

[Read the paper](comparability/shortening_a_given_proof.md) ·
[PDF](comparability/shortening_a_given_proof.pdf) ·
[TeX](comparability/shortening_a_given_proof.tex) ·
[Lean results](knowing/lean/README.md#shortening-a-given-proof) ·
[Tests](knowing/experiments/check_proof_shortening.py)

Here is an ordered proof of a contradiction. It uses every input exactly once
and has at most four literals per line. If a proof of $N^{0.01}$ bits also
exists, finding just $N^{0.99}$ contradictory inputs or fewer in polynomial time
would give $\mathrm P=\mathrm{NP}$.

Under a promise about the number of clauses alone, the gap is
$\Sigma_2^{\mathrm P}$-complete. This gives
[hardness up to every exponent below one](comparability/shortening_a_given_proof.md#12-deleting-terms)
for deleting redundant DNF terms. We also give an exact SAT query bound for
finding a contradiction among marked groups of clauses.

### The Time Needed to Estimate Resolution Width

[Read the paper](comparability/estimating_resolution_width.md) ·
[PDF](comparability/estimating_resolution_width.pdf) ·
[TeX](comparability/estimating_resolution_width.tex) ·
[Lean proof](knowing/lean/Knowing/GameThreshold.lean) ·
[Proof generator and tests](knowing/experiments/check_resolution_games.py)

How many literals must the widest clause in a resolution proof contain? Even
distinguishing width at most $N^{1/10}$ from width above $N^{4/5}$ is
EXPTIME-complete. Searching all clauses up to the smaller width takes
$2^{O(N^{1/10}\log N)}$ time. No deterministic algorithm takes
$2^{o(N^{1/10}\log N)}$ time, even with the gap.

The
[length result](comparability/estimating_resolution_width.md#9-what-if-we-only-want-an-estimate)
also rules out a polynomial-time estimate of the shortest proof length within a
factor $2^{o(N/\log N)}$. These bounds are unconditional. The formula is always
unsatisfiable, has $N$ variables and uses each variable exactly twice with each
sign.

### When Does One Bit per Triple Preserve Resolution Length?

[Read the paper](comparability/resolution_storage.md) ·
[PDF](comparability/resolution_storage.pdf) ·
[TeX](comparability/resolution_storage.tex) ·
[Lean proofs](knowing/lean/README.md#storing-formulas-for-later-proofs) ·
[Integer certificate](knowing/experiments/check_signed_triples.py)

Store a 3-CNF now. Later someone can fix any variables and add any clauses. How
many bits keep the shortest resolution proof about as short as before?

A polynomial-time code uses **one bit per triple** up to lower-order terms if
proof length can grow by a factor of seven. Anything below seven costs at least
two bits per triple, even with unlimited computation. For clauses of width at
most $k$, the exact cutoff is $2k+1$.

### One Bit per Triple for a Single Question About Proof Length

[Read the paper](comparability/proof_length_bits.md) ·
[PDF](comparability/proof_length_bits.pdf) ·
[TeX](comparability/proof_length_bits.tex) ·
[Lean checks](knowing/lean/README.md#one-question-about-proof-length) ·
[Tests](knowing/experiments/check_proof_codes.py)

We know a 3-CNF is unsatisfiable. Can we tell someone with unlimited time
whether its shortest resolution proof has at most $2^{n^{1/10}}$ lines or more
than $2^{n^{9/10}}$? We are promised one of the two cases.

A polynomial-time sender can use $\binom n3+o(n^3)$ bits. Saving even one
percent below $\binom n3$ would give $\mathrm{NP}=\mathrm{EXP}$, hence
$\mathrm P\ne\mathrm{NP}$. The paper also gives sharp leading terms for
[random errors](comparability/proof_length_bits.md#6-randomized-encoders) under
$\mathrm{AM}\ne\mathrm{EXP}$.

### When Any Improvement Requires One More Qubit

[Read the paper](comparability/one_qubit_short.md) ·
[PDF](comparability/one_qubit_short.pdf) ·
[TeX](comparability/one_qubit_short.tex) ·
[Lean proof](knowing/lean/Knowing/ThirdCode.lean) ·
[Tests](knowing/experiments/check_affine_advice.py)

Can you reduce a quantum algorithm's error without giving it more advice? For a
computable family of parity questions, $m$ qubits give exactly two-thirds
success on every input. No uniform polynomial-time decoder can improve that by
any positive amount at all sufficiently large lengths with the same advice
budget. One more qubit suffices. The paper specifies the gate set and gives a
second exact threshold using just a Hadamard and classical reversible logic for
decoding.

### Independent P versus NP Questions with Oracles

[Read the paper](comparability/one_entry_per_length.md) ·
[PDF](comparability/one_entry_per_length.pdf) ·
[TeX](comparability/one_entry_per_length.tex) ·
[Lean checks](knowing/lean/README.md#independent-oracle-questions) ·
[Tests](knowing/experiments/check_recurring_cells.py)

Could ZFC decide one relativized P versus NP question after learning the answers
to infinitely many others? Assuming consistency, we give a family of computable
oracles for which every assignment of answers is consistent with ZFC. We also
classify which oracles can simulate which others, including what two of them can
do together.

The
[advice threshold](comparability/one_entry_per_length.md#32-how-much-advice-buys-a-prediction)
gives balanced problems where a logarithmic number of missing advice bits can be
recovered by a classical search. A shortfall growing faster than the logarithm
leaves even a quantum predictor with negligible advantage on the active lengths.

The
[comparison with ordinary SAT](comparability/one_entry_per_length.md#61-one-switch-driven-by-sat)
explains why the independence argument does not settle the original question.

### Which of Two Proof Problems Is Easy?

[Read the paper](comparability/independent_proof_search.md) ·
[PDF](comparability/independent_proof_search.pdf) ·
[TeX](comparability/independent_proof_search.tex) ·
[Lean checks](knowing/lean/README.md#which-of-two-proof-problems-is-easy) ·
[Tests](knowing/experiments/check_proof_intervals.py)

Exchange two signs on one variable. Assuming ZFC is consistent, we can construct
two families of formulas for which ZFC proves that estimating resolution width
is easy on one and EXPTIME-complete on the other, yet cannot prove which is
which. The same holds for length.

The construction deliberately encodes an independent sentence.
[Finding short proofs](comparability/independent_proof_search.md#62-a-pair-for-actual-proof-search)
has a different condition. Neither result settles whether P versus NP is
independent.

### Linear Advice from Membership Comparability

[Read the paper](comparability/linear_advice.md) ·
[PDF](comparability/linear_advice.pdf) · [TeX](comparability/linear_advice.tex)
· [Finite theorem in Lean](knowing/lean/Knowing/AdviceProgram.lean)

Suppose a program can rule out one answer sheet for every group of $k$ questions
about membership in a set. Can we verify one answer, even if the program never
tells us which entry is wrong?

For every fixed $k$, a constant number of labeled examples suffices as advice
for all inputs of a given length. A short witness can then establish either a
yes or a no. The advice and witness both take linear space. The
[row counting argument](comparability/linear_advice.md#51-a-count-of-patterns)
explains how one list of examples can handle every input.

### Faster SAT Circuits from Witness Isolation

[Read the paper](isolation/witness_isolation_and_sat_circuits.md) ·
[PDF](isolation/witness_isolation_and_sat_circuits.pdf) ·
[TeX](isolation/witness_isolation_and_sat_circuits.tex) ·
[Finite reduction in Lean](knowing/lean/Knowing/Toeplitz.lean)

Given a circuit with satisfying assignments, can a randomized procedure discard
all but one? Success of order $1/n$ is possible by guessing how many hash
equations to add, where $n$ counts input bits. What if we can do better by
reading the program?

![The same prefix can be imposed with three witness blocks or just one.](isolation/figures/slots.svg)

A polynomial-size procedure succeeding with probability $\omega(1/n)$ on all
satisfiable circuits, including long descriptions, would give
subexponential-size SAT circuits. The procedure can print arbitrary gates. With
success $c/\log L$ for any fixed $c>0$, measured in description length $L$, even
a guarantee restricted to affine solution sets would give
$\mathrm{NP}\subseteq\mathrm{P/poly}$. These are conditional bounds.
[Section 7](isolation/witness_isolation_and_sat_circuits.md#7-what-prevents-a-uniform-conclusion)
explains why getting an algorithm without advice requires more.
[Theorem 8](isolation/witness_isolation_and_sat_circuits.md#8-when-does-the-polynomial-size-implication-relativize)
determines which guarantees force the polynomial-size conclusion in every oracle
world.

### Monotone Real Circuits with Large Fan-in

[Read the paper](clique/large_fan_in.md) · [PDF](clique/large_fan_in.pdf) ·
[TeX](clique/large_fan_in.tex) ·
[Lean proof](knowing/lean/Knowing/LocalClique.lean) ·
[Finite checks](knowing/experiments/check_real.py)

Suppose one operation can compute any nondecreasing function of $N$ real
numbers. Deciding whether $N$ vertices contain a clique on half of them still
requires $2^{\Omega(N^{1/3}/\log^2 N)}$ operations, even with error $1/3$. At
polynomial size some gate needs $\Omega(N^{4/3}/\log^3 N)$ inputs.
[One decreasing operation](clique/large_fan_in.md#7-one-decreasing-operation)
suffices to simulate arbitrary Boolean circuits with linear overhead.

### Can Smaller CLIQUE Queries Compute CLIQUE?

[Read the paper](clique/smaller_cliques.md) · [PDF](clique/smaller_cliques.pdf)
· [TeX](clique/smaller_cliques.tex) ·
[Lean proof](knowing/lean/Knowing/OracleRoot.lean) ·
[Finite checks](knowing/experiments/check_queries.py)

Give a monotone circuit as many smaller CLIQUE calls as it can afford at one
gate apiece. Each answer can become an edge of later queries. For every fixed
$\varepsilon>0$, calls on at most $N^{1-\varepsilon}$ vertices still require
exponentially many gates to decide half CLIQUE on $N$ vertices, even with
bounded error. The paper proves a single size inequality for all input and query
sizes.

![Two edges give at most four endpoints. We first find a certificate for every pair of these endpoints.](clique/figures/tuples.svg)

### A Two-Thirds Exponent for Monotone CLIQUE

[Read the paper](clique/split_symbols.md) · [PDF](clique/split_symbols.pdf) ·
[TeX](clique/split_symbols.tex) ·
[Lean proof](knowing/lean/Knowing/TwoThirds.lean) ·
[Real gates and randomization](knowing/lean/Knowing/MixedSize.lean)

An $n$-vertex graph has a bit for every possible edge. Can a circuit of AND and
OR gates determine whether half the vertices form a clique? For the threshold
$\lceil n/2\rceil$, every such circuit needs $2^{\Omega(n^{2/3}/\log n)}$ gates.
The lower bound also holds for monotone real gates of fan-in two and for
randomized circuits with bounded error.

![An edge selects a cell. Each endpoint is responsible for half the bits in its address.](clique/figures/halves.svg)

Use an edge to read a table cell and check the bits at its endpoints by an
additive Fourier transform. The paper also proves a
[limit on the reduction](clique/split_symbols.md#6-how-small-could-the-graph-be)
by counting how many table entries one set of vertices can specify.

### Near-Optimal Negation Bounds for CLIQUE

[Read the paper](clique/negations_for_clique.md) ·
[PDF](clique/negations_for_clique.pdf) · [TeX](clique/negations_for_clique.tex)
· [Lean proof](knowing/lean/Knowing/CliqueLimit.lean) ·
[Randomized circuits](knowing/lean/Knowing/RandomLimit.lean)

How many NOT gates would a polynomial-size circuit for this same problem need?
With $N=\binom n2$ input bits we prove the lower bound
$\log N-2\log\log N-2\log\log\log N-O(1)$, even for error $1/3$. All logarithms
are to base two.

![Each opposite pair carries a variable, and crossing between different pairs uses only constant edges.](clique/figures/corners.svg)

The proof packs independent tests into pairs of vertices using induced
matchings. A clique must choose a test and verify one of its witnesses. Whether
a polynomial-size circuit with unrestricted negations exists remains open.

### Conditional Lower Bounds for Approximate Shifts and Average-Case Multiplication

[Read the paper](shifts/approximating_a_cyclic_shift.md) ·
[PDF](shifts/approximating_a_cyclic_shift.pdf) ·
[TeX](shifts/approximating_a_cyclic_shift.tex) ·
[Finite bounds in Lean](knowing/lean/README.md#approximate-shifts-and-multiplication)

How much work does it take to get a little more than half of a rotation right?
Under Weak #ETH, even a verifier that can choose among many acceptable answers
needs $\Omega(n\sqrt{\log n})$ Boolean gates.
[Theorem 7](shifts/approximating_a_cyclic_shift.md#7-what-if-the-verifier-can-lie)
allows wrong answers as well, under a limit on the total number of pairs.

![Moving bits in a fixed window by multiplying by four.](shifts/figures/windows.svg)

What if a small circuit multiplies random integers correctly but always fails on
powers of two?
[Four multipliers](shifts/approximating_a_cyclic_shift.md#8-multiplication-on-random-inputs)
can still expose a shift. Under the same counting hypothesis a circuit with
$o(n\sqrt{\log n})$ gates gets the product right on at most an exponentially
small fraction of all input pairs. This holds even for a fixed interval of a
linear number of bits.

### Evaluating Integer Polynomials on Random Inputs

[Read the paper](multiplication/polynomial_evaluation_on_random_inputs.md) ·
[PDF](multiplication/polynomial_evaluation_on_random_inputs.pdf) ·
[TeX](multiplication/polynomial_evaluation_on_random_inputs.tex) ·
[Finite bounds in Lean](knowing/lean/README.md#integer-polynomials-on-random-inputs)

Can a linear-time program return the middle $n$ bits of the cube of a random
$n$-bit integer on one input in a million? Under Weak #ETH, for sufficiently
large $n$ it cannot. For every fixed integer polynomial of degree $e\ge2$, any
fixed interval of a linear number of bits among the low $en$ positions requires
$\Omega(n\sqrt{\log n})$ Boolean gates or multitape steps, even at a
sufficiently small exponential success rate.

A
[random translation](multiplication/polynomial_evaluation_on_random_inputs.md#5-turning-a-good-set-into-a-guarantee-at-every-input)
lets two uses of the same evaluator work together. Two prescribed
multiplications then suffice to transpose an array in a network with whole rows
as inputs.

### GCD by Linear Comparisons

[Read the paper](gcd/gcd_by_linear_comparisons.md) ·
[PDF](gcd/gcd_by_linear_comparisons.pdf) ·
[TeX](gcd/gcd_by_linear_comparisons.tex) ·
[Lean proofs](gcd/lean/README.md#gcd-by-linear-comparisons)

Binary search can identify two positive integers of up to 16 bits each in 32 yes
or no comparisons. How many can we save if we only want their GCD? At most two,
if each comparison asks whether $ax+cy\leq t$ for constants chosen using earlier
answers.

For inputs of at most $b$ bits each, the minimum worst-case count is between
$2b-2$ and $2b$ for $b\geq4$. This counts linear comparisons. It doesn't count
the remainder operations in Euclid's algorithm. How large a
[decision tree](gcd/gcd_by_linear_comparisons.md#6-what-does-it-cost-to-construct-the-tree)
do we have to prepare?

[What if the inputs arrive one at a time?](gcd/gcd_by_linear_comparisons.md#21-what-must-a-computation-remember)
If we lose access to the first number before the second arrives, even unlimited
computation cannot save a single bit of fixed-width storage for the first.

## Spatial Complexity Results

We count Similarity reads, imposed Similarity decisions and creations
separately. If we limit two, how few of the third can we get away with? Adding
them counts work at unit prices. It can hide a choice that matters when a
particular resource is scarce.

### The Cost of an Algorithm

[Read the paper](algorithm/the_cost_of_an_algorithm.md) ·
[PDF](algorithm/the_cost_of_an_algorithm.pdf) ·
[TeX](algorithm/the_cost_of_an_algorithm.tex) ·
[Lean proofs](algorithm/lean/README.md)

Start with two Entities A and B and a group of others. Create one new Entity for
each member of the group that favors A over B. Keep the original group and both
anchors fixed.

![Four questions in parallel. The answers at C and E lead to two creations.](algorithm/figures/actions.svg)

What did this algorithm do? Four reads and two creations. That's six actions on
one thread, or two layers of independent work. The stock grew from six
individuals to eight.

What does the **goal** require of every algorithm? On this input, exactly two
creations. Across all configurations with four members, at least four reads in
the worst case. That holds even if a single question may involve arbitrarily
nested Collections.

The paper starts with configurations, goals and families of tasks. It separates
the cost of one procedure from what we can prove necessary for all of them.

What if we can
[change an existing Entity](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)?
Suppose all four members favor B and we want four individuals who favor A. With
fixed anchors and no Change, we need four new individuals. With Change we can
reuse the same four. The paper compares the two procedures and shows how to
write to the same memory repeatedly.

[What does it cost to supply the input?](algorithm/the_cost_of_an_algorithm.md#35-what-does-it-cost-to-supply-the-input)
We measure construction, execution and
[verification](algorithm/the_cost_of_an_algorithm.md#37-what-does-it-cost-to-verify-the-goal)
separately. A construction can already supply the answer. Someone given only the
result may still have work to do. For example, independently checking a proposed
midpoint takes exactly two elementary questions in the worst case. They can be
asked together.

[How much can a fixed prescription contain?](algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain)
With a fixed description budget we can test whether one procedure meets a
proposed bound at all sizes by asking for a procedure through each finite
cutoff. It has to meet each smaller size's own budget too.
[Two alternating costs](bounds/how_to_find_bounds.md#23-bounding-the-description)
show why testing only the last budget can mislead us.

### How Much Work Can a Longer Prescription Save?

[Read the paper](description/how_much_can_a_prescription_save.md) ·
[PDF](description/how_much_can_a_prescription_save.pdf) ·
[TeX](description/how_much_can_a_prescription_save.tex) ·
[Lean proofs](description/lean/README.md)

Eight individuals each favor A or B. First report whether an odd number favor A.
Then eight independent readers must each report one individual's preference.
Starting afresh takes sixteen reads in all. To finish in twelve, the first
Observer needs a choice of at least sixteen different continuations.

[What can any continuation accomplish?](description/how_much_can_a_prescription_save.md#3-what-can-any-continuation-accomplish)
The paper bounds how many reports a procedure can distinguish after a handoff,
gives an
[exact test for any list of later questions](description/how_much_can_a_prescription_save.md#4-a-test-for-every-list-of-later-questions)
about the preferences and finds the
[shortest complete table](description/how_much_can_a_prescription_save.md#6-how-long-is-the-prescription-itself)
for each work budget in the example.

[When can we finish without a single reread?](description/how_much_can_a_prescription_save.md#55-when-can-we-finish-without-a-single-reread)
For oddness we need 256 continuations to finish both jobs in eight reads. Change
the first question to whether anyone favors A, and nine suffice.

### The Costs of Construction, Execution, and Verification

[Read the paper](relationships/the_costs_of_construction_execution_and_verification.md)
· [PDF](relationships/the_costs_of_construction_execution_and_verification.pdf)
· [TeX](relationships/the_costs_of_construction_execution_and_verification.tex)
· [Lean checks](relationships/lean/README.md)

Four groups have three members each. In one group everyone favors A. In each
other group exactly one member favors B. Which group is it?

It takes 24 actions to construct a specified pattern, nine questions in the
worst case to find the group and three to check a proposed group. If we start
each task afresh, can we do all three jobs in fewer than 36 actions in the worst
case?
[We prove the combined minimum](relationships/the_costs_of_construction_execution_and_verification.md#54-does-doing-all-three-jobs-require-all-that-work).

For a yes or no question,
[when does decision alone determine the order of all three jobs?](relationships/the_costs_of_construction_execution_and_verification.md#33-what-does-a-binary-decision-cost-across-all-three-stages)
With independent stages and a proposed binary report, this happens exactly when
construction costs at most a constant multiple of decision work.

The paper also asks how hard it can be to
[find or verify a GCD](relationships/the_costs_of_construction_execution_and_verification.md#7-measuring-gcd-by-the-cost-of-constructing-the-input)
if constructing the input took at most $b$ actions. With sufficiently large
fixed stock limits, both worst-case costs grow linearly in $b$.

### The Cost of Representation

[Read the paper](representation/the_cost_of_representation.md) ·
[PDF](representation/the_cost_of_representation.pdf) ·
[TeX](representation/the_cost_of_representation.tex) ·
[Lean checks](representation/lean/README.md)

Eight individuals each favor A or B. Is the number favoring A odd? We can
represent the same cases using the same eight individuals so the answer takes
one read instead of eight. We can even recover every original preference. Why
can't we do the same for the question "Does everyone favor A?"

The paper gives an
[exact test for which costs survive a change of representation](representation/the_cost_of_representation.md#4-exactly-when-do-two-representations-preserve-work).
It also asks
[when conversion pays](representation/the_cost_of_representation.md#7-when-does-conversion-pay).
With eight individuals, preparing the new representation and reading it once
takes ten actions. Preparing it once for two independent readers takes eleven
actions in total, saving five.

[What if we change how we write the prescription?](representation/the_cost_of_representation.md#10-what-if-we-change-how-we-write-the-prescription)
The same procedure can take
[six binary positions or 2,821](description/how_much_can_a_prescription_save.md#63-what-if-we-write-the-rule-once).
The paper gives a test for when length and execution bounds carry over together.

[What survives every change of notation?](representation/the_cost_of_representation.md#11-what-survives-every-change-of-notation)
If a finite set of procedures can retain all attainable execution budgets, we
need exactly one procedure for each distinct Pareto-optimal cost profile. For
[finding out if anyone favors A](description/how_much_can_a_prescription_save.md#57-how-many-search-orders-do-we-need),
one order suffices to minimize worst-case reads. Keeping every optimal choice of
read limits on the different inputs requires all 40,320 orders for eight
individuals.

### The Cost of a Question

[Read the paper](query/) about the Similarity decisions a strategy needs.

Eight points lie to the right of O on a line. Which one is nearest O? Without
creating any new points, we can find it in seven questions if we use earlier
answers to choose later questions. Choosing every question up front takes 28.

### The Cost of Knowing What Must Be True

[Read the paper](knowing/the_cost_of_knowing_what_must_be_true.md) ·
[PDF](knowing/the_cost_of_knowing_what_must_be_true.pdf) ·
[TeX](knowing/the_cost_of_knowing_what_must_be_true.tex) ·
[Lean proofs](knowing/lean/README.md) ·
[Experiments](knowing/experiments/README.md)

Everyone compares the same two individuals A and B. The book says things like
“If C ties, X favors A.” We can complete the book one way. Must Q favor A in
**every** completion?

![A clause written as two rows. The two requirements on Y are incompatible.](knowing/figures/pair.svg)

The
[two rows per clause](knowing/the_cost_of_knowing_what_must_be_true.md#21-two-rows-per-clause)
make an efficient answer equivalent to P $=$ NP. A polynomial bound on proof
length for one verifier would instead give NP $=$ coNP. Neither question is
settled here.

What can we prepare before we know which facts will be added to the book? For
[matching](knowing/the_cost_of_knowing_what_must_be_true.md#11-can-the-observer-go-back-to-drawing),
expressing both signs of each fact by one comparison can take factorially many
records. Two different comparisons per fact let one record do the job.

Even though matching is in P, a polynomial-size circuit for a single $n$ by $n$
matrix
[needs at least $2\log_2 n-O(\log\log n)$ NOT gates](knowing/the_cost_of_knowing_what_must_be_true.md#67-one-matching-problem-needs-nearly-all-the-negations).
That comes close to the general upper bound for any polynomial-size Boolean
circuit on $n^2$ inputs.

What if we partition the variables and give each group the same short hint? For
an
[easy grid of clauses](knowing/the_cost_of_knowing_what_must_be_true.md#97-can-every-group-use-the-same-hint),
a particular interpolation scheme costs at least $2^{\Omega(n^{2/3})}$ even if
the hint and all the decoding functions are arbitrary. The formula itself has a
two-case counting rule.

What does it cost to
[save just one NOT gate](knowing/the_cost_of_knowing_what_must_be_true.md#106-can-we-save-just-one-not-gate)
from that general upper bound? For arbitrary single-output circuits, even if we
supply two possible replacements and promise that one works, a uniform
polynomial-time construction would give P $=$ NP.

How little information would suffice? For a logarithmic batch of SAT questions,
print
[one answer sheet with at least one mistake](knowing/the_cost_of_knowing_what_must_be_true.md#16-can-you-give-me-just-one-wrong-answer-sheet).
A deterministic polynomial-time program with that guarantee would give P $=$ NP.
The key step is
[finding an assignment](knowing/the_cost_of_knowing_what_must_be_true.md#15-how-can-we-use-a-list-without-knowing-which-entry-is-right)
using a procedure that lists possible replies when just the marked part of a
completion is unique.

This also gives P $=$ NP if we can print polynomially many tests for SAT in
polynomial time and **some** linear threshold at each length combines them
correctly. We don't have to know the weights. Lean checks
[the full implication](knowing/lean/Knowing/ThresholdClass.lean). We
[use integer determinants](knowing/the_cost_of_knowing_what_must_be_true.md#166-can-we-do-the-whole-calculation-with-integers)
to exhibit a pattern that no weights can give.
[Sections 14–16](knowing/the_cost_of_knowing_what_must_be_true.md#14-could-we-at-least-answer-a-list-of-questions-together)
give the class arguments. Lean checks
[five equivalent statements](knowing/lean/Knowing/Five.lean) on binary tapes,
including the wrong-sheet condition, two truth-table reductions and whether
logarithmically many adaptive NP questions can replace polynomially many
parallel ones.

We could even just
[guess which pairs of answers agree](knowing/the_cost_of_knowing_what_must_be_true.md#169-can-we-just-guess-when-two-answers-agree).
If the guesses win more weight than they lose on every batch, this too would
give P $=$ NP. [Counting intersections](knowing/lean/Knowing/SparseVote.lean)
gives the required advantage when a threshold on the number of hits in a sparse
set decides the question.

If P $\ne$ NP, how many wrong sheets can one test rule out? Even when the test
always accepts the truth, it must sometimes let through a whole
[family nearly balanced on every parity](knowing/the_cost_of_knowing_what_must_be_true.md#1613-what-would-every-quick-test-have-to-let-through).
We can print the family in polynomial time before seeing the test.
[Lean checks the converse too](knowing/lean/Knowing/AcceptedSheets.lean).

We can even demand a batch of **unsatisfiable** formulas. For a logarithmic
batch,
[every sheet can get through](knowing/the_cost_of_knowing_what_must_be_true.md#173-can-a-short-proof-rule-out-a-whole-sheet).
Allow a short proof against each sheet and the same statement characterizes NP
$\ne$ coNP. The
[four-step example](knowing/the_cost_of_knowing_what_must_be_true.md#172-a-short-run)
shows how a sequence of implications can establish unsatisfiability.

[Why a logarithmic batch?](knowing/the_cost_of_knowing_what_must_be_true.md#18-could-the-batch-be-any-larger)
For any larger order of growth as in Theorem 23, we can give all programs access
to the same extra book. Then a guaranteed mistake on a batch can be easy even
when individual questions are hard on average with polynomial advice. This tells
us where a proof that works with arbitrary oracles must stop.

### The Cost of Running a Program on a Computer

[Read the paper](computer/the_cost_of_running_a_program_on_a_computer.md) ·
[PDF](computer/the_cost_of_running_a_program_on_a_computer.pdf) ·
[TeX](computer/the_cost_of_running_a_program_on_a_computer.tex) ·
[Lean proofs](computer/lean/README.md)

What if the Observer is given a program written on a line? A computer must find
the next instruction and identify the individuals it refers to. This paper
counts that work for a particular computer and investigates which costs another
computer could avoid.

[One task](computer/the_cost_of_running_a_program_on_a_computer.md#74-what-changes-if-we-can-reuse-a-point)
starts with four points. With fresh placements it requires a number of points
that grows linearly with the length of the input. With Change, the original four
suffice. If the four inputs must also remain fixed, two extra points suffice.
The work and parallel depth remain linear in both cases.

### How to Find Bounds

[Read the paper](bounds/how_to_find_bounds.md) ·
[PDF](bounds/how_to_find_bounds.pdf) · [TeX](bounds/how_to_find_bounds.tex) ·
[Lean checks](bounds/lean/README.md)

Suppose ten triples each contain one point closer to A than B is. We know the
other two in each triple lie equally far from A and farther away than B.
Designate ten qualifying points. If we can create three of them, how many
questions must we ask? Exactly seven in the worst case.

[How to Find Bounds](bounds/how_to_find_bounds.md) develops upper and lower
bounds on work, depth and stock. It shows how to prove a trade-off between costs
and how to count the input positions a geometric construction can handle.

What if we can also change existing points? In a
[three-way trade-off](bounds/how_to_find_bounds.md#45-what-if-all-three-costs-can-vary),
ten places can be filled by five reads, two imposed decisions and three
creations. With only two reusable spares, a third imposed decision saves
nothing. Another creation saves a read.

[Which combinations can be optimal?](bounds/how_to_find_bounds.md#47-which-lists-of-optimal-choices-are-possible)
Every finite list of incomparable triples can be the complete list of optimal
choices for some problem. Even trying all positive prices can miss one.

[When do stage bounds add?](bounds/how_to_find_bounds.md#34-when-do-stage-bounds-add)
If each stage can require a creation, the combined minimum can still be one. The
paper also bounds the work of
[placing a point at a specified fraction of a segment](bounds/how_to_find_bounds.md#75-what-does-it-cost-to-construct-the-input)
and shows why
[ordinary comparisons alone cannot force straightness](bounds/how_to_find_bounds.md#76-can-ordinary-comparisons-alone-force-straightness).

### The Computational Complexity of GCD

[Read the synthesis](gcd/the_computational_complexity_of_gcd.md) ·
[PDF](gcd/the_computational_complexity_of_gcd.pdf) ·
[TeX](gcd/the_computational_complexity_of_gcd.tex) ·
[All GCD papers and experiments](gcd/README.md)

Suppose we have determined that X is exactly three eighths of the way from A to
B. Do we have two points an eighth of the segment apart? What will it cost to
get them if we don't? The answer helps explain why two helpers suffice for
logarithmic work through any chosen cutoff, yet more helpers can save an
unbounded amount of work.

### The Cost of Finding the Greatest Common Divisor

[Read the paper](gcd/the_cost_of_finding_the_gcd.md) ·
[PDF](gcd/the_cost_of_finding_the_gcd.pdf) ·
[TeX](gcd/the_cost_of_finding_the_gcd.tex) · [Lean checks](gcd/lean/README.md) ·
[Check the construction](gcd/check_construction.py) ·
[More GCD papers](gcd/papers/README.md)

![Moving X from one half to forty-nine hundredths reduces the greatest common measure from half the line to one hundredth.](gcd/figures/measure.svg)

Three points give us two adjacent lengths. How much work does it take to produce
their greatest common measure? Let $N$ bound the number of copies of that
measure spanning the segment. With Change, seven individuals suffice to solve
the problem in $O(\log N)$ work. Under any fixed stock cap of at least seven
that order is optimal. Without a cap the paper proves a lower bound of
$\Omega((\log N)^{2/3})$.

The Observer gets no ruler or axes. The algorithm forces every working point to
be straight with the given endpoints. With ordinary and half-distance questions,
each such run of any correct algorithm needs at least $\lceil\log_3 n\rceil-1$
creations and Changes together on an input of size $n$.
[Four helpers suffice](gcd/the_cost_of_finding_the_gcd.md#66-can-we-do-it-with-four-helpers)
and
[one cannot suffice](gcd/the_cost_of_finding_the_gcd.md#75-can-a-single-helper-suffice-if-we-allow-unlimited-changes)
with elementary questions.
[Which procedure should we use?](gcd/the_cost_of_finding_the_gcd.md#68-which-procedure-should-we-use)
[How much memory can we save by changing points?](gcd/the_cost_of_finding_the_gcd.md#7-can-fewer-points-force-more-work)
The paper also derives
[bounds on each elementary cost given limits on the other two](gcd/the_cost_of_finding_the_gcd.md#74-what-if-we-budget-just-the-three-elementary-actions).

[How many GCD algorithms must we keep?](gcd/the_cost_of_finding_the_gcd.md#104-can-a-finite-list-of-algorithms-preserve-every-execution-budget)
Pick any input. A solver can finish there with just one read and still solve
every other input. Each solver can do that on only finitely many inputs. Keeping
a separate triple of costs on each input through size $N$ gives a finite
frontier whose size grows without bound.

[How do the three costs vary together?](gcd/the_cost_of_finding_the_gcd.md#108-how-must-the-three-costs-vary-together)
A solver that guarantees one read at a large target must pay for setup on every
input. With straight placements the least number of imposed decisions for that
setup grows logarithmically in the target size. Four helpers suffice to perform
the test.

[When can one solver meet all the budgets?](gcd/the_cost_of_finding_the_gcd.md#1010-can-a-budget-pass-the-inequality-and-still-be-impossible)
One read without placements suffices at either 1:1 or 1:2. No solver can do that
at both. At 1:4 exactly one read, one imposed decision and one creation suffice
together. The paper gives an
[exact test for any finite set of budgets](gcd/the_cost_of_finding_the_gcd.md#1012-what-is-the-exact-test-when-we-allow-all-three-actions).

[How much work goes into finding a solver?](gcd/the_cost_of_finding_the_gcd.md#1014-what-does-it-cost-to-evaluate-the-recurrence)
The paper bounds the number of histories examined by an exhaustive search and
shows which results we can reuse when several histories leave the same problem.
We can
[decide feasibility and print a solver](gcd/the_cost_of_finding_the_gcd.md#1016-how-much-work-buys-a-decision-and-a-solver).
With bounded placement budgets and sufficient fixed stock, both tasks take
linear worst-case work in the length of the request. Even two feasible requests
can force different first questions.

[What does it cost to determine the complexity of GCD?](gcd/the_cost_of_finding_the_gcd.md#1018-what-if-we-are-given-only-the-cutoff)
Given only $N$ in binary, one fixed procedure finds the minimum worst-case work
through size $N$ in $2^{O((\log N)^{3/2})}$ work. With a
[prescription prepared for requests through M](gcd/the_cost_of_finding_the_gcd.md#1021-can-we-prepare-a-faster-investigator),
the optimal execution cost through $M$ is $\Theta(\log M)$ at sufficient fixed
stock. Every prescription still answers larger requests.

[Where did the middle point come from?](gcd/the_cost_of_finding_the_gcd.md#8-constructing-the-input)
To put it at three eighths by bisection, we first make a half and a quarter.
Each step takes a creation and two imposed ties. Just making a point equally far
from the two endpoints would also allow a triangle. The quarter and the new
point are one eighth apart. That's the greatest common measure, and we can
report it without another action.

[Is verifying the GCD cheaper than finding it?](gcd/the_cost_of_finding_the_gcd.md#9-verifying-the-gcd)
With Change and a sufficiently large fixed stock cap, both require
$\Theta(\log N)$ work in the worst case. Checking only whether the proposal is
**a** common measure can take arbitrarily much work even for two equal arms. The
[verification check](gcd/check_verification.py) exercises both correct and
incorrect GCD proposals.

### The Cost of Dividing a Line

[Read the paper](partition/the_cost_of_dividing_a_line.md) ·
[PDF](partition/the_cost_of_dividing_a_line.pdf) ·
[TeX](partition/the_cost_of_dividing_a_line.tex) ·
[Lean checks](partition/lean/README.md)

Four successive pieces of a line have lengths 2, 3, 4 and 5. Can Alice and Bob
divide the pieces equally? Give Alice the two outside pieces. Bob's share is the
single segment between them. All we have to check is whether that segment
measures half the whole line.

[How much work does checking a division take?](partition/the_cost_of_dividing_a_line.md#4-how-little-can-verification-cost)
Count the cuts where the recipient changes. For a specified division the least
worst-case work grows linearly with that count. We can use one Similarity read
and three extra individuals.
[How much does another helper buy?](partition/the_cost_of_dividing_a_line.md#43-how-much-does-another-helper-buy)
With $t$ switches, $c\geq3$ reusable helpers and placements by midpoint and
reflection, the optimal worst-case depth is $\Theta(\log(t+1)+t/c)$.

[What if we have to find out whether any division works?](partition/the_cost_of_dividing_a_line.md#6-how-many-different-ways-can-the-answer-be-no)
With $n$ pieces,
[even allowing helpers anywhere](partition/the_cost_of_dividing_a_line.md#65-what-if-the-solver-can-place-individuals-anywhere),
deciding requires $\Omega(n^{4/3})$ elementary Similarity decisions in the worst
case, counting reads and imposed decisions. With midpoint and reflection
placements, a no answer can require $\Omega(n^2)$ reads alone. The paper also
shows
[how to use six helpers](partition/the_cost_of_dividing_a_line.md#7-how-do-we-find-a-division-at-a-fixed-size)
to follow a decision tree for each fixed $n$, and explains what this leaves open
for the classical PARTITION problem.

[What tells the Observer which piece to try next?](partition/the_cost_of_dividing_a_line.md#9-one-algorithm-for-every-number-of-pieces)
One finite procedure uses 23 extra individuals for every input size. When a
piece changes hands, it adds or subtracts just that length. The procedure's
worst-case work is $\Theta(n^2 2^n)$ including the reads that find the cuts.
[How much of that work can proceed at once?](partition/the_cost_of_dividing_a_line.md#103-how-much-work-can-proceed-at-once)
The reads in each scan can run together. The updates to the total have to follow
one another. On a no input this leaves $\Theta(2^n)$ layers with $\Theta(n^2)$
actions per layer on average.

[How can the minimum through $k$ pieces be polynomial?](partition/the_cost_of_dividing_a_line.md#12-what-have-we-proved-about-the-task)
For any fixed cutoff we can put short trees for the smaller sizes into the
instructions and use the counter on larger inputs. This proves an $O(k^3\log k)$
upper bound on the minimum through that cutoff. Whether **one** algorithm has
polynomial work at **every** size remains open here.

[How much work can a cheap input leave?](partition/the_cost_of_dividing_a_line.md#13-how-much-work-can-a-cheap-input-leave)
Among lines constructible in $b$ actions, checking a specified division takes
$\Theta(b)$ worst-case work. A solver that places helpers by midpoints and
reflections can need $\Omega(b\log b)$ reads to decide whether any division
works.
[Even with unrestricted placements](partition/the_cost_of_dividing_a_line.md#135-how-can-an-unrestricted-solver-avoid-all-those-reads),
avoiding that many reads requires at least linear work in imposed decisions.
[How much precision does construction force?](partition/the_cost_of_dividing_a_line.md#136-how-much-precision-does-construction-force)
With the specified midpoint and reflection builder, the solver can decide in
$O(b^2)$ work through the budget without receiving the builder's unit.

[What does it cost to do all three jobs?](partition/the_cost_of_dividing_a_line.md#145-all-three-bills-on-the-example)
On the four-piece example, one procedure takes 18 actions to make the line, 437
to find a division, six to restore the workspace and 85 to check the proposed
division independently. The paper also gives
[exact combined minima for two possible requests](partition/the_cost_of_dividing_a_line.md#153-exact-minima-for-a-request-given-as-data)
and shows how much is saved by keeping earlier answers.

[What is one retained answer worth to many readers?](partition/the_cost_of_dividing_a_line.md#154-what-is-one-retained-answer-worth-to-many-readers)
For
[general PARTITION](partition/the_cost_of_dividing_a_line.md#155-does-the-saving-hold-for-general-partition)
with fixed binary fields, the worst work over layouts through $S$ positions is
$\Theta(S+kS)$ for construction and $k$ independent decisions. Keep one trusted
mark and the total falls to $\Theta(S+k)$. Both totals include reading the
request.
[Without the layout](partition/the_cost_of_dividing_a_line.md#156-what-if-we-know-nothing-about-the-request-format),
the paper bounds the saving in terms of the least work to construct the cuts.

[How much did we write down?](partition/the_cost_of_dividing_a_line.md#165-how-much-did-we-write-down)
The ratio reader can have exponentially many reachable histories even with two
pieces. One tie question solves the same two-piece problem.

[Can we see the difference on one line?](partition/the_cost_of_dividing_a_line.md#162-can-we-see-the-difference-on-one-line)
For every solver restricted to midpoints and reflections, there are lines where
deciding costs at least a logarithmic factor more than making the line and
checking any one specified division together. Every division on those lines
fails.
