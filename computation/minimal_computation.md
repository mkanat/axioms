# How Little Do We Need to Compute?

_Written by ChatGPT under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

How much can the Observer compute with just three individual Entities?

We show that by forming Collections and asking Similarity questions, the
Observer can carry out any computation a Turing machine can perform. We also
prove the converse for the rules we give. The construction requires no line and
no further individual Entities.

The key is to represent a number by the relationship among three Collections.
One Similarity question tells us whether the number is zero. We show how to
increase the number by one or, if it is positive, decrease it by one. A finite
program operating on two such numbers suffices for universal computation.

The Observer needs no record of earlier steps. To continue, the Observer needs
the current instruction and the two triples of Collections that represent the
current numbers. Why does that distinction matter? We give an example in which
losing track of a single Collection makes it impossible to tell whether the
number was zero or one, even with access to every Similarity answer in the
universe.

## 1. What would the Observer have to remember?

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

### 1.1 What counts as memory?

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

### 1.2 What passes from one step to the next?

We specify a rule with six arguments. At an instruction boundary its entire
current application has the form

$$
 q(X_1,Y_1,U_1,X_2,Y_2,U_2).
$$

Here $q$ names one instruction in a fixed finite list. Each argument denotes a
current participant. The first three together represent one count and the other
three another. The positions in this expression belong to the rule. The
Collection $(A,B)$ itself has no first and second member.

We will call the use of a participant in one of these positions a **reference**.
To keep a reference means to use that participant again in the next expression.
To replace it means to supply a different participant there. We give no
instruction for examining a description, testing identity, trying an illegal
pairing or consulting a previous application. Each step uses only permitted
Collection formations and Similarity decisions. No further individual is
created.

The choice of $q$ carries a finite amount of information for a fixed program.
The six arguments together can carry unbounded information. Intermediate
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

### 1.3 What should the rule accomplish?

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

## 2. A question with a known answer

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

### 2.1 How to store a count

Keep references to X, Y and a third participant U. For zero, let U be Z. To
increase the count by one, form $(X,U)$ and then $((X,U),U)$. Use this last
Collection as the new U. Leave X and Y alone.

For example, starting at zero we get $U=((X,Z),Z)$. We just saw that $(X,Z)$ is
more similar to P than to Y. Z is equally similar to both. Apply Agreement once
more. U is more similar to P than to Y. We can already tell one from zero.

Here is the whole instruction for Take. Form P and Z from the current X and Y.
Ask whether U is more similar to P, more similar to Y, or equally similar to
both.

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

### 2.2 Why every step is legal

**Invariant.** For count $n$ we have $U=D_X^{n+1}(Y)$. X is more similar to
$(X,Y)$ than to Y, and all three individuals contribute to Y.

In the proof, list the contributions of A, B and C to each participant. For
instance A has list $(1,0,0)$ and $(A,B)$ has list $(1/2,1/2,0)$. By **Equal
Contribution** forming a Collection averages the lists of its members. By
**Uniqueness of Collections** equal lists identify the same participant.

Let $x,y$ be the lists for X and Y. Give each participant formed from them the
label $t$ when its list is $(1-t)x+ty$. X has label 0 and Y has label

1. Pairing averages the labels. Different labels give different lists since $x$
   and $y$ differ somewhere. The Observer never has to determine a label.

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

## 3. Can we discard every standard?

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

After each Add or Take we can apply this substitution to both groups of
arguments, including the one whose count was left alone. In doing so, recompute
P and Z from the X and Y **after** that instruction. The next application needs
none of the old participants as separate arguments. The individuals still exist
and contribute to the new Collections.

### 3.1 Starting with any three individuals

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

For each count let U be Z and apply the substitution once. All six arguments are
now Collections. An input count $n$ can be supplied by nesting $D_X$ another $n$
times in the expression for U. We give the input in this form. No tally of steps
taken during preparation is supplied to the calculation.

### 3.2 Can we eliminate the references?

Consider Add followed by Take on the same count. Omit the optional substitution
of Section 3 for this example. Replace U in the question for Take by the
expression supplied by Add. The resulting question is

$$
 \text{Is } ((X,U),U) \text{ more similar to } (X,Y)
 \text{ or to } Y \text{, or equally similar to both?}
$$

It mentions only the starting participants. It does not ask what the Observer
did earlier. By Agreement the first alternative wins. The three arguments after
Take are now

$$
 X,\qquad ((X,Y),Y),\qquad ((X,U),U).
$$

They represent the original count even though two arguments have changed.

**Finite expansion.** For every fixed finite bound $k$, there is a finite
construction on the initial arguments that returns the stopping result if the
rule stops within $k$ steps and otherwise reports that the bound was reached.

_Proof._ At bound zero, return the arguments if the instruction is Stop.
Otherwise report the bound. For one more step, handle Stop as before. For Add
substitute the indicated Collections into the construction for the next
instruction at the smaller bound. For Take ask its Similarity question and do
the corresponding substitution in each possible branch. The replacement of all
six arguments in Section 3 is another finite substitution. The invariants prove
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

### 3.3 How much memory do the three arguments contain?

For Add, Take and Stop, two triples representing the same count can be
substituted for one another. Every Take gives the same branch and every
operation leaves equal counts, by Section 2.2. Induction gives agreement for any
continuation. Conversely repeated Take distinguishes unequal counts by Section
1.1. Thus at a fixed instruction the two counts describe exactly the information
available through these operations, if we allow any continuation and read the
outputs as counts.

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

### 3.4 Could another Observer resume with just A, B and C?

**No recovery from the unchanged universe.** Fix one lawful system of Similarity
answers on A, B and C. Use the same X and Y for two inputs. In one case let U be
Z and in the other let U be $D_X(Z)$. The next instruction in both cases is
Take. One must take the zero branch and the other the positive branch.

Now withdraw the designation of U. Even give the next Observer the instruction,
X and Y, and access to every permissible Similarity question on the three
individuals and their Collections. Both candidates for U can be formed in both
cases. Every question has the same answer in both cases. By induction on the
decisions of any proposed recovery procedure, it makes the same choices in both
and cannot select the right branch in both.

The information lost here is **which Collection was to play the role of U**.
Even specifying all the true answers would not restore it. This argument applies
when the individuals and the answers are unchanged and no other indication of
the input is supplied. It does not exclude a construction that deliberately
records a distinction in the universe.

## 4. What can two counts compute?

We now compare two definitions of computation. On one side we have the finite
rules just constructed. On the other we have a Turing machine with a finite
table of instructions, a head and a tape blank outside a finite region. In one
step the state and the symbol under the head determine the new symbol, the
movement by at most one cell and the next state. A designated state stops the
machine.

### 4.1 How can one count represent a sequence?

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

### 4.2 How can two counts do the work of three?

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

### 4.3 Is this machine Turing equivalent?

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

### 4.4 Can the rule itself be fixed?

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

### 4.5 Could Similarity itself supply extra information?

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

## 5. What is actually minimal?

We can now separate four questions about what the construction requires.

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
This says nothing about the minimum number of Collection references when
arbitrary pairings and questions are allowed.

## 6. Which axioms did the work?

The left column names the principles of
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

### 6.1 Would Similarity and Collection alone do?

No, if all we know is that a question has an answer and a pair can be formed.
Let every permissible question tie, keeping the very same rules of Collection
identity. This even satisfies Agreement, Balance and Affinity, the last because
no two subjects are distinguishable. It also satisfies Transitivity and
Stability. Every input now gives the same branch history. The argument of
Section 5 therefore rules out universal computation in this system. In
particular dropping Separation from the stated laws defeats a guarantee over
**all** systems satisfying the remaining laws.

### 6.2 Can we drop any of the four comparison laws?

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
with the properties required in Section 2 removes the need for Separation.
Whether some other universal machine works from arbitrary individuals with fewer
comparison laws remains open in this analysis.

### 6.3 Is there still a line?

There is a sense in which there is. Within a count every contribution list is a
mixture of two lists. In the proof those mixtures form part of an affine line.
The computation uses no fixed spatial line of individual Entities. Even a
universe of three individuals forming a triangle in a drawing works without
adding a fourth.

By Section 3.3 no fixed depth suffices for all counts. The Observer can form
Collections of Collections to any finite depth without creating another
individual Entity.

## 7. How does this relate to the other papers?

The construction above starts with the space axioms. The comparison with Turing
machines uses the two simulations in Section 4. Neither requires a previous
construction of a computer. The following papers ask what else we can do if we
change the representation or require a different kind of memory.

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
  the calculation recoverable from the arrangement. That changes the information
  available on restarting.
