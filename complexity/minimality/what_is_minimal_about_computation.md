# What Is Minimal About Computation on a Line?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can we use the work required by the Observer as a lower bound for every other
way of computing the same answer? We give an exact test for such a transfer
between finite instruction sets with a common state. When tasks can specify the
reply, the resulting state and the allowed costs, the least integer work
multiplier valid for all tasks is the largest of the least multipliers for the
individual instructions. The test also works for simultaneous resource
guarantees that compose under sequencing.

On legal configurations we exhibit three tasks requiring, respectively, a
data-dependent reply, an increase in stock and an alteration of the old
configuration. For numerical computation we prove a different result. Every
model with a computable, persistent test for the answer within a budget admits
translation to one fixed book on the line with a computable bound on scans. No
computable list of proposed rates covers all such models. The obstruction
applies even when we can replace the whole algorithm.

## 1. Can we charge one for a division?

Suppose we know that solving a problem takes at least a thousand elementary
actions of the Observer. A programmer shows us a ten-instruction solution. Have
we found a contradiction?

We need to know what an instruction does. If we can implement each of those
instructions in at most fifty elementary actions, the ten-instruction solution
would give us one using at most five hundred. We would have to reexamine one of
the proofs. If one instruction divides two integers of unrestricted size, we
still owe an account of that division.

[Computation on a Line](../../computation/computation_on_a_line.md) gives one
fixed book that computes every partial recursive function, with the program
supplied as data. That settles whether the book can produce the answer. It
leaves open how much of the original work the book must do.

We will separate three questions.

1. Which costs of translating instructions are **necessary** for a bound that
   holds for every task?
2. Which capabilities of the Observer can we remove while retaining every task
   on the original individuals?
3. Does the ability to compute the same numerical functions imply an efficient
   translation?

The first question has an exact answer. The second depends on what has to
survive the computation. The third has a negative answer even for functions with
only two possible values.

## 2. What has to survive an instruction?

Consider an instruction that makes an individual favor A over B. Returning the
word “yes” leaves the next instruction with a problem if it needs the changed
individual. A replacement must leave a state the continuation can actually use.

### 2.1 States, replies and actions

Fix a set of states $X$. It may be infinite. A state can include the entire
configuration, the designated roles, the contents of memory and anything else
visible to a later instruction. The source and target in this section use the
same states. We discuss changing representations in §6.

An instruction $a$ at $x$ specifies a set of possible triples

$$
(b,y,r).
$$

Here $b$ is the reply, $y$ the resulting state and $r$ the run of actions
charged for this instruction. An empty set means the instruction is disabled. A
program cannot try a disabled instruction and branch on failure. It must succeed
for every permitted outcome. This allows a construction to leave some
relationships unspecified.

We use
[the algorithm paper's counts](../algorithm/the_cost_of_an_algorithm.md#31-cost-functions).
A run gives a cost vector $s=(R,F,C,D)$ counting elementary Similarity reads,
imposed decisions, creations and parallel depth. Unit work is $W(s)=R+F+C$. The
vector of a sequence is the sum of the vectors. If part of an instruction runs
in parallel, the
[run definition](../algorithm/lean/ReasonAlgorithm/Actions.lean) uses the
maximum depth of independent parts. For a fixed initial stock with no deletion,
$C$ also gives the increase in peak stock.

The
[program](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L33-L61)
has finitely many labels. At a label it can return a fixed report, jump to a
fixed label or issue an instruction with a fixed next label for each reply.
Instruction and reply sets are finite. The only inspection of the state occurs
inside instructions. Jumps are control wiring. If finding a destination requires
reading data, those reads belong to the run. Loops are allowed.

Success is inductive. A return must satisfy the goal. A jump needs a successful
continuation. An instruction needs at least one outcome and a successful
continuation for each outcome, with the cost of that outcome added to the
continuation's cost. An endless chain of jumps has no such proof. There is no
common termination bound on the different starting states.

### 2.2 What does it mean to transfer a task?

Specify the permitted inputs and, for each input, a set of acceptable reports,
final states and cost vectors. A task can ignore any of these fields. In
particular it may simply ask for a number. It can also require that some inputs
stay fixed, impose different budgets on different cases or require a particular
new relationship.

Write $E(s,t)$ when a source allowance $s$ permits target cost $t$. We require
just two rules.

$$
E(0,0),\qquad
E(s,t)\ \land\ E(u,v)\ \Longrightarrow\ E(s+u,t+v).
$$

For example, the
[work bound](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L173-L196)
$W(t)\leq kW(s)$ obeys both. So do four separate bounds $t_i\leq k_i s_i$. In
the latter case one replacement must meet all four bounds. We cannot take the
work of one and the storage of another.

A
[transferred goal](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L71-L85)
accepts a target result with cost $t$ if the original goal accepts the same
report and state at some cost $s$ with $E(s,t)$. Say that **all tasks transfer**
if whenever one source program succeeds on all required inputs, some target
program succeeds on all those inputs with the transferred goal. It can use a
different algorithm.

## 3. How much of the translator is necessary?

For each source instruction, give the target the following task. Start in any
state where the instruction is enabled. Return an allowed reply and leave the
corresponding allowed state, at a cost permitted by $E$ for that very outcome.
The target can resolve an unspecified choice in any legal way. One program has
to work on every enabled input.

**Theorem 1.**
[All tasks transfer if and only if these single-instruction tasks transfer.](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L163-L169)

For necessity, a
[one-instruction program](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L87-L99)
can issue the instruction and return its reply. Give it the task just described,
using the source costs. It succeeds. The hypothesized guarantee for all tasks
now supplies exactly the required replacement. We have derived the existence of
a replacement even if the original guarantee allowed a complete redesign for
each task.

For sufficiency, select one replacement per instruction. Make a copy of the
replacement at each call site and connect each of its returns to the
corresponding continuation. The
[linked program](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L103-L120)
has finitely many labels. The caller never needs an unbounded stack of return
addresses. All links are fixed before execution.

Consider any allowed execution of a replacement. On return, its guarantee gives
a source outcome with the same reply and state. The original continuation
succeeds there. By induction on its correctness proof, the linked continuation
succeeds too. The rule for addition combines the costs. The
[proof for an entire replacement](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L122-L142)
handles its internal branches. The
[proof for the caller](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L144-L159)
handles successive calls, including repeated visits to a label.

The converse uses the freedom to ask for the whole effect of an instruction. A
guarantee just for GCD, or even just for tasks whose sole observable result is a
returned integer, does not supply that freedom.

### 3.1 The exact work multiplier

For each instruction $a$, let $m_a$ be the least nonnegative integer multiplier
for its task with $W(t)\leq m_a W(s)$. This is a worst-case guarantee over
enabled inputs. A zero-work source outcome requires zero target work if it is
the only acceptable outcome.

**Theorem 2.** If each such multiplier exists, the
[least multiplier for all tasks](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Transfer.lean#L198-L224)
is

$$
\boxed{K=\max_a m_a.}
$$

Take the maximum of an empty list to be zero. Every larger multiplier also works
for each instruction. Theorem 1 gives sufficiency at $K$. Any smaller multiplier
fails on at least one instruction task. If an instruction has no finite
multiplier, neither does the full transfer.

This determines the optimal guarantee across tasks. It does not assert that
replacing instructions one at a time gives the fastest program for any
particular problem. Nor does the proof find the minimizing programs
algorithmically.

### 3.2 Using a lower bound in the right direction

Suppose the Observer needs at least $L$ work in the worst case. To lower bound a
guest, take the guest as the **source** and the Observer as the **target**. A
guest solution of worst cost $q$ would give an Observer solution of worst cost
at most $Kq$. Thus

$$
L\leq Kq.
$$

A simulation in the opposite direction would give an upper bound on the guest's
minimum. When both transfers hold with multiplier one, all the corresponding
feasible work budgets agree.

A fixed setup and return cost $b$ can be added once around a linked execution,
giving $L\leq b+Kq$ when the conversions have been justified. An allowance of
$b$ **per call** can accumulate many times. The two rules in §2.2 prevent us
from silently charging it just once.

## 4. Which Observer capabilities are indispensable?

We can apply the test without presuming that the three kinds of action have to
remain three distinct instruction names.

### 4.1 Three tasks on a legal stock

Take any finite legal system of Similarity answers with distinct designated
individuals X, A and B. Use these
[three instructions](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Irreducible.lean#L13-L58).

- Read whether X favors A, favors B or is tied.
- Use
  [Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
  to impose the strict preference for A, preserving relationships that omit X.
- Create a fresh individual, preserving the old relationships.

Only the read returns data. A write and a creation give a fixed acknowledgement.
We allow no deletion. The states are systems satisfying the
[space paper](../../space/space_from_reason_alone.md). The proof uses
[writability](../algorithm/lean/ReasonAlgorithm/Change.lean) and
[fresh extension](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean)
to show that all three instructions are enabled. It also constructs
[two legal inputs with opposite answers](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Irreducible.lean#L60-L73).

**Theorem 3.** A target able to perform all the tasks of this fragment
[must have all three capabilities](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Irreducible.lean#L129-L171),
even without a limit on work.

1. If every instruction gives a fixed reply whenever enabled, two successful
   runs follow the same control choices. They cannot return the two different
   answers required by the read.
2. If every instruction preserves stock size, no run can leave one more
   individual.
3. If every instruction either leaves the state unchanged or increases the
   stock, no run can change a preference at the original stock size. Start with
   X favoring B. The write forces a different state of that same size.

The
[deletion theorem](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Irreducible.lean#L174-L210)
follows. Retain any subset of the three instructions. Every task survives at the
original cost exactly when we retain all three. A replacement with a different
vocabulary could combine several capabilities in one operation. The result
concerns what it must accomplish.

Even a target with much more powerful instructions
[cannot achieve a multiplier of zero](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Irreducible.lean#L214-L253)
if each instruction costs positive work. A zero-work run can only follow fixed
jumps and return. It cannot grow the stock. For the fragment itself the least
integer multiplier is therefore one.

The change of an existing individual is important here. The
[universal book](../../computation/formalized.md#10-a-single-book) already
computes all partial recursive functions without Change. Requiring an alteration
of the original stock adds a goal that numerical universality does not include.

### 4.2 An arbitrarily large discrepancy on actual configurations

Let a single command create $k$ fresh individuals in succession. Its allowed
results are exactly the extensions obtainable in this way. The
[extension proof](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Batch.lean#L7-L29)
supplies such a run on every input. Every result has $k$ more individuals.

Suppose another accounting system prices that command at $w$ work. Translate
into the three instructions of §4.1. A
[finite chain of calls](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Batch.lean#L41-L72)
achieves the task in $k$ work. Conversely, every instruction of the target
increases the stock by at most one and costs one. Even a completely different
program needs at least $k$ work. By Theorem 1, a multiplier $d$ suffices for all
programs of the batch language
[exactly when](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Batch.lean#L74-L108)

$$
k\leq d w.
$$

For example, if one command creates eight individuals and costs one, the best
multiplier is eight. Under the Observer's accounting the command costs eight
creations. Expanding it
[preserves the whole vector](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Batch.lean#L110-L116)
including its eight sequential layers. The size of the discrepancy came entirely
from the price assigned to the command.

## 5. How much does universality buy us?

We now allow completely different internal states and ask only for the same
numerical answer, including the same cases of nontermination. To compare costs
we need to specify what counts as a model.

### 5.1 Effective bounded execution

A
[model](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L10-L27)
has natural-number program codes $p$, inputs $n$ and budgets $t$. Given all
three, a total computable test returns either “no result yet” or a
natural-number answer. Once an answer appears it remains the answer at every
larger budget. If no budget produces a result the computation is undefined. The
test can be expensive. We do not assume a way to decide whether the computation
will eventually finish.

This is a definition of the external models under comparison. It makes
effectiveness explicit. It does not follow from the space axioms that every
imaginable physical process has such a test.

For an
[effective universal target](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L67-L81)
we also require a computable translation of the standard partial recursive
program indices that preserves the partial functions. We verify this property
for the book.

### 5.2 What does the book actually execute?

Use the input and output words from
[Computation on a Line](../../computation/lean/ReasonComputation/Universal.lean).
A scan tests the pages in order. The first page whose six prefixes match
replaces those prefixes. If none matches, the computation stops. We count that
final unsuccessful scan too.

The
[finite test](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L161-L180)
starts with the actual encoding of $p,n$. Apply the scan at most $t$ times,
retaining the final row after stopping. Return the decoded numeral only if a
scan has reported a stop. The formalization checks the
[prefix tests and replacements](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L33-L63),
[construction of the binary input](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L66-L134)
and
[decoding of the numeral](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L136-L159).
Each is primitive recursive for the fixed book. A
[bounded run](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L182-L217)
follows the original steps, every original terminating path is detected at some
finite budget, and once detected the result is unchanged.

For a book implementing the universal table, the
[observed partial function](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L234-L263)
is therefore exactly the one specified by its program index. A scan measures one
application of the book's transition rule. The separate
[computer analysis](../computer/the_cost_of_running_a_program_on_a_computer.md#54-the-price-of-one-scan)
accounts for finding and executing the pages. Constructing the input and
charging every elementary action would be different measurements.

### 5.3 A computable bound for every fixed translation

**Theorem 4.** There is
[one fixed book](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L265-L282)
such that for every model $S$ of §5.1 there is a computable translation
$p\mapsto p'$ and a total computable function $g_S$ with the following
properties.

- The book on $p',n$ returns exactly the result of $S$ on $p,n$, including
  undefinedness.
- If $S$ finishes by budget $t$, the book finishes within $g_S(p,n,t)$ scans.

Search budgets in order for the first answer from $S$. This is a partial
recursive procedure in the program and input together.
[Specializing the program argument](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L30-L51)
gives a computable map to the book's program codes. The data $n$ are unchanged.
The same argument works for any effective universal target.

For the bound,
[first run the bounded test](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L84-L126)
of $S$ at $t$. If it gives no answer, return zero. In that case the bound has no
obligation. Otherwise search for a target budget that yields an answer.
Agreement of the partial functions guarantees termination of this search. This
proves totality, even for requests about programs which never finish.

We can remove dependence on the particular program and input within given
limits. There is a
[computable bound](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L232-L271)
$H_S(P,N,B)$ valid simultaneously for $p\leq P$, $n\leq N$ and $t\leq B$. It
suffices to sum over a finite set containing all those requests. To handle
inputs of at most $b$ bits use $N=2^b-1$.

The construction might run the entire translated computation just to obtain the
bound. It gives no efficient predictor of how long a computation will take.

### 5.4 Why there is no common rate

Can we specify the dependence on the source simply by letting each source choose
a constant, or even a polynomial? Let $g(k,n)$ be **any** total computable list
of proposed target budgets for a source computation costing one. The index $k$
can select the polynomial, constants or any other parameters in this list.

**Theorem 5.** For every effective universal target $T$ and every such list
there exists an
[effective universal rival](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L175-L213)
with a one-step Boolean computation $f$ such that

$$
\forall p\text{ computing }f\text{ on }T,\quad
\forall k,\quad \forall r,\quad
\exists n\geq r\text{ where }T(p,n)\text{ has no answer by }g(k,n).
$$

Encode a triple $(p,k,j)$ as the natural number $n$ by pairing twice. For fixed
$p,k$, varying $j$ gives arbitrarily large $n$. On that input ask the bounded
test for $T(p,n)$ at $g(k,n)$. Define $f(n)$ by the answer.

| Observation                    | $f(n)$ |
| ------------------------------ | -----: |
| Finished with zero             |      1 |
| Finished with a nonzero answer |      0 |
| No answer yet                  |      1 |

This is
[total and computable](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L129-L147).
Suppose $p$ computes $f$. On the inputs encoding that $p$ and any particular
$k$, returning within budget would give the wrong answer. Consequently the
computation
[exceeds the budget](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L149-L173)
on all these inputs. Since $p$ is correct, it does eventually finish.

The rival keeps every original program and its costs, shifting its index by one.
Program zero performs the total operation $f$ for a charge of one. The rival's
bounded test is computable and persistent. It can still run all the original
programs. The construction grants no uncomputable oracle. What it grants is an
arbitrary price for a computable operation. Such a price would require
justification under the Observer's rules.

In particular, use the
[computable list](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Effective.lean#L215-L228)
$g(k,n)=(n+2)^k$. It dominates every polynomial in the numerical value of $n$,
and hence every polynomial in its bit length. Even after we give the translator
complete freedom to choose the best target program for this particular function,
no polynomial in that list suffices. The
[application to scans](https://github.com/mkanat/axioms/blob/b851dd5d818df2eebfc45e716523b3c91ea1a111/complexity/minimality/lean/ReasonMinimality/Book.lean#L265-L282)
uses the very book from Theorem 4.

There is no contradiction. In Theorem 4 we fix the source and then find a bound.
In Theorem 5 we fix a computable list of bounds and then construct a source. We
have **not** found a single computable function whose running time exceeds every
computable bound on the same effective machine.

### 5.5 Relation to earlier work

The diagonal argument is classical.
[Blum's machine-independent theory](https://doi.org/10.1145/321386.321395)
(1967, Theorems 1 and 7) gives hard Boolean functions for computable bounds.
Theorem 7 gives a stronger eventual lower bound for one such bound. A computable
list can also be handled by taking the maximum of its first $n+1$ entries at
$n$. Our proof uses a direct pairing so the inputs witnessing failure for each
algorithm and index are explicit. The Lean development connects this argument to
the literal book, including its encoding and stopping convention.

The
[earlier evaluator argument](../computer/the_cost_of_running_a_program_on_a_computer.md#8-is-there-a-fastest-universal-computer)
changes the interpreter for a fixed problem of program evaluation. Here the slow
side ranges over all correct algorithms for a single constructed Boolean task.
The fast side changes what work a model may count as one.

[Van Emde Boas](https://eprints.illc.uva.nl/1008/1/CT-1989-02.text.pdf)
discusses efficient simulation between reasonable machine models.
[Dershowitz and Falkovich](https://www.cs.tau.ac.il/~nachumd/papers/ECTTfull.pdf)
impose conditions on the basic operations in their treatment of efficient
simulation. Our deliberately broad numerical class does not impose those
conditions. Theorem 5 does not separate the usual bit-cost models.

Theorem 1 uses the familiar idea of
[simulation for total correctness](https://www.cambridge.org/core/books/abs/data-refinement/simulation-and-total-correctness/4272742EAD555BD1650D4ECD1406817C).
Its converse depends on which tasks we quantify over. Exposing each
instruction's own specification makes it possible to derive the sharp multiplier
of Theorem 2 from those tasks alone.

## 6. What can we conclude about GCD?

Consider the
[linear comparison bound](../gcd/gcd_by_linear_comparisons.md#4-how-many-comparisons-are-necessary).
For integers of at most $b$ bits each, $b\geq4$, the tree needs at least $2b-2$
comparisons in the worst case. To apply this bound to a different model the
required direction is **from the competing model to the tree**.

Here is a concrete obstruction. Put $y=2$. Testing whether the GCD is two now
asks for the parity of $x$. A single parity instruction settles it. Each linear
comparison on the row changes its answer at most once. On any path that answers
parity correctly using a constant report, the possible integers form an interval
on which parity is constant. Such an interval contains at most one integer. A
binary tree needs at least $2^b-1$ leaves for this instruction alone. A constant
comparison budget cannot implement it at all widths. See the
[row argument](../gcd/gcd_by_linear_comparisons.md#51-one-row-is-enough).

This rules out a particular way of transferring the lower bound. A lower bound
for GCD with remainder or parity instructions could still follow from another
argument. Nor does the diagonal function in §5 say anything about the speed of
GCD itself.

For the
[geometric GCD task](../gcd/the_cost_of_finding_the_gcd.md#21-input-and-goal) we
must also construct or retain a pair of individuals at a required separation. A
numerical answer alone does not fulfill that obligation.
[Conversion of the input and output](../representation/the_cost_of_representation.md)
must be accounted for before comparing the two tasks.

## 7. What remains open?

The action counts have an exact meaning for procedures that expand into the
permitted actions. An instruction set supporting all the tasks of §4 cannot
dispense with observation, stock growth or alteration at fixed stock.
Universality by itself forces none of the cost guarantees of §3.

Three questions would extend these conclusions.

- With different internal representations, what replaces the single-instruction
  test when a compiler can retain a cache across many calls? Charging a fresh
  conversion on each call may greatly overstate the minimum.
- Which restrictions on locality, access to memory and cost of writing data give
  a polynomial translation between a conventional bit-cost machine and
  elementary Observer actions, including preparation and output?
- What can be proved if only the final numerical answer is observable? In
  particular, can we obtain a stronger lower bound for ordinary integer GCD
  without requiring that any intermediate instruction be preserved?

## 8. Proof checks

The [Lean project](lean/README.md) imports the existing space, computation and
algorithm developments. The proof links identify the exact source revision. The
two classes of models are separate. The first quantifies over finite control
with a common state and an explicit law for each instruction. The second
quantifies over computable bounded observations of numerical programs. The
examples of §4 and the literal scans of §5 instantiate these definitions.

The numerical comparison in §1, the setup allowance in §3.2, the conversion from
powers to polynomial growth, and the discussion of GCD are consequences or
applications explained in the text. The formalization does not assign an
elementary Observer cost to an arbitrary numerical program or treat an abstract
instruction law as permission to execute it.
