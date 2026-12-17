# Linear or Nearly Exponential? Resolution on Fixed Incidence Graphs

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Take an unsatisfiable formula in which every clause has three distinct variables
and every variable occurs twice positively and twice negatively. Exchange a plus
and a minus on **one variable**. The formula can remain unsatisfiable while the
length of a shortest resolution refutation jumps from $O(N)$ to more than
$2^{N^{1-\epsilon}}$, where $N$ counts variables and $\epsilon>0$ is arbitrary.

We give a polynomial-time reduction from 3-SAT. At each source size the entire
incidence graph, all but at most $N^\epsilon$ signs and a variable order are
fixed. Every output is unsatisfiable. A satisfying assignment of the source
gives a linear number of ordered resolution lines. In the other direction, from
**any** refutation within the larger bound we can recover a satisfying
assignment of the source in time polynomial in the formula and proof lengths.

The lower bound allows arbitrary sound inferences of a clause from two clauses.
Its proof uses a grid of possible prefixes, a restriction with one surviving
copy per point and a matching computed separately at each line of the proof. A
variant gives simultaneous gaps in width, depth and memory use. In particular,
the minimum number of literals kept at once goes from at most $N^\epsilon$ to
more than $N^{2-\epsilon}$.

## 1. Two different questions

The eight clauses on $x,y,z$ obtained by choosing all eight sign patterns forbid
all eight assignments. Delete any one clause and exactly one assignment
survives. Imagine a device with eight switches, one per clause. It always prints
an unsatisfiable formula. With all switches on, a resolution refutation is very
long. Turn off one switch and the surviving assignment tells us how to write a
short refutation.

We build this device for arbitrary numbers of source variables. Each switch
exchanges the signs of two occurrences of a single output variable. A single
switch gives an explicit pair with very different proof lengths. The
computational result concerns the whole family. Deciding which length to expect,
given all the switch settings, is NP-hard.

### Definitions

A clause is a finite set of literals, interpreted as a disjunction. Resolution
infers $A\lor B$ from $A\lor x$ and $B\lor\neg x$. An input line cites a clause
of the given formula. A derived line cites its parents and pivot. Lines may be
reused arbitrarily, and the last line of a refutation is empty. Length counts
lines including inputs. Width counts literals in the widest line. In the ordered
proofs here the pivot is the earliest variable of **both** parents in the
supplied order. Along each path towards the empty clause the pivots therefore
occur in strictly increasing order.

For the lower bound allow any implication $A,B\models C$ on clauses. The
inference can be checked by setting every literal of $C$ false and checking
whether the two remaining clauses can both be true. This also allows one premise
to be repeated. No further variables or axioms are required. Fresh variables in
derived lines can be assigned constants throughout the argument.

By a fixed incidence graph we mean that the same variable occupies each slot of
each clause. Only its sign can change. We count the variables of the **output**
by $N$. An exact three-literal formula with four occurrences per variable has
$4N/3$ clauses.

### Results

**Theorem 1.** Fix $0<\epsilon<1$. For all sufficiently large $p$, let $F$ be a
subset of the $8\binom p3$ clauses on triples of distinct variables. There is a
deterministic polynomial-time map $F\mapsto H(F)$ with the following properties.

1. Every $H(F)$ is unsatisfiable. Every clause contains three distinct
   variables, and each variable occurs exactly twice with each sign.
2. For given $p$ the slots, a variable order and all signs except for
   $8\binom p3$ disjoint pairs are fixed. The two entries of each pair have
   opposite signs and refer to one variable. The number of changeable entries is
   at most $N^\epsilon$.
3. If $F$ is satisfiable, $H(F)$ has an ordered refutation with $O(N)$ lines and
   width at most $N^\epsilon$. Given a satisfying assignment, one can write it
   in polynomial time.
4. From any refutation with at most $2^{N^{1-\epsilon}}$ lines one can recover a
   satisfying assignment of $F$ in deterministic time polynomial in the combined
   input and proof size. This holds for the two-premise rule above. In
   particular, if $F$ is unsatisfiable, even this rule requires more than
   $2^{N^{1-\epsilon}}$ lines.

The proof below actually forces that many **distinct derived clauses** on the
hard side. Small source sizes can be padded with unused variables. The
restriction to exact triples preserves NP-hardness. To replace a shorter clause,
take all sign patterns on enough private new variables to fill it to width
three. Simplify repeated literals and discard tautologies first.

**Corollary 2.** For arbitrarily large $N$ there are two such formulas,
differing in just two literal signs, on opposite sides of the gap. Two is the
minimum positive number of sign changes compatible with the occurrence counts.

Use the eight clauses above, with $p-3$ other source variables. Delete just one
of the eight. Property 2 changes one pair, while properties 3 and 4 give the
lengths. A single sign change would disturb the balance of its variable. This
example needs no complexity assumption.

Four occurrences are also the first possible uniform upper bound on variable
occurrences. With at most three, any $s$ clauses involve at least $s$ variables
by counting the $3s$ slots. Hall's theorem matches the clauses to distinct
variables. Set each matched variable to satisfy its clause. This is
[Tovey's observation](https://arxiv.org/pdf/2405.16149#page=1).

### What was known

[Atserias and Müller, Theorem 2 and §7](https://arxiv.org/pdf/1904.02991#page=2)
proved NP-hardness of automating resolution. In their size parameter $m$ they
obtain a gap from $m^{1+\delta}$ to $2^{m^{1/(2+\delta)}}$ for arbitrarily small
fixed $\delta>0$. We use their idea of disabling groups of variables to
eliminate wide proof lines.
[Bell, Theorem 1.3](https://eccc.weizmann.ac.il/report/2020/105/download/#page=3)
already obtains a polynomial ordered proof versus an exponential lower bound for
unrestricted resolution, and considers several other proof systems.
[Arteche, Atserias, de Rezende and Khaniki, §4](https://arxiv.org/pdf/2506.16956#page=27)
give a polynomial-time witness extractor for short resolution proofs of formulas
expressing the nonexistence of small refutations.

Here we ask how far the two lengths can be separated **in the size of a sparse
output**, while fixing even its incidence graph. We use a different formula. It
requires every binary prefix to occupy a place in a polynomial number of rows.
The proof of the gap and the extraction algorithm are given in full below. Only
the clause inference systems specified above are covered.

## 2. A tree forced into a grid

Number the source variables from $1$ to $p$. Write $C_1,\ldots,C_m$ for the full
list of possible triples with signs, so $m=8\binom p3$. Give each entry a
control variable $Q_j$ and include the unit $Q_j$ for $C_j\in F$ or $\neg Q_j$
otherwise.

Fix a dimension $r\ge3$, to be chosen in §7. Put

$$
       q=4rp,\qquad W=q^r,\qquad D=rq,\qquad w=p^{r-2}.
$$

At depth zero there is one root row, located at a fixed point of the grid
$[q]^r$. At each depth $1,\ldots,p$ there are two rows at every grid point. The
point together with its depth is a **cell**. Allowed children are all rows at
the next depth whose point differs in at most one coordinate. Both copies are
available. A parent sees at most $D$ child cells.

Each row $u$ at depth $a$ owns a variable $P_u$ saying it is active, and two
variables $X_{u,i,0},X_{u,i,1}$ for each $1\le i\le a$. The latter indicate the
value at position $i$ of its prefix. Require the root to be active by a unit. In
every row include

$$
  \neg P_u\lor X_{u,i,0}\lor X_{u,i,1},
  \qquad
  \neg P_u\lor\neg X_{u,i,0}\lor\neg X_{u,i,1}.
$$

### Making a choice

To require at least one of $A_1,\ldots,A_s$ when $P$ holds, take $Z_0=P$ and
fresh flags $Z_1,\ldots,Z_{s-1}$. Use

$$
   \neg Z_{i-1}\lor A_i\lor Z_i \quad (1\le i<s),
   \qquad \neg Z_{s-1}\lor A_s.                       \qquad (1)
$$

Choosing just $A_j$ permits the assignment $Z_i=[i<j]$ for $1\le i<s$. When $P$
is false, giving all choices and flags a common arbitrary bit satisfies the
list. The row owns its choices and flags.

### Internal rows

An active row $u$ at depth $a<p$ must choose a child for each of the two
possible next bits $b$. For each $b$ use (1) with one bit $A_{u,b,v}$ per
allowed child $v$. For $A=A_{u,b,v}$ include

$$
\begin{aligned}
 &\neg P_u\lor\neg A\lor P_v,\\
 &\neg P_u\lor\neg A\lor\neg X_{v,a+1,1-b},\\
 &\neg A\lor\neg X_{v,i,c}\lor X_{u,i,c}
      &&(1\le i\le a,\ c=0,1).
\end{aligned}                                        \qquad (2)
$$

Thus a chosen child of an active row is active, agrees with its parent and adds
$b$. In the last line information travels from child to parent. This direction
will let resolution eliminate the child's bits in order.

### Leaves

Each leaf $u$ uses (1) with choices $B_{u,j}$ over all $m$ clauses. Require a
selected clause to be present whenever the leaf is active. Require its literals
to be false. For $B=B_{u,j}$ use

$$
       \neg P_u\lor\neg B\lor Q_j,
       \qquad \neg B\lor X_{u,i,c}
            \quad\text{for each literal in }C_j,           \qquad (3)
$$

where $c$ is the value of variable $i$ falsifying that literal.

Call this formula $G(F)$. Except for the polarities of its control units the
formula is independent of $F$. It has width at most three. If its root unit is
omitted, setting every row variable to zero and the controls to the prescribed
values satisfies it.

**Lemma 3.** If $2^p>2W$, then $G(F)$ is unsatisfiable for every $F$.

By induction, every bit string of length $a$ must occur in some active row at
depth $a$. Each active row has exactly one prefix. There are only $2W$ leaf
rows. $\square$

This counting argument never used (3). The leaf clauses will be essential to the
short proofs.

## 3. What the satisfying assignment buys

**Lemma 4.** If $\alpha$ satisfies $F$, the formula $G(F)$ has an ordered
resolution refutation using a linear number of lines in the number of input
clauses, with width at most $p+3$.

For a row at depth $a$ our goal is to derive

$$
          T_u=\neg P_u\ \lor\ \bigvee_{i=1}^a X_{u,i,1-\alpha_i}.
                                                             \qquad (4)
$$

A subclause containing $\neg P_u$ works just as well. This convention avoids any
appeal to weakening. The clause rules out an active row matching the specified
prefix.

Start at the leaves. For an absent clause, resolve the first clause of (3) with
$\neg Q_j$ to get $\neg P_u\lor\neg B_{u,j}$. For a present clause, use a
literal satisfied by $\alpha$. The corresponding second clause of (3) gives
$\neg B_{u,j}$ with one mismatch from (4). Resolve each choice against its own
line of (1), then eliminate the flags from first to last. Only the guard and
mismatches remain.

At an internal row use just the list for $b=\alpha_{a+1}$. For each candidate
child $v$, resolve its exclusion with the first clause of (2) on $P_v$. Resolve
away each child mismatch present, using the last line of (2) for the first $a$
positions and the second line for the new position. This leaves
$\neg P_u\lor\neg A$ with a subset of the parent mismatches. Use the list as
before. At the root the resulting clause is $\neg P_{\mathrm{root}}$, and the
root unit finishes the proof.

Here is the elimination order. Put all controls first. Process the rows in order
of decreasing depth, breaking ties in any fixed way. Within a row put the choice
bits first, then the flags in list order, then $P_u$, then the prefix indicators
in order of position, with either fixed order at a position. Eliminate child
mismatches in that order. Each pivot is earliest in both parents. A clause
derived for a child can be cited by all its parents. Each choice costs at most a
constant times the number of input clauses attached to it. During the transfer a
child mismatch is deleted or replaced by one parent mismatch. This proves both
bounds. $\square$

## 4. How to read a short proof

We now go in the opposite direction. Given the proof, we want to read a
satisfying assignment out of it. We cannot afford to record the prefixes of an
entire binary tree. Instead, we will maintain a small set of rows at each line.
First discard any line that mentions too many different cells by making it true
permanently.

### 4.1 One surviving row per cell

Keep the root active. In each other cell independently choose one of its two
copies uniformly to be active and an independent fair bit $z$. Set the two
activity variables accordingly. In the inactive copy set **all** other variables
of the row to $z$. Set controls according to $F$.

Every input clause belonging to an inactive row is now true. In particular, the
unguarded last clause of (2) contains both $\neg A$ and $X_{u,i,c}$. These two
underlying variables have the same value in the inactive row. The same check
works for the unguarded clauses of (3). In active rows set pointers into
inactive rows to false. This last step cannot undo any earlier assignment.

For a literal belonging to a non-root cell, at least one of the four equally
likely local settings makes the literal true permanently. For an activity
variable choose which copy lives. For any other variable make its row inactive
and choose the common bit. Pick one literal in each of $w$ distinct non-root
cells on a line that mentions at least that many. The chance of missing all
these selected settings is $(3/4)^w$.

**Lemma 5.** If there are $L$ distinct derived clauses and

$$
                         L(3/4)^w<1,                       \qquad (5)
$$

one can make every such wide derived clause true in polynomial time in the input
and proof lengths.

For each wide clause count a failure if all $w$ selected settings are missed.
The initial expected number of failures is less than one. Fix cells
successively, choosing a setting minimizing the remaining conditional
expectation. Each event has conditional probability zero if a selected setting
has been hit, and $(3/4)^h$ if $h$ of its settings are still undecided and the
others were missed. The four conditional expectations average to the current
one. Their comparison uses integers on a common denominator $4^w$, and at the
end there are zero failures. $\square$

A permanently true line can simply be given empty support in the argument below.
It stays in the proof with its original index. Every other derived clause now
depends on at most $w$ active rows, including the root.

### 4.2 Why the grid has enough children

Identify each cell with its one surviving row. Let $\Gamma(S)$ be the union of
the allowed children of rows in $S$, keeping only active copies. Give the leaves
one additional, purely mathematical grid layer of possible children by the same
rule. It contributes no variables and no constraints to the formula.

**Lemma 6.** Every set $S$ of fewer than $p^r$ rows satisfies
$|\Gamma(S)|\ge4|S|$.

It suffices to consider one depth since different depths have disjoint target
layers. At the root use its one grid position. For a set of grid points $P$, let
$U_i(P)$ be the union of the full lines parallel to coordinate $i$ meeting $P$,
identified with points in the next layer. Define

$$
       h(P)=p\sum_{i=1}^r |U_i(P)|-q|P|.
$$

If the claimed inequality fails, $h(S)<0$ since each $U_i(S)$ is contained in
$\Gamma(S)$ and $q=4rp$. Choose $P\subseteq S$ minimizing $h$. It is nonempty.
Deleting the $a$ points on any occupied line removes a whole line of $q$ points
from the corresponding $U_i$ and can only decrease the others. The change in $h$
is at most $-pq+qa$. Minimality gives $a\ge p$.

Starting at one point of $P$, change coordinates $1,\ldots,r$ in order, staying
in $P$ and allowing the current value as a choice. At each step there are at
least $p$ choices, and the final point records every choice. Thus $|P|\ge p^r$,
a contradiction. $\square$

### 4.3 What we remember at a line

Write $N(C)=C\cup\Gamma(C)$. A state for $C$ records a prefix of the right
length on every row of $N(C)$. In addition, it makes the following choices for
the rows in $C$.

- At an internal row choose one surviving child for each bit. Its recorded
  prefix must be the parent's prefix followed by that bit.
- At a leaf choose one present clause of $F$ falsified by its recorded
  assignment.

In either case set the chosen bits to one, the other choices to zero and the
flags as in (1). Interpret indicators by the recorded prefix. This sets all
variables owned by $C$. No separate choices are needed on the virtual layer.

Restriction to any subset of $C$ is immediate, keeping the prefixes on its
one-step neighborhood. If a leaf has no possible choice when we try to construct
a state, **its assignment satisfies $F$**. This is the only way the algorithm
will return an answer.

For each line $i$ let $S_i$ be the set of owners of variables still read on that
line. Take $S_i=\varnothing$ for a permanently true clause. Thus $|S_i|\le w$
for every derived clause. An input clause needs at most two owners. In what
follows $p$ is sufficiently large that $w\ge2$ and

$$
                         2Dw+w<p^r.                        \qquad (6)
$$

We will assign to each line a support $C_i\supseteq S_i$ with $|C_i|\le D|S_i|$.
For an input take $C_i=S_i$. Every state for these owners makes the input true.
For (2), for example, a pointer set to one in an active row leads to the active
copy of a child with the prescribed prefix. All child indicators appearing in
the input therefore have the required values. A false guard or a false pointer
already satisfies the corresponding guarded implication.

### 4.4 Computing supports

**Lemma 7.** Suppose $S\subseteq U$ and $|U|<p^r$. In polynomial time we can
find $S\subseteq C\subseteq U$ with $|C|\le D|S|$ and give each row of
$U\setminus C$ two children outside $N(C)$, all distinct across the entire
assignment of children.

Start with $C=S$. Give each remaining row two requests, one for each bit. Try to
match the requests to distinct allowed children outside $N(C)$. If this fails, a
deficient set of requests gives a nonempty set $B\subseteq U\setminus C$ of
their rows with

$$
                  |\Gamma(B)\setminus N(C)|<2|B|.           \qquad (7)
$$

Indeed the two requests of a row have identical neighborhoods. In a maximum
matching, start at an unmatched request and follow alternating paths. No
unmatched destination is reachable. Every reachable destination is matched to a
reachable request, in addition to which the starting request is unmatched. This
gives the deficient set. One can find a maximum matching by augmenting along
such paths until none remains. Each matching computation takes at most $2|U|$
augmentations.

Add $B$ to $C$ and repeat. Each failure strictly decreases

$$
                           |N(C)|-3|C|.
$$

At most $|B|$ new rows and fewer than $2|B|$ new children enter the
neighborhood. Initially the quantity is at most $D|S|$, since each row has at
most $D$ children. By Lemma 6 it is always at least $|C|$. Each failure also
increases $|C|$, so the algorithm terminates with the claimed bound and a
matching. $\square$

For a derived line $i$ with parents $a,b$, put

$$
                 U_i=C_a\cup C_b\cup S_i.
$$

Apply Lemma 7 to $S_i\subseteq U_i$, which is possible by (6). Keep the
resulting $C_i$ and matching. Process lines in proof order. The supports are
allowed to differ at different uses of a clause if one works with a proof list.
No consistency of matchings between lines is needed.

### 4.5 Walking back to a witness

**Lemma 8.** From a refutation satisfying (5) we can recover a satisfying
assignment of $F$ in polynomial time in the formula and proof lengths.

The empty clause has empty support. Begin with its empty state. Maintain a state
on $C_i$ falsifying the current line. If the line is derived, extend the state
to $U_i$ using the saved matching.

Here is why extension works. Keep every old prefix on $N(C_i)$ and all old
choices. Give new rows the children in the matching, with the bit of each
request specifying the final bit of that child. Process the rows and their
children in increasing order of depth. Each previously unassigned prefix is
either determined by a **unique** matched incoming edge or can be set to all
zeros. The matched targets are outside $N(C_i)$, so no demand overwrites a
remembered prefix. A new row may already have a prefix because it was an old
neighbor. Its outgoing edges still go to fresh targets. At a leaf, scan $F$ for
a falsified clause, returning the assignment if none exists.

Unless we have returned a witness, we now know all values needed by the
conclusion and both premises, with permanently true clauses understood. The
conclusion is still false. At least one parent is false, since any completion of
the partial assignment respects the sound inference. Select a false parent and
restrict the state to its support. Parent indices strictly decrease. Reaching a
false input is impossible by §4.3. Hence we must return a witness. $\square$

If a proof repeats clauses, first keep only their earliest derivations and
redirect references. This can only decrease the number of derived lines.
Equivalently Lemma 5 can count distinct clauses and we can still use every line
in the backward walk.

The method also works if many variables have been identified or replaced by
constants. Interpret each proof literal by that substitution from the start.
Soundness of a two-premise inference is preserved because any assignment to the
remaining variables induces one to the original variables. A substituted
tautology is permanently true. For the wide-line test use distinct cells of the
substituted variables. This observation will let us impose all the occurrence
restrictions at once.

## 5. Four occurrences and no short clauses

We describe the conversion to $H(F)$. It takes linear space in the number of
literal occurrences of $G(F)$. The same conversion works for any
width-at-most-three formula with nonempty clauses on distinct variables. The
uniform sign claim will use the particular form of our control units.

### 5.1 Splitting a variable

Keep one master $x$ and give each occurrence of $x$ its own new variable,
preserving the sign of the occurrence. Arrange them on a directed cycle

$$
     x,\quad n_1,\ldots,n_s,\quad y_1,\ldots,y_t,\quad x
$$

with negative copies first and positive copies last. Use the clause
$\neg a\lor b$ for each directed edge $a\to b$. Omit unused masters. Either list
may be empty. The cycle forces equality, and each sign now occurs at most twice.

We can recover the original clauses on the masters by ordered resolution with a
linear number of lines. Use the negative copies in forward order to derive
$x\to n_i$ successively. Use the positive copies in reverse order to derive
$y_j\to x$ successively. For example, join $x\to n_i$ to $n_i\to n_{i+1}$ by
resolving on $n_i$. The two lists can be processed in either relative order. Put
every copy before all masters.

In a copied input clause, eliminate copies according to this global order.
Replace $\neg n_i$ by $\neg x$ with the first kind of implication, and $y_j$ by
$x$ with the second. No two occurrences in that clause have the same master.
This costs one resolution per occurrence. We can now append the ordered proof of
§3 on the masters.

### 5.2 Filling a short clause

For each missing slot use a private copy of the enforcer $E_{3,2,2}$ of
[Zhang, Peitl and Szeider, Appendix A.1](https://arxiv.org/pdf/2405.16149#page=22).
Here it is in signed integer notation, with $-i$ meaning the negation of
variable $i$.

$$
\begin{array}{cc}
 (-1,-4,-8) & (-2,-6,-8)\\
 (-1,-6,8) & (-4,-7,8)\\
 (-3,-5,7) & (-2,5,6)\\
 (-3,4,-7) & (3,-5,6)\\
 (2,5,7) & (2,3,4)
\end{array}
$$

Each triple is a clause. The assignment with just $4,7,8$ true satisfies all ten
clauses. All satisfying assignments set $1$ false. This last constant-size check
can be made by enumerating the 256 assignments, or by the
[Lean proof of `pin_valid`](../knowing/lean/Knowing/ProofThreshold.lean).
Variable $1$ occurs only twice negatively. Use its positive literal to fill the
missing slot. All other variables already have the required counts.

Eliminate $2,3,5,7,4,6,8$ in that order, retaining the non-tautological
resolvents at each elimination. Eliminating a variable this way preserves
exactly the assignments to the remaining variables that admit an extension.
Indeed a failure to extend would require the two opposite values from two
clauses and would falsify their resolvent. The remaining formula on $1$ is
satisfiable and forces it false, so the negative unit is available. This takes
constant work per copy. Place the seven variables and then $1$ of each enforcer
before the occurrence copies. Resolve the added literals out of every padded
clause in the prescribed order.

### 5.3 Completing all counts

List the missing signed occurrences as $c_1,\ldots,c_h$, with multiplicity, in
order of variable. If $h=0$ we are done. If $h=1$ add one unused variable with
its four missing occurrences. Now $h\ge2$. Add fresh variables $y_i,z_i$ and the
following clauses, reading indices cyclically.

$$
\begin{aligned}
 &c_i\lor y_i\lor\neg z_i,\\
 &y_i\lor\neg y_{i+1}\lor\neg z_i,\\
 &z_i\lor z_{i+1}\lor\neg y_i.
\end{aligned}                                                  \qquad (8)
$$

Both new variables have each sign twice. All three clauses have distinct
variables and are satisfied by setting all new $y_i,z_i$ to one, irrespective of
the old variables. Put these unused proof variables last in the order.

Conversely, identify all occurrence copies with their masters, give each
enforcer the displayed satisfying assignment and satisfy (8) as indicated. Every
input becomes a true clause or a clause of $G(F)$. The observation after Lemma 8
applies. Thus the long-proof argument and extraction work directly on proofs of
$H(F)$.

## 6. Keeping every slot fixed

Only the units on $Q_j$ depended on the source. Consider one control variable
$Q$. Apart from its unit, its occurrences are all positive, in (3). Give the
unit a copy $t$ and use the cycle

$$
                   Q\to t\to y_1\to\cdots\to y_k\to Q
$$

regardless of the sign of the unit. This realizes either the first negative copy
or the first positive copy in §5.1. Use the fixed elimination order
$y_k,\ldots,y_1,t$ in both cases. The implication $Q\to t$ is already present.
The reverse implication can be obtained by following the positive suffix back to
$t$ when needed.

There is one missing signed occurrence of $t$ after padding, of opposite sign to
its occurrence in the padded unit. It has the same position in the list of
deficits either way. Thus the choice of the source bit changes just that
occurrence in (8) and the one in the padded unit. All enforcers, cycles, other
slots and the order are fixed. Disjoint variables carry different source bits.

## 7. How large is the gap?

For fixed $r$, the internal rows contribute $O_r(Wp^3)$ literal slots. There are
at most $2Wp+1$ rows, at most $2D$ children per internal row, two lists and
$O(p)$ clauses per candidate in each list. There are $2W$ leaves, each with
$\Theta(p^3)$ choices. The leaf lists also give a matching lower bound on the
number of slots. The conversion in §5 costs a constant factor and has at least
one copy per original occurrence. Hence

$$
            N=\Theta_r(Wp^3)=\Theta_r(p^{r+3}).
$$

The number of ordered proof lines in the satisfiable case is $O(N)$. The
conversion adds only constant-width steps. Width is $O(p)$, and a direct list of
signed variable numbers, pivots and parent indices takes $O(Np\log N)$ bits. The
formula takes $\Theta(N\log N)$ bits with fixed-length variable names.

For $p>8r^2+1$,

$$
                  2Dw+w=(8r^2p+1)p^{r-2}<p^r.
$$

Also $2W<2^p$ for all sufficiently large $p$. Choose $r$ so that
$(r+3)\epsilon>5$. Then $N^{1-\epsilon}=o(w)$ and $16\binom p3\le N^\epsilon$
for large $p$. Since $2(3/4)^3<1$, every proof with at most $2^{N^{1-\epsilon}}$
lines satisfies (5). All steps of the construction and the extraction are
polynomial for fixed $r$. This proves Theorem 1. $\square$

### How many clauses must we keep at once?

Depth counts inferences along a longest path to the empty clause. A proof may
load inputs, add a resolvent while retaining both parents and erase clauses. It
may derive an erased clause again. Clause space is the largest number of clauses
present at once. Total space counts their literal occurrences instead.

**Space and depth variant of Theorem 1.** For any fixed $0<\epsilon<1/2$, one
map satisfying Theorem 1 also gives these simultaneous gaps for ordinary
resolution.

| Minimum cost                 |   Satisfiable source |  Unsatisfiable source |
| ---------------------------- | -------------------: | --------------------: |
| Width, depth or clause space |     $\le N^\epsilon$ |     $>N^{1-\epsilon}$ |
| Total space                  |     $\le N^\epsilon$ |     $>N^{2-\epsilon}$ |
| Tree-like length             | $\le 2^{N^\epsilon}$ | $>2^{N^{1-\epsilon}}$ |

The distinctions matter. A linear list of lines could still require us to
remember a large fraction of the list throughout the proof.

First consider the long side. If every derived clause has fewer than $w$
literals, **any** choice of the settings in §4.1 suffices. After substitution,
each such clause mentions fewer than $w$ non-root cells. The walk in §4.5 would
therefore recover a satisfying assignment, regardless of the length. This proves
the width lower bound $w$ even for the two-premise rule. A proof of depth $h$
unfolds to a tree with at most $2^{h+1}-1$ lines. By (5) it must have at least
$(4/3)^w$ lines, so $h=\Omega(w)$.

Now use two general results about ordinary resolution. For clauses of width
three, the width bound gives clause space $\Omega(w)$ by
[Atserias and Dalmau, as stated in Theorem 3.1 of Filmus et al.](https://arxiv.org/pdf/1409.2978#page=4)
and total space $\Omega(w^2)$ by
[Bonacina, Theorem 1.1](https://ilariobonacina.github.io/publications/2016-B-icalp.pdf#page=3).
In particular the latter bound counts many literals **at the same time**.

On the short side a single $Q_j$ occurs in $2W$ guards. Following its cycle in
§5.1 could cost as much depth as there are leaves. Before splitting variables,
give each $Q_j$ a balanced binary tree with $2W$ leaves, one per guard. The root
is $Q_j$, with its original unit. Give each other node a fresh variable and
include an implication from child to parent for every edge. Use the
corresponding leaf in place of $Q_j$ in (3). The extra $O(Wm)$ clauses preserve
the estimate for $N$. Identifying every node with its root recovers the old
lower bound. The root still occurs only positively outside its unit, so §6
applies unchanged.

Place these tree variables, parents first, before the other masters. For an
absent clause derive the negative units down its tree once, in depth
$O(\log W)$. For a present clause the short proof uses no guard. Each original
variable now has $O_r(p^3)$ occurrences. A row sees $O(D)$ possible children and
$O(D)$ possible parents, and even a leaf has only $m$ local choices.
Consequently §5 recovers each needed clause in depth $O_r(p^3)$. The leaf
derivation in §3 costs $O(m)$ more depth, and each of $p$ internal layers adds
$O(p+D)$ along any path. The ordered proof thus has $O(N)$ lines, width $O(p)$
and depth $O_r(p^3)$.

Unfold this proof into an ordered tree. Derive one parent, keep its final clause
while deriving the other parent and erase both after resolving. By induction
this uses at most $h+2$ clauses at depth $h$, hence total space $O_r(p^4)$. The
space bound allows recomputation and need not preserve linear length. Finally
choose $(r+3)\epsilon>10$. This ensures $N^{2-\epsilon}=o(w^2)$ as well as all
the other strict comparisons needed in the table. $\square$

### Counting printed bits

The same long bound is available with input bits $n$ in the exponent in place of
variables. The strict inequality in our choice of $r$ absorbs the extra
logarithm. For a short proof whose **total printed length** is linear in $n$, we
give a padding variant in which each added link is needed even for
unsatisfiability.

Before splitting occurrences, replace the unit on the root by

$$
  Y_1,\qquad \neg Y_i\lor Y_{i+1}\ (1\le i<k),\qquad
  \neg Y_k\lor P_{\mathrm{root}},\qquad k=Wp^4.
$$

No other clauses mention the fresh $Y_i$. Place these masters first among the
masters, in increasing order. We recover the root unit with $k$ constant-width
resolutions. For the lower bound, setting every $Y_i$ true recovers the original
formula after the substitution of §5.

Every refutation must cite each of the $k+1$ padded copies of the displayed
clauses. To see this, remove one link. Make all row variables zero, set the
controls according to $F$, and set the chain true up to the break and false
after it. This works also for a missing initial unit or missing final link. Make
each occurrence copy agree with its master and use the satisfying settings from
§5 for the auxiliary variables. All remaining clauses hold.

The resulting formula has $N'=\Theta_r(k)$ variables and $n=\Theta_r(k\log k)$
bits. The new lines, including those for splitting and padding, cost
$O(k\log k)$ bits. The old proof costs at most this much as well, since
$Np=O_r(k)$. Thus the short case takes $\Theta(N')$ lines and $\Theta(n)$ bits
with fixed-length indices. With $(r+4)\epsilon>6$, the long case still takes
more than $2^{n^{1-\epsilon}}$ lines. Theorem 1 itself uses no such chain.

## 8. Consequences for proof search

**Corollary 9.** Unless $\mathrm P=\mathrm{NP}$, no deterministic searcher is
guaranteed to output a resolution refutation in polynomial time on the short
side, even given the order and allowed unrestricted resolution.

Run such a searcher to its promised cutoff and check the result. On the long
side it cannot print a proof in time. This would decide 3-SAT. It also rules out
an automatizer with running time polynomial in the input and shortest proof
lengths, under the same assumption.

Conversely, under $\mathrm P=\mathrm{NP}$ one can decide in polynomial time
whether a given proof prefix can be completed within a unary bit budget. Double
the budget until a proof exists, then recover its bits by successive queries. A
line has at most $2N$ literals and its parent references use logarithmically
many bits in the line count. This yields an automatizer.

**Corollary 10.** For every fixed $0<\eta<1$ it is NP-hard to approximate
shortest resolution length within a factor $2^{N^{1-\eta}}$ in either direction
on formulas of the form in Theorem 1.

Choose $\epsilon<\eta/2$. The short bound times the square of the factor is
eventually smaller than the long bound. Compare the bit length of the estimate
with $N^\beta$ for a fixed rational $1-\eta<\beta<1-\epsilon$.

[Finding Short Resolution Proofs One Row at a Time](finding_short_proofs.md)
used an oracle to limit access to the input. Here we give the searcher the
entire formula. The unconditional lower bound is on proof length on the long
side. Proving that every polynomial-time searcher fails on some **short** side
inputs would separate P and NP. That remains open.

## 9. Checks

The
[Lean development](../knowing/lean/README.md#resolution-on-a-fixed-incidence-graph)
checks the finite lower bound. In
[`short_implies_possible`](../knowing/lean/Knowing/ProofThreshold.lean), take
$r=d+2$. For $p>8r^2+1$, a two-premise proof with at most $2^a$ distinct derived
clauses and $3a<p^d$ implies that the enabled source clauses have a satisfying
assignment. In the same file `wide_derived` proves the width bound with no
length assumption. Both theorems take a substitution mapping each input clause
to a permanent truth or a consequence of an allowed prefix clause. The layout,
expansion, restriction, matching, extension of labels and prefix clause checks
are formalized. The construction of the substitution in §5, the ordered proofs,
the algorithmic time bounds and the asymptotic reduction are paper proofs.

The [reproduction program](../knowing/experiments/check_prefix_proofs.py) checks
35 ordered refutations, all eight switches of a three-variable menu with and
without control trees, and 6,750 matching and support cases. One proof has
273,369 lines for 102,816 variables. An independent checker replays the
resolutions. The extractor gets the formula and proof without the witness.

On one small instance the control trees reduced depth from 53 to 47 and
increased length from 74,002 to 80,440 lines. Both proofs had width five. The
depth-first traversal used 25 clauses and 69 literals at its respective peaks in
each case. These tests give no empirical lower bound.
