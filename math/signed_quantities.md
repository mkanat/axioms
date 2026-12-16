# Signed Quantities

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

How can we subtract two quantities before we know which is larger? Keep both. If
we add the same quantity to each side, the answer to every comparison remains
the same. We use this fact to derive arithmetic with signs from the nonnegative
quantities of [Analysis by Finite Requests](analysis_by_finite_requests.md). We
construct division from finite evidence of separation from zero. We also
construct limits with the supplied rate of agreement and characterize the
families with least upper bounds.

A separate interpretation identifies exactly which ordinary real numbers this
arithmetic describes. A number has a name just when one program of the
arithmetic language can supply a signed ratio within the requested error. A
later paper gives an explicit
[computable number outside this range](limits_of_increasing_sequences.md).

## 1. What can we keep?

Take distinct present individuals A and B. The numeral 0 is B. For $Sx$ form the
Collection of A with the numeral described by $x$. All numerals formed in this
way differ from A. The two members are available at every step. There is no
request to place a third point a negative distance away.

We use the [arithmetic of these writings](arithmetic_proofs.md). A ratio uses
two numerals $a,b$ and means $a/Sb$. Comparison uses cross multiplication. A
nonnegative **name** is a finite program answering any numeral request $n$ with
ratios $l_n,u_n$, together with a proof that

$$
l_i\le u_j,\qquad u_i\le l_i+e(i),\qquad e(i)=1/Si
$$

for every $i,j$. The [preceding paper](analysis_by_finite_requests.md)
constructs addition, multiplication and subtraction stopped at zero on names. We
write $a\dotminus b$ for that subtraction. In particular,

$$
a\dotminus b\le c \quad\Longleftrightarrow\quad a\le b+c.
$$

Strict inequality of two names has a finite witness. Some upper reply of the
smaller is strictly below a lower reply of the larger. Weak inequality requires
agreement with all the comparisons in the opposite direction. Equality of
quantities means weak inequality both ways.

Now keep two names $a,b$. Call them the credit and debit of the **balance**
$[a,b]$. A balance records the two specifications side by side. Such a record
uses the existing conventions for several entries. Even $[a,a]$ is legal. There
is no instruction to form a Collection of an individual with itself. Reading a
supplied description by Similarity is treated in
[Computing with Three Individuals](reading_and_writing_collections.md).

### 1.1 What question does a balance answer?

To compare two balances, add each debit to the other credit.

$$
[a,b]\le[c,d]\quad\Longleftrightarrow\quad a+d\le c+b.
$$

Use the same rule for $<$. Write $x\simeq y$ for weak comparison in both
directions. For example, $[2,5]\simeq[0,3]$ since $2+3=0+5$. The quantities on
both sides of this calculation are nonnegative.

Transitivity illustrates why the rule works. Suppose $a+d\le c+b$ and
$c+f\le g+d$. Adding gives $a+f+c+d\le g+b+c+d$. Cancelling $c+d$ gives
$[a,b]\le[g,f]$. Cancellation is a theorem for the original names. For strict
comparison one must preserve a gap. Given a separated pair of replies, request
the common addend to an error smaller than the gap. Conversely, in a separating
comparison of two sums the lower reply for the common addend is at most its
upper reply, so removing it preserves the separation.

See [Strict](lean/ReasonProblem/Signed/Strict.lean) and
[Order](lean/ReasonProblem/Signed/Order.lean), particularly `Le.chain`,
`Apart.remove` and `no_apart`. These statements do not require a procedure that
decides equality of arbitrary names.

## 2. How do we calculate?

Use the following programs, where each entry on the right is already available
from the nonnegative arithmetic.

$$
\begin{aligned}
0&=[0,0],&1&=[1,0],&-[a,b]&=[b,a],\\
[a,b]+[c,d]&=[a+c,b+d],\\
[a,b][c,d]&=[ac+bd,ad+bc].
\end{aligned}
$$

The last rule is forced if a balance is to act as the difference of its entries
and multiplication is to distribute. Indeed, write each nonnegative $a$ as
$[a,0]$. Then $[a,b]\simeq[a,0]-[b,0]$. Distributing gives two positive products
and two negative ones in exactly the displayed positions.

### 2.1 Do the answers depend on the entries we kept?

Adding the same amount to both entries preserves comparison by cancellation. For
the general case, $x\simeq y$ exactly when $x-y\simeq 0$. If a balance
represents zero, its credit equals its debit. Multiplying by any balance then
gives equal credit and debit, by commutativity and addition. Applying this to
$x-y$ and distributing proves that replacing $x$ by $y$ in a product preserves
equality. The same conclusion for addition follows by adding the crossed
comparisons.

Expanding the entries gives associativity, commutativity, both identities and
the two distributive laws. Swapping entries gives the additive inverse. A
nonnegative balance equals its credit less its debit stopped at zero, embedded
with zero debit. This reduces the order laws for products of two nonnegative
balances to the original order laws, with strict inequality for positive
factors. The detailed proofs are in
[Product](lean/ReasonProblem/Signed/Product.lean), including `Same.mul`,
`assoc_mul` and `Apart.scale`.

### 2.2 When can we divide?

To divide by $x=[a,b]$, supply either a reply witnessing $b<a$ or one witnessing
$a<b$. Consider the first case. We have $u_i(b)<l_j(a)$. By cross multiplication
a positive gap between ratios admits a smaller positive tolerance. Choose $e(n)$
smaller than that gap. Let $h(n)$ be the request with $Sh(n)=2Sn$. Its tolerance
is $e(n)/2$.

Request both names at $h(n)$. If the new lower reply for $a$ did not exceed the
new upper reply for $b$, the old lower reply for $a$ would be at most the old
upper reply for $b$ plus the two new errors. This contradicts the choice of $n$.
Thus $a\dotminus b$ has an explicitly positive lower reply. The earlier
reciprocal program applies. For the second case, exchange credit and debit and
negate the result.

The product of the answer and $x$ equals 1. Two answers with this property agree
by associativity and commutativity. Consequently the choice of separating
replies does not matter. The construction uses positive evidence. A denial that
two programs agree gives no instruction for selecting two separating replies.

[Reciprocal](lean/ReasonProblem/Signed/Reciprocal.lean) gives `Credit.request`,
`nonzero_iff`, `Nonzero.independent` and `divide`.

## 3. How do we use a sign we cannot decide?

Put $P([a,b])=a\dotminus b$. For any nonnegative name $c$,

$$
P(x)\le c\quad\Longleftrightarrow\quad x\le[c,0].
$$

This says that $P(x)$ is the least nonnegative upper bound of $x$. In
particular, $P$ preserves order. To see why both parts together recover $x$,
observe that

$$
a+(b\dotminus a)\simeq b+(a\dotminus b).
$$

Each side bounds both $a$ and $b$. Each is below any common bound, by the
subtraction law. This gives the crossed equality

$$
x\simeq [P(x),P(-x)].
$$

If $x\le y+[c,0]$, then $P(x)\le P(y)+c$. Indeed, $y$ is below $[P(y),0]$, and
the displayed characterization of $P$ applies. Exchanging the two balances
proves that an error bound for $x,y$ also bounds the difference between their
positive parts. The same holds for the negative parts.

[Parts](lean/ReasonProblem/Signed/Parts.lean) and
[Error](lean/ReasonProblem/Signed/Error.lean) prove these facts without a
comparison deciding the sign.

## 4. Does a rate of agreement suffice?

A sequence is given by two programs, one for credits and one for debits, each
answering an index and an accuracy request. Write $x_i$ for the balance at index
$i$. Say $x$ and $y$ are within $e(n)$ if each is at most the other plus
$[e(n),0]$.

Suppose a program $r$ guarantees that $x_i$ and $x_j$ are within $e(n)$ whenever
$i,j\ge r(n)$. The credits and debits themselves need never settle. For example,
the balances $[i,i]$ all equal zero.

By §3 both sequences of parts satisfy the original guarantee with the same $r$.
Use the [nonnegative limit construction](analysis_by_finite_requests.md) on each
part and put the resulting names together to obtain $x$. Asking for half the
error in each part proves that $x_i$ is within $e(n)$ of $x$ once
$i\ge r(h(n))$.

### 4.1 Can we keep the original rate?

Yes. Fix $n$ and $i\ge r(n)$. For any further accuracy $k$, take

$$
j=r(n)+r(h(k)).
$$

The difference between $x_i$ and $x_j$ is bounded by $e(n)$ and the difference
between $x_j$ and $x$ by $e(k)$. Thus each of $x_i,x$ is at most the other plus
$e(n)+e(k)$ for every $k$. A strict failure of the desired comparison at error
$e(n)$ would give a positive gap, and some $e(k)$ is smaller than that gap.
Hence $r(n)$ itself suffices.

A limit with a programmed rate conversely gives pairwise agreement by asking for
half the error. Any two limits agree by the same argument with arbitrarily small
error. See [Limit](lean/ReasonProblem/Signed/Limit.lean), `no_loss`,
`exact_requirement` and `unique`.

### 4.2 What about a least upper bound?

Fix any member $x_i$ of a family. Replace each $x_j$ by the nonnegative excess
$P(x_j-x_i)$. A nonnegative $u$ bounds all excesses exactly when $x_i+[u,0]$
bounds the original family. Every original upper bound $y$ lies above $x_i$, so
the excess $P(y-x_i)$ recovers $y$ on adding $x_i$ back.

Consequently a least balance bounding the family exists exactly when the family
has an upper bound and the excesses have a **locator**. For ratios $a<b$ this is
a program which can certify that $b$ bounds all excesses or that $a$ fails to
bound them. Either answer may be right. This is the
[earlier locator criterion](analysis_by_finite_requests.md) applied after
shifting. For an empty family every balance is an upper bound and subtracting 1
always gives a smaller one.

The member, upper bound and locator are explicit in
[Supremum](lean/ReasonProblem/Signed/Supremum.lean), `signed_iff` and
`empty_no_least`. A family here indexes a statement of the proof. Quantification
over its members supplies no operation for reading them.

## 5. Which ordinary numbers have we reached?

This section compares the construction with ordinary mathematics. It is the
first point where we use the conventional real line.

Interpret a ratio by division and a nonnegative name by the supremum of its
lower replies. The lower replies form a nonempty family bounded by each upper
reply. Their supremum lies in every interval. If two numbers lie in every
interval, their distance is at most $1/(n+1)$ for every ordinary natural number
$n$. Hence they coincide.

Interpret a balance by the difference of the two resulting numbers. This
interpretation preserves and reflects order, strict separation and equality. It
takes the displayed operations to ordinary addition, negation, multiplication
and reciprocal. It also preserves and reflects leastness among upper bounds. For
the nontrivial direction, suppose some ordinary upper bound were below the
interpreted least balance. A rational strictly between them would give a smaller
upper balance, since every rational has a constant signed name.

See [Ratio](lean/ReasonProblem/Interpret/Ratio.lean),
[Names](lean/ReasonProblem/Interpret/Names.lean) and
[Balance](lean/ReasonProblem/Interpret/Balance.lean), particularly `inside`,
`eq_balance`, `value_inverse`, `eq_cut` and `least`.

### 5.1 Exactly one signed ratio per request

An ordinary real number $r$ has a balance if and only if one program of the
arithmetic language, given $n$, produces two ratios $a_n,b_n$ with

$$
|(a_n-b_n)-r|\le 1/(n+1).
$$

Given a balance, return the two lower replies at half the permitted error.
Conversely the displayed guarantee implies that any two outputs from request
$h(n)$ onward agree within $e(n)$. Treat each output as a constant balance and
apply §4. For arbitrarily small errors a sufficiently late output is close both
to the balance obtained and to $r$. Its interpretation is therefore $r$.

This also answers the question for the cuts in
[What Changes at Infinity?](what_changes_at_infinity.md). Exactly the cuts of
numbers with such an approximating program occur.
[Points](lean/ReasonProblem/Signed/Points.lean) supplies the program and the
direct uniqueness proof. [Coverage](lean/ReasonProblem/Interpret/Coverage.lean)
proves `coverage`, `covers_cut` and ordinary convergence from a written rate.

We can even give a
[signed value to every proposed program](which_programs_name_a_number.md#23-is-the-answer-the-limit)
in this format. The resulting balance has the intended value whenever the
estimates meet the specification. That construction uses only the direct
calculation of §4.

## 6. What entered the proof?

We chose the questions about two entries, equality and accuracy. The programs
use only the rules derived for existing Collection descriptions. No participant
represents all answers at once. In particular, arithmetic does not require the
Observer to decide whether two names are equal or whether a sequence converges.

The [Lean checks](lean/README.md#signed-quantities) separate the direct
derivations from §5. The former use structural reasoning about finite writings.
The latter use the conventional numbers and completeness of the real line to
measure the range of the interpretation. Completeness of that target by itself
gives no new program. The
[paper on increasing sequences](limits_of_increasing_sequences.md) exhibits the
difference.
