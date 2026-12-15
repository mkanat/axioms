# The Cost of Running a Program on a Computer

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

If I tell you which two points to compare, one Similarity question may settle
the matter. What if I give you a program that tells you how to find the two
points?

We give a finite procedure for executing programs using the constructions of
[Space From Reason Alone](../../space/space_from_reason_alone.md). It computes
every partial recursive function. We count the work of reading the program,
following its instructions, changing its working memory and recognizing when to
stop. We derive sequential work, parallel depth and storage from the same
execution.

We prove a linear lower bound on all three for a problem with just four input
points. It holds across all procedures using our fixed set of operations, which
excludes Change. Adding one instruction that repositions an existing point
reduces the minimum peak stock to four while leaving work and depth linear.

We also prove two results about universality. A fixed interpreter can follow
each fixed sequential procedure with bounded overhead per step under a common
storage convention. No one effective universal evaluator can have the least
work, even up to constant factors, on every program and input.

## 1. Who Found the Next Question?

I'm going to ask which of B and C is more similar to A. I get the answer B.

What do I do now?

If the instruction says to compare the winner with D, I already have everything
I need. The branch for B leads to the comparison with D.

Suppose instead that the instruction says to compare the winner with the point
named by the next instruction in a book. Where is that instruction? How do I
recognize it? How do I find the point it names?

In [The Cost of a Question](../query/the_cost_of_a_question.md) we could supply
a different decision tree for every input size. The next question was already
written at the end of each branch. That gave us lower bounds even against
somebody with the means to prepare all those trees.

Here we'll give the Observer a single finite procedure. If the book changes from
run to run, the procedure has to read it.

## 2. What Can We Charge For?

### 2.1 What the axioms give us

We can create individual Entities, distinguish them, and make Similarity
decisions. We use the finite construction convention of
[the space formalization](../../space/formalized.md). We can give the result of
a construction a name and specify another construction depending on an answer.
We never inspect the coordinates of an Entity. All the coordinates in this paper
occur in proofs.

We use the two elementary questions in the query paper. Given three distinct
individuals A, B and C, compare A's Similarity to B with its Similarity to C or
to the Collection $(A,C)$. In a drawing the distances compared are $AB$ and
either $AC$ or $AC/2$. The answer includes the possibility of a tie.

For placement use two ties. Put Y equally close to X and Z, and put X equally
close to Y and $(X,Z)$. In a drawing,

$$
2y=x+z.
$$

We can create Y given X and Z, or Z given X and Y. We'll call the first a
bisection and the second an extension. The desired place must be vacant. The
construction has to guarantee this on every permitted input or do the work of
testing for it. A failed attempt to put an Entity on an occupied point is never
a way of learning that it was there.

This computer leaves the old points in place. The instructions of §2 exclude
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
Copying a reference changes which point a role names. Changing the point itself
would also affect every other role naming it. An interpreter that reuses points
this way would need a rule for protecting the program and the data it still
needs.

These operations suffice for universality. We have to state their limits before
proving a lower bound. In particular, writing an arbitrary nested Collection
expression on one line doesn't make it a single instruction. Section 7.4
examines the effect of adding one instruction for Change.

### 2.2 One procedure for a family of tasks

A task specifies the given roles, the permitted starting arrangements and the
required result. An algorithm is one finite set of instructions that works for
the whole family. We can draw it as a graph. Each place in the graph has a fixed
instruction and a fixed outgoing edge for each possible outcome. One place is
the entrance.

A role names one existing individual. Several roles can name the same
individual. We fix the number of roles for a procedure, including its temporary
roles. An instruction names its operands by role. For example, an edge can lead
to "compare the point in role 2 with the points in roles 5 and 7." It can't lead
to "compare it with the point whose number is the value of this expression."

There is no numbering of the Entities. There is no lookup by position, no
implicit iteration over the stock and no arithmetic on names. To use a new point
later we must retain a role for it or derive a way to refer to it from what we
kept. Unbounded lists of names cannot be passed along an edge.

We allow a branch to lead back to an earlier instruction. This means repeat the
indicated finite construction if we reach that branch. Each completed run is
finite. For a partial function, an input outside its domain need never reach a
return. No step calls for the completion of an infinite process.

### 2.3 The cost convention

The axioms don't tell us the relative price of asking, creating and following
instructions. We record them separately. For a scalar measure we'll give one
unit to each dispatch of a fixed instruction, one to an identity test, one to a
Similarity decision and one to a creation.

| Instruction   | What the fixed instruction does                                 | Work units |
| ------------- | --------------------------------------------------------------- | ---------: |
| Route         | Follow an edge, optionally copying one role into another        |          1 |
| Test identity | Choose an edge by whether two roles coincide                    |          2 |
| Ask           | Choose an edge by one elementary Similarity answer              |          2 |
| Place         | Create one individual in a destination role and impose two ties |          4 |
| Return        | Finish with the result in designated roles                      |          1 |

A dispatch includes following the indicated edge. A placement writes its
destination directly. Extra copies take extra routes. The two ties are charged
even when both are specified together. A jump on its own costs a route. Ordinary
fixed control, such as remembering which of two answers was just received, is
expressed by being at one of two different places in the graph.

If $H$ is the number of dispatches, $I$ the identity tests, $Q$ all elementary
Similarity decisions including imposed ties and $C$ the new individuals, then

$$
W=H+I+Q+C.
$$

In particular a run of instructions which never asks a question can still do
work. A test with one fixed continuation for each answer needs no second
interpreter to decide where the edges go.

Every dispatch costs between one and four, so $H\leq W\leq 4H$. In fact, give
the four entries in the sum any fixed positive prices. The new total lies
between the smallest and largest prices times $W$. The same inequalities hold
along every dependency chain, hence for the maximum over chains. They survive
minimization over a common set of algorithms. Charging zero for control would
lose this argument.

This last convention matters. A **fixed instruction** has bounded operands and
bounded effects. It describes what the Observer is to do next. An arbitrary
function of the stock would fail this requirement. The axioms supply no
mechanism compelling an Observer to follow even one edge. We are counting what
it takes to carry out a specified construction.

### 2.4 What is supplied?

Specify the initial stock, the designated input roles and the output roles.
Include the size of the fixed graph and its role declarations as a separate
description cost. A book given as data is part of the initial stock if it
arrives already written. If we undertake to write it, charge the preparation.
Either way, charge every instruction used to read it.

On a family of inputs the graph is fixed once. When comparing graphs at a single
size, impose a common description budget or report description size with the
other costs. Otherwise a large store of answers could be concealed in the graph.
One possible size convention is the length of a fixed binary listing of all
instructions, role numbers and edges, with lengths written before variable
fields. Only finiteness of the set of listings under a fixed budget will matter.

The distinction between a role and a point is the one in
[Computation on a Line](../../computation/computation_on_a_line.md). This paper
permits a fixed amount of continuing control. Recovering every role after
replacing the Observer, as in
[A Computer on a Line](../../computer/computer_on_a_line.md), is an additional
task. We cannot charge that task to every computation without first requiring
it.

## 3. Work, Depth and Memory

### 3.1 Which steps depend on which?

In a sequential run the next dispatch follows the previous one. Its work is the
sum of the entries in §2.3. Its depth in the same units equals its work.

To describe independent constructions we also allow a fixed instruction to start
two specified branches, followed by a join. Charge one dispatch for the fork and
one for the join. These describe how to group finite constructions. They make no
assertion of physical simultaneity.

The branches read their designated inputs and have private working roles. Branch
arguments and returned names are passed by explicit single-role routes. Sharing
an old Entity as an operand never duplicates the Entity. Both branches must be
legal together, including freshness of all placements. They may not depend on
each other's intermediate results. An algorithm using this form must justify
that either serial order preserves the required answers. A join waits for both
branches.

For subruns A and B the bookkeeping is then

| Composition                   | Work        | Depth             |
| ----------------------------- | ----------- | ----------------- |
| A followed by B               | $W_A+W_B$   | $D_A+D_B$         |
| A and B between fork and join | $2+W_A+W_B$ | $2+\max(D_A,D_B)$ |

The first formula for parallel composition follows by carrying out both
branches. The second follows by taking the longer chain between the two common
endpoints. Induction gives $D\leq W$ and $4C\leq W$. We can always do the work
on one thread by traversing the branches in order. We are counting logical work,
with scheduling overhead outside this convention.

Unfolding a run gives a graph of individual charged actions. Split an
instruction of cost $k$ into a chain of $k$ unit actions. Put each action in the
first layer after all its predecessors. The numbers of actions in the layers sum
to $W$ and the number of layers is $D$. A thread's load is the number of actions
assigned to it under a particular schedule. Different assignments can change
that load.

For example, two independent Similarity tests with a fork and a join have work
six and depth four. Their layer sizes are $1,2,2,1$. The query paper would
record two questions in one round.

### 3.2 What has to remain in existence?

Start with $N$ individuals. These constructions never erase one. The peak number
of individual Entities is exactly

$$
M=N+C.
$$

Allowing Change would leave this identity true, since Change neither adds nor
removes an individual. It could alter how many creations a computation requires.
In particular, the proof in §7 charges a creation for every new placement. With
Change, the same individual could occupy several successive positions. That step
of the storage lower bound would no longer follow.

We also record the peak number of live role slots and control locations. A
sequential procedure with $K$ slots needs just those $K$ slots and one current
instruction. In parallel, count the slots and locations of all live branches and
suspended continuations, including the waiting join. For a chosen schedule count
them at each cut and take the maximum. Starting a branch with blank slots never
supplies it with data.

These are different resources. Forgetting the name of an individual releases a
slot. The individual continues to exist. Nor is an individual a fixed number of
bits. Our constructions have no axiom of finite spatial precision.

### 3.3 Which computer should we measure?

Hold the task and input convention fixed. Each permitted algorithm gives a
collection of costs. For a size parameter take worst cases over the inputs of
that size, specifying the schedule if it matters. To say that a cost is
sufficient we need one algorithm. To say it is necessary we have to include
every competing construction under the stated rules.

For example, fix bounds on description, depth and storage and minimize the work
among correct algorithms meeting them. If any qualify, a least integer work cost
exists for a finite input family. This says nothing about a method of finding
the algorithm. It also doesn't imply that independently minimized work, depth
and memory can be achieved together.

For bounds as the size grows we'll exhibit a single algorithm working at all
sizes. Section 7 gives a matching lower bound even if a different graph is
allowed at every size.

## 4. Can We Stop Looking Through All the Points?

In the first computation paper we could find the previous member of a word by
testing the existing points. That search can get longer as we create more
points. Is it a necessary cost of remembering a word?

### 4.1 Keep three names

Keep two endpoints L and R and a point X between them. In the proof normalize
the position of X to

$$
v=\frac{x-l}{r-l}.
$$

The empty word has $v=1/2$. Write a word with its first choice exposed. For now
call the choices 0 and 1. Put

$$
v(0w)=v(w)/2,\qquad v(1w)=(1+v(w))/2.
$$

All the values are strictly between zero and one. Ask which endpoint X is more
similar to. A tie means empty, L means 0, and R means 1.

To remove a 0, keep the left half of the interval. To remove a 1, keep the right
half. In either case X has the normalized position of the remaining word. To put
a 0 on the front, double the interval to the right. To put a 1 on the front,
double it to the left.

![A mark one quarter along a segment represents a leading zero. Keeping the left half makes the same mark central. Extending that half to the right restores the zero.](figures/interval.svg)

_Figure 1._ Reading and removing the first choice changes which endpoints we
use. The position of X relative to those endpoints carries the word.

There's a catch. We might have made the required endpoint a thousand steps ago.
We no longer have its name.

### 4.2 Seven placements with no search

Keep two more roles O and T shared by all the words. In our drawing O is zero, T
is positive, every point lies between them, and all word frames satisfy
$0\leq l<x<r<t$. Start from O and a unit point. Bisect the two for X and extend
O through the unit point for T. This gives an empty word and the required bound
in two placements. Any number of initially empty roles can refer to the same
three points.

Before changing a word, do the following.

1. Extend O through T, then O through the result. Extend the first result
   through the second. The three new marks are $2t,4t,6t$.
2. Bisect each of L, X and R with the last result. These three copies have
   coordinates $3t+l/2,3t+x/2,3t+r/2$. The relative position of the mark stays
   the same.
3. On the copies perform the one bisection or extension described in §4.1. Keep
   the resulting three roles. Use the point at $6t$ as the new T.

Why is each placement legal? The first three are successively beyond all earlier
points. The copies are distinct and lie in $[3t,7t/2)$. Apart from those copies
the entire open interval $(2t,4t)$ is vacant. Extending in either direction by
the width of the copied interval stays strictly inside this gap and outside the
copies. For removal the new midpoint differs from the copied X because we
already ruled out the empty word.

All previous decisions survive. All old frames remain usable with the new T. We
can even keep the old version of the changed word by retaining its three roles.
There is no test of the size of the stock.

### 4.3 What did that cost?

Use seven fixed temporary destinations for the placements. Finish with four
routes to install L, X, R and T. The outgoing edge of the last route goes
directly to the next instruction. A dispatch that has to remember a choice uses
a separate fixed continuation for each case.

| Operation                                 |           Work | New Entities |
| ----------------------------------------- | -------------: | -----------: |
| Inspect the first choice or detect empty  |              2 |            0 |
| Put a specified choice on the front       | $7\cdot4+4=32$ |            7 |
| Read and remove a choice                  |      $2+32=34$ |            7 |
| Try to remove a choice from an empty word |              2 |            0 |
| Save a word in three other roles          |              3 |            0 |

These prices are for this construction. In particular we have exchanged a search
for additional Entities. A procedure with a severe memory limit might prefer the
search.

A sequence of $b$ supplied choices in reverse order can be written with $32b$
work and $7b$ new points after initialization. This price covers the writes. It
must be combined with the cost of obtaining the choices if they come from
another stored word. For example, a supplied stack in reverse order takes
$34b+2$ to read through the final empty test in this implementation.

## 5. Executing the Book

### 5.1 The program is data

We now use the books of
[the computation paper](../../computation/formalized.md). A row has six words.
Each page has six left words and six right words. Find the first page whose left
words are prefixes of the corresponding row words. Remove those prefixes and put
the right words in their places. If no page fits, return the row.

We need a fixed procedure for this description. In particular, "find the first
page" will have to go.

To connect with that paper, write each of its four letters as two choices in
order, $00,01,10,11$. These give exactly the four quarter intervals in its
proof. For an alphabet of any other fixed finite size we can instead assign
distinct blocks of a fixed positive length. The inferences in §4 and the lower
bound in §7 make no use of four letters.

Keep one program word for each column. In page order write the left field, then
the right field **in reverse letter order**. In each field use 1 followed by the
two choices of a letter, and 0 for the end of the field. A seventh program word
contains one 0 for each page. This tally lets the same fixed instruction detect
the end of the book.

These seven words are part of the program. The six row words use just the two
choices per letter. We retain the seven original program frames. Working copies
need only three names each.

### 5.2 A single scan

1. Copy the seven program frames to seven working frames. Try to remove one
   tally choice. On empty, return the current row.
2. Copy the six row frames into six draft frames. Start this page on the branch
   for success.
3. Read the first left field one tag at a time, removing everything read. For a
   letter, remove the next letter from the corresponding draft. An empty draft
   or disagreement puts us on the failure branch for the rest of this page.
   Continue reading even after failure.
4. On reaching the delimiter, read the right field. Put each letter onto the
   draft as we read it, putting its second choice on first. At the next
   delimiter go on to the next column. Do this for all six.
5. On failure go back to the tally test with the advanced program frames. On
   success copy the six drafts to the row and start another scan from the
   original program frames.

The six columns use six copies of the same finite instructions. While reading a
letter we have only a fixed number of cases to distinguish. For example after a
program letter $01$, the branch for a first data choice 0 leads to a test for 1.
The other branch consumes the remaining data choice and continues in failure.
There is no call to an operation on whole words. The continuing success or
failure and the few choices in progress are encoded by which instruction we
reach. Each loop advances by a charged operation. All exit and repeat edges are
attached to the last indicated dispatch.

### 5.3 Why it computes the right thing

After $j$ left letters we have removed the first $j$ data letters, or all of
them if there were fewer. The success branch is still possible exactly if each
required letter existed and agreed, and the preceding columns succeeded. This
follows by induction on $j$. Putting the right letters on in reverse restores
their written order in front of the suffix. A failed page has changed no
original row role. The tally and the six program positions advance by one page.

Induction over the pages now proves that one scan performs exactly the first
fitting replacement or reports a stop. Every scan finishes on a well-formed
book. Induction over successful scans, including the final unsuccessful scan,
gives exactly the terminal rows of the book.

The [universality theorem](../../computation/formalized.md) supplies a fixed
book and an encoding of a program number $p$ and an argument $n$ in a row. Its
terminal row encodes $m$ precisely when the partial recursive program $p$ on $n$
returns $m$. Thus every partial recursive computation has an execution by the
instructions in §2. Both the book and the row are read by the construction
above. Neither the proof of universality nor an evaluation of the numerical
program is an instruction.

The converse holds for the numerical interface just described. From the two
initial points all marks in this execution are dyadic rationals. A finite list
of integer numerators with power-of-two denominators suffices to simulate the
constructions exactly. A simulator records the current instruction, the roles
and the occupied places. It can compare distances by integer arithmetic, and can
serialize independent branches using a stack of saved continuations. The input
preparation and output interpretation of the numerical interface are effective.
Running until return therefore defines a partial recursive function. This
argument makes no claim about presentations supplying arbitrary real numbers
with inaccessible digits as input.

### 5.4 The price of one scan

Suppose the scan examines $a$ pages containing in total $l$ left letters and $r$
right letters. Let $e$ count attempts to read a data letter when the draft is
empty. Thus $0\leq e\leq l$. The numbers of program choices removed, data
choices removed and data choices put back are respectively

$$
b=13a+3(l+r),\qquad d=2(l-e),\qquad u=2r.
$$

Each page contributes one tally choice and twelve delimiters. This accounts for
the 13. A missing letter takes one empty test. Valid data words always contain a
whole number of letters.

The exact costs of the sequential scan are

$$
\begin{aligned}
C &= 7(b+d+u),\\
W=D &= 21+18a+34(b+d)+32u+2e+s,
\end{aligned}
$$

where $s=18$ for a successful replacement and $s=3$ for the final empty tally
test and return. The first 21 copies restore the program positions. Each page
needs 18 copies for the draft. Success needs 18 more to install it. No rollback
of the stock occurs on failure.

For example take a single page replacing one specified letter by one other
letter in the first column. Leave all other fields empty. On a matching
one-letter row, $a=l=r=1$, $e=0$, $b=19$, $d=u=2$. The scan costs 835 units of
work and creates 161 individuals. If the new letter differs from the required
letter, the next scan still reads that whole page before stopping. It costs 820
and creates another 161. The whole run after loading costs 1,655 and adds 322
individuals.

For a run add the scan costs, including the final check. Add preparation if it
is part of the task. From the formulas,

$$
7b\leq C\leq14b,\qquad 34b\leq W\leq39+68b.
$$

For a fixed book, $b$ is bounded by the combined length of its seven program
words. Consequently $k$ successful replacements and a stop take $\Theta(k+1)$
work after loading, with constants depending on the book.

We can use 87 role slots throughout execution. The original and working programs
use 14 frames, the row and draft use 12, and each frame takes three slots. Add
O, T and the seven temporary destinations. The peak stock is the initial stock
plus the sum of the creation counts. None of these estimates assumes a bound on
how many replacements the numerical program will require.

## 6. How Much of the Cost Belongs to the Computer?

### 6.1 Changing the representation

If we replace each letter by a block of $j$ choices, reading or writing a letter
uses at most $j$ stack operations. A finite controller can remember the part of
a block read so far. Conversely a fixed code can be translated block by block,
charging the reads and writes. With the same letter operations and fixed
alphabets this changes their costs by at most constant factors. The constants
needn't be small.

That argument gives no license to charge a scan of the whole stock for each
stack operation. The stock can grow without bound while the alphabet stays
fixed. Section 4 shows exactly how to avoid such a scan.

### 6.2 A single reader for different procedures

Can one fixed graph run other graphs while paying for every instruction it
reads? Here is a positive result with explicit conditions.

Fix $K$. Consider all sequential graphs of §2 with at most $K$ roles, whose
input includes O and a unit point and whose entire construction stays on the
nonnegative ray. The initial guest stock is on that ray. Allow the interpreter
its own working roles and the opposite ray for its program and scratch space.
The output consists of designated guest roles, with extra scratch points
allowed.

There is one interpreter for this class and a constant $c_K$ such that a guest
graph with a listing of $L$ choices and execution work $W$ can be run in at most

$$
c_K(1+L)(1+W)
$$

work, including writing a supplied listing in reverse order. If the listing is
already present we can omit its preparation. The graph of the interpreter is
independent of the guest listing.

To see this, extend the unit point through O. Use the resulting side of O to
prepare §4 with the orientation reversed. The guest and interpreter can share O.
Every other interpreter placement stays strictly on its own side. Thus no
bookkeeping point can occupy a place the guest is entitled to create.

List instructions in some order, entrance first. Use fixed-width tags for the
operation and operands. Since $K$ is fixed, the interpreter can branch on each
operand choice in finite control. For each possible outcome write its target as
a unary count of preceding instructions, terminated by a zero. An instruction
has at most three targets. Give every instruction an end marker using an
unambiguous field format. This defines the length $L$ used above.

Save the start of the listing. At the current instruction read the tag and
operands. Perform the indicated guest operation, branching directly to the
corresponding target field, scanning past any earlier fields. To follow the
target, start a second cursor at the saved beginning. For each unary mark, skip
one complete instruction with the second cursor. At the terminating zero use
that cursor as the next instruction. The two cursors are independent copies of
three roles. The program is preserved.

Each cursor consumes at most $L$ choices per dispatch. Skipping an instruction
scans each field once. There is bounded fixed control per choice and per guest
dispatch. The table in §4.3 proves the asserted bound. Induction on dispatches
gives exactly the guest's roles and decisions on its side of O, so stopping and
nontermination agree.

For each **fixed** guest this is constant overhead per step regardless of the
size of its input. For sufficiently large fixed $K$ the class already includes
the sequential universal construction in §5. The result doesn't charge a rescan
of the guest's growing memory.

The qualifications matter. The factor depends on the listing. The interpreter
can create new scratch points even when the guest makes none. This simulation
preserves the order of sequential work for a fixed graph. It supplies no
corresponding constant-factor guarantee for peak stock or parallel depth of
arbitrary parallel algorithms.

### 6.3 When does changing the computer preserve a minimum?

Suppose we have two ways of carrying out the same tasks. Each procedure in the
first can be translated once, for all inputs, into the second. Suppose each
instruction expands to at most $a$ work with the same effects, including any
bookkeeping, and startup and return together add at most $b$. Require the same
input and output convention. Any role, description or storage limits in force
must also be met.

Replacing one dispatch at a time gives $W_2\leq aW_1+b$ for the translated run,
since the original paid at least one per dispatch. Taking worst cases and then
minimizing preserves the inequality when $a,b$ are common to the class. A
translation back with the same kind of bound gives agreement up to constant
factors and additive constants. For depth we additionally need bounded expansion
along each chain without introducing new dependencies between independent
branches. For storage we need a bound on the total extra stock and live roles.

The factor in §6.2 is common if we bound the listing length. With unrestricted
listings it depends on the individual procedure. This is why a simulation that
proves universality can still be inadequate for a claim about minimum cost.

## 7. The Cost of Reading the Last Choice

The previous sections gave prices for particular ways of storing and reading
information. Here we can let a competing algorithm change everything about the
implementation, keeping only the input, the permitted operations and the
required answer.

### 7.1 A question about four points

Here is a task we can give to every procedure in §2. Start with exactly four
individuals, in roles O, X, R and T. In a drawing their positions are $0,x,1,2$.
The frame O, X, R represents one of the words

$$
00\ldots00 \qquad\text{or}\qquad 00\ldots01
$$

of length $n\geq1$. Report which of two fixed answers is correct. For example,
return O for the first word and R for the second. No preparation history, scale
subdivisions or other landmarks are given. Both arrangements are possible by the
converse of the space theorem. We charge from this supplied stage. Size here is
the length of the encoded word, even though the initial stock is always four.

The values in the two cases are

$$
x_0=2^{-(n+1)},\qquad x_1=3\cdot 2^{-(n+1)}.
$$

One procedure for all $n$ removes leading zeros until it finds a 1 or the empty
word. By §4 it takes at most $34n+2$ work for the tests and removals, then a
bounded return cost. It adds at most $7n$ individuals. Thus work, depth and peak
stock are all $O(n)$.

Could we recognize the answer in one step by choosing a more ingenious
construction? Could a large number of independent constructions help?

### 7.2 How finely can a construction distinguish two inputs?

Follow any one branch of a proposed procedure. Give input points level zero and
each placement level one more than the greater level of its two operands. A
route preserves the level of the name it copies. For every point of level at
most $h$, its coordinate has the form

$$
\frac{a x+b}{2^h},\qquad a,b\text{ integers},\qquad |a|\leq 6^h.
$$

The claim holds at zero. For the next level write the old numerators over the
common denominator $2^h$. Keeping an old point doubles its numerator. A
bisection adds two numerators. An extension through the second point gives four
times its numerator minus twice the first. This proves the bound by induction.
It is independent of the number of points at the same level.

For a question on coordinates $A,B,C$, the comparison is between $|m(A-B)|$ and
$|A-C|$ with $m=1$ or $2$. The sign of the difference of their squares is
determined by the signs of the two factors

$$
m(A-B)-(A-C),\qquad m(A-B)+(A-C).
$$

After clearing the common denominator, each factor has the form $u x+v$ with
$|u|\leq 6^{h+1}$ and $v$ an integer. The same bound covers identity by
subtracting two coordinates.

If $6^{h+1} x_1<1$, neither factor can change sign between the two inputs. For
nonzero $v$, the perturbation has magnitude less than one. For $v=0$, both
inputs are strictly positive, so the sign is just that of $u$. This includes
equality.

### 7.3 A lower bound for the procedures of §2

Consider the first differing branch on the two inputs. Up to it the same
instructions have run with the same roles, so the expressions for the
corresponding points are the same. This reasoning also works in parallel by
following any common ordering of the preceding actions consistent with their
dependencies. Freshness is a precondition. There is no extra branch that reports
a collision.

A differing branch must exist because the required answers are different fixed
roles. If its deepest operand has level $h$, §7.2 gives

$$
6^{h+1}\cdot 3\geq 2^{n+1},\qquad
h\geq\frac{n+1-\log_2 3}{\log_2 6}-1.
$$

There must be a chain of at least $h$ dependent placements. It costs at least
$4h$ work, at least $4h$ depth and at least $h$ additional individuals.
Combining the bounds, the minimum worst-case sequential work, parallel depth and
peak stock are each $\Theta(n)$. The same procedure attains all three orders.

This lower bound allows unlimited fixed control and any number of independent
questions on the available points. It applies even to a procedure written
specially for this $n$. Its force comes from what can be constructed starting
with the given four points. Supplying a fifth point already at $2^{-n}$ would
make a single ordinary question at O sufficient.

### 7.4 What changes if we can reuse a point?

Keep the task and input of §7.1. Add one instruction to §2. Instead of creating
a point at a specified midpoint or extension, we may put an existing point there
by Change. Leave every other point fixed. Charge one dispatch, two imposed ties
and one update. The new place must still be vacant.

Here is a procedure using only the four individuals given. O and R remain fixed.
Start with X as the current point and T as the spare.

1. Ask which of O and R the current point favors.
2. On a tie return O. If it favors R return R.
3. Otherwise change the spare so that the current point is the midpoint of O and
   the spare. Continue at step 1 with their roles reversed.

For example, the two inputs for $n=3$ behave as follows. Each entry is the
position of the point being tested.

| Input | Successive tests      | Answer |
| ----- | --------------------- | ------ |
| 000   | $1/16, 1/8, 1/4, 1/2$ | O      |
| 001   | $3/16, 3/8, 3/4$      | R      |

Suppose the current position is $y$. We only extend when $0<y<1/2$. The new
position $2y$ is strictly between $y$ and 1. The spare is initially at 2 and
subsequently behind the current point. Thus the target is vacant. The two ties
force it, and the converse of the representation theorem gives a legal Change.
The roles reverse by going to the other copy of the test in the fixed graph.
Neither copy needs to find a point by its coordinates.

Starting at $x_0$ we double $n$ times to reach $1/2$. Starting at $x_1$ we
double $n-1$ times to reach $3/4$. In each case every earlier test favors O.
After $d$ doublings we have paid for $d+1$ questions, $d$ updates with their
ties and one return. With dispatch included, the work is $2(d+1)+4d+1=6d+3$. The
peak stock is exactly four, the minimum possible given the input.

Even if all four input points must remain fixed, two new individuals suffice.
Extend R through T to make a spare at 3, then extend T through that spare to
make another at 4. Use X for the first test. If an extension is needed, write
its result to the first spare and alternate between the two spares thereafter.
The original X remains behind the current point. The same vacancy argument
applies, with both spares initially beyond R.

The level argument in §7.2 still applies to the new instruction. Track the level
of each successive position of a point. Each new position is still a midpoint or
an extension of two existing positions. A test that uses it must wait for the
placement. Thus work and depth still have linear lower bounds for this enlarged
instruction set. Peak stock has fallen from $\Theta(n)$ to $\Theta(1)$. The
argument makes no claim about other ways of specifying Change.

## 8. Is There a Fastest Universal Computer?

There is a quantifier in §6 worth looking at closely. We picked a guest and
bounded the cost of following its instructions. What if we only care about
producing its answer? Could we build one evaluator which always achieves the
least work for that, up to a constant factor?

### 8.1 A common specification

Fix the program numbering of
[the computation proof](../../computation/lean/ReasonComputation/Universal.lean).
Use the fixed universal book there, written as in §5, and its input row for
$p,n$. All evaluators get the same prepared input and must return the designated
encoding of the numerical answer, with arbitrary scratch permitted. They must
have no return on an undefined input. No evaluator is required to reproduce an
internal trace. Use one effective preparation from the two seeds, writing the
thirteen words in fixed order by §4. Retain the initial empty frame as well as O
and the current T. The required output is the value of the six returned frames.
Their absolute positions are immaterial.

The third word of the input row starts with the binary numeral for $p$ followed
by a separator, before the numeral for $n$. The encoding uses a fixed block for
each symbol. Thus testing for one **fixed** program number takes bounded work
independent of $n$. Save the input roles and read only through that fixed prefix
or the first mismatch. The separator excludes longer numerals. We can still use
the original frames with the advanced T.

Consider any correct effective universal evaluator U and any total computable
work budget $g(n)$. There is a single program $p$ returning zero for every $n$
such that U takes more than $g(n)$ work on $(p,n)$ for **every** $n$. The
program can depend on U and on the budget.

### 8.2 The proof

For a proposed program number $e$ and input $n$, simulate U on $(e,n)$ for at
most $g(n)$ work. Return zero if it hasn't returned. If it has returned $m$,
return $m+1$. Call this total computable rule $F(e,n)$.

This is a simulation in the proof. The input encoding is effective, each
dispatch costs at least one, and a finite execution can be simulated as in §5.3.
In particular we don't have to decide whether a computation that ran out of
budget will ever stop.

There is a program number $p$ whose value on $n$ is $F(p,n)$. Here is the
self-reference argument. Let $s(a,b)$ form the code of the one-argument program
obtained by fixing the first argument of program $a$ to $b$. The
[code library used in the computation proof](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/PartrecCode.lean)
implements this by `curry`. Take an index $a$ for the two-argument program
$(z,n)\mapsto F(s(z,z),n)$ and put $p=s(a,a)$. Substitution proves the claim.

If U returned $m$ within budget on $(p,n)$, correctness would make the answer
$m$, while the defining program gives $m+1$. Therefore U doesn't return within
budget. The program then gives zero, so U must eventually return zero. This
holds for every $n$.

### 8.3 Another evaluator

Build V with a fixed test for that particular $p$. On a match, prepare the fixed
output row for zero and return. Otherwise use the ordinary reader of §5 on the
saved input. Both branches are correct. V is still universal and its work on
$(p,n)$ is bounded independently of $n$.

Take $g(n)=n$ for a ratio that exceeds every constant. Even adding the fixed
descriptions of U and V to their costs cannot remove the gap. If input loading
is charged, choose a computable budget growing faster than that common loading
cost, for example $(n+1)(1+L(n))$ with $L(n)$ bounding preparation for this
fixed program. To avoid depending on $p$ in advance, use the maximum preparation
cost over all program numbers at most $n$. It includes $p$ for all sufficiently
large $n$.

Thus no effective universal evaluator is within a constant factor of every other
correct evaluator on every program and input. This is a statement about the same
program numbers and the same answers. It does not say every individual problem
lacks an optimal algorithm, or that one cannot efficiently follow a given
procedure.

## 9. What Have We Established?

A fixed reader can execute a universal book. We can count every dispatch,
including the work of finding the next instruction. This gives an upper bound. A
necessary cost requires a proof over competing procedures, as in §7.

For that task, Change reduces the minimum peak stock from $\Theta(n)$ to four.
It leaves the orders of work and depth intact. The operations we permit matter
even when both sets of operations suffice for universal computation.

The [Lean proofs](lean/README.md) check placement histories and stock growth,
the seven-placement operations and their encoding, the reader's agreement with
the book semantics, scan costs, the depth inequality for trees of tests and the
fixed-point argument for sound bounded simulations. For §7.4 they check the
comparisons, the vacant positions and the number of updates.

The translation of loops into instructions, their visit counts, the graph
interpreter, the reduction of general procedures to trees of tests and the
competing evaluator are proved in the text.
