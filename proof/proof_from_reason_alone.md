# Proof From Reason Alone

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

What can the Observer know without making another decision?

A favors B over C. C favors A over B. We can tell you whom B favors. How many
entries of a much larger book of decisions could we need to prove a single
answer?

For questions about individuals a shortest path gives a smallest set of
sufficient decisions. Even with arbitrarily nested Collections, in a finite book
on $n$ individuals at most $n(n-1)/2-1$ decisions are needed to force any one
answer. Sometimes we need that many. Allow conditional statements in the book
and even three individuals can require arbitrarily many entries.

We give an exact condition under which linear arithmetic recovers every possible
list of answers. Two decisions that make a midpoint show why the condition
matters.

We give finite certificates for every possible and impossible answer to a
permissible question on a finite record. Checking them takes polynomial time in
the combined lengths of the input and the explicit certificate. Must a short
proof exist? Can we find one quickly? We show that these questions are
equivalent to the corresponding complexity questions for exact semidefinite
feasibility, even for consistent books of ties and one request about three
individuals. For our explicit algebraic witnesses we prove an exponential lower
bound in the number of steps of a repeated squaring construction.

What if a proof must work after every repetition of an instruction? We derive
the rule for reusing a proof, characterize exactly what the proof must remember
and give a verified procedure for finding an invariant among proposed decisions.

There is another way infinity enters the question. On just three individuals we
give a consistent family of decisions that forces a tie although **every finite
selection permits all three answers**. We determine exactly which selections
force the tie. For arbitrary families on finitely many individuals, one rule of
inference using Stability, together with the finite record test, suffices to
refute every impossible answer.

_Construction and proof._ The Observer can only use finite reasoning in a
construction. Sections 1–10 consider finite books. The proofs already reason
about all completions. Sections 11–12 distinguish a finite check from the
general argument justifying its repeated use. Sections 13–16 use infinite
reasoning in proofs. No step asks the Observer to collect infinitely many
decisions or survey all possible completions.

## 1. Who told you what B thinks?

I asked A which of B and C was more similar to it. It said B.

I asked C which of A and B was more similar to it. It said A.

You tell me that B favors A over C.

How did you find out? B hasn't said a word.

You could show me the following picture.

![The first decision leads from AB to AC. The second leads from AC to BC. Together they lead from AB to BC.](figures/path.svg)

_Figure 1: Follow the two decisions from left to right. Each step goes from a
smaller difference to a larger one. The endpoints give B's answer._

Why can we use AC both times? A was answering the first question and C was
answering the second. We need a reason that the difference from A to C is the
same as the difference from C to A.

That took quite a bit of work in
[Space From Reason Alone](../space/space_from_reason_alone.md). Once we've done
the work, we can use the result every time we see the same pair of individuals.
In this example the rest of the proof fits in two instructions. Take decision 1.
Then take decision 2.

Now put those two decisions aside. Suppose I show you a different book with a
million decisions in it. Some of them concern B. You read the whole book and
tell me that I **can't** figure out whom B favors.

What could you show me to prove _that_?

## 2. What is a proof?

### 2.1 A question we can ask

We use the [definitions and laws of the space paper](../space/formalized.md). At
a stage the Observer has created a finite set of distinct individual Entities.
Two distinct participants can form a Collection $(X,Y)$. Either member can
itself be a Collection.

Write $\sigma(P;X,Y)$ for the question of which of X and Y is more similar to P.
Its answers are $+$ for X, $-$ for Y and $0$ for a tie. The three participants
must be distinct. We must also be able to choose a different individual from
each of their three supports. The support consists of all the individuals in the
description.

For example, A, B and $(A,B)$ are three different participants. Try to pick
three different individuals from them. We can't. There's no answer to that
question. Calling it a tie would already be a mistake.

We check the formation rules and this Participation test before doing any
reasoning about answers. All records and questions below pass those tests.

### 2.2 What have we left open?

A **record** $R$ is a finite list of decisions we use as premises in a proof.
The space axioms give the Observer no built-in way to keep or consult such a
book.

A **completion** gives one answer to every permissible question on these
individuals, agrees with the record and obeys all the laws. There is no limit on
the finite depth of Collections in those questions.

Let $C(R)$ be the set of completions. For a question $q$, put

$$
A(R,q)=\{s(q)\mid s\in C(R)\}.
$$

We consider all completions permitted by the space laws, in unrestricted
dimension. We have no extra promises about the arrangement. What do we know?

- No answers remain. The record is inconsistent.
- One answer remains. The record **forces** that answer.
- Two or three answers remain. The book doesn't settle the question.

In any one universe the question already has an answer, even if the Observer
never asked it. Finding two completions gives the Observer no power to change
that answer.

A tie is one answer. Leaving both strict answers possible is quite a different
matter. In fact we'll see in Section 4 that whenever both strict answers are
possible, a tie is possible too.

To show me that I can't find out B's answer from the book, show me two
completions that agree with every entry in the book and disagree about B. We'll
need a finite way to show me a completion.

A **certificate** is a finite object accompanied by a specified test. We require
that the test finish even when the object is nonsense. A test is **sound** if
acceptance guarantees the claim. A collection of tests is **complete** for a
class of claims if every true claim in the class has a certificate some test
accepts. An accepted certificate for a forced answer gives a finite proof of
that answer. In Section 13 we will ask which proofs still have this form when
the premises themselves range over an infinite family.

Here is one way to organize the whole job. For each of the three answers $d$,
consider the record $R$ with $q=d$ added. Supply either a witness that this
record has a completion or a refutation showing that it has none. To prove one
answer forced we need one witness and two refutations. If we've already checked
consistency of $R$, the two refutations suffice.

### 2.3 Can we keep a proof?

Suppose $R$ forces $q=d$. Then

$$
C(R\cup\{q=d\})=C(R).
$$

Every completion on the left is on the right by restriction. Every completion on
the right already gives the answer on the left. We can write the conclusion in
the book and use it in a later proof without giving up any choice.

This also explains why a proof survives creation. Restrict any completion of the
enlarged record to the old participants. By the representation theorem we can
just erase the new points from its drawing. The restriction completes the old
record, so it gives the old conclusion. We must still check that the enlarged
record is consistent before calling anything forced.

A checker can therefore keep a numbered list. An entry can cite earlier entries.
Check each entry once, reject forward references, and keep track of which
assumptions are in force. A proof made under a temporary decision can be used in
that branch. To remove the decision we have to cover all possible branches,
refuting any we discard. This is sound because the sets of completions of the
three branches partition $C(R)$.

## 3. How little of the book do we need?

First allow only questions about individuals, both in the book and in the
request. We put no bound on the dimension of a drawing.

Make one vertex for each unordered pair of individuals used as a difference. For
each strict answer draw an arrow from the smaller difference to the larger. For
a tie draw an arrow each way. Label every arrow with the number of the decision
that supplied it. Include both vertices of the request even if they never
appeared in the book.

**Theorem 1 (the path test).** The record is inconsistent exactly when a
directed cycle uses a strict arrow. Otherwise a path with a strict arrow forces
a strict comparison in its direction. A path of ties forces a tie. If neither
vertex can reach the other, all three answers are possible.

**Proof.** By
[T1 and T3](../space/formalized.md#10-representation-theorem-paper-37) we can
read the vertices as lengths in every completion. Following arrows can only
increase a length or leave it alone. Even one strict increase prevents a return
to the starting length.

Merge vertices joined by ties. If there's no forbidden cycle, the remaining
strict arrows form a directed acyclic graph, with no loops. Repeatedly take a
vertex with no incoming arrow, remove it and assign it the next integer rank.
Give every pair in a merged vertex the same rank. Insert unused pairs anywhere
in this ordering.

Here's where we use
[T4](../space/formalized.md#30-proof-of-the-dimension-claim-about-point-orderings-t4).
**Every** weak order on the pairs can be realized by a drawing, ties included.
The converse of T1 then supplies answers about arbitrarily nested Collections as
well. So these ranks certify consistency.

If two vertices are incomparable we can add an arrow in either direction without
making a cycle. We can also merge them. A cycle introduced by merging would have
given a path between them before merging. Apply the same ranking argument to all
three choices. This proves the converse. $\square$

For the million-decision book, two lists of ranks can now settle the matter.
Check every decision against both lists. Check that they differ on B's question.
We never have to draw a million points.

### 3.1 A shortest explanation

Someone may have taken a considerable detour to arrive at the right answer.
Could another method, even one using all the space axioms, get there from fewer
of the original decisions?

**Theorem 2 (fewest premises).** In a consistent individual record the smallest
number of decisions sufficient to force a given forced answer is the length of a
shortest path for that answer in the original graph, with one step per arrow.
For a strict answer start at the smaller difference. For a tie either direction
works.

**Proof.** A shortest path has no repeated vertex. It uses each decision at most
once, even though a tie supplied two arrows. By Theorem 1 those decisions
suffice.

Conversely take any sufficient subset. It's consistent since we only removed
decisions. Apply Theorem 1 to this smaller book. There must be a path proving
the answer there. A shortest such path uses at most as many arrows as there are
decisions in the subset. All its arrows were available in the original book.
$\square$

The gap can be arbitrarily large between a short statement and the number of
premises it requires. With one subject O, record just

$$
OX_0 < OX_1 < \cdots < OX_k
$$

as $k$ adjacent decisions. Every one is necessary to conclude that O favors
$X_0$ over $X_k$. One missing link leaves all three answers open.

### 3.2 What does the checker pay?

Suppose vertex and decision numbers fit in machine words. Given the indexed
graph, a breadth-first search finds a shortest path in $O(v+m)$ work for $v$
vertices and $m$ decisions. To check consistency we can find the connected
components of the tie edges, then sort the contracted graph by the removal
procedure above, maintaining counts of incoming arrows. That also costs
$O(v+m)$. With unsorted pairs of names, sorting their occurrences to assign
vertex numbers first costs $O((m+1)\log(m+2))$ comparisons.

Once the record is checked and indexed, replaying a path of $k$ references costs
$O(k+1)$ word operations. At each step the checker looks up the decision, checks
the current endpoint and direction, moves to the other endpoint, and remembers
whether it has seen a strict step. Finally it checks the destination and the
requested sign.

If the book comes from a stranger we have to account for checking the book too.
Two correct entries on the first page can't tell us whether the last page
contradicts them.

## 4. Can a million decisions about four individuals be necessary?

Now allow Collections of any finite depth. Even with four individuals there are
infinitely many questions to put in the book.

### 4.1 Counting shares

Write a list of shares for each participant. An individual gets one in its own
position and zero elsewhere. At each branch take the average of the two lists.
For instance,

$$
((A,B),(A,C)) \qquad\text{and}\qquad (A,(B,C))
$$

both have list $(1/2,1/4,1/4)$ in the order A, B, C. By Uniqueness of
Collections they name the same participant. We can check this without searching
for a way to rearrange the parentheses.

These numbers can be kept exactly. At depth $h$ a common denominator is $2^h$,
which uses $h+1$ binary digits. We can store a description once and refer back
to it in later descriptions. Computing the lists in order avoids expanding every
occurrence of a shared branch. Positive entries give the supports for
Participation. We also check distinct members at every Collection and distinct
participants in each question.

### 4.2 Counting the unknowns

Let there be $n\ge 3$ individuals. In a drawing, put one of them at the origin
and write $G$ for the matrix of inner products of the other $n-1$ points. It is
symmetric, with

$$
d=\frac{n(n-1)}2
$$

independent entries. Drop the origin entry from each share list. Write
$Q_G(u)=u^{\mathsf T}Gu$. For a question $q=\sigma(P;X,Y)$ form the row

$$
L_q(G)=Q_G(Y-P)-Q_G(X-P).
$$

The sign is exactly the answer. The key observation is that the lists are known.
Squaring a distance leaves a **linear** expression in the unknown entries of
$G$.

By the
[finite record test](../space/formalized.md#29-proof-of-the-finite-record-test-t3),
the allowed matrices are exactly the positive semidefinite ones with
$Q_G(e_i-e_j)>0$ for every two distinct individuals. Here $e_i$ is the shortened
list of individual $i$, so the origin has the zero list. Positive semidefinite
means $Q_G(u)\ge 0$ for every vector $u$. It lets us realize the matrix by
actual vectors. The strict inequalities keep the individuals distinct.

Rescaling $G$ by a positive number preserves all answers. Its trace, the sum of
the squared distances to the origin, is positive. Set it to one. The remaining
set $K$ is convex and lies in an affine space of dimension $d-1$. Each decision
cuts it by a hyperplane or an open half-space.

If two completions give opposite strict answers, take the segment between their
normalized matrices. All the recorded decisions hold along the segment. The
requested row passes through zero, proving our assertion about ties in
Section 2.

### 4.3 A sharp bound

**Theorem 3 (size of a sufficient record).** In a finite book on $n\ge 3$
individuals, every forced answer follows from at most $d-1$ decisions. Every
inconsistent record has an inconsistent subset of at most $d$ decisions. Both
bounds are attained even if all the questions concern individuals.

**Proof.** We'll use
[Helly's theorem](https://courses.grainger.illinois.edu/CS598GAA/sp2025/lectures/notes/23/convexity.pdf).
In dimension $d-1$, a finite family of convex sets with empty intersection has a
subfamily of at most $d$ with empty intersection.

Here is the argument, including the case of open sets. Take a smallest
empty-intersection subfamily. For each member choose a point belonging to all
the others. If there are more than $d$ members the points are affinely
dependent. Split a nonzero dependence into its positive and negative parts and
divide both by their common total weight. We get two convex combinations on
disjoint index sets giving the same point. For each member, at least one
combination avoids its index. That puts the common point in every member, a
contradiction.

Intersect each decision's set with $K$. This gives the inconsistency bound. For
a forced strict answer, say $L_q>0$, add the convex set where $L_q\le 0$ in $K$.
The intersection is empty. Any empty subfamily must include this new set since
the original record is consistent. That leaves at most $d-1$ decisions.

For a forced tie, first erase **every strict decision**. Suppose a matrix
satisfying the remaining ties in $K$ gave a nonzero answer. Move a small
positive fraction of the way toward it from a matrix satisfying the original
record. All the finitely many strict decisions still hold and the answer has
changed. This contradicts necessity. Now keep a basis of the recorded tie rows.
They all vanish on the same nonzero matrix, so their rank is at most $d-1$.
Those basis decisions suffice.

To attain the bounds, arrange all $d$ unordered pairs in a circle so that
neighbors share an individual. Start with AB, AC, BC. To add a new individual Z,
break the circle between two neighbors. List all the new pairs with Z in the
gap, starting with the unshared endpoint of the left neighbor paired with Z and
ending with the unshared endpoint of the right neighbor paired with Z. Every
adjacency still works.

Cut the circle once and require strict increase along the resulting list. Each
step is a permissible individual decision. Comparing the two ends is also
permissible. By Theorem 2 every one of the $d-1$ steps is necessary. Close the
circle with one more strict increase and we have a contradiction that disappears
whenever we remove any entry. $\square$

For four individuals the answer to our question is **five**. For example,

$$
AB < AC < BC < BD < CD < AD
$$

needs all five decisions to settle whether A favors B over D. No amount of
nesting can force us to need six. This bounds the number of entries we have to
cite. One entry could itself take a whole book to write down.

## 5. When does linear arithmetic suffice?

Suppose we forget that $G$ has to come from a drawing. We can now try any
symmetric matrix. Every real answer list is still available to us, but we may
have introduced spurious ones.

Here's a way to tell exactly when that shortcut works. Fix a finite list of
permissible questions, including any we propose to ask later.

**Theorem 4 (a simultaneous tie).** The following conditions are equivalent.

1. Every list of signs obtained from an arbitrary symmetric matrix is obtainable
   from a drawing.
2. There is a single drawing in which all the listed questions tie and the $n$
   individuals are affinely independent.

In the second condition the $n-1$ vectors from the chosen origin are linearly
independent. Equivalently their Gram matrix is positive definite.

**Proof.** Let $H$ be such a positive definite matrix. For any symmetric $B$,
take $H+\epsilon B$ for sufficiently small $\epsilon>0$. It stays positive
definite, since $Q_H$ has a positive minimum on the unit sphere and $|Q_B|$ is
bounded there. Every listed row has value $\epsilon L_q(B)$. This realizes the
entire sign list at once.

For the converse, let $W$ be the span of the symmetric coefficient matrices of
the rows, using the inner product $\langle U,V\rangle=\operatorname{tr}(UV)$.
Thus $L_q(G)=\langle D_q,G\rangle$, where

$$
D_q=(Y-P)(Y-P)^{\mathsf T}-(X-P)(X-P)^{\mathsf T}.
$$

Choose a basis of $W$ from the rows. Start with the identity matrix. Consider a
basis row whose value there is nonzero. Since the basis rows are independent, we
can solve linear equations for a symmetric matrix giving the opposite value on
that row and zero on all other basis rows. Read off its signs on the whole list.

By condition 1 a drawing realizes those signs. Scale its Gram matrix by a
positive factor to cancel the chosen value exactly. Add this scaled matrix to
the identity. No other basis value changes. Do this once for each nonzero basis
value. We've added only positive semidefinite matrices, so the result is still
positive definite. All basis rows now vanish, and hence so does every listed
row. $\square$

For individual questions we can put all the points at equal distances from one
another. The same drawing works for many Collection questions. For instance take
A, B, C and D at the vertices of a regular tetrahedron. A, D and $(A,D)$ all tie
B and C. The three questions are covered together.

### 5.1 How do we certify a linear deduction?

Suppose A favors B over C and $(A,D)$ ties B and C. What does D think?

Abbreviate the row comparing B and C at a subject P by $L_P$. Expand the two
squares. The squared length of P cancels, so

$$
L_D=2L_{(A,D)}-L_A.
$$

The right side is negative. D favors C. The certificate consists of the two
references and the multipliers $2$ and $-1$. The checker recomputes the rows and
compares coefficients. It never has to guess where D is.

In general, orient each strict row so that its required value is positive. Write
these rows as $a_i$ and the tie rows as $b_j$. A refutation is an identity

$$
\sum_i u_i a_i + \sum_j v_j b_j=0,
\qquad u_i\ge 0,\qquad \sum_i u_i=1.
$$

The $v_j$ are unrestricted. Applied to any proposed solution the left side would
be strictly positive. This test is sound for every record.

When Theorem 4 applies, these refutations suffice for every impossible
assignment on the list. To see why, restrict to the subspace where all $b_j$
vanish. If the convex hull of the restricted $a_i$ contains zero, a convex
combination vanishes there. Back in the whole space it is a linear combination
of the $b_j$, as required. Otherwise, identify the restricted rows with vectors
by an orthonormal basis. The point $z$ of the hull nearest zero satisfies

$$
\langle a_i,z\rangle\ge \|z\|^2>0
$$

for every restricted row, by considering the segment from $z$ toward that row.
So $z$ solves the linear requirements. With no strict rows the zero matrix
solves them. Theorem 4 turns any such solution's signs into a drawing.

This is a form of the
[linear alternative behind Farkas' lemma](https://mathweb.ucsd.edu/~njw/Teaching/Wn14_171A/LPBook_Gill.pdf#page=65).
Rational coefficients suffice. For a refutation, fix the zero multipliers at
zero and solve the remaining rational equations by elimination. Approximate the
free parameters by rationals closely enough to keep all positive multipliers
positive. The same argument gives rational solutions to feasible linear sign
requirements. A positive definite simultaneous tie can likewise be certified by
a rational matrix, checking the rows and positive pivots in symmetric
elimination. Positive definiteness is open within the solution space of the tie
equations.

### 5.2 Where does the shortcut fail?

Let $M=(A,C)$ and record two ties.

1. B ties A and C.
2. A ties B and M.

Now ask D whether it favors B or M. No decision even mentioned D.

Put A at the origin and denote the vectors of B, C and D by $b,c,z$. Write $Q$
for squared length. The decisions give

$$
Q(b)=Q(b-c),\qquad Q(b)=Q(c)/4.
$$

The first says $2\langle b,c\rangle=Q(c)$. Substitution gives

$$
Q(b-c/2)=Q(b)-\langle b,c\rangle+Q(c)/4=0.
$$

In a drawing a vector of squared length zero is zero. Therefore $b=c/2$. D must
tie B and M. The record is possible, for example with A, B, C and D at $0,1,2,3$
on a line.

To see exactly what the linear computation lost, try this symmetric matrix in
the order B, C, D.

$$
G=\begin{pmatrix}
1&2&1/2\\
2&4&0\\
1/2&0&1
\end{pmatrix}.
$$

Both ties hold and every pair of individuals has positive squared separation.
Yet $Q(b-z)=1$ and $Q(c/2-z)=2$. The matrix says D favors B. The missing
requirement is positive semidefiniteness. A vector of zero squared length here
has a nonzero inner product with $z$.

We have a useful short rule for actual drawings. Once we prove $Q(u)=0$, we can
set $\langle u,v\rangle=0$ for every $v$. Otherwise $Q(v+tu)$ would be negative
for some real $t$. This rule explains how two decisions can settle a question
about **every** later D. B and M remain different participants. In a drawing
their marks coincide.

### 5.3 Can exactly two answers remain?

Erase the second decision. Keep just the fact that B ties A and C. Could A favor
B over M? The same calculation now gives

$$
AB^2-AM^2=Q(b-c/2)\ge 0.
$$

So A can tie B and M or favor M. Put A and C at $(-1,0)$ and $(1,0)$. Putting B
at $(0,0)$ gives the tie. Putting B at $(0,1)$ gives the strict answer. These
two drawings and the one inequality account for all three branches. Theorem 1
tells us why we couldn't have seen this example with questions about individuals
alone.

## 6. Is there always a finite proof?

The preceding methods are inexpensive to check in many examples. What happens
when none of them finds a proof?

**Theorem 5 (finite certificates).** Given a finite record and a permissible
question, there is a sound and complete test by finite certificates for the
exact set of possible answers. Verification costs polynomial time in the
combined bit length of the input and certificate in the encoding below.

### 6.1 Ask only whether equations have a solution

Take one proposed answer and add it to the record. Use $n-1$ real coordinates
per individual, fixing the origin. By T1 this many suffice. Compute squared
differences using the shares. Keep every tie as a polynomial equation. For each
strict requirement $f>0$, including every required separation of individuals,
introduce its own auxiliary real variable $w$ and use

$$
fw^2-1=0.
$$

This has a solution in $w$ exactly when $f>0$. The auxiliary variables are part
of the proof. They add no Entities. We now have a list $F_1,\ldots,F_m$ of
rational polynomials in variables $x_1,\ldots,x_s$, each of degree at most four.
A common real zero is equivalent to a completion of this branch.

### 6.2 Showing me a possible world

Give me a single rational polynomial $p(t)$, two rationals $l<r$ and a rational
polynomial $h_j(t)$ for each variable. I check

$$
p(l)p(r)<0,\qquad
F_i(h_1(t),\ldots,h_s(t))=p(t)k_i(t)
$$

for supplied rational polynomials $k_i$. There must be a real root of $p$
between the endpoints. At that root all the equations hold. I don't have to find
the root or even check that there's only one.

For example, for $x^2=2$ and $xw^2=1$, take $p(t)=t^4-2$, endpoints $1,2$,
$x=t^2$ and $w=t^3/2$. The first residual is $p(t)$ and the second is
$p(t)(t^4+2)/4$. An irrational witness can have a wholly rational certificate.

Why does this always work? By the
[transfer principle for real closed fields](https://www.cs.umd.edu/~gasarch/COURSES/752/S25/slides/AlgorithmsInRealAlgGeom.pdf#page=78),
a system of rational polynomial equations with a real solution has a solution in
the real algebraic numbers. Its finitely many entries generate a finite
separable extension of the rationals. By the
[primitive element theorem](https://stacks.math.columbia.edu/tag/030N) they are
all rational polynomials in a single real number $t_0$. Take $p$ to be its
minimal polynomial. It has a simple root at $t_0$, so nearby rational endpoints
with opposite signs exist. Every residual vanishes at $t_0$ and hence is
divisible by $p$.

### 6.3 Showing me an impossible world

This time give me positive rational numbers $c_j$ and rational polynomials
$U_j,V_i$ such that

$$
1+\sum_j c_j U_j^2+\sum_i V_iF_i=0
$$

as a polynomial identity. At a common zero of the $F_i$ the left side would be
at least one. For example, the two equations $x=0$ and $xw^2-1=0$ admit the
refutation

$$
1-w^2 x+(xw^2-1)=0.
$$

Completeness here uses a substantial theorem of real algebra. Apply
[the Positivstellensatz, Theorem 1.2.9 in Lombardi, Perrucci and Roy](https://arxiv.org/abs/1404.2338),
over the ordered field of rationals to the equations alone. With no
disequalities the multiplicative term is one. With no inequalities the
nonnegative term is a sum of positively weighted squares. The remaining term
belongs to the ideal generated by the equations. This is precisely the displayed
identity.

### 6.4 How much work did we hide?

List the individuals explicitly. Write descriptions as leaves and pairs of
earlier references. Write rationals as binary integers with positive
denominators. For Section 6.2 use dense univariate coefficient lists, including
zeros. For Section 6.3 list the nonzero monomials with explicit binary
exponents. Reject malformed data before using any reference.

The share lists have polynomial bit length by Section 4.1. There are
polynomially many variables and equations. Expanding each $F_i$ is polynomial
work because its degree is bounded by four. In Section 6.2 each substituted
monomial multiplies at most four supplied polynomials. Endpoint evaluation takes
a number of steps bounded by the dense list length. In Section 6.3 each product
pairs terms from just two explicit lists. Add exponents, multiply coefficients,
collect equal powers and compare with zero.

These operations have polynomial bit cost too. Each product coefficient before
collection uses a bounded number of input factors, except for endpoint powers
whose exponents are bounded by the dense list length. Even multiplying all the
denominators of the polynomially many terms in a sum gives a denominator of
polynomial bit length. The same bounds apply when a claimed identity fails.

Check one certificate for each of the three branches. The witness branches give
exactly $A(R,q)$. This proves Theorem 5. $\square$

We could enumerate all finite binary strings in order of length and check each
as a proposed certificate. The theorem guarantees that eventually one succeeds.
This is a terminating decision procedure. It could be a terrible way to find a
proof.

In particular, Theorem 3 only bounds how much of the book we need. Theorem 5
charges for every coefficient in the proof we produce from those pages. Neither
theorem gives a polynomial bound on that bill in the length of the book alone.

## 7. Will a short proof always do?

Suppose I claim to have a quick way to verify the result of any computer program
that halts. I ask you to give me a complete record of its execution. I check the
first state, each successive step and the result.

How long could my "quick" check take on a program that ran for a hundred years?

Theorem 5 lets us charge for the entire certificate in just this way.
[Cook and Reckhow](https://www.cs.utoronto.ca/~sacook/homepage/cook_reckhow.pdf)
distinguish efficient verification from a polynomial bound on proof length.
Let's ask two stronger questions.

1. Does every forced answer have a proof checkable in polynomial time whose
   length is polynomial in the length of the record and question **alone**?
2. Can we find such a proof in polynomial time?

We count bits and ordinary computation on bits. A question can refer to earlier
descriptions as in Section 6.4. We want one checker and one polynomial for all
sizes. We will consider other ways of writing proofs besides the particular
certificates in Section 6.

### 7.1 Where we already have both

For individual questions the path and rank tests give us both guarantees. Here's
a larger class. Suppose we're given a rational positive definite matrix tying
every question in the record and the request. Include its length in the input.
The vanishing of the rows and the positive pivots can be checked by exact
rational elimination.

For each possible answer use the linear system of Section 5.1. Replace each
oriented strict inequality $a_i(G)>0$ by $a_i(G)\ge 1$. With finitely many
positive values a single positive rescaling achieves this, and the ties stay
ties. There is no trace restriction in this test.

By
[polynomial-time rational linear programming](https://www2.isye.gatech.edu/~nemirovs/OPTITR2024.pdf#page=464)
we can find a solution or decide that none exists in polynomial bit time. In the
latter case solve the linear equations and inequalities for the refutation
multipliers in Section 5.1 by the same method. Theorem 4 justifies the positive
answers. The checker needs only the supplied simultaneous tie and the linear
certificates.

Even the matrix needn't be supplied when the regular simplex works. Give the
$n-1$ non-origin points squared length two and all their mutual inner products
one. The resulting matrix is the identity plus the all-ones matrix. Evaluate
every row on it. If all vanish, we can proceed.

### 7.2 What can one question say?

In Section 5 each question gave us a matrix $D_q$ of rank at most two. It was
the difference of two outer products. A general linear constraint on a symmetric
matrix can use a coefficient matrix of full rank. Does the rank bound give us an
easier problem?

Consider **exact semidefinite feasibility**. Given rational linear equations on
the entries of a symmetric matrix $S$, decide whether there exists a real
positive semidefinite $S$ satisfying all of them. We allow singular solutions.
An approximate solution doesn't settle the question. We use the usual explicit
matrix input, with coefficients written in binary.

One direction is easy. Translate a record by Section 4.2. Use $G$ as the unknown
matrix. Keep all tie equations and, as above, impose a lower bound of one on
each positive quantity, including every individual separation. Add a nonnegative
slack variable for each lower bound by putting it in a separate one-by-one
diagonal block. For example, write $a(G)-s=1$ with $s\ge 0$. Set the entries
between blocks to zero. This gives one problem of exact semidefinite
feasibility, of polynomial size. We can use it three times to find the possible
answers.

The surprise is that we can go the other way, even if we only write **ties** in
the book. We'll need a way to talk about vectors without ever making a vector an
Entity.

## 8. How much can we say with ties?

Use just two kinds of question. One involves three individuals. The other asks A
about B and $(A,C)$ for three distinct individuals A, B and C. Together their
ties can require B to be the midpoint of A and C by Section 5.2. Write
$M(A,B,C)$ for those two ties.

All labels used below are introduced before the decisions involving them. We are
describing finite records. The coordinates used to prove that they have
completions need never be determined by the Observer.

### 8.1 Adding differences without identifying individuals

In a drawing write the name of a point for its position. How could we require

$$
A_1+\cdots+A_m=B_1+\cdots+B_m
$$

where the same label may occur several times? We could try to walk successively
by $A_i-B_i$ and require the walk to close. But it might return to the start
halfway through. We can't give the starting point a second individual name.

**Lemma 1 (a closed walk).** We can impose the displayed equation using $O(m)$
new individuals and midpoint decisions. Every drawing of the given individuals
satisfying the equation can be extended to meet the decisions, leaving all old
points fixed.

**Proof.** Cancel common labels, counting multiplicity. If nothing remains we
are done. Use $m$ for the remaining length. Introduce fresh individuals
$Z_1,\ldots,Z_m$. Take the following $2m$ steps in order.

$$
A_1-Z_1,\ldots,A_m-Z_m,\quad
Z_1-B_1,\ldots,Z_m-B_m.
$$

![Each vertex of a six-step walk has a different list of outstanding Z terms.](figures/walk.svg)

_Figure 2: The order of the steps matters. Subtract each auxiliary point once
before adding any of them back. In the drawing used for the proof, the list at a
vertex distinguishes it from every other vertex._

Use fresh vertices $R_0,\ldots,R_{2m-1}$ and return to the name $R_0$ for the
last destination. To make a step $U-V$ from R to S, take a fresh H and impose

$$
M(R,H,U),\qquad M(S,H,V).
$$

Thus $R+U=S+V$. Adding the steps around the walk gives the required equation.

Conversely, when the equation holds, put $R_0$ and each $Z_i$ on separate new
coordinate axes at unit distance from the origin, with all the old points zero
in those coordinates. Follow the steps. The sum is zero. Put each H at its
prescribed midpoint.

Check the names. Every R has coordinate one along the new axis of $R_0$, every H
has one half, and the old points and the $Z_i$ have zero. Among the R's, the
indices of Z coordinates equal to $-1$ run through the empty set, the increasing
initial segments up to the full set, then the decreasing nonempty final
segments. They are distinct.

For the midpoint of first-half step $i$, the Z coordinates equal to $-1/2$ have
indices $1,\ldots,i-1$. For second-half step $j$ they have indices
$j+1,\ldots,m$. All other Z coordinates are zero. Only the two empty lists
agree. The corresponding midpoints are $(R_0+A_1)/2$ and $(R_0+B_m)/2$, distinct
by cancellation and injectivity of the old drawing. Thus every required fresh
individual really is fresh. $\square$

A vector variable $x$ can now stand for $A+B-2C$ with three private labels. It
can take _any_ value, including zero. Given $x$, take a fresh position C, put
$A=C+r$ and $B=C+x-r$ with $r$ along another new axis. Separate different
triples by private axes for their C's.

We can require sums, differences and equalities of these variables by Lemma 1.
Each equation has total coefficient zero when expanded in point positions. For
large integer coefficients, use intermediate vector variables for successive
doublings and additions according to the binary digits. Each addition uses a
bounded number of terms in Lemma 1. First clear any rational denominators. The
bit length of their product is at most the sum of their bit lengths. The total
description is polynomial in the original bit length.

### 8.2 Testing a right angle when a side might vanish

**Lemma 2 (orthogonality).** For two vector variables $u,v$, a bounded number of
the permitted ties imposes $\langle u,v\rangle=0$. Every solution extends to a
drawing of the helper individuals.

**Proof.** Introduce two more vector variables $r,s$. For each of the four sign
choices $\delta,\eta\in\{-1,1\}$ use a separate fresh base point B and three
more individuals P, X, Y. Impose the following equations by Lemma 1.

$$
P=B+u+\delta r,\qquad
X=B+v+\eta s,\qquad
Y=B-v-\eta s.
$$

Have P tie X and Y. Expanding squared distances gives

$$
\langle u+\delta r,v+\eta s\rangle=0.
$$

Add all four equations. The result is $4\langle u,v\rangle=0$. The helpers can't
change that conclusion.

Conversely, given orthogonal $u,v$, choose $r,s$ along two different new unit
axes perpendicular to the old space. All four ties hold. Within each group the
new axes distinguish the four points even if $u=v=0$. Give each base its own
further coordinate to separate the groups. Realize the private triples and then
the walks of Lemma 1 in further directions. $\square$

### 8.3 Reading an entry of a matrix

Make O the midpoint of two distinct individuals $E_+,E_-$. Put $e=E_+-O$. Choose
the unit of our drawing so that $\|e\|=1$.

Take vector variables $x_1,\ldots,x_k$ and require each perpendicular to $e$.
Their inner products form a positive semidefinite matrix $S$. For each entry
$S_{ij}$ that we need, introduce an individual $T_{ij}$ and write
$t_{ij}=T_{ij}-O$. Impose two more orthogonalities.

$$
\langle t_{ij},x_j\rangle=0,\qquad
\langle x_i+t_{ij},x_j-e\rangle=0.
$$

Expand the second equation. Two terms vanish. What remains is

$$
\langle t_{ij},e\rangle=\langle x_i,x_j\rangle=S_{ij}.
$$

We've put all the entries we need on the **same scale**. The ordinary question
asking $T_{ij}$ about $E_+$ and $E_-$ reads the sign of the entry. The squared
distance to $E_-$ minus that to $E_+$ is $4S_{ij}$.

For example, to impose $3S_{12}-2S_{33}=5$, use Lemma 2 on the vectors

$$
3t_{12}-2t_{33}-5e,\qquad e.
$$

The same instruction handles any rational linear equation after clearing
denominators. The lemmas apply to expressions too. Give an expression a private
vector variable and impose equality by Lemma 1.

Could some matrix entries be equal, making two of our individuals coincide?
Given **any** feasible $S$, realize it as a Gram matrix in a space perpendicular
to $e$. Put O at zero. For each entry take $t_{ij}=S_{ij}e+f_{ij}$ with $f_{ij}$
on a separate fresh unit axis. These points are distinct from one another and
from all three frame points. The private components do not affect the required
inner products. The two lemmas supply the rest of the drawing.

**Theorem 6 (exact feasibility).** Consistency of finite records and exact
semidefinite feasibility reduce to each other in polynomial bit time. For the
direction from matrices to records, ties about individuals and the two decisions
for a midpoint suffice.

**Proof.** Section 7.2 gives one direction. In the other, any completion yields
the required matrix by the calculation above. Any feasible matrix gives an
injective drawing, hence a completion by T1. There is one vector variable per
matrix index and one readout point per entry used. The remaining work is
polynomial by the two lemmas. Only the list of labels and decisions has to be
produced. The reduction never needs to compute the vectors of a solution.
$\square$

### 8.4 Suppose you already know my book is consistent

Maybe checking the book was the expensive part. I'll even give you a way to
complete it. How hard can it be to tell whether a particular answer is forced?

**Theorem 7 (one unasked question).** Given an instance of exact semidefinite
feasibility, we can construct in polynomial time a consistent record of ties and
one question about three individuals. A designated strict answer is forced
exactly when the instance is infeasible. Otherwise both that answer and a tie
are possible.

**Proof.** Write the original equations as $A(S)=b$ with $A$ linear. Apply
Theorem 6 to the following enlarged system, using a positive semidefinite matrix
with diagonal blocks $S,h,z$ and zeros between blocks. Here $h,z$ are single
entries.

$$
A(S)=hb,\qquad h+z=1.
$$

We always have $S=0,h=0,z=1$. Ask the individual reading $z$ whether it favors
$E_+$ over $E_-$. It does in this completion.

A tie means $z=0$, hence $h=1$, so $S$ solves the original problem. Conversely
any original solution lets us take $h=1,z=0$. Since $z$ is a diagonal entry it
can never be negative. This accounts for all three answers. $\square$

For example, ask for a two-by-two matrix with ones on the diagonal and a two off
the diagonal. The enlarged system asks for diagonal entries $h,h$ and
off-diagonal entry $2h$. Its determinant is $-3h^2$. Only $h=0$ works, so $z=1$
is forced. Replace the two in the original request by a one. The same initial
completion still works, but now $h=1$ works too. The new completion ties the
endpoints.

In fact, if the original instance is infeasible then $h$ must vanish. Otherwise
$S/h$ would solve it. In that case the individual reading $h$ is forced to tie.
The difficulty persists for either kind of conclusion.

### 8.5 What does that tell us about short proofs?

Work in the binary Turing model. Membership in NP means that exactly the yes
instances have polynomial-length certificates accepted by a deterministic
polynomial-time check. Membership in coNP says the same for no instances. Here P
denotes polynomial-time decision.

We need one external result.
[Ramana's exact duality theorem](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/1995/95-02.html)
turns infeasibility of a rational semidefinite system into feasibility of
another of polynomial size by a polynomial-time construction. This works even
without a positive definite solution. The usual formulation asks whether an
affine matrix expression can be positive semidefinite. It converts to our form
by equating the entries of a new matrix to the expression and writing each free
scalar as the difference of two nonnegative diagonal entries. Conversely, encode
a scalar equality by requiring both signs weakly in scalar blocks.

**Corollary 1 (the two costs).** For unrestricted finite records of Similarity
decisions the answers to the two questions in Section 7 are as follows.

1. Some sound and complete system has polynomial-length, polynomial-time
   checkable proofs of forced answers if and only if exact semidefinite
   feasibility belongs to NP, equivalently to both NP and coNP.
2. Some such system has polynomial-time proof search if and only if exact
   semidefinite feasibility belongs to P.

Both equivalences still hold if the input record is promised consistent.

**Proof.** A short proof system applied to Theorem 7 certifies infeasibility.
Apply Ramana's construction first to certify feasibility too. In the other
direction, certify the claimed branch feasible and the other two infeasible
using Section 7.2 and the two kinds of certificate. This includes the
consistency check.

A polynomial-time search that returns a valid proof on every forced instance
decides infeasibility using Theorem 7. Run it up to its polynomial bound and
check the output. Soundness precludes success on the other instances. Conversely
a polynomial-time feasibility algorithm decides all three branches. The checker
can run the same algorithm, so even an empty certificate suffices. $\square$

This locates the difficulty. It doesn't settle either complexity question. In
particular, the guarantee is about exact answers in the bit model. Efficient
approximation under additional hypotheses would leave open whether a tie is
possible. For context, determining whether an arithmetic circuit over the
integers has positive output reduces to exact semidefinite feasibility by the
work of [Tarasov and Vyalyi](https://arxiv.org/abs/cs/0512035).

## 9. How large can our own certificates get?

We can answer the first question negatively for one particular choice of
evidence, without settling the complexity of any general problem. Require the
full three-branch certificate of Section 6, including the witness in Section 6.2
for the possible branch.

**Theorem 8 (the cost of giving coordinates).** There are consistent records of
$O(k)$ elementary ties on $O(k)$ individuals and a forced individual answer for
which every such certificate has at least $2^{\Omega(k)}$ bits. The records and
requests take $O(k\log(k+1))$ bits to write.

**Proof.** Use the repeated squaring phenomenon in Khachiyan's example,
discussed by [Pataki and Touzov](https://arxiv.org/abs/2103.00041). Index the
matrix from zero through $k$, where $k\ge 1$. Require

$$
S_{00}=1,\qquad S_{01}=2,\qquad
S_{0,i+1}=S_{ii}\quad(1\le i<k).
$$

A solution is the outer product of the column $(1,2,4,16,256,\ldots)$ with
itself. In **every** solution, put $a_i=S_{0i}$. The two-by-two principal minors
give

$$
a_{i+1}=S_{ii}\ge S_{0i}^2=a_i^2,\qquad
a_k\ge 2^{2^{k-1}}.
$$

Apply Section 8.3 only to the entries that occur. No decisions are needed for
unspecified entries. Each equation has bounded size. This gives the claimed
counts, using binary indices. The question at $T_{0k}$ has a forced strict
answer. Its projection onto the unit direction $e$ is $a_k$ in the scale chosen
there. Thus in **any** scale we have the distance ratio

$$
\frac{OT_{0k}}{OE_+}\ge 2^{2^{k-1}}.
$$

Could the algebraic witness of Section 6.2 hide this ratio in one root of a
short polynomial? Let $L$ be its total bit length. Every univariate degree is at
most $L$ because we used dense lists. Every coefficient has absolute value at
most $2^L$ and every nonzero one has absolute value at least $2^{-L}$. Hence
every root of $p$ has absolute value at most $1+2^{2L}$. Beyond this bound the
leading term dominates the sum of the others by the geometric series formula.

Evaluating any supplied $h_j$ at such a root gives absolute value at most
$(L+1)2^L(1+2^{2L})^L$. This bounds every coordinate and hence bounds $OT_{0k}$
by $2^{O(L^2)}$, since the coordinate lists are explicit. Shrinking the whole
drawing can't help. Among the separation equations in Section 6.1 is

$$
OE_+^2 w^2=1.
$$

The same evaluation bound applies to $|w|=1/OE_+$. Therefore the ratio is at
most $2^{O(L^2)}$. Comparing the two bounds gives $L\ge 2^{\Omega(k)}$.
$\square$

What did we actually need to know to answer the question? That the last entry
was positive. Starting from $a_1=2$, each squaring bound takes positivity to
positivity. We can follow that argument for $k-1$ steps without writing a single
enormous integer. Even existence has a short description by the recurrence for
the outer product.

The example separates the cost of the prescribed witness from the cost of the
reasoning. It gives no lower bound against a checker that understands the
recurrence, or against a proof that takes consistency as a premise.

## 10. What if we could write "if" in the book?

Return to the bound on the number of premises in Section 4. In Section 2 we
could temporarily assume an answer and reason about that branch. What if I could
also give you a conditional as a premise?

For example, "If A favors B over C, then D ties A and C." I haven't told you
whether A favors B. I have ruled out certain combinations of answers.

Allow a new kind of entry built from assertions of particular answers using
"and", "or" and "if". Evaluate each entry in a completion by the ordinary truth
tables. In particular an implication fails exactly when its premise holds and
its conclusion fails. This is an extension of the language of records. No extra
operation has been given to the Observer.

The finite certificate result survives. List every distinct question in the book
and request. Branch on its three possible answers. For each complete assignment
of signs, evaluate the entries. Discard assignments that fail an entry. For
every remaining assignment certify possibility or impossibility by Section 6.
Collect the requested answers on the possible branches. The branches exhaust the
completions. A checker can require the full table in a fixed order, charging the
certificate for every row. With $m$ questions that table has $3^m$ rows.

What happens to the bound of five decisions on four individuals?

**Theorem 9 (conditional premises).** With three individuals and conditional
entries, there is no bound on the number of entries needed to force a single
Similarity answer.

**Proof.** Pick any $k\ge 2$. Start with $T_0=A$ and form $T_i=(T_{i-1},C)$ for
$1\le i\le k$. Each Collection takes us halfway from the previous mark toward C.
Let $P_i$ say that A favors B over $T_i$. The questions are permissible because
we can choose A, B and C as representatives. In a drawing,

$$
P_i\quad\Longleftrightarrow\quad AB < (1-2^{-i})AC.
$$

Give me $P_k$ and all $k-1$ entries of the form "if $P_i$ then $P_{i-1}$" for
$i=k,k-1,\ldots,2$. Following them forces $P_1$. The book is consistent. Put A
at zero, C at one and B at a quarter.

Omit the first fact and put B at two. Every implication holds and $P_1$ fails.
Instead omit the implication from $P_i$ to $P_{i-1}$. Put B at the mark of
$T_{i-1}$. Exactly the assertions $P_i$ through $P_k$ hold. Every retained entry
is true and $P_1$ fails. The converse of T1 gives a completion in each case.
Thus all $k$ entries are necessary. $\square$

Each implication cuts out one interval of possible ratios. Omit one and that
interval opens up again. In Section 4 each decision left a convex set of
matrices. A conditional can leave two separated pieces. A small change in what
we let ourselves write has changed how much we may have to read.

## 11. What about a proof that works forever?

Go back to ordinary records. Give me a point O and a point A. Extend the line
through A by the same amount again to X. Now do the same thing with O and X.
Keep O fixed. Repeat as often as you like.

Will O always favor A over the most recent point, starting with X?

I can check the book after a hundred steps. You can ask me about the hundred and
first. No one book containing the actual decisions of a run answers the question
for every run.

### 11.1 Check the instructions once

As in Section 8, write $M(U,V,W)$ for the two decisions making V the midpoint of
U and W. We can give a proof using just two finite requests.

1. On three distinct individuals O, A, X, show that $M(O,A,X)$ forces O to favor
   A over X.
2. On four distinct individuals O, A, X, Y, assume O favors A over X and
   $M(O,X,Y)$. Show that O favors A over Y.

The first follows from $OX=2OA$ and $OA>0$. In the second, $OA<OX$ and $OY=2OX$,
so $OA<OY$. Both requests have witnesses. Put O, A, X and Y at $0,1,2,4$ and
omit Y in the first request.

What if we start with other individuals present? For distinct O and X, a fresh
endpoint is possible **exactly when** no present individual Y satisfies
$M(O,X,Y)$. The space paper's extension theorem gives either an existing
endpoint or a creation. There cannot be two endpoints, since both would have to
occupy the same place in every drawing. Starting with just O and A, the
following property therefore suffices to justify a fresh creation every time.
For each individual other than O and the current endpoint, O favors that
individual over the endpoint. This holds vacuously when only O and A are
present. After a creation the first request proves it for the previous endpoint
and the second proves it for all the earlier ones.

In this argument, O, A and the named endpoints are present together. Each
creation preserves the earlier midpoint decisions. We can use those decisions in
the current system without access to a previous universe.

[The line in Lean](lean/ReasonProof/Line.lean) · `first`, `again`, `all_steps`,
`carried`, `available`, `new_iff` and `fresh`. The theorem `realized` checks the
first two creations from a system of two individuals.

### 11.2 A general rule for repeated steps

An **invariant** is a property true at the start and preserved by every
permitted step. Here is one way to check an invariant with the methods of this
paper.

Designate a fixed number of distinct individuals at a time. Describe the
property by a finite list of decisions on them. Specify each kind of step by
decisions on the old and new designated individuals together, identifying any
retained names. Cover every allowed step, including every possible outcome of a
read. If names can coincide, separate the possible identifications and check
legality in each case.

For each initial case, prove the property. For each kind of step, assume the old
property and the step description, then prove each entry of the new property.
Refute impossible premise lists separately. These are finitely many checks of
the kind in Section 6.

**Theorem 10 (reuse through a construction).** If those checks succeed, the
property holds at every stage of every construction covered by the cases.

_Proof._ What entitles me to call a situation reached? I may start in an allowed
initial situation. I may take an allowed step from a reached situation. Those
are the only grounds.

To make the last sentence precise, try any interpretation $D$ of “reached” that
meets the following equation at every situation $y$.

$$
D(y)\quad\Longleftrightarrow\quad
\text{start}(y)\ \text{or}\ \exists x\, [D(x)\ \text{and}\ \text{step}(x,y)].
$$

Accept a claim of reachability only when it follows in every such
interpretation. Adding premises on the right can only add conclusions. Thus
[Why Does Induction Work?, §7](../math/why_induction_works.md#7-must-we-assume-induction-on-the-writing)
applies. A property that includes all the starts and survives each step holds
wherever reachability follows from the rules alone. Every actual start
qualifies, and every actual application of a step preserves this qualification.

For the proposed list, the initial checks give just the first requirement. At a
step restrict the drawing to the individuals named by that step. The old
decisions still hold, so the step checks supply the new ones. $\square$

The derivation quantifies over conditions in a proof. It requires no history as
an object in the universe. A circular instruction saying that a situation is
reached if it is already reached gives us no way to reach it.

Theorem 10 establishes what is true whenever we get there. Carrying out a
prescribed number of steps also needs an availability argument, as in Section
11.1. If the stopping time depends on answers we must additionally prove
termination on every allowed branch.

[Reuse in Lean](lean/ReasonProof/Reuse.lean) · `beginAt`, `continueAt` and
`reuse`. The converse `safe_iff` allows an arbitrary property in the proof. If
the goal holds everywhere reached, reachability itself is an invariant that
implies it. How could we find a useful one to write down?

### 11.3 What must a proof remember?

A favors B over C. B favors A over C. Let A and B take turns as the subject of
the question. Will the subject always favor the other over C?

Yes. But try to prove it by keeping just one entry, “the current subject favors
the other over C.” To check preservation we have to consider **every** situation
agreeing with that entry. For example, put A, B and C at $0,2,3$. A favors B,
but B favors C. We can't prove the next entry. This drawing can never arise from
the stated start. It shows exactly what our proof forgot.

Keep both answers instead. Taking turns just interchanges the two entries. The
designation of a subject is part of the question in the proof. No individual
moves.

Here and below a **record of the current situation** means the answers we choose
to retain. We can keep a single yes or no about a strict preference, or both
weak directions to retain the full answer. Two situations agree if all the
retained answers agree. A property _uses only the record_ if it has the same
truth value in agreeing situations. For now allow any such property, including
ones for which we have no finite expression.

**Theorem 11 (sufficient information for reuse).** For a given starting
condition and goal, an invariant using only the record suffices to prove the
goal exactly when the following test succeeds. In reasoning about the steps,
allow ourselves at any time to substitute any situation with the same record.
The goal must hold everywhere we can get by steps and substitutions.

_Proof._ An invariant using the record survives both operations. Conversely,
take as the invariant the condition of being reachable by these two rules. It
holds initially, survives every step, and depends only on the record since
substitution works in either direction. By the test it implies the goal.
$\square$

Substitution tests a proof. It gives the Observer no operation for changing a
decision. In the example it defeats **every** invariant using only the current
yes or no, however ingenious its expression.

What if we want one choice of record to suffice for **every** starting condition
and **every** goal about the record that holds throughout the run? Call a record
possible from a situation if it occurs there or can occur after some number of
permitted steps.

**Theorem 12 (one record for every safety goal).** The record suffices exactly
when situations that agree now have the same possible records from then on.

_Proof._ Start at one situation $x$. Take as the goal “the current record is
possible from $x$.” This is true throughout. Any invariant proving it using only
the record must also hold at any $y$ agreeing with $x$, hence everywhere
reachable from $y$. All records possible from $y$ are therefore possible from
$x$. Interchange $x$ and $y$.

Conversely, fix any allowed starts. Use the invariant “this record occurs at
some situation reachable from the starts.” Suppose it holds at $y$, witnessed by
a reached situation $x$. After a step from $y$, the resulting record must be
possible from $x$ too. So the invariant survives. Any goal about the record that
holds at every reached situation follows from it. $\square$

This needn't tell us what happens **next**. Ask whether A favors B over C,
whether B favors A over C and finally whether A favors C over B. With the
original premises the replies are _yes, yes, no_. Either yes allows exactly the
same replies from then on, counting the current reply. The reply immediately
following the first yes differs from the one following the second.

For the related problem of preserving reachability when grouping situations, see
[Ranzato and Tapparo](https://www.math.unipd.it/~ranzato/papers/ic08.pdf).
[The criteria in Lean](lean/ReasonProof/Records.lean) · `proof_iff`,
`enough_iff` and `future_iff`.
[The alternating subjects](lean/ReasonProof/Switch.lean) · `safe`,
`single_record_fails` and `both_sufficient`.
[The three replies](lean/ReasonProof/Timing.lean) · `example_exists`.

### 11.4 Can we find the invariant?

Return to the format of Section 11.2. Give me a finite list of proposed
assertions. I may retain any selection of them and require every retained
assertion to hold. We need a complete local check for each proposed assertion,
as follows.

1. Does it hold at every start?
2. If all the currently retained assertions hold before a permitted step, must
   this assertion hold afterwards?

Start by retaining the whole list. Remove any assertion that fails a check.
Repeat until all the remaining assertions pass. This is the elimination method
used by
[Flanagan and Leino's Houdini](https://cormacflanagan.com/papers/fme01.pdf). The
use of an exact local check matters here. To discard a claim we need a possible
failure. Failure to find a proof within a time limit won't do.

**Theorem 13 (largest preserved selection).** This procedure terminates with the
same selection in every order. It contains every selection that passes all its
own checks. Consequently, some conjunction from the list proves the goal by
reuse if and only if the final conjunction implies the goal. If the goal itself
is listed, this happens exactly when it survives.

_Proof._ Suppose a successful selection is still contained in our list. An
initial failure rules out membership in that selection. For a step failure, the
old situation satisfies the entire current list. It therefore satisfies the
successful selection. The failed assertion cannot be one of its members either.
Thus every deletion keeps every successful selection intact.

Every deletion strictly reduces a finite list. When we stop, what remains is
itself successful. This proves maximality and independence of order. If a
successful selection implies a listed goal, we can include that goal in the
selection. It already holds initially and follows after every step from the
reestablished selection. So it survives too. $\square$

In the alternating example, keeping only the current answer fails and keeping
both works. Here is why we may need more than one pass in general. Suppose the
only initial row is _yes, yes_ and the allowed pairs of rows are

| Before   | After   |
| -------- | ------- |
| yes, yes | yes, no |
| yes, no  | no, no  |

The first pass discards the second assertion. Now the second row of the table
applies and removes the first assertion. This table tests the procedure itself.

The [executable search](lean/ReasonProof/Solver.lean) removes all failures of
one pass simultaneously. With $m$ supplied entries it needs at most $m$ passes.
Its input specifies possible initial rows and pairs of rows across one step. To
apply `decides` we must prove both that every listed case is possible and that
the table covers every permitted case. These are separate obligations even if
there are only two columns. [The example](lean/ReasonProof/Trials.lean)
discharges both for the alternating subjects, using the space laws.

[Selection](lean/ReasonProof/Selection.lean) · `descend` derives induction by
deletion from the formation of the list. [Search](lean/ReasonProof/Search.lean)
· `order_independent` and `finds_best`.
[Finite cases](lean/ReasonProof/Tables.lean) · `table_result`. The algorithm is
finite once the checks are supplied. Theorems 11 and 12 allow arbitrary
conditions in a proof and make no promise to compute them.

### 11.5 Where does the table come from?

In the alternating example, _yes, no_ is a possible row. Can it be followed by
_yes, no_? If we test the two rows separately, each passes. In one step the
first answer after the step is the second answer before it. So the pair of rows
is impossible.

We can obtain the whole table directly from the finite cases in Section 11.2.
Take each proposed assertion to be a particular answer to a permissible
question. In each initial case write the questions on the designated names. In
each step case write them twice, once with the old designations and once with
the new ones. Keep the shared names. For each case do the following.

1. Assign one of the three answers to each occurrence of a question.
2. Append **all** those answers to the facts of the case. Test this one book for
   consistency by Section 4.2.
3. If it passes, write yes wherever the assigned answer is the proposed one and
   no elsewhere. Keep the resulting row, or pair of rows for a step. Repeat for
   every assignment.

**Corollary to Theorem 13.** The resulting table is exact for the written cases.
The search therefore finds the largest selection of proposed decisions preserved
by those cases.

_Proof._ A passing book has a completion by the matrix criterion. That
completion gives every yes and every no in the resulting row or pair of rows.
Conversely, take any completion of the facts of a case. Its actual answers give
one of the assignments, and the same completion witnesses that the augmented
book passes. So every possible row or pair occurs. Apply Theorem 13. $\square$

If our cases cover every start and step of a construction, every retained
assertion holds throughout that construction by Theorem 10. We may have allowed
extra possibilities in the cases. A discarded assertion can then fail in a case
we will never reach. This is why the conclusion about the **largest** selection
refers to the written cases.

[From decisions to rows](lean/ReasonProof/LocalCases.lean) · `mem_rows`,
`edge_iff`, `exact_table`, `selection` and `transfer`.
[The alternating subjects](lean/ReasonProof/Alternation.lean) · `exact_cases`
and `results` check that this reduction gives the same verdicts as the two
directly listed tables. Lean proves the reduction to finite matrix tests. The
executable part begins with the table. It does not solve the matrix problems of
Section 6.

## 12. Could we use this in place of Lean?

In Lean, a proof of a proposition is a term of the corresponding type.
[The kernel](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/)
checks terms in a version of the Calculus of Constructions. When two types have
to agree,
[definitional equality](https://lean-lang.org/doc/reference/latest/The-Type-System/)
allows the checker to compute. This can save the author of a proof from writing
down intermediate steps. It also means the amount of computation isn't apparent
from the number of steps the author wrote down.

Here we chose the evidence a checker may request for a particular kind of fact.
In Figure 1 we can predict the cost of replay from the length of a path. In
Section 6 we pay for explicit polynomials. Neither result tells us how long Lean
would take to check the same argument.

There are precedents for both choices.
[Metamath Zero](https://arxiv.org/abs/1910.10703) studies a proof language and
binary representation designed for efficient verification. Lean's
[bit-vector tactics](https://lean-lang.org/doc/api/Lean/Elab/Tactic/BVDecide.html)
can have a solver find a refutation and a separate checker verify it. We could
implement the methods of this paper inside Lean.

In fact the [accompanying Lean file](lean/Proof.lean) implements path replay. It
proves that whenever the checker accepts, every system satisfying the cited book
gives the reported answer to the permissible question. It also proves the
midpoint conclusion of Section 5.2 for any permissible subject.
[A second Lean file](lean/Reduction.lean) checks the midpoint step, the four
orthogonality tests, the matrix entry calculation, the scalar alternative in
Theorem 7 and the repeated squaring induction. The full reductions, including
the existence of distinct helper points and the size bounds, have written
proofs.

### 12.1 What would be a fair test?

Take the chain of $k$ decisions in Section 3.1. Give one prover the decisions as
hypotheses in Lean and another as numbered entries. Require both to establish
the same conditional claim about all completions. Check consistency separately
in both cases.

Compare a direct Lean proof, the verified replay procedure applied to the
indices in Lean, and independent execution of the procedure. Record the time to
find the path, the bytes supplied as evidence, the time and peak memory to check
it, and the cost of loading the common theorems. Repeat with many requests on
one book. State which software must be trusted in each measurement. Repeat with
midpoint constructions, where the length of a path ceases to describe the whole
proof.

One interesting outcome would be that the fastest method is to prove a checker
correct in Lean once and reuse it. Another would be that writing down the
evidence costs more than letting the kernel compute. We have no timings
establishing either outcome.

### 12.2 Which question haven't we answered?

[Computation on a Line](../computation/formalized.md#10-a-single-book) shows
that a finite book of instructions can carry out universal computation. In
particular we can ask a computer built from the space constructions to run a
proof checker. How do we know that what the checker accepts is true?

For our path checker we used the representation theorem to read the answers as
comparisons of distances. The certificates of Section 6 also use results about
ordered fields. Theorem 10 deals with another part of the question. It justifies
passing from the checks of individual steps to the general claim about every
reached situation.

What about variables and substitution? We now have answers for particular
languages.
[What Can an Arithmetic Proof Do?, §2](../math/arithmetic_proofs.md#2-what-is-a-variable)
gives scope rules, checks that substitution preserves meaning and transforms the
proof itself under substitution.
[Quantifying over Written Questions](../math/quantifying_over_written_questions.md)
considers proofs in which whole written questions can vary. Can we also justify
defining a function by instructions, including the claim that the instructions
always give a unique result?

### 12.3 What result does a finished path have?

The path in Figure 1 succeeds. Now replace its second instruction by a reference
to a nonexistent entry. There is still a finished path to check. Its result is
**rejection**. This matters when we claim the checker gives a result on every
finished input.

Consider a stop sign and an instruction $i$ followed by a remainder $p$, written
$[i,p]$. A stop differs from a prefixed instruction and the prefix and remainder
can be recovered uniquely. Give the stop a value $z$ and each instruction a
total operation $f_i$ on results. Use just these two rules for a result.

- The stop has result $z$.
- If $p$ has result $y$, then $[i,p]$ has result $f_i(y)$.

**Theorem 14 (evaluation).** A writing is finished exactly when it has a result,
and in that case the result is unique. Any function satisfying the two equations
agrees with the result on every finished writing.

_Proof._ Interpret both “finished” and “has result” by what follows from their
formation clauses alone, as in Section 11.2. Existence holds at the stop and is
preserved by prefixing. Conversely every result belongs to a finished writing,
by the two result rules.

For uniqueness, prove of each justified result that every other result of the
same writing equals it. At the stop only the first rule applies. At a prefix
both results must use the second rule with the same $i$ and $p$. Uniqueness at
$p$ gives equal arguments to $f_i$. Finally, agreement with a particular
function is preserved by both rules precisely by the given equations. $\square$

For the path checker, fix a book and an intended destination. The useful result
of a remaining path tells us what it would return **from each starting pair**.
This lets the preceding instruction supply a new starting pair.

- At the stop, accept a tie if already at the destination and reject otherwise.
- At an instruction, look up the cited arrow. Reject a missing arrow or a
  mismatch at its start. Consult the remainder from the other end of the arrow.
  Preserve rejection. On success, report strict preference exactly when the
  arrow or the remainder was strict.

The [program](lean/Proof.lean) satisfies these equations. For soundness take as
the preserved assertion that every successful reply gives the stated comparison
of lengths. At the stop the two unordered pairs coincide. At an instruction use
the cited comparison followed by the comparison for the remainder. A chain of
equalities gives equality, and a strict step gives a strict inequality. Thus in
every completion satisfying the book, an accepted answer to a permissible
request holds. Consistency remains a separate check.

[Evaluation in Lean](lean/ReasonProof/Check.lean) · `total`, `unique`, `agrees`
and `result_iff`.
[Application to path replay](lean/ReasonProof/ReplayCheck.lean) ·
`unique_result`, `runs`, `answer` and `examples`. This argument uses neither the
previous soundness theorem nor induction on a Lean list of instructions. The
separate comparison `as_list` uses list induction. The actual program still
recurses over a finite list.

We have justified this checker, and we have used results of the space and
mathematics papers to do it. Justifying every rule of a general proof assistant,
including all the mathematics used by the algebraic certificates, remains a
different question. In particular, Theorem 14 takes the individual operations as
given and proves a statement about their composition.

A final question takes us back to the book itself. Theorem 5 allows infinitely
many questions to go **unasked**. What if we give infinitely many answers as
premises of the proof?

## 13. Can every finite selection leave all three answers open?

Give me a book on three individuals. In Section 4 we proved that if any answer
follows from a finite book, at most **two** entries suffice to force it. Let me
tell you a rule for supplying entries, one at a time. Every time you ask for
another one I can give it to you. If you know the rule, can you prove something
that **no finite selection** of the entries will tell you?

### 13.1 Two trials

Use just three distinct individuals already present, A, B and X. Start at A and
pair with B. Pair the result with B. Keep doing this. In the other trial use X
in place of B. In the proof write

$$
T_0=U_0=A,\qquad T_{k+1}=(T_k,B),\qquad U_{k+1}=(U_k,X).
$$

We use the
[Stability search](../math/what_changes_at_infinity.md#11-why-every-run-ends) in
both directions. Each trial still contains A, so the next pairing is legal. At
positive depth $k$, $T_k$ contains B too. A, $T_k$ and X are distinct
participants and can supply A, B and X for Participation. The other trial has
the same justification with B and X exchanged.

Here are the two kinds of entries. Give one of each kind at **every positive**
$k$.

| Entry | Decision               |
| ----- | ---------------------- |
| $L_k$ | A favors $T_k$ over X. |
| $R_k$ | A favors $U_k$ over B. |

Each entry is a single ordinary decision. The quantifier “every” belongs to the
specification in a proof. We never ask the Observer to finish constructing an
infinite book. A completion of the family is **one** lawful system on the three
individuals satisfying every specified entry.

**Theorem 15 (a forced answer with no finite support).** The family has a
completion. It forces A to tie X with B. Every finite selection allows both
strict preferences and the tie.

_Proof._ Suppose A favors X over B. Stability gives a positive trial at which A
favors X over $T_k$. That contradicts $L_k$. If A favors B over X, apply
Stability the other way to contradict $R_k$. Only a tie remains.

Could the family simply be inconsistent? In a drawing for the proof put A, B and
X at $0,1,-1$. Both trials at depth $k$ have distance $1-2^{-k}$ from A. All
entries hold and A gives the tie. The converse of T1 supplies a lawful
completion.

Now take any finite selection and let $N$ bound all its depths. Shorten AX to

$$
r=1-2^{-N}/2
$$

by putting X at $-r$. The retained $T_k$ have distance at most $1-2^{-N}<r$, and
all $U_k$ have distance less than $r<1$. All retained entries still hold. A now
favors X. Shorten AB instead to make A favor B. $\square$

This is already the fewest individuals that Participation allows for one
question. The drawings certify possibilities. No step of either trial asks for a
distance, a dimension or a point at a prescribed coordinate.

[Formation, legality and all three completions](lean/ReasonProof/LimitBook.lean)
· `permits`, `forced`, `consistent` and `all_three`.
[Ordinary space records](lean/ReasonProof/TieExample.lean) · `full` and
`tie_forced`. [Number of individuals](lean/ReasonProof/Depth.lean) ·
`minimum_labels`.

### 13.2 Which entries can we omit?

Keep any selection of the left entries and any selection of the right ones. For
example, we might take only the left entries at even depths, and only the right
entries at powers of two. Which answers can still occur?

**Theorem 16 (all selections).** A tie is always possible. A can favor X over B
exactly when the depths retained on the left are bounded. A can favor B over X
exactly when the depths retained on the right are bounded.

| Left depths | Right depths | Possible answers |
| ----------- | ------------ | ---------------- |
| Bounded     | Bounded      | All three        |
| Unbounded   | Bounded      | B or a tie       |
| Bounded     | Unbounded    | X or a tie       |
| Unbounded   | Unbounded    | Tie only         |

_Proof._ In every drawing representing a completion,

$$
AT_k=(1-2^{-k})AB,\qquad AU_k=(1-2^{-k})AX.
$$

These equalities follow by taking the midpoint at each pairing. Suppose A favors
X. Once $AX<AT_i$ at the Stability witness $i$, the same strict inequality holds
at every $k\ge i$. Thus every retained left depth must be less than $i$.
Conversely, if $N$ bounds the left depths, the drawing with $AX=r$ in Theorem 15
preserves even **all** the right entries. The reverse argument handles B. The
original drawing still gives a tie. $\square$

The empty selection is bounded. The even depths and the powers of two are both
unbounded. We therefore get the same tie in that example as if we had kept every
entry.

[The spectrum of answers](lean/ReasonProof/Depth.lean) · `tie_available`,
`first_possible`, `second_possible` and `forces_tie_iff`.

### 13.3 Can regrouping reduce the depth?

Count depth from zero at an individual and add one to the larger depth at a
pairing. The same Collection may have many spellings. How do we know that the
displayed depths matter?

At depth $h$ every positive share is at least $2^{-h}$. This holds at an
individual. At a pairing any positive contribution comes through at least one of
the two branches and is at least half that branch's lower bound. Both $T_k$ and
$U_k$ give A share exactly $2^{-k}$. Every spelling of either therefore has
depth at least $k$, and the displayed spelling attains it. Theorem 16 concerns
an intrinsic minimum for each of these participants.

[Depth under regrouping](lean/ReasonProof/Spelling.lean) · `minimum_share`,
`attained` and `regrouping`. This applies the induction rule for finished
writings. It bounds nesting, leaving open how a construction might share work
between several requests.

## 14. Which proofs use only finitely many entries?

Perhaps we need a cleverer way to combine our original finite proofs. Let each
line cite any number of earlier conclusions, provided that the number is finite.
Allow as many rules as we like. Could a clever combination settle the question
in Section 13?

### 14.1 What follows from a rule?

Write $F(P)$ for the claims justified in one application when claims in $P$ are
available as premises. Assume that making more premises available keeps every
existing justification. For a book $B$, accept as derived just what follows from
the two clauses “given in $B$” and “justified by $F$.”

Here is the precise reading used in Section 11.2. Put $G(P)=B\cup F(P)$.
Consider every interpretation $D$ satisfying $D=G(D)$. A claim is derived if it
belongs to all of them. These are conditions on claims in a proof. Nothing
requires the Observer to construct a Collection of all possible interpretations.

Why can we prove something of all derived claims just by checking the two
clauses? Suppose a condition $P$ survives them, so $G(P)\subseteq P$. Take $S$
to include everything in any $U$ with

$$
U\subseteq P,\qquad U\subseteq G(U).
$$

Then $S\subseteq G(S)$, since every such $U$ is contained in $S$. Also
$G(S)\subseteq G(P)\subseteq P$ and $G(S)\subseteq G(G(S))$. Thus $G(S)$ itself
qualifies as one of the proposals $U$. Consequently $S=G(S)$. Every derived
claim belongs to this interpretation and hence to $P$. Taking $P$ to admit
everything also proves that interpretations exist. This is the
[formation argument](../math/why_induction_works.md#72-what-does-this-imply-for-induction)
again.

Two uses are worth spelling out. First, if every rule preserves truth in each
completion, every derivation from true premises preserves truth. Conversely, for
soundness from **arbitrary** premise books, take as premises all claims true in
one completion. Every single application must preserve that truth. Second, to
justify using derived lines as premises, take $P$ to be the claims already
derivable from the original book. This gives the reuse of conclusions from
Section 2.3.

[Rules in Lean](lean/ReasonProof/Finitary.lean) · `least`, `cut` and
`sound_iff`.

### 14.2 Can a different collection of rules help?

Say that a rule uses **finitely many premises** if, whenever it justifies a
claim from $P$, it justifies the claim from some finite selection from $P$.
There need be no common bound on the number selected.

**Theorem 17 (finite support).** If the rules have this property, a claim is
derivable from a book exactly when it is derivable from some finite selection of
the original entries.

_Proof._ Take as the preserved condition “derivable from a finite selection of
the book.” Each given line qualifies by itself. For a rule application, take the
finitely many premises that suffice. Each comes from a finite selection of the
book. Start with an empty list, and for each needed premise append a selection
that justifies it. All the premises are derivable from the combined list, so we
can apply the rule there too. Section 14.1 now gives the forward implication.
The converse follows by making all the original entries available. $\square$

[Combining the finite selections](lean/ReasonProof/Finitary.lean) · `merge`,
`bundle` and `finite_iff`.
[Application to the tie](lean/ReasonProof/LimitBook.lean) · `no_finite_support`
and `no_derivation`.

So every sound system of this kind misses the tie **when its premises are the
individual entries**. The same obstruction applies directly to any sound test
whose acceptance can always be secured by retaining just finitely many of the
entries it was given.

Yet the proof of the tie in Section 13.1 fits in a paragraph. It uses the
premise that $L_k$ holds for **every** positive $k$, and the corresponding
premise for $R_k$. A finite sentence stating such a requirement already says
more than any finite selection of its instances. What if the only premises we
give are the instances themselves?

## 15. What inference suffices for an infinite family?

Fix finitely many individual labels, as in Section 2. Give any family of finite
records on those labels. The family may be infinite. The question is whether
**one** completion satisfies every record in the family. To test a particular
answer, include that answer as one more record.

All the reasoning in this section takes place in a proof. In particular we will
quantify over every possible finite bound on a search. No construction can do
that.

### 15.1 What does Stability guarantee?

Take an ordered permissible question $q=\sigma(P;X,Y)$. If P strictly favors X,
start at P and pair repeatedly with Y.

$$
V_0=P,\qquad V_{k+1}=(V_k,Y).
$$

Stability guarantees some positive $k$ for which the question about P, X and
$V_k$ is permissible and P strictly favors X over $V_k$. Write $B(q,n)$ for the
following conditional requirement.

> If P favors X over Y, such a trial succeeds by $n$.

If P ties the alternatives or favors Y, even zero is an adequate bound. Each
particular completion meets $B(q,n)$ for some $n$. There need be no single $n$
that works in every completion.

We must distinguish forming the participant from asking about it. Since P and Y
are distinct, the difference between their share lists remains nonzero after any
finite number of halvings. Thus $V_k$ always differs from Y and the next pairing
is legal. The proposed question might still fail Participation or have two equal
participants. We omit that trial as a possible witness.
[Legal pairings](lean/ReasonProof/FiniteLeaves.lean) · `trial_legal` and
`trials`.

### 15.2 Two ways to close a case

A case carries a finite list of bounds already proposed. Start with no bounds.
Keep the original family fixed throughout.

1. **Finite conflict.** Close a case if some finite selection of the records is
   inconsistent with the bounds of this case.
2. **Stability split.** Choose one ordered permissible question $q$. Close the
   case if, for **each** natural number $n$, the case with $B(q,n)$ appended can
   be closed.

As in Section 14.1 only closures following from the two clauses count. Calling a
case closed on the ground that it will be closed later cannot supply a proof.
The second clause has the form of an
[infinitary inference](https://plato.stanford.edu/entries/proof-theory/index.html),
with a premise for each natural number. The particular choice of premises comes
from Stability.

Is there an infinite test hidden in the first clause? For $B(q,n)$ list two
possible replies to $q$, a tie and a preference for Y. Also list one possible
decision for each permissible positive trial through $n$, a strict preference
for X over $V_k$. The bound holds precisely when at least one of the listed
decisions holds.

Choose one such decision for each proposed bound. Append the choices to the
selected finite records. There is a conflict exactly when **every** resulting
ordinary book is inconsistent. Each of these is a finite record test from
Section 4.2. The list of books is finite once the selection and the bounds are
specified. Finding a suitable selection in an arbitrary family is a different
matter.

[Reduction to finite books](lean/ReasonProof/FiniteLeaves.lean) ·
`alternatives_iff`, `choices_iff` and `leaf_iff`. The last theorem applies the
[space paper's matrix criterion](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean),
`certificate`. This reduction characterizes the finite feasibility questions.
The algebraic certificates for answering them are described in Section 6.

### 15.3 Is anything missing?

**Theorem 18 (completeness of the Stability split).** A family of records on a
fixed finite list of individuals has no completion if and only if its initial
case closes by the two clauses of Section 15.2. When the family is finite, every
closed case already has a finite conflict.

_Proof of soundness._ Prove of each closed case that no completion meets all the
requirements and the bounds carried by the case. This holds at a finite
conflict. At a split, any proposed completion meets the new bound for some $n$.
The corresponding premise excludes it. Both clauses preserve the assertion, so
Section 14.1 gives it for every closed case. If the family is finite, we may now
take the entire family as the finite selection. $\square$

_Proof of completeness._ Suppose the initial case has no refutation. Call such a
case open. Every finite selection of records has a completion meeting the bounds
of the open case. Also, for **any** question we can choose a bound that leaves
the case open. Otherwise a Stability split would close it.

The questions can be enumerated. There are only finitely many labels and each
description is a finite writing. Include both orders of every permissible
question. At each question choose a bound leaving the case open. For each
question $q$ keep one occurrence and let $b(q)$ be the bound chosen there.

Take any finite selection of original records and any finite list of questions.
Go far enough along the enumeration to include the chosen occurrences of the
listed questions. The case there is open. Thus a single completion meets the
selected records and the listed bounds $B(q,b(q))$.

This is exactly the hypothesis of
[When Is Search Bounded?, Theorem 2](../math/when_is_search_bounded.md#4-infinitely-many-requirements).
That theorem requires finite evidence of the failure of each requirement. For a
finite record, one disagreement suffices. The theorem gives a single lawful
completion of the whole family. $\square$

The order of the quantifiers matters. We assigned the bounds **before** we were
given either finite list. Choosing a new assignment for each list would leave
the difficulty in Section 13 untouched.

The completeness argument uses classical reasoning and choice in the proof,
including the result about joint satisfaction from _When Is Search Bounded?_.
Even the question whether the current case is open can involve all the premises.
We have no instruction for the Observer to decide it.

[Soundness and completeness](lean/ReasonProof/StabilityRule.lean) · `sound`,
`fit`, `complete` and `exact_refutation`.
[Specialization to records](lean/ReasonProof/Answers.lean) · `impossible`,
`rejects_iff` and `forces_iff`.
[Finite families](lean/ReasonProof/Branches.lean) · `finite_index`.

### 15.4 Do the questions have to be chosen cleverly?

No. Fix any order covering all the ordered permissible questions. Follow that
order, proposing a natural number at each question. Regard a sequence of
proposals as a branch. Repetitions are allowed.

**Theorem 19 (a fixed order).** An initial case closes exactly when **every**
branch has a finite prefix at which there is a finite conflict.

_Proof._ Fix a branch. Prove the following assertion of a closed case. If a
prefix contains its bounds, then some finite prefix has a conflict. This is
immediate for a finite conflict. At a split on $q$, take an occurrence of $q$ in
the order and use the premise for the number proposed there. A prefix long
enough to include both the previous bounds and that occurrence contains the
bounds of this premise. Its assertion gives a finite conflict. Section 14.1
proves the assertion at the initial case, whose bounds are empty.

Conversely, if the initial case is open, choose at every question a bound
leaving the case open. This gives a branch with no finite conflict. $\square$

For a forced answer, we must still establish that the original family has a
completion. Then apply the test to each contrary answer. Write $C(a,m,S)$ when
the first $m$ bounds on branch $a$ conflict with the finite selection $S$ of
records, including the proposed contrary answer. For each of the other two
replies we need

$$
\forall a\ \exists m\ \exists S\quad C(a,m,S).
$$

The selected records may depend on the branch. A finite certificate checker in
the sense of Section 2.2 cannot simply run through this quantifier.

[The fixed order in Lean](lean/ReasonProof/Branches.lean) · `branch_iff` and
`criterion`. The latter states the whole equivalence, including consistency, the
contrary answers and the matrix conditions on every finite book at the chosen
prefix.

## 16. How much of the book does one branch need?

Return to A, B and X. Try the contrary reply “A favors X over B.” Split on this
very question. The branch with bound zero closes at once, since a successful
trial must have positive depth. How many of the original decisions do we need in
each remaining branch?

**Theorem 20 (one entry, exact depth).** For $n>0$, a selection of the entries
of Section 13 contradicts the proposed preference for X and bound $n$ exactly
when it includes some $L_k$ with $k\ge n$. For the opposite strict preference,
splitting on the reversed question, the condition is some $R_k$ with $k\ge n$.

_Proof._ A success at $i\le n$ gives $AX<AT_i$. For every $k\ge n$,
$AT_i\le AT_k$. So $L_k$ alone suffices.

For necessity, put A at zero, B at one and X on the other side of A. Take
$AX=1-3/2^{n+1}$, halfway between the distances of trials $n-1$ and $n$.

A favors X and the search succeeds at $n$. Every $L_k$ with $k<n$ still holds.
**Every** $R_k$ holds, however large $k$ is. This is a completion of even the
largest selection omitting the specified entries. Interchanging B and X proves
the second assertion. $\square$

![Lengths from A on a common scale. AX is thirteen sixteenths of AB, between the second and third trials.](figures/trials.svg)

_Figure 3. A success at the third trial. With $AB=1$, the first two trials are
at $1/2$ and $3/4$. Both are closer to A than X is. At $7/8$, the third trial is
farther. The diagram compares lengths in the proof._

Thus either strict reply takes exactly one split under the two rules. A proof
without a split would give a finite conflict, contrary to Theorem 15. In each
positive branch **one** original entry suffices. Its least possible depth is
**exactly** the proposed bound. This counts the challenged reply and the bound
separately from the cited entries.

[Upper and lower bounds](lean/ReasonProof/Depth.lean) · `blocks`,
`sharp_examples`, `exact_left` and `exact_right`.
[Individual citations in space records](lean/ReasonProof/TieExample.lean) ·
`cites_left`, `cites_right`, `one_each`, `none_at_zero`, `for_forward`,
`for_backward` and `verdict`.

In Section 4 we could select the entries first and then prove the answer. Here,
tell me the bound and I will give you one entry. Ask me to choose my entries
before you name the bound and no finite number will do.
