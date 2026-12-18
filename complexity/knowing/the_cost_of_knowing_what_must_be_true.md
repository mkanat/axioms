# The Cost of Knowing What Must Be True

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Everyone in a group compares the same two individuals, A and B. The book of
replies contains entries like “If C is indifferent, X favors A.” No conclusion
can trigger another entry. We know one way to complete the book. Must Q favor A?

For a family of these books a deterministic polynomial-time answer is equivalent
to P $=$ NP. A polynomial bound on proof length for one sound, complete
polynomial-time verifier is equivalent to NP $=$ coNP. We give a
[Lean proof](lean/README.md) from the space laws through the reductions on
binary strings.

How little would we have to learn to answer in polynomial time? Given a
logarithmic batch of SAT questions, suppose we can print one answer sheet
guaranteed to contain **at least one mistake**. We prove this is equivalent to P
$=$ NP. The same holds for reduction of SAT to a single unknown linear threshold
per length and for
$\mathrm{FP}^{\mathrm{NP}}_{\parallel}=\mathrm{FP}^{\mathrm{NP}[\log]}$. These
implications address questions in
[Six Hypotheses in Search of a Theorem, §8](https://lance.fortnow.com/papers/files/six.pdf#page=8)
and
[Buhrman and coauthors, §6](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=10).
We first recover a short list when **part** of a completion is unique. We then
reduce the number of inputs to a circuit one bit at a time, without having to
identify the right entry. For the NP-complete question on books, Lean checks
[the first five hypotheses of §8 together](lean/Knowing/Five.lean) and the
[unknown-threshold equivalence](lean/Knowing/ThresholdClass.lean), including the
polynomial running time on binary tapes. We use integer determinants to find a
parity pattern that no choice of weights can produce. With a sparse set even the
sizes of pairwise intersections suffice for the calculation.

We also give a [criterion for P $\ne$ NP](lean/Knowing/AcceptedSheets.lean).
Prepare a short list of answer sheets on which **every** nonempty parity of the
answers is nearly balanced. Can we arrange that every polynomial-time test which
always accepts the truth must sometimes accept **the entire list** on a single
batch? For arbitrary polynomial batch sizes and inverse-polynomial bias this is
equivalent to separation. We can even demand that all the questions on that
batch be unsatisfiable. Allowing a short proof against each proposed sheet gives
a
[corresponding criterion for NP $\ne$ coNP](lean/Knowing/NegativeBatches.lean).
For any superlogarithmic arity as in §18 we give a shared oracle where the
wrong-sheet service is easy yet a language with unique proofs on both sides is
hard even on average with polynomial advice. In a different oracle world a
randomized predictor of a single SAT answer can have a small positive advantage
everywhere, yet some language in UP falls outside coNP with polynomial advice.

We try preparing one circuit to answer every later restriction. Matching defeats
our variable elimination rules in **every** order. It also has a polynomial-time
solution. We examine what the successful circuits must do. For example, on
almost every permutation input, every accepting trace in a polynomial-size
circuit for bipartite matching uses $\Omega(n^2/\log^3 n)$ distinct absent
edges, where $n$ is the number of rows. Even counting the NOT gates themselves,
any such circuit needs at least $2\log_2 n-O(\log\log n)$ of them. We prove the
finite reductions in Lean and use
[Rao's monotone circuit lower bound](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf).

We also characterize the number of permitted NOTs, up to polynomial changes in
size, by how well monotone tests can distinguish weighted pairs of inputs. The
search for a circuit saving one NOT gate from the general upper bound is
equivalent to P $=$ NP, even when we supply two candidate circuits with a
guarantee that at least one works. A separate argument bounds the cost of
interpolating the values of individual clauses. For an easy grid of disjunctions
it costs $2^{\Omega(n^{2/3})}$ in a model allowing every group to use the same
message. We also study probabilities, proof search and the original language of
decisions without conditionals. For matching, changing how a pin is expressed
reduces the exact number of convex records needed from
$n!/2^{\lfloor n/2\rfloor}$ to one. With a count of the pins, ordinary decisions
can simulate arbitrary Boolean circuits. Whether we can prepare them efficiently
for every book remains open.

## Part I. The question and the algorithm

Sections 1 and 2 turn one question into a problem on finite strings. Sections 3
and 4 give the Observer time to prepare before we ask additional questions. The
[Lean proof](lean/README.md) covers the classification on strings. The
[programs](experiments/README.md) let us try the preparation ourselves.

## 1. Did anybody tell us Q's answer?

I asked everyone in a group the same question. Which of A and B is more similar
to you?

A person could favor A, favor B, or tie the two. I'll write those answers as
$+$, $-$ and $0$. You don't get to see the answers. I give you this book
instead.

| If the subject is | and answers $+$ | and answers $0$ | and answers $-$ |
| ----------------- | --------------- | --------------- | --------------- |
| C                 | X must favor A  | X must favor A  | Y must favor A  |
| D                 | Y must favor B  | X must favor A  | Q must favor A  |
| E                 | X must favor B  | X must favor B  | Z must favor A  |
| F                 | Z must favor B  | X must favor B  | Q must favor A  |

Each cell is one conditional. C, D, E and F all answering $-$ works. Give Y, Z
and Q the answer $+$. X can say anything.

Can Q tie?

If so, D cannot give the last answer. Either X favors A or Y favors B. But if Y
favors B, C must give one of the two answers that require X to favor A. Either
way X favors A. The last two rows force X to favor B by the same argument.

The argument works just as well if Q favors B. **Q must favor A.** And we still
haven't determined X's answer.

No conclusion of an entry appears as the premise of another. An Observer waiting
to hear one fact and then follow its implications could wait a long time. What
we used was the exhaustiveness of the alternatives.

### 1.1 Could a drawing have ruled out one of the alternatives?

We use the questions and completions of
[Space From Reason Alone](../../space/space_from_reason_alone.md). As in
[Proof From Reason Alone, §10](../../proof/proof_from_reason_alone.md#10-what-if-we-could-write-if-in-the-book),
a conditional is an entry we can write _about_ a completion. It fails exactly
when its premise holds and its conclusion fails. It doesn't give the Observer a
new operation.

Call A and B the anchors. The other individuals are distinct subjects. The three
individuals in each question are distinct, as Participation requires. In this
particular experiment **every** list of replies is possible before we impose the
entries.

![Subjects on three vertical lines. Even subjects with identical replies can have different heights.](figures/replies.svg)

_Figure 1._ A horizontal coordinate chooses the reply. Height lets us make every
individual distinct.

Put A at $(1,0)$ and B at $(-1,0)$. Put subject $i$ at $(s_i,i)$, starting at
$i=1$, with $s_i$ respectively $1,0,-1$ for $+,0,-$. Its squared distance to B
minus its squared distance to A is $4s_i$. All positions are distinct. The plane
gives us as many different ties as we like. The
[converse of the representation theorem](../../space/formalized.md#10-representation-theorem-paper-37)
supplies the rest of a lawful space, including answers to questions we never
asked. This is `Knowing.realize` in the Lean proof.

We don't give the drawing to the algorithm. Choosing which drawing to make would
already require choosing the replies.

### 1.2 The price of a third choice

Partition the subjects into **selectors**, who supply the premises, and
**targets**, who occur in the conclusions. Give each selector exactly one row.
Each conclusion requires one strict answer at a target. A row can repeat a
conclusion. The request concerns a target Q.

Write $x$ for the requirement that X favor A and $\neg x$ for the requirement
that X favor B. A tie satisfies **neither** requirement. For any fixed target
answers the row $(a,b,c)$ can be obeyed exactly when at least one of $a,b,c$
holds. Choose its slot. The selectors can make these choices independently.

A target that ties is required by no chosen slot. We may give it either strict
answer without disturbing a single chosen slot. To preserve a counterexample to
Q favoring A, change a tie at Q to $-$. Section 1.1 realizes the resulting
choices. Now, and only now, the literal notation has its ordinary Boolean
meaning.

So we can test consistency by testing the conjunction of the row clauses. To
test for a counterexample add $\neg q$. In general we require consistency before
we call an answer forced.

**Two-choice test.** If every row has at most two distinct conclusions, both
tests take linear time in the implication graph. Remove repeated slots. Replace
$a\lor b$ by the arrows $\neg a\to b$ and $\neg b\to a$, using $b=a$ for a unit.
A path from a literal to its opposite and one back refute both values. If no
such pair exists, order the strongly connected components topologically. Make
the later component of each opposite pair true. This respects every arrow. If
$a\to b$ went from true to false, the reverse arrow $\neg b\to\neg a$ and the
two strict order comparisons would form an impossible cycle of inequalities. See
[Aspvall, Plass and Tarjan](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf).

A completion for the first test and two contradictory paths for the second
certify necessity. We count decoding the names separately. What happens when we
allow the third distinct conclusion?

## 2. A book whose consistency we already know

### 2.1 Two rows per clause

Give me any conjunction $F$ of $m$ three-slot clauses on $n$ Boolean variables.
A variable may occur more than once in a clause. Make one target for each
variable, and a fresh target Q.

For clause $j=(a\lor b\lor c)$ make a private target $Y_j$ and two selectors.
Give them the rows

$$
(a,b,y_j),\qquad (\neg y_j,c,q).
$$

Here the lower-case letters in a slot stand for strict requirements. The
anchors, original targets, Q and private subjects total $n+3m+3$ individuals.
There are $6m$ implications. Call this book $B(F)$.

![The two rows attached to one clause. If Q cannot take the last slot, the private target cannot by itself satisfy both rows.](figures/pair.svg)

_Figure 2._ Choose a slot in each row. If Q ties or favors B, at least one of
the three original requirements must hold.

We may **pin** any of the original targets by giving it one strict answer in
advance. Each original target gets at most one such pin. Write $\rho$ for the
pins and $F|\rho$ for $F$ under those choices.

**Theorem 1 (possible replies).** The book is consistent for every $\rho$. The
possible replies at Q are

$$
\begin{cases}
\{+,0,-\} & \text{if } F|\rho \text{ is satisfiable},\\
\{+\} & \text{otherwise}.
\end{cases}
$$

**Proof.** Set Q and all private targets positive. Have each selector choose its
last slot. This leaves every original target free to respect its pin.

Suppose Q ties or favors B. If neither of the first two original requirements
holds, the first selector has to require $y_j$. The second cannot require
$\neg y_j$ or $q$. It must require $c$. Thus some original requirement holds in
every clause. Resolving the remaining ties as in §1.2 gives a satisfying
assignment extending $\rho$.

Conversely take any such assignment. If $a$ or $b$ holds choose that slot and
give $Y_j$ the negative answer. The second selector can require $\neg y_j$.
Otherwise give $Y_j$ the positive answer and have the two selectors require
$y_j$ and $c$. Nothing now depends on Q. $\square$

The example in §1 is exactly $B((x\lor x\lor x)\land
(\neg x\lor\neg x\lor\neg x))$. Delete either _pair_ of rows and every reply at
Q becomes possible. With no clauses the last assertion of the proof is vacuous,
including when there are no original targets.

### 2.2 Put the actual rows on the tape

We use finite strings throughout. Work means time on deterministic multitape
machines over fixed finite alphabets, counting the time to read, construct, name
and move the data. The complexity classes follow
[Cook's formulation](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf).
In the Lean development the common machine interface is mathlib's
`Turing.TM2ComputableInPolyTime`.

Use the token $1^i0$ for the integer $i$. Begin a book with $n,m$. Number the
original targets from 0, Q by $n$, and $Y_j$ by $n+1+j$, starting $j$ at 0. Each
slot gives the target number and a sign token, 1 for positive and 0 for
negative. Selectors are named by position. Print both rows of every pair in
order. The request is fixed.

Let $L$ be the length of
[PaperLib's 3-SAT encoding](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/ThreeSAT.lean).
It uses the same tokens for $n$ and the original literals. Our length is

$$
N=L+1+m(3n+10+m).
$$

The extra header costs $m+1$. The two appearances of $Y_j$ and the appearance of
Q add $3n+10+2j$ bits per pair. Sum over $j$. For binary input names, first
renumber the used names consecutively by equality tests. An exponentially large
unused name must never be expanded into a unary token. When pins are present,
keep all named targets subject to pins and check any isolated ones too.

To read a tape, recover the three original slots from each pair. Run a total
formula decoder, reprint the whole proposed book and accept the parse only if
the tapes are identical. Thus a malformed sign, extra bit or incorrect private
name cannot slip through. Empty $F$ on zero variables prints as `00`. The empty
string is malformed.

On **all** bit strings define two languages. `counter` accepts valid books
permitting Q negative. `necessary` accepts valid books forcing Q positive.
Neither accepts a malformed string. To complement one for use as the other,
intersect with validity.

### 2.3 Which P versus NP?

The
[Formal Conjectures statement](https://github.com/google-deepmind/formal-conjectures/blob/c2d681a89b291440271c18c74b1748f5053cab96/FormalConjectures/Millennium/PvsNP.lean)
asks whether two particular sets of Boolean functions on bit strings differ.
PaperLib proves Cook–Levin with different tape conventions. The distinction
matters to a proof assistant. For raw input $x$ and witness $p$, the lengths in
symbols are

| Object         |        PaperLib binary language |                  Formal Conjectures |
| -------------- | ------------------------------: | ----------------------------------: |
| $x$            |                $\lvert x\rvert$ |                   $3\lvert x\rvert$ |
| $(x,p)$        | $\lvert x\rvert+\lvert p\rvert$ | $6\lvert x\rvert+3\lvert p\rvert+1$ |
| Boolean output |                               1 |                                   1 |

PaperLib tags each member of a pair by its side. Formal Conjectures prints a bit
$b$ of a single word as $1b0$. In a pair the left word uses $111b10$ per bit,
then a single 0 separates it from the right word in the three-symbol format.
Locate the separator at a block boundary. These conversions in both directions
take polynomial time even with repeated scans. The certificate bound is a
polynomial in the length of the **raw** input in both definitions.

**Theorem 2 (binary languages).** `counter` is NP-complete and `necessary` is
coNP-complete. In particular

$$
\begin{aligned}
\mathrm P=\mathrm{NP}&\iff \mathrm{Necessary}\in\mathrm P,\\
\mathrm{NP}=\mathrm{coNP}&\iff \mathrm{Necessary}\in\mathrm{NP}.
\end{aligned}
$$

**Proof.** Theorem 1 identifies the possibility problem on typed formulas with
3-SAT. Printing the book reduces the latter to `counter`. The parser, a guessed
assignment and a scan of the clauses verify membership. Use
[Cook–Levin](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/Reduction.lean)
to reduce any NP language to a typed formula, then print its book. Every output
of this reduction is valid. The very same map reduces the complement language to
`necessary`. Its complement is the union of `counter` and invalidity, hence in
NP.

If `necessary` belongs to P we can decide every NP language by reversing the
answer on the reduction. If it belongs to NP then coNP is contained in NP, and
taking complements gives equality. Both converses follow by membership and
closure of P under complement. $\square$

[The Lean proof](lean/README.md) checks the equivalences, including the
polynomial-time conversions, printing, parsing and validity checks. The theorem
about Q quantifies over completions satisfying the space paper's laws. No
theorem asserting a solution of the Millennium problem is assumed.

### 2.4 Is having a short proof as good as finding one?

For one fixed verifier $V$ and one fixed polynomial $b$, suppose

$$
x\in\text{Necessary}\quad\Longleftrightarrow\quad
\exists p,\quad \lvert p\rvert\le b(\lvert x\rvert)\ \land\ V(x,p)=1.
$$

Require $V$ deterministic and polynomial in $\lvert x\rvert+\lvert p\rvert$.
Have it reject overlong proofs. By Theorem 2, this is equivalent to NP $=$ coNP.
Compare
[Cook and Reckhow](https://www.cs.utoronto.ca/~sacook/homepage/cook_reckhow.pdf).
A single easily recognizable family of true books can always be given its own
shortcut in a new verifier. To separate the classes by proof length we would
have to beat every verifier, possibly on different families.

Suppose instead one algorithm finds an accepted proof on every true input within
a polynomial clock in the input length alone. Run it to that clock and check its
output. Soundness excludes false positives. Conversely, given a polynomial
decider, a verifier can run it and accept an empty proof exactly on the true
inputs. With freedom to choose the verifier, **efficient proof search** is
equivalent to P $=$ NP. Requiring explanations in a chosen language changes the
question.

## 3. Could we prepare for every future question?

So far we have asked the Observer to decide _one_ question. Let's give the
Observer a workshop. I supply $F$. The Observer has to finish building a circuit
before I reveal any pins. I'll then choose which targets to pin, perhaps
differently every day.

For each original target provide two input wires $p_i^-,p_i^+$. An on bit means
we still **permit** that answer. Two on bits leave the target free. Two off bits
make the request invalid. We want

$$
E_F(p)=\bigvee_{x\,:\,F(x)=1}\ \bigwedge_{i=1}^n p_i^{x_i},
$$

where the superscript selects the negative or positive wire. The empty
conjunction is true. The empty disjunction is false. An isolated target still
has to be given a permitted value. Theorem 1 identifies this function on valid
requests with the possibility of Q favoring B. Invalid requests give zero
automatically.

What can we safely reuse from one book in another? Two residual books on the
same named remaining variables have the same answers to all later pin requests
if and only if their satisfying assignments coincide. The formula proves
sufficiency. For necessity pin _every_ remaining variable to a distinguishing
assignment. This is the
[continuation test](../description/how_much_can_a_prescription_save.md) in a
form with a finite set of experiments. It gives a criterion for equality.
Testing it efficiently is another matter. Even comparing with the constant zero
function asks whether the original formula is unsatisfiable.

### 3.1 Exactly how much are we asking?

**Theorem 3 (uniform preparation).** P $=$ NP if and only if a single
deterministic polynomial-time procedure on input $F$ prints a Boolean circuit
for $E_F$. We allow binary AND and OR, unary NOT, constants, arbitrary
intermediate wires and arbitrary reuse of every wire.

**Proof.** Given the printer, run it and evaluate its output with all wires
permitted. This decides 3-SAT. We can also recover an assignment after a
positive answer. For each free target try pinning it negative. Keep the pin if
the answer remains positive. Otherwise pin it positive. Each step preserves at
least one completion. At most $n$ further evaluations give a full assignment
which we can check by scanning $F$.

Conversely, on input $(F,p)$ a guessed assignment verifies $E_F(p)$ in
polynomial time. If P $=$ NP there is a _fixed_ deterministic machine deciding
this language within some fixed polynomial $T$ in the pair length $b$. Choose a
format in which the $2n$ permission bits have fixed positions once $F$ is given.
Include syntax checks.

Here is the printing algorithm. Use one layer for each of $T(b)$ steps and a
layer for initialization. Give each tape an interval of $b+2T(b)+O(1)$ cells.
Use one bit per possible state, one per possible head position on each tape, and
one per possible symbol at each cell. Initialize with constants and the
permission inputs or their opposites. Initialize unused space with blanks.

In one layer, for each tape and symbol, OR over positions the AND of the head
bit and that symbol bit. Conjoin the resulting read bits with the old state to
select one of the fixed transition table rows. OR its indicators according to
the new state, write symbols and moves. A cell receives the write symbol when
its head bit was on. Otherwise copy the old symbol. Each head bit is the
disjunction of the three possible moves into its position, each conjoined with
the corresponding old position. A halted computation stays unchanged. Induction
on the layer shows that exactly one alternative is on in each field and the
result is the machine configuration. The final accepting bit is our output.

For the finite stack machines used in §2, code a stack by a tape with a head at
its top. A labeled statement is a finite tree with no loop before a jump. There
is a fixed maximum number of primitive operations per step. An internal symbol
type can even be infinite. Each push site, applied to the finite state set, has
finite image. Together with the finite input alphabet these images exhaust the
symbols that can occur. Restrict all tables to them. Conversely two stacks and
finite control suffice per tape, keeping the symbols to the left and to the
right of the head in order from the head outwards. Empty ends read as blanks.
See also PaperLib's
[finite alphabet compilation](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/MicroMachine.lean).

The number of gates is $O((T(b)+1)(b+T(b)+1))$. The table is fixed and a long OR
costs linearly many binary gates. Loop over times, tapes, positions and table
rows in that order within each pass. With $G$ gates, wire names take
$O(\log(G+b+2))$ bits. Even finding a name by rescanning the preceding records
costs only polynomial time. With $F$ fixed into the initial layer this prints
the promised circuit. Reading and evaluating a printed circuit by repeated scans
likewise takes polynomial time. $\square$

If we want to execute these instructions by forward rules, put two flags on each
wire, one for each **value**. Initially set the one correct flag on each input.
For every truth-table row of a gate write a rule from the corresponding input
flags to the output flag. At each gate exactly one row applies by induction on
the order of the records. These are instructions in the workshop. They can have
two premises and chain together. The book we are reading still has just the
entries of §1.

### 3.2 One book for many inputs

Here is a useful test for any proposed general lower bound. For each $n,m$ build
a single formula $U_{n,m}$. In each of the $3m$ slots make $2n$ new selection
bits, one per signed variable. AND each with its literal, then OR the results
for that slot. Require at least one of the three slot outputs per clause. For
each gate introduce a variable for its output. For example $z=a\land b$ uses

$$
(\neg z\lor a),\quad(\neg z\lor b),\quad(z\lor\neg a\lor\neg b).
$$

Use the dual for OR. Repeat a literal to fill short clauses. The verifier takes
$O(mn+n+1)$ variables and clauses for $n\ge1$ and has polynomial bit length. To
present any $F$ of this shape, pin exactly one selection bit per slot to true
and the others to false. Leave the original targets and gate outputs free. Every
assignment determines unique gate values, so this restriction of $E_U$ is SAT.
No condition is needed on the other settings of the selection bits.

For ordinary inputs of length $b$ the possible shapes after dense renumbering
have polynomially many choices. Decode the names and produce the selection bits
by a polynomial-time scan, unrolled as above. Select the correct shape's reply.
Handle the empty shape directly. Thus polynomial-size circuits for these
universal books alone, even with no efficient way to build them, would put SAT
in nonuniform polynomial circuit size. In the other direction a polynomial-time
answering algorithm gives a uniform printer for **every** book by Theorem 3. The
difference between the size of a prescription and the work of choosing it will
matter below.

## 4. Build it, then try to break it

### 4.1 Buy a table

Suppose two parts of a book have exactly $w$ targets in common. For each
assignment to these targets, one part can tell us whether it has a completion.
If its own pins haven't arrived yet it can give us a circuit for that bit.

A complete Boolean table on this boundary takes exactly $2^w$ entries per
message. If arbitrary relations are allowed this is also a worst-case bound in
bits even for a binary code for the message. Every subset of the $2^w$
assignments is possible. For each forbidden assignment include the disjunction
saying that at least one bit differs, breaking long disjunctions into gates as
in §3.2 with fresh private variables. Use a private contradiction for an empty
disjunction. Later pins can distinguish every two subsets. There are $2^{2^w}$
subsets and fewer than that many strings _shorter_ than $2^w$ bits. This last
argument allows very long input books. It gives no corresponding lower bound for
short ones.

Here is a uniform construction when the boundaries are small. Start with a list
of the original clauses as factors. Take the variables in any supplied order. At
$x$, collect all factors mentioning $x$ and let the bag consist of $x$ and every
variable in those factors. For each assignment $a$ on the bag minus $x$ send the
following message in place of the collected factors.

$$
M(a)=
\bigvee_{b\in\{-,+\}}
\left(p_x^b\land\bigwedge_{H\ \mathrm{collected}} H(a,x=b)\right).
$$

An original clause is evaluated directly. A message looks up the wire for the
restriction of this assignment to its own boundary. Empty collections give
$p_x^-\lor p_x^+$. Finally AND the remaining constant-scope messages. They can
still depend on pins.

**Theorem 4 (elimination).** For bag sizes $b_1,\ldots,b_n$ this procedure tries
exactly $\sum_i2^{b_i}$ branches. It prints $E_F$. If $w$ is the largest bag
size, gate count and printing time are bounded by a polynomial in the input and
order lengths times $2^{O(w)}$.

**Proof.** The current factors divide up the original clauses and the variables
already eliminated. For a boundary assignment a factor accepts exactly when its
own eliminated variables can be assigned so as to meet their pins and its
clauses. Two witnesses can be joined because they agree on common boundary
variables and use disjoint eliminated variables. The display tries both ways of
adding $x$ to those variables and requires its pin exactly there. This proves
the invariant and the output claim.

The outgoing table has $2^{b_i-1}$ rows with two branches each. Even scanning
all factors at each trial costs only $O(m+n+1)$ factor inspections per branch.
Charge up to a linear scan of a table for an address, up to $n$ bits per
assignment, and logarithmic gate names. Even with repeated sequential scans to
write and look up gates this gives the stated bit bound. Take $w=0$ when there
are no variables. $\square$

The same proof works for a supplied tree decomposition of the **primal** graph,
whose edges connect variables in a common clause. Put each clause in a bag
containing it. Such a bag exists because its variables form a clique and
pairwise intersecting subtrees of a tree meet. For the latter fact, root the
tree and take the deepest among the closest-to-root nodes of those subtrees. It
lies on the path from every other such node to a point of intersection with its
subtree. It thus belongs to them all. Assign each pin to its highest bag. At
each bag conjoin the local tests and child lookups for each assignment, then OR
by restriction to the parent intersection. Connectivity gives the same witness
argument. The bound uses the size of the supplied tree as well. Compare
[Samer and Szeider](https://arxiv.org/abs/cs/0610174) for the distinct incidence
graph parameter.

Logarithmic bag size therefore suffices when efficiently supplied. Our
[greedy implementation](experiments/compile.py) chooses the variable whose
elimination would add the fewest missing edges among its neighbors, breaking
ties by degree and then name. The logs charge for this search. There is no
guarantee of logarithmic size. Give every pair of $r$ targets the positive
clause $x_i\lor x_j$. Any first bag has size $r$. At $r=12$ the table tried
8,190 branches and printed just 44 gates.

### 4.2 Buy only the differences

Can we exploit all the work that disappeared? Keep each factor as a circuit with
temporary literals for remaining assignments. At $x$ take the conjunction $H$ of
the factors still using $x$. Replace those factors by the single circuit

$$
(p_x^-\land H[x=0])\lor(p_x^+\land H[x=1]).
$$

The same invariant proves correctness. Here are the exact shortcuts we tried.

1. Store the set of temporary target names below each gate. In each restriction
   reuse a gate unchanged if the set omits $x$. Visit each affected gate once
   per branch, recording its replacement.
2. Sort the two children of each commutative gate by wire number. Give identical
   triples of operation and children just one name. Fold constants, repeated
   children and complementary temporary literals. The two **permissions** of a
   free target are both true.
3. Use absorption and factor a shared immediate child, for example
   $(a\land b)\lor(a\land c)=a\land(b\lor c)$, and the dual. Inspect at most
   four pairs of children for a common one. Combine longer lists in pairs,
   carrying an odd last item forward. No semantic equality test is used.

Factoring terminates. In the recursive join of $b$ and $c$ the sum of the sizes
of the two unfolded trees decreases. Factoring a common child back in still has
smaller total size than the original arguments, since the other copy is gone.
This observation proves termination only. Those unfolded sizes can be very
large.

Consider $k$ equalities $x_i=y_i$. Each pair costs just

$$
(p_{x_i}^-\land p_{y_i}^-)\lor(p_{x_i}^+\land p_{y_i}^+).
$$

For $k>0$, $4k-1$ gates suffice in all. We tried eliminating all $x$'s before
the $y$'s. The global variant takes **all** factors into $H$ at every step. The
local variant collects just the affected ones.

| Twelve pairs                                | Gate attempts | Distinct gates built | Gates kept |
| ------------------------------------------- | ------------: | -------------------: | ---------: |
| Global, with or without immediate factoring |       509,747 |              275,275 |     20,473 |
| Local with factoring                        |           335 |                  143 |         47 |
| Table, greedy order                         |            47 |                   47 |         47 |

The [log](experiments/results/circuits.jsonl) includes discarded gates and walks
through the earlier circuits. As a first potential, try the number of distinct
reachable gates after merging. To pay for a step, the potential before it would
have to exceed the potential after it by at least the work of the step. The
first global step takes 48 gates to 73. Even the local version has steps where
work is done and no potential is released. This particular inequality fails. The
question about _any_ polynomial accounting for these rules has a stronger answer
in §5.

### 4.3 Could we just choose the right order?

At a cut after the first endpoints of the $k$ equalities, even using only legal
masks, there are $3^k$ different residual functions. A complete assignment to
the other endpoints can tell any two different allowed boxes apart. Interleaving
the two endpoints of each pair instead leaves at most four states at any one
cut. Remember a failure, or the first endpoint's mask, until the other endpoint
arrives.

To defeat **every** ordered read-once branching program, put one positive binary
clause on each edge of an even $r$ by $r$ grid. Fix every negative permission to
one. On this restriction the output is the grid formula on the positive
permissions, since setting every permitted variable true is optimal.

Color the first half of those inputs in the program's order red and the rest
blue. If at least $r/2$ rows are mixed, there are at least $r/2$ horizontal
edges between colors. Otherwise there is a wholly red row and a wholly blue row,
so every column has such a vertical edge. Greedily take an edge between colors
and discard edges with an endpoint on or adjacent to the chosen endpoints. At
most 40 edges are discarded per choice, since the maximum degree is four. We get
an induced matching of at least $r/80$ edges.

Fix all other inputs to one. The remaining function is a conjunction of
independent two-input ORs across the cut. For every subset of the red endpoints
set exactly that subset to zero. The residual function requires the
corresponding blue endpoints. These $2^{\Omega(r)}$ different functions need
different states even if some variables were skipped. This holds after
restricting _any_ original order of the permission bits.

And yet, for every positive formula, first check that every mask is legal and
then evaluate the formula on the positive permissions. This needs only linearly
many gates. The ordered lower bound identifies a cost of remembering information
in order. It misses what the workshop can do.

### 4.4 One limit common to both constructors

Call a circuit in negation normal form **decomposable** if the two children of
each AND depend syntactically on disjoint sets of input variables. The usual
abbreviation is DNNF. The decomposability condition ignores reuse at different
places in the circuit.

**Claim.** All final circuits produced by the table and symbolic rules of
§§4.1–4.2 are decomposable on the permission bits, for every order, including
the global variant.

**Proof.** Before export impose the condition only on permission bits. Initially
no factor contains any. Keep the sets of permissions used by different current
factors disjoint. Joining factors preserves both conditions. Restriction can
only shrink a support. Joining a branch with the newly introduced permission is
safe. The branches meet at an OR.

Check the rewrites too. In factoring two ANDs under an OR the common child was
already disjoint from both remaining children. In the dual rewrite of two ORs
under an AND the common child could have no permission input at all, and the two
remaining children were already disjoint. The other simplifications only remove
occurrences or reuse the same expression. At the end no temporary variables
remain. $\square$

So a lower bound for DNNF on the right family would defeat the entire list of
proposed operations. We need a family on which we can also find a way out.

## Part II. What a successful circuit has to do

One family defeats both algorithms of §4. We will solve it another way and then
study _all_ circuits that solve it. Section 6 counts how many missing facts a
circuit has to notice. Sections 7 and 8 give an independent argument about
dividing the work.

## 5. A book that defeats every order of elimination

### 5.1 Let the Observer pin the bookkeeping too

We have $n$ people and $n$ jobs, with $n\ge1$. Each person has to get a
different job. A square array of targets $x_{ij}$ says whether person $i$ takes
job $j$. We need exactly one true entry on each line, meaning each row and each
column.

On a line $x_1,\ldots,x_n$, put $u_0=0,u_n=1$. Make the interior $u_i$
additional targets, private to this line. Impose

$$
u_i\ \longleftrightarrow\ (u_{i-1}\lor x_i),\qquad
\neg u_{i-1}\lor\neg x_i .
$$

The equivalence costs three clauses. Substitute the endpoint constants and fill
short clauses by repetition. With $3n^2-2n$ targets and $O(n^2)$ clauses, this
defines a formula $M_n$ to which we apply §2. There is one strict satisfying
assignment per permutation. The flags on a line change from false to true
exactly at its chosen position.

Now let someone pin _any_ of these targets. A pin on a prefix flag may forbid
many choices. It poses no new combinatorial problem.

**Theorem 5 (matching books).** There is a uniform $O(n^4)$-gate construction
for $E_{M_n}$ on all permission inputs. Every constructor restricted to the
decomposable outputs of §4 needs at least $\binom n{\lfloor n/2\rfloor}$ AND
gates for $n\ge2$.

**Proof of the upper bound.** On each line test every possible chosen position.
For position $j$ require $x_j$ positive, all the other entries negative, and
flag $u_i$ positive exactly for $i\ge j$. Only look up whether each required
value is permitted. Draw an edge $ij$ just if the corresponding choice passes
**both** its row and its column tests.

Any completion with Q negative gives a permutation of allowed edges. Conversely
a perfect matching supplies the same values in the row and column tests at every
cell and supplies every flag. Thus it gives a satisfying assignment respecting
every pin. If a flag or an entry has neither value permitted, a whole line has
no possible choice. The same construction therefore rejects invalid masks. On
legal pins this is [`Matching.all_pins`](lean/Knowing/MatchBook.lean).

Build the tests for the unchosen entries and their flags as common prefix and
suffix conjunctions. This costs $O(n^2)$ gates altogether. Find a matching in
stages. With the first $r$ rows matched, start at row $r+1$. From a newly
reached row visit its adjacent unseen columns, and from each newly reached
matched column visit its old partner. Record the first parent of each column.
Use a fixed order to break ties. If we reach an unmatched column, follow the
parents back and reverse the matching status of the edges on that path.

If the search fails, every reached column has a different old partner among the
reached rows. The starting row is additional. All neighbors of those rows have
been reached. More rows than available neighbors preclude any full matching. On
success the reversed path covers one additional row without dropping any. This
proves correctness by induction.

Allow $r+1$ rounds for the search and as many for tracing back. Select a first
true candidate by testing that candidate together with the negation of the OR of
all earlier ones. Prefix ORs make this linear per list. A round, including
updating parents or the matching, uses $O(n^2)$ gates. Latch any failure so the
final answer remains negative. There are $n$ stages. These fixed loops give the
claimed size and a polynomial-time printer.
[The implementation](experiments/matching.py) prints ordinary gates for the
matching algorithm as well as for the line tests. $\square$

**Proof of the lower bound.** Leave all flags free. Permit every negative cell
answer. The remaining positive permissions are the edges of an arbitrary
bipartite graph. On these inputs, all legal, $E_{M_n}$ is exactly perfect
matching. Substituting constants preserves decomposability. Apply the DNNF bound
of §7.4. $\square$

In particular even unlimited time spent selecting the order and recognizing the
local rewrites of §4 cannot make their final outputs polynomial in the book
length. Padding the book by the unary convention of §2 only costs a polynomial.
The positive result for the same family shows exactly why this is insufficient
for P versus NP.

### 5.2 Is overlap enough?

All permission functions are monotone. Turning on permission for another answer
cannot invalidate a completion. Perhaps we can simply allow AND to reuse
anything it wants and retain only AND and OR.

For the matching books this still fails, by
[Rao's lower bound for monotone matching](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf).
A monotone circuit on the permissions specializes to a monotone matching circuit
of at most the same size. It would require $\exp(\Omega(\sqrt n))$ gates. Can we
identify _where_ an unrestricted circuit needs to do something different?

After the same restriction call an input position **green** if changing that
zero to one can never turn **any** signal of the circuit from one to zero,
whatever the other inputs. Count every intermediate wire, including ones
subsequently discarded. This is a property of Boolean functions. A green input
can occur below a negation.

**Falling signals.** Suppose a size-$s$ circuit solves the matching book,
$2k^2-k\le n$, and monotone matching on side $k$ needs more than $s$ gates. Then
fewer than $k^2$ rows together with fewer than $k^2$ columns cover every green
position.

**Proof.** Suppose there are $k^2$ green edges with distinct endpoints. Label
their left and right endpoints $a_{ij},b_{ij}$ for $1\le i,j\le k$. Keep just
these $k^2$ edges variable. In each group of $k$ left endpoints with index $i$,
connect all of them to $k-1$ new private right vertices. Do the same on the
right grouping by $j$, with new private left vertices. Pair off any remaining
vertices and set every unmentioned edge to zero.

In a perfect matching each group has to leave exactly one of its members for a
variable edge. Those edges therefore pick one allowed position per row and per
column of the $k$ by $k$ array. Conversely any such choice extends by pairing
off each group's remaining members with its private vertices.

As the $k^2$ bits increase one by one, every wire is nondecreasing. At a NOT
gate the input and the output are both nondecreasing. Both must therefore be
constant on this entire cube. Substitute those constants, leaving a monotone
circuit of size at most $s$ for the smaller problem. This contradicts the
hypothesis.

Take a maximal set of vertex-disjoint green edges. Its endpoints cover all green
edges, since an uncovered one could be added. The set has fewer than $k^2$
edges, as required. $\square$

For polynomial $s$, take $k$ a sufficiently large constant times $(\log n)^2$,
rounded up. For large $n$ the size and space hypotheses hold. Outside
$O(\log^4 n)$ rows and as many columns **each** input can turn some signal off.
The witness settings may differ from input to input. A single wide OR followed
by NOT could have this behavior. How much evidence of absence has to turn up on
an individual input?

## 6. What did the successful circuit learn was missing?

A clerk comes back with a matching. You've checked all $n$ edges on the list.
How many _other_ edges must you check are absent?

None. The list alone is a proof.

Now ask an apparently similar question. The clerk shows you the output of a
circuit. Prove that **this circuit** produced a one, using the rules for its
gates. Even if the only edges present are those on the list, you may have to
establish a great many zeros.

### 6.1 Which proofs are we counting?

Use binary AND and OR with positive and negative literals at the leaves. This is
**negation normal form**. An ordinary Boolean circuit of $s$ gates can supply
both polarities of every wire with at most $2s$ binary gates. For the other
polarity of an AND take the OR of the two opposite inputs, and conversely. NOT
exchanges the names. Keep the two wires for later use.

A **trace** of a one takes one successful child of an OR and both children of an
AND, down to true literals or constants. Unfold just these choices. A wire used
twice can be justified twice, even by different choices. Count the gates of the
shared circuit once. Count the distinct input positions whose absence the trace
uses, however often it uses them. We call this last count its **negative
width**.

Write $P_\sigma$ for the graph with exactly the edges $(i,\sigma(i))$ of a
permutation $\sigma$. Every trace there uses all $n$ of those positive edges if
the circuit is sound for matching. Otherwise delete an unused one. The trace
still works and some row is empty.

Thus minimizing this width at each permutation and taking the maximum gives
[Jukna and Lingas's negation width, Definition 1.2](https://drops.dagstuhl.de/storage/00lipics/lipics-vol126-stacs2019/LIPIcs.STACS.2019.41/LIPIcs.STACS.2019.41.pdf).
The minimal true inputs of matching are precisely the permutation graphs. We
will count the permutations that have **even one** narrow trace. The circuit can
have any number of other traces, and the positives can be repeated without
charge.

**Theorem 6A (negative width on permutation inputs).** Fix a polynomial gate
bound and a number $B>0$. There is a constant $b>0$ such that for all
sufficiently large $n$, in every circuit of that size for bipartite perfect
matching, at most a fraction $n^{-B}$ of the $n!$ permutations have a trace of
negative width at most

$$
b\,\frac{n^2}{(\log n)^3}.
$$

The theorem applies to the matching restriction of any circuit for the book in
§5. Fixed permission bits contribute no edges. We can leave them as constants
and count only negative tests of the varying inputs.

### 6.2 Keep some rows

Suppose a fraction $\eta$ of the permutation inputs have a trace using at most
$w$ absent edges. Choose one such trace at each of them.

For $\sigma$ one of these permutations, keep a set $S$ of rows and free the
rectangle $S\times\sigma(S)$. Outside the rectangle keep the input equal to
$P_\sigma$. The remaining question is perfect matching on $S$, with column
$\sigma(j)$ now named $j$. Replace every negative leaf inside the rectangle by
**false**. The resulting circuit is monotone and sound. Turning a leaf off can
lose acceptances. Every retained acceptance extends to a full matching and the
fixed edges outside use exactly the other vertices.

![A permutation with two rows retained. One negative test stays outside the free square. A second choice of rows would bring it inside.](figures/window.svg)

_Figure 3._ The permutation determines the matching columns. A trace survives
when no marked zero has both endpoints in the retained problem.

Choose each row independently with probability $p$. A negative test of $(i,j)$
is lost if $i$ and $\sigma^{-1}(j)$ are both chosen. Those two rows are
distinct. Several tests can share a row. Nevertheless the probability all the
tests survive is at least $(1-p^2)^w$.

To see this, condition on having avoided any initial list of forbidden pairs.
Declining one more row can only help satisfy the condition. Among the choices of
the other rows, those allowing this row to be present also allow it to be
absent. Its conditional inclusion probability is at most $p$. After requiring it
to be present, the same argument applies to the other endpoint. Thus at each
step the conditional probability of including the forbidden pair is at most
$p^2$. Multiplying proves the claim, with the zero probability endpoints
following directly.

Since $\mathbb E[2^{-|S|}]=(1-p/2)^n$, the probability of both survival and
$|S|\ge k$ is at least

$$
L=(1-p^2)^w-2^k(1-p/2)^n.
$$

### 6.3 One circuit has to answer many questions

There's a trap here. We just used a particular permutation to decide which
circuit to keep. Have we proved anything about a _single_ circuit on a variety
of inputs?

Fix $S$. Choose a uniform permutation $\rho$ to specify the free columns and the
matching outside. Independently choose a uniform permutation $\pi$ of $S$,
extended by the identity elsewhere. The product $\sigma=\rho\circ\pi$ is uniform
on all $n!$ permutations, even for this fixed $S$. Its rectangle and exterior
agree with those specified by $\rho$. For **fixed** $S,\rho$ the very same
monotone circuit answers all the inputs $\pi$. In particular it accepts each
whose selected trace survived.

Consequently, if every sound monotone circuit of size at most $s$ on each side
length from $k$ through $n$ covers at most a fraction $\delta$ of its
permutations, then

$$
\eta L\le\delta. \tag{1}
$$

Here and below $s$ counts binary gates in negation normal form. A restricted
gate is made at most once. The choice of the successful trace in the proof is
free. We never give it to the circuit.

How much easier could partial coverage be? On a smaller side of length $m$, let
the fraction covered be $u>0$. Permute the columns and take the OR of $r$
copies. We can make at most $m!(1-u)^r$ permutations remain uncovered. Indeed,
for each uncovered permutation a uniform column permutation covers it with
probability $u$. Some choice does at least as well as this average. Repeat. All
the copies are sound. Once every permutation is covered, monotonicity accepts
every graph containing one.

If full monotone matching on that side needs at least $M$ gates, we get

$$
u\le \frac{(n^2+2)(s+1)}{M}.
$$

Take $r=\lceil(n^2+1)/u\rceil$. Then $m!\le e^{n^2}$ and the number missed is
less than one. The cost including the OR is at most $r(s+1)$. This is a counting
argument. We need no efficient way to find the column permutations.

### 6.4 Pick the size of the remaining problem

Here is the finite statement proved by
[`Split.negative_width`](lean/Knowing/Width.lean). Take an integer $t\ge8$ with
$4t^2\le n$, and $0<c\le1$. Suppose that on every side length from $t^2$ through
$n$, monotone matching needs at least $\exp(2ct)$ gates. Then

$$
8wt^3\le c n^2
\quad\Longrightarrow\quad
\eta\, e^{ct}\le 2(n^2+2)(s+1). \tag{2}
$$

Take $k=t^2$ and $p=2t^2/n$. Since $p\le1/2$,

$$
(1-p^2)^w\ge e^{-2wp^2}\ge e^{-ct},
\qquad
2^k(1-p/2)^n\le e^{-(1-\log 2)t^2}\le \tfrac12 e^{-ct}.
$$

For the first inequality use $(1-x)(1+2x)\ge1$ for $0\le x\le1/2$ and
$e^{2x}\ge1+2x$. Consequently $L\ge e^{-ct}/2$. Substitute the partial coverage
bound with $M=e^{2ct}$ into (1).

[Rao, Theorem 1 and Corollary 2](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf)
give an $\exp(\Omega(\sqrt m))$ monotone gate lower bound, even with a gap
between the positive and negative instances. The report counts vertices on both
sides. On our $m$ by $m$ bipartite graphs there are $2m$ vertices. This supplies
a fixed $c>0$ in (2) for all sufficiently large $t$. This estimate supplies the
external hypothesis in the Lean theorem.

For a fixed polynomial bound on $s$, put $t=\lceil C\log n\rceil$. Choose $C$
sufficiently large that the right hand side of (2) times $e^{-ct}$ is at most
$n^{-B}$. Taking $b$ sufficiently small gives $8wt^3\le cn^2$ for
$w=\lfloor b n^2/(\log n)^3\rfloor$. This proves Theorem 6A.

### 6.5 Can a small circuit afford that many tests?

Yes. In each column mark its **first** incident row, in order from top to
bottom. Accept if every row gets a mark. A column can give its mark to at most
one row. With $n$ rows and $n$ columns, success gives a perfect matching.

This test alone can miss matchings. OR it with the complete algorithm in §5. On
every permutation input the first test suffices. It uses each positive edge just
once and checks the zeros above it. The number of distinct negative tests is
exactly

$$
0+1+\cdots+(n-1)=n(n-1)/2.
$$

Prefixes shared down each column give a quadratic number of extra gates. We have
bounded the necessary negative width to within a factor of order $\log^3 n$ for
polynomial-size circuits. The extra tests can run together and their results can
be reused. They don't demand superpolynomial work.

### 6.6 How many NOT gates?

A circuit could obtain many of its negative tests by negating a few large
disjunctions. Let's also count the actual NOT gates, before passing to negation
normal form.

**Negations on one matching matrix.** If a circuit of $s$ total gates, $b$ of
them NOT, computes matching on side $n$, there is a monotone circuit of at most
$s$ gates for matching on any side $m$ with $2^b m\le n$.

This uses the conjunction version of
[Cruz's disjunction argument, Lemma 1](https://eccc.weizmann.ac.il/report/2026/361/download/).
See also
[Kardeş's construction with recursive majority](https://eccc.weizmann.ac.il/report/2026/354/download/).
The useful point for our book is that one matching matrix already contains the
required conjunctions.

**Proof.** Use a block diagonal graph with two independent square blocks $X,Y$
of equal size. All other edges are absent. If necessary first pad by isolated
matched pairs. The output has to be $P(X)\land P(Y)$ where $P$ is matching on
the smaller side.

For $b>0$, let $g(X,Y)$ be the input of the first NOT in a topological order. It
is monotone. Replace that NOT by an extra wire $z$, writing the resulting output
as $H(X,Y,z)$. Keep all the other wires, including $g$. Write $J$ for the
complete block.

- If some $Y_0$ has $P(Y_0)=1$ and $g(J,Y_0)=0$, fix $Y=Y_0$. Then $g(X,Y_0)=0$
  for every $X$. Use $z=1$. The output is $P(X)$.
- Otherwise $g(J,Y)$ is true whenever $P(Y)$ is true. Fix $X=J$ and use
  $g(J,Y)\land H(J,Y,0)$. When $g$ is true we used the right negation value.
  When it is false the correct answer is false.

We lost one NOT and added at most one AND. There is no duplication of the part
computing $g$. Repeat, starting if convenient at side $2^b m$ by padding.
$\square$

This [finite reduction](lean/Knowing/Diagonal.lean) and the same external
monotone bound imply that a polynomial-size circuit family must use at least

$$
 \log_2 n-2\log_2\log_2 n-O(1)
$$

NOT gates. Indeed at side $\lceil C(\log_2 n)^2\rceil$ monotone size already
exceeds the polynomial for sufficiently large $C$. This is a bound in terms of
the **side**. The number of edge bits is $n^2$.

For comparison, restrict how the algorithm can choose _where_ to use its
nonmonotone information. Count the edges and give a label depending only on that
count. Permit the label to select any one of $q$ monotone circuits of size at
most $s$, for free. Then, whenever monotone matching on side $m\le n$ requires
more than $s$ gates,

$$
 (n-m)^2 < n+q m^2.
$$

**Proof.** Otherwise among the $q+1$ counts $n+i m^2$ for $0\le i\le q$, two
counts $x<y$ select the same circuit. Use a variable block of side $m$ and a
fixed block of side $n-m$ with $x-m$ edges including the diagonal. This is
possible since $n\le x<y\le(n-m)^2$.

For a permutation in the variable block the count is $x$, so the selected
circuit accepts. By monotonicity it accepts every positive instance on that
block. For a negative instance add edges **only** in the fixed block until the
count is $y$. We can do this since $y-x\ge m^2$ and the fixed block alone has
room for $y$ edges. The answer stays negative. The very same circuit must reject
there, hence also before adding those edges. Thus it solves the smaller problem
on every input. $\square$

Taking $m$ as above, [this bound](lean/Knowing/Counts.lean) requires
$2\log_2 n-4\log_2\log_2 n-O(1)$ bits of count information for polynomial size.
The full count uses $\lceil\log_2(n^2+1)\rceil$ bits. It really suffices. When
the count is $k$, a particular bit is zero exactly when at least $k$ of the
other bits are one. Compute all these thresholds with monotone gates, then use
the circuit of §5 with both polarities available. The threshold for at least $j$
ones in the first $i$ bits is the OR of the previous threshold for $j$ and the
previous threshold for $j-1$ conjoined with bit $i$. Initialize the zero
threshold true and impossible thresholds false.

This is the
[slice construction of Berkowitz](https://pages.cs.wisc.edu/~dieter/Papers/kinne-dissertation.pdf#page=144).
A NOT gate in an unrestricted circuit can depend on much more than the edge
count. We cannot apply the second lower bound to such gates.

### 6.7 One matching problem needs nearly all the negations

Here is our stronger result. There are $n^2$ inputs. A NOT can be used anywhere
and its result can be used any number of times. It can depend on all the other
NOTs that precede it.

**Theorem 6B (one matching matrix).** For every fixed polynomial size bound, a
Boolean circuit of that size deciding bipartite perfect matching on an $n$ by
$n$ matrix needs at least

$$
 2\log_2 n-9\log_2\log_2 n-O(1)
$$

NOT gates. We count binary AND and OR gates and unary NOT gates. Constants are
free. The same lower bound applies to circuits answering all the requests on
$M_n$ by the specialization in §5.

In terms of the number $N$ of input bits this is $\log_2 N-O(\log\log N)$. There
is a general upper bound of $\lceil\log_2(N+1)\rceil$ with polynomial overhead
([Fischer's theorem](https://web.vu.lt/mif/s.jukna/boolean/bool-V7.pdf#page=296)).
[Kardeş](https://arxiv.org/abs/2612.00464) and
[Cruz](https://eccc.weizmann.ac.il/report/2026/361/) obtain near-maximal
requirements from compositions of hard monotone problems. Here we want the bound
on the ordinary matching question itself.

We will make a series of changes to **one** graph. During a change we can lose
edges and make a perfect matching impossible. Between changes we only add edges
and restore a perfect matching. Each loss looks like a gain to sufficiently
small monotone tests, in a sense we'll specify. This makes the number written on
the inputs to the NOT gates go up, on average. It can't go up very many times
without using a lot of bits.

The difficulty is to fit nearly $n^2$ changes into a graph on just $2n$
vertices. Simply placing the problems side by side, as in §6.6, would use up the
vertices far too quickly.

### 6.8 A number which counts the changes

**Proof.** Order the $b$ NOT gates in computation order. Read their **inputs**
as a binary integer $h$, most significant first. Write $C$ for the output bit.
Adding edges cannot decrease $h$. Up to the first disagreement all earlier NOT
answers are fixed, so the input to that gate is computed monotonically. The
disagreement can only be an increase.

For each integer $0\le j<2^b$ there is a monotone circuit of at most
$(b+1)(s+1)$ gates, for original size $s$, testing

$$
 h+C>j .
$$

Use the bits of $j$ as guesses for the inputs to the NOT gates. Replace the
outputs of those gates by the opposite constants. Compute the resulting monotone
signals at the $b$ inputs and at the output of the circuit. Start with the
latter. Working backwards over the $b$ positions, OR in the corresponding signal
if that bit of $j$ is zero, and AND it in if the bit is one. At the first wrong
guess, reading from the most significant end, the signal is correct and settles
the comparison independently of all later guesses. If all guesses were right,
$C$ settles it. This even works for a nonmonotone output.

Suppose we have $L$ pairs of random graphs $(P_t,D_t)$ for $0\le t<L$ with the
following properties.

1. $P_t$ always has a perfect matching. $D_t$ never does.
2. $D_t\subseteq P_{t+1}$ under a common choice of the randomness. At the end
   take $P_L$ to be the complete graph.
3. Every monotone test $f$ within the last gate budget satisfies

   $$
   \Pr[f(P_t)=1]\le\Pr[f(D_t)=1]+1/K,\qquad K=L^2+1.
   $$

Sum over the $2^b$ tests. Exactly $h+C$ of them accept. It follows that

$$
 \mathbb E h(P_t)+1\le\mathbb E h(D_t)+2^b/K
 \le\mathbb E h(P_{t+1})+2^b/K.
$$

Add these inequalities. Since $0\le h\le 2^b-1$ we have $L\le 2^b-1+L2^b/K$. If
$2^b\le L$ the last term is strictly less than one. Consequently **$2^b>L$**.
Lean checks [the tests](lean/Knowing/Transcript.lean) and
[the sum](lean/Knowing/Stages.lean) with integer counts.

### 6.9 What change can fool the tests?

Let a block be a square of side $m$. Fix $0<q<m$. Compare the following
independent experiments.

- $X$ is a uniform permutation matrix.
- $Y$ has every edge incident to a chosen row or a chosen column, and no others.
  Choose $q$ rows and $q$ columns uniformly and independently.

A matching in $Y$ uses at most $2q$ edges. We claim that if a monotone circuit
accepts $X$ with probability greater than its acceptance probability on $Y$ plus
$1/K$, there is a monotone circuit distinguishing **all** graphs with a perfect
matching from **all** graphs without a matching of size $q$. The size increase
is polynomial in $m,K$ and the original gate budget.

Here are details of the amplification. The
[integer proof](lean/Knowing/Boost.lean) uses no independence estimate. Regard a
relabeling of the test by row and column permutations as a voter. On any fixed
pair $x,y$ from the two experiments the average vote on $x$ exceeds the average
vote on $y$ by more than $1/K$. This follows because relabeling either fixed
graph uniformly produces the corresponding distribution.

We want a single list of voters on which every $x$ beats every $y$. Give each
pair weight one. Put $u=2K$ and $B=u(u+1)$. For each new voter multiply its
pair's weight as follows.

| Votes on $x,y$ | Multiplier |
| -------------- | ---------- |
| $1,0$          | $u^2$      |
| $0,1$          | $(u+1)^2$  |
| Equal          | $B$        |

Relative to $B$, a favorable vote saves $u$ and an unfavorable vote costs $u+1$.
The excess probability of favorable votes is greater than $1/K$. The mean saving
is therefore greater than $u/K-1=1$. Some voter leaves total weight at most
$B-1$ times its old value. Choose it and repeat, allowing reuse.

There are at most $(m!)^4<2^d$ pairs even with repetitions, for $d=4m^2+1$. Take
$T=Bd$ votes. Since $2(B-1)^B\le B^B$ by the binomial theorem, the final total
is strictly less than $B^T$. Any pair on which $x$ failed to win would alone
have weight at least $B^T$. Hence a threshold one above the largest negative
vote count works on every pair. For tests of size at most $s'$ the
[threshold circuit](lean/Knowing/Ballot.lean) takes at most $T(s'+2T)$ gates, by
the recurrence in §6.6.

A graph with a perfect matching contains some $x$. In a graph with no matching
of size $q$, take a largest matching. Every edge meets one of its endpoints or
we could enlarge it. Extend its row and column sets to size $q$ each. Thus this
graph is contained in some $y$. Monotonicity gives the claimed worst-case
distinction. This proves the claim.
[Lean checks the relabeling and covering argument](lean/Knowing/InversionBound.lean).

We use
[Rao's Theorem 1](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf)
with $2m$ vertices. It gives an $\exp(\Omega(q/\sqrt m))$ monotone size lower
bound for this distinction. We will choose $m,q$ to make the amplified budget
smaller than this bound. Then replacing $X$ by $Y$ gives condition 3, even if
the same block occurs many times, provided all the other bits can be fixed
independently of this replacement.

### 6.10 When will we last need this arc?

Make a list of $L$ directed paths from a source to a sink. Every path visits one
vertex in each layer. The paths can pass through the same vertices and use the
same arcs. At stage $t$ keep all arcs seen on the list through path $t$. Call an
arc **finished** if its last use is at or before $t$.

Here is the property we want. At each stage there is a cut with the source
inside and the sink outside such that at most $w$ arcs leave it and every one of
them is finished. It is important to count **every** arc seen so far. Mixing
parts of two paths may give paths that were never on our list.

Suppose the list has this property and $2qw<m$. Give each vertex $m$ rows and
$m$ columns in a single matching matrix. Include identity edges within each
vertex except the source. Include the identity from the sink back to the source.
An arc from $i$ to $j$ gets a block from the rows of $i$ to the columns of $j$.

Choose independent samples $X_j,Y_j$ as in §6.9, one pair for each **time** $j$.
An arc first appears with block $X_j$, where $j$ is its **last** use. At step
$j$ change it to $Y_j$ and leave it that way. All arcs last used together get
the same block. Use $P_t$ just before the changes at $t$ and $D_t$ just after.

- In $P_t$ every arc of the current path carries a permutation. Use it. With the
  return to the source and the identities at unused vertices this gives a
  perfect matching.
- In $D_t$ at least $m$ rows inside the cut would have to match outside. The $m$
  columns of the source have no incoming edges from inside. But each departing
  block supplies at most $2q$ matching edges, even with all other choices
  unrestricted. This is impossible.
- To get from $D_t$ to $P_{t+1}$ we only add blocks. And if we fix every sample
  except the pair indexed by $t$, each matrix bit in the current comparison is a
  constant or a copy of a bit of the one block being changed. Thus §6.9 applies,
  then we can average over the fixed choices.

These are precisely the three conditions of §6.8. Lean checks
[the matching argument](lean/Knowing/BlockFlow.lean) and
[the treatment of shared samples](lean/Knowing/Switching.lean).

### 6.11 Fitting the paths into the graph

Take $k\ge1$, $B=2^k$ and $1\le d\le B$. We use $d$ phases numbered from zero.
In each phase visit every $k$-bit word in numerical order. There are $L=dB$
paths. Write

$$
 a_i=\lfloor a/2^i\rfloor,\qquad
 S(a)=a_0+a_1+a_2+\cdots .
$$

The sum stops when the remaining bits are all zero. Thus
$S(a)=a+S(\lfloor a/2\rfloor)$, and $S$ is strictly increasing with
$S(a)\le 2a$.

Identify a vertex by a layer and an address. Here is the path for phase $v$ and
word $a$, using the same subscripts on $v$ to erase its low bits.

| Layer                   | Address    | Action                          |
| ----------------------- | ---------- | ------------------------------- |
| $i$, $0\le i\le k$      | $v_{k-i}$  | Read the phase                  |
| $k+1+i$, $0\le i\le k$  | $v+S(a_i)$ | Jump to the word, then erase it |
| $2k+1+i$, $1\le i\le k$ | $v_i$      | Erase the phase                 |

The entrance and exit segments are binary trees traversed in opposite
directions. Each word is reached by a single jump from the phase leaf. Write
$z_i=v+S(a_i)$ for the middle addresses. The whole word is gone at $z_k=v$, the
leaf of the exit tree.

**The useful subtraction.** For an arc erasing a bit, $z_i-z_{i+1}=a_i$. Knowing
both addresses recovers the prefix $a_i$ and then the phase $v=z_i-S(a_i)$. In
particular **no two phases use the same erasing arc**. But different phases can
share vertices.

![Two paths reach the same address eight. Their next steps lead to three and four.](figures/paths.svg)

_Figure 4._ With three bits, phase zero at word five and phase one at word four
both jump to address eight. From there one can follow either path. Counting just
the paths we put in would miss the other routes.

**The cut.** At stage $(v,a)$ consider every arc seen so far. On the entrance
tree put just the current path inside. On the exit tree put just the current
path outside, considering only the vertices reached so far. A departure in
either tree uses a previous sibling at a bit where the phase has a one. The
sibling's whole interval of phases has finished. There is at most one such arc
per layer.

In the middle put the addresses **strictly below** $z_i$ inside. Include $z_0$
itself on the jump layer. The last rule at $i=k$ agrees with the exit tree since
only phases through $v$ have appeared. No jump can leave the cut. Its tail would
have to be the current phase leaf, from which only words through $a$ have been
reached.

Suppose an erasing arc from phase $u$ and word $c$ goes from inside to outside.
Call its addresses $x,y$. Then

$$
 x\le z_i,\quad y\ge z_{i+1},\quad
 c_i=x-y\le z_i-z_{i+1}=a_i.
$$

Therefore $c_{i+1}\le a_{i+1}$. Since $u\le v$, the inequality

$$
 u+S(c_{i+1})=y\ge z_{i+1}=v+S(a_{i+1})
$$

forces $u=v$ and $c_{i+1}=a_{i+1}$. Only two tails are possible. Either
$c_i=a_i-1$, the previous sibling with no remaining uses, or $c_i=a_i$. In the
latter case the tail $z_i$ is inside only at $i=0$. Then the entire word is
determined and this is the last use of that arc. The subtraction argument
excludes every future phase as well.

There are at most two departures per step. Thus $w=8k$ suffices. Lean checks
[the subtraction](lean/Knowing/Leading.lean),
[the cut](lean/Knowing/Turns.lean), [last uses](lean/Knowing/Doors.lean) and
[the number of departing arcs](lean/Knowing/Single.lean). The
[finite tests](experiments/paths.py) also search for paths after removing the
specified arcs.

### 6.12 Accounting for the size

Allow $d+1$ addresses on every layer, plus $2\lfloor B/2^i\rfloor$ addresses on
middle layer $i$. The extra widths sum to at most $4B$. Thus
[the whole graph](lean/Knowing/Schedule.lean) needs at most $(3k+2)(d+1)+4B$
vertices.

Here is the exact finite implication in
[`Inversions.lower`](lean/Knowing/InversionBound.lean). Put

$$
\begin{aligned}
 L&=d2^k, & K&=L^2+1,\\
 T&=2K(2K+1)(4m^2+1),&
 S_*&=T\big((b+1)(s+1)+2T\big).
\end{aligned}
$$

Suppose that

$$
 16kq<m,\qquad \big((3k+2)(d+1)+4\cdot2^k\big)m\le n.
$$

If no monotone circuit of at most $S_*$ gates distinguishes perfect matching on
side $m$ from the absence of a size-$q$ matching, then a matching circuit of
size $s$ with $b$ negations on side $n$ must have **$2^b>d2^k$**. Any unused
rows and columns can be matched by isolated pairs.

Take $d=\lfloor 2^k/k\rfloor$, $m=Ck^4$ and $q=\lfloor m/(32k)\rfloor$ for a
sufficiently large fixed positive integer $C$. For each large $n$ take the
largest $k$ that fits. Then

$$
 n=\Theta(C\,2^k k^4),\qquad
 k=\log_2 n-4\log_2\log_2 n-O(1).
$$

For $s$ bounded by a fixed polynomial and $b\le s$, $\log S_*=O(k)$. The
coefficient of $k$ in an eventual upper bound can be chosen independently of
$C$, since for each fixed $C$ we eventually have $\log_2 n\le 2k$. But
$q/\sqrt m\ge \sqrt C\, k/64$ for large $k$. Choose $C$ large enough for
[Rao's bound](https://homes.cs.washington.edu/~anuprao/pubs/matchinglowerbound.pdf)
to exceed $S_*$. Thus

$$
 b>k+\log_2 d\ge 2k-\log_2 k-1
  \ge 2\log_2 n-9\log_2\log_2 n-O(1).
$$

This proves Theorem 6B. $\square$

For an NP-complete example, see
[Near-Optimal Negation Bounds for CLIQUE](../clique/negations_for_clique.md). In
that problem one can store independent tests on pairs of vertices and use the
comparison in §6.8 even with two-sided error. A different
[encoding of polynomial evaluations](../clique/split_symbols.md) gives an
unconditional size bound of $2^{\Omega(n^{2/3}/\log n)}$ for monotone circuits
deciding whether an $n$-vertex graph has a clique of size $\lceil n/2\rceil$.

For perspective, here is how to get the general upper bound. Put
$b=\lceil\log_2(N+1)\rceil$, $M=2^b-1$ and let $z$ count the ones in the input.
Compute the bits of $z$ from high to low, spending a NOT on each to obtain its
complement. At bit $i$, counting from zero at the low end, add to $z$ the place
values of the **zero** bits already found. Test whether the result is at least
$M-2^i+1$. All higher places now contain ones so this is precisely bit $i$ of
$z$. Use monotone thresholds throughout, repeating bits according to their
weights. These weights sum to $O(N)$.

We now have $M-z$ in binary. For input $j$, add $M-z$ to the number of ones at
the **other** inputs. The result reaches $M$ exactly when input $j$ is zero. We
have all negated literals and can use §6.1. The upper bound and our lower bound
differ by only $O(\log\log n)$ gates of this kind. And the problem requiring so
many is in P.

### 6.13 Does the same test work backwards?

The matching proof gives an obstruction. Can we recognize **every** obstruction
to using $b$ NOT gates this way? Let $F$ be any single Boolean output on $N$
bits. We can even specify it only on part of the cube. Let $M=2^b$. Make a list
of every pair $(x,y)$ with $F(x)=1$, $F(y)=0$. Give the pairs nonnegative
integer weights $W_{xy}$, totaling $W$. A monotone test $g$ earns

$$
 D(g)=\sum_{x,y} W_{xy}(g(x)-g(y)).
$$

Ask for two monotone circuits $g,h$, each of at most $s$ gates, satisfying

$$
                 M D(g)-(M-1)D(h)\ \ge\ W. \tag{1}
$$

The tests can change every time we change the weights. This is a finite question
about distributions. We need only the two marginal distributions, though it will
be convenient to weight pairs. Include the constant tests.

**Theorem 6C (a test for each weighting).** For a family with $M$ at most
polynomial in $N$, the following are equivalent.

1. Polynomial-size circuits compute $F$ using at most $b$ NOT gates.
2. There is a polynomial size bound $s$ for which **every** weighting admits
   tests satisfying (1).

Both size changes are explicit. From size $s_0$ in 1 take $s=(b+1)(s_0+1)$. In
the reverse direction take any $d$ with fewer than $2^d$ pairs, for instance
$2N+1$. Put $T=16M^4d$. Then size

$$
                      2M\big(3T(s+2T)+4\big)
$$

suffices. We do not assume any margin beyond the weak inequality in (1). The
theorem concerns size. We have yet to find the tests or choose the weights.
Section 14 will ask how much of this we could leave undecided.

**Proof of necessity.** Add unused NOT gates to reach $b$. Use §6.8 to write $F$
as the sum of the $M$ threshold bits of $z+F$, minus the sum of the $M-1$
threshold bits of $z$, where $z$ is the integer read at the NOT inputs. For the
latter tests replace the output by zero. Choose $g$ with the highest earnings on
the first list, $h$ with the lowest on the second. Use a constant for an empty
list. The signed sum earns exactly $W$, proving (1).

[Lean obtains the two lists](lean/Knowing/SignedTests.lean) by a direct
identity. If the input to the first NOT is $a$, write $u,v$ for the two outputs
obtained by assuming $a=0,1$. Then $F=(a\lor u)+(a\land v)-a$. Apply OR with $a$
to every test in the representation of $u$ and AND with $a$ to every test for
$v$. One extra positive term in each representation makes this identity hold
also when one entire list of pairs is set to constants.

For matching we can now use **one weighting**. Give equal probability to each
stage and use its random pair. On dividing by $W$, condition 3 of §6.8 bounds
$D(g)/W$ by $1/K$. The inclusions between stages give $-D(h)/W\le 1/L$ by
telescoping. For $M\le L$ the left side of (1) divided by $W$ is at most
$L/(L^2+1)+(L-1)/L<1$. The distributions here are finite and rational, so we can
clear denominators.

There is a reason for assigning the extra vote to the first test. Take the four
inputs of an increasing chain with answers $1,0,1,0$. Any monotone bit is a
suffix. The uniform distributions on the two kinds of inputs give maximum
positive advantage zero and maximum reverse advantage $1/2$. With $M=2$ they
violate (1). With equal coefficients $2,2$ on both tests **every** weighting
would pass, since the two drops can each be exposed by a suffix. But the answer
drops twice, and one NOT permits only one drop.

### 6.14 Make a single pair of lists

Here is the [proof of sufficiency](lean/Knowing/Duality.lean). Start every pair
at weight one. At each round take **any** response $g,h$ to the current
weighting satisfying (1). Write $e=M(g(x)-g(y))-(M-1)(h(x)-h(y))$. The weighted
mean of $e$ is at least one. Put

$$
  a=2Me-2(M-1),\qquad H=4M^2,\qquad Q=H^2+1.
$$

Multiply this pair's weight by $Q-a$. Since $|a|\le H$ these are positive
integers. The new total is at most $Q-2$ times the old total.

For each pair the [multipliers](lean/Knowing/Update.lean) satisfy

$$
 (Q-a)(1+1/Q)^a \ \ge\ (Q-a)(1+a/Q)
                    = Q-a^2/Q\ \ge\ Q-1 .
$$

The first inequality is Bernoulli's inequality, also for negative integer
exponents. For $a=-j$, use $(1+1/Q)^{-j}=(1-1/(Q+1))^j\ge1-j/(Q+1)$.

After $T=(Q-1)d$ rounds the total weight is strictly less than $(Q-1)^T$, since
$2(Q-2)^{Q-1}\le (Q-1)^{Q-1}$. So on **each** pair the sum of its $a$'s was
strictly positive. Otherwise this pair alone would have at least that weight.

Let $P(x)$ count affirmative votes on the list of first tests and $R(x)$ those
on the second. Put $S=(M-1)T$. We have proved

$$
 M^2 P(x)-M(M-1)R(x) > M^2 P(y)-M(M-1)R(y)+S
$$

on every pair. The use of integer weights does not presume unit-cost arithmetic.
Each has $O(1+T\log(2M))$ bits. There can of course be exponentially many of
them.

### 6.15 Spend the last NOT correctly

Divide the second vote into $M$ bins using

$$
                   z(x)=\left\lfloor \frac{M(M-1)R(x)}{S+1}\right\rfloor.
$$

This is between zero and $M-1$. In any one bin the two subtracted terms in the
last inequality differ by at most $S$. Thus **every yes input beats every no
input in the same bin on the first vote**. Choose a threshold $t_i$ on $P$
separating them in bin $i$. Use zero or $T+1$ for a constant answer.

Consider the counter $2z+F$. All its thresholds have small monotone circuits.
The threshold $2i$ asks $z\ge i$. For $2i+1$ use

$$
 [z\ge i+1]\ \lor\ ([z\ge i]\land[P\ge t_i]).
$$

Each comparison with $z$ is one threshold on $R$. As in §6.9 the entire
threshold table of each list costs at most $A=T(s+2T)$ gates. Even if we
recompute it for each comparison, $3A+2$ gates suffice per counter threshold.
[Lean checks the bin arithmetic](lean/Knowing/Bins.lean).

It remains to read the low bit of this counter, which is below $2^{b+1}$. For
$b=0$ we have that bit already. Otherwise use one NOT on the middle threshold at
$m=2^b$. If $L_i$ denotes the old threshold at $i$, the threshold at $i$ of the
remainder modulo $m$ is

$$
                 L_{m+i}\ \lor\ (L_i\land\neg L_m),
                 \qquad 1\le i<m .
$$

The NOT is shared. The low bit hasn't changed. Recurse with one fewer NOT. If
the incoming threshold cost is $c$, we spend $c+1$ gates and the new threshold
cost is at most $2c+2$. Induction gives total cost at most $2^{b+1}(c+2)$. This
is the [quantitative parity lemma](lean/Knowing/Parity.lean). Substitute
$c=3A+2$ to finish the proof. $\square$

In particular the unrestricted polynomial-size question asks for a monotone test
with some inverse-polynomial **absolute** advantage against every weighting of
yes and no inputs. Necessity follows from (1) and §6.12. Conversely if the
advantage is at least $1/p$, take $M$ the next power of two at least $p+1$ and
use a constant as the other test. For comparison,
[Karakostas, Kinne and van Melkebeek, Theorem 2](https://pages.cs.wisc.edu/~dieter/Papers/r-monotone.pdf#page=10)
convert a distinguisher against uniform inputs to a monotone one. Here the two
distributions can both be arbitrary, and the two **directions** of the advantage
recover the specified number of negations. A [finite check](experiments/dual.py)
builds the circuits and recovers the signed lists for all 276 Boolean functions
on one through three inputs, at their respective minimum NOT counts.

## 7. How much can three answers share?

We can get an exponential bound by a different argument that needs no circuit
lower bound as input. This time we'll allow the three people answering a
question **unlimited computation**. We'll count which facts about the particular
input must suffice for each of their answers.

### 7.1 The agreement

A triple is a list of three fixed yes or no questions about a graph. Whenever
all three answers are yes, the graph must have a perfect matching. Call this
**soundness**. For example, the first person might check for a matching of the
first half of the rows into a specified set of columns. The second might do the
same for the rest. The third can always say yes.

For each permutation graph we want to explain, pick one of $q$ available
triples. Give each person a list of cells of the graph and their values. These
facts alone must force that person's yes on **every** graph agreeing with them.
The three lists together have to mention all $n$ present edges. Otherwise the
graph consisting of just the mentioned edges would fool them.

Assign each present edge to one of the people who need it. Call that person its
owner. Set

$$
l=\lfloor n/2\rfloor,\qquad m=\lceil n/2\rceil .
$$

We impose three limits.

1. No person owns more than $m$ edges.
2. At most $d$ present edges are needed by more than one person.
3. At most $w$ distinct absent edges are used altogether.

A list can be strengthened by giving everyone the repeated edges and everyone
the same union of zeros. This leaves the limits unchanged. We'll use this form.
Ownership, lists and even the choice of triple can depend on the entire
permutation.

Let $N$ count the permutations that admit such an explanation. The same
permutation with a million different explanations counts once.

### 7.2 Three exact prices

What happens if we refuse to pay two of the costs? Here are the minima for
covering **all** permutations. One triple is the smallest possible number, even
for $n=0$.

| Fixed terms | Quantity minimized     | Exact minimum |
| ----------- | ---------------------- | ------------- |
| $d=w=0$     | Number of triples      | $\binom nl$   |
| $q=1,\ d=0$ | Distinct absent edges  | $lm$          |
| $q=1,\ w=0$ | Repeated present edges | $l$           |

**Theorem 7 (balanced triples).** The table holds. More generally, write
$V(n,r)=\sum_{j=0}^{r}\binom nj 2^j$, taking out-of-range binomial coefficients
to be zero. Then

$$
\frac{N}{n!}\le
\frac{q V(n,3d)}{\binom nl}\exp(2\sqrt{6w}). \tag{3}
$$

For $n>0$ and $2d\le n$ we also have, with $x_+=\max(x,0)$,

$$
\frac{N}{n!}\le 3q(n+1)^2
\exp\left(2\sqrt{6w}-\frac{(n-2d-1)_+^2}{6n}\right). \tag{4}
$$

We prove these inequalities in §8. Notice two consequences for covering a fixed
positive fraction. If $w=o(n^2)$ and $d=o(n)$ then we need $2^{n-o(n)}$ triples.
Indeed $\binom nl\ge2^n/(n+1)$, and for $0<x\le 2$,

$$
V(n,r)\le (2/x)^r(1+x)^n .
$$

Multiply each binomial summand by the indicated bound and use the binomial
theorem. Take $x=r/n$ when $0<r=o(n)$. For example, with $256d\le n$ and
$4096w\le n^2$, full coverage requires at least $e^{n/2}/(n+1)$ triples
[even at finite sizes](lean/Knowing/Rate.lean).

As $d$ grows, the first bound becomes uninformative. The second still requires
exponentially many triples for every fixed $\epsilon>0$ with
$d\le(1/2-\epsilon)n$ and $w=o(n^2)$. At $d=l$ one triple suffices.

### 7.3 What does this say about circuits?

Suppose $n\ge2$. At every AND gate with children $a,b$ use the triple

$$
a,\qquad b,\qquad
(a\land b)\ \Longrightarrow\ \text{the graph has a perfect matching}.
$$

The third question looks like cheating. We **allow** it to ask about the whole
problem. Here is why the explanation for it can still be small.

Start with any accepting trace on a permutation graph. Its root uses all $n$
distinct positive edges. Follow a child using more than $n/2$ while there is
one. An OR in the trace has only one child. Thus we stop at an AND with each
child using at most $l$ distinct positives and their union using more than
$n/2$.

Use the two child traces and the remainder of the original trace as the three
lists. The remainder suffices to prove the implication. On any graph satisfying
its facts, truth at that AND completes the proof to the root, so soundness
supplies the matching. Other occurrences of the same gate are allowed in the
remainder. Assign the union of the two child sets to the children, resolving any
double claim arbitrarily. The remainder owns fewer than $n/2$ edges.

![Two child proofs and the rest of a trace. One named edge is required in two parts. The same gate can serve several later requests.](figures/trace.svg)

_Figure 5._ The three pieces at one use of an AND gate. Any gate shared between
the pieces keeps its identity. The lists can overlap.

Hence (3) and (4) hold with $q$ the number of distinct AND gates for the
fraction of permutation inputs having even one trace with at most $d$ positive
edges used more than once and $w$ distinct negatives. The result also applies if
we can meet the limits just across the three lists at a balanced split.
Repetition inside one list then costs nothing.
[The formal trace theorem](lean/Knowing/CircuitCost.lean) uses repetitions in
the whole trace. The [triple bound](lean/Knowing/Threshold.lean) allows the more
general interpretation.

This is where sharing matters. There could be exponentially many ways to get
from a gate to the output. Its three questions are the same for all of them.
Even two distinct gates with the same pair of child expressions can share a
triple.

### 7.4 Decomposable circuits

A circuit in **decomposable negation normal form** (DNNF) uses disjoint sets of
input variables at the two children of each AND. The sets include the variables
used negatively. See the work on
[decomposable circuits by Bova, Capelli, Mengel and Slivovsky](https://arxiv.org/abs/1411.1995).

**Corollary (DNNF gate bound).** For $n\ge2$, any DNNF for the matching
continuation function in §5 needs at least $\binom nl$ binary AND gates.

Fix the permission bits as in §5. Constants preserve decomposability. Now
replace every negative literal by true. This preserves the matching function.
Indeed, an accepting trace after the change requires only present edges. Its
erased negative requirements can all be restored by deleting edges, since no
variable occurs twice in the trace. The resulting subgraph has a matching by
correctness of the original circuit. Therefore the original graph has one too.
The reverse direction follows by keeping any original accepting trace.

Every permutation now has an explanation with $d=w=0$. Apply (3). The argument
is [checked in Lean on graphs](lean/Knowing/Decomposable.lean). It yields a
lower bound of $2^{n-O(\log n)}$ even allowing arbitrary sharing between gates.
Counting the variables of the book instead, there are $\Theta(n^2)$ of them.

### 7.5 Where the exact prices come from

With no repetitions or zeros, (3) gives the first lower bound. For equality, fix
$l$ rows. Give each of the $\binom nl$ possible image sets its own triple as in
§7.1. Each permutation has the right image for one choice. The computation
inside the individual questions is free. This proves sharpness for triples. It
gives no DNNF construction of that gate count.

**One triple with no repetitions.** Choose one explanation for each permutation.
Let $\tau$ result from swapping the images of $i,j$ in $\sigma$. Suppose $i,j$
have different owners in $\sigma$. If neither old edge is forbidden by the tests
at $\tau$, then **both** new edges must be forbidden at $\sigma$.

To prove it, suppose the new edge at $j$ is allowed at $\sigma$. Take the owner
of row $i$ at $\tau$. Use that person's list at $\sigma$ and the other two
people's lists at $\tau$. Take the graph of just the required positives. The new
edge at $i$ is unused. The other new edge is allowed, and both old ones are
allowed at $\tau$, so all the zero tests pass. The row $i$ and column
$\tau(i)=\sigma(j)$ each need an edge in the graph. Only that one person at
$\sigma$ could have supplied them. That would give $i,j$ the same owner.
Interchanging the rows proves the other half.

Thus the number of prohibitions across this swap is at least the number of its
two permutations for which the two owners differ. In particular if both differ,
a single prohibition can't suffice. Sum over all permutations and unordered row
pairs. Swapping is an involution. On each side of this comparison we count each
contribution twice. At a fixed permutation each marked zero $(i,j)$ is a new
edge of exactly one swap, of rows $i$ and $\sigma^{-1}(j)$. Among three groups
of sizes at most $m$ summing to $n$, at least $lm$ unordered pairs have
different owners. Putting as many rows as possible in one group and then another
maximizes the within-group pairs. The average number of zeros is therefore at
least $lm$.

For equality, the first question asks for an injection of the first $l$ rows
into columns with **no** edges incident to the remaining rows. The second asks
for any injection of the remaining rows. Use present edges for both injections.
Their images are automatically disjoint. On a permutation the first person
checks one $m$ by $l$ rectangle of zeros. The third person can always assent.

**One triple with no zeros.** For each row some person always needs its edge.
Otherwise choose for each person an explanation in which they don't need that
row. Mixing those three lists would leave it empty. Likewise give each column a
person who always needs its incident edge. Color each row and column by such a
person.

Choose a permutation minimizing the number of edges joining equal colors. All
such agreements have one color if there are any. Otherwise exchange the
endpoints of two differently colored agreements to remove both. Every unrepeated
edge is an agreement and must be owned by that color. There are at most $m$ such
edges, so at least $l$ are repeated.

Conversely, let one person decide perfect matching, using all $n$ edges of the
permutation as their proof. Let another check the edges in $l$ designated rows
for the existence of a neighbor. Give those rows to the second person, the rest
to the first, and let the third always say yes. Exactly $l$ positives are
repeated. The computation of the first person is unrestricted.

[The sharp construction](lean/Knowing/Sharp.lean),
[the swap bound](lean/Knowing/SwapCount.lean),
[the rectangle of zeros](lean/Knowing/Escapes.lean) and
[the repetition threshold](lean/Knowing/Repetition.lean) give the three finite
statements.

## 8. Counting explanations without expanding a circuit

Here we prove (3) and (4). The difficulty is that the people can use negative
facts. An edge required by one person's list for a permutation can be forbidden
by another's list for a different permutation. We need a way to mix lists that
are compatible.

### 8.1 Put them in the same graph

Fix one triple and a set of $M$ permutations it explains. Pick one explanation
per permutation. Keep each of the $n^2$ possible edges independently with
probability $p=1/(1+z)$, with $z\ge0$. An explanation **survives** if the graph
contains its permutation and none of its marked zeros. Let $X$ be the number
surviving. We have

$$
\mathbb E X\ge M p^n(1-p)^w .
$$

Two survivors can exchange people's lists freely. Form a graph containing just
the positives in the three selected lists. It lies inside the sampled graph, so
every selected negative test passes. Soundness gives a perfect matching in this
smaller graph.

Write $h(\sigma,\tau)$ for the number of common edges. The probability of joint
survival is at most $p^{2n-h(\sigma,\tau)}$. Thus to bound $\mathbb E X^2$ we
can fix $\sigma$, find a necessary condition for $\tau$ to survive with it, and
bound the weighted count

$$
\sum_{\tau\ \text{meeting the condition}} (1+z)^{h(\sigma,\tau)} .
$$

If this is at most $D e^{3z}$ for every $\sigma$, then
$(\mathbb E X)^2\le\mathbb E X^2\le M p^{2n}D e^{3z}$. Cancel for $M>0$. For
$w=0$ use $z=0$ and keep every edge. For $w>0$ take $z=\sqrt{2w/3}$. Since
$1/(1-p)=1+1/z\le e^{1/z}$, in both cases

$$
M\le D\exp(2\sqrt{6w}). \tag{5}
$$

The bound includes $M=0$. Sum over the $q$ triples. All that remains is to
supply $D$.

### 8.2 The price of an agreement

Consider all bijections between two specified sets of size $a$. At each source,
at most one destination earns a factor $1+z$. All other choices earn one. The
sum of the weights is at most

$$
\sum_{j=0}^a \binom aj (a-j)!\, z^j
= a!\sum_{j=0}^a z^j/j!
\le a! e^z .
$$

Expand each factor as $1+z$. Mark the $j$ sources at which the $z$ was taken.
There are at most $(a-j)!$ completions once those images are specified.
Incompatible choices give none. We can use this on separate blocks even if some
preferred destinations lie outside their blocks. See
[the bijection count](lean/Knowing/Weight.lean).

### 8.3 When little is repeated

Color each row by its owner at $\sigma$. Give the column $\sigma(i)$ the color
of row $i$. Follow $\tau$ from each row to a column and write down its color.
How different can this word be from the original row colors?

Consider $i$ unrepeated at $\tau$, and let $b$ be its owner there. Mix the list
of $b$ at $\sigma$ with the other two at $\tau$. The $\tau$ edge at $i$ is
missing from the latter two. Row $i$ and column $\tau(i)$ must both be covered
by $b$'s list at $\sigma$. If neither $i$ nor $\sigma^{-1}(\tau(i))$ is repeated
there, the two colors agree. The three exceptional sets have at most $d$
elements apiece. There are at most $V(n,3d)$ possible words.

For a fixed word, $\tau$ maps the rows showing each color to the columns of that
color. If their numbers disagree the word contributes nothing. Otherwise call
the three counts $a_1,a_2,a_3$. The count of §8.2, with preferred destinations
from $\sigma$, gives at most $e^{3z}a_1!a_2!a_3!$. The factorial product is at
most $m!l!$. Transferring one element from a smaller nonempty group to a larger
one that still has room multiplies the product by
$(a_{\mathrm{large}}+1)/a_{\mathrm{small}}$. Fill one group to $m$, then combine
the remaining two.

We may take $D=V(n,3d)m!l!$ in (5). This proves (3).

### 8.4 When nearly half can be repeated

Write $R$ for the repeated rows at $\sigma$, $s=|R|$, and $A_b$ for the other
rows owned by $b$. If $2d\le n$, at least $n-2d$ rows are unrepeated at both
permutations. Some person $b$ owns at least $k=\lceil(n-2d)/3\rceil$ of these at
$\tau$.

Take that person's list at $\sigma$ and the other two at $\tau$. Let $\pi$ be a
perfect matching in the mixed graph. Let $U$ contain the rows where $\pi$ uses
an edge supplied by the first list, assigning ties to that list. We have

$$
\pi|_U=\sigma|_U,\qquad
\pi|_{U^c}=\tau|_{U^c},\qquad
\sigma(U)=\tau(U).
$$

The last equality holds because the images of the complements agree for $\pi$
and $\tau$. All $k$ selected rows require a $\sigma$ edge, since the other two
lists can't supply them. Therefore

$$
U\subseteq A_b\cup R,\qquad |U\cap A_b|\ge k.
$$

![The first list supplies the matching in two rows. The other lists supply the rest. The two original permutations agree on the image of this pair of rows.](figures/invariant.svg)

_Figure 6._ On a set of rows a mixed matching can change the partners. It has to
leave exactly the same columns available to the other rows.

For fixed $b$, $u=|U\cap A_b|$ and $v=|U\cap R|$, there are at most
$\binom{|A_b|}u\binom sv$ choices of $U$. Each costs at most
$e^{3z}(u+v)!(n-u-v)!$ by §8.2 on the two blocks, allowing a third empty block.
Divide by $n!e^{3z}$. The total for this choice of sizes is at most

$$
\frac{\binom{|A_b|}u\binom sv}{\binom n{u+v}}
\le \frac{\binom m u}{\binom{n-d}u}
\le \left(\frac m{n-d}\right)^k .
$$

Indeed we can choose $u$ from $n-d$ and $v$ from $s$ disjoint positions in the
denominator. In the last ratio the successive factors are
$(m-j)/(n-d-j)\le m/(n-d)$. We need only consider feasible sizes, so
$u\le m\le n-d$.

Sum over three people and at most $(n+1)^2$ choices of sizes. Put
$h=(n-2d-1)_+$. Then $k\ge h/3$ and $1-m/(n-d)\ge h/(2n)$. Use $1-x\le e^{-x}$
to get

$$
D=3(n+1)^2 n!\,e^{-h^2/(6n)} .
$$

Substituting in (5) proves (4). [The invariant set](lean/Knowing/Invariant.lean)
and [the count](lean/Knowing/StableCount.lean) use exactly the same
[second moment argument](lean/Knowing/Bound.lean) as the first bound.

## Part III. Calculating probabilities and finding proofs

Can we measure the work of a general circuit by asking it to combine answers to
many questions? Section 9 tries this and finds a sharp change in cost for a
question about probability. Section 10 asks what it costs to find a proof or
save a single negation.

## 9. Can we count what a general gate does?

### 9.1 Make it answer across many cuts

Every way of splitting the targets gives a matrix. Its entry at $(u,v)$ is the
answer to the combined pin request. The natural first measure of information
across the cut is the logarithm of its rational rank. To include zero matrices
use $\log_2\max(1,\operatorname{rank})$.

An input wire has rank at most one. NOT costs at most one additional unit of log
rank, by subtraction from the all-ones matrix. AND takes entrywise products.
Expand the two matrices as sums of rank-one matrices. The product is a sum of at
most the product of their ranks of such matrices. OR follows by complementing.
Fan-out makes exactly the same matrix available to every consumer.

Now try adding the estimates up. Counting both arguments every time can pay over
and over for the same work. A single cut has log rank at most the number of
input bits. An average over cuts still has this ceiling. A sum over
exponentially many cuts would need an explanation of how even one gate pays for
all its effects.

For an equality pair the matrix on legal pins in order $-,+,$ free is

$$
\begin{pmatrix}1&0&1\\0&1&1\\1&1&1\end{pmatrix}.
$$

Its determinant is $-1$. Taking $k$ pairs across the cut gives a tensor power of
rank $3^k$. At four pairs we counted 81 different rows at this cut. Minimizing
the maximum row count over all orders gives four. The linear circuit of §4 works
at every cut simultaneously.

We tried recording instead which pairs of requests each new wire distinguishes.
Every two distinct requests already differ on an input wire. If orientation
matters, the complements supply both directions. If the output is monotone and
we want a one versus a zero, some input alone already separates them in the
correct direction. Demanding that one gate solve a whole collection of
distinctions can go too far in the other direction. For example a single AND
distinguishes every input starting with 11 from every input starting with 00,
regardless of any number of later bits.

We can measure joint cost exactly at very small sizes. Store the set of truth
tables already computed, initially the constants and the input bits. At each
step add any new table obtainable by AND, OR or NOT. Repeating a table has no
benefit with arbitrary fan-out. Increase the budget from the number of missing
outputs. A failed state rules out every revisit with no more remaining budget.
The search therefore examines every potentially shortest program up to these
identifications.

In this test the auxiliary outputs are the restrictions fixing any one input bit
either way, considered as functions on the original domain. All operations cost
one gate.

| Function            | Just the output | Just the restrictions | Both together |
| ------------------- | --------------: | --------------------: | ------------: |
| XOR                 |               4 |                     2 |             5 |
| XNOR                |               4 |                     2 |             5 |
| Two-way multiplexer |               4 |                     5 |             6 |
| Majority of three   |               4 |                     6 |             8 |

[The exact searches](experiments/results/cuts.jsonl) also include the permission
functions for all 16 relations on two targets, this time fixing one whole mask
per restriction. The full relation takes three gates including legality, the
restrictions two, and the joint program three. Equality takes three, two and
five. A sum can overcount. And even the exact joint cost can **overstate** what
a decider owes us. It need only give one answer per evaluation. Asking for the
minimum cost of the output alone is the original circuit problem.

### 9.2 Give a request a probability

Here is a more severe test. Use a fresh coin for each target $i$. With
probability $p_i$ leave it free. Otherwise pin it negative. For the fixed book
$B(F)$, let $P_F(p)$ be the probability that Q can favor B. How much harder is
it to answer

> Is this probability greater than one half?

than to answer the original question after I have tossed the coins?

We'll use only **positive two-literal clauses**. Each actual request then takes
a linear number of gates, by §4. For coins with outcomes $v\in\{0,1\}^r$ the
greatest permitted assignment is $v$. Independence therefore gives

$$
P_F(p)=\sum_{v\,:\,F(v)=1}
 \prod_{i:v_i=1}p_i\prod_{i:v_i=0}(1-p_i).
$$

This is the unique multilinear polynomial agreeing with $F$ on the Boolean cube.
Uniqueness follows by writing a polynomial affine in one variable as
$(1-x)f_0+xf_1$ and proceeding by induction. The same formula defines a formal
polynomial over any field.

**Theorem 8 (random permissions).** Count occurrences in distinct clauses before
repeating slots. Join two variables by an edge for their clause.

1. If each variable occurs at most twice, the probability has a linear-size
   arithmetic circuit.
2. At three occurrences there are polynomially constructible families with a
   planar bipartite clause graph for which even approximating the formal
   polynomial in the sense of §9.4 takes superpolynomial arithmetic circuit size
   over every fixed field.
3. On a family with these same restrictions, even deciding the strict majority
   question takes superpolynomially many steps in the exact arithmetic and
   comparison model of §9.5. This holds with bounded-error random bits and even
   if correctness is required only for rational probabilities.

Size here is measured against the number of targets and clauses. The separation
persists with polynomial padding, including the row encoding. The last claim
counts operations independently of precision. The bit length of the rational
inputs will matter very much.

**Proof of part 1.** Remove duplicate clauses and treat single-variable
requirements as weights forbidding a value. Every component is a path, a cycle
or an isolated vertex. Sum over values in order along a path, keeping the two
totals for the last variable. Multiply by its coin weight when appending it and
omit a transition with both endpoints zero. On a cycle try the first value both
ways and check the closing edge. Multiply component totals. This uses each coin
exactly once per term. In fact the full multilinear extension with independent
positive and negative permission probabilities $p_i^+,p_i^-$ is just as easy.
Use weights $p_i^+$ and $(1-p_i^+)p_i^-$ for the two greatest permitted values.
Illegal requests contribute zero. $\square$

### 9.3 A coefficient that knows exact covers

[Hrubeš, Theorem 1](https://eccc.weizmann.ac.il/report/2015/067/download/)
already gives hardness of multilinearizing positive two-literal formulas over
arbitrary fields. We'll give the reduction we need, including the occurrence
bound. It helps explain where extra work enters.

Take $N$ vertices and a list of nonempty bundles $h_e$ of vertices. Different
names may give identical bundles. Make one target $a_v$ per vertex and one $x_e$
per bundle. Use the positive formula

$$
F_h=\bigwedge_{e}\bigwedge_{v\in h_e}(a_v\lor x_e).
$$

Use coin probabilities $u_v$ and $1-y_e$ respectively. On the Boolean cube, a
bundle with $y_e=1$ requires all its vertices. The answer is

$$
\prod_e\left(1+y_e\left(\prod_{v\in h_e}u_v-1\right)\right).
$$

This small product needn't be multilinear in the $u$'s. Expand it, then replace
every positive power of an individual $u_v$ by $u_v$. That keeps the Boolean
values and hence gives exactly $P_{F_h}(u,1-y)$. The result is

$$
\sum_{S}\ \sum_{T\subseteq S}
(-1)^{|S\setminus T|}
\prod_{e\in S}y_e\ \prod_{v\in\bigcup_{e\in T}h_e}u_v .
$$

**Only now** put $u_v=t$ and $y_e=z^{|h_e|}w_e$. The coefficient of $t^Nz^N$ is

$$
\sum_{S\,:\,\text{each vertex covered exactly once}}
\ \prod_{e\in S}w_e . \tag{6}
$$

Indeed $T$ has to cover all $N$ vertices and $S$ has just $N$ incidences
available. Since $T\subseteq S$ and each bundle is nonempty, $T=S$ and there can
be no repetition. Every exact cover contributes once with positive sign.
[Lean checks this calculation](lean/Knowing/Multilinear.lean) over an arbitrary
commutative ring.

There is a simple example. Let the bundles be all pairs of a row and a column.
The coefficient is the permanent. In characteristic two the permanent agrees
with the determinant. We want the same test to work in that characteristic too.

### 9.4 Three occurrences suffice

**Proof of part 2.** The Hamiltonian cycle polynomial on $m$ points is

$$
H_m(X)=\sum_{\sigma\text{ one cycle}}\prod_i X_{i,\sigma(i)}.
$$

The sum has one term per directed cycle. We will obtain this polynomial as (6),
with only polynomially many vertices and bundles.

Start with a Boolean wire per possible directed arc. Check that there is exactly
one chosen arc out of each point and one into each point. This checks for a
permutation. Starting at point 0, mark reachable points in $m-1$ rounds. In each
round keep all marks and mark the end of every chosen arc whose start was
marked. Require all points marked. This checks that the permutation consists of
a single cycle. The circuit has polynomial size. It guesses neither an ordering
of the points nor a starting point. Once the arc bits are given there is only
one possible value of each other wire.

Convert the check to equations $E$ requiring exactly one of their listed bits to
be 1. A unit equation forces a bit. $E(x,x')$ gives a complement. Two
consecutive complements give an equal copy. For a gate use

$$
E(z,a,x'),\qquad E(z,b,y'),\qquad E(a,b,c).
$$

The first two equations say $z+a=x$ and $z+b=y$ over the integers. The third
prevents $a=b=1$. So $z=x\land y$ and the remaining bits are determined
uniquely. In particular $c$ says $x=y$. We can take either $z$ for AND or $c'$
for exclusive OR. Require the final output by a unit equation.

Make a vertex for each equation. A bit gives a bundle of the equations in which
it occurs. Use distinct bits at different ports, copying as needed. All bundles
are nonempty. A selection of bundles covers each vertex exactly once just when
the selected bits, and only those bits, can be set to 1. Give weight $X_{ij}$ to
one designated copy of the bit for arc $ij$, and weight 1 to everything else.
Each cycle gives **one** exact cover with the desired monomial. This proves the
identity without any division by multiplicities.

Here are the details for the graph restriction. The clause graph of $F_h$ is the
incidence graph of the equations and bits. It is bipartite. There are at most
three bits per equation. Make equal copies in a branching tree to give each bit
at most three incidences. A branch has one incoming equality link and two
outgoing ones. A port internal to two equations can have one external link.

The gate also has a planar layout. Draw the three equation vertices alternating
with $z,b,a$ on a hexagon in that order, starting at the first equation. The
$x',y',c$ wires leave at the three equations. The AND output can leave at $z$
instead of taking an output from $c$. The required three ports are on the
outside in either case. Rotation and reflection allow either order of the
inputs.

![In an exact-one gate three equations share three bits around a hexagon. Three consecutive exclusive OR operations interchange two signals on parallel tracks.](figures/gate.svg)

_Figure 7._ Circles are bits and squares are equations on the left. On the right
each junction copies the bit continuing along its track. A plus in a circle
takes exclusive OR.

Lay out the computation one layer at a time, carrying values forward on parallel
tracks. To bring the tracks to the required order between layers, use adjacent
interchanges. Keep the lower track unchanged while replacing the upper bit by
$r=x\mathbin{\oplus} y$. Use the upper track in the same way to replace the
lower bit by $s=r\mathbin{\oplus} y=x$. Finally put $r\mathbin{\oplus} s=y$ on
the upper track. Each update requires one copy junction and one three-port gate,
with no crossing. Each layer needs at most quadratically many interchanges in
the number of tracks. All links preserve unique extension. This gives a
polynomial construction with a planar graph of maximum degree three.
[Lean checks the local identities](lean/Knowing/One.lean).

We now use the
[approximative lower bound for $H_m$](https://raw.githubusercontent.com/anthropics/formal-math/main/vp-vnp/README.md).
For precision,
[the formal statement](https://raw.githubusercontent.com/anthropics/formal-math/main/vp-vnp/Statement.lean)
counts constants, variables, binary sums and products. Over a fixed field $K$,
allow constants from the field of formal Laurent series $K((\varepsilon))$.
Individual gates can have poles. Every coefficient of the output polynomial must
be regular at $\varepsilon=0$, with constant term the desired coefficient. There
is an absolute $c>0$ such that for all sufficiently large $m$ in each
characteristic, even this requires more than

$$
m^{c(\log_2 m)^{1/3}}
$$

gates for $H_m$. An exact circuit qualifies by ignoring $\varepsilon$. See also
the
[independent exact result](https://github.com/openai/math/blob/main/lean/docs/379.md).
We use the approximative theorem as an external result.

Suppose we had a circuit of size $s$ approximating $P_{F_h}$. Substitute $t$ for
every $u_v$ and $1-z^{|h_e|}w_e$ for the probability of the bundle bit. At every
gate keep coefficients of $t^iz^j$ for $0\le i,j\le N$. Addition is entrywise
and multiplication uses at most $O((N+1)^4)$ operations by convolution.
Discarded powers can never affect these coefficients, whatever the degree inside
the circuit. The substitutions and extraction at the output preserve regularity
and commute with taking constant terms in $\varepsilon$. By (6) this
approximates $H_m$ with only polynomial overhead. Since the graph size is
polynomial in $m$, the stated lower bound proves part 2. $\square$

[An independent calculation](experiments/algebra.py) builds the multilinear
polynomial by Boolean interpolation on small systems. It also builds the cycle
test with bounded occurrences, without requiring a planar layout, and enumerates
covers from the equations alone. At seven points it found the 720 different
cycle monomials, each once.

### 9.5 Asking for one bit

Let a program use arbitrary real constants, arithmetic $+,-,\times,/$, and tests
of sign or equality. Give it a fair random bit on request. Charge one step per
operation, test or random bit. It can choose what to do next from its earlier
test results and coin tosses. There may even be a different program for each
book. Give it the probabilities as numbers, with no operation for inspecting
their representation. Require a valid computation on the promised inputs.

How can a lower bound on printing a whole value say anything about one bit? If
the answer changes at a boundary, at least one of the tests has to locate that
boundary. We will use a special case of the connection studied by
[Bürgisser, Corollaries 1.5 and 4.4](https://arxiv.org/pdf/1812.06828). Here is
the argument for the graph we need. The shortest test might use a polynomial of
enormous degree and might vanish to enormous order.

**Graph lemma.** Let $P$ be a real polynomial of degree at most $d$ in $r$
variables. Suppose some nonzero polynomial $f(x,y)$ computed by $s$ addition,
subtraction and multiplication gates satisfies $f(x,P(x))=0$ identically. Then
$P$ has an approximating circuit of size polynomial in $s+r+d$, independently of
the degree of $f$.

**Proof.** Factor off the greatest possible power

$$
 f(x,y)=(y-P(x))^k h(x,y),\qquad h(x,P(x))\ne 0
$$

where the inequality is of polynomials. Division by the monic linear factor
shows $k\ge 1$. Choose a real point $a$ with $h(a,c)\ne 0$, where $c=P(a)$. We
may use $a,c,k$ as constants. We have no circuit for $h$.

Put $x=a+T X$. Work through degree $d$ in $T$, starting with $Y=c+\varepsilon$.
Repeatedly form

$$
 D=Y-k\frac{f(x,Y)}{f_y(x,Y)}
$$

and replace $Y$ by $D$ with its constant coefficient in $T$ reset to
$c+\varepsilon$. Here $f_y$ is the partial derivative in the last variable.

For cost, the derivative can be computed alongside every gate by the product and
sum rules. At every stage the denominator has nonzero constant term
$f_y(a,c+\varepsilon)$ in the Laurent series field. Indeed $f(a,y)$ has a root
of finite positive order at $c$. The inverse of that constant is a permitted
scalar. In division of series solve for successive coefficients of the quotient
by multiplying back. Thus every coefficient we compute is a polynomial in $X$
over the field. Each operation through degree $d$ costs $O((d+1)^2)$ ordinary
gates, even for division.

For correctness write $e=Y-P(x)$. Cancelling the common factor gives

$$
 D=P(x)+\frac{e^2 h_y(x,Y)}{k h(x,Y)+e h_y(x,Y)}.
$$

Now the denominator at $T=\varepsilon=0$ is $k h(a,c)\ne 0$. Therefore all the
coefficients of $D$ are regular in $\varepsilon$ whenever those of $Y$ are. At
$\varepsilon=0$ the error begins divisible by $T$, and each round at least
doubles its order in $T$. Resetting the constant coefficient does not change
this conclusion.

After $\lceil\log_2(d+1)\rceil$ rounds the constant terms in $\varepsilon$ agree
through degree $d$ with $P(a+T X)$. Sum the retained coefficients, substituting
$X=x-a$. Since $P$ itself has degree at most $d$, this is the desired
approximation. $\square$

### 9.6 Where the answer changes

**Proof of part 3.** Take the formula of §9.4, with $P=P_{F_h}$. For $1/2<y<1$,
add a disjoint clause on two fresh targets, with probabilities

$$
 \frac{1/(2y)-1/4}{3/4},\qquad \frac14 .
$$

Both are strictly between zero and one. The probability of the clause is
$1/(2y)$. Independence makes the new majority question exactly $P(x)>y$. The
clause preserves every graph restriction. There is a nonempty open set of $x$ in
the unit cube where $1/2<P(x)<1$. Use points close to all ones. There is at
least one clause and the all-zero outcome has positive probability.

Fix any polynomial step budget $s$ in the book size. Consider all possible paths
through the first $s$ steps, including all coin tosses. There are finitely many.
On a fixed path each computed number is a rational function of $(x,y)$. Keep a
numerator and denominator, using cross multiplication for sums and comparisons.
Each step adds only constantly many arithmetic gates, since previous results can
be reused. Include the denominators among the polynomials considered. Disregard
identically zero polynomials for the moment. Discard a path as soon as it
attempts division by an identically zero quantity.

For all sufficiently large books in the family, **no** remaining nonzero
polynomial can vanish identically upon substituting $y=P(x)$. Otherwise the
graph lemma would give a polynomial-size approximation to $P$, contrary to
part 2. Here $\deg P\le r$, the number of its variables.

Choose a rational $x$ in the open set where none of the nonzero polynomials
vanishes on this graph. Such a point exists. Their product after substitution is
a nonzero polynomial, hence cannot vanish on an open box. Its nonzero set is
open, and rational points are dense. Then $y=P(x)$ is rational too.

At that point every path halting within the budget has exactly the same outcome
for the same coins at all sufficiently close $y'$. A nonzero tested quantity
keeps its sign locally. An identically zero one stays zero. Every division used
on the path stays defined. Finiteness permits **one** rational $y'<y$ close
enough for all these paths. The correct answer changes from no to yes.

Suppose the probability of error on each input is at most $\delta<1/2$. The mass
of short yes answers at the first point is at most $\delta$. The mass of short
no answers there is also at most $\delta$, by using the second point. Thus at
the first point the probability of taking more than $s$ steps is at least
$1-2\delta$. This also excludes polynomial expected time for fixed $\delta$.
$\square$

There are two reasons to be careful here.

- **A different question.** At each actual set of pins even a monotone circuit
  answers in linear size. So efficiently answering _every_ request does not even
  ensure a small arithmetic circuit for the probability of a yes. In particular
  the Boolean circuit cannot in general be turned cheaply into the unique
  multilinear polynomial of its answers. Multiplying probabilities at an AND of
  two tests using the same coin already fails for two copies of that coin.
- **A different clock.** We used rational probabilities, but gave no bound on
  how many bits specify the neighboring inputs. A bit algorithm can inspect
  their digits. Its polynomial clock would include those lengths. The argument
  supplies no such lower bound for it.

### 9.7 Can every group use the same hint?

Suppose we want to count the completions of a set of clauses. Here is one way we
might try to share work. Put the bits in groups. Give each group its own bits
and **the same short message** about all the bits. If every clause can be
evaluated somewhere, we may hope to try each message and do the rest of the
counting separately within the groups. Even for this to work we would have to
account for which assignments actually produce the message.

The original clauses might make this hopeless. Instead, change them. Make the
change depend on one number $T$. At zero we want our original question back. At
many other numbers we want the easy calculation. Can we recover the answer at
zero by interpolation?

Compare
[OpenAI, §§2–3](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/paper.pdf)
and the limits on the clause product in
[Dias and Lima, §§5–8](https://arxiv.org/pdf/2611.00517#page=9). They consider
linear replacements of the inputs of clauses. Dias and Lima track the
coefficients of the original variables. We will allow the value of a whole
clause to change in an arbitrary way on **each assignment**. We will even let
the message be an arbitrary function computed for free.

Try the $n$ by $n$ grid of clauses

$$
                   X_i\lor Y_j\qquad(1\le i,j\le n).
$$

Either every $X$ is true or every $Y$ is true. Thus the count is $2^{n+1}-1$. In
fact the answer to every later restriction is easy too. Keep the grid as
written. This last instruction will be essential.

**The model.** Write $x,y$ for the subsets of positions set to one on the two
sides. For each assignment and each output $e=(i,j)$ take a univariate
polynomial $P_e(T,x,y)$ of degree at most $R$ over a field. Its value at zero
must be the bit for that clause. At every sample $t$ in a finite set $D$
excluding zero, allow a new partition, a new assignment of outputs to groups and
a new common message of $r_t$ bits. A group must be able to recover each of its
output values at $t$ from the message and its own bits. The decoding functions
are unrestricted.

Use Taylor coefficients through order $q_t$ at $t$. Require the recovery rule to
work through degree $nR$, even though there are $n^2$ clauses. Precisely, a
polynomial through that degree with all the requested coefficients zero must
vanish at zero. This requirement alone gives

$$
                    nR < \sum_{t\in D}(q_t+1).
$$

Otherwise $\prod_{t\in D}(T-t)^{q_t+1}$ contradicts it. These are coefficients
of powers of $T-t$, so this argument works in small characteristic as well.

Let $2^K$ bound the following charges, for all the points.

- $n+1$.
- $2^B$ for each group with $B$ bits on either one side of the grid.
- $2^{r_t}$ for enumerating the possible messages.
- $\binom n{\min(q_t,\lfloor n/2\rfloor)}$ for one layer of Taylor subsets.

**Theorem 8A (the grid).** In this model

$$
                 n^2\le 663552\,K^3.
$$

If the mixed difference of the outputs is bilinear in the two sides, as defined
in §9.11, then

$$
                 n\le 40K+8.
$$

The second case includes the disjunction polynomial $a+b-ab$ evaluated on two
affine replacements, each allowed to mix both sides. The two conclusions give
respective costs $2^{\Omega(n^{2/3})}$ and $2^{\Omega(n)}$ under the stated
charges. Lean checks [the first bound](lean/Knowing/GridCost.lean) and
[the second](lean/Knowing/PairCostBound.lean). We prove them below.

### 9.8 How much information can disappear at one point?

Start with just $n$ bits $x$. For each assignment suppose we have $n$
polynomials $p_i(T,x)$ of degree at most $R$ with $p_i(0,x)=x_i$. At $t$ look at
**any** set $U_t$ of output positions. Suppose the vector there has at most
$2^{b_t}$ possible values as $x$ varies. Write $L=\lceil\log_2(n+1)\rceil$. We
claim

$$
             \sum_{t\in D} (|U_t|-b_t)\le 2L nR.                 \tag{6a}
$$

To see this, put $N=2^n$. Form a square matrix with rows $x$ and columns $z$
running over all bit strings. Its entry is

$$
        \prod_{i:z_i=1}p_i(T,x)\prod_{i:z_i=0}(1-p_i(T,x)).
$$

At zero it is the identity. The determinant has degree at most $NnR$. Let $d_t$
be its order of vanishing at $t$.

Fix $t$ and abbreviate $U_t,b_t$ by $U,b$. In row $x$, expand the product about
the vector $a_x$ which agrees with $p(t,x)$ on $U$ and is zero elsewhere. Take a
difference in positions $J$ and the value at the center in the other positions.
We get a scalar

$$
                         \prod_{i\in J}(p_i(T,x)-a_{x,i})
$$

times a row determined entirely by $(a_x,J)$. Indeed, in the difference
positions only a sign depends on the column. The scalar is divisible by
$(T-t)^{|J\cap U|}$.

Expand the determinant by multilinearity in the rows. In some nonzero term the
sum of these exponents is at most $d_t$. Otherwise the determinant would be
divisible by one more power of $T-t$. In that term all $N$ pairs $(a_x,J_x)$
must be different, since two equal rows give zero.

Put $j=\lfloor 2d_t/N\rfloor$. More than half the rows have $|J_x\cap U|\le j$.
At most

$$
                  2^b\,2^{n-|U|}(n+1)^j
$$

pairs fit this description. List at most $j$ positions, padding with a blank. If
$|U|>b+Lj$ the bound is at most $N/2$, a contradiction. Thus
$N(|U|-b)\le 2Ld_t$. Sum over the distinct points to get (6a). The
[Lean argument](lean/Knowing/Deformation.lean) uses only polynomial divisibility
and finite counting.

**Why did the logarithm turn up?** Take $n=2^k-1$ for $k\ge1$ and label the
coordinates by the nonzero $k$-bit strings. XOR the labels of the ones in $x$.
If the result is nonzero, flip the indicated coordinate to get $c(x)$. Otherwise
leave $x$ alone. This is the usual correction to a Hamming codeword. Each center
has exactly $n+1$ preimages, itself and its one-bit neighbors.

Take $p(T,x)=(1-T)x+Tc(x)$. At one we lose $k$ bits. Order the centers first in
both dimensions of the matrix. Each remaining row has just $1-T$ on the diagonal
and $T$ at its center. Thus $d_1=N-N/(n+1)$. Any bound of the form
$N(|U|-b)\le C d_t$ needs $C\ge k$ here. This explains the logarithm in the
**single-point estimate**. It leaves open how much one could save by treating
the points together.

### 9.9 Who has to read somebody else's bit?

Return to the $n$ outputs of §9.8. At $t$ bit $i$ belongs to group $s(i)$ and
the value of $p_i$ must be available at group $d(i)$. Write $m_t$ for the number
with $s(i)\ne d(i)$. We want to bound these moves. One problem is that each
group could lose as many outputs as it gains. Then merely counting the outputs
in the group tells us nothing.

Choose a subset of the indices. Keep their polynomials. For the other indices,
use the original bits, delivered at home. This gives the original bits at zero
for **every** subset and does not increase any degree. Keep the subset fixed
across all samples.

At $t$ let $z_g$ count the resulting outputs at group $g$ minus the original
number of bits there. Look at all outputs in the groups with a positive balance.
Their values can be specified by all the original bits there and **one copy** of
the message. Thus (6a) gives

$$
       \sum_{t\in D}\frac12\sum_g |z_g|
                 \le \sum_{t\in D} r_t+2LnR.                     \tag{6b}
$$

Here we used $\sum_g z_g=0$. The groups with positive balance can change
arbitrarily with the subset and the point.

Now choose the subset by independent fair coins. Suppose $d$ bits of one group
would leave it if we kept all the polynomials. Switch the choices on these $d$
bits. The distribution stays the same, and the balance changes by a sum $Z$ of
$d$ independent fair signs. So $2\mathbb E|z_g|\ge\mathbb E|Z|$.

Take a positive integer $A$ with $A^2$ at least twice the size of every group.
We have $\mathbb E Z^2=d$ and $\mathbb E Z^4=3d^2-2d$ by expanding and keeping
just the even powers of each sign. For $w=|Z|$,

$$
                 w^4-3A^2w^2+2A^3w=w(w-A)^2(w+2A)\ge0.
$$

Taking expectations and using $2d\le A^2$ gives $\mathbb E|Z|\ge d/(2A)$.
Summing over groups in (6b) now proves

$$
               \sum_{t\in D}m_t\le
                  8A\left(\sum_{t\in D}r_t+2LnR\right).           \tag{6c}
$$

This [bound on moving the outputs](lean/Knowing/Broadcast.lean) allows
arbitrarily many outputs at one destination. We bounded only the sizes of the
groups supplying the bits.

### 9.10 Count the crossings

Fix a column $j$ of the grid. Set all $Y$ bits to zero. Now the $n$ clauses in
that column are exactly the $X$ bits at zero, so apply (6c). Do this for each
column. Also do it for each row with the roles reversed. These $2n$ applications
could even use different messages.

Assume at most $n/2$ bits of each side belong to any group. At least $n^2/2$
pairs have their bits in different groups at each point. Each such clause has to
move at least once in the two counts, wherever we place its output. Thus,
writing $Q=|D|$, we get

$$
              Qn\le 32A\left(\sum_{t\in D}r_t+2LnR\right).
$$

Here is the [cost calculation](lean/Knowing/TaylorPrice.lean). The conclusion is
immediate for $n=0$, $n<2K+2$ or $n^2\le 2K^3$. Otherwise $1\le L\le K$. We can
take $A=1+\lfloor\sqrt{2K}\rfloor$, with $A^2\le8K$.

For $1\le j\le n/2$ we have $\binom nj\ge(n/j)^j\ge 2^j$ by multiplying the
successive ratios. Thus the layer charge gives $q_t\le K$. If $q_t>0$, then
$2^L q_t^3\le 2nK^3\le n^3$. Hence

$$
                 2^{Lq_t}\le (n/q_t)^{3q_t}
                            \le \binom n{q_t}^3\le 2^{3K}.
$$

So $L(q_t+1)\le 4K$, including when $q_t=0$. By the recovery inequality
$LnR\le 4KQ$. Substitute this in the crossing bound and cancel $Q>0$ to obtain
$n\le 288AK$. Squaring proves the first claim.

### 9.11 Can the same pairs be read in two directions?

There is more information in the grid if the changes preserve some algebra. At
each output take the mixed difference

$$
 h_e(T,x,y)=P_e(T,x,0)+P_e(T,0,y)-P_e(T,x,y)-P_e(T,0,0).
$$

Now use a matrix with $n^2$ rows and $n^2$ columns. Its entry in row $(i,j)$ and
column $e$ is $h_e(T,\{i\},\{j\})$. Write this matrix as $M(T)$. At zero it is
the identity since a disjunction has polynomial $a+b-ab$.

Suppose at each sample we have

$$
               h_e(t,x,y)=\sum_{i\in x,\,j\in y}M_{ij,e}(t).
$$

This is the bilinearity required in Theorem 8A. Pure terms on one side cancel.
For [two affine replacements](lean/Knowing/Polar.lean), the only terms left are
the two ways to take one variable of each kind in the product. Without the
hypothesis even the term $X_iY_jY_k$, $j\ne k$, can make the formula false.

Fix a sample. Assume each group contains at most $n/2$ left bits. Collect groups
until they hold at least $n/4$ of those bits. The complement still holds at
least $n/4$. Call the side holding fewer right bits $H$, breaking a tie either
way. Let $U$ index the left bits in $H$ and $W$ the right bits outside $H$. Then
$|U||W|\ge n^2/8$.

Pick any subset $S$ of this rectangle. We can communicate the sum of the
corresponding rows of $M(t)$ in just $4nr_t$ bits.

![Five entries in a three by three rectangle. The same set is listed by rows on the left and by columns on the right.](figures/rectangle.svg)

_Figure 8._ For row one, set the right bits to $\{1,3\}$ and send the messages
with left bits $\{1\}$ and $\varnothing$. For column one, do the same with the
roles reversed.

- For every $i\in U$, put $y=\{j:(i,j)\in S\}$. Send the messages for
  $(\{i\},y)$ and $(0,y)$. At any output in $H$ all local right bits are zero.
  The local left bits are known from $i$. We can therefore recover the two
  values. The other two needed for $h_e(t,\{i\},y)$ are independent of $S$. Add
  over $i$ to get this column of the row sum.
- For outputs outside $H$, send the two analogous messages per $j\in W$. Adding
  by columns gives exactly the same sum.

Why does this cost us anything? Let $d_t$ be the order of $\det M$ at $t$.
Expand each row as its value at $t$ plus a multiple of $T-t$. Some nonzero
determinant in the expansion uses at most $d_t$ multiples. So all but at most
$d_t$ of the original rows at $t$ are independent, including at least
$|U||W|-d_t$ rows in the rectangle. Their subset sums are distinct in any
characteristic. The [message count](lean/Knowing/CutMessage.lean) implies

$$
                        n^2/8\le 4nr_t+d_t.
$$

Sum over the samples, using $\sum d_t\le n^2R$ by the determinant degree. For
$n>0$ we get $Qn\le 32\sum r_t+8nR$. When $2K+2\le n$ we again have $q_t\le K$,
so recovery gives $nR<Q(K+1)$. This proves $n\le40K+8$. For smaller $n$ the
conclusion holds already. $\square$

The [independent calculation](experiments/check_grid.py) tests both directions
of Figure 8 on all 512 subsets, including messages which are nonlinear functions
of the inputs.

**Where can an algorithm escape?** The count at the start of §9.7 uses the
common meaning of the clauses and dispenses with their individual outputs. Even
splitting repeated variables into copies changes the graph. The theorem places
no bound on such preprocessing. Nor does it require other algorithms to pay for
enumerating all messages or Taylor subsets. In particular we have no such
application to dynamic programming over groups or to the tapered recovery and
tensor contraction of
[Appendix D of the OpenAI preprint](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/paper.pdf).
The model isolates one obstacle to getting a polynomial construction out of the
sharing idea.

## 10. Can we find the proof?

Here is another way to ask what the Observer should prepare. Suppose the answer
really is forced, and somebody has a short argument for it. Can we find an
argument in time polynomial in the length of the input and the length of their
argument, without seeing it?

### 10.1 An exact language for the argument

Use **resolution**. From $x\lor C$ and $\neg x\lor D$, write $C\lor D$. This is
sound whichever value $x$ has. A refutation ends with the empty clause. For a
book of §2 recover $F$ from the row pairs, with Q negative understood. Use $F$
itself as the proof input. For this section allow any CNF as proof input.
Converting a long clause to shorter clauses can change the length of a proof.

Sort the literals of a clause, remove repeats and discard tautologies. Treat the
CNF as a set of clauses, with fixed indices. In the
[proof format](experiments/resolution.py) a line either copies an input, giving
its index, or records two earlier indices, a pivot and the exact resolvent,
without tautologies. **Charge both kinds of line.** After renumbering the
variables, the bytes for $s$ lines over an input of length $N$ are
$O(s(N+1)\log(2+N+s))$. Each line can be checked by looking up and comparing the
clauses, in polynomial time in the two lengths together.

For example consider all four sign choices on $x,y$, ordered $--,-+,+-,++$. The
following four lines copy three clauses and derive $\neg x$.

```
I 1 -1 -2 0
I 2 -1 2 0
R 2 1 2 -1 0
I 3 1 -2 0
```

There are two useful ways to continue. Copy input 4, derive $x$ and finish in
seven lines. Or derive $\neg y$ from lines 4 and 1. This looks like progress.
But now we still need input 4, since any three inputs are consistent. We cannot
resolve it immediately to the empty clause. Eight lines are necessary and
sufficient.

A complete search on small instances keeps the set of available clauses and
tries every new input or legal resolvent within the budget. A second copy can
always be replaced by the first. Failure with a given set and remaining budget
excludes the same set with less budget. Starting from scratch, excluding a
six-line proof in the example took 361 calls without this reuse and 73 with it.

### 10.2 Can we save a single line?

Even the difference between seven and eight has a general counterpart. The
minimum length problem for Horn formulas is already known to be hard. See the
[work on read-once refutations](https://www.sciencedirect.com/science/article/pii/S0166218X23000409)
and
[the discussion of earlier approximation results](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/9CA8FF7A15EF82869271A98BF2C05A68/S0960129523000300a.pdf/constrained_readonce_refutations_in_utvpi_constraint_systems_a_parallel_perspective.pdf).
We ask what can happen if we keep the entire proof input fixed and vary only the
positive facts already written down.

**Theorem 9 (one line).** For each $n,m$ there is a single acyclic Horn formula
with clauses of width at most three, a budget $B$ and a single string of $B+1$
proof lines. Given any three-slot $F$ with $n$ variables and $m$ clauses we can
print a prefix consisting solely of distinct positive input units. Every prefix
has the same number of lines. The one string finishes all of them. The minimum
number of **additional** lines is

$$
\begin{cases}
 B & \text{if }F\text{ is satisfiable},\\
 B+1 & \text{otherwise}.
\end{cases}
$$

The construction takes polynomial time. The minimum stays the same even if each
inference may write _any_ consequence of two earlier lines and any contradiction
ends the proof.

**Construction.** Make $u=n+1$ pairs of positive units, one pair of choices for
each variable and one for a new switch $d$. The two choices are distinct names.
They do not contradict one another.

Make $t=u+m+1$ more variables called tags. There is a tag per pair, a tag per
clause and a final tag. We want to force every tag. A way to force a tag $v$
from a choice $p$ consists of a fresh **key** $k$, the positive input unit $k$,
and the input clause

$$
\neg p\lor\neg k\lor v.
$$

Call this a port. The following table specifies all ports in the fixed formula
and the keys we copy into the prefix.

| Tag             | Choices with ports                                | Keys already copied          |
| --------------- | ------------------------------------------------- | ---------------------------- |
| Pair $i$        | Both members of pair $i$                          | Both                         |
| Clause $j$      | At each of three slots, all $2n$ original choices | One per slot for its literal |
| Same clause $j$ | Switch true                                       | Its key                      |
| Final           | Both switch choices                               | Only switch false            |

Each slot has its own ports even when literals repeat. The prefix has $2u+4m+1$
lines. Write it in table order, with the switch port last within each clause
tag.

Use the tags as the leaves of a fixed balanced binary tree. For each fork with
children $l,r$ and parent $v$ add $\neg l\lor\neg r\lor v$. Add the negative
unit for the root. These are $t$ more input clauses. All formula dependencies
point from sources and keys to tags and then upwards in the tree. The formula
itself is easy to refute by forward propagation, regardless of which keys have
already been read.

### 10.3 Exactly what the prefix is worth

For each tag select a port. Let $a$ be the number of distinct choices supplying
the selected ports, and $b$ the number of selected keys missing from the prefix.
We claim that the least additional length is

$$
 \min_{\text{one port per tag}}\ (5t+2a+b-1). \tag{7}
$$

**Lower bound.** Keep only the ancestors of the final contradiction. If there
are $I$ input lines and $R$ binary inferences, the connected graph of parents
has at most $2R$ edges and at least $I+R-1$. Therefore $R\ge I-1$, even with
sharing. Each distinct input used must pay one toward this bound, less one
overall. If it was absent from the prefix it must also pay for a new input line.

The used inputs must be inconsistent. They need every tree clause. Without the
negative unit set everything true. Without a fork set its output and everything
above it false, and everything else true. For each tag the inputs must include a
port's rule, its key and its source unit together. Otherwise make just the
supplied sources and keys true, make that tag false and propagate its false
value up to the root. All other tags and off-path nodes may be true.

Choose one such complete port per tag. Count the tree clauses, the rules, the
keys and the distinct sources. They contribute at least $2t+2t+(t+b)+2a-1$ new
lines.

**Upper bound.** Read just the required missing inputs. Starting from the
negative root unit resolve down the tree, getting the disjunction of all negated
tags. For each selected port resolve its key against its rule, then resolve the
resulting implication against the tag in this disjunction. Repeated negated
sources merge. Finish by resolving against the $a$ source units. This uses
$2t+a+b$ new inputs and $(t-1)+2t+a$ inferences. It attains (7) in ordinary
resolution.

Put $B=5t+2u-1$. Pair tags force $a\ge u$. At budget $B$ we must have exactly
one choice per pair and no missing key. The final tag forces the switch false.
Every clause tag must therefore use a slot whose literal agrees with the chosen
assignment. Conversely a satisfying assignment and the false switch achieve this
budget.

To finish in $B+1$ steps set every choice positive, including the switch. Use
the switch port for every clause tag and for the final tag. Only its key for the
final tag is missing. The proof never uses a slot key. Even the indices of the
used prefix lines are fixed by $n,m$, so the suffix bytes are identical.
$\square$

Thus deciding whether we can save one line from a supplied completion is
NP-complete, even on this family. Membership follows by supplying the shorter
suffix and replaying it. Hardness follows from 3-SAT. Generating _some_ suffix
here is easy.

[Lean proves the lower bound for arbitrary binary inference](lean/Knowing/BinaryProof.lean),
[the exact cost in that system](lean/Knowing/HornCost.lean) and
[the equivalence with Q being able to favor B](lean/Knowing/Prefix.lean). The
ordinary resolution construction above is also
[executable](experiments/prefix.py). For two copies of the unit $x$ and for the
pair $x,\neg x$, the same 29 lines finish both 13-line prefixes. Only the first
can save a line.

### 10.4 Can a search take much longer than the proof?

Take the units $x_1,\neg x_k$ and all implications $x_i\to x_{i+1}$ between
them. Keep $k$ a power of two. We need every one of the $k+1$ clauses for a
contradiction. The count of parent edges in §10.3 gives a minimum of $2k+1$
lines, attained by following the path.

On fresh variables add, for $1\le i\le k$ and $b=0,1$,

$$
 \neg z_{i-1}\lor z_i\lor y_{i,b}.
$$

The new component is satisfiable and has no variable in common with the path.
The same minimum holds.

Try saturation in order of increasing derivation depth. Inputs have depth zero.
Give a new resolvent one more than the greater depth of its parents. Through
depth $\log_2 k$ the search produces all $2^k$ clauses

$$
 \neg z_0\lor z_k\lor y_{1,b_1}\lor\cdots\lor y_{k,b_k}.
$$

Combine adjacent intervals of length one, two, four and so on by resolving on
their common endpoint. None of these clauses is a tautology. A derivation of
depth $d$ uses at most $2^d$ distinct inputs. The first contradiction therefore
has greater depth. Merging identical clauses cannot prevent this exponential
search.

Impose width two, the largest number of literals allowed on a line, including
copied inputs. This immediately drops the entire extra component. At $k=8$ the
two searches gave **the same 204 bytes** after unused lines were pruned.

| Search     | Parent pairs tried | Peak lines | Proof lines | Literal slots checked |
| ---------- | -----------------: | ---------: | ----------: | --------------------: |
| All widths |             20,374 |      1,049 |          17 |                    66 |
| Width two  |                464 |         45 |          17 |                    66 |

[The log](experiments/results/proofs.jsonl) includes both derivations. This
shortcut is justified by the particular path. More generally,
[Ben-Sasson and Wigderson, Theorem 3.5](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf#page=6)
give a width bound of initial width plus $O(\sqrt{n\log s})$ for $n$ variables
and proof length $s$. Enumerating clauses to that width needn't take polynomial
time in $n+s$.

### 10.5 What if we can change the search completely?

Ask for one deterministic program that, given any inconsistent CNF $H$ alone,
outputs a resolution refutation within time polynomial in $|H|+s(H)$, where
$s(H)$ is its shortest line count. The program can use arbitrary intermediate
reasoning. It needn't find a minimum proof.

**Theorem 10A (automatizability).** Such a program exists if and only if P $=$
NP.

**Proof.** If P $=$ NP, test for a proof within a byte budget written in unary,
given any prefix of the proof bytes. This is in NP by replay. Double the budget
until a proof exists. Extend the prefix one byte at a time while retaining
existence, stopping when it is a full proof. The size estimate of §10.1 bounds
the budget and all this work polynomially. Resolution is complete. For example,
eliminating a variable by retaining all resolvents on it preserves
satisfiability. An assignment to the remaining variables that could be extended
neither way would falsify one such resolvent. After all eliminations an
inconsistent input must have given the empty clause.

For the converse use
[Atserias and Müller, Theorem 2](https://arxiv.org/pdf/1904.02991). They map a
3-CNF $F$ in polynomial time to a CNF $G(F)$ with $r$ literal occurrences,
counted on sets of clauses and literals. For fixed positive $c,d$ the two cases
in their format are

- $F$ **satisfiable** implies fewer than $r^c$ lines suffice,
- $F$ **unsatisfiable** implies more than $2^{r^{1/d}}$ lines are needed,
  allowing infinity.

Their non-tautological lines allow weakening. To remove it, keep for each line
an already proved subclause. Copy the actual input for a weakened input. For a
resolution, if either subclause omits its pivot literal, keep that subclause.
Otherwise resolve the two subclauses. The result is contained in the stated
non-tautological conclusion. The last subclause must be empty. At most one new
line per original line was needed. Conversely our lines are allowed there, with
harmless duplication for any minimum-length convention. Tautological input
clauses cannot weaken to a non-tautological clause.

Use the original $r$ before removing any tautologies. After dense renaming the
input length is polynomial in $r+1$. Run the program on the resulting formula
only to its polynomial deadline for the short case, rounding exponents up.
Accept $F$ just if it returns a valid refutation by then. For large enough $r$
this clock cannot even write the long proof. In
[their proof of Theorem 2](https://arxiv.org/pdf/1904.02991#page=16), $r$ lies
between $n^{1/q}$ and $n^q$ for a fixed $q>0$ and all sufficiently large numbers
$n$ of variables in $F$. For bounded $n$ decide the original $F$ by enumeration.
This decides 3-SAT. $\square$

Thus a lower bound for **every** such search algorithm would suffice for
separation. The prefix example by itself gives no such bound. The saturation
example fails as soon as the searcher can change the width.

### 10.6 Can we save just one NOT gate?

There is a way of asking the search question in which we can hand the searcher
**two complete answers in advance**. We promise that at least one works.

Take a circuit with one output and $N\ge1$ input bits. Give an explicit port for
every input, including unused ones. Write $h=\lceil\log_2(N+1)\rceil$. Section
6.12 gets us down to $h$ NOT gates. The request is to print **any** equivalent
circuit using at most $h-1$ of them. The promise is that some such circuit
exists, with no restriction on its size. Count the time to write the answer. We
still allow arbitrary sharing and the same basis as in Theorem 6B.

**Theorem 10B (saving a negation).** The following are equivalent.

1. P $=$ NP.
2. A single deterministic program can fulfill the request in polynomial time on
   every promised input.
3. Such a program exists for the following restricted problem. The input uses at
   most $h$ NOT gates and comes with two candidates using at most $h-1$ each. At
   least one is correct. The program can print any solution.

Moreover, if $N+1$ is **not** a power of two there is an unconditional
polynomial-time construction, even without the two candidates.

The distinction from
[Kardeş's Theorem 6.3](https://arxiv.org/pdf/2612.00464#page=13) is important.
She gets polynomial **size** at this budget for feasible lengths of
single-output families in NP under the assumption NP $\subseteq$ P/poly. We ask
how to **produce** the circuit given another circuit as input. In the restricted
problem we can already bound the size by the length of the input.

### 10.7 The bit after the last NOT

**Proof.** Call the input function $f$ and the number of ones in $x$ its weight
$w(x)$. For a proposed solution, read the inputs of its NOT gates as in §6.8,
adding leading zeros as needed to make $h-1$ bits. Append its output as the last
bit. If it is correct the resulting integer is

$$
 p(x)=2z(x)+f(x),\qquad 0\le p(x)<2^h,
$$

where $z$ is the number before appending the last bit. This is monotone. At the
first difference all earlier negation answers are fixed. This time, if the whole
word $z$ is fixed, the same argument applies to the output.

Conversely, suppose we have a monotone integer in this range with low bit $f$
and monotone circuits for its thresholds $T_j=[p\ge j]$. We can get the low bit
with $h-1$ NOT gates. Put $M=2^{h-1}$. For $1\le j<M$ the thresholds for the
remainder modulo $M$ are

$$
 T_{M+j}\lor(T_j\land\neg T_M).
$$

One shared NOT halves the range. Repeat down to a single bit. This costs
$O(2^h)$ additional gates. [Lean checks both steps](lean/Knowing/Parity.lean).

Call a vertex **good** when the output is one for even weight or zero for odd
weight. On bad vertices the output already matches the low bit of the weight.
First try

$$
 p=w+[\text{good}].
$$

This is monotone since a step up the cube adds one to the weight. It works if
$N+1<2^h$. Each threshold is undecided only at weight $j-1$. On that layer test
goodness, using the one-layer method of §6.6. This proves the last assertion of
the theorem.

Now take $N=2^h-1$. Draw an arrow between good vertices whenever we can go from
the first to the second by turning on one input. We want a set $D$ of vertices
which

- contains the bottom if good,
- excludes the top if good, and
- is closed under these arrows.

A solution circuit supplies such a set. Take $D=[p>w]$. At a good bottom the low
bit of $p$ is one. At the top $p\le N$. On an arrow $p$ must rise by at least
one because the output changes.

Given any such set, put

$$
 p(x)=
 \begin{cases}
 w(x)+1 & \text{good and in }D,\\
 w(x)-1 & \text{good and outside }D,\\
 w(x)   & \text{bad}.
 \end{cases}
$$

The endpoint conditions keep $p$ in range. The only possible drop along a step
would violate closure. Its low bit is $f$.

Thus the exact obstruction is a path of good vertices from bottom to top. If
there is no such path, take the good vertices reachable from a good bottom. This
is the special case of
[Markov's inversion theorem discussed by Kardeş](https://arxiv.org/pdf/2612.00464#page=13).
[Our finite proof](lean/Knowing/GoodPath.lean) allows unlimited size. To see
what the construction costs we need one further step.

**The cost of the set.** A circuit for $D$ suffices with polynomial overhead.
Each $T_j$ can now vary only at weights $j-1,j$. Use the two-layer case of
[Dunne's substitution as in Kardeş, Lemma 5.1](https://arxiv.org/pdf/2612.00464#page=10).
Here is the full argument. For each variable, write $y$ for all the others and
replace the negative literal by

$$
 H_i(y)=T_j(0,y)\lor[|y|\ge j].
$$

Only weight $j-1$ is undecided in this expression. So §6.6 gives a polynomial
monotone circuit for it. Moreover

$$
 T_j(0,y)\le H_i(y)\le T_j(1,y).
$$

In a circuit with negations only on literals, make these substitutions
simultaneously. On a positive input every true negative literal stays true by
the first inequality. On a negative input every false negative literal stays
false by the second. This proves correctness. There are $N$ thresholds, $N$
substitutions each, and the circuit for each substitution is shared.

If P $=$ NP, membership in the reachable set is in P. A path of at most $N$
steps can be guessed and checked with the given circuit. Unroll this one
algorithm as in §3.1, fixing the circuit description and leaving the vertex
free. This prints $D$ in polynomial time. All subsequent operations are
polynomial too. We have proved $1\Rightarrow2$, and $2\Rightarrow3$ follows by
ignoring the candidates.

### 10.8 Read an answer at one vertex

For $3\Rightarrow1$, give us two 3-CNFs $F_0,F_1$ on the same $n\ge1$ variables.
Take the least $N=2^h-1\ge4n$. Reserve two disjoint groups $A,B$ of $2n$ inputs
each, a pair per variable. The remaining inputs count toward the weight. Every
vertex is good with just two exceptions to the rule.

- At weight $n$, require the ones to choose exactly one bit from each pair of
  $A$ and the resulting assignment to satisfy $F_0$.
- At weight $N-n$, require the **zeros** to choose exactly one bit from each
  pair of $B$ and the resulting assignment to satisfy $F_1$.

At those two weights a vertex is good exactly when it passes its test. This
specifies $f$ completely. Weight, the tests and the output have polynomial
circuits. Print the input circuit with at most $h$ negations by §6.12.

For each $d\in\{n,N-n\}$ also print a candidate. Declare the entire layer $d$
bad, leaving every other layer as it was. For this changed function $D=[w<d]$
works. Thus §10.7 prints both candidates in polynomial time, with at most $h-1$
negations each. The first is correct exactly when $F_0$ is unsatisfiable, and
the second exactly when $F_1$ is unsatisfiable.

Let $u$ be the vertex with ones precisely on $A$. Its weight is $2n$. Take
**any** correct circuit within the requested negation budget and evaluate its
counter just at $u$.

- If $F_0$ has a solution, there is a good path to $u$ from the bottom. Turn on
  the bits encoding the solution first, then the rest of $A$. Hence $p(u)>2n$.
- If $F_1$ has a solution, there is a good path from $u$ to the top. Turn on
  everything except the bits encoding this solution by their absence, then those
  bits. Hence $p(u)\le2n$.

![Two paths meeting at the same vertex. A solution below forces membership in the set and a solution above forces nonmembership.](figures/branch.svg)

_Figure 9._ For one variable there are seven inputs. All paths through the
marked vertex have to pass the tests at weights one and six. When both tests can
pass there is a good path all the way through.

In particular, when both formulas have solutions no circuit of the requested
kind exists at **any** size. When exactly one has a solution we know which one
by reading the counter.
[Lean checks the alternatives](lean/Knowing/TwoLayers.lean).

### 10.9 What if the promise fails?

To decide an arbitrary 3-CNF, take the variables in order. Keep the assignments
chosen so far as unit clauses, tripling a literal as necessary. Use the two
possible assignments of the next variable as the extra unit in $F_0,F_1$. Run
the proposed program to its polynomial bound for promised inputs. For a
well-formed output within budget, choose zero if $p(u)>2n$, one otherwise. On a
timeout, an incorrect port count, a malformed circuit or too many NOT gates,
choose zero. We never test the returned circuit for equivalence.

Suppose the current formula has a solution. If only one branch works, the
promise holds and we choose it. If **both** work, the promise fails but either
answer preserves a solution. At the end, test the assignment directly against
the original clauses. This last check rejects every unsatisfiable instance. It
also handles a formula on no variables without asking for a circuit. This is a
deterministic polynomial-time decision of 3-SAT. $\square$

This is the same search for a negative completion as in §3. Given the promised
bit, [the Lean procedure](lean/Knowing/Branch.lean) proves that checking the
assignment decides the original book with any initial pins. For the version
where we ask only for that bit,
[Lean proves the equivalence with P $=$ NP](lean/Knowing/Orientation.lean) on
the binary tapes themselves. The input is the original book and a prefix of
strict choices. One machine must run in polynomial time everywhere and output a
bit allowed by a counter of §10.7 whenever the prefix leaves a variable to
assign and a counter exists. On other inputs it can give either bit. If P $=$ NP
choose zero when that branch can be extended, one otherwise. The two layer
barriers show that the chosen bit is allowed even if neither branch works. In
the other direction, [the bounded loop](lean/Knowing/Follow.lean) adds one bit
per round, never exceeding the original tape length, then checks the assignment.
The full circuit printing bounds of Theorem 10B are given here in ordinary
mathematics. [The executable construction](experiments/saving.py) prints actual
gates and reads the counter. Its [tests](experiments/check_saving.py) use
enumeration when simulating the missing search algorithm.

**Checking equivalence to a specified candidate** is coNP-complete. A
disagreement has a single input as witness. The hardness already holds under our
promise. Fix $F_1$ to be contradictory, so the second candidate is always
correct. Testing the first still tests whether $F_0$ is unsatisfiable. This
observation on its own wouldn't exclude a program that simply chose the second
candidate on those instances.

### 10.10 How big a solution must there be?

The search result alone tells us little about the size of the smallest solution.
In §10.8, whenever any solution exists, a small one exists. There is a different
proof question that measures **size** for general inputs.

Suppose we have a row of Boolean relations

$$
 R_i(x_{i-1},z_i,x_i),\qquad 1\le i\le r .
$$

Each $x_i$ is a block of bits describing a state. The two end blocks are empty.
Each $z_i$ is private to its step. All ports and the circuits for all steps are
listed explicitly. Suppose it is impossible to make all the relations true. One
way to explain this is to give circuits $J_i(x_i)$ such that

$$
 J_0=1,\qquad J_r=0,\qquad
 J_{i-1}(x_{i-1})\land R_i(x_{i-1},z_i,x_i)\ \Longrightarrow\ J_i(x_i).
$$

These are
[path interpolants](https://people.eecs.berkeley.edu/~alanmi/courses/2007_290N/papers/inter_mcmillan_cav06.pdf).
They describe a set of states closed under each step that includes the start and
excludes the finish. Taking all reachable states always works. The conditions
must hold for every assignment. Checking them is itself an implication problem.

**Theorem 10C (size of the explanation).** There is a polynomial bound on the
solution size for every feasible request of Theorem 10B, in the length of the
original circuit description, if and only if there is a polynomial bound on the
total size of path interpolants for every impossible row, in the description
length of the row. Both conversions of solutions take polynomial time in the
instance and solution sizes.

**Proof.** We can focus on $N=2^h-1$ by §10.7. To explain why there is no good
path, use one state per weight, representing the vertex by $N$ bits. Require a
good bottom, a good step between consecutive states and a good top, with the
first and last requirements as the two transitions involving the empty end
blocks. Given interpolants, use the interpolant at the weight of the vertex as
$D$. It meets all three requirements of §10.7. Hence it gives the circuit.

For the converse, take an arbitrary row. Add one unused bit to each $z_i$ so
that the following stages have positive lengths. Give **each bit in the row**
two positions in a cube. Both zero means unwritten. Turning one of them on
writes a value. Turning the second on forgets the value. A written value can't
change while exactly one position remains on.

Call a vertex a state vertex at time $i$ when the past is forgotten, $x_i$ is
written and everything later is unwritten. Here the past consists of the earlier
state blocks and all private blocks up to and including $z_i$. The initial
vertex is empty. The last one has both positions on in every pair.

Between two state vertices use these rules to specify the good vertices.

1. While keeping $x_{i-1}$ written, write $z_i$ and $x_i$. Allow any order of
   the writes and either choice per pair.
2. At the weight where all three blocks are written require $R_i$.
3. Forget $x_{i-1}$ and $z_i$ in any order, keeping $x_i$ written.

In each stage require exactly the indicated form, leaving all other blocks as
they were. This is a test on the current vertex alone. In particular, at the
test weight a failed test cannot be bypassed by forgetting something early. Pad
up to the next $2^h-1$ positions, allowing these last bits to turn on only after
the final state. Declare the output one at good vertices of even weight and bad
vertices of odd weight.

The construction has polynomial size. Every good path through a stage witnesses
the transition between its two state vertices. Conversely each true transition
can be followed by a good path between exactly those vertices. Thus an
impossible row gives a feasible request.

A solution supplies $D$ by §10.7. Read $J_i(x_i)$ by evaluating $D$ at the
corresponding state vertex. Closure along each transition gives the desired
implication. The padding forces exclusion of the last state. The ports,
projections, tests and counters all take polynomial work. $\square$

In fact on these constructed instances we can also recover $D$ from any path
interpolants. Use $J_{i-1}$ during the writing stage and $J_i$ from the
successful test through the forgetting stage. Use zero on the padding. Along an
arrow the retained value cannot change, except at the test where the
interpolation implication applies.

With just two steps this includes the familiar
[Craig interpolant size question](https://drops.dagstuhl.de/storage/16dagstuhl-seminar-proceedings/dsp-vol06451/DagSemProc.06451.3/DagSemProc.06451.3.pdf).
The middle circuit must separate inputs having a witness for the first test from
those having a witness for the second. For example, any two disjoint languages
in NP give such a row at each length by unrolling their verifiers. A
superpolynomial separation cost for one such pair would give that cost for
saving a single negation **on a family whose original circuits were printable in
polynomial time**. We haven't shown that such a pair exists. Nor does choosing a
separator independently at each position ensure the implications between
neighboring positions. The [finite test](experiments/interpolate.py) checks both
conversions with one-bit states and private bits through three transitions.

## Part IV. Back to the space laws

Can we do without conditionals altogether? Sections 11 and 12 study how much we
can express with ordinary decisions. Section 13 returns to the uniform problem
and Part V asks whether we could get by with an incomplete prescription.

## 11. Can the Observer go back to drawing?

The space laws gave us the independent choices of §1. Can we use another part of
those laws to solve the problem? In
[Proof From Reason Alone, §7.1](../../proof/proof_from_reason_alone.md#71-where-we-already-have-both)
we can decide a class of records in polynomial time. Could we translate each
book into such a record?

The simplest attempt is to allow a variable to take any value between zero and
one. Give its negative literal the complementary value. Require the sum in each
clause to be at least one. In §10.1, $x=y=1/2$ passes all four tests. Every
Boolean assignment fails one.

The problem survives quite elaborate changes to this attempt. But one small
change in what we ask a comparison to do will make a very large difference.

### 11.1 From records to inequalities and back

A fixed record of ordinary decisions, with no conditionals, has a convex set of
feasible Gram matrices. Positive semidefiniteness is convex. Distinct
individuals must have strictly positive squared separations. Every comparison,
including one on Collections, tests the sign of an affine function of matrix
entries. The dimension of the drawing is unrestricted. We can retain auxiliary
variables or project them away. See
[the matrix construction](../../proof/proof_from_reason_alone.md#42-counting-the-unknowns).

For the other direction we will use homogeneous linear equations and strict
inequalities with small integer coefficients. Here is how to print them as
genuine decisions. For each scalar make an individual X with score

$$
 L_X=d(X,\mathrm B)^2-d(X,\mathrm A)^2 .
$$

The horizontal coordinate in §1.1 can be any real number. Thus we can prescribe
the scalars independently by using $L_X/4$ for that coordinate. And in every
drawing the score of a Collection of two participants is the average of their
scores. The squared term in the position of the subject cancels.

- To negate a score require a tie at the Collection of the old and new subjects.
  To copy it do this twice.
- Use fresh copies for all occurrences. Average the signed terms in a complete
  binary tree, padding to a power of two with fresh zero scores. Require a tie,
  or the appropriate strict answer, at the top. The positive divisor does not
  affect the sign.

Branches have disjoint supports. The two anchors are distinct and outside every
subject's support. These are permissible questions. The regular simplex ties
them all if we temporarily forget the required signs, so we have the positive
definite simultaneous tie needed by the linear test. Printing uses a number of
individuals linear in the total number of terms counted with multiplicity. We
will use only polynomially many terms. The conclusion holds in both directions,
including for _infeasible_ lists of demands.

### 11.2 One comparison for both signs

Suppose the translation must be ready for later pins. Give each target one
comparison. To pin it positive require the positive answer. To pin it negative
require the negative answer. Without a pin impose neither condition. We may
prepare several different records, accepting if any one is feasible after adding
the pins.

**Theorem 11 (opposite signs).** For the matching books $M_n$ the minimum number
of records is exactly

$$
 \frac{n!}{2^{\lfloor n/2\rfloor}} .
$$

Even for the lower bound each record may be **any** convex set in any finite
dimension with arbitrary affine scores for the targets. The scores may differ
between records. The upper bound uses records with a simultaneous tie and
polynomial length apiece.

**Proof.** Leave all prefix flags free. Consider just one row of cell scores in
one record. At no feasible point can two scores in the row be positive.
Otherwise the record would accept the impossible request pinning just those two
entries positive. Nor can the entire row be strictly negative. The same
statements hold in each column.

Take all the possible row vectors and their positive multiples. Call this set
$C$. It is closed under positive linear combinations. Divide a combination by
the sum of its positive scale factors to get a convex combination of the
original row vectors. Scaling does not change signs.

Suppose the record accepts three fully specified permutations giving this row
three different partners $a,b,c$. Let $x,y,z\in C$ be corresponding vectors.
Each has just its indicated coordinate positive and all others strictly
negative. Form

$$
 u=(-y_a)x+x_a y.
$$

Then $u_a=0$ and every coordinate outside $a,b$ is negative. Also $u_b\le 0$,
since otherwise adding a little $x$ to $u$ would give two positives. Now add a
little $z$ to $u$. The only coordinate which can increase is $c$, which starts
strictly negative. This gives an entirely negative row, a contradiction.

![Three possible partners would give two vectors meeting at a boundary and a third pointing into the forbidden region.](figures/signs.svg)

_Figure 10._ The two changing scores are shown. Their crossing must go through
the origin. At the crossing every other score is strictly negative, so a small
move toward a third partner makes the row impossible.

Consequently each row has at most two possible partners, and so does each
column. If the record covers two different permutations $\sigma,\tau$, take a
row $i$ with $\sigma(i)\ne\tau(i)$ and let $j=\tau^{-1}(\sigma(i))$. The only
possible recipients of column $\sigma(i)$ are $i,j$. In the permutations which
give it to $i$, row $j$ must therefore take its other option $\sigma(j)$. In the
rest, both rows agree with $\tau$. Each of the two cases fixes two rows.
Induction on the remaining rows gives at most $2^{\lfloor n/2\rfloor}$
permutations in one record. All $n!$ must be covered. Lean checks
[the row argument](lean/Knowing/SignRow.lean) and
[the count](lean/Knowing/Piece.lean).

To attain the bound, pair the first two rows, the next two and so on. Fix which
unordered pair of columns goes to each pair of rows, and the column for the last
row if $n$ is odd. Use a separate record for each such allocation. Each pair now
needs only one switch, telling us which of its two bijections to take.

Each cell and **each prefix flag** has a fixed value or depends on one switch,
possibly reversed. This holds on columns too because each column has been
assigned to just one pair of rows. Give the fixed scores the appropriate strict
signs and use equal or opposite copies of a switch score for the others. An
unassigned switch can tie. If it does, none of the strict pins depends on it, so
either choice works. Conversely each matching within the allocation sets the
switches consistently, respecting all its pins. Section 11.1 prints these
records. Each allocation accounts for exactly $2^{\lfloor n/2\rfloor}$
permutations without overlap. $\square$

### 11.3 What if we can ask two questions?

Keep just **one record**. We may now ask a different comparison for a negative
pin than we do for a positive pin. For example, require a quantity to be very
small in the first case and very close to a specified total in the second.

**Theorem 12 (two comparisons).** A single polynomial-size record with a
simultaneous tie suffices for all pins on $M_n$. The following translation works
exactly for coefficients

$$
 D\ge M,\qquad M=\left\lfloor\frac{(n+1)^2}{4}\right\rfloor ,
$$

among real $D\ge0$. For the printed record take the integer $D=M$.

Give each cell a strictly positive weight $x_{ij}$. Require every row sum and
every column sum to equal the same $s>0$. Associate to each target a value $y$,
the weight of its cell or the sum of weights in the prefix indicated by its
flag. Add only the requested tests.

| Pin      | Test       |
| -------- | ---------- |
| Negative | $D y<s$    |
| Positive | $D(s-y)<s$ |
| Free     | Neither    |

**Proof.** Given an allowed matching start all weights at one. Add $nD$ to each
matched cell. Then $s=n+nD$. For any pin the wrong part of its line has total
weight at most $n$, so the requested strict inequality holds.

Conversely, each edge ruled out by §5 is on the wrong side of some pin. In
particular $D x_{ij}<s$ there. Suppose the allowed edges have no perfect
matching. By Hall's theorem some set of rows has fewer neighbors than rows. Keep
one more of those rows than there are neighbors, and take the columns outside
the neighborhood. This gives a rectangle of forbidden edges with dimensions
$r,c$ and $r+c=n+1$.

Those rows have total weight $rs$. At most $(r-1)s$ can be outside the
rectangle. The rectangle must contain at least $s$. Yet it has at most $M$
cells, each of weight strictly less than $s/D$. This contradicts $D\ge M$.

For sharpness take $r,c$ as equal as possible with $r+c=n+1$. Pin precisely the
cells in this rectangle negative. There is no matching. Use the following
weights, constant on the indicated blocks.

|                     | Inside the $c$ columns | Outside |
| ------------------- | ---------------------: | ------: |
| Inside the $r$ rows |                      1 |     $c$ |
| Outside             |                    $r$ |       0 |

Every line sums to $rc=M$. If $D<M$ every negative test passes. Add a
sufficiently small positive amount to **all** entries to remove the zeros,
retaining equal line sums and the strict tests. This proves necessity of the
coefficient even without any positive pins or flag requests. $\square$

For instance on four rows the worst rectangle is two by three. Six cells each of
weight below a sixth of a line can't supply the one whole line we need inside
it. At exactly a sixth, the argument would fail.

[Lean verifies the threshold](lean/Knowing/TwoTests.lean) for the actual books
using mathlib's finite Hall theorem. The construction uses only the equations
and inequalities of §11.1. For $n\ge3$ a whole interval of scores passes neither
test. Opposite signs left just a tie.

### 11.4 Were Collections necessary?

Suppose instead we prepare records using only individual questions. Even allow a
pin to append an arbitrary fixed list of such decisions, different for the two
signs. Can one record suffice with polynomial length?

For the matching books, restrict once again to the graph inputs. Each missing
edge appends its list. Build the directed graph of comparisons of lengths in
[the path test](../../proof/proof_from_reason_alone.md#3-how-little-of-the-book-do-we-need).
Its edges have activation bits that are disjunctions of missing-edge bits and
constants. A forbidden cycle consists of a strict edge and a return path.
Transitive closure has a polynomial-size monotone circuit. Starting with direct
edges and the diagonal, permit the vertices as intermediate points one at a
time. For vertex $v$ replace $R_{ij}$ by $R_{ij}\lor(R_{iv}\land R_{vj})$ in a
new layer.

Thus inconsistency has a monotone circuit on missing edges. Exchange AND with OR
and the two constants to obtain a monotone circuit for consistency on present
edges. Several records can be combined by OR. A polynomial bound on total
length, including the lists, would therefore contradict §5.2. Here the lists are
fixed in advance. If we can first compute which list to add by examining **all**
the pins together, the matching algorithm itself could make that decision.

The three results use the same easy family. They distinguish what the Observer
can prepare according to how a later fact is communicated. They leave room for
other encodings, even encodings in the original space language.

### 11.5 Which signs have to change together?

We can strengthen Theorem 11. Suppose we will only ever make **complete**
requests. Every coordinate will have a prescribed sign. Take one record which
supplies a complete answer. If some point there has two strictly positive
entries on a line, mix in a sufficiently small amount of the complete point. The
two positives persist. The mixture can avoid zero in every coordinate, since
each coordinate vanishes at most once on the way to the complete point. This
gives a forbidden complete answer. The same applies to an entirely negative
line. Thus the same lower bound holds. Even advance knowledge of the number of
pins would make no difference here.

Let's try parity instead of matching. Specify a nonempty set $R$ of legal
complete bit strings by linear equations over the two-element field. Use one
comparison per bit with opposite strict signs as in Theorem 11. Let $k$ be the
number of free bits after elimination, so $|R|=2^k$. Among solutions of the
**homogeneous** equations, let $p$ be the largest number of nonzero solutions
with pairwise disjoint supports.

**Parity formula.** The minimum number of convex records is exactly $2^{k-p}$.
The lower bound only needs complete requests. The upper bound works on all
partial requests.

**Proof.** In one record divide each score by its value at some complete point.
This just names the signs relative to that answer. As before take positive
multiples of the resulting vectors. The set contains the all-ones vector.

Group coordinates whose scores are identical throughout this set. Ignore groups
that cannot go negative. Every other group occurs as **exactly** the difference
between two complete answers in the record.

To see this choose a point $x$ where member $i$ of the group is negative.
Arrange that $x_j\ne x_i$ for every $j$ outside the group. If equality holds for
some $j$, add a small amount of any point where the scores differ. This
preserves the negativity and all inequalities already obtained. Repeat finitely
many times.

On the way from the all-ones vector to $x$ the score at $i$ crosses zero.
Precisely its group crosses there. Stop a little before and a little after. The
two sign patterns are complete and differ precisely on that group, as claimed.

Their difference solves the homogeneous equations. Distinct groups are disjoint,
so at most $p$ can change. Thus one record covers at most $2^p$ complete
answers. Lean checks [the crossing](lean/Knowing/Crossing.lean) and
[the count after normalization](lean/Knowing/Packing.lean). The argument up to
the counting step works for **any** set of legal words, using the supports of
pairwise differences in that set.

For equality choose $p$ disjoint supports. Flipping them independently
partitions $R$ into classes of size $2^p$. Give each class its own record. Use
one switch per support as in Theorem 11. Any strict pins that the record permits
extend to a word in the class. $\square$

For example take the even-parity equation on $n\ge1$ bits. The values are
$k=n-1$ and $p=\lfloor n/2\rfloor$. Pairs of positions attain the latter value
and each nonzero change needs at least two positions. The resulting exponential
requirement concerns a question the Observer can answer by counting modulo two.
We count pins on the specified bits only. Making each intermediate sum another
target changes $R$.

### 11.6 Which cells need the second comparison?

Return to matching. Choose an arbitrary set $S$ of cells. Require opposite signs
for the two pins at each cell in $S$. Everywhere else, including all prefix
flags, allow two different strict tests. We want to handle **all** partial
requests.

Let $R(S)$ count the subsets of $S$ with no two in a common row or column,
including the empty set. These are the partial matchings in $S$. Write $q$ for
the least number of convex records.

**Mixed comparisons.** We have

$$
 (R(S)/9)^{1/5}\le q\le R(S).
$$

The upper bound uses actual records of polynomial length each. Consequently
polynomially many records suffice exactly when there are polynomially many
partial matchings in $S$. In that case we can print the records in polynomial
time given $S$.

**Upper bound.** Guess which cells of $S$ the matching uses. For each guess give
these cells fixed signed scores and impose the corresponding tests of Theorem 12
permanently, including negative tests for the unchosen cells in $S$. Use Theorem
12 as usual elsewhere. Enumerate partial matchings by scanning cells in order
and branching on inclusion only when both endpoints are free. Every intermediate
list on any level extends to a leaf by declining all further cells. The time is
polynomial per leaf.

**Lower bound.** Let $r$ be the largest size of a partial matching in $S$. Two
estimates will suffice.

First, in any record consider the cells of $S$ that occur in at least one
complete permutation accepted by that record. No line can have three such cells.
Indeed, the three permutations would all pass the negative tests at every cell
on that line outside $S$. Retain those common strict conditions. The argument on
row scores in Theorem 11 now applies to just the cells in $S$ on the line.

These cells form a bipartite graph with degrees at most two. Each nontrivial
component is a path or an even cycle. In each such component the smaller side
covers all its edges and its size equals the maximum number of disjoint edges,
by taking alternate edges. Thus at most $r$ vertices in total meet all the
edges. A partial matching in this graph is determined by the choice of no edge
or one of at most two edges at each of those vertices.

Every partial matching of $S$ extends to a permutation in the full square. Some
record covers that permutation. Hence

$$
 R(S)\le q\,3^r .
$$

Second, arrange $3\lfloor r/3\rfloor$ disjoint cells of $S$ in groups of three.
In each corresponding three-by-three square call them the diagonal. Use
permutations confined to these squares and one fixed matching on all remaining
rows and columns. In each square five different diagonal patterns occur, namely
all three, any one, or none. Choose one permutation per pattern and use all
combinations.

We claim that a single record can cover at most **two** of these five patterns
in any one square, regardless of its choices elsewhere.

Take two covered permutations that differ there. Keep all common negative pins
on edges outside the union of their two matchings. The square stays isolated.
Within it the two matchings differ on a single alternating cycle, since two
disjoint nontrivial cycles would require at least four rows. They are the only
two choices in that square.

Follow the segment between the two complete points in the record. All differing
diagonal scores must cross zero simultaneously. Otherwise a point strictly
between two crossing times would prescribe a mixture of the two choices, ruling
out both. Moreover at **every** other complete point in that record the changed
diagonal positions must all agree with one or the other choice as a group. Add a
small amount of this third point at the crossing. It supplies its signs at all
the zeros while the common negative tests remain strict.

Three distinct patterns cannot have this property. On the coordinates where the
first two differ, the third must agree with one, say the first. But it differs
from the first somewhere else. Comparing the second and third now shows the
first agrees with neither as a group. This proves the claim.

Putting the squares together gives

$$
 q\ge (5/2)^{\lfloor r/3\rfloor}.
$$

Since $27<(5/2)^4$, we get $3^r\le9q^4$, proving the stated bound. $\square$

**One record.** For $n\ge3$ the exact condition is $|S|\le1$. Any two specified
cells fit into a three-by-three square. The same argument applies to the two
observed positions. If they share a line the possible patterns are $00,01,10$.
Otherwise $11$ is possible too. Either way there are more than two.

Conversely let just one cell $e$ use opposite signs. Use Theorem 12 with
$D=2n^2$ for everything else. Give $e$ the score $2x_e-s$. To see sufficiency
divide the matrix by $s$. It is a convex combination of permutation matrices.
Indeed Hall's condition holds on its positive support by the line sums. Subtract
the least weight on a supported matching along all its edges. Either the matrix
is exhausted or we can repeat with equal positive line sums and fewer nonzero
entries.

In this distribution of permutations the mass using any edge forbidden by the
other tests is less than $1/2$, by the union bound over at most $n^2$ cells.
More than half the mass respects the pin on $e$ if one is given. Some matching
therefore respects all pins. Conversely the weights of Theorem 12 realize every
permitted matching, including the required strict sign at $e$. $\square$

A whole row of $S$ costs only polynomially many records, since $R(S)=n+1$. A
diagonal with the same number of cells costs exponentially many, since
$R(S)=2^n$. The positions matter.

For a three-by-three square we can also check the exact number. If the six
permutations give $K$ different patterns on $S$, the crossing argument requires
at least $\lceil K/2\rceil$ records. Pair off the patterns to attain this. In
each record take strictly positive weights on the permutations of its one or two
patterns. Use majority by weight for each cell of $S$, with a tie permitting
neither pin. For every other requested bit require the weight of disagreement to
be less than $1/(2N)$ of the total, where $N$ is the number of targets.

If any varying cell of $S$ is pinned, the pins select one pattern of weight more
than half. Otherwise all the mass is available. Less than half can disagree with
any of the other pins taken together. The record is sound. For completeness put
almost all the weight on a single permitted permutation. The
[exhaustive check](experiments/pieces.py) on all 512 choices of $S$ gives 10
requiring one record, 42 requiring two and 460 requiring three.

## 12. What can one more Collection do?

Fix the alternatives A and B throughout. Allow only **strict** decisions. No
conditionals. The subjects are individuals other than A and B, or binary
Collections of them. Their depth is the greatest number of joins above any
individual. For example $((X,Y),H)$ has depth two. The question is always
whether a specified individual Q must favor A.

Include in the input a list of signed binary integers, one proposed score for
each named individual other than A and B. Reject a malformed record or a list
that fails any recorded decision. By §11.1 a valid list gives a completion. In
deciding necessity we still quantify over **all** completions.

**Theorem 13 (nesting).** Under deterministic logspace many-one reductions, this
question is

- complete for NL at depth at most one,
- complete for P at depth at most two, even with at most three distinct
  individuals per subject.

In the second lower bound every question of depth two can have the same
orientation. The two completeness results don't presume that the classes are
different.

### 12.1 The order of the scores

**Proof for depth one.** Use two vertices $x,-x$ for the score of each
individual. For a decision on a pair, write the following arrows.

$$
 x+y>0\quad\longmapsto\quad -x<y,\quad -y<x .
$$

Use the reversed arrows for a negative decision. An individual counts as a pair
of equal terms in this calculation. Every arrow $u<v$ has a reflected arrow
$-v<-u$.

**Q is forced positive exactly when there is a path from $-q$ to $q$.** A path
gives $-q<q$. Conversely suppose there is no such path. Take the supplied
scores. Let $k$ be a positive number greater than $|q|$. Give each vertex $u$
the bonus $b(u)=k$ if reachable from $-q$, counting $-q$ itself, and zero
otherwise. Change each signed score by

$$
 u\ \longmapsto\ u+b(u)-b(-u).
$$

Opposites remain opposites. The bonus is nondecreasing along arrows, and the
subtracted bonus is nonincreasing by reflection. Every strict inequality
persists. But Q now has score $q-k<0$.
[Lean verifies this path criterion](lean/Knowing/Order.lean).

We can guess a simple path in nondeterministic logarithmic space, keeping a
vertex and a step count and rescanning the record. Use dense indices with an
explicit list of individuals. Input validation is in deterministic logspace.
Check a sign by comparing the sums of the positive and negative terms,
rescanning the integers for successive bit positions with a bounded carry. At
depth two there are still at most four terms after clearing the denominators.

For hardness, start with directed reachability on $v$ vertices. Use layers
$0,\ldots,v$. From one layer to the next allow each directed edge and also
waiting at any vertex. Give each vertex in each layer its own score. Require the
initial source to be positive. For every edge from $x$ to $y$ require $x<y$ by
using one fresh $h$ and the two decisions

$$
 x+h<0,\qquad y+h>0 .
$$

Such an $h$ exists exactly when $x<y$. Give the input checker scores $2i+2$ in
layer $i$ and $-2i-3$ for each helper leaving it.

A reachable target at layer $v$ must be positive. If it is unreachable, subtract
$2v+4$ from every unreachable vertex score, at every layer. No edge leads from a
reachable vertex to an unreachable one. The strict inequalities therefore
persist, and we can choose the helpers again. The target score is now negative.
The reduction prints each layer with logarithmic counters. $\square$

The same graph argument extends §11.4. Even arbitrary fixed **lists** of
depth-one decisions with common anchors per pin cannot prepare matching with
polynomial total length. Include ties if desired by using reflected weak
inequalities in both directions. The requirements are inconsistent exactly when
a directed cycle contains a strict arrow. For sufficiency of the consistency
test, order the strongly connected components topologically. Let $R(u)$ denote
the position of the component of $u$. Assign $R(x)-R(-x)$ to $x$. On a strict
arrow $u<v$ the first rank increases strictly and the subtracted rank decreases
strictly. For a weak arrow use weak inequalities. Detecting such a cycle is
monotone in added decisions.

### 12.2 A conjunction without conditionals

**Proof for depth two.** For membership, write the decisions as strict linear
inequalities using the scores of §11.1. Append $q\le0$. A solution can be scaled
by a single positive factor to make every required strict margin at least one.
The resulting rational linear program can be decided in polynomial time. Use the
complement of its answer on valid inputs.

For hardness take a topologically ordered circuit of constants, binary AND and
binary OR gates. We are given the input values. Treat these as constants too. We
use the standard completeness of directed reachability and monotone circuit
value, respectively, in
[Immerman, Chapter 3](https://people.cs.umass.edu/~immerman/book/ch3.pdf#page=14).
For the ordered form one may unroll the marking algorithm for alternating
reachability. In each of $v$ rounds retain the old marks and add a mark for each
satisfied successor test, using OR or AND according to the vertex. Print the
rounds in order, expanding long operations into binary ones. Every round before
stabilization adds at least one mark.

Give wire $i$ a score $z_i$, numbering from zero. Require $z_i>0$ for true
constants. Require nothing for false constants. For a gate with inputs of scores
$a,b$ require

| Gate | Requirement         |
| ---- | ------------------- |
| OR   | $z_i>a$ and $z_i>b$ |
| AND  | $z_i>(a+b)/2$       |

Use one fresh $h$ per gate. For OR require $z_i+h>0$, $a+h<0$ and $b+h<0$. For
AND require $z_i+h>0$ and $(a+b)/2+h<0$. The second test is exactly a negative
decision at $((A',B'),H)$, with $A',B'$ the input individuals. For identical
inputs replace their pair by that individual.

If a wire is true, induction forces its score positive. Conversely let $g$ be
the number of wires and set

$$
 z_i=2i+2-(g+1)4^{g-i}\,[\text{wire }i\text{ is false}].
$$

At a true gate the first term alone exceeds both input scores. At a false OR
both inputs pay at least four times its deduction. At a false AND at least one
pays that much, so even the average pays at least twice the deduction. This
leaves a gap of at least two in every gate bound, so $h=1-z_i$ works for each
gate, including all uses of its output. Even the smallest deduction is
$4(g+1)>2g$, so every false wire is negative. In particular the output is forced
positive exactly when the circuit accepts.

To supply the valid completion **without** evaluating the circuit, just give
every wire $2i+2$ and every helper for gate $i$ the score $-2i-1$. This works
for all gates and all input values. The record, the designated output and the
completion take logarithmic workspace to print.
[Lean verifies both completions and the equivalence](lean/Knowing/MonotoneValue.lean)
for arbitrary acyclic networks. $\square$

### 12.3 Printing an entire system of inequalities

We can go further. Suppose someone writes a finite list of homogeneous strict
linear inequalities with rational coefficients in binary. We want to prepare
once, then activate any subset of the list, appending **one positive decision on
an individual** per active row.

**Lemma (strict inequalities).** There is a polynomial-time preparation using
the depth-two language of Theorem 13. The resulting record is consistent exactly
when the active inequalities are jointly feasible. It has a simultaneous tie if
we erase the requested signs.

**Proof.** Clear denominators in each row. For a positive test on a linear form,
make a list of signed variables, repeating each as many times as the absolute
value of its coefficient. Pad by zeros to a power of two, using at least one
position. The average has the required sign.

This list could be very long. Keep it as runs of equal terms. Split an interval
at its middle only if it contains a change of term. Otherwise give its value by
one leaf. At any one depth every split uses a different boundary between runs.
The number of depths is at most the bit length of the padded length. We can
print this tree of averages in polynomial time with binary interval endpoints.

Give each node a fresh score $r$. Instead of requiring the exact value, require
a strict lower approximation. The following table gives the decisions. Use a
fresh helper $h$ in each row which needs one. A displayed expression gives the
sign of the score up to a positive factor.

| Desired bound | Decisions              |
| ------------- | ---------------------- |
| $r<0$         | $r<0$                  |
| $r<-x$        | $r+x<0$                |
| $r<x$         | $r+h<0$, $x+h>0$       |
| $r<(a+b)/2$   | $r+h<0$, $(a+b)/2+h>0$ |

Use the **printed child scores** $a,b$ in the last line. Inductively every score
is below its ideal value. To activate a row require its root score to be
positive.

Conversely for feasible variables, set every score at height $j$ above the
leaves to its ideal value minus $(j+1)\varepsilon$. Take height zero at leaves
and one more than the larger height at a fork. Every bound is strict. Choose a
common $\varepsilon>0$ small enough to keep all active roots positive. There are
finitely many. The helpers now have nonempty open intervals to choose from. This
also works with arbitrary sharing of earlier nodes. Use §11.1 to realize all
these scores at once. $\square$

[The profile theorem](lean/Knowing/Scores.lean) in Lean checks the translation
between actual decisions and scores, including legality.
[The network theorem](lean/Knowing/Averages.lean) checks the two directions for
every activation set.

For example, in Theorem 12 eliminate the fixed line equations by retaining $s$
and the upper left $(n-1)$-square. The final entry of each of those rows or
columns is $s$ minus its retained sum. The bottom right entry is the sum of the
square minus $(n-2)s$. This leaves only strict tests. Thus the one-record
construction for matching works even in this small language. The two signs of a
target can activate two different individuals.

### 12.4 A comparison with linear programming

Which known computational model have we reached? Write $y_i=1$ when a permission
remains. Let a missing permission activate a fixed strict decision. A record
accepts when all the decisions can be satisfied. We can even allow a fixed list
of decisions per missing permission.

With polynomial time in both directions this model is equivalent to testing
whether the following maximum is positive.

$$
 \max\{c^\mathsf{T}x: Ax\le b+By,\ x\ge0\},\qquad B\ge0 .
$$

Use rational data and charge all their bits. Require the maximum to be defined
on the Boolean inputs of interest. This is the MAX-RIGHT case in
[de Oliveira Oliveira and Pudlák, Definition 3.1](https://users.math.cas.cz/~pudlak/monotoneLP.pdf#page=4).
They also study real coefficients and other placements of the inputs. In
particular the ability of linear programming to handle matching is known. Here
we are asking how to get that ability with the permitted decisions of a space.

**From a record.** Bound all scores in $[-1,1]$ by uniform rescaling. Maximize a
common margin $t$ between zero and one. Require each oriented score to be at
least $t$. A decision activated by a missing permission need only have oriented
score at least $t-2y_i$. At $y_i=1$ this imposes no restriction. Shift signed
variables to nonnegative ones. Zero scores with $t=0$ are always feasible. The
maximum is positive exactly for feasible records.

**To a record.** Replace $y$ by variables $0\le u_i\le1$. Activate $u_i\le0$ for
a missing permission. Require $c^\mathsf{T}x>0$. This works since $u\le y$,
$B\ge0$ and we may choose $u=y$. Homogenize by replacing 1 by a scale $s>0$,
including in the constant vector $b$. Scale all variables together to obtain
$s\ge1$ and $c^\mathsf{T}x\ge1$. Dividing by $s$ gives the converse. This leaves
only weak rational inequalities, including just one optional row per permission.

Here is why replacing those weak inequalities by strict ones is safe **uniformly
over all future subsets**. Clear denominators. Write the full system as
$Dz\le e$ with $d$ variables, and bound the absolute values of all entries by an
integer $H\ge1$. Let

$$
 L=(d+1)!\,H^{d+1},\qquad
 \varepsilon=\frac1{(d+1)L+1}.
$$

Replace each row by $D_j z<e_j+\varepsilon$. Old solutions remain solutions. If
any subsystem was inconsistent,
[Farkas' lemma](https://docs.mosek.com/modeling-cookbook/linear.html#farkas-lemma)
gives nonnegative multipliers on its rows with

$$
 \lambda^\mathsf{T}D=0,\qquad\lambda^\mathsf{T}e=-1 .
$$

Choose such a vector with smallest support. The used augmented rows are
independent. Otherwise add a multiple of a dependence until one positive
multiplier first vanishes. There are at most $d+1$ used rows, and solving on
independent columns by Cramer's rule bounds each multiplier by $L$. The
numerator is a determinant of order at most $d+1$ and the nonzero integer
denominator has magnitude at least one. The weighted sum of relaxed right sides
is still negative.

Finally homogenize the resulting strict rows with a **new** positive scale,
which can be divided out. Every integer introduced has polynomial bit length.
Apply §12.3. This gives one fixed depth-two record and one positive individual
decision per missing permission. No search for a drawing or for an active subset
was used in printing it.

## 13. What if we also tell the Observer how many?

Imagine giving the Observer a record with places to add more decisions. A new
pin adds a single strict decision at its own place. Removing a pin simply
removes that decision. This is a severe restriction on how we can communicate
with a computation. For example we can require a score to be positive by adding
a decision. How would we require it to be negative by **doing nothing**?

One small additional piece of information will let us do the equivalent of both.

### 13.1 An exact weight

Give each possible addition a positive integer weight $w_i$. The Observer knows
that the total weight of the set $A$ of actual additions will be $N$. A Boolean
program can see these additions as bits and use both their values and their
negations.

**Weighted inputs lemma.** From any Boolean circuit $C$ on these bits we can
prepare a single depth-two record of strict decisions. Each actual addition
appends one positive individual decision. For every $A$ of weight $N$ the record
has a completion exactly when $C(A)=0$. The construction is polynomial in the
bit lengths of the weights, the bound and the circuit.

**Proof.** Pass to negation normal form as in §6.1. Take positive scores $s$ and
$u_i$. An addition at $i$ requires $u_i>s$. It will be printed by §12.3. Write
$T=\sum_i w_i u_i$. Give each wire $v$ a score $z_v$. Make these requirements
permanent.

| Wire              | Lower bound on its score |
| ----------------- | ------------------------ |
| True              | $z_v>0$                  |
| False             | $z_v>-s$                 |
| Input $i$         | $z_v>u_i-s$              |
| Negated input $i$ | $z_v>T-w_i u_i-Ns$       |
| AND of $a,b$      | $z_v>z_a+z_b$            |
| OR of $a,b$       | $z_v>z_a$ and $z_v>z_b$  |

Finally require $z_o<0$ for the output $o$.

Every true wire is forced positive. In particular if $i$ is absent, **other**
additions already account for weight $N$. So $T-w_i u_i$ is at least $Ns$, even
if we don't know anything else about $u_i$. The two gate rows now give the
induction. A true output prevents completion.

Suppose the output is false. We must give values that work even when one wire
has many different uses. Let $W=\sum_i w_i$ and let $d_v$ be the depth of a
wire, starting at zero. Set

$$
 a_v=(W+1)3^{d_v},\qquad s=a_o+1,\qquad
 u_i=1+s[i\in A],\qquad z_v=a_v-s[v\text{ is false}].
$$

Then $T=Ns+W$. Both input bounds hold. For a false negated input the bound is
$W-w_i-w_i s$, and $w_i\ge1$. At an AND, $a_v$ exceeds the sum of the allowances
on the two children. A false AND has at least one false child, paying the
deduction $s$. A false OR has two. Thus the gate bounds hold, and $z_o=-1$. All
the integers here have polynomial bit length. We don't need to compute the truth
values when printing the requirements.

[Lean checks the soundness](lean/Knowing/Activate.lean) and
[the common assignment](lean/Knowing/Offsets.lean) for an acyclic circuit with
arbitrary reuse. Apply §12.3, taking all fixed inequalities as initially active.
$\square$

### 13.2 How much extra information?

Let there be $n$ targets that can be pinned. Give each possible positive or
negative pin weight one. With $k$ pins there remain $n-k$ units of weight to
account for. Provide

$$
 b=\lceil\log_2(n+1)\rceil
$$

additional places of weights $1,2,4,\ldots,2^{b-1}$. Add decisions at the
positions of the one bits in the binary representation of $n-k$. The empty case
uses no extra places. The common total is now $n$. Counting and writing these
bits takes polynomial time.

For example with five targets and two pins, add the markers for one and two.
With three pins, add only the marker for two. Learning one more fact about the
targets can now **remove** a decision about the count. The feasible sets for
these two queries need no longer be nested.

**Theorem 14 (preparation by decisions).** P $=$ NP if and only if a uniform
polynomial-time algorithm, given $F$, prints one record of the kind just
described, feasible exactly for legal requests with $E_F=1$ when supplied their
pins and count markers. Correctness is required on every legal request with the
prescribed markers. The printer also specifies which individual to use for each
addition.

**Proof.** If P $=$ NP, use Theorem 3. The bit for permission $p_i^+$ is the
negation of the bit for a negative pin, and conversely. Take $C$ to compute the
negation of the circuit's answer. Apply §13.1. Conversely print the record and
add the markers for $n$, leaving every target free. Decide feasibility by
rational linear programming as in §12.2. This decides 3-SAT. $\square$

The marker length is optimal for one stronger objective. Suppose that
independently of which circuit we will ask about, the initial record must remain
consistent on every legal request and must **force** the value of every pin bit,
by opposite answers to its own comparison. Then at least $b$ extra places for
optional decisions are necessary, even if we can select which to use by an
arbitrary function of the request.

Indeed, add one pin at a time along a chain of $n+1$ requests. The same
additional mask cannot be used twice. Every completion of the later record would
also complete the earlier one, although at least one forced bit has changed.
Thus $2^b\ge n+1$ is necessary. For sufficiency remove the output condition of
§13.1 and compute each input and its negation. Give each pair a fresh readout
$r_i$ with $z_{\mathrm{pos}}<r_i<-z_{\mathrm{neg}}$. True wires are forced
positive. The displayed assignment with $s$ bigger than twice every input
allowance leaves these intervals nonempty. The readouts therefore have the
desired forced signs, and §12.3 preserves the strict tests on the same
underlying variables.

This necessity statement concerns decoding every bit. Theorem 12 already gives a
useful decision procedure needing **no** count.

### 13.3 A fixed book doesn't even need the count

We can remove the extra communication by fixing a different problem for the
printer. Take the universal book $U_{n,m}$ from §3.2. Restrict the requests to
presentations of $F$ as described there. We always pin exactly $6mn$ selection
bits. The remaining targets are always free.

It follows that P $=$ NP if and only if, given $n,m$ in unary, we can print in
polynomial time one strict depth-two record with **one individual per possible
selection pin**, accepting precisely the satisfiable presentations by
feasibility. No computation beyond placing the pins is required after
preparation to specify the record. To see this apply the weighted inputs lemma
at that fixed count for the forward direction. For the reverse direction,
renumber densely, print the record, place the pins and solve its linear program.
Handle $n=0$ separately.

The distinction is important. We have located a family of ordinary decisions
powerful enough to carry the answer, provided we can construct the family. The
work of finding it is the very question we set out to answer.

## Part V. What if we know the tests but not their weights?

## 14. Could we at least answer a list of questions together?

I'll give the Observer a way to perform $d$ tests. He can run them on any book.
He can read all $d$ results. The rule for combining them is simple. Give each
test a weight, multiply each answer by its weight and check whether their sum
exceeds a threshold.

I give him the tests, but keep the weights and threshold to myself.

### 14.1 What could be missing from a prescription?

Here are three different assumptions. In each, the input is a presentation of
§3.2 and the desired answer is whether it has a completion. The number of tests
and their running times are polynomial in the size parameters. In the last two
assumptions one deterministic polynomial-time program supplies the tests, given
those parameters in unary.

1. **Existence.** Every pair of distributions on yes and no presentations admits
   a polynomial-size monotone test with inverse-polynomial absolute advantage.
   Use the same two polynomial bounds for all the distributions.
2. **A printed list.** The same assertion holds with a test from one printed
   list. Which test works can depend on the distributions.
3. **Unknown weights.** One real linear threshold of the printed answers gives
   the right answer on every presentation. There is no bound on the weights.

By Theorem 6C and §3.2 the first assumption is equivalent to SAT having
polynomial-size circuits. In the second, pick $M$ as at the end of §6.15. Supply
the constant tests too. Every response in (1) of §6.13 can be taken from the
printed list. Section 6.14 gives a signed sum of those tests separating **all**
yes presentations from **all** no presentations. Taking any cut between the two
ranges gives the third assumption. In fact here the integer weights are
polynomially bounded. This argument uses only the legal presentations.
Equivalently, in the finite proofs of §6.13 we can take the input domain itself
to be that set.

The third assumption is the familiar polynomial-time many-one reduction of SAT
to linear threshold functions, written $\mathrm{SAT}\le_m^p \mathrm{LT}_1$. We
use the definition of
[Buhrman, Fortnow, Hitchcock and Loff, §2](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=3).
For clarity the equivalent formulation we'll use is

$$
 u\in\mathrm{SAT}\quad\Longleftrightarrow\quad
                     w_\ell\cdot U(u)>0,\qquad |u|=\ell .
$$

One program computes the Boolean vector $U(u)$ in polynomial time. Its dimension
is polynomial in $\ell$. The vector $w_\ell$ can be completely unknown. Include
a constant coordinate for the threshold. We can arrange that **no** score is
zero by sliding the threshold a little. There are only finitely many scores at a
length. In particular no algorithm for arithmetic on arbitrary real inputs is
being assumed.

To pass from book shapes to lengths, use a block for each of the polynomially
many possible shapes, including its own constant. Activate only the block for
the decoded shape. Handle malformed strings and constant answers with extra
indicators. To go back, encode a presentation as a SAT question. Multiple
lengths can again be put in separate blocks. These Boolean computations have
uniform circuits by §3.1. Even if we require the printed tests to be monotone on
the pin inputs, §13.3 fixes the weight on legal presentations, so §6.6 supplies
all negated literals.

If both the tests and suitable rational weights could be printed in polynomial
time, we would have P $=$ NP. What can we do given just the tests?

### 14.2 A consequence for parallel queries

**Theorem 15 (unknown weights).** If $\mathrm{SAT}\le_m^p \mathrm{LT}_1$, then

$$
                  \mathrm{FP}^{\mathrm{NP}}_{\parallel}
                     = \mathrm{FP}^{\mathrm{NP}[\log]} .
$$

On the left a deterministic polynomial-time program can submit one
polynomial-size list of NP questions, chosen before seeing any answers. It gets
the entire answer vector and can use that vector to produce a string. On the
right it gets only $O(\log(n+2))$ yes or no replies on inputs of length $n$,
choosing each question after seeing the earlier replies. **The whole string**
must be recovered.

In particular the conclusion follows if SAT reduces to a sparse set by a
majority truth table. In this reduction a polynomial-time program prints a set
of questions. SAT holds exactly when more than half belong to a fixed set
containing polynomially many strings at each length.
[Buhrman and coauthors, Theorem 6](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=7)
give the implication to $\mathrm{LT}_1$. Their
[final remarks](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=10)
explicitly ask about the equality above for this majority case. They also
describe the earlier result for the disjunctive case where a single yes among
the questions suffices. We'll give a direct proof for arbitrary linear
thresholds and an elementary alternative for the majority case.

**Proof.** The inclusion from right to left always holds. Generate the questions
down every path in the binary tree of possible replies, submit them together and
follow the actual path. Logarithmic depth makes the tree polynomial in size.

For the other direction suppose we have $m$ NP questions. These might be $m$
different books with the same question about Q on each, asking whether Q can
favor B. Let $A$ be the unknown set of yes indices. We will print a
polynomial-size list containing $A$, with **no oracle calls**. The
logarithmically many calls will select one entry.

Try each integer $k$ from zero to $m$. Consider this new NP question with a mask
$q\in\{0,1\}^m$.

> Can you exhibit $k$ distinct indices, with a witness for each, such that an
> odd number of the exhibited indices have $q_i=1$?

Denote its answer by $a_k(q)$. For $k=|A|$ the only possible set of indices is
$A$. Even if each individual yes has many witnesses,

$$
                     a_{|A|}(q) = \sum_{i\in A} q_i \pmod 2 .
$$

Encode the question as SAT by unrolling the polynomial-time verification as in
§3.2. For each mask we can now **compute** the vector $U_k(q)$ for this
question. We needn't know the answer. Use separate blocks for different output
lengths as before. Let $d\ge1$ bound the resulting dimension. This is polynomial
in the original input size, independently of how many masks we'll use or how
we'll choose them. In particular the input to the verification contains the
mask, never the growing list of candidates.

### 14.3 Which prefixes could still work?

At a fixed $k$ start with just the empty prefix. At each step append both
possible bits to each surviving prefix. Let $C$ be the resulting set of $K$
distinct candidates, each of length $j$. Choose the smallest $r$ with $2^r>K^2$.

Assign an $r$-bit vector $c_i$ to each position $1\le i\le j$ so the sums

$$
                     v_B=\bigoplus_{i\in B} c_i,\qquad B\in C
$$

are all distinct. Here a prefix is the set of positions at which it says yes,
and $\oplus$ adds vectors modulo two.

**How to choose them.** Work one position at a time. At every step avoid as the
next $c_i$ all pairwise differences of the partial sums so far, including zero.
There are at most $K^2$ forbidden vectors. If two bits are equal, a previous
distinction is preserved. If they differ, an equality would use one of the
forbidden differences. This proves the assertion by induction. Trying all
$2^r\le2(K^2+1)$ choices is cheap.

For each of the $2^r$ vectors $z$, form a mask with $q_i=z\cdot c_i$ modulo two
on the prefix, zero afterwards. Make one matrix with rows $U_k(q)$ for all these
masks. For a candidate $B$, its predicted column of replies is $z\cdot v_B$
modulo two. Keep $B$ precisely if **some** real linear form on the rows fits its
column. Allow a different linear form for every candidate at every step.

This check uses ordinary
[polynomial-time rational linear programming](https://courses.csail.mit.edu/6.854/20/Notes/n14-LP_algorithms.html).
Require a score at least one on positive rows and at most minus one on negative
rows. Strict feasibility implies feasibility with this margin by rescaling,
since the rows are finite. The coefficients supplied to the program are just
bits and signs. We don't need to bound the hidden weights in order to do the
check.

For the correct $k$, the prefix of $A$ always survives. Its actual threshold
works. Why should **few** candidates survive, even when $k$ is wrong?

### 14.4 Count the surviving columns

Replace the two replies by opposite signs. For two distinct candidates the
corresponding columns are orthogonal. Indeed, the sum of the products of the
signs is

$$
             \sum_z (-1)^{z\cdot(v_B\oplus v_{B'})}=0 .
$$

Toggle any coordinate where the two vectors differ to pair opposite terms.

Let $H$ be the matrix of the $t$ surviving columns, with $R=2^r$ rows. Assume
$t>0$. Then $H^\top H=R I$ so its spectral norm is $\sqrt R$. Its sign-rank is
the minimum rank of a real matrix with these strict entry signs. It is at most
$d$. Multiply the common matrix of rows by the matrix of fitting weight columns.
By
[Forster's sign-rank bound](https://www.sciencedirect.com/science/article/pii/S0022000002000193)
we have

$$
             \sqrt t =\frac{\sqrt{Rt}}{\|H\|}
                    \le \operatorname{signrank}(H)\le d.
$$

Thus **at most $d^2$ prefixes survive**. This also bounds the next $K$ by
$2d^2$. All the preceding computations are polynomial. In particular there was
no need to try every mask of length $m$.

### 14.5 Select the right answer

After all $m$ steps, combine the lists for the $m+1$ choices of $k$ and remove
duplicates. Number the $L$ entries starting from zero. The list contains $A$.
Give entry $B$ number

$$
                     |B|L+\operatorname{index}(B).
$$

Ask whether any entry numbered at least $u$ has witnesses for **all** the
indices it claims. This is in NP. Those entries that can qualify are subsets of
$A$. Among them $A$ alone has the largest cardinality. Thus the largest
attainable number decodes to $A$.

Use binary search on $[0,(m+1)L)$, padding the range to a power of two. At most
$\lceil\log_2((m+1)L)\rceil$ replies suffice. We have $L\le(m+1)(d^2+1)$
including the empty case. The resulting cost is logarithmic in the original
input size. $\square$

The [Lean proof](lean/Knowing/Census.lean) checks the finite extraction
including the query count, the [choice of masks](lean/Knowing/Masks.lean),
[pruning](lean/Knowing/Prune.lean) and the
[rectangular sign-rank calculation](lean/Knowing/Columns.lean). It uses
[Cslib Frontier's formalization of Forster's theorem](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Communication/Forster.html).
Here the filtering predicate in Lean is mathematical feasibility. For the full
machine proof [§16.6](#166-can-we-do-the-whole-calculation-with-integers) gives
a second route, using only integer determinants.

### 14.6 For majority we can just add and square

There is a version which avoids both linear programming and Forster's theorem.
Use the majority reduction directly at each mask. Suppose each printed set $Q_z$
has at most $u$ entries. At most $s$ strings of the sparse set $S$ have lengths
we could print. These bounds are polynomial in the original size.

For a string $a$ occurring in the printed sets, put $V_a(z)=[a\in Q_z]$. Add one
column $V_*(z)=-|Q_z|$. Then the actual replies are the signs of

$$
                V_*(z)+2\sum_{a\in S} V_a(z),
$$

with zero counted as no. To give a nonzero integer margin, double this score and
subtract one. Treat the constant one as another column. We now have a row vector
$V(z)$ with squared norm at most $u+u^2+1$ and a hidden vector $w$ with squared
norm at most $16s+5$. We can print the matrix by taking the union of the strings
that actually appear.

Write $h_B$ for a candidate column, using $+1$ for yes. Compute

$$
             b_B=\frac1R\sum_z h_B(z)V(z).
$$

For the correct column $w\cdot b_B\ge1$. By Cauchy–Schwarz we can therefore
discard every candidate that fails the test $\|b_B\|^2\ge 1/(16s+5)$. In the
other direction the candidate columns are orthonormal for the **average** inner
product. Projecting each coordinate of $V$ onto these columns gives

$$
             \sum_B \|b_B\|^2\ \le\ \frac1R\sum_z\|V(z)\|^2
                          \ \le\ u+u^2+1 .
$$

Consequently at most $(16s+5)(u+u^2+1)$ candidates survive. This bound is
independent of the number of different strings in the matrix, which could itself
have depended on the list size. The same proof works for any polynomially
bounded integer weights on polynomially many printed bits, including §14.1's
second assumption. [Lean checks the two inequalities](lean/Knowing/Energy.lean).
In §16.9 we give a shorter argument when it suffices to exclude one candidate.

The [implementation](experiments/batch.py) can run either filter. We tested all
31 possible answer vectors for zero through four questions, giving each yes
several witnesses. [The test fixture](experiments/check_batch.py) first solves
the mask questions to manufacture inputs for a threshold, so it makes no
assumption about the cost of finding them. The two filters retained 119 and 212
candidates in total. They both recovered every answer vector. CaDiCaL
independently checked the [printed questions](experiments/batch_tape.py) as
formulas and as books.

### 14.7 How close is this to choosing the weights?

Suppose a formula has exactly one satisfying assignment. For each mask ask
whether some satisfying assignment has odd parity on this mask. The answers are
precisely the parities of the unknown assignment. The same pruning keeps a short
list containing it. We can simply test every entry of that list. There is no
need for even a single oracle call. When there are several solutions the
procedure might miss them all, but it can never exhibit a false solution.

This gives P $=$ UP under the same threshold assumption, by applying the
argument to the unique accepting computation of any unambiguous polynomial-time
machine. Using the
[Valiant–Vazirani isolation reduction](https://ics.uci.edu/~vazirani/ValVaz.pdf)
and checking every proposed witness gives RP $=$ NP. That still leaves a
question about deterministic search for an arbitrary satisfying assignment.

Here is one precise obstacle. Suppose we could print, in polynomial time, a
polynomial list containing the vector of actual replies to a polynomial
**adaptive** sequence of questions. At each variable ask if a solution still
exists after setting it false and keeping the previous choices. If yes set it
false, otherwise true. Try each alleged reply vector and verify the resulting
assignment. This would decide SAT in P. Conversely P $=$ NP would give a list
with just one entry.

The count argument in §14.2 cannot be used unchanged. Suppose the first question
has answer yes. A yes leads to a question with answer no, and a no leads to a
question with answer yes. The real transcript is $10$. Claiming $01$ also
exhibits one legitimate yes on the path it claims. The number of yes replies has
lost the information we needed. Choosing the lexicographically greatest path
whose yes replies have witnesses does work. At the first disagreement, claiming
yes when the true reply is no is impossible. But this maximization has an
exponential range. We no longer get a list by trying all possible values. We'll
change the search itself.

## 15. How can we use a list without knowing which entry is right?

For a self-contained treatment of §§15–16 on ordinary SAT instances see
[Logarithmic Membership Comparability of SAT Implies P = NP](../comparability/one_wrong_answer_sheet.md).
For arbitrary languages the companion
[Linear Advice from Membership Comparability](../comparability/linear_advice.md)
shows that one excluded answer sheet for every fixed-size group suffices to
verify either answer given a linear amount of advice.

We can, in fact, find a satisfying assignment deterministically. We need much
less information than the list in §14.2. The useful promise concerns the
uniqueness of **part** of a completion.

Here is the additional service I want for the Observer. I'll mark some places in
a book. Print a short list of possible strings of replies in those places. If
the book has a completion and all its completions agree in the marked places,
the common string must be on the list. In every other case, print anything. Even
on the promised inputs the other entries may all be wrong.

Use the following precise version. An input is a Boolean circuit $C(y,w)$ with
two blocks of input bits, each bit explicitly named. Put

$$
                   R_C = \{y : \exists w,\ C(y,w)=1\}.
$$

One deterministic program must print in polynomial time a list of strings of the
indicated length, with the guarantee

$$
                    R_C=\{y\}\quad\Longrightarrow\quad
                    y\text{ is on the list}.
$$

The clock applies to **all** inputs. Call this the **listing problem for unique
projections**. The book version with marked Boolean subjects gives this one by
naming the gates, keeping the names of the $y$ inputs and using §2. In the other
direction check the completion with a circuit. A marked reply with three
possibilities can be given two bits.

**Theorem 16 (unique projections).** The listing problem for unique projections
has a polynomial-time solution if and only if P $=$ NP.

From P $=$ NP we can fix the bits of $y$ one by one, testing for a completion at
each step. This gives a single entry whenever there is a solution. For the other
direction we'll prove a quantitative statement. Suppose the program takes time
$T(l)$ on circuits of description length at most $l$, including writing the
list. There is a polynomial $p$, independent of $T$, such that we can find a
satisfying assignment of an arbitrary circuit, or correctly report that there is
none, in time

$$
                  \operatorname{poly}\bigl(N+T(p(N))\bigr)
$$

on inputs of length $N$. In particular there is **no iteration of $T$ on its own
output length**.

### 15.1 Where should we look in the tree?

Take the original length $N$ to be at least two by padding. At a general stage
we have a circuit $F$ on $k\le N$ bits. Its satisfying assignments may be
numerous. We can afford a moderate number $B$ of copies of the circuit in a
temporary question. Use throughout

$$
       r=1+\lceil\log_2(N^2)\rceil,\qquad B=2^r,\qquad
       2N^2\le B<4N^2.
$$

Let $A_j$ be the set of distinct $j$-bit prefixes of satisfying assignments of
$F$. We have no way yet to read $A_j$. We do know that $|A_0|\le1$ and

$$
                         |A_{j+1}|\le 2|A_j|.
$$

Thus, if there are at least $B$ solutions, some level $j$ with $r\le j\le k$ has
between $B$ and $2B$ prefixes. Take the first crossing of $B$.

**How to read a level if we guess its size.** We apply the
[parallel census technique](https://arxiv.org/pdf/cs/0007025#page=3) to
extendible prefixes. For an integer $a$ between one and $2B$, make a circuit
with $a$ copies of $F$. Require all the copies to accept. Require their $j$-bit
prefixes to be in strictly increasing order. Mark just the prefixes, in order.
The other $a(k-j)$ bits are private to the copies. Equivalently the marked
string $y$ is a list of $a$ different members of $A_j$, written in increasing
order. Every such list can occur, since each row can be extended independently.

When $a=|A_j|>0$ there is exactly one marked string. The number of extensions of
each row is immaterial. In particular, a procedure guaranteed to work only when
there is one **full assignment** would have no obligation here.

### 15.2 Two ways to finish a stage

First use $j=k$ and all counts from $1$ through $B$. Evaluate $F$ on every full
assignment in every well-formed entry. If any succeeds, we are done with this
stage. This handles every satisfiable case with at most $B$ solutions. It may
also finish some larger ones. We can evaluate directly when $k\le1$.

Otherwise try all levels $r\le j\le k$ and all counts $B\le a\le2B$. At each
level collect the lists proposed for these counts. Discard strings of the wrong
length and lists that are out of order or have repeated rows. Keep the first $B$
rows of each remaining list. We now have, separately at each level, an explicit
family of sets, each of $B$ distinct $j$-bit strings. We can drop duplicates of
entire sets. Counts above $2^j$ can be skipped.

If $F$ is satisfiable there is a level at which **one whole set** consists of
extendible prefixes. We know neither the level nor the set. Many sets may
consist entirely of dead ends. If no sets remain we can return failure.

We could try to preserve a solution by retaining one member of every set, with
all its extensions. But there might be far more than $B$ sets. We need a way to
hit many of them with a single restriction on the bits.

### 15.3 Choose a binary matrix one column at a time

Here is a counting lemma that we'll use twice. Write $b=2^h$. Suppose we have
$Q>0$ sets of $K$ distinct $j$-bit strings each. They may overlap arbitrarily.
In time polynomial in $Q,K,j,b$ we can choose an $h$ by $j$ binary matrix $H$
such that

$$
  \sum_S \#\{(x,y)\in S^2 : x\ne y,\ Hx=Hy\}
          \ \le\ \frac{QK(K-1)}{b}.
$$

The sum is over the supplied sets, counting ordered pairs separately within
each. All matrix calculations are over the field of two elements.

**Proof.** Assign each pair to the last position at which it differs. When we
come to position $i$, the earlier columns have been fixed. For a pair assigned
to $i$ there is exactly one bad value of column $i$. It is the XOR of the
earlier columns where the pair differs. Whatever we do at later positions can no
longer change whether this pair collides. Count the marks against each of the
$b$ possible columns and take a least marked one. It costs at most the number of
pairs charged at this step divided by $b$. Sum over positions. This also gives
the claimed algorithm. $\square$

### 15.4 Hit more than half

Use the lemma at a single level with $K=b=B$ and $h=r$. Over all the sets there
are at most $Q(B-1)/2$ **unordered** collisions. If $u$ strings in a set land at
one value, $u\ge1$, the $\binom u2$ collisions pay for at least $u-1$ missing
values. Hence

$$
                 \sum_S |H(S)|\ \ge\ \frac{Q(B+1)}2
                                      \ >\ \frac{QB}2 .
$$

Two useful things have happened at once.

1. Some value $z$ lies in more than half of the images. Count occurrences in the
   printed images to find such a value.
2. Some image has more than $B/2$ elements. The matrix has rank $r$. Otherwise
   its range, a proper subspace, has size at most $B/2$.

Take the restriction $Hx=z$ on the prefix. It permits exactly $2^{j-r}$
prefixes, leaving the suffix free. It meets more than half of the printed sets.
Remove those sets from consideration and repeat on the others, **choosing a
fresh matrix**. Each chosen restriction is an alternative. Intersecting them
would lose the guarantee.

If a level ever supplies $Q\ge 2^k$ sets, just test all the assignments of $F$.
The number of trials is already bounded by the amount printed. Otherwise at most
$k$ repetitions suffice at a level. Across at most $k$ levels we get at most
$k^2\le N^2\le 2^{r-1}$ restrictions. This bound is independent of the exponent
in the running time of the list program.

### 15.5 Spend the saved bit

Complete each matrix with zero columns on the suffix. A full assignment
satisfying a chosen restriction can be generated from $k-r$ arbitrary bits. For
example, scan the columns from left to right, taking a column as a pivot when it
lies outside the span of the previous pivots. Keep a table of all current sums
and the pivot subsets giving them. A new pivot doubles the table, whose final
size is $B$. Set all nonpivot positions freely and fill in the pivot positions
to give the required total. Every assignment in the restriction is obtained.

This map is affine. If $D$ is the invertible matrix of pivot columns and $E$ the
matrix of remaining columns, the pivot bits on free input $u$ are

$$
                            D^{-1}z+D^{-1}Eu.
$$

The constant and the coefficient columns can also be read directly from the
table. Thus the printed circuit for each map takes $O(k^2)$ binary gates, even
with XOR expanded into AND, OR and NOT.

Use $r-1$ additional bits to select one of the printed maps, assigning unused
codes to the first. We have constructed

$$
                G : \{0,1\}^{k-1}\longrightarrow\{0,1\}^k.
$$

Its image is precisely the union of the chosen restrictions. Form the circuit
$F(G(u))$. If it accepts, $G(u)$ is a solution of $F$. Conversely, if $F$ has a
solution, the genuine set from §15.2 was hit. Some extendible prefix lies in one
of the chosen restrictions. **Every extension of that prefix** is still in the
image, including a satisfying one. This proves that existence of a solution is
preserved.

### 15.6 Why the program stays small

There is **one copy of $F$** in the next circuit. The new gates compute input
bits for that copy. Reading the selector and computing all the maps takes
$O(N^4)$ gates, including the multiplexer. For instance one can compare the
selector to each used code, enable that map's outputs and OR the enabled wires
separately at each position. There are at most $N$ stages. Record the maps and
use them in reverse order to recover the original assignment.

The current circuit has $O(N^5)$ gates, hence a polynomial-length description
with ordinary binary wire indices. Each temporary question in §15.1 has at most
$2B$ copies of this circuit and a polynomial number of comparisons. Only the
maps enter the continuing calculation. No temporary question, list or code for
**producing** a list is embedded in the next circuit.

There are polynomially many temporary questions. Every other operation,
including all the trials, column choices and the possible exhaustive branch of
§15.4, takes time polynomial in $N$ and the lengths of the lists supplied. This
proves the quantitative assertion and Theorem 16. $\square$

### 15.7 A run on four bits

Here is a small run of the [program](experiments/check_shrink.py). Number
assignments as integers with the low bit first in prefix order. The satisfying
assignments are $2,4,6,8,9,10$. For this example take $r=2$, $B=4$. The two
restrictions actually printed fit the two available selector values, so we can
use the smaller parameter. The general choice in §15.1 guarantees room in
advance on **every** input.

There are three distinct two-bit prefixes. At three bits the list is
$0,1,2,4,6$. For instance $0$ has extension $8$ and $2$ has extensions $2$ and
$10$. The five-row output for this count is unique. A list of full extensions is
not.

In the run, the direct test found nothing. In integers representing two-bit
vectors the matrices had columns $(1,2,3,0)$ and $(0,1,2,0)$ respectively. Both
targets were zero. The first restriction requires the three low bits to agree.
The second requires bits one and two, numbered from zero, to vanish.

![Two free bits and a selector give eight inputs. The first map gives 0, 7, 8 and 15. The second gives 0, 1, 8 and 9. Outputs 8 and 9 work.](figures/shrink.svg)

The smaller circuit accepts $2,6,7$. The next direct test returned $7$, which
lifts to $9$. The experiment uses a SAT solver to **simulate** the service of
the next section. Its purpose is to check the reduction.

### 15.8 What does this give for the weights?

Assume $\mathrm{FP}^{\mathrm{NP}}_{\parallel}=
\mathrm{FP}^{\mathrm{NP}[\log]}$. Ask in parallel, for each bit $i$,

> Is there an accepting pair $(y,w)$ with $y_i=1$?

The string of replies can be computed with logarithmically many adaptive NP
queries. Run that program on **all** possible reply sequences, without
consulting an oracle. This gives a polynomial list containing the true string of
replies. On the promised inputs this is precisely the desired $y$. Equivalently
we can use the enumeration of parallel answers in
[Beigel's lemma as presented by Buhrman, Fortnow and Torenvliet, §2](https://lance.fortnow.com/papers/files/six.pdf#page=3).

Thus even containment of the parallel class in the logarithmic one implies P $=$
NP. Conversely, if P $=$ NP, we can compute each reply ourselves.
[Lean checks both directions](lean/Knowing/OracleCollapse.lean). By Theorem 15
we have also proved

$$
 \boxed{\quad \mathrm{SAT}\le_m^p\mathrm{LT}_1
       \quad\Longleftrightarrow\quad
       \mathrm{P}=\mathrm{NP}.\quad}
$$

In the reverse direction use a single test that decides SAT. This gives the
implication asked about in
[Buhrman, Fortnow, Hitchcock and Loff, §6](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=10),
including both the majority and disjunctive cases for sparse sets. Section 16.9
shows how to do these two cases by just counting intersections and scoring
pairs.

In the Observer's language, the **second and third** assumptions of §14.1 are
now each equivalent to P $=$ NP. In the easy direction print the exact test. The
first assumption, in which the individual test is allowed to depend on the
distribution and no common list has to be printed, still gives only the
nonuniform conclusion of §14.1.

## 16. Can you give me just one wrong answer sheet?

I hand you a stack of SAT questions. You have to fill in a yes or a no for each.
The only guarantee I ask for is that **at least one of your replies is wrong**.
You don't have to say which.

For example, for two questions, the sheet $01$ rules out just one possibility.
It tells me that if the second answer is yes, so is the first. This is a
conditional of just the kind we started with.

Let $n$ be the maximum length of an individual question, and let
$\lambda(n)=\lceil\log_2(n+2)\rceil$. We use
[membership comparability](https://lance.fortnow.com/papers/files/six.pdf#page=2)
in its threshold form. One deterministic algorithm, in time polynomial in the
total input length, takes any ordered tuple of $t$ formulas and returns a
$t$-bit vector different from their membership vector whenever
$t\ge c\lambda(n)^d$. Here $c,d$ are fixed positive integers. A larger threshold
asks for less.

**Theorem 17 (one wrong answer sheet).** Under this assumption, SAT has a
deterministic search algorithm taking time $2^{O(\lambda(n)^d)}$. In particular

$$
 \mathrm{SAT}\text{ is }O(\log n)\text{ membership comparable}
          \quad\Longleftrightarrow\quad
 \mathrm{P}=\mathrm{NP}.
$$

The case $d=1$ is also called logarithmic approximability. The approximation
here has no error probability. For comparison,
[Sivakumar](https://www.sciencedirect.com/science/article/pii/S0022000099916537)
obtains NP $=$ RP from the logarithmic hypothesis.
[Ben Daniel, §§2–3 and 11](https://arxiv.org/pdf/2609.34952) studies larger
arities, including deterministic reconstruction for a unique assignment,
randomized isolation and an oracle limitation on the exponent. We use a
different reconstruction and apply it to unique **projections**. It is the
passage from those projections to arbitrary satisfiable circuits that removes
the isolation step.

### 16.1 Make every answer sheet possible among the candidates

Go back to the matrix lemma of §15.3. This time we have just **one** set of $K$
distinct strings. Take $h=t$, $b=2^t$. If $K\ge b^2$, the matrix produced by
that lemma gives every one of the $b$ labels on this set.

Indeed write $u_z$ for the number of strings receiving label $z$, and let $D$ be
the number of nonempty bins. Adding in the $K$ diagonal pairs gives

$$
      \sum_z u_z^2\le K+\frac{K(K-1)}{b},\qquad
      D\ge\frac{K^2}{\sum_z u_z^2}
       \ge\frac{bK}{b+K-1}>b-1.
$$

The middle inequality is Cauchy–Schwarz on the nonempty bins. The strict
inequality only needs $K>(b-1)^2$. Thus $D=b$.

### 16.2 Remove one candidate safely

Given $C(y,w)$ as in §15, suppose $y$ has $L$ bits. For any mask $q$ of that
length we can print a SAT instance asking

$$
             \exists y,w\quad C(y,w)=1\ \land\ q\cdot y=1
                       \pmod 2 .
$$

The congruence refers to the inner product. Use the usual binary XOR circuit and
name all gate values as in §3.2. All these instances have length at most a
polynomial $p(l)$ in the original circuit description length $l$. This bound
holds for **every mask**, whatever calculation produced it. Set

$$
                  t=c\lambda(p(l))^d,\qquad b=2^t.
$$

Start with the empty prefix. Append both bits at each successive position,
keeping the candidates distinct. While there are at least $b^2$ candidates,
apply §16.1. Use the $t$ rows of its binary matrix as masks, completed by zeros
beyond the current prefix. Print the $t$ SAT questions above and request one
wrong answer sheet. Delete every candidate carrying exactly that label.

At least one candidate is deleted. If $R_C$ consists of a single $y$, the actual
answer vector equals the label of its prefix. The same $y$ accounts for every
yes, and no other $y$ can give a different parity. Hence its prefix is never
deleted. On an unpromised circuit the width argument still works regardless of
the reply.

Each new stage starts with at most $2b^2$ candidates. The matrix procedure, the
comparator calls and the number of iterations are all polynomial in $l$ and $b$.
At the end we have solved the listing problem in deterministic time
$2^{O(\lambda(l)^d)}$. Nothing in any SAT question describes a list of $b^2$
strings.

Apply Theorem 16. Replacing the original length by a fixed polynomial changes
$\lambda$ by at most a constant factor. The exponent remains $d$. The easy
converse at $d=1$ follows by deciding just the first formula and flipping its
answer. $\square$

### 16.3 Which of the six hypotheses coincide?

[Buhrman, Fortnow and Torenvliet](https://lance.fortnow.com/papers/files/six.pdf)
studied six hypotheses together. Their
[§8](https://lance.fortnow.com/papers/files/six.pdf#page=8) asks, among other
things, for an equivalence between any two. In their terminology the **first
five** are equivalent.

1. P $=$ NP.
2. SAT truth-table reduces to a P-selective set.
3. SAT truth-table reduces to a bounded-approximable set.
4. $\mathrm{FP}^{\mathrm{NP}}_{\parallel}=
   \mathrm{FP}^{\mathrm{NP}[\log]}$.
5. SAT is $O(\log n)$-approximable.

The forward chain is in their §3.
[Arvind and Torán](https://www.sciencedirect.com/science/article/pii/S0020019099000083)
proved the equivalence of (4) and (5) in 1999. Theorem 17 gives the reverse
implication from (5) all the way to (1). Here is a short way to see all the
implications. A truth-table reduction prints a polynomial list of questions
without receiving replies and then combines their membership bits by a
polynomial-time computation. A P-selector chooses one of a pair of inputs,
choosing a member whenever possible. This rules out one of their four membership
patterns. If SAT is in P the reduction can ignore all replies.

For (3) let $h$ be the constant arity of the wrong-sheet algorithm for the
target set. For a whole batch of SAT instances concatenate all the questions in
all their reductions. On the resulting $m$ positions, forbid the indicated
pattern on each $h$-subset. The true vector survives. The surviving family
shatters no $h$-subset, that is, on no such subset does it realize all patterns.
By the Sauer–Shelah lemma its size is at most

$$
                         \sum_{i=0}^{h-1}\binom mi.
$$

This bound holds at every prefix too, using only constraints within that prefix.
Thus we can enumerate by extending one position at a time, testing all
applicable constraints. Run the combining calculations on each vector to get a
polynomial list of possible SAT answer sheets. Section 14.5 gives (4).

From (4), enumerate the adaptive transcripts for a batch of $t$ SAT questions as
in §15.8. The number of resulting vectors is polynomial in the tuple length. For
$t=\lceil C\log_2(n+2)\rceil$ and a large enough constant $C$, it is strictly
less than $2^t$. Print a missing vector. For larger batches it suffices to do
this on the first such block and fill the other places arbitrarily. This gives
(5). Theorem 17 closes the chain.

The [machine proof](lean/Knowing/Five.lean) takes a shorter path. Both (3) and
(4) give lists of possible answer sheets. Either list suffices for §15.8. This
avoids binary search and the choice of a missing vector. The argument from (5)
uses §16.2 to get the list directly for a unique projection.

The sixth hypothesis, a decision procedure promised zero or one full satisfying
assignment, follows from the other five. Our argument gives no converse for that
promise. Indeed the
[oracle in their Corollary 7.2](https://lance.fortnow.com/papers/files/six.pdf#page=8)
separates it from (4). The distinction in §15.1 between one output and one
witness matters here.

### 16.4 How many parallel questions suffice?

We can also weaken the premise in (4). Let $g$ be computable in polynomial time
on unary inputs with $g(m)/\log m$ tending to infinity. Suppose we can compute
the following **one function** using $O(\log m)$ adaptive NP questions. On a
tape of length $m$ read a list of strings, drop the first string and answer up
to the first $g(m)$ remaining questions, in order. Use the binary question of §2
and a total decoder.

Enumerate the transcripts of this fixed computation. It suffices even to have a
polynomial-time list of possible outputs containing the right one on every
correctly encoded tape with no more than $g(m)$ questions. Bound its size by
$(m+2)^a$. Set $C=5a+1$. Choose a constant $N$ so that $g(m)\ge C\lambda(m)$ for
$m\ge N$.

For questions of length at most $n$, put $p=n+N+C$. Use a padding string of
length $p$ and $r=C\lambda(p)$ questions. The encoding takes $m$ bits with

$$
        p\le m,\qquad m+2\le 2p+4+r(2p+2)\le(p+2)^5.
$$

Thus all $r$ replies fit within the allowance and the list has size at most
$(p+2)^{5a}<2^r$. Pick a missing vector. We can afford to look at all $2^r$
possibilities. To use the vector as the forbidden label of §16.2 just ask the
$r$ parity questions for the individual coordinates of that label. For a unique
marked output the label must occur in the list. Theorems 16 and 17 give P $=$
NP.

This proves the implication in
[problem 3 of the same §8](https://lance.fortnow.com/papers/files/six.pdf#page=8)
for any such allowance.
[Lean checks the list argument](lean/Knowing/NarrowList.lean),
[the padded function](lean/Knowing/PaddedBatch.lean) and
[the implication and its converse](lean/Knowing/SuperLog.lean). The order
matters. Fix the function **before** reading off the exponent $a$.

Likewise if SAT polynomial-time many-one reduces to **any** logarithmically
membership-comparable language, transform a batch question by question.
[Changing lengths by a polynomial](lean/Knowing/LogWidth.lean) changes the
needed logarithmic threshold by at most a constant factor. This applies in
particular to many-one complete languages for the second level of the polynomial
hierarchy and for PSPACE, as in problem 4. The disjunctive case of problem 6
follows from §15.8 and has a direct proof in §16.9. We make no claim of priority
for the individual implications.

### 16.5 What did we check?

The [Lean proofs](lean/README.md) check the last-difference column algorithm,
both image estimates, candidate pruning, the projected relation with its
separate extension witnesses, the first crossing, the halving construction and
the pivot table. They check exactly which inputs the selector can generate. They
also check the recursive search, including negative instances, for arbitrary
circuit descriptions with the stated evaluation and composition laws. In
particular, the answer supplied to each parity question is defined by
existential quantification over the projected relation. The comparator
hypothesis rules out just that joint answer.

For the logarithmic case we can go all the way to the language classes. The
statement in [ComparableClass](lean/Knowing/ComparableClass.lean) is

```
theorem comparable_iff : ComparableSAT <-> P = NP
```

These are the classes from Formal Conjectures used in §2. The
[comparator](lean/Knowing/Comparator.lean) receives a nonempty list of the
binary tapes in §2 and answers with one bit per tape. A malformed tape has
answer no. The threshold is $2^t\ge(n+2)^c$ for some positive integer $c$, where
$n$ is the longest tape. This gives exactly the same existence question as
$t\ge c\lambda(n)$. In one direction round up the logarithm. In the other double
the constant, since $\lambda(n)\le 2\log_2(n+2)$. The reductions in §2 let us
change between formulas and these tapes with only a constant factor in the
logarithm.

Here are three places where the clock could have gone wrong.

- **The questions.** [Queries](lean/Knowing/Queries.lean) first makes a language
  of raw strings with a total verifier, then applies the checked Cook–Levin
  reduction. [ParityCost](lean/Knowing/ParityCost.lean) bounds a single question
  over every possible mask **before** choosing the arity.
- **The guesses.** [ProjectCost](lean/Knowing/ProjectCost.lean) verifies one
  matrix of completions. It removes duplicate prefixes and sorts the rows by
  their binary encodings. The computation is polynomial for every guess,
  including incorrect counts. [LevelCost](lean/Knowing/LevelCost.lean) compares
  list sizes to an exponential cutoff by computing a logarithm.
- **The loop.** [MenuChain](lean/Knowing/MenuChain.lean) stores one new list of
  restrictions per round. [ChainCost](lean/Knowing/ChainCost.lean) evaluates the
  lists in succession on one assignment.
  [SearchCost](lean/Knowing/SearchCost.lean) proves a polynomial clock uniform
  over all histories. In particular we don't have to iterate a polynomial bound
  on the preceding circuit size.

[Five](lean/Knowing/Five.lean) proves the four equivalences to P $=$ NP in §16.3
on the same binary language. [FormulaSAT](lean/Knowing/FormulaSAT.lean) gives
them and the threshold equivalence of §15.8 directly for binary 3-CNF inputs,
and more generally for any many-one NP-complete binary language. The
[oracle programs](lean/Knowing/OracleClasses.lean) are defined here. The
parallel program prepares a list and receives its vector of replies. The
adaptive one prepares a logarithmic budget from the input, padding with unused
questions if needed. Its next question may use the input and the entire
transcript so far. Each program has a final computation on the input and
transcript. All of these procedures have total polynomial clocks, even on false
transcripts. The oracle is any language in NP.

[TruthTable](lean/Knowing/TruthTable.lean) and
[ApproxCost](lean/Knowing/ApproxCost.lean) cover the other two hypotheses,
including repeated questions and the size bound at **each** stage of
enumeration. Neither target language has to be decidable.

The estimate for $d>1$ and the linear programming implementation in §14 are
mathematical arguments here. The [separate program](experiments/README.md)
prints gates and clauses and tests the reductions using exhaustive enumeration
or a SAT solver to supply replies. We still lack a fast comparator for SAT.

### 16.6 Can we do the whole calculation with integers?

Yes. In fact we can bypass both the feasibility solver and the sign-rank bound.
We give the argument because it lets us check the **entire** threshold
implication on binary tapes.

Look at the parity questions of §16.2, with $c_i$ the column assigned to
position $i$ of the marked answer. For each $z\in\{0,1\}^r$, ask if there is a
completion in which the marked answer, with set of one positions $a$, has odd
parity against the mask $q_i=z\cdot c_i$. As before the mask arithmetic is
modulo two. If there is just one possible marked answer, the signs of all the
replies are

$$
       h_y(z)=(-1)^{z\cdot y}, \qquad y=\bigoplus_{i\in a} c_i.
$$

Here yes has sign minus. We want **one** $y$ for which the printed features
cannot have those signs, whatever the weights. Return that $y$ as the forbidden
label in §16.2. Even when several marked answers are possible we must finish in
polynomial time.

First compile a single mask, bounding the lengths of all the possible questions
before choosing $r$. Use the separate blocks of §14.1 to print a $d$-bit row for
a question, with a common hidden weight vector for all the blocks. The bit
indicating the active block handles its threshold. Because the bound applies to
every mask, it does not depend on $r$. Use

$$
          r=3(\lceil\log_2(d+2)\rceil+1),\qquad m=2^r.
$$

We can afford all $m=O((d+2)^3)$ rows. Reserve the first $d$ positions for the
rows of the identity matrix, ignoring their actual features. We'll make sure
that **none** of those auxiliary rows contributes to the contradiction.

### 16.7 Which rows can we afford to lose?

Write $u_i$ for a row, treated as a column vector. For the set $S$ of remaining
positions compute

$$
           G=\sum_{i\in S} u_i u_i^\top,\qquad D=\det G.
$$

Start with all positions. The identity rows ensure $D>0$. Let $D_i$ denote the
determinant after removing $i$. Delete any row for which $D_i>0$ and either

- it is an auxiliary row, or
- $2dD_i < (2d-1)D$.

Recompute and repeat until no deletion applies. Ties can be broken by position.

Each $D_i$ is nonnegative and at most $D$. Indeed, by the matrix determinant
lemma

$$
             D_i=D(1-\ell_i),\qquad \ell_i=u_i^\top G^{-1}u_i.
$$

The number $\ell_i$ is the leverage of row $i$. It is the corresponding diagonal
entry of the orthogonal projection

$$
       P=UG^{-1}U^\top,\qquad U\text{ has rows }u_i^\top,\ i\in S.
$$

The formula makes sense because $G=U^\top U$ stays invertible. At the end each
remaining auxiliary row has leverage exactly one. Each genuine row has leverage
one or, for $d>0$, at most $1/(2d)$.

**More than $d$ rows remain.** Let $b$ count the auxiliary rows left. The
positive integer $2^bD^{2d}$ at least halves with every deletion. This is
immediate for an auxiliary row. For the other kind, $D/D_i>1+1/(2d)$, so
$(D/D_i)^{2d}>2$. Initially, expansion by permutations gives
$D\le d!m^d\le 2^{(d+r)d}$. At most $d+2d^2(d+r)$ deletions can occur. We chose
$m$ so that

$$
                 2d+2d^2(d+r)<m.
$$

For instance, use $r\le3(d+3)$ and $m\ge 8(d+2)^3$. The argument also works for
no features, with the empty determinant equal to one.

### 16.8 One column whose signs are impossible

Restrict each $h_y$ to the remaining positions and put $v_y=U^\top h_y$. Choose
any $y$ with

$$
               \det(G+v_yv_y^\top)\ \le\ (d+1)D.
$$

By the same determinant lemma this says exactly that $\|P h_y\|^2\le d$. Such a
column always exists. The original Walsh matrix has orthogonal **rows**, each of
squared length $m$. Thus on the remaining positions $\sum_y h_y h_y^\top=m I$.
The average of $h_y^\top P h_y$ is the trace of $P$, namely $d$.

Let $p=P h_y$. If $\ell_i=1$ then $P e_i=e_i$, since the projection of this unit
vector still has norm one. Thus $p_i=h_y(i)$. On every other row,

$$
           |p_i|^2=|\langle P e_i,p\rangle|^2
                   \le \ell_i\|p\|^2\le 1/2.
$$

So $h_y-p$ vanishes at every auxiliary position. On a genuine row it is either
zero or has the prescribed sign. It cannot vanish everywhere, because
$\|h_y\|^2=|S|>d$. If some weights gave the required strict signs on every
genuine row, taking the inner product of their score vector $Uw$ with $h_y-p$
would give a positive number. But the residual is perpendicular to every column
of $U$. This rules out $y$. $\square$

For a small example, take eight copies of $(1,1)$. Eight positions already
suffice here. Replace the first two by $(1,0),(0,1)$. We may delete the first.
The second must stay to keep the matrix invertible. We get $D=6$. For the
alternating column, the augmented determinant is 12. Multiply the residual by
$D$ and restore the deleted position with coefficient zero to get

$$
                     (0,0,6,-6,6,-6,6,-6).
$$

This is a certificate we can check against the **original** table. Its
coefficients have the required signs wherever nonzero, and their weighted sum of
the original rows vanishes. In general $D(h_y-p)$ has integer entries by the
adjugate formula.

**Bit cost.** No inverse has to be computed. The two choices use only
determinants of integer matrices with entries of magnitude at most $m+m^2$. We
use
[Bird's recurrence in mathlib](https://github.com/leanprover-community/mathlib4/blob/v4.37.0/Mathlib/LinearAlgebra/Matrix/Determinant/Bird/Defs.lean).
Each update adds or subtracts at most $2d$ products of a current entry by an
**original** entry. The number of bits therefore increases by only
$O(\log((d+2)(m+2)))$ per update. There are fewer than $d$ updates for a
nonempty matrix, with polynomially many operations in each. The integer used to
count deletions need never be written.

[Lean checks the determinant machine](lean/Knowing/BirdCost.lean), the
[selection procedure](lean/Knowing/TableCost.lean) and
[the equivalence](lean/Knowing/ThresholdClass.lean) for the binary problem of
§2. The [independent program](experiments/walsh.py) also prints the integer
dependence. [Tests](experiments/check_walsh.py) verify it by sums and products
alone. In 128 simulated batches the forbidden label always differed from the
true one. The examples supply the feature rows. Finding them efficiently for SAT
is still the hypothesis.

### 16.9 Can we just guess when two answers agree?

A pair of books may look alike without our knowing the answer for either one.
Could we guess, with even a tiny advantage, whether their answers agree? Here is
a precise version for which success would give P $=$ NP.

Pick a batch size $m=2^{r(n)}$ polynomial in the length bound $n$. We can choose
any such size computable in polynomial time on unary $n$. Given $n$ and **any**
batch of $m$ questions of length at most $n$, print a table of integers $K_{ij}$
in polynomial time. For distinct positions $i,j$, positive means agreement,
negative means disagreement and zero skips the pair. Give each guess weight
$|K_{ij}|$. Require the total weight of the correct guesses to **exceed** that
of the errors. The table can depend on the entire batch. Repeated questions are
allowed. A single guess of weight one and no other guesses would do, if that one
guess were always right.

Let $s_i$ be the sign of the true reply at $i$. The condition is

$$
                   \sum_{i\ne j} K_{ij}s_i s_j>0 .
$$

Index the batch by $r$-bit words. Substitute each of the $m$ columns $h_y$ of
§16.6 in place of $s$. The average score is zero since for any two different
positions the signs agree on exactly half the columns. Return any label with
nonpositive score. This column **cannot** give the true replies. That is all
that §16.6 needed from the determinants. In the other direction, if P $=$ NP,
just answer two questions and compare their answers.
[Lean checks the averaging](lean/Knowing/PairScores.lean),
[the clock](lean/Knowing/PairCost.lean) and
[the use of a forbidden column](lean/Knowing/WalshComparable.lean).

**A test for the advantage.** Suppose we can compute an integer $K(x,y)$ in
polynomial time for two questions, and that through each length $n$ there are
real vectors $U_x$ and $w$ with

$$
 K(x,y)=U_x\cdot U_y,\quad
 \|U_x\|^2\le L,\quad \|w\|^2\le W,\quad s_x(w\cdot U_x)\ge1,
$$

where $L,W$ are polynomial bounds. There is no bound on the finite dimension and
no need to compute the vectors. Take $m>WL$ and $K_{ij}=K(x_i,x_j)$. Then

$$
 W\sum_{i,j} K_{ij}s_i s_j
    = W\left\|\sum_i s_i U_{x_i}\right\|^2
    \ge \left(w\cdot\sum_i s_i U_{x_i}\right)^2
    \ge m^2 > WmL.
$$

Since $W>0$, even after deleting the diagonal we win.
[Lean checks this implication](lean/Knowing/KernelClass.lean).

**An example with hidden information.** For each $x$ print in polynomial time a
set $Q_x$ of questions and a nonnegative integer $c_x$ in unary. Suppose the
answer is yes precisely when **more than** $c_x$ members of $Q_x$ belong to some
fixed sparse set $S$. We needn't know a single member of $S$. Print

$$
         K(x,y)=|Q_x\cap Q_y|+(2c_x+1)(2c_y+1).
$$

To see why it works, use one coordinate per possible question through the
maximum length we could print, plus a last coordinate. Take
$U_x=(\mathbf{1}_{Q_x},2c_x+1)$ and $w=(-2\mathbf{1}_S,1)$ on these coordinates.
Their dot product is $2(c_x-|S\cap Q_x|)+1$. It is negative on yes, positive on
no and never zero. The squared norms have polynomial bounds by the printing time
and sparsity respectively.

This gives [a direct machine proof](lean/Knowing/SparseVote.lean) for majority,
disjunction and every such choice of the threshold. Conversely a decider can use
$S$ consisting just of the empty string and print the singleton on yes, the
empty set on no. Thus each of these reductions for the counterexample language
is equivalent to P $=$ NP.

### 16.10 What if I prescribe the answer patterns?

There is nothing special about the Walsh columns for this step.

**Theorem 18.** Fix a rule $H_r(z,y)$ returning a bit in time polynomial in $r$,
where $z$ and $y$ are $r$-bit strings. Suppose at some width two columns differ.
The following service for SAT is equivalent to P $=$ NP.

- Choose a width $r(n)$ computable in polynomial time on unary $n$, with
  $2^{r(n)}$ polynomial in $n$.
- Given $n$ and any batch of questions of lengths at most $n$ indexed by
  $r(n)$-bit positions $z$, return a column label $y$ in polynomial time.
  Somewhere on the batch the true reply must differ from $H_{r(n)}(z,y)$.

We can choose the width, but the rule for reading the columns is fixed in
advance. The program doesn't have to find a position of disagreement.

**Proof.** In the easy direction use the fixed width with two different columns.
Answer just the question at a position where they differ and select a column
giving the opposite answer.

For the hard direction assign $r$-bit columns $c_i$ to the marked positions as
before. Replace the parity question at $z$ by

$$
      \exists a,w\quad C(a,w)=1 \quad\text{and}\quad
      H_r\left(z,\bigoplus_{i:a_i=1} c_i\right)=1 .
$$

If $a$ is unique, its label gives the entire reply sheet. The service therefore
rules out one label. Nothing about the columns, even distinctness, is used here.
Sections 16.1 and 16.2 give the list and Theorem 16 gives the search.

**Why does the size work?** In §16.2 each question used just one mask. Now its
length can grow with $r$. First bound the length for an arbitrary width $j$ by a
polynomial in the original input length $l$ and $j$. This includes all the
$c_i$'s, a single $z$ and the computation of **one** entry of $H_j$. Let $n(t)$
be a nondecreasing polynomial bound for $l\le t$ and $j\le t^2$. Since
$2^{r(n(t))}$ is polynomial in $t$, we have $r(n(t))\le t^2$ for all
sufficiently large $t$. Take $t=l$ plus a fixed constant. We can use $n(t)$ for
the cutoff and $r(n(t))$ for the actual width. This argument would fail if we
had to put a whole column into the question. $\square$

The [length calculation](lean/Knowing/PatternSize.lean),
[compiler](lean/Knowing/PatternQueries.lean) and
[theorem](lean/Knowing/PatternClass.lean) are checked on binary tapes.
[Outputs](lean/Knowing/Outputs.lean) allows different witnesses with the same
accepted output.

**Example.** Take $H_r(z,y)=[z=y]$. Use a power of two strictly greater than the
number of questions the service wants and leave at least one position unused by
it. The service need only rule out a vector with **at most one yes** on the
positions it reads. An all-no vector specifies an unused label. A single yes
specifies its own position.
[Lean checks the padding](lean/Knowing/SingleYes.lean).

In fact this example has a short direct proof. Keep a list of candidate prefixes
of satisfying assignments. On a large enough sublist ask whether each prefix has
an extension. If an all-no vector is ruled out, keep only the sublist. If the
vector with just one yes is ruled out, drop that position. Either way, by using
a **proper** sublist we shrink the list and preserve the existence of a
solution. Expand by one bit and repeat. At the last level check assignments
directly.

### 16.11 Can the program choose which parity to give us?

Yes. Suppose on any batch of a chosen polynomial size the program can select any
nonempty set of positions and correctly give the parity of their replies. If it
says odd, rule out the all-no vector. If even, rule out the vector with a single
yes at any selected position. This
[suffices by §16.10](lean/Knowing/ChosenParity.lean).

For example, let the program see $d+1$ questions and then print a table with one
row per question and $d$ bits per row. Suppose some XOR of columns gives all the
replies. Both the table and the unknown choice of columns may depend on the
whole batch. Here $d$ is any polynomial-time computable unary function of the
length bound. Over the binary field, a nonempty set of rows sums to zero. The
answers on that set have even parity. Thus even this one-column saving would
give P $=$ NP.

[LinearRows](lean/Knowing/LinearRows.lean) keeps track of the original indices
while eliminating. A surviving row contains its own original index and no other
surviving row contains that index. [LinearCost](lean/Knowing/LinearCost.lean)
bounds the tapes and [ParityClass](lean/Knowing/ParityClass.lean) checks the
conclusion.

What if each answer is the parity of the number of hits in a sparse set? The
matrix with columns for every distinct query can now have **more** columns than
rows. Sparsity bounds how many columns are used by the unknown XOR. It gives us
no bound small enough on the number of columns printed by this construction. The
argument does not settle that case.

### 16.12 What if we only break even?

Try the following game on $m$ questions. After reading them, choose $b$ or fewer
**different nonempty** sets of positions. For each set, guess whether its
answers contain an even number of yeses. Give the guesses arbitrary weights,
with at least one nonzero. Use the score

$$
              F(x)=\sum_{S\in\mathcal A} w_S (-1)^{\sum_{i\in S} x_i}.
$$

Here $x$ is a proposed sheet with yes encoded as one. A positive weight bets on
even and a negative weight bets on odd. Repeating a guess and then betting
against it doesn't count. Each position set has just one net weight. We win if
the score on the truth is **nonnegative**.

For instance, take $F(x)=(-1)^{x_1}-(-1)^{x_2+x_3}$. We break even on $101$. In
fact the score is zero on four of the eight sheets. Only two give a loss. Could
we always avoid even those two?

**Theorem 19.** P $=$ NP if and only if we have the following polynomial-time
test. Choose any $m(n),b(n)$ computable in polynomial time in unary. Given $n$,
a batch of $m(n)$ SAT questions of length at most $n$ and a proposed sheet, the
test accepts or rejects the sheet. It must meet two conditions.

1. It always accepts the true sheet.
2. For each batch there is a score as above with at most $b(n)$ terms for which
   **every accepted sheet** scores at least zero.

A program printing integer bets that always win suffices. We can just test the
score. The statement also allows unknown real weights and unknown position sets.
They can change with the batch. They must work simultaneously for all the sheets
accepted on that batch.

If P $=$ NP we can check one answer and bet on it. In the other direction we'll
exhibit a family of patterns that must contain a strict loss. We use the field
construction of
[Alon, Goldreich, Håstad and Peralta, §§3 and 5](https://www.math.tau.ac.il/~nogaa/PDFS/aghp4.pdf#page=10).
We include the details because we need a fast way to read an individual entry
even at a position given in binary.

**The patterns.** Take $k=1+\lceil\log_2((b+1)^2m+1)\rceil$. Work over the
binary field. A label consists of two $k$-bit strings $p,t$. The first specifies
a matrix $M_p$. Its rows are $e_1,e_2,\ldots,e_{k-1},p$ with indices starting at
zero. Use the bits

$$
            x_i(p,t)=(e_0 M_p^i)\cdot t,\qquad i=0,\ldots,m-1 .
$$

These are the first $m$ bits of a binary linear feedback shift register. Each
new bit is the parity of the positions specified by $p$ in the last $k$ bits.
For Theorem 18 we read a $2k$-bit position as the integer $i$. Compute $M_p^i$
by repeated squaring, using time polynomial in $k$. The test sees only the first
$m$ positions of the batch.

**Why some label loses.** Adjoin $\varnothing$ to the family $\mathcal A$. To
each set assign the polynomial $P_S(X)=\sum_{i\in S}X^i$. In the field of size
$2^k$ there is an element $a$ for which all the values $P_S(a)$ differ. Indeed a
nonzero difference has at most $m$ roots. Even counting ordered pairs we exclude
at most $(b+1)^2m<2^k$ elements.

Choose $p$ so that $a^k=\sum_{j<k}p_j a^j$. This is possible since the minimal
polynomial of $a$ over the binary field has degree at most $k$. Interpreting a
row $u$ as $\sum_{j<k}u_j a^j$, multiplication on the right by $M_p$ multiplies
its value by $a$. Thus the rows

$$
                     u_S=\sum_{i\in S} e_0 M_p^i
$$

represent $P_S(a)$. They are distinct, and only the empty set gives the zero
row. Now $F(x(p,t))$ as a function of $t$ is a sum of distinct Walsh characters
$(-1)^{u_S\cdot t}$ with no constant term. It has mean zero. Its mean product
with the character for $S$ is $w_S$. At least one such product has nonzero mean,
so the score isn't identically zero. It must be negative somewhere.

The machine needn't find $a$ or see any bet. It tests all $2^{2k}$ labels until
a sheet fails. That label can't give the truth. Theorem 18 applies. $\square$

Lean checks the
[representation of a field element](lean/Knowing/ShiftRows.lean),
[simultaneous separation](lean/Knowing/PowerSeparation.lean),
[negative score](lean/Knowing/ParityScores.lean),
[binary powering clock](lean/Knowing/PowerCost.lean) and
[test of the proposed sheets](lean/Knowing/LossTest.lean). The
[independent tests](experiments/check_feedback.py) include 8,370 instances of
tied scores. A rejected sheet always differed from each tie.

### 16.13 What would every quick test have to let through?

Imagine a test that always accepts the truth and tries to reject as many wrong
sheets as it can. Say a multiset of sheets has **bias at most** $\epsilon$ if
for every nonempty set of positions the fractions with even and odd parity on
those positions differ by at most $\epsilon$. Use the same multiset for **all**
the parity checks.

**Theorem 20.** P $\ne$ NP if and only if the following holds for SAT.

- Fix any polynomial-time unary functions $m(n)$ and $b(n)\ge1$.
- One polynomial-time program on unary $n$ prints a nonempty multiset of
  $m(n)$-bit sheets of bias at most $1/b(n)$. Choose the program **before**
  choosing the test.
- For every polynomial-time test accepting the truth on every batch, at
  arbitrarily large cutoffs $n$ there is a batch of $m(n)$ questions of length
  at most $n$ on which the test accepts **every** sheet in the multiset.

For example, for $b(n)=100$, the multiset must give each nonempty parity between
$49.5\%$ and $50.5\%$ odd. The whole multiset must get through on one and the
same batch.

**Proof.** Suppose P $\ne$ NP. Let $q=2^k$ be the smallest power of two at least
$(b+1)m+2$. Each test must sometimes accept every one of the recurrence patterns
of width $k$, at arbitrarily large cutoffs. Otherwise, for some $N$ we can
always find a rejected pattern at cutoffs at least $N$. On receiving length
bound $n$ simply use the procedure for $n+N$, choosing the new batch size from
that cutoff. As before, this would give P $=$ NP.

Use one copy for every pair $(a,t)$ of a field element and a $k$-bit string. For
each $a$ fix one admissible $p$ from §16.12 and take $x(p,t)$. This gives
$2^{2k}$ sheets counted with multiplicity. On a nonempty set $S$ and at a fixed
$a$, the parity is exactly balanced over $t$ unless $u_S=0$. This can happen
only at a root of $P_S$, at most $m$ choices of $a$. Thus the bias is at most
$m/2^k\le1/b$. Every sheet is among the patterns already shown to get through.

**How to print the multiset.** We don't get a table of field operations. Write
$R_i=e_0M_c^i$. Try all $k$-bit words $c$ until $R_0,\ldots,R_{q-2}$ run through
all the nonzero words and $R_{q-1}=e_0$. Such a word exists. Take a generator
$g$ of the multiplicative group of the field of size $q$ and any feedback for it
from §16.12. The row values $1,g,\ldots,g^{q-2}$ exhaust the nonzero elements.
Including zero shows that evaluation at $g$ is a bijection on the words, so the
cycle closes.

Why can we take the **first** word that passes? In the ring modulo
$D=X^k-\sum_{i<k}c_iX^i$ the row $R_j$ represents $X^j$. Thus $X^{q-1}=1$ in
this ring and $D$ divides $X^q-X$. The latter splits over our field, so take a
root $g$ of $D$ there. This $g$ is nonzero. Every nonzero word occurs in the
cycle, so its value is a power of $g$, hence nonzero. Evaluation is linear with
zero kernel and therefore bijective. We never have to compute this root.

Enumerate zero and then $g^d$ for $0\le d<q-1$. For $a=g^d$, its first $k+1$
powers starting at one are represented by $R_{dj}$ for $0\le j\le k$. For $a=0$
use $e_0$ followed by zeros. Try all $p$ until the corresponding sum of the
first $k$ rows equals the last. This is precisely the required feedback. Print
the sheets for every $t$. There are $q^2<4((b+1)m+2)^2$ sheets and the work is
polynomial in $q$ and $m$.

Conversely if P $=$ NP we can take $m=1$, $b=2$ and test the answer exactly.
Every nonempty multiset of accepted sheets then has bias one. $\square$

Lean checks [the cycle test](lean/Knowing/FullCycle.lean),
[the bias bound](lean/Knowing/PrintFeedback.lean),
[the clock for printing the multiset](lean/Knowing/PrintFeedbackCost.lean) and
[the quantifier order](lean/Knowing/AcceptedSheets.lean).
[The tests](experiments/check_feedback.py) try all 2,085 combinations of legal
cycles and feedback choices for widths one through four. They check every
nonempty parity on six positions for each choice. The multiset can include the
correct sheet. We still have no procedure for finding the batch on which the
test accepts everything on the list.

## 17. If every answer is no, what can we prove about the answers?

Suppose you have a stack of unsatisfiable formulas. Of course we aren't told
that they're unsatisfiable. Hand me one of them, say $F_i$, and justify this one
implication.

$$
              F_i\in\mathrm{SAT}
           \quad\Longrightarrow\quad
              \exists j\ne i,\ F_j\in\mathrm{SAT}.
$$

The witnesses for the two formulas can be completely different. For instance we
could translate solutions of one to solutions of the other by changing some
signs. We could also prove $F_i$ impossible. You choose the position and the
method.

The only answer sheet our implication rules out is the one with a single yes at
$i$. **On a stack of unsatisfiable formulas every choice of $i$ is correct.**
What matters is the justification.

### 17.1 Finding one implication and checking one implication

Pick a positive batch size $m(n)$ computable in polynomial time on unary $n$.
Use arbitrary ordered batches of formulas of length at most $n$. Repetitions are
allowed. A deterministic polynomial-time procedure either names a position or
reports failure. Require the implication at every position it names to be true,
on **all** batches. Require a position to be named whenever all the formulas are
unsatisfiable.

**Theorem 21.**

- Such a procedure exists if and only if P $=$ NP.
- Give the procedure an additional string. Require soundness on every string. On
  each all-no batch require success for **some** string of polynomial length.
  Such a verifier exists if and only if NP $=$ coNP.

The bounds and the procedure must be uniform. The second statement is about the
existence of a verifier, with no fixed list of permissible proof rules.

**Proof.** In the easy directions use a single question. The implication then
asserts unsatisfiability. Decide it, or check its proof, respectively.

Conversely, start at the empty prefix of a putative satisfying assignment. At
each successive bit append both possibilities to every remaining prefix. As long
as we have at least $m(n)$ prefixes, select that many and ask the service about
the original formula with each prefix pinned in turn. Here $n$ is a single
polynomial bound on the length of any such pinned formula. The bound is
independent of the number of prefixes.

If the service succeeds, **delete the prefix it names**. If that prefix had an
extension, another one in the batch did too. Any extension outside the batch is
untouched. Thus, whatever the replies, each successful step preserves the
existence of a solution in both directions.

If the service fails, reject the claim that the input was unsatisfiable. At the
last level check every survivor directly. Accept the claim just when all these
checks fail. When the input really was unsatisfiable, all the queries were
negative. The procedure must succeed throughout, or in the second case there is
a sequence of strings making it do so. When the input was satisfiable, no
sequence can verify the claim.

There are at most twice the batch size in play at a level, apart from the
initial empty prefix. We delete one each time. Thus both the running time and
the total length of all the strings needed in the second case are polynomial.
This decides UNSAT or puts it in NP, respectively. $\square$

[Lean proves both equivalences](lean/Knowing/Implications.lean) on the
counterexample language of §2. In the terminology of that section, the promise
is that **every** book forces its Q to favor A.

### 17.2 A short run

Use two questions at a time. Take variables $u,a,b,c$ in that order, with the
four clauses

$$
           (a\lor b),\quad(a\lor\neg b),\quad
           (\neg a\lor c),\quad(\neg a\lor\neg c).
$$

Variable $u$ is unused. The two branches at the first split have equally many
solutions, whatever that number might be.

![Four successive pairs of prefixes. Maps from the upper branch to the lower justify three deletions. A refutation justifies the second.](figures/implications.svg)

1. Flip $u,b,c$. This maps any solution starting with $0$ to one starting with
   $1$. The flips of $b,c$ interchange clauses in pairs.
2. At $10$, $a$ is false. The first two clauses force $b$ and $\neg b$. Delete
   $10$.
3. Flipping $b,c$ maps any solution at $110$ to one at $111$.
4. Flip $c$ alone to go from $1110$ to $1111$. Now check $1111$ directly. The
   last clause fails.

The [checker](experiments/implications.py) accepts signed substitutions and
resolution refutations. It makes no SAT calls. In this run just the second step
uses a resolution proof. The [tests](experiments/check_implications.py) tried 32
alterations to the run and rejected them all. Over the 276 Boolean functions of
one to three variables, a separate enumeration checked 280,011 complete paths
using every semantically permissible choice of deletion. A failed search for a
justification doesn't count as a proof.

### 17.3 Can a short proof rule out a whole sheet?

Let a polynomial-time verifier receive $n$ in unary, the batch, a proposed sheet
$x$ and a string $w$. It may object to $x$ on the strength of $w$. **It may
never object to the truth.** This includes batches with any mixture of answers
and objections of any length. We ask how far the verifier can get with strings
of length at most $p(n)$, for any fixed polynomial $p$.

Consider two kinds of tests.

| What the test may use               | Separation in the next theorem |
| ----------------------------------- | ------------------------------ |
| Only the empty string               | P $\ne$ NP                     |
| Any string of length at most $p(n)$ | NP $\ne$ coNP                  |

**Theorem 22 (simultaneous failure).** For each row of the table the indicated
separation is equivalent to **each** of the following statements.

1. Take any batch size $m(n)=O(\log(n+2))$ computable in polynomial time on
   unary $n$. For every sound test as above, at arbitrarily large cutoffs $n$
   there is a batch of $m(n)$ **unsatisfiable** questions on which the test
   cannot object to **any** of the $2^{m(n)}$ sheets.
2. Take any $m(n),b(n)$ as in Theorem 20, even with polynomially many positions.
   We can choose the multisets of Theorem 20 before choosing the test. At
   arbitrarily large cutoffs there must be one batch of **unsatisfiable**
   questions on which **all** the sheets in the multiset survive **all**
   permitted objections.

In the second row even a different proof for each proposed sheet is allowed. In
the first statement, if $m(n)=10\lambda(n)$, for example, there are at least
$(n+2)^{10}-1$ false sheets. On that batch none can be ruled out. The theorem
applies to a test combining any fixed finite number of sound tests.

**Proof.** First strengthen Theorem 18. Let the service be allowed to fail and
require it to succeed only on all-no batches, with the assistance permitted by
its row in the table. Every successful invocation must still name a genuinely
impossible column. This suffices for the corresponding class **equality**.

Run the search of §§15–16 to verify a claim of unsatisfiability. Reject the
claim immediately on a failed invocation. If every invocation succeeds, the
unique-output argument of §16.2 applies word for word. At the true count of a
level there is one marked output. It survives all the deletions. If we have to
use the restrictions of §15.5, they preserve existence in both directions. Thus
a satisfiable input can never pass the verifier.

Now take an unsatisfiable input. A restriction cannot introduce a satisfying
assignment. Every question made while pruning a list asks for **at least one**
satisfying assignment of the current circuit, even when the guessed count is
wrong. We handle a count of zero directly, supplying the empty list of rows as a
candidate. Therefore all the batches on this run consist entirely of negative
questions. At every step we can get a successful reply. In the second row choose
the next proof after seeing the preceding replies. The resulting sequence can be
written down and checked from the beginning.

The length accounting of §§15.6 and 16.10 is important here. A proof is read by
the verifier. **No proof string enters the next SAT query.** The number of
replies, the question lengths and the size of every continuing state are bounded
by fixed polynomials regardless of the replies. So a polynomial length allowance
per reply gives a polynomial total.

Apply this strengthened result to the recurrences of §16.12 with any positive
width $k$ with $2^k$ polynomial and $m\le 2^{2k}$. If at all sufficiently large
cutoffs every all-no batch admits an objection to at least one recurrence sheet,
we have our service. Given the additional string, try it on every column and use
the first rejection. If none fails, report failure. For a cutoff below the
guarantee use the shift $n\mapsto n+N$ of §16.13. Only the first $m$ positions
of the larger indexed batch need be tested. If the sheet on these positions is
false, the entire column is false.

For statement 1, use $k=\max(1,m)$ since the first $k$ bits of a recurrence are
arbitrary. For statement 2 use the same width and the same multiset as in
Theorem 20. We have proved the two statements under the respective separations.
Conversely, either class equality supplies a test on just one question. Object
to a proposed yes on the strength of a decision or a proof of unsatisfiability.
A one-bit multiset of bias at most $1/2$ must include a yes. This contradicts
either statement. $\square$

[NegativeBatches](lean/Knowing/NegativeBatches.lean) and
[AllSheets](lean/Knowing/AllSheets.lean) check the four equivalences.
[RefutePattern](lean/Knowing/RefutePattern.lean) checks the stronger service
used in the proof. [CertificateLoop](lean/Knowing/CertificateLoop.lean) bounds
and replays adaptively chosen proofs. The two proof requirements are different
even though the questions and lists can be identical. We have no unconditional
proof of either lower bound.

## 18. Could the batch be any larger?

The logarithm in Theorem 17 comes from the cost of listing all the answer
sheets. Perhaps a cleverer way of using the service would work with much larger
batches. Here is a limit on that idea.

Give the Observer and the people checking his work access to the same extra book
$A$. It has one bit at each finite binary address. Charge for writing an address
and allow a one-step lookup. Such a book is called an **oracle**. In circuit
satisfiability we now allow oracle gates whose input wires spell out the
address. Count the wires explicitly. We still see the entire circuit.

**Theorem 23 (a limit with a shared oracle).** Let $t(n)$ be positive,
nondecreasing, computable in polynomial time on unary $n$, and let $t(n)/\log n$
tend to infinity. There is an oracle $A$ with the following properties.

1. On any batch of at least $t(n)$ oracle circuit satisfiability questions of
   lengths at most $n$, a deterministic polynomial-time program with $A$ can
   guarantee at least one mistake. It can do the same for a complete problem for
   polynomial space with $A$.
2. $\mathrm{UP}^A=\mathrm{NP}^A=\mathrm{coNP}^A=\mathrm{PSPACE}^A$. Here UP
   allows at most one accepting computation per input.
3. There is a language $L$ in these classes with the following difficulty. Write
   $N=2^n$, $K=2^{t(n)}$, $a=2^{\lfloor n/2\rfloor}$. At every sufficiently
   large $n$, a predictor described by fewer than $a$ bits and using at most $s$
   oracle queries per input has fraction correct on the $N$ inputs less than

$$
                  \frac12+2\sqrt{\frac{s}{K-1}+\frac{a}{N}}.
$$

Use a fixed interpreter for descriptions. They can include arbitrary advice for
this length. The query bound must hold on every branch. In particular
$\mathrm{NP}^A\not\subseteq\mathrm P^A/\mathrm{poly}$. Even the average
advantage of any polynomial-time predictor with polynomial advice is smaller
than every inverse polynomial eventually. For a randomized predictor fix one
random tape for the whole length and average over tapes. The polynomial length
tape can be included in the description.

[Buhrman, Fortnow and Torenvliet, Theorem 7.3](https://lance.fortnow.com/papers/files/six.pdf#page=8)
give a separation for superlogarithmic arity.
[Beigi, Etesami and Gohari, Theorem 12](https://arxiv.org/pdf/1408.0499#page=14)
count the transcripts of a comparator for a hidden language.
[Ben Daniel, Theorem 11.4](https://arxiv.org/pdf/2609.34952#page=31) constructs
a comparator for a complete language, with a randomized time lower bound on a
unary language. A unary language takes one bit of advice per length. We want
hardness **after** advice even when every yes and no answer has a unique short
proof. The issue in combining the arguments is that looking up one answer can
tell us something about many earlier entries.

### 18.1 What goes in the extra book?

Fix a universal polynomial-space question $U^A$. Give a deterministic machine,
its input and a unary space allowance. Count the oracle tape against the
allowance and reject if it is exceeded. Detect an infinite run by counting up to
the number of configurations. A configuration has a description of polynomial
length, so the counter fits in polynomial space. Every polynomial-space machine
gives a reduction by supplying its allowance. For both this question and oracle
circuit satisfiability, a string of length at most $m$ asks about addresses of
length at most $m$.

Use separate tags for the following entries of level $m$. Give each address a
self-delimiting encoding including $m$ in unary and make its length strictly
greater than $m$. The addresses have polynomial length. Unused addresses have
value zero.

- For each $m$-bit $x$ choose the bit $L(x)$ and a secret $t(m)$-bit location
  $y_x$. On a query $(x,y,b)$ return one just when $y=y_x$ and $b=L(x)$.
- Give each $m$-bit input $x$ to $U^A$ its own secret location. Use the same
  rule, this time with bit $U^A(x)$.
- For each of the two problems, store one answer sheet per ordered tuple of
  $t(m)$ questions of lengths at most $m$. Choose any sheet except the true one.
  One address reads one specified bit of this entry.

These prescriptions make sense in order of increasing level. The truths needed
at level $m$ are determined at lower levels. All choices are independent uniform
indices. For a sheet use an index into the ordered list of permitted sheets.
Thus it is the **index** that is independent of earlier levels. The answer read
needn't be.

Read the sheet for the first $t(m)$ questions and fill out any remaining
positions arbitrarily. This proves part 1. Guessing the location of the bit one
proves membership in either $L$ or $U^A$ with a unique successful guess on yes
inputs. Use bit zero for their complements. Completeness of $U^A$ gives part 2,
since we can simulate nondeterminism by enumerating branches in polynomial
space.

### 18.2 Count the choices left after a transcript

Work with a finite number of levels, enough to contain all queries under
consideration. Fix all the bits of $L$ except the $N$ bits at length $n$. Fix
also all choices below level $n$. There are $2^N$ equally possible truth tables
$h$ remaining, each with the same number of sets of indices.

At a location entry the **whole value** is the pair consisting of secret
location and true bit. At a sheet entry it is the entire sheet. Knowing $h$, the
indices at lower levels and the whole value of an entry determines its index.
This holds even for a sheet from which one possibility has been omitted.

Consequently if whole values have been specified for a set of entries, the
number of compatible choices at a fixed $h$ is at most

$$
          \prod_{i\text{ still unspecified}} d_i,
$$

where $d_i$ is the number of choices of index at entry $i$. Supply the remaining
indices and reconstruct all specified ones in level order. A machine may have
read them in the opposite order.

Let $D=K-1$. All remaining $d_i$ are at least $D$. At one query charge the
product above separately to each branch, ignoring any constraints from failed
location guesses.

| Query to an unspecified entry   | Factor in the sum over branches |
| ------------------------------- | ------------------------------- |
| Read a whole sheet              | $(d_i+1)/d_i$                   |
| Try one location and one answer | $1+1/d_i$                       |

For the first line we give away all the bits even if only one was asked for.
There are $d_i+1$ possible sheets across worlds. Each fixes the entry and
removes its factor $d_i$. In the second line, a hit fixes the entry. A miss
keeps the entire original product as an upper bound. At an already specified
entry only one branch can be taken. Thus a query increases the sum by at most
$1+1/D$. This reasoning allows repeated misses and arbitrary adaptation.

At a leaf suppose at most $B$ different $h$ would count as success. Sum the
products down the tree and divide by the initial number of worlds. With $Q$
queries the fraction of successes is at most

$$
              \frac{B}{2^N}(1+1/D)^Q
                      \le \frac{B}{2^N}e^{Q/D}.
$$

[Layers](lean/Knowing/Layers.lean) checks reconstruction across dependent
levels. [ProbeTree](lean/Knowing/ProbeTree.lean) checks the factors and
induction. In a [two-bit example](experiments/check_layers.py) with 144 worlds
the best strategy gets the entire truth right in 36 worlds before a query and in
48 after one. This attains the factor $4/3$.

### 18.3 Defeat the advice all at once

Run a fixed predictor on **every** $n$-bit input, for at most $Q=Ns$ queries.
Now a leaf proposes one whole table $g$. The number $B$ of truth tables agreeing
with it at a fraction at least $1/2+\epsilon$ satisfies

$$
                    B\le 2^N e^{-\epsilon^2 N/2}.
$$

Here is a direct count for $0\le\epsilon\le1$. At each place give agreement a
factor $1+\epsilon/2$ and disagreement $1-\epsilon/2$. The products sum to $2^N$
over all tables. For $x\ge-1/2$ we have $1+x\ge\exp(x-2x^2)$, by multiplying
$\exp(-x+2x^2)\ge1-x+2x^2$ by $1+x$. On each of the $B$ tables the sum of the
signed $x$'s is at least $\epsilon^2 N$. Thus its product is at least
$\exp(\epsilon^2 N/2)$. This proves the bound.

Use $\epsilon=2\sqrt{s/D+a/N}$. If the target fraction exceeds one we are
already done. Otherwise the fraction of worlds in which this predictor reaches
the target is at most

$$
                    e^{Ns/D-\epsilon^2N/2}\le e^{-2a}.
$$

The bound holds for every fixing made at the start of §18.2. Sum over fewer than
$2^a$ descriptions. Each gets its own worst-case query count $s$. This leaves at
most $e^{-a}$ of the worlds at this length. We can include all finite decision
trees specified by descriptions of that length, regardless of computation time
between queries. For a program with a clock the tree is finite. The estimates
concern the number of descriptions and the number of oracle queries.

Finally sum these bounds over $n\ge6$. Since $a\ge n$, the sum is less than one.
For any finite collection of lengths take a finite book deep enough for every
tree in that collection. The count supplies a successful choice avoiding all the
bad events. The choices for the infinite book form a product of finite discrete
spaces. Each event depends on only finitely many choices, including all lower
levels of entries read. Compactness therefore gives **one book for all the
lengths**. $\square$

[Tilt](lean/Knowing/Tilt.lean) checks the count of nearby tables.
[Advice](lean/Knowing/Advice.lean), [OneLength](lean/Knowing/OneLength.lean) and
[AllLengths](lean/Knowing/AllLengths.lean) check the query and advice bounds and
the simultaneous choice under the stated finite decompositions. The construction
of the oracle addresses and the complexity class interpretation are given here
in ordinary mathematics.

We can recover $L(x)$ by trying all $K$ locations. Conversely, a fixed positive
advantage requires $\Omega(K)$ queries even with polynomial advice. So at
superlogarithmic arity a proof giving polynomial time by treating the extra book
as a black box cannot work. At logarithmic arity §§15–16 still work with oracle
gates. The new circuits just copy the gates and wire up their inputs. To go
further on ordinary SAT we can try to use what we know about the individual
Boolean operations inside the verifier.

### 18.4 How much better than a random guess?

A random sheet of length $s$ is accidentally correct with probability $2^{-s}$.
Suppose a randomized comparator promises to be accidentally correct with
probability at most

$$
               (1-2^{-a})2^{-s}
$$

on each batch. Call $2^{-a}$ the relative saving. At $a=0$ we have the
deterministic guarantee, since every random tape has positive probability.

Here are two tests with shared oracles. The first gives a precise exchange rate
between batch size and relative saving. The second concerns advice. The oracles
are different.

**Theorem 24.** For $t$ as in Theorem 23 there is an oracle $A$ and an
$\mathrm{NP}^A$-complete language $D^A$ for which the following conditions are
equivalent, for every pair of functions $s(n)\ge1$, $a(n)\ge0$ computable in
polynomial time with input and output in unary.

1. A polynomial-time randomized program with $A$ achieves relative saving
   $2^{-a(n)}$ on batches of $s(n)$ questions of length at most $n$, with $n$
   supplied in unary.
2. $t(n)\le s(n)+a(n)+O(\log(n+2))$.

Here we may take $D^A$ to consist of oracle circuit SAT and a second, tagged
kind of question in $\mathrm{UP}^A$. Replacing oracle circuit SAT by the space
problem $U^A$ gives the same equivalence. The oracle can also satisfy
$\mathrm{coUP}^A\not\subseteq\mathrm{IP}^A$, where IP allows an interactive
proof with a polynomial-time randomized verifier.

**Construction.** Include a fixed, ordinary PSPACE-complete set as one part of
the oracle. On another part, some lengths $n$ are active. Give the active flag a
public address and allow one hidden mark among the nonzero $t(n)$-bit strings at
such a length. Use code zero for no mark. Include $n$ in unary at every address.
Keep successive active lengths $u<v$ so far apart that $v>2^{t(u)}$. Inactive
lengths have no mark.

One tag of $D^A$ gives the ordinary oracle problem and the other asks for a
designated bit of the code at the **total** input length, returning zero for an
invalid index. Use the remaining bits after the tag for the index. At all
sufficiently large lengths these indices suffice. The yes witness is the unique
mark. In a batch the ordinary problems use only levels through $n$.

Find the active lengths through $n$ from their flags. Read all but the last code
by trying every possible location. Each of those searches takes at most $n$
probes by the spacing. Treat the last code as the only unknown. Thus
$K=2^{t(n)}$ possibilities suffice, sending unused codes to the no-mark case. A
polynomial-space calculation can compute the true sheet $f(x)$ under any
proposed code $x$. It simulates the fixed PSPACE part in polynomial space,
reusing space across lookups. One can also count any fiber of $f$, find its
elements by index and select sheets by rank among those satisfying a given count
bound. All counters have polynomial length. The fixed complete set allows these
calculations by polynomial-time reductions, one output bit at a time. This step
uses only the known data and the hypothetical code.

Put $M=2^s$. If $M>K$, find a missing sheet. Otherwise put $H=2K/M$. Fewer than
$M/2$ sheets have more than $H$ preimages. Choose exactly $M/2$ sheets with at
most $H$ preimages, excluding $f(0)$. Call these light. A proposed light sheet
can be tested by probing its nonzero codes. On a hit replace it with $f(0)$,
which is then certainly wrong.

Set $q=\min(H,\lceil 2H/2^a\rceil)$. Under condition 2 this is polynomial. If
$q=H$ test one light sheet completely. Otherwise put $p=q/(2H)$. With
probability $p$ propose a uniform light sheet, and otherwise a uniform sheet
from all $M$. For a proposed light sheet test $q$ positions, starting at a
uniform offset in its fiber padded to $H$ positions and reading cyclically. The
choices use dyadic probabilities. A particular true light sheet survives with
probability

$$
        \frac{1+p}{M}(1-q/H)\ \le\ \frac{1-p}{M}.
$$

For every other true sheet the proposal probability is already $(1-p)/M$. Since
$p\ge2^{-a}$ this establishes the required saving.

**Necessity.** At a fresh active length $n$ ask for the first $s$ bits of the
code, with $s\le t(n)$. Every answer has $K/M$ preimages. On any fixed tape of
random bits consider the no-mark run of a comparator using at most $q$ oracle
queries. At most $q$ possible codes can make the run different, since a first
difference requires probing the actual mark. Thus averaging over uniform codes
and then over tapes gives error at least $(K/M-q)/K$. The specified saving
requires

$$
                         q\ge 2^{t(n)-s(n)-a(n)}.
$$

If condition 2 fails, defeat any proposed program at a fresh length where its
polynomial clock violates this inequality. Fix a code witnessing failure.
Enumerate all such triples of functions and clocked programs. At each step keep
all lengths the program could query fixed, taking future active lengths above
that range and respecting the spacing. Existence of the oracle suffices, so the
enumeration need not be effective.

Interleave the following steps for interactive verifiers, as in
[Fortnow and Sipser](https://lance.fortnow.com/papers/files/conpipl.pdf). Take
the unary question whether there is no mark. If no prover succeeds with
probability at least $2/3$ on the empty choice, keep that choice. Otherwise fix
a successful strategy, including its replies to all possible histories. Against
the same strategy each verifier tape changes on at most $q$ nonzero codes.
Soundness at most $1/3$ on all those codes would force $3q\ge K-1$ by summing
the acceptance losses. Choose $n$ large enough to violate this, then take a code
on which soundness fails. The complement has a unique proof whenever true.
$\square$

[OneMark](lean/Knowing/OneMark.lean) checks the finite query argument for both
lower bounds and the deterministic strategy of testing a small fiber. The
randomized strategy is given above.

### 18.5 Can a very small saving still give short proofs with advice?

[Ben Daniel, §§1 and 12–13](https://arxiv.org/pdf/2609.34952#page=6)
distinguishes an inverse-polynomial relative saving from one as small as
$2^{-O(\lambda(n)^d)}$. For the first, at polynomially bounded arity, the paper
derives $\mathrm{NP}\subseteq\mathrm{coNP}/\mathrm{poly}$ from the hypothesis on
SAT. It leaves the corresponding question open for the smaller saving when
$d>1$. We can exclude an argument that would establish this implication in every
oracle world.

**Theorem 25.** For every $t$ as in Theorem 23 there is an oracle $A$ for which
a polynomial-time randomized predictor with $A$ answers every length-$n$ oracle
circuit SAT question correctly with probability at least $1/2+2^{-t(n)-1}$, yet

$$
                \mathrm{UP}^A\not\subseteq\mathrm{coNP}^A/\mathrm{poly}.
$$

Flip that prediction on the first formula and fill every other position with
independent fair bits. The error of this comparator on **any** nonempty batch of
size $s$ is at most $(1-2^{-t(n)})2^{-s}$ for maximum length $n$. Taking
$t(n)=\lambda(n)^d$, $d>1$, gives the advertised limitation even for a predictor
of a single bit.

**The two kinds of address.** Each $n$-bit string $x$ has a block of
$K=2^{t(n)}$ addresses. It can have one mark or none. The language $L$ of marked
blocks belongs to $\mathrm{UP}^A$. The other addresses give every $m$-bit oracle
SAT instance its own table of $J_m=2^{4t(m)}$ bits. Include $m$ in unary, and
likewise $n$ for the base blocks. As before, addresses at a level are strictly
longer than that level and of polynomial length. Each SAT truth at level $m$
depends only on strictly earlier levels. Malformed questions have truth zero.

We require the fraction of entries of each table equal to its true answer to be
at least $1/2+2^{-t(m)-1}$. This gives the predictor by sampling a uniform
position. We must arrange the entries so that even a nondeterministic machine
with advice cannot decide **emptiness** of a base block.

### 18.6 Many empty blocks

First hold all auxiliary data fixed. Consider $N$ independent base blocks. In
each, draw a fair bit and a uniform address from the $K$ positions. If the bit
is one place a mark there. If it is zero the address is unused. A world is the
list of these $N$ pairs.

For each block $i$ suppose a proposed test for emptiness can justify any yes
answer by specifying at most $q$ probes and their outcomes, anywhere among the
blocks. Every world with the same outcomes must give the same yes answer. This
includes the accepting paths of any nondeterministic $q$-step algorithm. Allow
different tests at different blocks and arbitrarily many possible
justifications.

**Lemma 26.** For $k,q\ge1$ take $b\ge 2k^2q$, $N=k^2b$ and $K\ge2kq$. The
probability of getting all $N$ answers right is at most $4/2^k$.

**Proof.** Arrange the blocks on the integer grid $0\le i<k$, $0\le j<kb$. Use
the $b^2$ lines $j=ui+v$ with $0\le u,v<b$. Each contains $k$ points and a pair
of distinct points is on at most one line.

In a successful world choose one justification for each empty block. Each
positive probe in it designates a different, marked block. Call a line bad if
such a pair is on the line. At most $Nq\le b^2/2$ lines are bad. On any other
line the proofs for its empty blocks remain valid when **any subset** of its
marks is erased. The required positive probes are outside the line, and erasure
preserves negative probes.

Fix a line and the world outside it. Count successful worlds for which the line
is good. More generally, suppose marks and dummy addresses have been fixed
outside a remaining set of $r\le k$ positions of the line. The required survival
property for the remaining empty blocks still holds. There are at most $2K^r$
such completions. Here is the induction.

Run all $r$ tests in the hypothetical world with these $r$ blocks empty. Their
answers describe one pattern of empty and marked blocks. At most $K^r$
completions have that pattern, allowing all addresses including dummies. For
every other completion some **marked** block must have answered yes in the
hypothetical world, since all truly empty blocks still answer yes. Fix a
justification of every hypothetical yes. At least one of its probes for the
wrongly accepted block must differ in the real world. It identifies the actual
address of a mark in the remaining set.

Across all the hypothetical tests at most $rq$ pairs of block and address can be
identified this way. Fix each such mark in turn and apply induction to the
remaining $r-1$ blocks. Counting completions more than once is harmless. The
total for $r>0$ is at most

$$
                       K^r+rq\cdot 2K^{r-1}\le 2K^r.
$$

For $r=0$ there is at most one completion. At $r=k$ divide by $(2K)^k$. Thus for
each fixed line at most $2/2^k$ of worlds succeed and have this line good. At
least half the lines are good at each success. Double counting gives $4/2^k$.
$\square$

The proof works after fixing any particular advice and auxiliary table. But an
actual table must slightly favor the right answer. We next show how to arrange
that without giving away too much.

### 18.7 Filling the auxiliary tables

At one stage fix a nondeterministic verifier with a polynomial clock $q=q(n)$
and $h=h(n)$ advice bits, meant to accept exactly the empty blocks. We can pad
advice with its length encoded, and take $q\ge n+1$. Choose a fresh large $n$
above all levels fixed so far. Fill intervening levels in order with empty base
blocks and perfectly correct tables. Take

$$
          k=h+5,\qquad b=2k^2q,\qquad N=k^2b,\qquad K=2^{t(n)} .
$$

There is room for $N$ distinct $n$-bit inputs and $K\ge2kq$ for large $n$. Make
these the live blocks of Lemma 26. All other new base blocks through level $q$
are empty. Let $X$ be the positions of all auxiliary tables from level $n$
through $q$ inclusive and put $M=|X|$. Thus

$$
             2^{4t(n)}\le M\le 2^{q+1+4t(q)}.
$$

The lower bound exceeds every polynomial in $n$. The logarithm of the upper
bound is polynomial in $n$.

**Fixing most positions.** Fix a base world, an advice string and a live input.
Acceptance is a disjunction of conjunctions of at most $q$ literals in $X$. Take
all accepting paths, including guesses of the oracle replies, discard
inconsistent paths, and remove repeated literals from each term. There are at
most

$$
                    R=2^h (2K)^N N
$$

such formulas, counting one formula per choice of world, advice and input. There
is no bound needed on the number of terms in one formula.

Choose uniformly $\ell=\lfloor M/(16q+1)\rfloor$ positions to leave free and
fill the others by fair independent bits. Put $D=\lceil\log_2(4R)\rceil$, which
is polynomial and at most $\ell$ for large $n$. By
[Håstad's switching lemma in counting form](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/DecisionTree/Switching.html),
the chance that a fixed formula still requires decision tree depth at least $D$
is at most $2^{-D}$. Indeed, writing $W_j=\binom Mj2^{M-j}$, the lemma bounds
the number of bad restrictions by $W_{\ell-D}(4q)^D$. Dividing by $W_\ell$ gives
at most $(8q\ell/(M-\ell+1))^D\le 2^{-D}$. With probability at least $3/4$ the
shallower trees exist **simultaneously**. No algorithm needs to find the trees.

**Filling the free positions.** Let $H=2^{\lfloor t(n)/2\rfloor}$. At every free
position draw a fair bit and an independent uniform flag in $\{0,\ldots,H-1\}$.
If the flag is zero, replace that bit by the correct answer to the corresponding
SAT question. Process tables by increasing level. The truth is fixed before
filling its table.

Fix a successful restriction in the switching step, a base world and advice. On
all $N$ inputs together the trees read at most $ND$ free bits. At a leaf of
their combined computation suppose there are $u$ distinct positions fixed by the
path. Under fair free bits the probability is $2^{-u}$, ignoring inconsistent
leaves. With replacements the probability is at most

$$
           \left(\frac{H+1}{2H}\right)^u
                  \ \le\ 2\cdot 2^{-u}.
$$

Indeed each prescribed bit requires either its original fair value or a zero
flag. These necessary events are independent at distinct positions. This
reasoning permits any dependence among the replacements and any order in which
positions are queried. For the inequality use $H\ge 2ND$ for large $n$ and
$(1+1/H)^u\le e^{1/2}<2$.

Sum over successful leaves and average over the base world. With fair free bits
we can reverse the averaging order and fix the whole auxiliary table first.
Lemma 26 then applies. Thus even with the replacements the probability of
success on **all** live inputs is at most $8/2^k$ per advice string. The
probability that any advice works is at most $1/4$ under a good restriction, and
at most $1/2$ overall, including switching failures.

**Do the tables meet their density requirement?** We check the same random
experiment without conditioning on switching success. First leave positions free
independently with probability $p=\ell/M$. Conditioning on exactly $\ell$ free
positions recovers our distribution. This event has probability at least
$1/(M+1)$, since $\ell$ is a mode of the binomial distribution with this
integral mean.

Before conditioning, given earlier levels, the bits of each table match its
answer independently with probability $1/2+p/(2H)$. For sufficiently large $n$
we have $p\ge1/(2(16q+1))$ and $p/(2H)\ge 2^{-t(n)}$. Thus at every $m\ge n$ in
the stage the mean exceeds the required fraction by at least $2^{-t(m)-1}$. The
probability that one table fails is at most

$$
            \exp(-2J_m\,2^{-2t(m)-2})
                    =\exp(-2^{2t(m)-1})
$$

by the usual bounded-sum inequality. For completeness, a Bernoulli variable
minus its mean has log moment generating function with value and derivative zero
at zero. Its second derivative is the variance under an exponential tilt, at
most $1/4$. Thus the log moment generating function is at most $u^2/8$ at
argument $u$. Multiply the bounds for the independent factors and use Markov's
inequality with $u$ equal to minus four times the desired deviation in the mean.

There are fewer than $2^{q+1}$ tables. After conditioning, the probability of
any failure is at most

$$
                  (M+1)2^{q+1}\exp(-2^{2t(n)-1})<1/2
$$

for large $n$. This uses superlogarithmic growth twice, for the small bias per
query and for simultaneous accuracy of all the tables.

Consequently there is a choice satisfying all table requirements on which
**every** advice string fails. Fix the whole stage and proceed to the next
verifier and polynomial bounds. Later levels cannot change any earlier test.
This gives a single oracle and finishes Theorem 25. $\square$

[EmptyBlocks](lean/Knowing/EmptyBlocks.lean) checks Lemma 26 including the grid.
[Auxiliary](lean/Knowing/Auxiliary.lean) applies the switching lemma from Cslib
Frontier and checks the comparison for adaptive queries.
[NoAdvice](lean/Knowing/NoAdvice.lean) proves the finite existence result given
the width, numerical and table accuracy bounds. The construction of the
addresses, the asymptotic parameter choices, the accuracy estimate and the
diagonalization are paper arguments.

Theorems 23–25 delimit what we can learn from the comparator as a service. The
hypothesis of Theorem 17 still suffices with an arbitrary shared oracle. The
existence of that service for ordinary SAT remains unanswered.

## 19. Did we settle P versus NP?

No. We know how to decide the question when various kinds of information are
available cheaply. We also know examples on which particular ways of preparing
that information have to be expensive.

### 19.1 Try the conclusions on easy books

Before attributing a cost to _every_ way of answering, ask what we would have
concluded on these books.

| Book                                               | What can cost a great deal                                                        | What still works                                |
| -------------------------------------------------- | --------------------------------------------------------------------------------- | ----------------------------------------------- |
| Independent equalities                             | Number of residual questions at one cut                                           | Test one pair at a time                         |
| All positive clauses on a grid                     | States in any fixed reading order                                                 | Use the greatest permitted assignment           |
| A linear system modulo two                         | Convex records with opposite signs                                                | Eliminate over the field of two elements        |
| Matching                                           | Decomposable circuits, monotone circuits, or records with one comparison per cell | Augment paths, or ask two different comparisons |
| Positive clauses on a planar graph of degree three | Arithmetic operations on probabilities of the replies                             | Evaluate each actual request directly           |
| The fixed Horn formula of §10                      | Finding out whether one proof line can be saved                                   | Use the identical supplied ending               |

For the Horn control more generally, write clauses as implications from sets of
true variables to one variable or to contradiction. Include positive pins as
facts and negative pins as prohibitions. Start with the facts. Repeatedly add
the head when all premises are present. Each addition is necessary. If no
prohibition is violated at stabilization, setting just the derived variables
true satisfies everything. There are at most $n$ rounds that add anything. The
[control programs](experiments/tractable.py) print circuits for this procedure
and for elimination modulo two, including the pin rows.

Adding definitions can also change which problem we are testing. If we name part
of a computation, constrain its value by both directions of its definition, and
leave that name free, projecting it away gives the old answers. Exposing the
name to later pins asks a new question. Two disjoint copies need only two copies
of a circuit and one AND. Neither duplication nor a change of notation proves
amplification.

The [experiments and logs](experiments/README.md) include direct enumeration,
printed programs with and without sharing, and checks against independent
solvers. [CaDiCaL](experiments/against_sat.py) checked 316 Boolean requests.
[Z3](experiments/against_smt.py) read the actual nested subjects of §§12–13 and
tested 182 circuit requests, 7,117 matching requests and 3,031 necessity
queries. Lowering the integer threshold of Theorem 12 by one gives a false
positive already on a two-by-two board. None of the asymptotic conclusions uses
extrapolation.

### 19.2 Three ways to overstate a lower bound

**What if the algorithm can look inside the problem?** A hidden assignment and a
device which only checks a complete guess could make for a very long search. We
give the Observer every clause.
[Baker, Gill and Solovay](https://cse.ucdenver.edu/~cscialtman/complexity/Relativizations%20of%20the%20P%3DNP%20Question%20%28Original%29.pdf)
give shared oracles with opposite answers to P versus NP. A proof that works
unchanged with any such oracle cannot settle it. Our unrolling reads a fixed
transition table. It provides no ordinary polynomial circuit simulating an
arbitrary oracle.

**What if the test detects most hard functions?** A general circuit lower bound
via a property of truth tables needs to reckon with
[Razborov and Rudich](https://eccc.weizmann.ac.il/eccc-reports/1994/TR94-010/).
The combination of usefulness against small circuits, largeness among Boolean
functions and effective recognition in truth-table length has cryptographic
consequences under their hypotheses. We already fail usefulness for the
restricted tests. Matching has small ordinary circuits. A lower bound on
generating circuits would have different quantifiers.

**What if we use algebra or geometry?** Section 9 supplies an actual
counterexample to one transfer from Boolean evaluation to polynomial
calculation. Even a linear-size Boolean answer can have a hard multilinear
extension. For the converse a test on exact numbers doesn't simulate arbitrary
bit operations. Using polynomial identities by itself also says nothing about
the oracle extensions in
[Aaronson and Wigderson's algebrization test](https://www.scottaaronson.com/papers/alg.pdf).
We have no step proving a separation under the required asymmetric comparison of
ordinary and extended oracle access.

Removing the common anchors and permitting arbitrary ties would give us exact
semidefinite feasibility by
[Proof From Reason Alone, §8](../../proof/proof_from_reason_alone.md#8-how-much-can-we-say-with-ties).
[Ramana's duality](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/1995/95-02.html)
supplies a polynomial reduction of its complement back to feasibility. Showing
membership in NP and exclusion from P there would separate the classes. A
polynomial algorithm for that problem alone would still need a reduction from
SAT to give the reverse result. None of the Boolean conditionals in §2 is an
unconditional tie.

### 19.3 The remaining experiment

Here are two ways a solution could arrive.

1. Given $n,m$ in unary, print the strict decisions of §13.3 in polynomial time,
   proving the equivalence for **all** presentations. The record can use
   arbitrary auxiliary individuals, and the constructor can use any intermediate
   computations. Theorem 14 and the fixed-count construction explain why this
   would suffice.
2. Prove that for every deterministic printer and every polynomial clock there
   are $n,m$ for which it either misses its clock or fails on at least one
   presentation. Allow it to depend on the entire shape. In particular allow it
   to print the unrolling of any other algorithm. A proof excluding this whole
   class of printers would give P $\ne$ NP.

For the first route there is now a smaller demand. Given any logarithmic batch
of independent books of §2, each with its marked Q, print a possible answer
sheet for the questions “Must Q favor A?” with the guarantee that somewhere on
the sheet there is a mistake. Use the same convention on batch size as in §16,
with any fixed constant $c$. The §2 reduction and flipping the bits turn this
into exactly the service of Theorem 17. Even a single mistake **guaranteed on
every batch** would suffice.

For the second route, Theorem 20 gives us a way to attack a **test** of a
proposed answer sheet instead. We can pick the lists once, before we know which
program we'll be up against. The missing step is to force the program to accept
the entire list on one batch, however much it exploits the wording of the
questions. Even doing this for one fixed bias less than one and one positive
batch size function would exclude an exact polynomial-time test.

The [checked endpoint on binary inputs](lean/Knowing/Book.lean) is available to
test either answer to the original question. For the strict decisions of §13 the
uniform printer argument is given in ordinary mathematics. For
[the unknown threshold](lean/Knowing/LT1.lean) we also have a machine proof.
None of the lower bounds above excludes every such printer. We also have no
polynomial construction for them on general books.

A
[separate paper on witness isolation](../isolation/witness_isolation_and_sat_circuits.md)
lets a procedure read the entire circuit and discard solutions. The known random
restriction succeeds in leaving one solution with probability of order $1/n$ on
$n$ bits. We show that improving this to $\omega(1/n)$ on every satisfiable
circuit, including long descriptions, gives subexponential-size SAT circuits.
Choosing a wrong sheet and printing a circuit that accepts just one solution
have different consequences. Even a uniform deterministic procedure for the
latter is compatible with P $\ne$ NP
[relative to an oracle](../isolation/witness_isolation_and_sat_circuits.md#7-what-prevents-a-uniform-conclusion).

Back in §1, there was a short argument that Q must favor A. Even a guarantee
that **every** forced answer had a short argument for some one verifier would
settle the different question NP $=$ coNP. The work of discovering what must be
true remains to be accounted for.
