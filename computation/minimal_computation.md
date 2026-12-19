# How Little Do We Need to Compute?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 18, 2026. Revised December 19, 2026._

## Abstract

What must survive from one step of a computation to the next? We give two
answers using the axioms of
[Space From Reason Alone](../space/space_from_reason_alone.md). Both let the
Observer perform any computation a Turing machine can perform.

In Part I the universe has just three individual Entities. The Observer passes
on an instruction and four references to Collections. Together they implement a
Minsky two-counter machine. We show how to increase and decrease either count by
forming new Collections, and prove a lower bound of four references for a
specified class of implementations.

In Part II the Observer passes on no references or instruction. Instead, the
Observer creates one individual for each step of a binary Turing machine. A new
Observer can recover the bits the machine has read, in order, by comparing
individuals alone. We show how a finite control with two reading heads can use
that history to determine the next bit, and why one head cannot suffice under
the same rules.

## Part I. Computing with three individuals

### 1. What would the Observer have to remember?

Let A, B and C be the only individual Entities. The Observer considers

$$
 (A,B),\qquad ((A,B),B).
$$

What is different about the universe now? We still have A, B and C. We could
have asked about either Collection before. We can ask about both of them now.
How could anyone tell which one the Observer considered last?

[Persistence of Truth](../space/space_from_reason_alone.md#22-the-nature-of-truth)
says that a decision remains true unless the Observer cancels it. It gives us no
question whose answer is “the last Collection I considered.”

There is something we **can** do. In the second expression we have used the
result of the first construction as a member of another Collection.
[Collection](../space/space_from_reason_alone.md#7-collection) expressly allows
this. How much computation can we express by using the results of one
construction in the next?

#### 1.1 What counts as memory?

Here is a test. Suppose two calculations have reached the same instruction. Give
them the same remaining instructions and the same further input. If they can
give different answers, or one can finish while the other never does, some
distinction between them must still be available. We count that distinction as
memory. The test concerns what a continuation can observe. Two descriptions of
the same Collection need not store two different values.

For example, suppose a count could be any of $0,1,\ldots,N$. Repeatedly ask
whether it is zero and decrease it by one whenever it is positive. For $i<j$,
after $i$ decreases the next answer distinguishes $i$ from $j$. Thus the
construction must have at least $N+1$ distinguishable cases at the start of that
test. Calling the whole input “one reference” would do nothing to reduce this
requirement.

#### 1.2 What passes from one step to the next?

First hold the stock of individuals fixed. At an instruction boundary the entire
current application of our rule has the form

$$
 q(X,Y,U,V).
$$

Here $q$ names one instruction in a fixed finite list. Each argument denotes a
current participant. X and Y serve as common standards. U represents the first
count relative to them and V represents the second. Two positions may refer to
the same participant. The positions belong to the rule. The Collection $(A,B)$
itself has no first and second member.

We will call the use of a participant in one of these positions a **reference**.
To keep a reference means to use that participant again in the next expression.
To replace it means to supply a different participant there. We give no
instruction for examining a description, testing identity, trying an illegal
pairing or consulting a previous application. Each step uses only permitted
Collection formations and Similarity decisions. No further individual is
created.

The choice of $q$ carries a finite amount of information for a fixed program.
The four arguments together can carry unbounded information. Intermediate
Collections and the answer to a question are needed while forming the next
application. Each instruction specifies a bounded number of outer pairings and
questions. Expanding the arguments inside one question can take arbitrarily much
work. The program is supplied as a rule. We do not ask the Observer to recover
it from A, B and C.

There are two claims to distinguish here.

- **A finite construction.** Substitute the expressions for the current
  participants wherever the next instruction uses them. Section 3.2 shows how to
  expand any fixed finite number of steps this way. Every resulting question is
  about existing individuals and their Collections.
- **Continuing a calculation.** To apply the rule again, one must have its
  current application, including which instruction to apply. This is the working
  memory of the machine we define. The space axioms give no automatic way to
  supply it again once it is lost.

For instance, supplying $(A,B)$ as an argument lets us form $((A,B),B)$. Merely
knowing that A and B exist leaves open which Collection we were supposed to use.

#### 1.3 What should the rule accomplish?

| Instruction | Effect on the count                                                                          |
| ----------- | -------------------------------------------------------------------------------------------- |
| Add         | Increase the specified count by one and go to a specified instruction.                       |
| Take        | If the count is zero, go to one instruction. Otherwise decrease it by one and go to another. |
| Stop        | Return the two counts.                                                                       |

There are two counts and a fixed finite list of instructions. For example,
repeat Take on the first count until it is zero, adding twice to the second
after each successful take. Starting with two and zero, the counts at successive
visits to Take are $(2,0)$, $(1,2)$ and $(0,4)$. The machine never asks whether
either count is two.

These are specifications. We must still show how to perform Add and Take with
the decisions allowed by the space axioms.

### 2. A question with a known answer

We use [Space From Reason Alone](../space/space_from_reason_alone.md),
particularly §§26–34. Write $(X,Y)$ for the Collection of two distinct
participants. A Similarity question needs three distinct participants with three
different individual representatives, one from each participant. Two
participants are **distinguishable** if they give different answers about the
same alternatives.

Let X and Y be distinct participants. Suppose all three individuals contribute
to Y. Form two Collections.

$$
 P=(X,Y),\qquad Z=(P,Y).
$$

Suppose X is more similar to P than to Y. Section 3.1 shows how to find such an
X and Y. In the
[notation of the space paper](../space/space_from_reason_alone.md#52-a-syntax-for-similarity),
we have

$$
 P\leftarrow X\mathrel{-}Y.
$$

Now ask the same question about Z. Since Z is the Collection of P and Y,
**Balance** gives

$$
 P\mathrel{-}Z\mathrel{-}Y.
$$

What about the Collection of X and Z? One member is more similar to P. The other
is equally similar to both. By **Agreement**,

$$
 P\leftarrow (X,Z)\mathrel{-}Y.
$$

Thus X and Z are distinguishable. So are $(X,Z)$ and Z. We will use both facts.

#### 2.1 How to store a count

Keep references to X, Y and a third participant U. For zero, let U be Z. To
increase the count by one, form $(X,U)$ and then $((X,U),U)$. Use this last
Collection as the new U. Leave X and Y alone.

For example, starting at zero we get $U=((X,Z),Z)$. We just saw that $(X,Z)$ is
more similar to P than to Y. Z is equally similar to both. Apply Agreement once
more. U is more similar to P than to Y. We can already tell one from zero.

For now consider only the first count. Here is its rule for Take. Form P and Z
from the current X and Y. Ask whether U is more similar to P, more similar to Y,
or equally similar to both.

| Similarity decision         | What the Observer does                                                         |
| --------------------------- | ------------------------------------------------------------------------------ |
| $P\mathrel{-}U\mathrel{-}Y$ | Keep all three references. Follow the instruction for zero.                    |
| $P\leftarrow U\mathrel{-}Y$ | Use Z as the new Y. Keep X and U. Follow the instruction for a positive count. |

U cannot be more similar to Y than to P. To see why replacing Y decreases the
count, abbreviate the two successive Collection formations by

$$
 D_X(T)=((X,T),T).
$$

Then $Z=D_X(Y)$. Write $D$ for $D_X$ and $D^2(Y)$ for $D(D(Y))$, and so on.
Start at two and perform Take twice.

| Count | Participant used as Y | Participant used as U |
| ----- | --------------------- | --------------------- |
| Two   | $Y$                   | $D^3(Y)$              |
| One   | $D(Y)$                | $D^3(Y)$              |
| Zero  | $D^2(Y)$              | $D^3(Y)$              |

In the last row, forming $D$ of the current Y gives exactly U. That is the
condition we started with for zero. **The same Collection U has served for two,
one and zero.** The count depends on the relationship among all three
participants.

#### 2.2 Why every step is legal

**Invariant.** For count $n$ we have $U=D_X^{n+1}(Y)$. X is more similar to
$(X,Y)$ than to Y, and all three individuals contribute to Y.

In the proof, list the contributions of A, B and C to each participant. For
instance A has list $(1,0,0)$ and $(A,B)$ has list $(1/2,1/2,0)$. By **Equal
Contribution** forming a Collection averages the lists of its members. By
**Uniqueness of Collections** equal lists identify the same participant.

Let $x,y$ be the lists for X and Y. Give each participant formed from them the
label $t$ when its list is $(1-t)x+ty$. The labels of X and Y are respectively 0
and 1. Pairing averages the labels. Different labels give different lists since
$x$ and $y$ differ somewhere. The Observer never has to determine a label.

Thus P has label $1/2$, Z has $3/4$, and $D_X$ multiplies a label by $3/4$.
Every pairing in the iteration has unequal members. Every positive label here
includes all three individuals. The subjects in the Similarity questions, apart
from X itself, have labels

$$
 (3/4)^j \quad\text{or}\quad (3/4)^j/2,\qquad j\ge 1.
$$

None is 1 or $1/2$, by the factor of 3 in the numerator. The alternatives P and
Y each receive contributions from all three individuals, so any representative
for the subject leaves two others available. This checks Participation even in
the intermediate uses of Agreement. Simply halving instead of using $D_X$ would
put the first half of Y at P itself.

At zero U is equally similar to P and Y by Balance. If U is equally similar to
both or more similar to P, Agreement makes $(X,U)$ more similar to P, since X is
more similar to P. Applying Agreement again gives the same answer for
$((X,U),U)$. By induction every positive count therefore gives the second answer
in the table.

When the count is positive, replace Y by Z. Since X and Z are distinguishable,
**Affinity** makes X more similar to $(X,Z)$ than to Z. This is exactly the
Similarity decision we need for the new Y. Since $Z=D_X(Y)$, we have
$U=D_X^n(Z)$. The count has decreased by one.

#### 2.3 Can we use the same X and Y for both counts?

If we used the construction twice independently we would need six references.
Sharing X seems easy. Sharing Y looks dangerous. We just decreased a count by
changing Y. What would happen to the other count?

Write $D$ for $D_X$. Let the counts be $a,b$, so that

$$
 U=D^{a+1}(Y),\qquad V=D^{b+1}(Y).
$$

To decrease the first count when it is positive, use $D(Y)$ in place of Y and
**also** use $D(V)$ in place of V. Leave U alone. Relative to the new Y we have

$$
 U=D^a(D(Y)),\qquad D(V)=D^{b+1}(D(Y)).
$$

The first count is now $a-1$ and the second is still $b$. This works even when
$b=0$. We never try to form $(U,V)$, so equal counts are harmless.

For example, start at two and zero. All the expressions below use the original Y
on the right.

| Counts  | Second standard | First count argument | Second count argument |
| ------- | --------------- | -------------------- | --------------------- |
| $(2,0)$ | $Y$             | $D^3(Y)$             | $D(Y)$                |
| $(1,0)$ | $D(Y)$          | $D^3(Y)$             | $D^2(Y)$              |
| $(0,0)$ | $D^2(Y)$        | $D^3(Y)$             | $D^3(Y)$              |

#### 2.4 Do we need separate operations for adding and subtracting?

Look at the three columns of participants. In each column the only change we
ever made was to replace a participant T by

$$
 D_X(T)=((X,T),T).
$$

Call this replacement **advance**. Advancing U increases the first count.
Advancing V increases the second. Advancing Y decreases both counts when both
are positive. Thus we can do all our work by advancing one argument at a time.
We need never move backwards through a construction.

We can use a single form of instruction for every step except Stop. Specify
which of U and V to test, which of Y, U and V to advance, and where to go for
each answer. Ask the question of Section 2.1 before advancing the specified
argument. The advance is the same for either answer. If the destinations agree,
omit the question.

- **Add to the first count.** Advance U unconditionally.
- **Take from the first count.** Test U and advance V. For a positive answer
  advance Y next. For zero advance U and then Y. In this last case both counts
  have increased by one before the advance of Y, so both return to their
  original values. Continue at the destination for the answer obtained.
- Exchange U and V for the other count.

Every intermediate state is legal. In particular we advance Y only when both
counts are positive. We could save work on the zero branch by allowing a test
without any advance. The point of this version is that a single kind of
substitution suffices. The arguments and destinations of an instruction still
matter.

#### 2.5 Which machine have we built?

At the level of Add, Take and Stop this is a **Minsky two-counter machine**. In
the formulation of
[Nielsen and Sunesen, Appendix B](https://www.brics.dk/RS/95/55/BRICS-RS-95-55.pdf#page=30),
Add is their type I instruction, Take is type II and Stop is HALT. We can give
all stops one label. The choice of destinations matters. Both branches of Take
can name any instruction, as can Add.
[Dudenhefner, Sections 1–2](https://drops.dagstuhl.de/storage/00lipics/lipics-vol228-fscd2022/LIPIcs.FSCD.2022.16/LIPIcs.FSCD.2022.16.pdf#page=2)
explains how restrictions on jumps can change what two counters can do.

To see the exact correspondence, pause between instructions. Keep the
instruction label $q$ and replace the four arguments by the counts they
represent. The table in Section 2.3 shows three different representations of
zero in the second count. All give the same answer to Take on that count. More
generally, Section 2.3 gives precisely the prescribed successor of $(q,a,b)$ for
every representation, and every pair of counts can be prepared. Once we identify
representations with the same label and counts, the two machines have identical
transitions. At the finer scale of Section 2.4 a single Take takes two or three
advances.

Equivalently, give each of two stacks just one possible letter. Pushing is Add.
Trying to pop is Take, with a separate destination for an empty stack. Length
now tells us everything about each stack. With two letters, stacks of the same
length could give different answers on the very next pop.

### 3. Can we discard every standard?

So far X has stayed put. To replace it too, make the following simultaneous
substitution, using the old references on every right hand side.

$$
 X'=(X,Z),\qquad Y'=Z,\qquad U'=(((U,Y),U),P).
$$

X' is more similar to P than to Y, and Y' is equally similar to both. Thus they
are distinguishable. By Affinity, X' is more similar to $(X',Y')$ than to Y'.
All three individuals contribute to both Collections.

Using the labels of Section 2, X' and Y' have labels $3/8$ and $3/4$. The label
of U' is

$$
 \frac{3}{8}+\frac{3}{8}u
$$

for old label $u$. This is the same substitution applied to all three labels. It
preserves averages and therefore carries the whole expression $D_X^{n+1}(Y)$ to
$D_{X'}^{n+1}(Y')$. In forming U' we have $u<1$, the average of $u$ and 1
differs from $u$, and $(3u+1)/4$ could equal $1/2$ only at $u=1/3$, impossible
for a finite sequence of halvings. Even U' differs from U, since equality would
require $u=3/5$.

For the fourth argument use $V'=(((V,Y),V),P)$. The same calculation applies to
V with the same X' and Y'. We can make this simultaneous substitution after any
advance, forming P and Z from the updated X and Y. It preserves both counts.
Thus the simpler instructions of Section 2.4 can keep X, or we can do extra work
to replace every reference. The individuals still exist and contribute to the
new Collections.

#### 3.1 Starting with any three individuals

Let them be A, B and C. Make three candidates for Y by pairing each individual
with the Collection of the other two. All three individuals contribute to each
candidate. A different individual contributes half in each case.

Try each candidate with each of A and B as X. Keep the first case where X is
more similar to $(X,Y)$ than to Y. The same checks of Participation and Equal
Contribution apply to all six questions.

Why must one work? By **Separation**, A and B give different answers about some
pair of alternatives. At most two candidates can be those alternatives. The
remaining candidate can answer about them. Keep the two representatives for the
alternatives from A’s question and use A for the candidate. Its answer must
differ from at least one of the answers of A and B. Affinity now guarantees a
successful trial. The Observer never has to find the alternatives promised by
Separation.

Use Z for both U and V and apply the substitution once. All four arguments are
now Collections. To supply input counts $a,b$, nest $D_X$ another $a$ times in U
and $b$ times in V. No tally of steps taken during preparation is supplied to
the calculation.

#### 3.2 Can we eliminate the references?

Consider Add followed by Take on the first count. Omit the optional substitution
of Section 3 for this example. Replace U in the question for Take by the
expression supplied by Add. The resulting question is

$$
 \text{Is } ((X,U),U) \text{ more similar to } (X,Y)
 \text{ or to } Y \text{, or equally similar to both?}
$$

It mentions only the starting participants. It does not ask what the Observer
did earlier. By Agreement the first alternative wins. The four arguments after
Take are now

$$
 X,\qquad ((X,Y),Y),\qquad ((X,U),U),\qquad ((X,V),V).
$$

They represent the original counts even though three arguments have changed.

**Finite expansion.** For every fixed finite bound $k$, there is a finite
construction on the initial arguments that returns the stopping result if the
rule stops within $k$ steps and otherwise reports that the bound was reached.

_Proof._ At bound zero, return the arguments if the instruction is Stop.
Otherwise report the bound. For one more step, handle Stop as before. For Add
substitute the indicated Collections into the construction for the next
instruction at the smaller bound. For Take ask its Similarity question and do
the corresponding substitution in each possible branch. The replacement of all
four arguments in Section 3 is another finite substitution. The invariants prove
legality on every branch that can occur. Repeated uses of an argument can be
expanded by repeating its description. Every branch is finite. $\square$

Thus the names for intermediate results can be eliminated from any such
construction. The expanded expressions and the choice of branch still carry
information. The expansion may grow very large. It gives no fixed bound that
works for all inputs, and it supplies no instruction for recovering an
interrupted calculation.

Following
[Proof vs Construction](../space/space_from_reason_alone.md#36-proof-vs-construction),
we define a result of the rule to be the output of a **finite** expansion that
reaches Stop. Determinism makes any two successful bounds agree. If no bound
succeeds there is no result. Only the proof quantifies over all bounds. The
Observer need never complete an infinite search.

#### 3.3 How much memory do the four arguments contain?

For Add, Take and Stop, two quadruples representing the same pair of counts can
be substituted for one another. Every Take gives the same branch and every
operation leaves equal counts, by Sections 2.2–2.4. Induction gives agreement
for any continuation. Conversely repeated Take distinguishes unequal counts by
Section 1.1. Thus at a fixed instruction the two counts describe exactly the
information available through these operations, if we allow any continuation and
read the outputs as counts.

How large must the participants themselves be? Give an individual depth zero and
a Collection depth one more than the greater depth of its two member
descriptions.

**Depth bound.** If X, Y and U represent $n$, at least one of their descriptions
has depth at least $2(n+1)$. This holds after any number of the replacements in
Section 3.

_Proof._ Suppose all three depths are at most $h$. Every individual contribution
is an integer multiple of $1/2^h$, by induction on formation. Choose an
individual whose contributions $x_i,y_i$ to X and Y differ. Write $u_i$ for its
contribution to U. By Section 2.2,

$$
 4^{n+1}\,2^h(u_i-x_i)=3^{n+1}\,2^h(y_i-x_i).
$$

Both scaled differences are integers. Since the powers of 3 and 4 have no common
factor, $2^h(y_i-x_i)$ is a nonzero multiple of $4^{n+1}$. Its absolute value is
at most $2^h$. Hence $h\ge 2(n+1)$. $\square$

This measures nesting depth in the language of Collections. It is not a lower
bound on the number of bits needed to write $n$ in some other language. Section
1.1 gives the separate bound on distinguishable cases.

Even zero can require arbitrarily deep Collections in a particular run. Start at
zero and repeat the Add followed by Take of Section 3.2, leaving X fixed. After
$r$ repetitions the count is still zero but Y has become $D_X^r(Y)$ and U has
become $D_X^{r+1}(Y)$ in terms of the original Y. Apply the depth bound to the
original X and Y together with this last U. Once $2(r+1)$ exceeds the depths of
those fixed starting descriptions, U alone requires at least that depth. A
deeper Collection need not give the rule more information.

#### 3.4 Could another Observer resume with just A, B and C?

**No recovery from the unchanged universe.** Fix one lawful system of Similarity
answers on A, B and C. Use the same X, Y and V for two inputs. In one case let U
be Z and in the other let U be $D_X(Z)$. The next instruction in both cases is
Take on the first count. One must take the zero branch and the other the
positive branch.

Now withdraw the designation of U. Even give the next Observer the instruction,
X, Y and V, and access to every permissible Similarity question on the three
individuals and their Collections. Both candidates for U can be formed in both
cases. Every question has the same answer in both cases. By induction on the
decisions of any proposed recovery procedure, it makes the same choices in both
and cannot select the right branch in both.

The information lost here is **which Collection was to play the role of U**.
Even specifying all the true answers would not restore it. This argument applies
when the individuals and the answers are unchanged and no other indication of
the input is supplied. It does not exclude a construction that deliberately
records a distinction in the universe.

### 4. What can two counts compute?

We now compare two definitions of computation. On one side we have the finite
rules just constructed. On the other we have a Turing machine with a finite
table of instructions, a head and a tape blank outside a finite region. In one
step the state and the symbol under the head determine the new symbol, the
movement by at most one cell and the next state. A designated state stops the
machine.

#### 4.1 How can one count represent a sequence?

Give the symbols of a finite alphabet the digits 1 through $s$. Put $b=s+1$.
Represent the empty sequence by zero. Putting digit $d$ at the front of a
sequence represented by $k$ gives $bk+d$. Division by $b$ recovers $k$ as
quotient and $d$ as remainder. Only the empty sequence gives remainder zero on
this domain.

Use one further count, initially zero, for the following operations.

- To multiply by $b$, repeat Take until the first count is zero. For each
  successful decrease perform Add $b$ times on the spare. Transfer it back by
  following each successful Take on the spare with one Add on the first count.
  Finally add the digit.
- To divide, repeat Take on the first count, cycling through $b$ instruction
  locations. Start at location zero. On each successful Take advance one
  location and on each wrap back to zero increase the spare. When the first
  count is zero the spare holds the quotient and the location gives the
  remainder. Use a separate copy of the transfer loop for each remainder to
  preserve that choice while returning the quotient.

Here $b$ is fixed when we write the instructions. The loops terminate because
each transfer decreases its source and never replenishes it.

#### 4.2 How can two counts do the work of three?

We will need two sequences and one spare. Represent their three counts $i,j,k$
by

$$
 N=2^i 3^j 5^k
$$

in the first actual count, keeping the second at zero between simulated
instructions. Three zeros give $N=1$.

For Add on a simulated count, multiply by its prime using the multiplication
loop alone, without adding a digit. For Take, divide by that prime, leaving the
quotient in the spare and the remainder in the instruction location. If the
remainder is zero, transfer the quotient back and follow the positive branch.
Otherwise multiply the quotient back into the first count and add the remainder.
Follow the zero branch. Each prime divides the product exactly when its own
exponent is positive, since it divides neither of the other primes. These are
exactly the required changes. Every loop finishes using only Add and Take.

#### 4.3 Is this machine Turing equivalent?

**Theorem (Turing equivalence).** Under effective input and output conventions,
the finite rules of Add, Take and Stop on two counts compute exactly the partial
functions on natural numbers computed by deterministic Turing machines. Both
simulations give a finite stopping result with the same answer exactly when the
original does. This holds for any three distinct individuals in every system
satisfying the rules used in Sections 2 and 3.

Here the input convention is a total computable way of supplying the initial
counts, with a fixed starting instruction. The output convention computably
decodes the counts at Stop and must succeed on every reachable output. Neither
convention may decide whether the run should stop.

**From a Turing machine to the Observer.** Imagine looking at a tape with the
head over C.

$$
 \cdots\quad A\quad B\quad \boxed{C}\quad D\quad E\quad\cdots
$$

Keep the current symbol C and the machine state in the finite instruction list,
by giving each combination its own instruction location. Store the part to the
left as the word BA and the part to the right as DE. On either side the nearest
symbol comes first. Beyond each word all cells are blank.

Suppose the machine writes F and moves right. Put F at the front of BA. Remove D
from DE and make it the current symbol. We now have FBA on the left, D under the
head and E on the right. For a move left, interchange the roles of the two
words. If the word we are reading is empty, use a blank and leave the word
empty. A step that leaves the head in place just changes the current symbol and
state.

For an alphabet of $s$ symbols, give them digits 1 through $s$, including a
digit for the blank. Use base $s+1$ in Section 4.1. This keeps a blank inside a
word distinct from the end of the word. Two word counts and a spare suffice.
Section 4.2 packs these three counts into two using the primes 2, 3 and 5.

The example describes the general update for the two sides of the tape. By
induction the two words, extended by blanks, and the current symbol give the
exact tape relative to the head after every simulated step. Each step takes
finite work. Stop only at a halting state. To return the current symbol as part
of the output, first put it at the front of the right word. For example, with
input and output written in unary starting at the head and ending at the first
blank, we can load the input by forming the corresponding words and read the
output from that last right word. For the initial symbol, the loader can put the
entire input in the right word and let the first instruction remove its first
symbol, using blank for empty. Thus the starting instruction is fixed even for
input zero.

**From the Observer to a Turing machine.** Write the two counts $a,b$ on a tape
as

$$
 \#\,1^a\,\#\,1^b\,\#.
$$

Keep the current instruction in the finite control. For Add, insert a 1 in the
indicated block by shifting the rest of the finite record one cell right. For
Take, inspect the cell immediately after the block's opening delimiter. A
delimiter there gives the zero branch. Otherwise delete one 1 by shifting the
rest of the record one cell left and take the positive branch. Return to the
first delimiter after each operation. At Stop, return the two counts with the
agreed decoding.

Each tape operation finishes after finitely many moves. By Section 2 the two
branches agree exactly with the Observer's Similarity decisions. By Section 3
replacing the references preserves both counts, so the tape needs no record of
which Collections the Observer kept. Induction on instructions gives the same
counts and the same next instruction at every stage. This proves the converse.

#### 4.4 Can the rule itself be fixed?

Yes. To see why, number the states and symbols of the machine being simulated,
reserving zero for the stopping state and zero for the blank symbol in their
respective lists. Write each number as that many ones followed by a zero. Give
each transition a row with five entries for the old state, old symbol, new
symbol, movement and new state. The three movements have codes 0, 1 and 2. Use
separate delimiters for the table, the current state and the finite tape
segment. Flag the scanned cell.

One fixed tape procedure now suffices. Test for the stopping state. Otherwise
scan the rows, comparing their first two entries with the current state and
flagged symbol. On the matching row copy the new symbol and state into place,
move the flag as indicated, appending or prepending a blank cell if necessary,
and return to the state test.

These are finite tape instructions. To compare two fields, cross off one 1 in
each alternately, test whether both end together and restore the crossed
symbols. To copy, empty the destination and insert one 1 per crossed source 1,
then restore the source. Insertion and deletion shift the finite suffix by one
cell. Temporary versions of the delimiters identify the selected fields during
scans. Only a fixed number of flags and symbol variants is needed. On a
well-formed deterministic table with a transition for every live case, each pass
finishes and implements one step. At a stop the flagged tape supplies the
output. This proves universality on encoded machines and inputs. Section 4.3
translates this one interpreter into a single two-count rule.

#### 4.5 Could Similarity itself supply extra information?

The tape simulation never had to predict which of the six initial questions
would succeed. Every successful choice gives exactly the same arithmetic. That
is why the simulation works even if we have no general procedure for answering
arbitrary Similarity questions in the given universe.

There is a further conclusion for programs allowed to ask **other** Similarity
questions. Suppose such a program must compute the same partial function in
every permitted system, including agreement on when it stops. Then a Turing
machine can simulate it in just one permitted system.

For this proof, give A, B and C the contribution lists $(1,0,0)$, $(0,1,0)$ and
$(0,0,1)$. Average lists to form Collections. Answer each permissible question
by comparing squared distances between the lists, giving equal Similarity at
equal distances. All entries are fractions with denominators that are powers of
two. A Turing machine can therefore carry out each comparison exactly by
clearing denominators.

Here is why this system qualifies. Balance follows from averaging, and Affinity
from halving the distance to the other member. For fixed alternatives the
difference of squared distances is affine in the subject, so averaging subjects
gives Agreement, including its strict case. A and B give opposite answers about
$(A,C)$ and $(B,C)$, and renaming gives Separation for every pair. Thus the
simulation uses a system covered by the hypothesis. With effective loading and
readout, its result is the required function. This argument gives no procedure
for reproducing arbitrary answers peculiar to one specified universe.

### 5. What is actually minimal?

First consider the model with no further Creation.

**Three individuals.** With two, Participation forbids even the first question.
A deterministic finite control given only references then follows the same
branches for every input. In particular it cannot stop on one input and run
forever on another. This proves the lower bound for the whole reference model of
Section 1, even with more reference places. Giving the machine the descriptions
to inspect or an input-dependent control state changes the premise.

**Two distinguishable answers.** If the Observer always received the same
answer, the same argument about stopping would apply. Similarity allows three
answers. During execution only two occur. Even in the initial search the
Observer only needs to decide whether X is more similar to P than to Y.

**The alphabet.** A word over one letter is completely specified by its length.
Add and Take are exactly what we need to put that letter at the front or remove
it when present. With no letters the only possible word is the empty word. Thus
one letter is minimal if we insist on describing memory as words. In the
Observer's construction the entire operation of increasing the count is to form
two Collections. There is no additional Entity for a letter.

**Two counts.** For the instruction set in Section 1 even the stopping problem
for a single count is decidable. Here is a decision procedure. Record the
instructions visited at count zero. Repeating one repeats the entire
configuration. Between zeros follow the positive branches. Either we stop, reach
zero, or revisit an instruction while still positive. In the last case we know
the net change around the cycle.

If the change is nonnegative, every future pass stays positive and repeats the
same branches. If negative, continuing the simulation reaches zero after
finitely many passes since every decrement is by one. There can be only finitely
many visits to zero without a repeated instruction. This settles stopping on
every input.

If a single count sufficed for the interpreter of Section 4.4, its effective
loading and this procedure would decide whether any tape program $p$ stops on
its own numerical code. Codes can be numbered by listing finite strings by
length and then alphabetically, with malformed tables denoting a fixed stopping
program. Form the tape program that on input $p$ loops if that decision says
yes, and stops otherwise. Running it on its own index contradicts either
decision. Thus two counts are necessary and sufficient for this instruction set.

#### 5.1 Could we use just three references?

We have used four references to Collections made from three individuals. Could
we keep just three references if we chose an entirely different way of
representing the two counts?

**Theorem.** Four references are necessary and sufficient to implement the two
counts under the following conditions.

1. The implementation works on any three distinct individuals. Between
   operations the only data are the references. There are no separately supplied
   constants, access to the original individuals or persistent auxiliary state.
2. Adding one to the first count is a fixed substitution. Each new argument is
   an old argument or a fixed finite expression of Collections of the old
   arguments. No test chooses the substitution.
3. Each Take is a finite decision tree of Collection formations and Similarity
   questions with a bound independent of the counts. The tree can choose
   different substitutions on different branches.

We require both counts to take arbitrary nonnegative values and the operations
to work in any order. The instruction requesting an operation is given. No
information about preceding requests comes with it. Sections 2 and 3 give
sufficiency, even if we always include the optional change of standards. We
prove necessity in the rest of this section.

**What can three references reveal?** It suffices to consider one allowed
system. Put the three individuals at 0, 1 and 2 in a drawing. Use averages and
ordinary distances for Collections and Similarity. This is permitted by
[the space paper, §37.1](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
The drawing is for this proof only.

Let the three references have positions $x,y,z$. Subtract $x$ from all three.
All information available to the tests now depends on

$$
 v=(y-x,z-x).
$$

Multiplying both entries by the same nonzero number preserves all comparisons,
even for a negative multiplier. Call vectors related in this way the same
**direction**. Thus a direction is a line through the origin, with opposite rays
identified. The zero vector is a separate case.

Why does this describe even a complicated test? Each expression formed by
pairing has position $x$ plus a linear form in $v$, by induction on pairing. A
question compares the absolute values of two linear forms $L(v)$ and $R(v)$. Its
answer depends on the sign of

$$
 (L(v)-R(v))(L(v)+R(v)).
$$

A factor identically zero gives a permanent tie. Otherwise each factor can
vanish in only one direction. Hence a fixed finite tree has only finitely many
directions where its answers can change. Between them they are constant. This
includes later questions on each branch by substituting earlier expressions into
them. One can picture the directions as angles modulo half a turn.

Two valid inputs on the same direction must represent the same counts. Otherwise
repeated Take on a count where they differ would distinguish them. This is a
finite test for those two inputs. We never branch on whether a pair or question
is legal, so legality cannot supply an extra distinction. The same argument
applies to two zero vectors. With only two references there would be only one
nonzero direction and the zero case, already insufficient even for one arbitrary
count.

**What happens when we repeatedly add one?** By the linear form calculation the
fixed substitution acts on the differences by one real two by two matrix $M$. It
must be invertible. Otherwise after one addition every vector is zero or on the
same line, although there must still be infinitely many different pairs of
counts.

Choose one vector $v_j$ for each pair $(0,j)$. None can be zero, since adding
one would leave a zero vector unchanged. All the directions of

$$
 M^k v_j,\qquad k,j\ge 0
$$

are distinct, since they represent distinct pairs $(k,j)$.

Divide each matrix $M^k$ by the largest absolute value of its entries. The
entries lie in the interval from $-1$ to $1$. Bisect each of these four
intervals, retain a box containing infinitely many terms, and repeat. Choosing
increasing indices $k_i$ from these nested boxes gives a subsequence converging
to a matrix $H$. This is reasoning in the proof only. Its largest absolute entry
is still one. There are two cases.

**If H is invertible**, multiply each normalized matrix in the subsequence by
the inverse of its predecessor on the right. The products tend to the identity,
by the two by two inverse formula. Each is a nonzero scalar multiple of
$M^{k_{i+1}-k_i}$, using successive indices. Choose $v_j$ away from the finitely
many exceptional directions for the first Take. There are infinitely many
choices. After these positive numbers of additions the direction comes
arbitrarily close to the starting direction. Take must still report zero there,
though the first count is positive.

**If H has rank one**, its kernel contains at most one of the $v_j$ directions.
For all the others the directions of $M^{k_i}v_j$ approach the same line, the
image of H. Indeed the normalized matrices send $v_j$ to vectors tending to the
nonzero vector $Hv_j$.

Choose three such indices $j$. Each sequence can hit the limiting direction at
most once. Arbitrarily far along the subsequence, two of the three must approach
it from the same side. There are only three pairs, so one fixed pair $j<l$ does
so infinitely often. Apply Take to the second count $j+1$ times. This fixed
finite tree must distinguish $j$ from $l$ regardless of the first count. But
sufficiently near the limiting direction on that same side there is no boundary
of the tree. The answers must agree. This is the second contradiction. $\square$

#### 5.2 How far does the lower bound apply?

The proof concerns a reusable pair of counts. A machine might encode a whole
computation differently, choose its increment by a comparison, or take an
unbounded number of questions to finish a single operation. We have not excluded
universal computation with three references in that larger class. The
two-reference obstruction above still applies to finite terminating tests of
arbitrary length, since identical directions give identical answers at every
successive question.

### 6. Which axioms did the work?

For the construction on a fixed stock, the left column names the principles of
[Space From Reason Alone](../space/space_from_reason_alone.md). The right column
describes their use in a finite application of the rule.

| Resource or law                                           | Where it enters                                                                                                          |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Existence, Entities, Difference                           | The Observer and three distinct individuals. Creation supplies them if we begin with nothing.                            |
| Collection, Equal Contribution, Uniqueness of Collections | Form pairs, check distinctness and identify two ways of writing the same count. Contributions also give the depth bound. |
| Similarity, Universal Similarity, Participation           | Give one answer to each legal question. Participation sets the lower bound on individuals.                               |
| Separation                                                | Guarantees a successful start from arbitrary individuals.                                                                |
| Affinity                                                  | Turns distinguishability into the Similarity decision needed for each new X and Y.                                       |
| Balance                                                   | Makes Z equally similar to P and Y.                                                                                      |
| Agreement                                                 | Makes U more similar to P than to Y at every positive count.                                                             |

The choice of an instruction list and the assignment of participants to its
arguments are part of the computational problem we pose. Neither Persistence of
Truth nor any comparison law singles out a current application of that list.
Section 3.2 proves what can be expanded as a construction, and Section 3.4
proves why restarting requires additional information.

The construction respects No Imaginary Points and uses a single consistent
system of answers throughout. It requires no Change, extension after startup,
order of distances, Transitivity or Stability. We never reverse the order of
alternatives to infer an answer. The only uses of arithmetic on shares are in
the proof. The program itself needs no drawing, even as an intermediate
construction.

#### 6.1 Would Similarity and Collection alone do?

No, if all we know is that a question has an answer and a pair can be formed.
Let every permissible question tie, keeping the very same rules of Collection
identity. This even satisfies Agreement, Balance and Affinity, the last because
no two subjects are distinguishable. It also satisfies Transitivity and
Stability. Every input now gives the same branch history. The argument of
Section 5 therefore rules out universal computation in this system. In
particular dropping Separation from the stated laws defeats a guarantee over
**all** systems satisfying the remaining laws.

#### 6.2 Can we drop any of the four comparison laws?

**For this particular startup and reader, the four laws form an
inclusion-minimal set** relative to the formation and question rules above. We
just dealt with Separation. Here are the other three checks. Each uses three
individuals and assigns answers on the entire permissible domain. We retain the
other three laws in each check. We do not put Transitivity or Stability back in.

**Without Affinity.** Choose the two startup candidates with half shares of B
and C respectively. Tie every pair of alternatives except this one. For this
pair favor the B candidate when the subject has a larger share of B than of C,
the C candidate in the reverse case, and tie at equality.

A, B and C now give three different answers to a legal question. Agreement holds
because the difference of shares averages. Balance holds because the mean of the
two candidates has equal shares of B and C. Yet every startup trial ties. Its
alternatives have different A shares, since pairing a candidate with A increases
its A share and pairing with B decreases it. Our exceptional alternatives both
have A share $1/4$.

**Without Agreement.** Let a subject favor an alternative exactly when that
alternative is the mean of the subject and the other alternative. Tie otherwise.
Both alternatives cannot qualify, since the two mean equations would make them
equal. This gives Affinity even without checking distinguishability. Balance
holds since a mean of two distinct lists cannot at the same time have either
endpoint halfway between it and the other endpoint.

To distinguish A from B, take any candidate Y from Section 3.1 and ask about
$(A,Y)$ and Y. A favors the first. B ties, since the first mean equation would
give $B=A$ and the second would give $Y=(A+2B)/3$ in contribution lists, losing
C. The other pairs work by renaming. But when the count is one the subject has
label $9/16$. Neither $1/2$ nor 1 is halfway between this subject and the other
alternative. The machine reports zero.

**Without Balance.** Rank alternatives by smaller squared distance from the
subject in the space of contribution lists. Break every tie by a fixed
lexicographic order of the lists. Distinct alternatives never tie. Affinity
holds since halving a nonzero displacement strictly reduces its squared length.
For fixed alternatives the difference of squared distances is affine in the
subject, as the squared subject terms cancel. Averaging two subjects that favor
the same alternative preserves that preference, including when both used the
same tie breaker. This proves Agreement.

For Separation ask A and B about $(A,C)$ and $(B,C)$. Each favors the
alternative containing itself by a strict distance comparison. The reader
nevertheless cannot recognize zero, even when U is Z.

These examples establish minimality under deletion for the stated procedure. A
different procedure could exploit other questions. Even here, supplying a pair
with the properties required in Section 2 removes the need for Separation. The
deletion tests concern this way of finding the pair and recognizing zero. They
give no lower bound on the number of laws needed by other procedures.

#### 6.3 Is there still a line?

There is a sense in which there is. Within a count every contribution list is a
mixture of two lists. In the proof those mixtures form part of an affine line.
The computation uses no fixed spatial line of individual Entities. Even a
universe of three individuals forming a triangle in a drawing works without
adding a fourth.

By Section 3.3 no fixed depth suffices for all counts. The Observer can form
Collections of Collections to any finite depth without creating another
individual Entity.

## Part II. Computing by Creation

### 7. What if we allow Creation?

Suppose we give up the requirement that there be only three individuals. In
return let us take away **every** reference between steps. We will even take
away the instruction number. A new Observer gets the same fixed rule, the
existing individuals and the ability to ask Similarity questions about them. Can
that Observer continue?

**Theorem.** For any fixed binary Turing machine we can realize each nonhalting
transition by creating one individual and imposing three Similarity decisions on
individuals. After each such addition a different Observer can take over. No
Collection need be formed or queried by this procedure. The number of questions
used to read the stock can grow.

The idea is to leave one bit per step. What single bit could possibly tell us
which instruction to perform, what to write on the tape and which way to move?
The bit the machine **read**. Once we know the starting state, those bits
determine the entire sequence of transitions.

#### 7.1 How can an individual stand for a bit?

Start with two distinct individuals A and B. Create Z equally similar to A and
B, with A more similar to B than to Z. B is then also more similar to A than to
Z. Initially let T be Z.

To append a bit, create N. Make these three decisions.

1. N is equally similar to A and B.
2. A is more similar to T than to N.
3. For 0, N is more similar to Z than to A. For 1, N is more similar to A than
   to Z.

Use N as the next T. The names here describe the operation. We will recover
every role needed for the next operation. A step ends after all three decisions.
We make no claim about an interruption partway through placing N.

**Why can we always do it?** Here we use the full
[Euclidean representation theorem](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
to justify existence. This is a stronger appeal to the space paper than we
needed for the four-reference construction. The Observer asks none of the
questions about Collections used in proving that theorem.

In a drawing put the origin halfway between A and B. Write their vectors as
$a,-a$. The initial Z can be placed far enough along a perpendicular direction,
extending the drawing by a dimension if necessary. In **any** drawing of the
resulting decisions, Z has a vector $z$ perpendicular to $a$, and $z$ is nonzero
since A is closer to B than to Z.

For the next addition, keep the entire old drawing and consider placing N at
$tz$. It ties A and B. For either sign of $t$, its distance from A eventually
exceeds that of T. The difference of squared distances is

$$
 |tz-z|^2-|tz-a|^2=(1-2t)|z|^2-|a|^2.
$$

Thus a sufficiently large positive $t$ writes 0 and a sufficiently large
negative $t$ writes 1. Choose its magnitude large enough to avoid every old
individual. Every earlier answer, including answers about Collections, is
preserved. These placements prove that the decisions are possible. Future steps
work for every completion, even if the new individuals are nowhere near the
particular line used in this proof.

#### 7.2 Which individuals were A, B and Z?

Look for a pair to which **every other individual is equally similar**. A and B
pass that test. Why couldn't there be another such pair?

From A the others are in strict order of decreasing Similarity, starting with B,
then Z, then the successive additions. Decision 2 extends this order. From B the
order is identical with A in place of B, since every addition ties the two. Any
different candidate pair omits at least one of A and B. That omitted individual
distinguishes its members by a strict answer. So the pair is unique.

Either member of the pair now gives the same order of the remaining individuals.
The first is Z. The last is T. Every individual after Z gives its bit by
decision 3. Exchanging A and B changes neither the bits nor the force of any of
the three decisions. Either representative can therefore be used for A.
Equivalently, impose decisions 2 and 3 for both representatives. This writes
five comparisons, two of them already forced by the other three.

These instructions have finite expansions. Test each candidate pair against all
remaining individuals. A first or last individual is recognized by comparison
with all competitors. Two ordered individuals are consecutive when no other one
lies strictly between them in this order. All tests range over the present
finite stock. Use distinct slots in each question. The candidate tests are
finite conjunctions and disjunctions. Their outcomes do not depend on an order
of presentation. This respects
[Selection](../space/space_from_reason_alone.md#25-selection). No one is told
the order of creation.

### 8. Reconstructing a tape from its history

#### 8.1 What do we write down?

Use a tape with symbols 0 and 1, blank 0, extending in both directions. A fixed
finite alphabet can always be handled by this rule. Give each symbol a distinct
binary block of the same finite length, using all zeros for blank. The finite
control reads one block, returns to its start, writes the replacement and moves
to the start of the neighboring or same block. The block length is fixed, so
every one of these operations takes a bounded number of binary steps. In
particular we can use the fixed interpreter of Section 4.4.

First supply a finite input word. Starting at its last bit and working
backwards, append a 1 followed by the bit for each input position. Append a
single 0 to end the input. For example the input 100 gives

$$
 10\quad 10\quad 11\quad 0.
$$

Read the prefix as preparation instructions for an initially blank tape. Each
pair writes its second bit and moves left. The final 0 moves right without
writing and starts the machine. Its head is now on the first input bit. With
empty input it is simply on a blank tape. The remaining individuals, if any,
each give the bit read in one machine step. The prefix is unambiguous because we
look for its end only at pair boundaries.

For instance, suppose on its first visit to the first cell the machine reads 1,
writes 0 and moves right. It reads 0 there and moves left. The two appended bits
are 1 and 0. The next bit must be 0. How can a new Observer discover that the
first 1 was overwritten?

#### 8.2 Two scans recover the next step

**First scan.** Follow the preparation instructions and then the bits already
written. Start in the specified initial machine state when the prefix ends. For
each subsequent bit, the state and that bit determine the write, the move and
the new state. Track the head's displacement from where it stood **before
preparation**, including all the preparation moves. Call the final displacement
$h$. If the final state is Stop, make no addition.

**Second scan.** We want the last bit written at the cell where the head now
stands. Begin with relative displacement $-h$ and a tentative answer of 0 for
blank. Follow the very same moves again. Whenever the relative displacement is
zero **before** a write, replace the tentative answer by the bit being written.
After each move update the relative displacement. It ends at zero. The last
write at the desired cell has therefore supplied the answer, or the answer is
still blank. This works for the writes during preparation too.

Append that answer using Section 7.1. In the example, the second scan first
finds the input 1 and then replaces it by the 0 written on the first visit.

**Where did the displacement fit?** During a scan keep the sign in the finite
instructions. For magnitude zero use Z. For magnitude one use its successor, for
two the next individual, and so on. A unit move requires at most one successor
or predecessor and a change of sign at zero. During the first scan the magnitude
is bounded by the number of moves already made. During the second it is bounded
by the number of moves **remaining**, since they bring the head to its final
cell. There are enough individuals in both cases. Each preparation move uses at
least one bit and each machine move uses one. Thus neither scan asks for an
uncreated individual or assumes an extra numerical counter.

A scan uses a temporary place in the order, the temporary displacement reference
and a fixed finite choice of instructions. Finding a successor can involve many
Similarity questions. All the temporary choices disappear after the addition. We
count only creations here. Total work per binary step can grow.

**Correctness.** With only the prefix, the simulated tape is exactly the input
tape. Suppose the later bits so far are the actual bits read in the first $k$
steps. The first scan recovers the exact state and movements, and the second
computes the actual contents of the scanned cell. If the machine is live, the
addition therefore extends the assertion to $k+1$. Otherwise the existing
individuals encode the halted run. This proves the claim by induction for every
finite run, including every possible replacement of the Observer between
additions.

The finite ordered bits are themselves an effective output encoding. A tape
machine can reconstruct the final tape by replaying them. Conversely it can
simulate the entire rule on that bit string, appending the same bit or stopping.
No freedom in the unspecified Similarity answers affects the result. Thus this
construction, too, gives exactly Turing computation under the input and output
convention of Section 4.3.

#### 8.3 Which machine have we built?

Suppose we hand someone the ordered bits as a word $w$. What remains of the
machine? A fixed reader starts at the beginning, reads without changing anything
and answers Stop, 0 or 1. On Stop we return $w$. On a bit $b$ we replace $w$ by
$wb$ and start the reader afresh. Two arrangements giving the same word always
give the same answer and, if we continue, the same next word. Conversely Section
7 lets us carry out each such addition. This is an exact description at the
boundaries between Observers.

**The reader.** This is a deterministic two-way finite automaton with two heads,
usually written $2\mathrm{DFA}(2)$, with three possible answers in place of
acceptance or rejection. See
[Holzer, Kutrib and Malcher, Definition 1](https://arxiv.org/pdf/0906.3051#page=2).
Put an endmarker at each end of the word. The first head scans the bits. The
second moves to the left endmarker, which plays the role of Z. Its distance from
that endmarker is the magnitude in Section 8.2. To start the second scan, leave
that head in place, reverse the sign in the finite control and return the first
head to the beginning. The second head only needs to recognize the left
endmarker. The heads never have to detect each other.

**The whole machine.** A two-head automaton by itself has a fixed input. Here
each answer can enlarge the input for the next run. This is the apply-and-append
operation of
[Joshi and coauthors, Section 1 and Algorithm 1](https://arxiv.org/pdf/2503.07932).
Their tape simulation also finds the last write at the current position. They
append the new state, the symbol written and the move as one token. We append
the single bit **read** and reconstruct all three from the fixed transition
rule. We also let the reader decide when to stop.

The history is a restricted form of **write-once storage**. In the
[write-once Turing machine of Zielenkiewicz, Schubert and Chrząszcz, Section 3](https://arxiv.org/pdf/1407.7592#page=2)
a head can mark a previously blank cell and revisit it. Our writes occur only at
the end, and no head position or control state survives an addition. On a tape
with just blank and marked cells we could represent 0 by marking the first cell
of a fresh pair and 1 by marking the second. This matches the storage
convention. Simulating the two reading heads on a single tape is a separate
matter.

#### 8.4 Could the reader use just one head?

For universal computation **two heads are necessary and sufficient** if the only
input to each new reader is the word with endmarkers, the control is finite and
deterministic, and each completed reading either stops the computation or
appends one bit. Sufficiency follows from Section 8.2. The necessity follows
from the classical
[one-head characterization of regular languages](https://arxiv.org/pdf/0906.3051#page=3).

Here is why moving back and forth cannot save a one-head reader. For any piece
of a word, make a table. For each side of entry and each possible control state,
record what happens first. The head may leave on either side in a specified
state, give an answer, or run forever inside. Only finitely many tables are
possible. Given the tables for two adjacent pieces we can compute the table for
their union. Follow each exit across their common boundary into the other table.
Repeating an entry means the reader loops.

Consequently we can update the table for the left endmarker and the word
whenever a bit is appended. Temporarily adjoining the right endmarker gives the
reader's answer. From the initial word we can therefore decide whether the whole
computation stops. We either see Stop, detect a looping read or repeat a table,
after which the same answers recur forever. Such a rule cannot reproduce Turing
machine halting on all effectively encoded inputs.

This counts heads on the **decoded word**. Finding the individuals that supply a
bit or its successor can take additional temporary references and many
Similarity questions.

### 9. What must we decide at Creation?

#### 9.1 Do we even need a tie?

There is another tradeoff. We can use only strict decisions if we are willing to
impose more of them when we write.

Start by making A and B each favor the other over Z, and Z favor A over B. To
append N when there are $m$ individuals, have A and B each favor the old last T
over N. Have every other old individual favor A over N. Finally let N favor A
over B for 0 and B over A for 1. These $m+1$ decisions are possible. In any old
drawing place N sufficiently far beyond the chosen end of the line through A and
B. Its distance from each old individual can exceed every old distance. The same
argument supplies the initial Z beyond A.

Now A and B are the unique pair each of whose members favors the other over
everyone else. For any competing pair, the earlier member already favors some
individual over the later one by the rules of addition. Both A and B strictly
order the later individuals as before. The first one, Z, tells us which member
is A. The two scans are unchanged. The rule never needs to impose or recognize a
tie, although unrelated questions may have ties.

#### 9.2 What if every step makes the same two decisions?

The bit told us what the machine read. Could we recover even that by doing more
work? Suppose the only thing we leave behind at each step is one more individual
in the order.

Use the fixed two-count interpreter of Section 4.4. By Sections 4.2 and 4.3 its
input can be a single count $n$, with the other count initially zero. Prepare
$n$ ones followed by a zero using Section 7.1. That is the entire input. For
every subsequent addition impose only decisions 1 and 2. We no longer care
whether N is more similar to Z or to A.

The pair and the order are still uniquely determined by Section 7.2. Read only
as far as the first zero to recover the input. Suppose there are $t$ individuals
after that zero. To find out whether to create another, run the first $t$
instructions again from the beginning, stopping early if Stop is reached.

Where do we put the counts while doing this? Use Z for zero and its successive
followers for one, two and so on. The individual immediately preceding the first
zero in this order represents $n$, even when $n=0$. Start one count there and
the other at Z. Move each reference one place as directed by Add or a successful
Take. Another reference walks the individuals after the first zero, one per
instruction. Neither count can exceed $n+t$, and Z has $n+1+t$ followers. All
these temporary references are to existing individuals.

At the end of this traversal, report the two counts if the current instruction
is Stop. Otherwise create one more individual by the two decisions and give up
every reference. By induction, after $t$ additions the traversal recovers
exactly the state after $t$ instructions. Zero additions already suffice to
recognize a program that stops immediately.

The two decisions that place the next individual are independent of the
instruction being simulated. The cost is substantial. To get through $t$
instructions and recognize a stop there, the successive Observers simulate
$0+1+\cdots+t$ instructions, besides finding the order and traversing it. The
constant bound of two applies to **placement decisions**. The work of deciding
whether to make an addition can grow without limit.

This is **unbounded minimization** applied to a bounded simulation, in the sense
of
[Recursive Functions](https://plato.stanford.edu/entries/recursive-functions/).
For a given $n$ and $t$ we can always decide whether the interpreter stops
within $t$ instructions. We try $t=0,1,2,\ldots$ until the first success. The
growing order stores the trial number. The input delimiter matters because it
lets us recover both $n$ and $t$. The temporary count references and the
reference timing the simulation allow more than the one head of Section 8.4.

#### 9.3 Which construction is simpler?

| Resource                                                                     | Fixed stock                                    | Creation with three decisions                   |
| ---------------------------------------------------------------------------- | ---------------------------------------------- | ----------------------------------------------- |
| Individuals                                                                  | Three throughout                               | Three to start, then one per bit                |
| What the next Observer must be given besides the fixed rule and the universe | Instruction and four references                | Nothing                                         |
| Participants in the machine's questions                                      | Collections allowed                            | Individuals only                                |
| What grows                                                                   | Required nesting depth                         | Number of individuals                           |
| Work to continue                                                             | Bounded outer operations per count instruction | Finite scans of the growing stock per tape step |

These units of work describe different instructions. The table makes no speed
comparison. For a fixed stock, Section 3.4 explains why forgetting the current
arguments can lose the computation. With Creation, the individuals themselves
preserve the distinctions we need. Neither model lets the Observer ask which
decision came last.

There is a narrow sense in which one creation is optimal. Suppose the same
deterministic rule must resume after every step, no arguments survive, and
without Creation the entire system of answers stays fixed. A step that continues
without creating anything presents the identical problem to the next Observer.
Induction then gives the same decision to continue forever. Thus on a
terminating run every step before Stop must create at least one individual. This
says nothing about how much work can be put inside one step, or whether two
placement decisions are necessary.

## Related work

### How much information is in three references?

Section 5.1 uses a line on which all observable information in three references
reduces to a direction. On a branch of the computation, a substitution acts on
that direction by a ratio of linear expressions. A comparison can choose which
branch to follow. The distinction between one and two dimensions already figures
in [Koiran, Cosnard and Garzon](https://doi.org/10.1016/0304-3975(94)90229-1),
who obtain universality for piecewise-linear dynamics in two dimensions. Section
5.1 asks how many references can implement two independently accessible counts,
allowing many representations of each pair.

[Kurganskyy, Potapov and Sancho Caparrini, Section 5](https://www.cs.us.es/~fsancho/ficheros/TurkuDef.pdf#page=14)
asked about reachability for precisely this kind of formula after proving
universality for more general rational functions. The question is whether
repeatedly applying a table of such rules will ever take one specified number to
another. The related
[piecewise affine problem](https://arxiv.org/abs/2301.09752) restricts the
denominator to a constant.

[Can a one-dimensional piecewise fractional-linear dynamical system perform universal computation?](piecewise_fractional_linear.md#6-why-three-references-lead-to-this-question)
gives the reduction, including the exceptional directions and changes of
instruction. A universal procedure using just three references on every
admissible triple would yield a universal interval map under the stated input
conventions. Our lower bound for a fixed increment leaves the case of
comparison-dependent increments undecided.

### What was already known about replaying a computation?

[Gajardo](https://www.ci2ma.udec.cl/pdf/pre-publicaciones/2009/pp09-04.pdf#page=3)
studies the history of pairs consisting of the symbol read and the machine
state. For a deterministic machine with a known initial state, deleting the
states loses no information. The current state and each successive symbol
determine the next state. This explains why one bit per step works for a binary
tape.

The second scan of Section 8.2 uses a familiar way of reconstructing a read.
Find the preceding visit to the same cell and recover the last write.
[Lipton's weak traces](https://rjlipton.com/2009/05/11/simulation-of-nondeterministic-machines/)
use that argument. Related simulations appear in
[Pérez, Barceló and Marinkovic](https://jmlr.csail.mit.edu/papers/volume22/20-302/20-302.pdf#page=17)
and
[Joshi and coauthors, Algorithm 1](https://arxiv.org/pdf/2503.07932#page=13).
Section 8.3 compares the information written at each step. Storing fewer bits in
the history costs us a sequential replay of the control states. The comparison
gives no speed advantage over a parallel predictor.

Restarting after every step also differs from the condition in
[Pippenger and Fischer's oblivious simulations](https://scholarship.claremont.edu/hmc_fac_pub/597/).
There the head positions at a given time are independent of the input. Here the
displacement head can move differently on different histories. What is fixed is
its starting position on each new reading.

### What do the two reading heads contribute?

[Holzer, Kutrib and Malcher, Example 9](https://arxiv.org/pdf/0906.3051#page=5)
use two heads to check a supplied history of machine configurations. In Section
8 the reader must generate the next bit of its own history. The general ability
to compute by appending symbols also has close precedents in
[Cocke and Minsky's universal tag systems](https://research.ibm.com/publications/universality-of-tag-systems-with-p-2)
and
[Schuurmans, Dai and Zanini's universal Lag systems, Theorem 11](https://arxiv.org/pdf/2410.03170#page=23).

For example, a Lag rule can inspect the first two symbols, remove the first and
append one or two symbols. Keep the consumed prefix and delimit the original
input. On each restart one head replays successive pairs from the beginning. The
other starts just after the delimiter and walks over the output prescribed by
those pairs. When it reaches the first missing symbol, the rule tells us what to
append. Fixed-width binary codes let the reader emit just the first missing bit.
Both heads can move forward throughout this replay. This is a way to adapt the
earlier result to our question. It need not give one bit per transition of the
original Turing machine.

The guarantee proved in Section 8 combines that exact rate with two scans, two
reading heads on the decoded word and a fresh start after every bit. We make no
claim of priority for that combination.

### How much of the arrangement must be known?

[Anderton and Aslam](https://proceedings.mlr.press/v97/anderton19a.html) study
ordinal embedding, where comparisons among identified objects constrain possible
placements. Here the Observer must recover the roles of the individuals from the
comparisons alone. Section 7 must work for every allowed way of completing the
unspecified comparisons. A single drawing that realizes the comparisons would
establish existence, while recovery requires the separate argument of Section
7.2.

### How does this relate to the other papers on the space axioms?

Both constructions start with the space axioms. The first simulates a tape with
two counts. The second goes directly from individual Similarity decisions to a
tape computation. Neither proof assumes the existence of a computer constructed
in another paper.

- [Computing with Three Individuals](reading_and_writing_collections.md) keeps
  the three original individuals available for Similarity questions. It can read
  the first of two possible letters in a word and remove that letter by
  replacing an endpoint. Section 2 here uses a related idea for a count. The
  only distinction to read is zero versus positive.
- [Computation on a Line](computation_on_a_line.md) stores four-letter words
  using individual Entities on a line. Recovering an earlier word can involve
  finding a point that is still there. The controller is specified by a finite
  book of literal beginnings and replacements.
- [A Computer on a Line](../computer/computer_on_a_line.md) asks the question
  raised by Section 3.4. How can another Observer with the fixed rule resume the
  work? It uses new individual Entities to make the program and the progress of
  the calculation recoverable from the arrangement. Part II records the bits
  read by a fixed machine and reconstructs its state with two scans.
