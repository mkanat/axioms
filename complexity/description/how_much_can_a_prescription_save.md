# How Much Work Can a Longer Prescription Save?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

An Observer has just answered a question. How much of what it learned can it use
again merely by continuing at the right instruction?

We give three results. First, for any family of algorithms, if no fixed
prescription meets a proposed bound at all sizes, the description length needed
to meet it over growing initial ranges must eventually exceed every constant.
Second, if a procedure can resume in $k$ distinguishable control states and
obtain at most $a$ answers to each read, it can reach at most $ka^r$ distinct
terminal reports with $r$ further reads. This allows loops, shared instructions,
creation and Change.

Third, for an Observer who must first report oddness, we characterize exactly
which lists of later binary questions can be answered within a total work
budget. The criterion applies to every list of questions about the supplied
preferences and every read-only procedure. For reporting all $n$ preferences
independently, the least work with $2^h$ possible continuations is
$\max(n,2n-h)$. We then allow any first report and characterize exactly when the
two jobs together require only $n$ reads. For the oddness task we also find the
exact minimum description length in two listing conventions.

For the question of whether anyone favors A, we keep a separate read limit for
each pattern. Exactly $n!$ prescriptions are needed to retain all attainable
choices of those limits, in any notation.

## 1. Have I already answered your question?

Eight individuals each favor one of two anchors, A or B. First I ask you whether
an odd number favor A. You answer correctly. Then I ask eight people, one per
individual, to tell me which anchor their individual favors.

If they start afresh they can each ask one question. You already asked eight. We
have spent sixteen reads in all.

Suppose instead you can choose between two sets of instructions for the eight
people. In the first set, the first person is told to report A. In the second,
that person is told to report B. The other seven have the same instructions in
both sets. When you finish your own investigation, continue with the set that
gives the first person the right answer.

We saved one read. Could a more ingenious pair of continuations save two? Could
each of the eight people be told something about a different Collection that
would help them all?

Here is the exact answer. The middle column is the most we can save, even if we
count a question about an arbitrary finite Collection as a single read.

| Available continuations | Reads saved | Least total work |
| ----------------------: | ----------: | ---------------: |
|                       1 |           0 |               16 |
|                       4 |           2 |               14 |
|                      16 |           4 |               12 |
|                      64 |           6 |               10 |
|                     256 |           8 |                8 |

The first eight reads count in every row. We will prove the result for every
size and derive a more general test that doesn't require asking for the
individual preferences at all.

## 2. What are we counting?

### 2.1 Three different quantities

Use the definitions of
[The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#26-procedure-and-run).
A prescription fixes the allowed continuations of each action. Its execution
costs $R$ elementary Similarity reads, $F$ imposed Similarity decisions and $C$
creations. At unit prices the work is $W=R+F+C$. A Change costs its imposed
decisions. Resolve compound construction procedures recursively.

We will distinguish three counts.

1. **Description length.** How many binary positions does a listing of the
   procedure occupy under a fixed convention?
2. **Available continuations.** At a specified point in the task, how many
   different ways can execution resume?
3. **Execution work.** Which actions actually occur on this run?

Take a loop that goes back to an earlier question. Each visit costs a read. The
listing can contain the question once. If two histories lead to that same
instruction with the same directly usable roles and control, we count one
continuation there. If they bring along different roles for the next question,
the instruction address alone omits part of what survived.

A fixed branch can lead directly to a fixed report. If we have to build
instructions as data, charge the construction. If we have to find an instruction
in a supplied book, charge that work too, as in
[The Cost of Running a Program on a Computer](../computer/the_cost_of_running_a_program_on_a_computer.md#24-what-is-supplied).
No binary position in the description supplies an extra action to the Observer.

### 2.2 A necessary relationship for all algorithms

Fix a task family, its size tests and a way to list procedures. A description
must have the same meaning at every size. Only procedures correct on the whole
family compete. At each size $n$ specify a test $B(P,n)$ on a procedure P. For
example, require **every** run on inputs through $n$ to satisfy

$$
R\leq r(n),\qquad F\leq f(n),\qquad C\leq c(n).
$$

We could instead limit work, depth or stock. Let $L_B(N)$ be the least
description length of a competitor that passes every test for $n\leq N$. Use
infinity if there is none.

**Theorem.** No single listed procedure passes all the tests if and only if

$$
\text{for every }\ell\text{ there is an }N
\text{ such that }L_B(M)>\ell\text{ for every }M\geq N.
$$

For a fixed $\ell$ there are only finitely many binary listings within that
budget. By the
[finite obstruction theorem](../algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain),
if every competitor on this list fails some test, one cutoff includes a failure
for each. Increasing that cutoff cannot restore any of them. Conversely, a
procedure passing every test would supply one length sufficient for all cutoffs.

When each finite range is attainable, this proves that the price in description
length grows beyond every constant. It gives no rate of growth. When some finite
range is impossible, the same formula records that failure. And if one short
procedure meets every test, extending the range never forces us to abandon it.

The tests at smaller sizes matter. Giving all smaller inputs the budget of the
last size can change the answer, as shown by
[the two alternating costs](../bounds/how_to_find_bounds.md#23-bounding-the-description).

## 3. What can any continuation accomplish?

### 3.1 What survives a handoff?

[The paper on relationships between stages](../relationships/the_costs_of_construction_execution_and_verification.md#92-how-much-work-can-construction-and-execution-share)
asks what a construction can save the solver. In its §5.4 the branch that
selected a group can report it immediately. In §7.4 a retained endpoint of the
last bisection gives a greatest common measure. Here we vary how many branches
can survive while keeping the supplied individuals fixed in the example. The
same counting question arises at a point inside one procedure.

Stop at an agreed point in a task. The next part may start at any of $k$
instruction addresses. At each address allow up to $d$ possibilities for other
control already available without a read. Include, for example, which designated
input roles are bound to the operands, a return address if one is retained, and
any directly usable earlier answers. One address with a varying list of
arguments may describe many starts.

The configuration can also differ. The Observer can learn what an individual
favors by asking it. A fact that still has to be read needn't be included in
$d$. If it has already selected an instruction or supplied an operand, include
that choice. Fix the interface, including the roles, the size of any groups and
what counts as a report, before applying the bound.

Consider a decision procedure with fixed terminal reports. Its next instruction
can depend on the control just described and on answers received since the
handoff. Each read has at most $a$ possible answers. For ordinary Similarity
questions we can take $a=3$. In a strict comparison with no possible tie we can
take $a=2$.

### 3.2 Count answers still possible

**Theorem.** For any budgets $r,f,c$, the number of different terminal reports
reachable within these budgets satisfies

$$
M\leq kd\,a^r .
$$

For each reachable report choose one completed run. Record its start and its
successive read answers, padding the sequence to length $r$ with an arbitrary
fixed answer. We take $a\geq1$.

Two runs with the same record must give the same report. Start together. A read
has the same answer in the two records and selects the same successor. A
creation, imposed decision or Change supplies no branch on its outcome. Follow
the prescribed successor. This argument can revisit the same instruction any
number of times. When one run stops the other stops at the same instruction, so
padding cannot confuse two different reports. Counting the records proves the
bound.

For the proof we can even allow every sequence of read answers, including ones
inconsistent with earlier decisions. This enlarges the set of paths. In a real
execution all placements must be possible and no procedure may branch on
failure. A simultaneous group of reads can be recorded in fixed order. We are
counting total work.

If a task requires $M$ different reports on the tested cases, any solution must
therefore have enough starts and reads to distinguish them. When a listing of
length $L$ explicitly allocates at least one position to each entry address,
numbering the entries by those positions gives

$$
M\leq Ld\,3^r .
$$

This last form depends on the listing convention. For example, a rule
instantiated on a supplied group might have many bindings of the same
instruction. Counting only its text and silently setting $d=1$ could give a
false lower bound.

### 3.3 What this argument leaves out

A construction can answer a question by producing an arrangement of Entities.
The same terminal instruction can leave different arrangements on different
inputs. The theorem counts fixed terminal reports. One cannot put the number of
possible final drawings in place of $M$.

Nor does the absence of $f,c$ on the right make creation and Change free. The
bound gives them every benefit consistent with the number of read answers. It
cannot tell us whether the Observer can construct the participants for the next
question within budget. We now give a setting where we can settle feasibility
exactly.

## 4. A test for every list of later questions

### 4.1 The task

Use the strict preferences from
[The Cost of Representation](../representation/the_cost_of_representation.md#23-a-class-where-we-can-answer-the-question).
There are two anchors and $n\geq1$ designated individuals. Each strictly favors
one anchor. Write $x$ for the pattern of preferences, using 1 for A and 0 for B
in the proof. All patterns and every consistent realization of each are allowed.
No positions or coordinates are supplied. The task is read-only, so $F=C=0$.

Fix any finite list of yes or no questions about the pattern. Write $g_j(x)$ for
the answer required of reader $j$. Fix a positive number $k$ of available
continuations.

1. The first Observer must report whether an odd number favor A. On the same
   branch it selects one of the $k$ fixed continuations.
2. Each continuation specifies one starting instruction for each reader. Each
   reader sees the original input in its original roles and must give its own
   answer. The readers work independently. They receive no other history,
   helpers, rearranged roles or copy of the oddness report.
3. Add all reads, including those of the first Observer, on the same input.
   Minimize the worst total over all procedures meeting these conditions.

The first report goes to the person who requested it. Passing it on to the
readers would itself distinguish two starts. The budget counts choices of the
**whole** list of starting instructions. There is no separate free choice for
each reader. We are following fixed branches. Sending a physical message to
another Observer would be a different handoff with its own costs.

The question of oddness has a purpose. Its answer requires inspecting all the
preferences on a common family of inputs. It gives us an example in which we can
charge the full cost of discovering what to pass on.

### 4.2 Which inputs can one continuation handle?

Take a proposed list of readers who ask only individuals which anchor they
favor. They may choose later questions based on earlier answers. For a budget
$r$, collect the patterns on which **all** those readers give their required
reports and their total number of reads is at most $r$. Call this the set
covered by that continuation. Its behavior outside the set needn't solve the
task.

**Theorem.** A total work budget $b$ is achievable exactly when

- $b\geq n$, and
- some $k$ continuations of this kind cover all the patterns with $r=b-n$.

Different continuations may cover overlapping sets. The test includes every
choice of the functions $g_j$. Even allowing every admissible finite Collection
question for one read throughout the original task leaves the criterion
unchanged.

### 4.3 Why every solution gives a cover

Consider all questions the first Observer and the readers can ask in the given
finite prescription. With the individuals fixed and no auxiliary stock, shared
instructions can be followed along each possible history. For a bounded run we
need only the histories through the budget.

Apply the
[single-sign lemma](../relationships/the_costs_of_construction_execution_and_verification.md#41-one-family-of-drawings-for-a-finite-list-of-questions)
once to the entire list. It gives one permitted configuration for each pattern.
On these configurations each listed answer is a fixed function of one sign,
possibly a constant function. Replace each read by a read of that sign and
follow the prescribed branch. We preserve the reports, the continuation chosen
and the number of reads. The same configurations work on both sides of the
handoff.

On **each** such pattern the first Observer must read at least $n$ signs. If one
went unread, flipping it would preserve the whole path and reverse oddness. The
chosen continuation therefore answers correctly with at most $b-n$ further
reads. Do this for every pattern. The resulting $k$ sets cover them all.

### 4.4 Why every cover gives a solution

Ask all $n$ individuals which anchor they favor. At each leaf of this finite
tree put the correct oddness report and a branch to one continuation covering
the pattern. The $n$ paid answers take us to the leaf. No step searches the
cover at run time. The chosen readers succeed on every realization of the
pattern because they use only the individual preferences.

This accounts for the selection work even if the first prescription is very
large. Section 6 counts a complete listing for a particular task.

## 5. How many reads can we save?

### 5.1 Count the different lists of reports

Suppose $M$ patterns require pairwise different vectors of answers. A solution
using $b$ reads in all must satisfy

$$
M\leq k\,2^{b-n}.
$$

Here is a direct way to see the binary count. In any continuation that covers a
pattern, some readers start by giving a fixed report and the rest start by
asking a question. The second group has at most $b-n$ members. Each member must
pay for its first read even if its report takes many more. Only these readers
can vary their reports. Thus the continuation covers at most $2^{b-n}$ different
vectors. Now count across continuations.

### 5.2 Ask for every preference

In §1, reader $i$ is responsible for the preference of individual $i$. Every
pattern needs a different vector of reports. **The complete test for a budget**
is

$$
b\geq n,\qquad k\,2^{b-n}\geq 2^n .
$$

Section 5.1 proves necessity. To see sufficiency, allow $r$ rereads, using
$r=b-n$ up to a maximum of $n$. Put $h=n-r$. The inequalities give at least
$2^h$ entries. After the first scan, choose the entry for the first $h$
preferences. Each of the first $h$ readers receives a fixed correct report. Each
of the other readers asks its own individual. This spends $n+r$ reads.

In particular, with $k=2^h$ the least worst work is

$$
W^*=\max(n,2n-h).
$$

For eight individuals and twelve reads, four reads remain after the first
report. A single continuation can cover at most sixteen of the 256 patterns.
Fifteen continuations fail. Sixteen suffice. Spending only eleven reads would
fail even with sixteen continuations.

### 5.3 Why counting reports alone can miss the cost

Keep only one continuation and ask for one later report. If we ask for the
preference of the first individual, $n+1$ reads suffice. If we ask for oddness
once again, exactly $2n$ reads are necessary in the worst case. The sole reader
must solve oddness afresh for every pattern. The same flip argument forces $n$
reads, and scanning twice suffices.

Each question has just two possible reports. The difference is which patterns a
single reader can handle cheaply. With two continuations, send the second
oddness question to either a fixed yes or a fixed no. The entire task then takes
$n$ reads.

### 5.4 What if we change the first question too?

Keep the later request for **every** preference. Let the first person report any
function $g$ of the pattern. Must that person still ask all $n$ questions? It
may be possible to stop early. And it might be worth continuing after learning
the answer, just to make a better choice of continuation.

Here is an exact test. Take any tree T of individual reads whose terminal
branches give both a correct first report and one of the $k$ entries. Write
$p_T(x)$ for the number of reads on pattern $x$, and $e_T(x)$ for the chosen
entry. For an entry $e$, count how many preferences have the same value on
**every** pattern sent to $e$. Call that number $d_T(e)$. We need only consider
entries that are used.

**Theorem.** A total budget $b$ is achievable exactly when there is such a tree
T for which, on every pattern $x$,

$$
p_T(x)+n-d_T(e_T(x))\leq b.
$$

To prove necessity, reduce all reads on both sides to individual reads as in
§4.3. This reduction works for any first report. Consider all patterns sent to
one entry. For each preference that varies among them, its reader has to start
with a question. Otherwise that reader would give the same fixed answer on two
patterns requiring different answers. This charges every one of the $n-d_T(e)$
reads on **each** pattern reaching the entry.

For sufficiency, at the entry give the readers of the constant preferences their
fixed reports. Have each other reader ask its own individual. The work on every
pattern is exactly the left side. The first tree includes all the work of
choosing the entry.

For example, learning that exactly one individual favors A needn't fix **which**
one. If all eight possibilities still reach the same entry, all eight readers
have to ask. What matters here is the number of individual answers determined by
the entry.

### 5.5 When can we finish without a single reread?

Record the positions read on one path of T and the answers there. In the proof
put a blank in every unread position. Any preference determined by the entry
must occur in this record. If it were missing, reversing just that one
preference would leave the whole path unchanged, including the entry.

Consequently the number $d_T(e_T(x))$ is at most the number of distinct
positions read, which is at most $p_T(x)$. The total work is at least $n$. To
reach this minimum all three counts have to agree on every path.

This gives a test involving **only the first question**. We can do both jobs in
$n$ reads if and only if the first question admits a tree of individual reads
with both properties below.

1. No individual is asked twice on a path.
2. The number of different records reached on actual inputs is at most $k$.

Indeed, at equality the positions read are exactly those determined by the
entry, with the answers it determines. Two paths leading to the same entry must
have identical records. Forgetting the entry labels gives the required tree for
the first question alone.

Conversely give each different record its own entry. Redirect each terminal
branch to that entry when writing the prescription. The readers of recorded
positions give their answers immediately. Readers of blank positions make one
read each. Each individual has been asked exactly once in all. No physical
record needs to be created.

### 5.6 Does anybody favor A?

Change the first question from oddness to whether **anyone** favors A. We still
have $n$ later readers. How many entries do we need to finish both jobs in $n$
reads?

Ask in order until somebody favors A or the list ends. The record tells us the
position of the first A, or that there was none. These $n+1$ possibilities
suffice. They are also necessary. Consider the all-B pattern and each of the $n$
patterns having just one A. On a pattern with a single A, every correct tree
must inspect that individual. Otherwise the all-B input would give the same
report. Its record therefore has an A at a position where none of the other
records can have one.

With eight individuals the difference is substantial.

| First question            | Continuations needed to finish both jobs in eight reads |
| ------------------------- | ------------------------------------------------------: |
| Does anybody favor A?     |                                                       9 |
| Do an odd number favor A? |                                                     256 |

Both first questions have just two possible answers. Both can require examining
everybody. The first permits many more of the later questions to be left
entirely to the readers.

### 5.7 How many search orders do we need?

Take just the first question of §5.6. Drop the later readers. The worst-case
minimum is $n$ reads. We could pick any one order of asking the individuals and
stop at the first A. Would we lose anything by throwing away every other
prescription?

Suppose we want an answer in one read whenever the third individual favors A. We
can do that by starting with the third. We might instead want that guarantee for
the fifth. In each case the prescription still has to be correct on every input.
We choose which guarantee we want **before** learning the preferences.

Give each pattern $x$ its own read limit $b(x)$. One prescription must meet all
these limits, on every allowed realization of each pattern. A profile is the
list of worst read counts, one per pattern.

**Theorem.** The minimal profiles are precisely those of the $n!$ orders of
asking the individuals, stopping at the first A or at the end. In particular,
for any correct read-only procedure, one of these orders does at least as well
on every pattern. This allows arbitrary finite Collection questions.

Apply the reduction of §4.3 to the procedure. The resulting individual questions
have the original read counts on one allowed drawing of each pattern. Follow the
all-B path. Every position must be read, since otherwise a sole A in a missed
position would leave the entire path unchanged. List the individuals in order of
their first appearance, discarding repetitions.

On a pattern containing an A, the reduced procedure follows the all-B path at
least until it asks an individual who favors A. By that time the new order has
reached its first A too. On the all-B pattern the new order takes exactly $n$
reads. Its cost on any pattern is the same on every drawing of that pattern. It
therefore meets every limit the original procedure met.

Could one order improve on another? Put a single A at position $i$ in the input.
The number of reads is exactly the rank of $i$ in the order, starting at one.
Across these $n$ inputs the ranks form a permutation of the same numbers.
Reducing one rank must increase another. Thus distinct orders give incomparable
profiles, and every one is minimal even against procedures asking about
Collections.

### 5.8 What can any notation save?

To keep **all** attainable choices of $b(x)$ available, we need at least $n!$
different prescriptions. Each minimal profile requires its own, and the orders
suffice. The
[general theorem on short descriptions](../representation/the_cost_of_representation.md#113-how-many-short-descriptions-suffice)
now gives the exact test for whether some one convention can keep every such
choice available within $m$ binary positions.

$$
n! \leq 2^{m+1}-1.
$$

For eight individuals there are 40,320 minimal profiles. Fourteen positions
allow only 32,767 strings, including shorter ones. Fifteen allow 65,535. So in
every notation preserving these choices at least one of them needs fifteen or
more positions. In a suitable notation they all fit within fifteen.

This is a limit on the shortest descriptions of a whole collection of
procedures. For any **one** chosen order we could give it the empty string. And
nothing here requires the Observer to determine which order to use from the
preferences. Doing that would change the task.

## 6. How long is the prescription itself?

### 6.1 Write down every successor

Return to oddness followed by all the individual reports. The entry count of §5
doesn't tell us how long a description must be. Let's choose a way of listing
the **whole** procedure and find the exact minimum length within that
convention. We include the first Observer's instructions.

Fix $n$ and the input order as part of the task. Use a table for a scan of the
$n$ preferences, one question per position in order. For any width $h\geq0$,
each level has $2^{h+1}$ instruction addresses, indexed by one binary choice and
$h$ further choices. Start at the all-zero address. On the last level the first
choice gives the oddness report and the remaining $h$ choices select one of
$2^h$ continuations. These are addresses in the written prescription. The
Observer never has to compute an address or create an individual to hold it.

Write three parts in a fixed order.

| Part    | What to write                                                     |         Binary positions |
| ------- | ----------------------------------------------------------------- | -----------------------: |
| Header  | $h$ ones and a zero                                               |                    $h+1$ |
| Scan    | For every position, address and possible answer, the next address | $n\,2^{h+1}\cdot 2(h+1)$ |
| Readers | For every continuation and reader, its reports for B and A        |      $2^h\cdot n\cdot 2$ |

If both reader reports agree, install a fixed report. Otherwise install one
ordinary read with the two fixed reports as its branches. These are the entire
instruction forms of this listing. They allow arbitrary successor tables,
including ones that merge paths, and arbitrary choices of the two reports. We
include all slots, even those no input visits. For a fixed width the listing
distinguishes every pair of different tables.

The length is

$$
L_n(h)=h+1+n\,2^h\big(4(h+1)+2\big).
$$

### 6.2 A matching minimum

**Theorem.** For $0\leq r\leq n$, the shortest such listing achieving work at
most $n+r$ has length $L_n(n-r)$.

Any table of width $h$ has only $2^h$ continuations. By §5.2 it must have
$h+r\geq n$. The displayed length is nondecreasing with width. This proves the
lower bound even if the table uses its addresses for an entirely different
purpose during the scan.

For the upper bound set $h=n-r$. Write each successor so that the first choice
reverses on A and stays the same on B. At position $i$ among the first $h$,
write the successor with choice $i$ set to the answer. Keep every other choice
unchanged. These rules specify the contents of the entries before execution.
After the scan, the first choice gives oddness and the others are exactly the
first $h$ preferences. Write the reader entries as in §5.2. This attains both
bounds.

| Individuals | Total reads allowed | Least width | Shortest table in binary positions |
| ----------: | ------------------: | ----------: | ---------------------------------: |
|           8 |                  16 |           0 |                                 49 |
|           8 |                  14 |           2 |                                451 |
|           8 |                  12 |           4 |                              2,821 |
|           8 |                  10 |           6 |                             15,367 |
|           8 |                   8 |           8 |                             77,833 |

The last number includes a great deal of repetition. A notation that lets us
specify a whole collection of successors by a rule would change the length. It
would still have to explain how the Observer reaches the right continuation. If
the choice is made during execution, count every action needed to make it.

### 6.3 What if we write the rule once?

In §6.2 we described every successor of the winning table in a few sentences.
What happens if the listing convention lets us do that too?

Keep $n$ and the input order fixed as in §6.1. Keep exactly the same tables. Use
the first binary position to choose between two forms.

- **Zero.** Follow it with any complete listing from §6.1.
- **One.** Follow it with $h$ ones and a zero, where $0\leq h\leq n$. This
  prescribes the table of §6.2 that keeps the first $h$ preferences, including
  exactly the same reader instructions.

Both forms have fixed meanings. The second gives the values of all the fields by
a single rule known in advance. No field depends on the supplied preferences.
The branches selected when we run the prescription still depend on them.

**Theorem.** With this convention the shortest listing achieving work at most
$n+r$, for $0\leq r\leq n$, has length $n-r+2$.

Either form for width $h$ uses at least $h+2$ positions, including the first
position and the width. The expanded table still needs $h\geq n-r$ by §6.2. The
second form attains equality at that width. For eight individuals and twelve
reads the six positions are 111110. Expanding them gives the table of length
2,821. Its sixteen possible continuations and its twelve reads are unchanged.

This is an instance of the
[comparison of prescription encodings](../representation/the_cost_of_representation.md#10-what-if-we-change-how-we-write-the-prescription).
Every listing within $h+2$ positions here expands to a complete listing of at
most $L_n(h)$ positions. Its width is at most $h$ and $L_n$ is increasing.
Conversely every complete listing of length $L$ fits here in $L+1$ positions.
Both translations preserve the actual table, so they preserve every joint
execution budget. For $h=n-r$ the expansion bound is sharp even if we allow the
translator to pick **any** table meeting the work bound, by §6.2.

The short form makes the particular rule of §6.2 part of the convention for all
widths. The number six depends on that choice. The requirement of at least
sixteen continuations in this example follows from §5.2 independently of both
ways of writing the table. If we ask the Observer to build the table or
interpret the short form as supplied data, we have added work that neither
listing length measures.

### 6.4 How long a listing suffices for a monotone answer?

Suppose a fixed procedure can compute a nondecreasing nonnegative integer $f(N)$
from the binary digits of $N$. How much can we save by preparing a prescription
for requests of at most $m$ digits? We still require correctness for longer
requests.

First consider words padded on the left to exactly $m$ digits. Start with the
interval from zero through $2^m-1$. Evaluate $f$ at its two ends **when writing
the prescription**. If the answers agree, return that answer throughout the
interval. Otherwise read the next digit and prepare the two halves by the same
rule. One digit chooses the half because the interval consists of all the
completions of the prefix read so far.

Put $V=f(2^m-1)-f(0)$. There are at most

$$
mV
$$

read nodes in the whole tree, with at most $m$ on any one path. At a given level
the intervals are disjoint. Each split needs an increase of at least one within
its interval. Those increases sum to at most $V$. There are $m$ levels at which
we could split. A jump of several units in one place does not require several
splits at that level.

For an unpadded input, first count the digits up to $m$ by a chain of fixed
instructions. When the input ends after $j$ digits, go directly to the
instruction reached by $m-j$ leading zeroes. If the tree would already have
returned, go to that return. Start the second scan from the original input. If
the first scan finds more than $m$ digits, use the original procedure. The
transitions for length and leading zeroes are written in advance.

Suppose $f(2^m-1)=O(m)$ and each scan uses bounded work per digit. The tree has
$O(m^2)$ instructions and the same answer can share one output routine wherever
it occurs. There are $O(m)$ such routines, each writing $O(\log(m+1))$ digits.
With explicit binary successor addresses the entire description fits in
$O(m^2\log(m+1))$ binary positions, including the length scan and a fixed
fallback. Execution through $m$ digits takes $O(m)$ work. Preparing the tree
takes at most two evaluations per node, plus the work of writing the listing.
Those evaluations can be expensive.

The
[GCD application](../gcd/the_cost_of_finding_the_gcd.md#1021-can-we-prepare-a-faster-investigator)
uses this construction for the minimum worst work through a cutoff. Its
[Lean proof](../gcd/lean/README.md) checks the tree bound and dispatch.

## 7. What have we learned about algorithms in general?

For any fixed listing convention, §2.2 tells us when a sequence of execution
requirements must eventually force larger descriptions. Section 3 bounds what
any fixed number of starts and subsequent read answers can distinguish. It
allows arbitrary sharing and repetition of instructions. Section 4 goes further
for a family of read-only tasks. There we can decide feasibility by asking what
each continuation can do on the cases assigned to it. Section 5 relates
continuations to work and shows how counting optimal search orders forces a
length bound across conventions. Section 6 measures a single implementation
under two particular conventions. The [Lean proofs](lean/README.md) check all
these bounds and construct the matching procedures.

In
[the PARTITION paper](../partition/the_cost_of_dividing_a_line.md#165-how-much-did-we-write-down)
the ratio reader can reach many different histories with just two pieces. Those
histories have only two required reports. Section 3 counts the reports we must
distinguish. Counting all the histories of that reader would give a bound on its
own listing and tell us little about another solver.

### 7.1 Open problems

1. Which rules for sharing instructions allow us to bound expansion into the
   tables of §6.1 by a polynomial in the short listing length and $n$? What does
   it cost the Observer to expand or interpret such a rule?
2. Can we compute the minimum in §5.4 without searching through first
   procedures? What properties of the first question determine the entire
   trade-off between entries and reads beyond the minimum in §5.5?
3. What if the Observer can pass on additional Entities or change the
   relationships of existing helpers? How do $F,C$ and the work of reading those
   helpers change the minimum number of continuations?
4. Can a bound on the number of required continuations at several successive
   stages force a large prescription for a task with just one final yes or no
   report? In particular, what would such a bound require for PARTITION?
