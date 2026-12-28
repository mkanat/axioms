# Starting with arbitrary Collection answers

The [adaptive bound](adaptive_general.md) still holds if our earlier knowledge
includes answers about Collections of any depth. We assume a nonempty set of
feasible universes and no dimension cap. Two adjustments matter. We count only
the strict answer sheets still geometrically possible, and we take care to
discover any real ties even where one strict preference is impossible.

For example, suppose A ties B and $(A,C)$, and C favors B over A. Then $2AB=AC$
and $BC<AC$. The triangle inequality gives

$$
AB\leq BC<AC.
$$

There is just one strict Ordering left, yet we still need to discover whether B
ties A and C. Both $AB=BC=1$, $AC=2$ and $AB=1$, $BC=\sqrt 2$, $AC=2$ are
realizable.

## What to count

Collapse two differences into one class precisely when they are equal in
**every** feasible universe. A generic universe here means one with distinct
lengths for distinct classes. Let $H$ count the target sheets realized by
generic feasible universes. For the individual target the lists are still the
distinct classes at each Entity. For the full Ordering there is one list of all
classes.

Start each list with any chain of classes whose successive comparisons are
**strict in every feasible universe**. A longest such chain minimizes the bound.
Let $B$ count the remaining insertions, including any whose positions in generic
universes are already known. Then

$$
\lceil\log_2 H\rceil\leq Q\leq \log_2 H+2B.
$$

These are bounds on the number of new questions. They allow unlimited reasoning
about which universes are still possible.

## Why one fixed way to break ties works

The feasible squared-distance vectors form a convex set. Given realizations $X$
and $Y$, place each Entity at

$$
\big(\sqrt{1-t}\,X_i,\sqrt t\,Y_i\big),\qquad 0<t<1.
$$

Every Collection mark combines the same way, since taking marks is linear. Every
squared distance therefore becomes the weighted average of its old values. This
preserves all supplied ties and strict preferences, and keeps the individuals
distinct.

We can avoid any finite list of tie hyperplanes that do not contain the whole
feasible set. Deal with them one by one. If the current universe lies on a
hyperplane, mix in a sufficiently small amount of a universe off that
hyperplane. All previously avoided hyperplanes stay avoided.

In particular, fix a feasible generic universe $Y$. When an actual comparison
ties, simulate the strict search using the order in $Y$. Mixing a small amount
of $Y$ into the actual universe preserves every actual strict comparison of
individual differences and breaks every tie between classes in exactly this way.
Thus the simulated sheet is one of our $H$ sheets.

For the lower bound, take any proposed finite decision tree. Start with one
generic realization of each sheet and use the same small mixtures to avoid all
nonconstant tie hyperplanes of the tree while preserving the sheet. Every
question on those inputs is binary or constant.

## How to recover the real ties

Use the weighted insertion search on the $H$ generic sheets, with one small
change. Include **every** position in the binary search tree, even positions
currently supported by zero sheets. With $h$ surviving sheets and $r$ slots,
give slot $j$ weight

$$
p_j=(1-\eta)\frac{h_j}{h}+\frac{\eta}{r},\qquad 0<\eta<1,
$$

where $h_j$ is its supporting sheet count. The weights sum to one. The search
distinguishes all slots. Consequently it compares the inserted class with each
of its immediate neighbors, whenever present. The slots on either side of each
such neighbor would otherwise be indistinguishable.

Retain the actual answers. Every adjacent pair on a final list either began as a
known strict pair or was compared when the later member was inserted. Hence
every real tie and strict comparison follows along the list.

The chosen slot always has $h_j>0$ by our fixed rule for breaking ties. Its cost
is at most

$$
\log_2(1/p_j)+2\leq\log_2(h/h_j)+2-\log_2(1-\eta).
$$

Summing over the insertions gives $Q\leq\log_2 H+2B-B\log_2(1-\eta)$ for every
$0<\eta<1$. Taking the limit as $\eta$ tends to zero proves the stated bound.

## Few surviving sheets can still require many answers

The additive term matters even when the starting facts compare individual
differences directly. For $n=3s$ there are starting facts for which

$$
H=(s+1)^s,\qquad B=s^2,\qquad Q=s^2
$$

for the individual target. Even a shortest description of one particular
universe requires all $s^2$ additional answers, allowing arbitrary Collections.
Thus the gap beyond $\log_2 H$ can grow quadratically in $n$.

First consider one group of $s$ disjoint triples. In each triple distinguish two
differences $x_i,y_i$ sharing one Entity. Supply

$$
x_i<y_j\quad\text{whenever }i\ne j.
$$

At most one index can have $x_i\geq y_i$. Two such indices would give
$y_i\leq x_i<y_j\leq x_j<y_i$. In strict inputs this leaves $s+1$ ways to answer
the $s$ comparisons of $x_i$ with $y_i$. Either all $x_i<y_i$, or one particular
comparison reverses. Each choice is possible. For a reversal at $i$, place all
other $x$'s below $y_i<x_i$ and all other $y$'s above them.

Reuse the same $3s$ Entities to form $s$ such groups of differences. Call the
Entities $A_i,B_i,C_i$ with indices modulo $s$. In group $b$ use

$$
x_{bi}=A_iB_{i+b},\qquad y_{bi}=A_iC_{i+b},\qquad 0\leq i<s.
$$

Each group uses disjoint triples and no difference repeats across groups. Supply
the preceding comparisons separately within each group. Put every difference of
an earlier group below every difference of a later group. Put all unused
differences in a known strict order above the groups.

The only unsettled individual questions compare $x_{bi}$ with $y_{bi}$. The
groups can be ordered internally independently, giving $H=(s+1)^s$. Every such
Ordering is realizable near a regular simplex. Each $A_i$ has $s$ unresolved
pairs on its list and can include one member of each in a longest chain. All
other lists are already sorted. Hence $B=s^2$, and asking the remaining
questions separately costs $s^2$.

### Why every one of those answers can be necessary

Choose small disjoint intervals of squared lengths near 1, one per group in
their prescribed order, with midpoints $c_b$. Fix the unused squared lengths
slightly higher in their prescribed order. Keep everything so close to 1 that
every such choice is realizable. Within each group set

$$
x_{bi}^2=c_b+t_{bi},\qquad y_{bi}^2=c_b-t_{bi}.
$$

The supplied within-group comparisons say $t_{bi}+t_{bj}<0$ for $i\ne j$. Choose
the particular universe $t_{bi}=-\epsilon\sqrt{p_{bi}}$ for distinct primes
$p_{bi}$ and sufficiently small $\epsilon>0$.

On these variables every Collection comparison asks for the sign of an affine
function with rational linear coefficients, since marks use dyadic weights.
Fewer than $s^2$ additional questions leave a nonzero rational direction $v$
annihilated by all their linear parts. Choose its sign so an entry of maximum
absolute value is positive.

Move from $t$ along $v$ until the first entry reaches zero. Exactly one does,
since two simultaneous crossings would make the ratio of two distinct prime
square roots rational. Every other entry is still negative. In that group the
supplied strict inequalities therefore still hold.

This motion stays within the chosen intervals. By the first crossing, the
positive entry of maximum speed has moved by at most its own initial distance
from zero. Every entry has therefore moved by at most $\max_{bi}|t_{bi}|$.
Choose the initial offsets less than half the smallest interval radius.

This changes one individual answer to a tie while preserving all the supplied
answers, including the extra Collection answers. So fewer than $s^2$ answers
cannot determine even this one universe's individual sheet.
