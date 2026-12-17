# The Time Needed to Estimate Resolution Width

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

How hard is it to tell whether an unsatisfiable formula has a proof with short
clauses? Even if we promise that the minimum width is at most $N^{1/10}$ or
greater than $N^{4/5}$, this problem is EXPTIME-complete. Here $N$ is the number
of variables. Searching all clauses up to the smaller width takes
$2^{O(N^{1/10}\log N)}$ time. No deterministic algorithm takes
$2^{o(N^{1/10}\log N)}$ time.

The result holds for every pair of fixed rational exponents $0<a<b$ with $a+b<1$
in place of $1/10,4/5$. Every input has three distinct variables per clause and
two occurrences of each sign per variable. At a given source length we can fix
the entire incidence graph.

We also obtain an unconditional lower bound for estimating the **length** of a
shortest resolution proof. No deterministic polynomial-time algorithm can
approximate this number within a factor $2^{o(N/\log N)}$. Even distinguishing
length at most $N^{\log\log N}$ from length above $2^{N/(\log N\log\log N)}$ is
outside deterministic polynomial time. The algorithm need only give one bit.

## 1. Two budgets for a proof

A clause is a disjunction of literals. A resolution proof starts with clauses of
an input formula and may infer $A\lor B$ from $x\lor A$ and $\neg x\lor B$. Any
line may be used repeatedly. A refutation ends with the empty clause. Its width
is the maximum number of literals in a line. Its length counts all lines,
including the inputs it uses. Write $W(H)$ and $L(H)$ for the two minima, taken
separately.

For example, the four possible signed clauses on a pair of variables have a
width-two refutation. Resolve twice on the first variable to obtain opposite
units on the second, then resolve those units. This takes seven lines including
the inputs. The questions about width and length already ask for quite different
numbers.

Here the input $H$ always has $N$ variables and $4N/3$ clauses. It is
unsatisfiable. Each clause contains three distinct variables. Every variable
occurs twice positively and twice negatively. We count time on deterministic
multitape Turing machines with ordinary binary variable names. All logarithms
are to base two.

**Theorem 1.** Fix rational $0<a<b$ with $a+b<1$. Distinguishing

$$
       W(H)\le N^a \qquad\text{from}\qquad W(H)>N^b
$$

is EXPTIME-complete as a promise problem. There is an algorithm taking
$2^{O(N^a\log N)}$ time. There is no algorithm taking $2^{o(N^a\log N)}$ time,
even on the promise.

**Theorem 2.** For the same exponents, distinguishing

$$
       L(H)\le 2^{N^a} \qquad\text{from}\qquad L(H)>2^{N^b}
$$

is EXPTIME-hard. No algorithm takes $2^{o(N^a)}$ time. If $2b>1+a$, the promise
problem is EXPTIME-complete.

In both theorems the reduction from each language can fix the variable in every
clause slot as a function of source length alone. The source bits exchange a
plus and a minus on designated variables. Only $O(N^a\log N)$ slots need to vary
in Theorem 1 and $O(N^a)$ in Theorem 2. We give the algorithm the whole formula.
Every promise algorithm must give the right answer on both specified sets. It
may behave arbitrarily in between.

### What changes with a gap?

[Berkholz, Theorems 1 and 3](https://arxiv.org/pdf/1204.0775#page=2) proved
EXPTIME-completeness for deciding whether $W(H)\le k$ and an unconditional
$|H|^{\Omega(k)}$ time lower bound for exact decisions at fixed sufficiently
large $k$. An exact decision might require telling $k$ apart from $k+1$. Here
the smaller threshold grows with the number of variables, the gap can itself
approach a linear factor, and a matching time lower bound survives that gap.

[Alekhnovich, Buss, Moran and Pitassi](https://mathweb.ucsd.edu/~sbuss/ResearchWeb/kproveApprox/MFCSfinal.pdf#page=1)
gave hardness of approximating proof length, including for resolution.
[Atserias and Müller](https://arxiv.org/pdf/1904.02991#page=2) proved
NP-hardness of automating resolution. Our
[previous paper](short_or_long_resolution.md) gave an NP-hard distinction
between linear and nearly exponential length at fixed incidence. Theorem 2
allows the shorter proof to have exponential length too. That change leaves room
for an unconditional hardness result for a numerical estimate. It also matters
for what we can conclude about proof search in §9.

## 2. A game small enough to describe

A position is a $p$-bit word $x$. The first player wants to reach a target. In
one round the first player chooses a bit $b$, the second sees it and chooses a
bit $c$, and play moves to $R(x,b,c)$. An infinite play missing the target goes
to the second player. Boolean circuits specify the targets and $R$. We will use
$O(p)$ gates of fan-in at most two.

Begin with the target positions. Repeatedly add a position $x$ if there is a $b$
such that both $R(x,b,0)$ and $R(x,b,1)$ have already been added. Call the
resulting positions winning. From one of them the first player can make the
addition time decrease at every step until a target is reached. At every
remaining position the second player has a reply for each $b$ that stays in the
remainder. Fix one such reply for each pair. This is the only strategy we need
for the lower bound.

For example, take four positions with target 3. Each pair in the table lists the
successors for the two replies.

| Position | Challenge 0 | Challenge 1 |
| -------: | ----------- | ----------- |
|        0 | 1, 1        | 0, 2        |
|        1 | 1, 1        | 0, 1        |
|        2 | 3, 3        | 0, 0        |
|        3 | 3, 3        | 3, 3        |

Position 2 wins in one round. At positions 0 and 1 the second player can always
keep play in $\{0,1\}$. The starts 0 and 2 differ in one bit. Both yield
unsatisfiable formulas below. For start 2 we can explain a contradiction just by
excluding 3 and then 2.

**Lemma 3.** For each language in EXPTIME and each source length $m$, we can
construct such a game in polynomial time with $p$ polynomial in $m$. Only the
start word depends on the source string. Its winning status decides membership.
For a language decidable in $2^{O(m)}$ time, $p=\Theta(m)$ suffices.

Use the cell verification argument of
[Chandra, Kozen and Stockmeyer, proof of Theorem 3.4](https://users.cs.fiu.edu/~giri/teach/5420/f01/papers/p114-chandra.pdf#page=11).
We spell out the sizes because the logarithm in Theorem 1 depends on them.

Use a fixed one-tape deterministic machine and an upper bound $T=2^s$ on its
time, where $s\ge m$ is polynomial in $m$. One tape costs at most a polynomial
slowdown, absorbed by increasing $s$. Have the machine write one answer at the
origin and hold it fixed. Allow time for its return. Encode the state in the
scanned cell. A cell symbol at positive time is a fixed function of the three
preceding symbols at that cell and its two neighbors. One may use a ring of $8T$
cells with a designated origin. No head can travel around the ring during the
computation.

The start claims that the answer cell shows acceptance at time $T$. A position
carries the immutable input, a time, a cell index and a claimed symbol. At
positive time the first player supplies the three predecessor symbols. A triple
giving the wrong next symbol goes to a permanent losing sink. Otherwise the
second player selects one predecessor to challenge. Keep that claim and
decrement the time. At time zero a correct claim is a target and a wrong one
goes to the sink. An induction on time shows that precisely the true claims are
winning. Every false claim that passes the local test has at least one false
predecessor.

The alphabet is fixed. Supply a triple one bit at a time ignoring the reply,
then choose the challenged predecessor with two reply bits ignoring the first
player's moves. Map the spare selection to a repeated choice and invalid symbol
encodings to the sink. These phases use constant extra space. Increment,
decrement, zero tests and the index comparisons take $O(s)$ Boolean gates. At
time zero select an input bit with a binary tree of multiplexers on the next
power of two above $m$, treating other indices as blank. This costs $O(m+s)$
gates. The game thus has $p=\Theta(s)$ bits and $O(p)$ gates, including all
auxiliary phases. In the last claim of the lemma take $s=O(m)$. $\square$

## 3. Turning play into clauses

We construct one formula $H$ from the game and its start. Our aim is to prove
two things that at first look incompatible. A play must run out of room even if
it avoids the target. Yet a proof of this shortage must be expensive when the
second player can keep avoiding the target.

### 3.1 A board that is too small

Take a grid $[q]^r$ with $r\ge 2$, and fix a point called the root. There is one
row at the root, two at each other point. A row can point to either copy of any
non-root point differing from its own point in at most one coordinate. The same
point is allowed. Write

$$
       M=q^r,\qquad D=rq,\qquad 2^p>2M .
$$

The last inequality holds for large $p$ in our polynomial-size constructions.
Each row $u$ has a bit $P_u$ enabling its constraints. Its label consists of a
live bit, $p$ position bits and a $p$-bit clock. Enable the root, make it live
and give it the start word and clock zero by unit clauses. All further
requirements on a row apply when it is enabled.

- A live row must avoid the target.
- For **each** $b$ the row has a reply bit and must choose at least one allowed
  child row $v$. Every chosen child must be enabled.
- From a live row each such child must be live, with word $R(x,b,c)$ for the
  reply $c$ and clock incremented modulo $2^p$. From a dead row the child must
  be dead, with word and clock zero.

Enabled and live do different jobs. Disabling one copy will give us the length
bound. Dead labels will let us fill cycles consistently.

**Lemma 4.** Every resulting formula is unsatisfiable.

Follow chosen children for $b=0$ from the root. Each reached row is enabled and
live. The first $2^p$ clock values are distinct, requiring at least $2^p$ rows.
There are only $2M-1$. $\square$

### 3.2 The actual clauses

A gate of fan-in at most two gets a fresh output. Use its truth table, one
clause for each assignment of the inputs forcing the correct output. Constant
and unary gates are allowed. Use distinct underlying inputs to a gate,
simplifying repeated inputs or inserting copies. Thus, given input values, unit
propagation obtains the output value.

Divide the $p$ position bits into consecutive blocks of at most $\ell$ bits,
with only the last possibly shorter. For each block $i$ and each possible word
$z$ add a local indicator $E_{i,z}$ equal to the conjunction of the
corresponding signed bits. Use a binary tree of AND gates, or a copy for a
single bit. Use the ordinary clauses
$\neg y\lor a,\neg y\lor b,y\lor\neg a\lor\neg b$ for $y=a\land b$. Setting a
full indicator true now propagates the word down to its bits, and knowing all
bits propagates the indicator back up. We will use both directions. These gates
cost $O(p2^\ell)$ per row.

Use the game circuits to test the target and to compute the successor label for
each challenge, including the clock and live flag. Give each output bit $Y$ a
fresh wire even if it copies an input. Require a negative target bit whenever
the row is live.

For a fixed challenge let $A_1,\ldots,A_s$ be one choice bit per candidate row.
Require their disjunction using a chain of private flags. For $s>1$ use

$$
    A_1\lor Z_1,\qquad
    \neg Z_{j-1}\lor A_j\lor Z_j\ (1<j<s),\qquad
    \neg Z_{s-1}\lor A_s .
$$

For $s=1$ use $A_1$. Choosing child $j$ alone permits $Z_i=[i<j]$. With $A$ the
choice for $v$, include the following clauses, the last two for each computed
label bit $Y$ with corresponding child bit $X_v$.

$$
     P_v\lor\neg A,\qquad
     X_v\lor\neg A\lor\neg Y,\qquad
     \neg X_v\lor\neg A\lor Y .
$$

**Guarding a row.** Add $\neg P_u$ to every constraint just described except the
initial root units. Omit the resulting tautology for $P_v$ when $v=u$. For a
guarded triple put any external literal first, so that $B,C$ belong to $u$.
Replace it by

$$
   \neg P_u\lor A\lor B\lor C
   \quad\longmapsto\quad
   (\neg P_u\lor A\lor z),\quad(\neg z\lor B\lor C).            \qquad(1)
$$

Here $A$ denotes an arbitrary literal. The new bit $z$ is private to this pair
and owned by $u$. When enabled, set $z$ to $B\lor C$. When disabled, setting $z$
to the truth of $B$ suffices. When $P_u$ is true, the two clauses propagate the
third literal if the other two original literals are false. If $B,C$ are false
the second clause forces $\neg z$. If $A$ is false the first forces $z$.

### 3.3 Exact occurrences and fixed slots

Apply the conversion in
[§5 of the previous paper](short_or_long_resolution.md#5-four-occurrences-and-no-short-clauses).
Here are the properties needed below.

1. One master variable and its occurrence copies form a directed implication
   cycle. Pad short clauses with private variables forced false by the
   [enforcer of Zhang, Peitl and Szeider](https://arxiv.org/pdf/2405.16149#page=22).
   Fill the remaining signed counts with private clauses satisfiable
   independently of the occurrence copies. This costs only a constant factor in
   literal occurrences.
2. From the resulting formula recover the original clauses on the masters in a
   linear number of constant-width resolution steps. Derive the padding units
   locally and follow the cycles to replace the copies. In the other direction,
   identifying copies with masters and setting the private variables to their
   fixed values makes every clause true or an original clause.
3. For a start bit with one varying unit, arrange the cycle as the master, all
   **fixed** negative copies, the unit copy, all **fixed** positive copies, then
   the master. The unit copy can serve as either the last negative or the first
   positive copy. Its missing occurrence in the filler has sign opposite to the
   unit. List deficiencies by variable. Flipping the unit therefore changes
   precisely these two signs, even if the original bit occurs elsewhere with
   both signs.

This is the final $H$. For fixed $r$ and $2^\ell\le q$ its variable count
satisfies

$$
                         N=\Theta_r(p q^{r+1}).                 \qquad(2)
$$

There are $\Theta(q^r)$ rows, $\Theta_r(q)$ choices for each challenge and
$\Theta(p)$ conditional equalities per choice. The local circuits fit this
budget. The conversion uses at least one occurrence copy per original literal.
The constants in (2) can depend on the fixed machine.

## 4. A winning strategy gives a narrow proof

**Lemma 5.** If the start is winning, $H$ has a refutation of width
$O(1+p/\ell)$ and length $2^{O(p)}$ when $q$ is polynomial in $p$, $r$ is fixed
and $1\le\ell\le p$.

For every winning position $x$ in order of addition, and for every row $u$,
derive a subclause of

$$
      \neg P_u \lor \neg\mathrm{live}_u \lor
                 \bigvee_i \neg E^u_{i,x_i},                   \qquad(3)
$$

where $x_i$ is its $i$th block. The clock is missing from this clause. We prove
once that the row cannot hold $x$ at **any** time.

We use a simple way to discharge assumptions. Suppose unit propagation under $d$
assumed literals reaches a conflict using clauses of width at most $h$. For each
propagated literal keep a reason containing it and a subset of the negated
assumptions. Start with the clause forcing it and resolve away the other
falsified literals against their reasons, leaving negated assumptions alone. At
the conflict do the same without an output literal. This derives a subclause of
the negated assumptions with width at most $h+d$. There are at most $h$
resolutions per propagated variable and per conflict. This argument uses
ordinary resolution throughout.

Assume the negations of the literals in (3). At a target these settings
propagate the full word and the target bit, giving a conflict. Otherwise take a
challenge $b$ that witnesses the addition of $x$.

- Fix a reply $c$ and assume one particular choice bit $A$ true. The circuit
  computes the successor word from $x,b,c$ without needing the clock. Use
  separate circuitry for the clock. The selected child becomes enabled and live
  with that word. Its indicators propagate. This contradicts the earlier
  exclusion for $R(x,b,c)$ at that child. Discharge all assumptions by the
  preceding argument.
- With $c$ fixed, the resulting clauses either give a conflict already or force
  every choice bit false. The flag chain gives a conflict. Discharge the
  assumptions, including the reply.
- The two replies now give a conflict under the assumptions for (3). Discharge
  those assumptions as well.

Finally apply the root units and the indicator gates to the exclusion for the
start. Each application uses $O(1+p/\ell)$ decisions. The saved exclusions have
at most $2+\lceil p/\ell\rceil$ literals, with at most two more for the
temporary choice and reply clauses. Intermediate widths therefore stay
$O(1+p/\ell)$ even after many rounds. Each row and position costs a polynomial
number of steps, with at most $2^p$ positions. Include the initial recovery
steps of §3.3. $\square$

## 5. A safe reply makes every proof wide and long

**Lemma 6.** Suppose the start is outside the winning set. Take positive
integers $t,w$ with

$$
              5rt\le q,\qquad 2Dw+w<t^r.                      \qquad(4)
$$

Every refutation has a derived clause of width at least $w$ and at least
$(4/3)^w$ distinct derived clauses. This holds even for any sound two-premise
inference on clauses.

The proof needs both a way of assigning values to small pieces of the board and
a way of keeping different pieces consistent as we use an inference. We give the
details because the board permits cycles.

### 5.1 Removing wide lines

Make the substitution of §3.3. For any choice of the remaining bits, their
values induce an assignment to all original variables, so every sound
two-premise inference is still sound. Work with the original proof indices.

Keep the root enabled. At every other point independently choose one copy
uniformly to enable. In the disabled copy set every ordinary bit to the same
independent fair bit, including gate outputs, indicators, pointers and flags.
For the extra bits in (1) use the value of the specified local literal $B$,
hence the common bit or its complement. This satisfies every clause owned by the
disabled copy.

Every non-root literal has at least one of four local settings that makes it
true regardless of the remaining values. For an enable bit, select the
appropriate copy. For another variable disable its copy with the appropriate
common bit. Consider a derived clause mentioning at least $w$ non-root points
after substitution. Use one literal per point on any $w$ of them. The chance
that none of those chosen settings occurs is $(3/4)^w$. Thus if there are fewer
than $(4/3)^w$ distinct derived clauses, some choice makes every such clause
permanently true.

Alternatively suppose every derived clause has width less than $w$. Every choice
of the settings already suffices. In either case every derived line now reads at
most $w$ points counting the root, or it is permanently true. We will derive a
contradiction in both cases.

### 5.2 Expansion and the choice of a support

Use the surviving copy of each point. Write $\Gamma(C)$ for the union of the
allowed child points of $C$, and $B(C)=C\cup\Gamma(C)$. By (4),

$$
       |C|<t^r \quad\Longrightarrow\quad |\Gamma(C)|\ge4|C|.  \qquad(5)
$$

Indeed temporarily retain the root as a possible child. Write $U_i(C)$ for the
union of the lines in direction $i$ meeting $C$. If their joint union has fewer
than $5|C|$ points, then $t\sum_i|U_i(C)|-q|C|<0$. Minimize this expression over
subsets of $C$. The minimizer is nonempty. Removing the $j$ points on any
occupied line changes the expression by at most $-tq+qj$, so $j\ge t$. Starting
anywhere in the minimizer, vary each coordinate once in order, staying inside.
There are at least $t$ choices at each step and the final point records them
all. This gives $t^r$ points, a contradiction. Deleting the root from the union
loses at most one point, proving (5).

We use the support argument of
[§4.4 of the previous paper](short_or_long_resolution.md#44-computing-supports).
Suppose $S\subseteq U$, $|S|\le w$ and $|U|\le2Dw+w$. There is a set
$S\subseteq C\subseteq U$ with $|C|\le Dw$ such that each point of
$U\setminus C$ can be assigned **two** children, all assigned children distinct
and outside $B(C)$.

To see this, minimize $|B(C)|-3|C|$ over the indicated sets containing $S$. By
(5) the minimum is at least $|C|$ and by comparison with $S$ it is at most
$D|S|$. If the required assignment fails, Hall's theorem on two requests per new
point supplies $J\subseteq U\setminus C$ with $|\Gamma(J)\setminus B(C)|<2|J|$.
Adding $J$ to $C$ increases the first term by less than $3|J|$, contradicting
minimality.

### 5.3 How to fill a cycle

A state assigns labels and two pointers at every point. The root always has the
initial live label. All other labels are either dead with zero data, or live at
a position outside the winning set with some clock value. For each challenge use
the fixed safe reply of §2, with an arbitrary reply on dead labels. From the
label and the two pointers compute the values of all enabled local variables.
Choose only the indicated child in each list, set the flags as in §3.2 and
evaluate the gates. For (1) set $z=B\lor C$. This last value is local because
the external literal, if present, came first. Thus the values of a point's
variables require only its own state and the fixed copy choices.

Call the state legal on $C$ if for every point in $C$ both pointers go to
allowed child points and each of these children has the prescribed successor
label. Outside $C$ the pointers can be arbitrary. A choice outside its list may,
for example, set the entire list to false there. Legality on one point makes
every input clause owned by it true. This includes the conditional equalities
because the selected children's labels are correct even when those children are
outside $C$.

Take $C,U$ and the distinct children from §5.2. We can extend **any** state
legal on $C$ to a state legal on $U$ preserving the entire state on $C$. Make
the two matched children the new pointers at each point of $U\setminus C$.
Consider just these new arrows.

1. At every point with no incoming new arrow keep its label. This includes all
   of $B(C)$ and the root.
2. Propagate labels forward from these points along the new arrows. Every
   destination has at most one incoming arrow. There can be no collision or
   entry into a directed cycle from outside it.
3. Set every unreached point dead. Its children along new arrows are also
   unreached, since an already reached child with an incoming arrow would have
   been reached through that very parent.

This fills even a cycle and all the branches it feeds. Old arrows still work
because their endpoints' labels were preserved. New arrows out of a point
already carrying an old label work by propagation. This is why we can use just
one grid even when plays can last exponentially many rounds.

### 5.4 Induction over the proof

A support for a clause is a set $C$ of at most $Dw$ points such that **every**
state legal on $C$ makes the clause true. A permanently true clause has empty
support. Each input needs at most its owner.

For a derived clause let $S$ be the points it reads. Let $U$ be the union of $S$
and the two earlier supports. Choose $C$ by §5.2. Any state legal on $C$ extends
as in §5.3 to one legal on $U$. Both premises are now true. Soundness makes the
conclusion true, and the extension has preserved its values on $S$. Thus $C$
supports the conclusion.

The empty clause cannot have such a support. For any proposed support $U$, apply
§5.2 with $S=\varnothing$. It gives $C=\varnothing$. Start with the initial root
label and every other point dead, and apply §5.3 to obtain a state legal on $U$.
The empty clause is false in this state. This finishes the proof of Lemma 6.
$\square$

## 6. Choosing the size of the board

The two adjustable costs are the number of bits carried by one indicator and the
number of choices at each point. We want the latter to dominate the cost of the
former in (2).

Take $t=\lfloor q/(5r)\rfloor$ and $w=\lfloor t^r/(4rq)\rfloor$. Then (4) holds
for large $q$, and $w=\Theta_r(q^{r-1})$. Choose $r$ large enough that

$$
                   (1-a)\frac{r-1}{r+1}> b .                   \qquad(6)
$$

This is possible precisely in the range we use, $a+b<1$.

### Width

Let $z=\lfloor\log p\rfloor$. Fix a small positive rational
$\beta<(1/a-1)/(r+1)$ and take

$$
   \ell=\lfloor\beta z\rfloor,\qquad
   q=\left\lceil K\left(\frac{(p/z)^{1/a}}p\right)^{1/(r+1)}\right\rceil .
                                                               \qquad(7)
$$

Here $K$ is a sufficiently large constant. The strict inequality on $\beta$
implies $2^\ell\le q$ eventually. By (2),

$$
        N=\Theta\big((p/\log p)^{1/a}\big),\qquad
        N^a\log N=\Theta(p).
$$

The constant in the width estimate in Lemma 5 can be chosen independently of
$K$. The number of assumptions and the widths of the input clauses and saved
exclusions give the bound. The lower constant in (2) also works independently of
$K$. Increase $K$ so that the winning width is at most $N^a$.

On the other side

$$
 \frac{\log w}{\log N}
       \longrightarrow (1-a)\frac{r-1}{r+1}.
$$

Thus $w>N^b$ by (6). Only the $m\le p$ input bits of the start vary, at two
slots per bit.

### Length

Use $\ell=1$ and $q=\lceil Kp^{(1/a-1)/(r+1)}\rceil$. Now $N^a=\Theta(p)$.
Increase $K$ to make $N^a$ exceed the logarithm of the winning length. In Lemma
5 there are at most $2^p$ positions times a polynomial in $p$, so $2p$ is an
upper bound on that logarithm for all sufficiently large $p$ with fixed $K$. The
same limit for $\log w/\log N$ and strict inequality (6) give $w\log(4/3)>N^b$.
Lemma 6 proves the length gap.

All the parameters in these constructions are computable in polynomial time.
With fixed rational exponents, compare integer powers to perform the rounding. A
fixed number of extra position bits suffices to bring small inputs above the
thresholds. The resulting reductions from Lemma 3 prove EXPTIME-hardness in both
theorems.

## 7. Tight time for the width distinction

Take a language decidable in $2^{O(m)}$ time and outside $\mathrm{DTIME}(2^m)$.
Such a language exists by the
[deterministic time hierarchy theorem](https://www.cs.uic.edu/~block/courses/cs505-spring2025/lecture-07.html)
with bounds $2^m$ and $2^{2m}$. Apply Lemma 3 with $p=\Theta(m)$. A
$2^{o(N^a\log N)}$ algorithm for the width promise would decide this language in
$2^{o(m)}$ time, including construction of the formula. The analogous
contradiction for length uses $2^{o(N^a)}$. These arguments still work if the
time guarantees apply only on promised inputs, because the reduction always
lands inside the promise.

For the width upper bound, list all clauses of width at most $\lfloor
N^a\rfloor$. Beginning with the inputs, repeatedly mark any listed clause that
is a resolvent of two marked ones. The empty clause is marked exactly when there
is a refutation within that width. Polynomial time in the number of listed
clauses suffices, hence $2^{O(N^a\log N)}$ time. This proves Theorem 1.

For length use
[Ben-Sasson and Wigderson, Theorem 3.5](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf#page=6).
If $L(H)\le2^{N^a}$, then

$$
                 W(H)\le3+O(N^{(1+a)/2}).
$$

For $2b>1+a$ choose a rational $d$ strictly between $(1+a)/2$ and $b$. Run the
marking procedure at width $\lfloor N^d\rfloor$. On the shorter side it succeeds
for large $N$. Success gives a proof with one line per marked clause at most,
hence length $2^{O(N^d\log N)}<2^{N^b}$ for large $N$. Thus it fails on the
longer side. Finitely many small inputs can be handled separately. This proves
Theorem 2. $\square$

## 8. How close can the shorter length get to polynomial?

In Theorem 2 we can make $a$ very small. The following promise lets the shorter
length grow even more slowly.

**Theorem 7.** Let $B=B(N)$ be any positive function with $B/\log N\to\infty$
and $B=o(\sqrt N)$. No deterministic polynomial-time algorithm distinguishes the
following two cases.

| Case  | Width       | Length         |
| ----- | ----------- | -------------- |
| Small | $W(H)\le B$ | $L(H)\le 2^B$  |
| Large | $W(H)>N/B$  | $L(H)>2^{N/B}$ |

Both guarantees in each row hold on the **same** input. In the small case one
proof meets both budgets. In the large case the lower bounds hold even for the
two-premise rule of Lemma 6.

For instance, take $B=\log N\log\log N$. Even distinguishing a proof of length
at most $N^{\log\log N}$ from minimum length greater than
$2^{N/(\log N\log\log N)}$ is outside deterministic polynomial time. The
multiplier $\log\log N$ could grow arbitrarily more slowly.

### 8.1 A fixed number of choices per point

We need more expansion per clause than the grid supplies. Use the eight-regular
graph on $M=h^2$ points of $(\mathbb Z/h\mathbb Z)^2$ given by the maps

$$
 (x,y)\mapsto(x+2y+i,y),\qquad
 (x,y)\mapsto(x,y+2x+i),\qquad i=0,1,
$$

and their inverses. Keep multiplicities and loops when counting edges. By
[Hoory, Linial and Wigderson, Construction 8.1 and Theorem 8.2](https://www.ias.edu/sites/default/files/math/csdm/05-06/shoory_expander_graphs_and_their_applications.pdf#page=69)
the second adjacency eigenvalue is at most $5\sqrt2$.

For a set $S$ of at most half the points, the number of edges leaving it is at
least

$$
             (8-5\sqrt2)|S|(1-|S|/M).
$$

Indeed decompose its indicator into its mean and an orthogonal part, and take
the quadratic form of eight times the identity minus the adjacency matrix. Each
new point receives at most eight edges. Hence the closed one-step neighborhood
has size at least $(21/20)|S|$.

Take as possible children all distinct points reachable in at most 34 steps,
excluding the root. This gives at most $D=9^{34}$ choices of point. For
$|S|\le M/10$ the repeated closed neighborhoods either pass half the points or
grow by a factor at least $(21/20)^{34}>5$. In either case removing the root
leaves at least $4|S|$ possible child points. The constants here are for an
asymptotic bound.

**Lemma 8.** With this board, $\ell=1$, $2M<2^p$ and $M$ sufficiently large, the
same construction gives $N=\Theta(Mp)$ and the following bounds for positive
constants $c,C$ independent of $M,p$.

$$
\begin{aligned}
 \text{Winning start}&:\quad W(H),\ \log L(H)\ \le Cp,\\
 \text{Losing start}&:\quad W(H),\ \log L(H)\ \ge cM.
\end{aligned}                                                     \qquad(8)
$$

Every point has between four and $D$ possible child points. Thus each row costs
$\Theta(p)$ and the total size follows as in (2). In Lemma 5 the cost is at most
$2^p$ times a polynomial in $M,p$, still $2^{O(p)}$. The width proof is
unchanged. Lemma 6 uses the grid only to prove (5) for sets of at most $2Dw+w$
points. Take

$$
                w=\left\lfloor\frac{M}{10(2D+1)}\right\rfloor .
$$

The expansion just proved suffices, and $w=\Theta(M)$. This proves (8). The
graph is explicit. Even enumerating all walks up to the stated constant length
costs only polynomial time in $M$. $\square$

### 8.2 Choosing the board after fixing the algorithm

Take the time hierarchy language from §7 on $m$ bits, with $p=\Theta(m)$ and
$p\ge m$. Suppose a polynomial-time distinguisher exists. Fix a large integer
$J>1$ and use

$$
                h=2^{\lfloor m/(2J)\rfloor},\qquad M=h^2 .
$$

The construction of $H$ and the distinguisher together take time at most
$(Mp)^{d}$ for a constant $d$ independent of $J$, for all sufficiently large
$m$. In particular the graph algorithms, the machine and the putative
distinguisher are fixed before choosing $J$. Take $J>2d$. Then this entire
computation takes less than $2^m$ time eventually.

With this fixed $J$ we have $\log N=m/J+O(\log m)$. Hence $p=O_J(\log N)$ and
$M=\Omega_J(N/\log N)$. By (8) all large inputs land in the claimed promise,
since $B/\log N$ eventually exceeds every fixed constant. This would decide the
hierarchy language in time $O(2^m)$ after hardwiring finitely many answers. The
contradiction proves Theorem 7. $\square$

This proof uses an output exponentially larger than the source at a carefully
chosen rate. We claim a time lower bound for Theorem 7. The EXPTIME reductions
of Theorems 1 and 2 have polynomial output size.

### 8.3 The boundary of the power gaps

For any fixed rational $0<a<1/2$ take $h=\lceil Kp^{(1/a-1)/2}\rceil$ instead.
Then $N=\Theta(p^{1/a})$. As $K$ increases, $N^a/p$ and $M/N^{1-a}$ both grow at
least as a constant times $K^{2a}$. Thus, for any fixed $A>1$, choose $K$ large
enough that on the winning side both quantities in (8) are at most $N^a/A$ and
on the losing side both exceed $A N^{1-a}$. The reduction is polynomial again.

Consequently both distinctions remain EXPTIME-hard at $b=1-a$. Neither can be
made in time $2^{o(N^a)}$, by §7. The membership arguments are unchanged
whenever their strict inequalities hold. We obtain the extra factor $\log N$ in
the time exponent for width in the open range $a+b<1$ using the grid and the
indicators of §6.

## 9. What if we only want an estimate?

The algorithm need only print a number. We allow a binary integer or a ratio of
binary integers. A positive estimate $v$ is within a factor $f$ of $z$ if
$z/f\le v\le fz$. For an estimate from above require $z\le v\le fz$.

**Corollary 9.** No deterministic polynomial-time algorithm can always achieve
any one of the following guarantees.

| Quantity                          | Forbidden factor    |
| --------------------------------- | ------------------- |
| Width, estimate from above        | $o(N/(\log N)^2)$   |
| Width, error in either direction  | $o(\sqrt N/\log N)$ |
| Length, error in either direction | $2^{o(N/\log N)}$   |

Use §8.2 with the estimator in place of the distinguisher. On the winning side
the width and log length are $O_J(\log N)$. On the losing side both are
$\Omega_J(N/\log N)$. In the first row the smaller estimates are $o(N/\log N)$
and the larger are $\Omega_J(N/\log N)$. In the second row the smaller estimates
are $o(\sqrt N)$ and the larger are $\omega(\sqrt N)$. In the third row apply
the first comparison to the **logarithm** of the estimate. Fixed positive
rational comparison constants small enough for the losing side suffice in rows
one and three. The bit lengths of numerator and denominator determine a
logarithm to within one. Rounded thresholds and polynomial comparison time
suffice throughout. $\square$

For example, no such estimate of length is possible even within
$2^{N^{1-\delta}}$ for fixed $0<\delta<1$. Here are quantitative versions.

**Corollary 10.** Fix rational $0<\delta<1$.

- Estimating width within $N^{1-\delta}$ from above, or $N^{(1-\delta)/2}$ in
  either direction, is impossible in time $2^{o(N^{\delta/2})}$.
- Estimating length within $2^{N^{1-\delta}}$ in either direction is impossible
  in time $2^{o(N^{\min(\delta,1/2)})}$.

Use §8.3 with $a=\delta/2$ and $A=8$ for width. The ratio of the two widths
exceeds $64 N^{1-\delta}$. For length take $a=\delta$ when $\delta<1/2$. The log
length gap exceeds $2N^{1-\delta}$ with room for rounding. When $\delta\ge1/2$
use the same calculation with $a=1/2$. At that endpoint (8) still gives log
lengths at most $\sqrt N/8$ and above $8\sqrt N$ by taking $K$ sufficiently
large. Thus in each case an estimate in the stated time would contradict the
hierarchy argument. $\square$

### What this says about finding a proof

An automatizer is allowed time polynomial in the input length **and the length
of a shortest proof**. The winning strategy of §4 may visit exponentially many
distinct positions. Its proof length bound already permits exponential time in
the number of source bits, the very time scale used in §7. The argument
therefore gives no contradiction to the existence of an automatizer. In the
[linear versus nearly exponential reduction](short_or_long_resolution.md#8-consequences-for-proof-search)
the short proof is linear, but the source problem there is SAT. Whether
polynomial-time search succeeds on those short instances remains open.

## 10. Independent checks and their scope

The [Lean development](../knowing/lean/README.md#games-and-resolution-width)
verifies the finite lower bound in
[`losing_cost`](../knowing/lean/Knowing/GameThreshold.lean). Its explicit
hypothesis `Fits` requires a projection of each input clause that passes a test
at a single row. The test can read the chosen children's labels. It refers to
the original game and has no winning-strategy hypothesis. The proof covers
assignments through cycles, the actual grid, the random restriction and sound
two-premise inferences. The same file proves the counting contradiction for the
clock. [`GameInputs`](../knowing/lean/Knowing/GameInputs.lean) checks the
transfer to selected children and the splitting of guarded triples.
[`BoundedBoard`](../knowing/lean/Knowing/BoundedBoard.lean) verifies the 34-step
amplification and the resulting lower bounds given the one-step growth
inequality. The spectral estimate is external. The complete translation from
machine to formula, the implementation of the projection, the upper proofs and
the asymptotic complexity statements are paper proofs.

The [reproduction program](../knowing/experiments/check_resolution_games.py)
uses small transition tables. On these tiny boards it lengthens the clock if
needed to exceed the row count. It enumerates every game on two positions,
checks the winning region independently by listing closed target-free sets, and
generates and replays ordinary resolution refutations for all 1,248 winning
starts. There are 800 losing starts. It checks 128 local transitions, including
clock rollover, against CaDiCaL. On a four-position game it varies the start and
checks all slots after conversion to exact occurrences. One of these proofs has
170,794 lines and width seven on 65,454 variables.

On an eight-position game the same proof procedure gives the following
measurements before the occurrence conversion.

| Bits per block | Variables | Proof lines | Width |
| -------------: | --------: | ----------: | ----: |
|              1 |     5,708 |      18,298 |     9 |
|              2 |     5,750 |      23,026 |     8 |
|              3 |     5,848 |      33,896 |     7 |

These widths describe the generated proofs. The experiments make no claim of
optimality and use grids far below the asymptotic thresholds.
