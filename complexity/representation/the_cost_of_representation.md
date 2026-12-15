# The Cost of Representation

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

Eight individuals each favor A or B. Is the number favoring A odd? In one
representation every correct procedure needs eight reads in the worst case. In
another, one read suffices. Both use the same ten Entities. Either
representation determines the other completely.

We study reversible ways of representing $2^n$ cases by $n$ strict preferences.
For read-only problems we give a necessary and sufficient test for two
representations to preserve minimum work within a given factor. We also find the
minimum over all such representations. It depends just on how many cases require
each report.

We start with an existing input and charge for converting it. Using Change to
specify individual preferences, the least worst-case work to prepare once and
answer the oddness question $m$ independent times is $\min(mn,n+1+m)$. We prove
the lower bound even when a read can involve arbitrary finite Collections.

We give a test for deciding whether a supplied representation attains the
minimum. For several groups we also determine how much preparation every
representation attaining the minimum requires.

Finally we change the way we write the prescription itself. We give an exact
test for transferring description and execution limits together, and a sharp
bound on how many individual tests can be needed to disprove such a transfer. We
determine exactly when finitely many prescriptions can preserve every attainable
execution budget and how many short names they require across all notations.

## 1. How many questions did I save you?

Here are eight individuals besides A and B. None ties. I'll write A or B under
each one to show you which it favors.

| Individual            | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --------------------- | - | - | - | - | - | - | - | - |
| Original preferences  | A | B | B | A | A | B | B | B |
| Second representation | A | B | B | A | A | B | B | A |

In the second row I used the eighth individual to say whether an odd number of
the original eight favored A. It favors A for odd and B for even. You can now
answer that question by asking just the eighth individual.

Have I thrown away the original eighth preference? The first seven have three
A's. The original total was odd. So the eighth must originally have favored B.

In fact, apply the very same rule again. The second row has four A's, so we put
B last. We're back where we started.

Suppose instead I ask you whether the eighth individual originally favored A.
That's the question that used to take one read. Now you have to find out whether
the second row has an odd number of A's.

We will prove that both changes in cost are unavoidable. Then we'll ask who put
that last individual where it is.

## 2. When are we solving the same problem?

### 2.1 The cases and the goal

Specify a set of cases $X$. For each case specify which results are correct. A
representation says which configurations, with which designated roles and
promises, present each case to the Observer. It also says how the result is to
be presented. Match the same cases and the same required results when comparing
representations.

For example, a case in §1 specifies eight original preferences. In either
representation the question about oddness concerns those original eight.
Counting A's in whichever row we happen to receive would ask a different
question on the second row.

Different drawings can present the same case. A procedure has to work on every
permitted realization. The definition of a representation tells us what a
procedure has to accomplish. The Observer still has to carry out the actions
needed to accomplish it.

We use the
[actions of the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#24-actions).
Count reads $R$, imposed Similarity decisions $F$ and creations $C$. Unit work
is $W=R+F+C$. A
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
costs its imposed decisions. Depth counts layers of dependent actions. Peak
stock counts all individual Entities present, including the supplied ones. We
distinguish constructing a requested input, running a procedure on a supplied
input and independently checking a proposal as in
[the paper on their relationships](../relationships/the_costs_of_construction_execution_and_verification.md#21-three-tasks).

### 2.2 What would suffice to preserve costs?

Suppose we have a way to run every procedure written for representation Q on
inputs in representation P. It must supply the effect of each operation,
preserve a consistent state for subsequent operations and return an allowed
result in P. If it represents several possible Q states, the answers it supplies
along a run must be consistent with one legal Q history.

Suppose startup and return together take at most $b$ work and each Q action
takes at most $a$ work, including all bookkeeping. On any matched test set the
minimum worst-case work then satisfies

$$
W_P^*\leq aW_Q^*+b.
$$

Indeed, translate a procedure attaining the Q bound and count its actions. For a
bound on minima, the constants must apply to the competitors being compared. A
simulation back with the corresponding guarantees bounds the other direction.
This is the
[simulation argument for computers](../computer/the_cost_of_running_a_program_on_a_computer.md#63-when-does-changing-the-computer-preserve-a-minimum)
with the cost of changing representations included.

There are separate obligations for the other costs. If every layer can be
carried out in at most $a_D$ layers and startup and return take $b_D$ layers,
then $D_P^*\leq a_D D_Q^*+b_D$. A single helper shared by two otherwise
independent actions can spoil that argument. For a stock bound, account for
every individual left by translation. For example, keeping the old input and
constructing a new one can violate a cap that either input meets alone. To
transfer simultaneous budgets all the guarantees must hold for the same
simulation.

These are sufficient conditions. Can we tell exactly when the minimum work of
**every** problem is preserved, without examining every algorithm?

### 2.3 A class where we can answer the question

Fix $n\geq1$. There are two distinct anchors A and B and $n$ other individuals
with designated roles. Each strictly favors one anchor. Call that preference its
sign. Write $+$ for A and $-$ for B. There are no other promises. Every
configuration with the specified signs is allowed.

Take $2^n$ cases. A representation P assigns each case $x$ a different pattern
$P(x)$ of $n$ signs. Thus every possible pattern occurs and the assignment is
reversible. Reversibility concerns the cases. It needn't recover any of the
other relationships in a particular drawing.

A task asks for one prescribed report $f(x)$ from a fixed finite list. Reporting
means reaching the corresponding terminal branch. Until §6 keep all the
individuals fixed and allow no additional ones. Write $L_P(f)$ for the minimum
worst-case reads on the supplied representation. Here reads are the entire work.

We compare finite tasks at each fixed size. There must be one prescription for
all cases of that size. Each next question and each terminal report are fixed by
the branch. For instance, oddness can be tested by asking the individuals in a
prescribed order, switching between the even and odd continuations whenever the
answer is A. The numbers used to enumerate the roles in the proof supply no
answers.

Some results below choose an arbitrary assignment of patterns at each size. They
bound what is possible with finite prescriptions at that size. They give no
procedure for reading an unbounded table for free, and no guarantee that a
single finite algorithm generates such assignments at every size.

## 3. Can questions about Collections do better?

### 3.1 Reduction to individual signs

For these tasks, $L_P(f)$ is exactly the minimum worst-case number of individual
signs an adaptive procedure has to inspect. This holds even if each permissible
question about nested finite Collections costs just one read.

One direction is immediate. Ask each required individual which anchor it favors.
For the other, suppose a procedure succeeds within $w$ reads. List all questions
it can ask through those reads. There are finitely many because each read has
three possible answers. Put simultaneous reads in any fixed order for this
count.

Apply the
[single-sign lemma](../relationships/the_costs_of_construction_execution_and_verification.md#41-one-family-of-drawings-for-a-finite-list-of-questions)
to the whole list. There is a family of legal drawings, one for each pattern, on
which every listed answer is a fixed function of at most one sign. For each
question, inspect that sign and follow the branch for its answer. A constant
answer needs no inspection. This gives a procedure on signs using at most $w$
reads. Every pattern is represented, so it gives the right report in every case.

For a nonconstant report the minimum depth is one. Ask all $n$ questions
together with the continuation for each answer pattern fixed in advance. This
can spend more work than an adaptive procedure. A constant report takes no
actions. Peak stock throughout is $n+2$.

### 3.2 Drawings that also allow a change of sign

Later we will want to use the same family before and after a Change. Here is a
useful detail of the lemma.

In its proof the individuals are drawn at orthonormal vectors $e_1,\ldots,e_n$.
For a pattern $s$ with $s_i=\pm1$, A and B are drawn at $u_s$ and $-u_s$, where

$$
u_s=\frac{t e_0+\sum_i s_i w_i e_i}
          {\sqrt{t^2+\sum_i w_i^2}}.
$$

The positive weights $w_i$ and $t$ work simultaneously for every pattern.
Reflect each axis with $s_i=-1$. All answers in that drawing stay the same,
since reflection preserves distances and averages. Now the anchors have the
**same** positions for every pattern, and individual $i$ is at $s_i e_i$.

Consequently we can flip any one sign by moving just its individual to the other
position. Every relationship independent of it is preserved. The drawings are
legal by the
[space representation theorem and its converse](../../space/formalized.md). They
exhibit allowed outcomes when the Observer imposes a strict preference. No axes,
weights, coordinates or dimensions are supplied to the Observer.

## 4. Exactly when do two representations preserve work?

### 4.1 Test the individual questions

For a representation Q, let $Q_j$ be the report giving the sign in role $j$ of
Q. Define

$$
k(P,Q)=\max_j L_P(Q_j).
$$

This is the cost of answering the hardest single Q question given P. We can now
give an exact test. For any positive integer $a$,

$$
L_P(f)\leq a L_Q(f)\ \text{for every report } f
\quad\Longleftrightarrow\quad k(P,Q)\leq a.
$$

For necessity choose $f=Q_j$. It costs one read in Q because both signs occur.
For sufficiency, by §3.1 take an optimal procedure asking individual Q
questions. Replace each such question by a procedure answering it from P in at
most $a$ reads. The input stays fixed. Every answer is the one for the very same
case, so even an adaptive sequence of questions works. The resulting procedure
costs at most $a L_Q(f)$.

Thus the greatest ratio $L_P(f)/L_Q(f)$ over nonconstant reports is exactly
$k(P,Q)$. A single Q question attains it. To compare both directions take the
larger of $k(P,Q)$ and $k(Q,P)$. For a family of sizes these two numbers are
bounded by a common constant exactly when all report costs agree within a common
constant factor in this fixed-size model.

### 4.2 Which changes preserve every minimum exactly?

Equality for every report holds precisely when the new signs are a permutation
of the old signs with any fixed selection reversed.

Indeed, if $k(P,Q)=1$, each Q sign is a nonconstant function of a single P sign.
It must copy or reverse that sign. If two Q signs used the same P sign, some
pair of values could never occur together. Every Q pattern occurs, so each P
sign is used exactly once. Conversely the Observer can translate each question
in either direction by asking the corresponding individual and, when necessary,
interchanging the two continuations.

For example, reverse every preference. Actually putting the individuals in those
relationships would require changing every one of them with the anchors and
roles fixed. Answering any question about the reversed signs costs exactly what
it cost before. The Observer need never construct the second arrangement.

### 4.3 How far apart can the costs be?

Return to §1 with $n$ individuals. Call the original representation P. Make Q by
replacing the last sign with the oddness of the entire pattern. Applying this
rule twice restores the last sign. Each A among the first $n-1$ reverses it
twice.

Every procedure for oddness on P must inspect each sign on every path in the
individual-sign model. Otherwise changing an unexamined sign would reverse the
report while leaving that path unchanged. Section 3.1 therefore forces $n$ reads
in the worst case even with Collection questions.

| Report about the original case    | Reads in P | Reads in Q |
| --------------------------------- | ---------: | ---------: |
| Is the number favoring A odd?     |        $n$ |        $1$ |
| Does the last individual favor A? |        $1$ |        $n$ |

These are the largest possible ratios. Any nonconstant report needs at least one
read and all $n$ signs suffice. Both reports have the same minimum depth and
peak stock in either representation.

There is no single best representation for all reports when $n>1$. Start with
any proposed best representation. Ask for the oddness of its signs. The
reversible replacement above makes that particular report cheaper.

### 4.4 Does the test require strict preferences?

The argument of §4.1 also works for other read-only representations. Suppose Q
has a fixed list of available elementary questions on designated roles and each
case determines the answer to every one. The answers can include ties. For
instance, a case could specify the answers to all ordinary questions about four
individuals, with any consistent drawing allowed. Give P its own questions about
the same cases.

To bound minimum work in P by $a$ times minimum work in Q for every finite
report, it is necessary and sufficient that P can answer each elementary Q
question within $a$ reads. Each question is itself a reporting problem costing
at most one read in Q. Conversely, substituting its P procedure at each branch
preserves the whole sequence of answers, since all are fixed by the case. This
proves the test in that direction. When both representations satisfy the
hypothesis we can apply it in both directions.

Why did we need §3? Knowing which anchor each individual favors needn't
determine the answer to a question about their Collection. Different drawings of
the same case may give different answers. Section 3 lets us restrict the
questions needed for optimal work to ones whose answers **are** fixed by the
case. In §§5–7 we return to strict preferences.

## 5. What cost belongs to the problem?

### 5.1 Count the cases for each report

Take sixteen cases, so four preferences suffice to distinguish them. Suppose
twelve cases call for one report and four for another. Can we arrange the cases
so one read always gives the answer?

A single sign separates eight cases from eight. Neither report covers exactly
eight. But two signs divide the cases into four groups of four. Give one group
to the less frequent answer and the other three to the more frequent one. The
remaining two signs distinguish the cases within each group.

For each report $y$, write $m_y$ for the number of cases requiring $y$. Keep the
reports fixed while we change the representation.

**Theorem.** For $0\leq d\leq n$, some reversible representation permits a
procedure using at most $d$ reads exactly when

$$
2^{n-d}\ \text{divides every }m_y.
$$

For necessity use §3.1. Consider one reachable terminal branch in a procedure on
individual signs. If it inspected $j$ distinct signs, every assignment of the
other $n-j$ signs follows that same branch. It covers exactly $2^{n-j}$ cases,
even if some questions were repeated. Since $j\leq d$, this number is divisible
by $2^{n-d}$. Add the disjoint branches giving report $y$.

For sufficiency divide the cases for each report into groups of exactly
$2^{n-d}$. There are $2^d$ groups in total. Assign each group a different
pattern on the first $d$ signs. Within each group assign every pattern of the
remaining signs once. The first $d$ questions now determine the report. Their
answers select fixed terminal branches. Every case is still represented
uniquely.

Thus the intrinsic minimum **within this class of representations** is $n$ minus
the largest $j$ for which $2^j$ divides every report count. For a constant
report that minimum is zero.

### 5.2 Which larger costs can occur?

For a nonconstant report **every integer from that minimum through $n$ occurs as
the exact minimum work in some representation**.

Choose any such $d$. The divisibility condition still holds, so use the groups
of §5.1. Choose a report having the fewest groups among the ones that occur. At
most half the groups give this report. Assign one of its groups the pattern of
all B's on the first $d$ signs.

There are at least $2^{d-1}\geq d$ groups giving other reports. Assign $d$ of
them to the patterns obtained by switching just one of those first $d$ signs to
A. Assign the remaining groups arbitrarily. Within every group, again use all
patterns of the remaining signs.

Start with the all-B pattern. Changing any one of the first $d$ signs alone
changes the required report. Therefore a procedure on signs must inspect all $d$
on this input. Section 3.1 gives the worst-case lower bound, and reading the
first $d$ signs suffices.

For four signs the possibilities are as follows.

| Cases for each report | Possible minimum worst-case reads |
| --------------------- | --------------------------------- |
| 16                    | 0                                 |
| 8, 8                  | 1, 2, 3, 4                        |
| 12, 4                 | 2, 3, 4                           |
| 6, 6, 4               | 3, 4                              |
| 15, 1                 | 4                                 |

We can now answer a different invariance question. Fix one nonconstant reporting
problem and allow **all** these representations. Its minimum work stays the same
throughout exactly when at least one report occurs an odd number of times. In
particular, asking whether everyone originally favored A always takes $n$ reads
in the worst case. Just one case says yes.

### 5.3 How much depends on using every pattern?

Give us one more individual. Keep all the original signs and use the extra one
to indicate the answer to any yes-or-no question. The case is still recoverable.
But now only half of the $2^{n+1}$ patterns are permitted. Even the question
about everyone favoring A takes one read on a promised correct input.

The lower bound of §5.1 counted every completion of the unexamined signs. The
additional promise invalidates that step. If someone offers the extra sign as
evidence and we must check it, we have another task again. Fix the extra sign at
A and ask whether it correctly asserts unanimity. On that restriction the
original $n$ signs can vary freely and the answer is exactly the unanimity test.
The lemma of §3 applies to all $n+1$ signs before we fix the extra one. Checking
the claim still needs at least $n$ reads in the worst case.

## 6. Who pays for the representation?

### 6.1 Two different starting points

Suppose we start with A and B and a **specified case**. We may choose a fixed
prescription for that one case. Require each fresh individual to receive its
final placement before creating the next. Keep all earlier individuals fixed and
leave just the required stock.

Every pattern in §2.3 costs exactly $n$ creations and $n$ imposed decisions.
Create each individual and impose its specified preference. Without an imposed
decision a tie is possible and subsequent placements cannot repair it. This is
the
[construction argument for groups](../relationships/the_costs_of_construction_execution_and_verification.md#51-constructing-the-groups).
The bound is the same for every reversible assignment of cases.

Consequently even **adding that construction cost** to the independent execution
cost doesn't explain where the work of computing oddness went. Choosing a
separate prescription for each case allowed the answer to determine the
prescription. No procedure has yet taken an unknown case and found the required
signs of the second representation.

Now start with the original $n$ preferences already present. Require one
procedure to work on all of them. How much does it cost to rearrange these very
individuals so that someone else can answer the question with fewer reads?

### 6.2 The conversion rules

Keep the anchors fixed, maintain the same $n$ designated roles and use no extra
stock. A converter may read and may Change an individual by imposing which
anchor it favors. Each such write costs one $F$. The other signs stay fixed. All
consistent outcomes are allowed. The converter must produce the specified new
pattern on every run. Its assignment of patterns is reversible.

A fresh reader receives the converted arrangement and the fixed rule for
interpreting it. It gets no branch history. It must work on every configuration
presenting each converted pattern. It may only read. Keep the role names fixed
across conversion. A choice of which role to inspect that depends on the case
would itself need to be communicated.

The restriction to writing a strict preference matters. A Change imposing a
midpoint, for example, can force relationships that our conversion rule leaves
open.

### 6.3 Counting both stages on one input

We can follow such a conversion and a subsequent read procedure on the drawings
of §3.2. For any proposed finite work bound, use the questions from the bounded
branches of **both** procedures when choosing the drawings. If the procedures
exceed the proposed bound we already have our lower bound.

After a write use the drawing for the new pattern. Only the chosen individual
has to move. Each read of either procedure can now be followed by inspecting at
most one current sign. If the converter has already written that sign, its value
on this branch is known. Otherwise it is an original sign. Thus we can follow a
conversion by inspecting original signs and recording at a terminal branch which
positions retain their original signs and which receive specified values.

This is a way of analyzing a run. We count the actual writes even if they are
later overwritten. We can grant the converter knowledge of the signs it wrote.
The fresh reader must still ask for what it needs.

### 6.4 The exact cost of saving reads

Fix a limit $e$ on the fresh reader's worst-case reads for original oddness,
with $1\leq e<n$. Among all reversible assignments and converters under §6.2,
the minimum worst-case **conversion** counts are attained together at

$$
R_{\mathrm{convert}}=n-e+1,\qquad F_{\mathrm{convert}}=1,\qquad C_{\mathrm{convert}}=0.
$$

The minimum worst-case work for conversion and one reading together is $n+2$.
With $e=n$ we can leave everything alone and spend just $n$ reads.

#### A construction

Put $k=n-e+1$. Read the first $k$ signs. Replace the $k$th by the oddness of
those $k$, leaving it alone if it is already correct. This is the reversible
operation of §4.3 on the first $k$ individuals. At most one Change is required.
Since $k\geq2$, some inputs require it.

The fresh reader asks the $k$th individual and the remaining $n-k$. The oddness
of these $1+n-k=e$ signs gives the original answer. For example, with eight
individuals and a limit of three reads, prepare the sixth to report the oddness
of the first six. The reader asks the sixth, seventh and eighth.

#### Why the two procedures must overlap

Use the procedures on signs from §6.3. Write $x$ for the original pattern,
$T(x)$ for the converted one and $q$ for the fresh reader. The required equation
is

$$
q(T(x))=\operatorname{odd}(x).
$$

On **each** input every original sign must be inspected by the converter or
survive unchanged and be inspected by the reader. Otherwise flip that original
sign. The converter follows the same path and specifies the same writes. Either
the sign is overwritten and the two resulting patterns are identical, or the
reader never looks at the difference. Both cases would give the same report for
opposite answers.

Since $q$ uses fewer than $n$ reads, it cannot compute oddness directly on all
original patterns. Take an $x$ with $q(x)\ne\operatorname{odd}(x)$. Here we use
the fact that every pattern is a possible input to $q$. Running $q$ on $T(x)$
gives a different report from running it on $x$. On its path on $T(x)$ it must
therefore inspect some position whose sign changed. Otherwise the same path
would have occurred on $x$.

That changed position had to be inspected by the converter as well. If the
converter overwrote it without inspecting it, the original sign would be lost.
Thus all $n$ positions have been inspected and one has been inspected twice. A
write was necessary on **this very input**. Consequently

$$
R_{\mathrm{convert}}+R_{\mathrm{read}}\geq n+1,\qquad
F_{\mathrm{convert}}\geq1.
$$

Subtracting the reader's limit $e$ proves the conversion bound. Counting the
write proves the combined bound. The construction attains both. The same
coverage argument gives $n$ when no reduction in reads is required.

## 7. When does conversion pay?

Prepare once and let $m\geq1$ independent readers each report the original
oddness. They use the same converted input. No answer or record of a run passes
from one reader to another. Each must be able to answer from the input alone.
Count all their work, even if they read in parallel.

Under the conversion rules of §6.2, the exact minimum worst-case work is

$$
\min\{mn,\ n+1+m\}.
$$

Leave the input alone and spend $n$ reads each time, or use the complete oddness
conversion and spend at most $n+1$ actions once and one read each time. For
$n=1$ use the first procedure.

For the lower bound choose the drawings for the converter and all $m$ readers
together. If every resulting reader on signs also computes oddness directly on
every original pattern, each must inspect all $n$ signs on every pattern,
including the converted ones. That costs at least $mn$.

Otherwise choose one reader that would err on some original pattern $x$. The
overlap argument of §6.4 uses just that error. Conversion and this reader
together cost at least $n+2$ on $x$, even if we gave the reader no advance
limit. Every other reader needs at least one read on the same converted input. A
procedure stopping before its first question would always give the same answer.
The total is at least $n+1+m$.

For eight individuals the two procedures give the following worst cases.

| Independent readings | Leave the input alone | Convert once | Minimum work |
| -------------------: | --------------------: | -----------: | -----------: |
|                    1 |                     8 |           10 |            8 |
|                    2 |                    16 |           11 |           11 |
|                    3 |                    24 |           12 |           12 |
|                   10 |                    80 |           19 |           19 |

Conversion saves work exactly when $(m-1)(n-1)>2$. The inequality compares the
two displayed procedures. They tie at equality.

There is a price in depth. With enough parallelism the original $mn$ reads can
all occur in one layer. In the second procedure we first read the originals,
then Change the last individual when needed, then let the readers inspect it.
With $n>1$ those three layers occur in the worst case. Both procedures keep
exactly $n+2$ individuals.

If the readers could simply trust a previous report, the requirement would
change. A single computation could then supply everyone. The independence
condition is what makes the number of uses matter here.

## 8. How can we tell if our representation is optimal?

Suppose we already have a representation. Section 5 tells us how few reads we
could get away with if we were willing to change it. Can we tell whether the one
we have is already that good?

### 8.1 What are we trying to minimize?

Keep three questions separate.

1. If someone supplies this arrangement, can another representation guarantee
   less work on the same cases?
2. Starting from a specified input, what is the least work needed to prepare
   **any** representation that fast?
3. If we pay for preparation and use together, would a slower representation be
   cheaper overall?

The first two minimizations in this list can give different advice from the
third. In §7 an arrangement that permits the cheapest possible reading is more
expensive for one use than leaving the input alone.

Here is a general way to prove optimality.

- Fix the starting configuration, the allowed representations and the goal in
  the same terms for every competitor. Specify the evidence a verifier receives
  and the form in which the answer must be returned.
- Find a requirement common to **all** the representations. Counts of cases are
  one example. Another is that, if we run the preparation, solver and any
  required translation of the answer together, we have solved the original
  problem. A lower bound on that problem applies to the whole run.
- Exhibit a preparation and a procedure meeting the bound. Include their helpers
  in peak stock and their dependencies in depth. For a combined lower bound make
  the charges on compatible runs.

When resources have separate budgets we can certify an optimal choice without
adding them. Suppose a candidate meets all the limits at once. For each positive
limit in turn, lower it by one and leave every other limit in place. If we can
rule out **every** representation under each of these tighter sets of limits,
the candidate is Pareto optimal. Any strict improvement would fit at least one
of those sets. This works for integer counts of actions, layers or individuals,
and also for separate limits on preparation, execution and verification.

For an application where the result itself has to be constructed, see
[the GCD paper](../gcd/the_cost_of_finding_the_gcd.md#101-can-a-change-of-representation-make-the-gcd-cheaper).

### 8.2 An exact test using the positive cases

Take a yes-or-no question. Suppose the answer is yes on exactly $2^{n-g}$ cases,
where $1\leq g\leq n$. Use the reversible representations of §2.3. The best
worst-case read count is $g$ by §5.1.

**Theorem.** A particular representation attains $g$ exactly when there are $g$
positions that have the same specified signs on every yes case. The signs at
different positions can differ.

For example, suppose four of sixteen cases say yes. If every yes pattern has A
first and B third, ask just those two questions. There are only four patterns
with those signs. They must all be yes cases.

In general, fixing $g$ signs leaves $2^{n-g}$ patterns, so the same argument
proves sufficiency. For necessity follow an accepting branch of an optimal
procedure on signs. By §3.1 we may use such a procedure. After testing $j$
distinct positions, that branch accepts $2^{n-j}$ patterns. It cannot accept
more than all the yes cases, so $j\geq g$. If the whole procedure costs at most
$g$, that one branch accounts for **every** yes case. Its $g$ positions have the
required fixed signs.

There are two useful consequences.

- To prove optimality, it suffices to deduce the $g$ common signs from the goal
  and prove the count. We don't have to list the cases.
- To disprove it, exhibit yes cases between which more than $n-g$ positions
  vary. No $g$ positions can then stay fixed. In fact, in the individual-sign
  model **every** accepting path now costs at least $g+1$. Even one shorter
  accepting path would have exhausted the yes cases. We will use this stronger
  fact in §9.

For instance, let the four yes patterns be AAAA, AABB, BBAA and BBBB. The first
and last alone disprove optimality. Here the question asks whether the first two
signs agree and the last two agree. On AAAA, changing any one sign reverses the
answer, so all four reads are necessary in the worst case. The best
representation needs only two.

### 8.3 What if we have a different number of yes cases?

There is also an exact procedure for any supplied finite table of reports. Fix
some of the signs and let $H$ be the remaining patterns. If every pattern in $H$
requires the same report, put $D(H)=0$. Otherwise let $H_{i,A}$ and $H_{i,B}$ be
the two parts obtained by asking about an unfixed position $i$. Put

$$
D(H)=1+\min_i\max\{D(H_{i,A}),D(H_{i,B})\}.
$$

Here $D$ counts reads along the worst branch of a sequential question tree. A
parallel schedule for the same task can have fewer layers.

The first question of any procedure has to leave enough reads for either answer.
Conversely we can ask a minimizing question and use the corresponding procedure
for each part. Induction on the number of unfixed signs proves the formula.
Asking a sign already fixed can always be omitted.

Compute this once for each restriction needed. Each position is unfixed, A or B,
so there are at most $3^n$ restrictions. This avoids listing all procedures. It
can still be expensive. Compare the result on the entire table with the minimum
of §5.1. Equality certifies the supplied arrangement.

The [finite check](check_optimality.py) compares the two read counts. Give one
report per pattern in alphabetical order. For the last example of §8.2 the table
is `1001000000001001`, with 1 for yes. The check returns four reads here and two
in the best representation. This analysis takes place before the Observer runs
the procedure.

### 8.4 Can we also find the exact preparation cost?

The report table alone doesn't specify what we started with. Supply the
reversible assignment $T$ from original signs to new ones. Use the conversion
rules of §6.2. For each original pattern $x$, write down a list of instructions.
At each position put a dash if the sign stays the same and otherwise put the
sign that must be imposed. Give the list a price of one action for each position
without a dash.

Use the recursion of §8.3 with these lists as reports. When every remaining case
has the same list, return its price instead of zero. The result is the minimum
worst-case work to prepare this particular representation.

For sufficiency ask the questions of the resulting tree, then carry out the list
at the terminal branch. For necessity follow any converter on the drawings of
§6.3. Each branch inspects original signs and leaves some positions overwritten
with specified signs. An overwritten position must have been inspected before
its original sign was lost. Otherwise flipping that sign would give the same
final pattern on the same branch, contradicting reversibility.

Thus each terminal branch knows which signs actually differ from their
originals. All cases reaching it require the same list, and the writes on that
branch cost at least the price of the list. This proves the lower bound even for
a converter that interleaves reads and Changes.

For example, interchange AA and AB and leave BA and BB alone. Ask the first
individual. On B stop. On A ask the second and reverse its sign. The worst case
costs three actions. In the new representation the second sign alone answers
whether the original pair had an odd number of A's. The
[check](check_optimality.py) accepts both the report table and the assignment.
It gives separate minima for preparation and reading. Adding those bounds gives
an upper bound on combined work. The next section shows how to prove a combined
lower bound across representations.

## 9. What does it cost to prepare an optimal representation?

### 9.1 A test with several groups

Give the Observer $g$ designated groups of $d$ individuals besides A and B, with
$1\leq g<d$. Let $n=gd$. Every sign pattern is possible. Ask whether **every
group has an odd number favoring A**.

Take two groups of three. With the original preferences we may have to ask all
six questions. Instead we could use the last individual of each group to record
its oddness, as in §4.3. The fresh reader asks just those two individuals.

Could another way of arranging the six individuals give us the same two reads at
a lower preparation cost? Allow any reversible assignment of the patterns, even
one mixing the groups. Start with the existing preferences and use the
conversion rules of §6.2. A fresh reader and an independent verifier get the
resulting representation with no history. The proposal for verification is a yes
or a no.

### 9.2 What must an optimal representation look like?

Choose the first $d-1$ signs of each group arbitrarily. Exactly one last sign
makes that group's count odd. Thus there are $2^{g(d-1)}=2^{n-g}$ yes cases. By
§8.2 the optimum is $g$ reads. The proposed representation attains it, and so
does any representation with $g$ signs fixed across its yes cases.

Checking a proposed answer also has minimum worst-case cost $g$ in such a
representation. A solver can accept when its report agrees with the proposal. A
verifier can solve by checking a fixed proposal of yes. The conversions only
redirect terminal branches. Thus the same test certifies both minima.

### 9.3 The price of attaining those minima

**Theorem.** To prepare any representation attaining the $g$-read minimum
requires at least $n$ reads and $g$ imposed decisions on a single input. These
counts are attainable together. The minimum preparation work is therefore $n+g$
under this requirement.

For the upper bound read the original preferences and apply the reversible
replacement to each group. Change at most one individual per group by one strict
preference. We need no additional individuals.

For necessity, let $K$ be the $g$ positions fixed on all the converted yes
cases. In the **original** arrangement prescribe the opposite sign at every one
of those positions. Since $d>g$, each group still has at least one free member.
Fill the remaining positions so that every group has odd count. This constructs
one original yes case without inspecting any of the other cases.

On this case every position in $K$ must change. Each requires an imposed
decision. Now follow the conversion on the common family of drawings of §§3.2
and 6.3. Suppose it never inspected the original sign at some position. Flip
just that original sign. The new case says no. Yet the converter follows the
same branch with the same writes.

- If it overwrites the missed sign, the two converted patterns coincide.
- If it leaves the missed sign alone, the position is outside $K$ since every
  member of $K$ changed. Both converted patterns agree on $K$, which already
  determines acceptance.

Both are impossible. Thus the converter must inspect all $n$ signs. A question
about an arbitrary finite Collection still reveals at most one of them on the
chosen drawings.

It follows that making the representation, solving and independently verifying a
correct report require $n+3g$ work in the worst case **if we require an
execution-optimal representation**. On the same yes case the reader needs at
least $g$ reads. So does the independent verifier on a proposal of yes. Both
face the accepting-path bound of §8.2. We may include their questions in the
same family of drawings.

For two groups of three the preparation costs eight actions. Finding the answer
and checking it cost two each. The stock stays at eight individuals including
the anchors. We can read all six originals together, then make the two Changes
together. With a wait between stages the reader takes one further layer and the
verifier one more. If we only want one answer, reading all six originals
directly costs six, compared with ten for preparing and reading the new
arrangement.

### 9.4 When is the combined cost optimal?

Drop the requirement that a fresh reader use only $g$ reads. Pay once for
preparation and ask $m$ fresh readers as in §7. If $m\geq2g+1$, the least
worst-case total work over **all** reversible representations under §6.2 is

$$
n+g+mg.
$$

Our construction attains the bound. If a representation has the $g$ common signs
of §8.2, the input of §9.3 forces $n+g$ for preparation and $g$ for each
reading.

Otherwise take any original yes case on the common family of drawings. Each
reader must spend at least $g+1$ reads by §8.2. Preparation and the first reader
together must inspect every original sign. If they missed one, flipping it would
change the answer without affecting their observations. Therefore the total work
is at least

$$
n+(m-1)(g+1)\ \geq\ n+g+mg
\qquad\text{when }m\geq2g+1.
$$

The threshold is sufficient. We have not proved that it is the earliest point at
which this representation becomes optimal. For two groups of three and five
readers we have proved a minimum of $6+2+5\cdot2=18$ actions. Leaving the input
alone takes 30 in the worst case.

The proof used two features of the original yes cases. Flipping any one sign
gives a no case, and any assignment on $g$ positions extends to a yes case. The
same lower bounds apply to any question with these two properties and $2^{n-g}$
yes cases. To certify the combined minimum we still need a construction meeting
them.

## 10. What if we change how we write the prescription?

Consider the eight preferences again. This time we must report oddness and then
let eight independent readers report the individual preferences. We allow twelve
reads in all. How long a prescription do we need?

One answer is 2,821 binary positions. Another is six. These are both **minimum**
lengths. The same procedure attains them, on the same inputs, asking exactly the
same questions. The difference is whether we have to list every successor
separately or can give one rule for a whole table. The
[description paper proves both minima](../description/how_much_can_a_prescription_save.md#63-what-if-we-write-the-rule-once).

### 10.1 Which two budgets have to move together?

Fix the task, including the representation of the input and the required result.
Use two ways A and B of writing prescriptions. Each binary listing has a fixed
meaning for the whole task family or is invalid. Only procedures correct on the
whole family compete. We can compare conventions that express different
procedures.

Suppose a prescription of length at most $\ell$ in A can be replaced by one of
length at most $s(\ell)$ in B. Suppose the replacement meets a work limit $g(w)$
on each input where the original meets $w$. Meeting a limit requires a run on
that input and compliance by **every** permitted run. The same replacement must
work throughout.

If this holds for every competitor, the
[minimum worst work through size $n$](../algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain)
satisfies, whenever the A minimum is finite,

$$
W_B^*(n,s(\ell)) \leq g\big(W_A^*(n,\ell)\big).
$$

Take a winning A prescription and use its replacement on every input through
$n$. We can also start with a work budget $w$ and minimize the length needed to
meet it through size $n$. Write that minimum as $L^*(n,w)$. Applying the same
argument to a shortest qualifying A prescription gives

$$
L_B^*(n,g(w)) \leq s\big(L_A^*(n,w)\big).
$$

If §2.2 supplies the execution guarantee, we can take $g(w)=aw+b$. We still have
to bound the length of the replacement. To use a lower bound proved in A against
competitors in B, the useful direction is **from B to A**. A short, fast B
competitor would then give one in A within the translated limits.

A work limit can conceal which actions we saved. We can instead require that
whenever the A procedure stays within $(r,f,c)$ on an input, its replacement
stays within a specified triple $G(r,f,c)$ there. A single replacement must meet
all three limits together. We can include depth and stock in the same
comparison.

### 10.2 When does one replacement suffice?

Call an input and a proposed budget a test. The test specifies the corresponding
budget in B as well. For instance, on one input we might allow no creations,
while on another we need to limit reads. We can use any set of tests, including
one with no last input. Each test has a fixed meaning on each side.

Fix the two length limits $\ell$ and $m$. Say that a list of tests is attainable
if one competing prescription within the limit passes them all. The empty list
asks only whether a competitor fits.

**Theorem.** The following are equivalent.

1. For each A competitor fitting $\ell$, some B competitor fitting $m$ passes
   every test that the A competitor passes.
2. Every list of at most $2^{m+1}-1$ tests attainable in A is attainable in B.

The first condition gives the second for lists of any length. For the converse,
fix one A competitor. List all eligible B descriptions, including the empty
description if eligible. There are at most $2^{m+1}-1$. If none works, choose
for each one a test the A competitor passes and it fails. The A competitor
passes the entire resulting list. Every eligible B description fails on that
list, contradicting the second condition. This also covers an empty supply of B
descriptions.

This extends the
[fixed-budget argument](../algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain)
to changing the listing convention and the execution requirements together. We
have bounded the number of tests needed to exhibit failure. Their input sizes
can still be arbitrarily large. The proof neither decides correctness nor gives
an Observer a procedure for finding a replacement. In particular the replacement
may solve the task by a different algorithm.

### 10.3 Can it really take that many tests?

Yes, even for individual Similarity questions. Let $k=2^{m+1}-1$. Put $k$
individuals in a prescribed order and ask who is the first to favor anchor A.
Allow a report that nobody does. Use a procedure that asks all $k$ questions in
order and gives the report at the end. Each history of answers leads to a fixed
report. Call this the full scan.

Name the individuals, in order, by the binary strings of length at most $m$. For
each individual make one variant of the scan. On the branches reporting that
individual, ask its question once more and give the same report for either
answer. All other branches are unchanged.

Give these same procedures two listing conventions for this fixed task.

- In B each string of length at most $m$ gives the variant for the individual it
  names. Longer strings give the full scan.
- In A the empty string gives the full scan. For a nonempty string, remove the
  first position and use B.

Take length limits zero in A and $m$ in B. Use tests of the form “on this input
use at most $w$ reads,” with the same $w$ on both sides. Take any list of fewer
than $k$ tests passed by the full scan. Some individual is never the required
report on that list. Its variant uses exactly $k$ reads on every listed input,
so B passes too.

Now take one input for each individual, with that individual alone favoring
anchor A. Allow $k$ reads on each. Every B competitor within the limit fails its
own test. This proves the bound is sharp. There are two ways to repair the
failure. With $m+1$ positions B can prescribe the full scan. With one extra read
allowed on each test even B's empty listing suffices.

The extra read is deliberate. We are measuring how many tests a comparison of
**arbitrary conventions** can require. This example gives no lower bound of
$k+1$ on the task with unrestricted prescriptions.

### 10.4 When does only the length change?

Suppose we can expand a short notation into an ordinary listing before
execution. If every expansion of a listing of length at most $\ell$ has length
at most $s(\ell)$, §10.1 applies with the execution budgets unchanged. Every
test of the expanded procedure has exactly the same outcome. The reverse
direction needs its own length bound.

For example, prefix a listing of length $j$ with $e(j)$ ones and one zero, where
$e$ is a fixed nondecreasing function. Accept only prefixes of the prescribed
length. Removing the prefix recovers exactly the original listing. The new limit

$$
s(\ell)=e(\ell)+1+\ell
$$

admits exactly the same prescriptions as the old limit $\ell$, since $s$ is
strictly increasing. If $\ell$ was the shortest length meeting an execution
requirement, $s(\ell)$ is now the shortest. Any shorter valid listing would
strip down to fewer than $\ell$ positions.

For $e(j)=2^j$ the increase exceeds any proposed bound $aj+b$ for some length
$j$. For instance, take $k=2a+b+1$ and $j=2k$ for natural $a,b$. Then
$2^j>k^2\geq aj+b$. Reversibility alone gives no constant factor for lengths. In
the opening example the increase comes from spelling out a shared rule. There
the expansion bound is attained by a prescription of minimum length.

If the Observer must **produce** the expanded table, constructing it is a task
with its own costs. If the rule is supplied as data and interpreted during
execution, include the actions used to find and follow instructions. An identity
of runs for two ways of writing fixed branches gives neither cost for free.

## 11. What survives every change of notation?

### 11.1 Can a task force a long prescription?

Suppose I've found a correct procedure that meets your work limit. I'll give it
the empty listing. For every other procedure, put a one in front of its old
listing. I've changed which procedures are easy to write and kept every
procedure available.

In fact **any** nonnegative integer $j$ can be the shortest length for that
requirement. Reserve strings of length $j$ for the procedure I found. Leave
shorter strings invalid. For longer strings discard the first $j+1$ positions
and use the old convention. This preserves every old prescription and introduces
no new one. The same argument applies to a whole set of execution requirements
met by one procedure.

Here and throughout §11 we fix the task, its input representation, the permitted
procedures and what their runs cost. We allow any change of notation that lists
exactly those procedures. We can give a particular procedure a short name in the
convention. We cannot give that name a different meaning on each input.

There is a different question with a much stronger answer. **How short can we
make the prescriptions for all the optimal choices at once?** We must now choose
the convention once and live with it.

### 11.2 Which choices have to be kept?

Give each correct procedure a cost profile. For example, record its worst
$R,F,C$ on a specified set of inputs, taking the maximum of each separately over
all allowed runs. Alternatively, give each input its own three limits. An
improvement must be at least as good in every coordinate. We can also include
depth, stock or the worst value of a price computed on each run.

Write $S$ for the set of attainable budgets. A budget $b$ belongs to $S$ if a
single procedure has profile at most $b$. A different procedure can win for each
$b$. The
[Pareto frontier](../algorithm/the_cost_of_an_algorithm.md#66-what-is-the-complexity-of-the-problem)
$\mathcal{M}$ consists of the minimal members of $S$.

Suppose every attainable budget has some member of the frontier below it or
equal to it. Then

$$
b\in S \quad\Longleftrightarrow\quad
\text{some }v\in\mathcal{M}\text{ satisfies }v\leq b.
$$

Thus two collections of procedures give the same answer to **every** budget
question exactly when they have the same frontier, provided both satisfy this
condition. In particular a change of notation preserving the procedures
preserves every one of these answers. It may change which are attainable within
a given description limit.

For a fixed finite list of natural number costs the condition always holds, and
$\mathcal{M}$ is finite, by the
[finite frontier argument](../bounds/how_to_find_bounds.md#48-why-every-frontier-is-finite-at-a-fixed-size).
We can also admit infinity for an unbounded cost. Each coordinate still has a
least value on every nonempty set of values, and every infinite sequence still
has an infinite nondecreasing subsequence. A procedure must have a run on every
required input. An absent run cannot establish a finite cost bound.

### 11.3 How many short descriptions suffice?

Fix a description limit $m$. We want **each** attainable budget to remain
attainable by some listing of length at most $m$, all in the same convention.

**Theorem.** Such a convention exists exactly when both conditions hold.

1. Every attainable budget has a minimal attainable budget at or below it.
2. There are at most $2^{m+1}-1$ distinct minimal attainable budgets.

The proof works for any partially ordered set of profiles. When a finite
selection suffices, the least number of different procedures needed to preserve
all attainable budgets is exactly the size of the frontier.

For necessity, collect the profiles of the short prescriptions. Every budget in
$S$ has one of those profiles below it or equal to it. For a minimal budget
there can be only equality. Two different minimal budgets therefore require
different prescriptions. There are only $2^{m+1}-1$ binary strings available,
including the empty one.

We also need to prove the first condition. Given any attainable budget, take a
minimal member among the finitely many short profiles meeting it. If any
procedure could improve strictly on that profile, some short procedure would
meet the improved budget too. This contradicts the choice of a minimal member.
So the profile we selected is minimal among all competitors.

For sufficiency, take one winning prescription for each minimal budget. Give
each a different string of length at most $m$. Leave unused short strings
invalid. On any longer string discard the first $m+1$ positions and use the old
convention. Every old procedure remains available. By the first condition the
short names already cover every attainable budget.

This counts whole procedures from which we can choose **before** a run.
Continuations available **during** a run are a different count. If several
procedures share most of their instructions, we can exploit that in their
listings, but a single fixed listing still cannot attain two different minimal
profiles.

For instance, to ask whether anybody favors A, an optimal worst-case read bound
needs just one procedure. If we require every attainable choice of read limits
on the separate preference patterns, the
[exact number of procedures](../description/how_much_can_a_prescription_save.md#57-how-many-search-orders-do-we-need)
is $n!$. The task and the permitted questions are unchanged.

### 11.4 What if we have infinitely many requirements?

Think of all the tests a procedure **fails** as its profile. Compare these sets
by inclusion. A budget now specifies the failures we will allow. Passing all the
tests in a set $T$ is exactly the requirement that the failure set be contained
in the complement of $T$. This includes the question of whether one finite
prescription meets an entire sequence of cost limits at all sizes.

The theorem still applies. The first condition now matters. For an example about
the logic of tests, number them from zero and suppose the available profiles are
precisely the sets of failures

$$
\{j,j+1,j+2,\ldots\},\qquad j=0,1,2,\ldots
$$

Every such profile can be improved by passing one more test. The frontier is
empty even though competitors exist. No finite selection can preserve all their
successes. This example describes sets of test results and makes no claim that a
particular geometric task realizes them.

In general the full collection of jointly attainable requirements survives every
change of notation. A finite frontier can replace that collection exactly under
the conditions of §11.3. Finding the winning procedures or constructing a book
of short names may require work. The proof counts how many names suffice once we
have the procedures. It gives no construction algorithm for finding them from a
task description.

## 12. What have we made independent of representation?

There are three different minima we can ask for even with the same goal.

- Given a representation, how few actions suffice? Section 4 tells us exactly
  how much changing it can affect all read-only reports on strict preferences.
- Free to choose a reversible representation of the specified size, how few
  reads suffice? Section 5 gives the answer from the counts of cases.
- Given an existing presentation, how much should we spend changing it? Sections
  6–9 compare the savings with the cost of conversion for one or several groups.

The second number is independent of which representation we happened to start
with. It still depends on which representations the problem allows. An extra
individual with a promised relationship changed the answer in §5.3. Even a fixed
starting point leaves a choice about whether results may be reused.

For the prescription itself, §10 tells us how to compare two conventions. We can
preserve every execution cost and still change the minimum length drastically. A
bound on length has to travel with the convention in which we proved it.

Section 11 gives a quantity independent of the notation for the prescription.
When finitely many procedures suffice to preserve all the execution choices, the
least number needed is the number of distinct optimal profiles.

### 12.1 Open problems

For the groups of §9, which representations minimize total work for fewer than
$2g+1$ readers? How does the answer change if a group can have $g$ or fewer
members?

Which parts of the single-question test of §4 survive when a correct result must
be constructed? A translation would have to explain how to perform writes and
preserve every relationship needed by later questions.

What conversion bounds hold if a Change may impose other elementary
relationships, or if we can create additional individuals? In particular, can we
establish an exact cost for preparing evidence that helps an independent
verifier who must check its validity?

Which of the best encodings in §5 can be constructed by one fixed procedure as
the size varies? Counting the cases establishes the existence of a finite
assignment at each size. Finding that assignment from a varying request can
itself be a computation.

For which classes of prescriptions can we turn the existence result of §10.2
into a procedure that constructs a replacement? What does that construction
cost, and when can a smaller set of tests certify failure?

How does the answer in §11.3 change when the convention must itself have a
bounded description, or when the Observer must construct it from the task?

## Lean checks

The [Lean project](lean/README.md) checks the reduction and simulation of reads,
divisibility and grouping, reversible oddness, overlap, §7 for a fixed reader,
the test of §8.2 and the lower bounds of §9. It also checks the transfer theorem
of §10, the sharp example, the change of notation and the general results of
§11. The common drawings across Changes, the full range of read counts and the
extension in §7 to different readers are proved in the text.
