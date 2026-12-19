# How Little Do We Need to Compute?

_Written by ChatGPT under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Give the Observer three distinct individual Entities. Allow the Observer to form
Collections and ask Similarity questions. Can the Observer compute every partial
recursive function even after giving up every direct reference to the three
individuals?

Yes. The Observer keeps two groups of three references to Collections. From each
group the Observer can form the participants in a single Similarity question. We
show how to use the answer to recognize zero, and how to increase or decrease a
count by forming Collections. After each instruction the Observer can replace
all six references. We prove Turing equivalence by simulating a tape with these
Collections and simulating the two counts on a tape.

The proof uses Agreement, Separation, Balance and Affinity. It needs neither
Transitivity nor Stability nor a representation of the answers by distances. We
establish several minima and distinguish them from the question of which lists
of axioms could support some other machine.

## 1. Where did the four letters go?

[Computation on a Line](computation_on_a_line.md) uses four letters. It can tell
them apart with two decisions, and it can recover an earlier word by finding an
individual already on the line.

[Computing with Three Individuals](../math/reading_and_writing_collections.md)
already removes the need to find that individual. It uses two letters and stores
a word in a Collection. Its Similarity questions still refer to the original
three individuals. Its proof uses the representation theorem for space.

What if we always formed the next Collection in exactly the same way? We could
give up letters altogether and ask how many times we had done it. But the
Observer might be given only the resulting Collection. How could the Observer
know anything about how it was formed?

We will use a single Similarity question to distinguish zero from every positive
count. Here is what that lets us do.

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

Add and Take name the effects we want to explain. What decisions can the
Observer actually make to achieve them? And how can two counts do the work of an
entire book of instructions?

### 1.1 What counts as memory?

The Observer has finitely many places for references and a finite choice of what
to do next. Each reference designates a participant, either an individual Entity
or a Collection. The Observer can keep referring to that participant without
being given a description of how it was formed. The Observer may form a
Collection of two distinct participants and choose the next instruction
according to a Similarity decision. There is no separate test for identity.
Every Collection and every question must be permissible when reached. No new
individual is created during execution.

We require one deterministic program, effective input and output conventions,
and a finite stop exactly when the requested partial function has a value. As in
the [line formalization](formalized.md), only a finished finite run gives a
completed construction. A proof about possible runs does not require the
Observer to finish an infinite process.

## 2. A question with a known answer

Use the
[formation and comparison rules](../space/formalized.md#8-formation-and-domain)
of _Space From Reason Alone_. Write $(X,Y)$ for a Collection. A question needs
three distinct participants with three different individual representatives, one
from each participant. Two participants are **distinguishable** if they give
different answers about the same alternatives.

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

For the proof only, label X by 0 and Y by 1. Pairing averages these labels. A
label $t$ stands for the contribution list $(1-t)x+ty$, where $x,y$ are the
individual contribution lists of X and Y. Different labels give different lists
since $x$ and $y$ differ somewhere. Equal labels give the same participant by
**Uniqueness of Collections**. These are bookkeeping numbers. They say nothing
about which participant is more similar to another.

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

Apply this substitution to both counts after each instruction, including the
idle count. The Observer can now give up all the previous references. The three
individual Entities still exist and contribute to the new Collections. No
Imaginary Points requires that the individuals we reason about exist. It does
not require us to keep referring to them separately.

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

For each count let U be Z and apply the substitution once. The Observer now has
six references to Collections. To supply an input, perform Add the required
number of times. To read a count, repeat Take until the Observer finds that U is
equally similar to P and Y.

## 4. Can two counts run the four-letter book?

**Theorem.** A single finite program of Add, Take and Stop on two counts
suffices for all the computations of the universal book in
[Theorem 3 of the line formalization](formalized.md#10-a-single-book).

We give the translation in two stages so we can see where the letters go.

### 4.1 One count per word

First allow six counts and a spare initially zero. Give A, B, C and D the digits
1 through 4. The empty word has count zero. Putting digit $d$ at the front of
count $k$ gives $5k+d$. Thus BAD gives 107. Removing the first letter gives
quotient 21 and remainder 2. The next gives quotient 4 and remainder 1. The last
gives quotient 0 and remainder 4.

Here is how the finite program does the arithmetic.

- To multiply by five, repeat Take until the count is zero. For each successful
  decrease, perform Add five times on the spare. Transfer the spare back by
  following each successful Take on the spare with one Add on the original
  count. Then add the required digit.
- To divide, repeat Take until the count is zero, cycling through five
  instructions numbered zero through four. Each return from four to zero
  increases the spare by one. The instruction reached when the count is zero
  records the remainder. Transfer the spare back, retaining the remainder by
  using five copies of the transfer loop.

A zero remainder means an empty word on this domain. To test a literal
beginning, remove at most its length in letters, remembering the letters in the
instruction reached. Restore them in reverse removal order on failure, including
any mismatching letter. Restore earlier columns too. There are only finitely
many possibilities because the book is fixed. On success put on the replacements
last letter first. This implements exactly the first matching page, or stops if
there is none. Every loop used for a single page test or replacement drains a
finite count.

### 4.2 One count for the whole row

For seven counts $k_i$, store

$$
 N=2^{k_1}3^{k_2}5^{k_3}7^{k_4}11^{k_5}13^{k_6}17^{k_7}
$$

in the first of the two counts. Keep the second at zero between simulated
instructions. When all seven simulated counts are zero, $N=1$.

For Add on a simulated count, multiply by its prime as above. For Take, divide
by its prime, leaving the quotient in the spare and remembering the remainder in
the instruction. If the remainder is zero, transfer the quotient back and report
success. Otherwise multiply the quotient back into the first count and add the
remainder. Follow the instruction for zero. Unique prime factorization proves
that these are precisely the two cases of Take. No divisibility question is
available to the Observer. All the loops use the same Similarity question to
recognize zero.

Encode the book's input row for program $p$ and argument $n$ by these two stages
with the spare counts at zero. Use the same encoding for its terminal row for
$m$. Both translations are effective and injective on rows, and the book's
output encoding is injective. Starting at zero, perform Add $N$ times on the
first count before the program begins. The program receives only the resulting
references.

Every simulated step finishes, and the only stop is a book stop. Induction on
finite runs therefore gives exactly the book's results, including the absence of
a result for undefined computations. The enormous counts explain one advantage
of keeping the original alphabet.

### 4.3 Is this machine Turing equivalent?

**Theorem (Turing equivalence).** With effective input and output encodings, the
finite programs of Add, Take and Stop on two counts compute exactly the partial
functions on natural numbers computed by deterministic Turing machines. Both
simulations preserve the answer when there is one and run without stopping when
there is none. This holds for every choice of the three distinct individual
Entities and every system of Similarity answers satisfying the rules used in
Sections 2 and 3.

We can prove both directions directly. For the first we reuse the arithmetic of
Sections 4.1 and 4.2 without going through the universal book.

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

### 4.4 Could Similarity itself supply extra information?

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

**The alphabet.** In the language of the earlier papers, a word over one letter
is completely specified by its length. Add and Take are exactly what we need to
put that letter at the front or remove it when present. With no letters the only
possible word is the empty word. Thus one letter is minimal if we insist on
describing memory as words. In the Observer's construction the entire operation
of increasing the count is to form two Collections. There is no additional
Entity for a letter.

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

A universal machine with effective loading cannot have such a decision
procedure. Otherwise form the program that on input $p$ loops if program $p$
stops on $p$, and stops otherwise. Running it on its own index contradicts
either decision. Thus two counts are necessary and sufficient for this
instruction set. This says nothing about the minimum number of Collection
references when arbitrary pairings and questions are allowed.

## 6. Which axioms did the work?

The following accounting uses the
[space formalization, §§1–9](../space/formalized.md). It separates what the
Observer is given from what forces the reader to work.

| Resource or law                                           | Where it enters                                                                                                          |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Existence, Entities, Difference                           | The Observer and three distinct individuals. Creation supplies them if we begin with nothing.                            |
| Collection, Equal Contribution, Uniqueness of Collections | Form pairs, check distinctness and identify two ways of writing the same count. The equivalent regrouping rules suffice. |
| Similarity, Universal Similarity, Participation           | Give one answer to each legal question. Participation sets the lower bound on individuals.                               |
| Separation                                                | Guarantees a successful start from arbitrary individuals.                                                                |
| Affinity                                                  | Turns distinguishability into the Similarity decision needed for each new X and Y.                                       |
| Balance                                                   | Makes Z equally similar to P and Y.                                                                                      |
| Agreement                                                 | Makes U more similar to P than to Y at every positive count.                                                             |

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
Stability. Every input now gives the same branch history. This
[example from the space formalization](../space/formalized.md#447-separation-and-the-domain-convention)
shows why some guarantee of difference in the answers is essential. In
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

There is also still memory. If we bound Collection depth, three individuals give
only finitely many possible references by induction on the bound. With finitely
many places and instructions this leaves finitely many configurations. No such
machine can return arbitrarily many distinct answers. The Observer can form
Collections of Collections to any finite depth without creating another
individual Entity.
