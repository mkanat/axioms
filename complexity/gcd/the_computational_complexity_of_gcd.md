# The Computational Complexity of GCD

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Three individuals on a line give us two adjacent lengths. Produce a pair of
individuals separated by their greatest common measure. If we can change the
relationships of working individuals, how many do we need to create? What does
it cost to use so few?

Let $N$ bound the number of copies of the answer spanning the entire segment.
With ordinary and half-distance questions, two helpers suffice for logarithmic
work through any chosen cutoff and are necessary from seven onward. Within the
class of procedures that place points by reflection and bisection, two helpers
can also attain the exact minimum number of reads. Yet for sufficiently large
cutoffs, every procedure in this class limited to two helpers takes more
worst-case work than a particular procedure using four.

We explain this separation by following what remains of a calculation when the
Observer has established the exact input ratio. We then examine the costs of
constructing the input, producing and checking a result, and choosing an
algorithm. We distinguish bounds on the task from exact costs of particular
algorithms and measurements on machine integers.

## 1. What is left to do when we know the answer?

Suppose X is three eighths of the way from A to B. The two arms AX and XB
contain three and five copies of their greatest common measure. Can we point to
two individuals one copy apart?

That depends on how we got here.

First, construct X by bisection. Put a point halfway along AB, then one halfway
from A to that point. Bisect the interval between the two new points to make X.
Either endpoint of that last interval, together with X, gives the answer.

Now start with just A, X and B. We have to find out where X lies. Follow one
branch of a
[two-helper calculation](papers/two_helper_bound.md#1-where-does-the-extra-work-occur).
Use eighths of AB in the drawing to see what each answer establishes.

1. Compare the arms. AX is shorter, so X is below the midpoint.
2. Reflect A through X to make Z. Twice AZ exceeds AB, so X is above a quarter.
3. Reflect A through Z to make Y. Now Y is beyond B. Twice BY equals BA.

The last answer fixes Y at twelve eighths and X at three eighths. Look at the
five positions we have. The smallest separation is two eighths.

![Bisection retains a unit next to X. After the comparison, changing Y from 12 to 7 produces a unit next to B.](figures/eighth.svg)

_Figure 1._ The numbers are for the proof. The same three input positions occur
in every row. The highlighted segments are possible reports.

Change Y to the midpoint of Z and B. Now we can report BY. This placement
requires two imposed Similarity decisions. We can make it without asking another
question.

The calculation raises two questions about **every** proposed method. How much
work is unavoidable in distinguishing the input from nearby possibilities? How
much of that work can also supply the pair we need to report?

## 2. How much work does the task require?

### 2.1 The input and the accounts

Follow
[The Cost of Finding the Greatest Common Divisor](the_cost_of_finding_the_gcd.md#2-the-family-of-tasks).
The three given individuals stay fixed. X is strictly between A and B. The arms
have a common measure. The Observer receives no coordinates, dimensions, unit,
integers or factors. A placement must be possible in every case still under
consideration, and the procedure must succeed for every permitted outcome.

For the analysis write the lengths as $pg$ and $qg$, with $p,q$ positive and
coprime. The greatest common measure is $g$. Put

$$
n=p+q,\qquad t=\frac{AX}{AB}=\frac p n,\qquad g=\frac{AB}{n}.
$$

For integer lengths $a,b$ the size is $(a+b)/\gcd(a,b)$. Thus 6 and 10 give the
same shape as 3 and 5. Both have size eight. The Observer can start working on
the lengths as given.

Require correctness on every commensurable input. Measure the worst run with
$n\leq N$. A prescription can be prepared for a particular cutoff. The Observer
never receives $N$ and cannot assume that a larger input is impossible. When no
input within the cutoff remains possible, the prescription can continue with a
general solver. We count the execution on the tested inputs separately from
[writing the prescription](../description/how_much_can_a_prescription_save.md).

Use the [algorithm paper's accounts](../algorithm/the_cost_of_an_algorithm.md).
Each read costs one $R$, each imposed Similarity decision one $F$, and each
creation one $C$. A Change spends the decisions specifying it. Peak stock here
is $3+C$. At unit prices the work on one run is $W=R+F+C$.

Ordinary questions compare two distances from one subject. A half-distance
question halves one distance in that comparison. These are the **elementary**
questions. Charge a compound construction for all the actions used to perform
it. The **affine class** further requires each placement to be a forced midpoint
or reflection of two existing individuals, each specified by two decisions. If
$U$ counts Changes, then $F=2(C+U)$ in this class.

### 2.2 Why a logarithm appears

There are $L(N)=\sum_{j=2}^N\varphi(j)$ distinct reduced positions through $N$,
where $\varphi(j)$ counts positive integers below $j$ coprime to it. This grows
quadratically. Could one procedure use the same instructions to give the right
length throughout an interval of positions?

Arbitrarily close to any given position there are fractions with arbitrarily
large reduced denominator. Their answers tend to zero, while a pair separated by
a positive distance remains separated under sufficiently small changes. Thus a
correct execution must locally isolate the input. This applies even to the input
with arms 1 and 999, where the answer is already present.

The
[counting argument](the_cost_of_finding_the_gcd.md#33-what-holds-for-every-algorithm)
bounds the number of isolated inputs obtainable with work $w$ and stock $s$ by
$3^w5^{1+(s-1)w}$. At fixed stock this forces logarithmic worst-case work. The
argument even allows competitors to ask arbitrary finite Collection questions at
unit cost and place helpers away from the line.

For an upper bound, subtraction preserves the common measures but can take $n-2$
steps. Instead, double the shorter arm to find a scale comparable to the longer
one. Reflect the far endpoint and work back down. A phase costing order $i$
operations for $i$ doublings reduces the lengths enough to pay for those
operations from the decrease in their logarithms. The
[fixed-anchor procedure](the_cost_of_finding_the_gcd.md#66-can-we-do-it-with-four-helpers)
does this with four reusable helpers.

Consequently the minimum worst-case work is $\Theta(\log N)$ with sufficient
fixed stock. Without a stock cap the
[general drawing bound](../bounds/how_to_find_bounds.md#9-bounding-the-drawing-from-the-work)
leaves the minimum between $\Omega((\log N)^{2/3})$ and $O(\log N)$. Every
procedure that forces its placements to stay on the line still needs logarithmic
work, even with unlimited stock.

## 3. How little memory suffices?

With the three inputs protected, the minimum worst-case number of creations
using the elementary questions is

$$
C^*(N)=
\begin{cases}
0 & N=2,3,\\
1 & 4\leq N\leq 6,\\
2 & N\geq 7.
\end{cases}
$$

The
[one-helper obstruction](search/README.md#where-the-creation-minimum-changes)
already applies at a seventh, even with unlimited Changes. For the upper bound
[two helpers](papers/two_helpers.md) can test successive fractions between two
bracketing fractions. At a tie they can turn the relationship they established
into an actual unit. This first construction takes quadratically many imposed
decisions in the worst case.

The [dyadic construction](papers/dyadic.md) uses the same two helpers. It
repeatedly halves the interval of possible inputs, updating a comparison by a
bounded number of reflections. Two distinct reduced fractions through $N$ differ
by at least $1/(N(N-1))$. Eventually at most one tested fraction remains in the
open interval. Test it exactly, since larger denominators are still possible.
The digits of the candidate determine the reflections written into the
prescription. A further logarithmic number of placements suffices to make the
unit on a tie.

Thus even at the minimum stock of five individuals for large cutoffs we can
attain the optimal **order** of work. The construction gives a prescription for
each cutoff. Whether one fixed finite prescription can achieve those same bounds
at every size is a separate question.

## 4. How few questions suffice?

In the affine class the [exact minimum](papers/median.md) of the worst number of
reads is

$$
R^*_{\mathrm{aff}}(N)=\lceil\log_2(L(N)+1)\rceil.
$$

On an open interval left by earlier strict answers each position is affine in
$t$. Two individuals cannot reverse order there without a collision at a
rational position. The difference compared in a read is therefore affine too. An
informative read can isolate one position by equality and leave two open
intervals. With $r$ reads we can cover at most $2^r-1$ positions. Testing the
middle remaining fraction recursively attains this capacity. Two helpers suffice
to construct each comparison and to report the answer.

There are two reasons to be careful with this minimum.

First, the [three-read procedure through five](search/results/README.md) uses a
placement with several possible realizations. There are nine tested positions,
so the affine minimum is four. Changing the permitted placements can change the
minimum even when the elementary questions stay the same.

Second, constructing a question can be expensive. At $N=16{,}384$, the median
procedure asks at most 27 questions and spends up to 3,754 imposed decisions.
The dyadic procedure asks at most 29 and spends up to 650. These figures compare
two constructions. They leave open how few decisions suffice at exactly 27
reads.

## 5. When does retaining another point save work?

### 5.1 Before and after the decisive comparison

Return to the middle row of Figure 1. The comparison established the exact
fraction. The points that made the comparison possible left us without the
required distance. Could a better choice of questions always avoid this expense?

The [two-helper bound](papers/two_helper_bound.md) answers this in the affine
class. Write $h=\lfloor\log_2 N\rfloor$. For sufficiently large $N$ and every
solver using at most two helpers through $N$, there is **one run** with all of
the following costs.

$$
\begin{aligned}
R &\geq 2h-5, & C &=2,\\
F &\geq 6h-O(\sqrt h), & W &\geq 8h-O(\sqrt h).
\end{aligned}
$$

Here is where the six in the decision bound comes from. Just after a placement,
at most one earlier helper survives. The latest placement can be reconstructed
from that helper and the three inputs. This limits what the next few comparisons
can accomplish.

- **Up to the first isolating tie**, two different cuts among very close
  fractions usually require building up new relationships. Counting the
  exceptions forces at least $2h-O(\sqrt h)$ placements on a hard run.
- **After that tie**, its equation lets us eliminate the surviving helper from
  the calculation. To report a unit quickly, the input must then satisfy a short
  integer combination of the two arm lengths. Counting the fractions admitting
  such a combination forces a further $h-O(\sqrt h)$ placements.

The proof counts the exceptions to both requirements and to the read bound
together. Some input escapes all three sets. The placement counts add on that
input, and each placement costs two decisions. With another surviving helper,
eliminating one by the tie equation could still leave a useful relationship.

The
[denominator bound](the_cost_of_finding_the_gcd.md#72-what-can-we-force-on-every-run)
applies to **every** straight run with elementary questions, even outside the
affine class. Put $a=\lceil\log_3 n\rceil$. Then $R+F\geq a$ and $C+U\geq a-1$.
Indeed, $j$ independent tie equations can force a denominator of at most $3^j$.
Without Change we therefore need at least $a-1$ creations. With two helpers we
need at least $a-3$ Changes.

### 5.2 What extra helpers buy

The [doubling and bisection procedures](papers/bisection.md) retain the interval
that contains the reflected point. For example, with arms 5 and 38, double up
to 20. Reflect 38 through 20 to obtain 2. It lies between 0 and 10. Bisection
leaves it between 0 and 5. The new arms are 2 and 3. Every reduction preserves
the common measures.

With five helpers the procedure can keep the preceding scale while making the
reflected point. With four it sometimes has to overwrite that scale and rebuild
it by taking a midpoint. The two versions ask the same questions. The
[sharp rates](papers/growth.md) show how often this difference can matter.

| Procedures                                 | Worst work divided by $\log_2 N$, in the limit |
| ------------------------------------------ | ---------------------------------------------: |
| All affine procedures, any stock           |                                  Lower bound 4 |
| All affine procedures, at most two helpers |                                  Lower bound 8 |
| Four-helper bisection                      |                                 About 7.574316 |
| Five-helper bisection                      |                                 About 6.902145 |

For the first row the
[affine lower bound](papers/bisection.md#4-a-lower-bound-that-charges-the-same-run)
forces roughly $2\log_2 N$ reads and $2\log_2 N$ imposed decisions together.
Restrict the count to fractions with denominator at least $N/4$. There are still
quadratically many to distinguish. On every such run the coefficient of the
isolating equation must be a nonzero multiple of the denominator. After $P$
placements its magnitude is at most $3\cdot 2^P$. Thus even the input requiring
the most reads in this set also requires at least $\log_2 N-O(1)$ placements.

The first two rows bound the lower limit of the ratio. The last two give limits
for the named procedures. Thus for all sufficiently large cutoffs, minimizing
affine work requires **at least three helpers** on some tested run. Whether
three suffice is open.

We can also apply the [finite bound](papers/two_helper_bound.md#41-n--16384)
directly. At $N=16{,}384$ the minimum worst affine work lies between 55 and 97.
With a two-helper ceiling the lower bound rises to 61. These intervals overlap.
The eventual separation alone cannot tell us which algorithm wins at this
cutoff.

## 6. Which inputs are difficult?

For the five-helper procedure, start with arms $(1,1)$. From sorted arms
$x\leq y$ form a larger pair by putting $s=x+y$ and taking

$$
(s,\ 2^i s+x).
$$

For $i\geq 1$, one long phase with $i$ doublings undoes this step, up to the
order of the arms. For $i=2$ we obtain $(2,9)$, then $(11,46)$, then $(57,239)$.
We can build an input with a prescribed sequence of expensive phases.

### 6.1 Three different worst cases

For five-helper bisection, the [growth proof](papers/growth.md) gives the
following maxima through $N$. Multiply the coefficient by $\log_2 N$ and add a
bounded error.

| Quantity          | Coefficient, approximately | Doublings repeated in a witnessing family |
| ----------------- | -------------------------: | ----------------------------------------: |
| Reads             |                   2.524772 |                                         2 |
| Imposed decisions |                   4.398366 |                                         4 |
| Work              |                   6.902145 |                                         3 |

The families achieve the rates. The other half of the proof bounds every mixture
of phases by comparing its charges with the growth of the input when the phases
are reversed. Adding the separate worst read and decision counts overstates
worst work by about $0.020993\log_2 N$ up to a bounded error. The discrepancy
grows without bound.

### 6.2 What if a read is more expensive?

Let $r,f,c$ be nonnegative prices for a read, an imposed decision and a
creation. The price of a run is $rR+fF+cC$. For the same five-helper procedure,
just [five repeating patterns](papers/prices.md) give the leading worst price
for **every** fixed choice of prices. In order of increasing relative read
price, the patterns are

$$
(4),\quad (3,4),\quad (3),\quad (2,3),\quad (2).
$$

Each entry counts doublings in one phase. For example, at $r=10f$ with $f>0$,
alternating two and three wins. The alternating phases allow more repetitions
within the size limit than a calculation treating their growth factors as
independent would predict.

For an exact finite example take $N=2^{128}$. The
[reverse calculation](papers/reverse.md) gives worst prices

$$
\begin{aligned}
P_4 &= 322r+640f+4c,\\
P_5 &= \max(322r+552f,\ 320r+560f)+5c.
\end{aligned}
$$

At unit prices the worst work is 966 and 885 respectively. If reads and
decisions still cost one each, an extra creation is worth exactly 82 at this
cutoff. In general its break-even price between these two procedures grows as
$(B_4-B_5)\log_2 N+O(1)$, where the two bisection work coefficients in §5.2
differ by about $0.672171$. Reverse search finds small arms capable of incurring
each charge, then the implementation checks the surviving witnesses by running
them forward.

## 7. How much of the solution came with the input?

The first row of Figure 1 used three bisections. Each cost one creation and two
imposed decisions. After nine actions the constructor could report the answer
immediately. A solver receiving only A, X and B has lost the designation of a
useful neighbor.

Even the complete construction counts can miss this difference. In
[two constructions of three eighths](the_cost_of_finding_the_gcd.md#87-do-equal-construction-costs-leave-equal-work),
both use $(R,F,C)=(0,10,3)$ and leave five individuals. Protect all five. In one
arrangement X and a retained point are a unit apart. In the other no pair is a
unit apart and one more creation is necessary and sufficient.

### 7.1 Start each task afresh

Let $b$ bound the least work of constructing the specified position of X from A
and B by straight placements with elementary questions. On the input set so
obtained, write $E(b)$ and $V(b)$ for the minimum worst work of solving and
independently verifying. The verifier receives a proposed pair among a fixed
bounded number of supplied individuals. It must handle false proposals and
proposals away from the line.

With sufficient fixed stock the
[relationships paper](../relationships/the_costs_of_construction_execution_and_verification.md#7-measuring-gcd-by-the-cost-of-constructing-the-input)
gives

$$
E(b)=\Theta(b),\qquad V(b)=\Theta(b).
$$

The construction budget bounds the logarithm of the denominator. Conversely, $k$
bisections can put X at any odd multiple of $1/2^k$ within AB. Those
exponentially many positions all accept a single fixed proposal of length
$AB/2^k$. Arbitrarily close positions can make it wrong. Even the accepting runs
of an independent verifier therefore face the isolation problem of §2.

### 7.2 Keep the work that can be shared

For one solver, charge for converting the original three individuals to a
[new representation](the_cost_of_finding_the_gcd.md#101-can-a-change-of-representation-make-the-gcd-cheaper)
and returning the required pair. The combined procedure is itself a candidate
for the original task. A representation supplied with a designated unit can give
zero subsequent work, but preparing it has already solved the problem.

For repeated verification, let the proposed pairs come from a fixed list of
supplied individuals. Prepare once, before learning the proposals. With
sufficient fixed stock the least worst work for preparation and $k$ independent
read-only checks together is
[$\Theta(\log N+k)$](the_cost_of_finding_the_gcd.md#103-can-we-prepare-once-for-many-independent-checks).
We can preserve the answers for all the possible pairs. Which relationships pass
from one stage to the next is part of the problem specification.

## 8. How should we choose an algorithm?

### 8.1 A ceiling and a price ask different questions

At $N=16{,}384$ the [comparison of sixteen procedures](papers/trends.md) covers
81,599,337 ordered reduced positions. Here are five choices. Each column gives
the maximum of its own quantity.

| Procedure                    | $R$ |   $F$ | $C$ |   $W$ |
| ---------------------------- | --: | ----: | --: | ----: |
| Guided, minimum affine reads |  27 | 1,954 |   2 | 1,983 |
| Guided, one extra read       |  28 | 1,344 |   2 | 1,374 |
| Guided, two extra reads      |  29 |   520 |   2 |   551 |
| Four-helper bisection        |  34 |    64 |   4 |   102 |
| Five-helper bisection        |  34 |    58 |   5 |    97 |

With a ceiling of 28 reads, the second row is the cheapest feasible one here at
unit prices. Can we make it win among the first three by choosing a read price?
For these three rows the maxima occur together within each row. To beat the
first row the extra read must cost less than 610 decisions. To beat the third it
must cost more than 824. No positive prices do both.

The [cost calculator](search/README.md#choose-the-algorithms-costs) can compare
the available algorithms under ceilings or prices. A mean requires a population
as well. The comparison gives each ordered reduced position equal weight.

### 8.2 What if we want the best possible algorithm?

A collection of successful runs gives upper bounds. To establish a minimum, we
also need to exclude every cheaper procedure in the stated class. Through size
five the [seven-action solution and six-action exclusion](papers/six.md) meet,
allowing arbitrary legal elementary placements. Already at six the
[recorded bounds](search/results/README.md#what-the-runs-establish) are seven to
eight.

The
[exact budget test](the_cost_of_finding_the_gcd.md#1012-what-is-the-exact-test-when-we-allow-all-three-actions)
works for any finite list of tested inputs with separate finite limits on
$R,F,C$. At each history retain every configuration still possible, including
untested inputs. Try each affordable instruction legal throughout this set. A
read splits the possible cases by answer. A placement keeps **all** of its
outcomes together. A report must succeed throughout the remaining set. Once the
last tested input leaves a branch, a general continuation suffices.

Why keep the configurations? For every finite set $T$ of inputs, any
simultaneously attainable budgets satisfy the
[joint counting inequality](the_cost_of_finding_the_gcd.md#108-how-must-the-three-costs-vary-together)

$$
\sum_{x\in T}\frac{1}{3^{R_x}5^{1+(2+C_x)(C_x+F_x)}}\leq 1.
$$

Here $R_x,F_x,C_x$ are the limits on input $x$. The read answers distinguish
histories. The other two budgets bound how many isolated inputs can share each
history. The inequality retains these counts but loses which inputs a question
can separate.

Either of the arm ratios $1:1$ and $1:2$ can be solved in one read without
placements. Request that budget at both. Every possible first elementary
question groups $2:3$ with at least one of them, obliging the solver to stop
there too. No original pair supplies the answer at $2:3$. The two terms in the
sum are each $1/15$. The budgets pass the inequality and fail the exact test.

Across all sizes
[no finite list of solvers](the_cost_of_finding_the_gcd.md#104-can-a-finite-list-of-algorithms-preserve-every-execution-budget)
meets every attainable set of per-input budgets. We can favor any chosen input
by constructing a comparison that singles it out in one read. Each solver can do
this on only finitely many inputs. And the work of constructing that first
comparison is paid on every input.

Even the list of undominated choices changes with the question. Through a finite
cutoff there are finitely many minimal profiles, and their number grows without
bound. Keep the full costs only where a solver guarantees at most
[a fixed positive number of reads](the_cost_of_finding_the_gcd.md#107-what-if-we-allow-any-fixed-number-of-reads),
at any size, and there are infinitely many minimal profiles. Every attainable
budget of that kind is met by a minimal profile. For unrestricted per-input
triples at every size, this last assertion remains open.

### 8.3 Who pays for choosing the solver?

The search for an algorithm is itself a computation. Given a binary cutoff, one
[general procedure](the_cost_of_finding_the_gcd.md#1018-what-if-we-are-given-only-the-cutoff)
can determine the exact elementary work minimum in $2^{O((\log N)^{3/2})}$ work.
Whether one fixed procedure can do so in time polynomial in the number of digits
remains open.

If we are willing to prepare a different prescription for each range of
requests, the answer changes. For cutoffs through $M$, the
[prepared investigator](the_cost_of_finding_the_gcd.md#1021-can-we-prepare-a-faster-investigator)
takes optimal worst-case work $\Theta(\log M)$ at sufficient fixed stock. It
still answers larger requests correctly. The expense of discovering the answers
used in writing that prescription belongs to preparation. Knowing the minimum
cost alone also leaves the work of producing instructions that attain it.

## 9. What carries over to machine integers?

The inverse step of §6 takes $(x,y)$ to $(s,2^i s+x)$, with $s=x+y$. Start
Euclidean division with the larger number. The first remainder is $x$. Dividing
$s$ by $x$ then gives the same remainder as dividing $y$ by $x$. Each inverse
step therefore adds **one division**, independent of how many doublings the
geometric algorithm performs.

The
[matched experiment](papers/native.md#4-do-the-expensive-geometric-inputs-also-take-longer-on-a-processor)
compared each patterned pair with a neighbor obtained by increasing the larger
word by two, keeping both pairs coprime. In all five populations the patterned
pairs averaged more bisection work and fewer Euclidean divisions than their
neighbors. This comparison with neighbors is empirical.

On the [tested 64-bit machine](papers/native.md), a binary reduction using the
unsigned difference was fastest among the measured procedures on random words.
Taking one remainder first helped on strongly unequal words. Testing whether to
switch also took time. These are batch timings for one processor, compiler and
set of workloads. They give no conversion from $R,F,C$ to nanoseconds.

## 10. What remains unknown?

Figure 1 illustrates the two costs we can force on one run with two affine
helpers. Establishing the ratio and supplying the unit can each take logarithmic
work. What would let us reuse more of the first calculation?

1. **Which placements matter?** Can helpers away from the line and growing stock
   beat logarithmic work? Can we prove a comparable memory trade-off for every
   elementary placement?
2. **How much must we retain?** Do three helpers suffice for optimal affine work
   at every large cutoff? How few decisions suffice at minimum affine reads?
3. **What can one prescription achieve?** Can one fixed two-helper procedure
   attain logarithmic work at every size? How long must an optimal prescription
   for a cutoff be?

The [original open problems](the_cost_of_finding_the_gcd.md#11-open-problems)
also cover parallel depth, computation without Change and the expense of finding
an optimal solver.

### Evidence and proofs

The [original paper](the_cost_of_finding_the_gcd.md) and
[eleven accompanying papers](papers/README.md) link to their
[Lean checks](lean/README.md) and [execution records](search/results/README.md).
For instance, Lean checks the arithmetic on records of two-helper runs. The
paper explains how Observer operations give those records. The C++
implementation is tested separately.
