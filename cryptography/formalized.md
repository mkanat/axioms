# Cryptography From Reason Alone — Mathematical formalization

_Written by GPT-6 under the direction of Max Kanat-Alexander._

This is the mathematical companion to
[Cryptography From Reason Alone](cryptography_from_reason_alone.md). References
to the paper are to that text. References to Space are to the
[formalization of Space From Reason Alone](../space/formalized.md). The
[Lean file](lean/ReasonCrypto.lean) checks the results listed in the
[proof index](#lean-proof-index). The complete arguments, including the
geometric constructions and error bounds, are given here.

## Part I. Setup

### 1. Participants and answers

Take a finite stage as in Space §§1–9. A point is an existing individual Entity.
A Collection $J(A,B)$ requires distinct participants. In a question
$\sigma(P;A,B)$ the participants must be pairwise distinct and admit three
distinct representatives from their respective supports. Write $A\sim_P B$ for a
tie and $A\succ_P B$ for a preference for A. Reversing the alternatives reverses
strict preference. A forbidden question gives no answer.

We use all the consistency laws of Space. By its T1 and T3 a complete system has
an injective Euclidean drawing of its individuals, unique up to similarity of
the spans. A Collection has mark $(a+b)/2$. Lowercase letters denote marks in a
proof. A tie means equality of the two distances from the subject. Conversely a
drawing supplies all the answers. Thus a drawing witnesses consistency, and a
statement proved in every representing drawing of every completion is forced.
Identity of marks of Collections cannot in general be substituted for identity
of participants.

A construction uses a finite history and preserves all old answers. It tests
existing individuals before requiring an unoccupied position. At a fresh label
it first creates the individual and then takes the specified decisions together.
Space §§33–35 justify this procedure when the decisions are jointly realizable.
An existence proof in the drawing alone does not select a point for the
Observer. We give tests below. With a partial record we argue separately at each
completion consistent with the answers obtained.

### 2. Public and private records (paper §§1–4)

Fix public setup $S$, including all public conventions, any promised
restrictions and a specification of what the outsider obtains. A history
includes the private selections, the construction and the communicated result.
Write $V(h)$ for the public record of history $h$. Two histories are compatible
with the same observation if they have the same public record. Include replies
to any requests in that record. A private agreement permits the sender and
receiver to select a common key without including that selection in $V$. This is
an additional assumption about access to decisions. The single Observer's laws
impose no such restriction.

A position is communicated as a distinguished point relative to a shared frame.
Formally restrict a drawing to the public individuals, preserving their
designations, coincidences of references and the designated outputs. Identify
isomorphic restrictions preserving the public frame and all these roles. This
grants exact positions, even if the outsider uses only finitely many
comparisons. In a line or plane the full frame fixes coordinates up to the
common choice of unit. One can equivalently supply corresponding points on
congruent copies. Distances to the two ends on a line, or to three noncollinear
points in the plane, suffice to identify the position by §12 below. We assume
delivery of the points. Encoding arbitrary positions in a fixed finite alphabet
is a separate problem.

No private selection, construction label, intermediate mark, search length, or
certificate of how the output was made is transmitted. In particular there is no
test for whether the sender made a point during a private calculation. An
outsider can extend its own public copy. Any deterministic procedure on
identical public inputs with the same choices of tests receives the same answers
on the public points. Private scratch work remains private even when its result
happens to coincide with a public point.

For a reachable record $v$ and a quantity $Q$ define

$$
 \mathcal A_Q(v)=\{Q(h):h\text{ admissible},\ V(h)=v\}.
$$

An answer is forced exactly when this set is a singleton. **Full secrecy** for a
message at $v$ means that $\mathcal A_m(v)$ equals the entire set of messages
possible before observation. For a word the message is the whole word unless an
individual position is specified. This definition assigns no probabilities.
Equality of sets of possibilities imposes no equality of likelihoods. Part VI
adds a separate comparison of likelihoods.

### 3. Correctness and work

In the deterministic case let $M,K,C$ be the allowed messages, keys and public
results at fixed setup. Every pair in $M\times K$ is initially possible unless
qualified. Encryption $E_k:M\to C$ and decoding $D_k$ satisfy $D_k(E_k(m))=m$.
It suffices to define $D_k$ on the range. Public parameters are fixed in this
equation. When a key is reused, the same $k$ must explain **all** entries of the
record. When the key is fresh for each entry all tuples of keys are allowed.
Freshness in that statement does not forbid equal values.

For the query results a call requests the image or inverse image of a specified
point or tuple under the same unknown map. A procedure can condition its next
request on previous replies. We count calls separately from Similarity questions
in a local construction. An upper bound on calls does not bound local work. If
two histories with different answers to the target question give the same
replies along a path, a sound procedure cannot stop there with a definite
answer. This follows by induction on the public transcript. The next request or
decision to stop is the same in both cases.

## Part II. Statements

**T1 (paper §§2–6).** Public access to the receiver's record forces the message.
At any one public result, the number of compatible messages for a correct finite
system is at most the number of private choices. For binary words of length $n$
the least number for full secrecy is $2^n$. With a single reused keep-or-swap
choice, the equality pattern is exactly the information about a nonempty word
that remains visible.

**T2 (paper §§7–11).** Two midpoint operations implement a shift on the
finite-recipe grid. Every message is compatible with every one-point output. For
a nonempty list under one shift, the differences as directed vectors from the
first entry characterize compatibility. No nonempty finite set of ordinary
shifts hides even two distinct possible messages at every output.

**T3 (paper §§11–14).** One selected image suffices to recover a shift. Folding
loses an inverse. Three known corner images suffice for exact inversion of any
invertible affine chain on the grid generated by a triangle. An order-preserving
or order-reversing map on an extendible ruler can be inverted to any positive
tolerance by bracketing and bisection.

**T4 (paper §§15–18).** Within a fixed plane each signed swing can be
constructed by finite Similarity decisions. The alternating two-dial cipher is
invertible at every finite depth. Three suitable examples recover the anchors at
depth one or two. With off-center anchors the lifted maps at depths one through
four are nonaffine. At depth three there is a necessary identity testable with
at most three forward calls and one inverse call.

**T5 (paper §§19–20).** The three-dial cipher is invertible. Different public
starts change the first active anchor and give distinct final triples for a
fixed message. Three suitable examples recover all anchors of one block. For
each key there are such examples with distinct public starts.

**T6 (paper §§21–22).** In maximum shortest-arc distance the sharp uniform
factors for the two-dial maps and their inverses are $1,3,7,17,\ldots$. They
imply a test for relative proximity. Even within any positive bound on the
anchor radii there is a sequence taking a fixed antipodal pair arbitrarily close
together.

**T7 (paper §23).** For a finite alphabet of points, exact permutation rounds
with correction after each round recover the message at every finite depth under
a strict per-round error condition.

**T8 (paper §§25–28).** The records of Space do not fix the relative likelihoods
of private choices. Under the additional comparison rules of §19, a finite
choice whose symmetries can carry any one case to any other has its events
ordered by size. It has a unique normalized additive representation.

**T9 (paper §29).** For a choice law independent of the message, perfect secrecy
is equivalent to equal likelihood of each fixed record across all messages.
Under T8 this is an equality of counts. For the binary word mask it is
equivalent to uniform choice of the whole key word.

**T10 (paper §30).** A private pair of binary draws whose law is unchanged by
reversal and independent of the message yields a fair key on success when
unequal draws occur with positive probability. Even observing failure leaves the
message probabilities unchanged.

## Part III. Proofs for private choices and positions

### 4. Public agreement, the bound and its attainment (T1)

Give every reader the receiver's full record and decoding procedure. Every
completion gives that same decoded answer by correctness. This distribution of
records is compatible with every stage in §1. Even with a private key, if there
is just one possible key the same argument applies.

Fix an output $c$. For each $m$ compatible with $c$ choose a witnessing $k$. Two
messages with the same witness both equal $D_k(c)$. The assignment is injective.
In particular $|K|\ge |M|$ for full secrecy with finite sets. The injection
still works if the encoder has further private choices, provided the receiver
always decodes correctly from $k,c$ alone.

On two designated individuals the identity and transposition are distinct
involutions. For any input and output exactly one of the two works. No
Similarity question is needed. For a binary word take the product of these
choices over its positions. Each prescribed input and output gives exactly one
key word, and coordinatewise repetition of the operations decodes. There are
$2^n$ keys and $2^n$ messages, attaining the bound, including the empty word.

Under one reused bijection $m_i=m_j$ if and only if $c_i=c_j$. Conversely for
the binary mask choose the unique rule taking $m_1$ to $c_1$. Equality with the
first entry determines every other binary entry, so the same pattern suffices.
The two possible nonempty words are complements. One known entry selects one of
them. The converse here uses the binary alphabet and both rules.

### 5. The two midpoint operations (T2)

For distinct individuals define

$$
 M(A,H,B)\quad\Longleftrightarrow\quad
 A\sim_H B\quad\text{and}\quad H\sim_A J(A,B).
$$

The second question uses representatives $A,H,B$ in subject-first order. By
Space §33 the two ties are equivalent to $2h=a+b$. Indeed the two squared
distances from $h$ to the ends sum to $2\|h-(a+b)/2\|^2+\|a-b\|^2/2$, and the
ties make this sum exactly $\|a-b\|^2/2$. Conversely the mean gives both ties.

Given $A,B$ solve for $H$ to bisect. Given $A,H$ solve for $B$ to extend. Equal
inputs return the common individual without forming a Collection. For unequal
inputs the desired point differs from each. Scan all other individuals for the
two ties. Injectivity gives at most one success. If there is none, the required
mark is unoccupied and adjoining it preserves the old system by Space §34. At a
stock of $N$ individuals one operation takes at most $2N$ questions on old
points and at most two decisions on a new point. The bound includes unsuccessful
candidates.

Write $F(X,Y,Z)$ for extending from $Z$ through the midpoint of $X,Y$. In every
drawing

$$
 f(x,y,z)=2\frac{x+y}{2}-z=x+y-z.
$$

This identity covers all coincidences, including $z=(x+y)/2$. The two operations
take at most $4N+2$ questions on existing points altogether and at most four new
decisions. By induction any finite recipe in the two operations can be realized,
retaining every earlier mark. These statements apply in arbitrary dimension.

### 6. One point and the whole drawing (T2)

Fix a public origin $O$ and a finite public frame. Let $G$ be the set of marks
obtainable by finite recipes of §5 from the frame including $O$. It is a set in
the proof. No history contains a completed infinite grid. For any finite choice
of elements of $G$, concatenate witnessing recipes, reusing old points. Thus
they are jointly available. Subtracting $o$, the set contains zero and is closed
under addition, negation and bisection by $F$ and $M$. In particular arbitrary
choices from $G$ are admissible as messages and keys, including the origin.

Use $C=F(M,K,O)$, decode by $F(O,C,K)$, and for a proposed message take
$K=F(O,C,M)$. The three equations are equivalent to

$$
 m+k=o+c.
$$

The witness is unique and belongs to $G$. Each witness history uses the same
public frame and output. This is stronger than separately drawing unrelated
diagrams with different public restrictions. Even if a public point was present
before encryption, selecting it as a private key does not change the public
restriction. If the midpoint used in sending were published too, $2h=o+c$ shows
it adds no information under this convention.

For a nonempty list the necessary and sufficient condition is

$$
 m_i-m_1=c_i-c_1\qquad\text{for all }i.
$$

Necessity follows by subtraction. For sufficiency set $k=o+c_1-m_1$ and
substitute. Every $m_1\in G$ is allowed and then $m_i=m_1+c_i-c_1$ lies in $G$.
The same argument with any other reference entry gives full secrecy for each
individual entry. Every relative position, including every Similarity answer on
the message configuration alone, is invariant under the common translation. One
known pair determines the key.

If the allowed displacement set is a nonempty finite $S$ and two distinct
messages $a,b$ are possible, choose $s\in S$ maximizing $\langle s,a-b\rangle$.
For $a+s=b+t$ one would need $t=s+(a-b)$, increasing that value by
$\|a-b\|^2>0$. Hence $a+s$ excludes $b$. This also covers the end-of-ruler
example. On three public labels with wraparound, the three cyclic permutations
instead take each label to all three labels exactly once.

### 7. A sharp query bound and a fold (T3)

The reply at $O$ is $K$. Even the following smaller task can require that one
call. On a public grid with center $O$ and positive radius $OR$, promise that
all messages are the same point other than $O$. Is it strictly inside the disk?
The repeated public output can be explained by the midpoint of $O,R$ or by $R$
itself, using §6. They give different answers. Thus zero calls cannot guarantee
success. One call recovers the key and the test compares the recovered distance
with $OR$. Recognition handles $R$ itself.

On a line with $O$ midway between $A,B$, take $B$ as positive. The nearer end
test has the sign of the coordinate relative to $O$, since the difference of
squared distances is a positive multiple of that coordinate. Handle the ends by
identity. Extend the negative points through $O$ and keep the rest. The map is
$x\mapsto |x|$ in centered coordinates. On the symmetric ruler each positive
output has two preimages, zero has one and negative outputs have none. Composing
with any subsequent function cannot separate an already identified pair. On a
plane with axes of the square, the same fold on the first coordinate keeps the
second coordinate. On the recipe grid reflect the horizontal generating arm and
replay the recipe, or find the recipe by the search in §8. This is reflection
across the vertical axis on the discarded half.

### 8. Reconstruction and order (T3)

Let $A,B,C$ be noncollinear. An invertible affine map $T(x)=Lx+b$ takes means to
means and extensions to extensions by substitution. So does a chain of these
maps. Its three known images determine it on the plane, since the differences
from $A$ give a basis and their images under $L$ are known. Neither the matrix
nor an arbitrary real-coordinate construction is required for the following
inversion.

Start with the three pairs of corresponding vertices. At each stage append both
operations of §5 applied componentwise to all ordered pairs available at the
start of that stage. Each stage is finite and all pairs are of the form
$(p,T(p))$ by induction. A message given by a recipe of depth $d$ occurs by
stage $d$. Compare the second entries with the supplied output by identity.
Every match has the right first entry by injectivity. This is a terminating
search under the recipe promise. It need not terminate for a point outside the
promised domain.

For the line search take a strictly monotone map from the extendible ruler into
an oriented line with comparable outputs and target in the image. Two ordered
inputs distinguish increasing from decreasing. Reverse the output order in the
latter case. To compare distinct points $P,Q$ on an oriented line translate
their difference to the origin by $F(Q,O,P)$ and test its side as in §7. Handle
coincidences by identity. Equalities of arbitrary lengths can be tested as in
§9.

Double a positive initial reach on both sides of the origin by extension until
the target is bracketed or matched. The preimage has finite real coordinate in
the proof, so this terminates. Test the midpoint, keeping the half indicated by
monotonicity. After $j$ unsuccessful midpoint calls a bracket of width $b$ has
width $b/2^j$, eventually below any supplied positive width. A bracket alone
certifies no particular exact equality. Under the stronger promise of a dyadic
preimage and initial endpoints at opposite powers of two in the generating unit,
repeated bisection even finds the exact point in finite time.

## Part IV. Proofs for the dials

### 9. Constructing one swing (T4)

For four distinct ends, comparing $AB$ with $CD$ is the question

$$
 \sigma(J(A,C);J(B,C),J(A,D)).
$$

Representatives $A,B,D$ work and the distances compared are $AB/2,CD/2$ (Space
§28). For shared ends use an ordinary question. Identical unordered pairs and
zero lengths are decided by identity and Point Difference. Thus a finite
conjunction of the distance tests below expands into legal decisions, including
when the candidate is a newly introduced label.

Use the two-dimensional frame of Space T6–T7. **Plane restriction.** We consider
histories whose points, including extensions, lie in the span of this frame
relative to its origin. Such continuations exist by Space T1 and §34. This is a
restriction on the class of completions for the dial problem. Two distance
equalities alone do not force planarity in arbitrary dimension. Every uniqueness
assertion for intersections below is relative to this restriction.

Use a common unit radius and the same center for the calculations. A state is an
ordered tuple of references, which may repeat. Separate copies of the dial are
obtained by $F(P,O',O)$ and share the same directions. A point is on the rim if
its distance from the center equals the unit. Fix positive ends of perpendicular
unit arms $e_1,e_2$ and designate the direction from the first toward the second
as forward. For a rim point $y=(a,b)$ find the forward quarter mark $f$ as
follows.

1. Require a rim point equally distant from $y$ and its opposite, the latter
   obtained by extension through the center.
2. If $b\ne0$, choose the candidate whose first component has sign opposite to
   $b$. Otherwise choose the one whose second component has the sign of $a$.

The signs are decided by comparing opposite ends as in §7 with recognition at an
end. The candidates are $(-b,a)$ and $(b,-a)$, so these tests give $f=(-b,a)$
uniquely. Let $g=-f$.

![The forward quarter F is chosen by the signs of the axes. Of H and L at equal distances from Y, H favors F.](figures/quarter.svg)

_Figure 1: Selecting the forward side using only the public frame._

For an available opening $0<s<2$ require a point $h$ on the rim with
$\|h-y\|=s$. Expansion gives $h\cdot y=1-s^2/2$ strictly between $-1$ and $1$.
The perpendicular component is therefore nonzero with exactly two opposite
choices. Require $h$ to favor $f$ over $g$ for a forward swing and $g$ over $f$
for a backward swing. A candidate identical to an end has its sign by
designation. If a constraint would force that coincidence, the existing end
already passes the scan. All these steps require only finite scans, adjoining
the unique solution on failure. The square root implicit in the existence proof
is no instruction to the Observer.

**Work for one swing.** Suppose the frame with both ends of each axis, the start
and both ends of the opening are among $N$ available individuals. Use at most
two questions for the signs of the start. Construct its opposite, the forward
quarter mark, the opposite quarter mark and the landing, in that order. The
respective tests per candidate cost at most two, three, two and three questions.
The two opposite points use the midpoint test. Each other point needs two
equalities and a side test. At most four individuals are adjoined. Even allowing
one more test of each kind for decisions at the fresh label, the total is at
most $2+10(N+4)$ Similarity questions and decisions. With the quarter marks
supplied and the two possible landings already identified, just one side test on
one landing suffices. These are upper bounds for specified procedures. They give
no minimum cost of learning the private point.

### 10. Rounds and transitions (T4)

A signed swing is rotation through $\pm 2\arcsin(s/2)$, by the chord formula.
This follows by bisecting the isosceles triangle from the center. Write $R_s$
for the forward double swing. Its angle

$$
 g(s)=4\arcsin(s/2)
$$

is strictly increasing from $0$ to $2\pi$ on the open interval $(0,2)$ with
neither endpoint attained. For fixed anchor $0<\|k\|<1$ and unit driver $x$, the
opening $s=\|x-k\|$ lies between $1-\|k\|$ and $1+\|k\|$. A round sends

$$
 (x,y)\longmapsto (x,R_{\|x-k\|}y).
$$

Recompute the opening from the unchanged entry and use two backward swings. The
exchanged-coordinate case follows by conjugating with the swap. Undo any finite
chain in reverse order. These maps are bijections of the drawn circles and both
directions preserve availability by finite extension. At equal first input the
second entries undergo a common rotation, preserving their separation through
the first two rounds.

Given a single transition $y\to z=R_s y$, we have $z\ne y$. The points on the
rim tying $y,z$ are two antipodes, since their equation is $h\cdot(y-z)=0$. The
intermediate mark is one of them by equality of the chords. Its turn from $y$
lies in $(0,\pi)$, so it favors the forward quarter mark. Its opposite favors
the other one. This test works also when $z=-y$. Construct the unique forward
solution as in §9. The recovered opening is its difference from $y$.

**Comparison with §8.** Lift both angular coordinates to real lines by retaining
the full turns. For round $i$ write $f_i(t)$ for the double turn at driving
angle $t$. Each $f_i$ is bounded, continuous, periodic and nonconstant on every
open interval. Indeed a fixed turn would require a fixed opening, and at most
two distinct rim points give the same opening for an off-center anchor. A finite
chain has bounded displacement from the identity on the whole covering plane. An
affine map with this property is a translation, since a nonzero linear part of
the displacement would be unbounded along a line.

At depths one and two the second coordinate has displacement $f_1(x)$. At depths
three and four that displacement is

$$
 f_1(x)+f_3\bigl(x+f_2(y+f_1(x))\bigr).
$$

Fix $x$ and vary $y$. The argument of $f_3$ ranges over a nondegenerate interval
by continuity and nonconstancy of $f_2$. Thus the displacement cannot be
constant. This excludes the affine case in these coordinates. It supplies no
lower bound on the work of inversion.

### 11. A test for three rounds (T4)

Write $A_x,B_t,C_u$ for the rotations in order, indexed by their unchanged
drivers. For two requests $(x,y_i)$ write

$$
 t_i=A_x y_i,\qquad u_i=B_{t_i}x,\qquad v_i=C_{u_i}t_i.
$$

Fix $x$ and try distinct $y_i$ until two $u_i$ differ, using at most three
calls. Failure rules out the family. Indeed the $t_i$ are distinct and a
noncentral middle anchor gives any opening at most twice, by intersecting the
rim with the line obtained by subtracting squared distance equations. Different
openings give different turns by §10.

For two successes indexed $1,2$ let $T$ be the rotation taking $y_2$ to $y_1$.
An arbitrary rotation specified by such a pair can be copied to a new starting
point by a single swing of their chord with the side selected at the original
start. Identity and antipodes use no swing. Query the inverse at $(u_2,Tv_2)$.
Its first answer must be

$$
 B_{t_1}^{-1}u_2=\operatorname{Rot}_{u_1\to x}(u_2).
$$

Indeed rotations on one circle commute, so undoing the last round leaves
$Tt_2=t_1$. Undoing the middle round gives the claimed value and the first round
leaves it unchanged. For a counterexample, the bijection exchanging the two
dials has $u_i=y_i$, $v_i=x$. Its inverse on the test gives first entry $Tx$,
whereas the predicted rotation of $x$ takes $y_1$ to $y_2$. Choose $y_1,y_2$ a
quarter apart. The two answers are opposite. Passing the test is only necessary.
The simpler unchanged-first-entry test follows from the strict angle bounds for
the middle round.

### 12. Recovering the private points (T4 and T5)

Suppose $p,q$ give the same distances to $a,b,d$. Subtract the squared equation
at $a$ from those at $b,d$. Then $p-q$ is perpendicular to both $b-a$ and $d-a$.
Noncollinearity in the plane forces $p=q$. On a line one nonzero direction
suffices. For existence in the recovery problem the actual key is a witness.
Scan and, if necessary, adjoin the unique individual giving the three required
distances. Each distance has an available pair of endpoints by §10 or §13. With
two distinct references alone subtraction leaves a line, giving at most two
solutions related by reflection.

For one round the references are the three known drivers. Distinct rim points
are noncollinear in triples since substituting a line into the circle equation
gives a quadratic with nonzero leading coefficient. For two rounds
$(x,y)\to(x,v)\to(u,v)$ the references for the second anchor are the $v$'s.
Choose three distinct $x$'s and three distinct $v$'s, then invert the first
round to get the $y$'s. This proves existence for every key. Recovery from
supplied records uses no inverse call.

### 13. A public third entry (T5)

Use centered coordinates on congruent, consistently oriented dials. With driver
$u$, modulator $w$ and fixed $\|k\|<1$ take $h=(k+w)/2$. Then

$$
 0<(1-\|k\|)/2\le\|h\|\le(1+\|k\|)/2<1.
$$

The active anchor is noncentral even if the fixed one is central. Apply
$R_{\|u-h\|}$ to the remaining entry. The other two entries determine the
inverse given $k$. In order A, B, C take the following data, writing $(x,y,n)$
for the input and $(u,v,w)$ for the final triple.

| Round | Driver | Modulator | Transition | Reference |
| ----- | ------ | --------- | ---------- | --------- |
| A     | $x$    | $n$       | $y\to v$   | $2x-n$    |
| B     | $v$    | $x$       | $n\to w$   | $2v-x$    |
| C     | $w$    | $v$       | $x\to u$   | $2w-v$    |

![Only one entry changes in each row. The entries in both middle rows are available from the first and last.](figures/three_states.svg)

_Figure 2: The complete record of one block given the input and output._

Reverse any finite succession of rounds as in §10. Distinct $n$ give distinct
first midpoints by cancellation. Distinct input triples give distinct output
triples by injectivity. Returning the initial public value on decoding is a
consistency check. The statement says nothing about the sender's identity.

For a generic row with driver $p$ and modulator $q$ construct $r=2p-q$ by
extension. The observed opening is $s=\|p-(k+q)/2\|$. Hence $\|r-k\|=2s$. Double
the opening by extending its segment. Three records whose references in each row
are noncollinear now recover the three anchors by §12.

For completeness, the triangle condition can itself be tested in finite steps.
For distinct $a,b$ construct points on the perpendicular through $a$ by tying
$b,2a-b$ and requiring distance $ab$ from $a$. There are two. To select one,
take a public axis not parallel to $b-a$ and require the corresponding component
relative to $a$ to be positive. Determine the axis by testing the two components
of $b-a$ for zero, using opposite ends translated to $a$. Reflect the selected
point through $a$. A third reference lies on the line precisely when it ties
this opposite pair. Identity handles coincidences.

Fix $x,w$. Choose three $v$'s giving distinct openings in B. Five distinct rim
points suffice by the two-solution bound of §11 and the noncentral active
anchor. Four quarter marks and the bisector of a quarter arc supply five, using
§10's tie and side test. Undo B to get three distinct $n$'s, since distinct
turns have distinct inverse images of $w$. Undo A to obtain $y$ and run C to
obtain $u$ in each example. The references in A are reflections of the three
$n$'s, those in B are translates of the doubled $v$'s and those in C are
reflections of the $v$'s. Each triple forms a triangle. This existence argument
uses the key. It does not give an outsider a way of selecting successful inputs
without knowing it.

## Part V. Precision and recovery

### 14. Sharp factors at a fixed depth (T6)

Use radians on the unit circle in the proof. Write $d$ for the maximum of the
shortest angular distances over the entries of a tuple and $D$ for the maximum
chord length. Thus $D=2\sin(d/2)$. No procedure below requests an angle from the
Observer.

For a moving unit driver $x(t)$ parametrized by angle, put $s=\|x-k\|$,
$p=(x-k)/s$. Differentiation gives $s'=p\cdot x'$ and $g'(s)=2/\sqrt{1-s^2/4}$.
Since $\|x-sp\|^2=\|k\|^2<1$, we have $x\cdot p>s/2$. The orthonormal basis
$x,x'$ gives

$$
 |s'|^2=1-(x\cdot p)^2<1-s^2/4,
 \qquad |(g(s))'|<2.
$$

Integrate along the shorter arc. The difference in turns is at most twice the
driver's gap. If the current gaps are bounded by $a,b$ and the first entry
drives the second, the new bounds are $a,b+2a$, by the triangle inequality and
rotation invariance. The sign of the turn is immaterial. The next round
exchanges roles.

Put $L_0=1$, $L_1=3$ and $L_{j+1}=2L_j+L_{j-1}$ for $j\ge1$. After $j\ge1$
rounds the last changed entry has bound $L_j d_0$ and the other has bound
$L_{j-1}d_0$, by induction starting with $d_0,d_0$. Here $d_0$ is the maximum
initial gap. The reversed list still alternates. Consequently for either map $T$
at depth $j$,

$$
 d(TP,TQ)\le L_j d(P,Q),\qquad D(TP,TQ)\le L_j D(P,Q).
$$

For the second inequality use that $2\sin(t/2)/t$ decreases on $(0,\pi]$ by
concavity. If the final angle is smaller the claim follows by monotonicity of
the chord, and zero initial gap is immediate.

**Sharpness.** At a chosen path of one message take each successive anchor
$k=-r x'$ relative to the driver on that path, with $0<r<1$. At that driver
$s=\sqrt{1+r^2}$ and $s'=r/s$. The derivative of the turn is positive and tends
to $2$ as $r$ increases to one. Freeze the anchors before varying the message.
In local angular coordinates the differential adds this multiple of the driver
increment to the target increment. Starting with increments $(1,1)$, finite
composition tends to the additions defining $L_j$. For inverse rounds choose the
opposite anchor sign along the inverse path. Thus no smaller uniform factor
works. Chord and angle have ratio tending to one at zero.

These suprema also hold for finite constructions. One may start at public
quarter marks and choose dyadic $r$, realizing the prescribed anchors by quarter
marks, reflection and bisection along radii. For the common small perturbation
take repeated forward arc bisections of a quarter turn on each input, using §10.
For fixed anchors those positive increments tend to zero. Any strict violation
of a proposed smaller factor therefore has a finite witness.

### 15. Information from the bounds (paper §21)

Write $c_i=T(m_i)$. Applying §14 in both directions gives

$$
 D(m_1,m_2)\le L_j D(c_1,c_2),\qquad
 D(m_1,m_3)\ge D(c_1,c_3)/L_j.
$$

Hence $L_j^2 D(c_1,c_2)<D(c_1,c_3)$ forces the first message closer to the
second in the maximum chord metric. On tuples this is a specified comparison of
component gaps. It need not be Similarity of a Collection of the components.
Compare chords by §9 to select a maximum, then realize the integer multiple by
repeated addition of a displacement using §5. The test needs no call to the
sender. For each fixed chain one can take two distinct arbitrarily close output
tuples and a third opposite on one dial, then invert. Thus the sufficient
condition occurs. If distinct messages must be at least $\delta>0$ apart, the
condition for such a pair implies $L_j\delta<2$ by the same inequalities.

**A corresponding test with a public start.** In §13 the driver derivative bound
still holds with $h$ fixed. Let the modulator $w$ vary instead, at unit angular
speed. Set $p=(x-h)/s$ for $s=\|x-h\|$. Then

$$
 2-s=(1-p\cdot x)+(1+p\cdot w)/2+(1+p\cdot k)/2.
$$

Each term is nonnegative. Thus
$|s'|^2=(1-(p\cdot w)^2)/4\le(1+p\cdot w)/2\le 2-s$. The turn derivative has
magnitude at most $4/\sqrt{2+s}\le 2\sqrt{2}$. Vary the two controlling entries
in turn. Including the old target gap gives a one-round factor at most
$1+2+2\sqrt{2}<6$. It follows as above that equal two-entry messages at public
starts $n_1,n_2$ have output triples at chord distance at most $6^j\|n_1-n_2\|$
after $j$ rounds with the same fixed anchors. Violation certifies unequal
messages. No sharpness is asserted for this bound.

**Local stretch.** In angle coordinates the derivative matrix of a two-dial
round is triangular with diagonal entries one. The chain derivative $A$ has
determinant one. The positive eigenvalues of $A^{\mathsf T}A$ have product one.
Their square roots, the maximum and minimum stretch on unit directions, are
reciprocal by orthogonal diagonalization. The inverse derivative at the image
expands the contracted direction's image by the reciprocal of its forward
factor. This calculation concerns infinitesimal changes. We give a
finite-separation argument next.

### 16. Bringing opposite messages together (T6)

Fix $0<r<\rho<1$. We will use distinct noncentral anchors of radius below
$\rho$. Take driving points $P,Q$ with angular gap $0<a\le\pi$ and chord
$b=2\sin(a/2)\ge2a/\pi$. For the trial anchor $k=r(Q-P)/b$ let $s_P=\|P-k\|$ and
$s_Q=\|Q-k\|$. Subtracting squares gives $s_P^2-s_Q^2=2rb$. Since
$s_P+s_Q\le2(1+r)$ and $g'\ge2$,

$$
 g(s_P)-g(s_Q)\ge\frac{2rb}{1+r}\ge c a,
 \qquad c=\frac{4r}{\pi(1+r)}>0.
$$

The opposite trial anchor reverses the difference, and the center gives zero.
Continuity along the respective radii supplies every intermediate correction of
either sign. These trial points belong to the existence argument. For a strict
open interval of corrections inside this range, the preimage contains a nonempty
open disk off the center and inside the allowed radius. Space T7 supplies dyadic
grid points there, avoiding any finite list by first shrinking the disk. Each
selected point has a finite recipe. A neutral anchor giving the same opening at
both drivers can also be made repeatedly. Take a point of the rim tying them by
§10 and halve toward the center as often as needed. This gives infinitely many
distinct available choices on the bisector.

Start the two messages at opposite quarter marks on both dials. Consider
successive pairs of alternating rounds. At each block boundary write $t\ge a>0$
for the larger and smaller angular gaps, breaking ties arbitrarily. Maintain
$t\le2a$, initially true. Choose $0<\lambda<\min(1/4,c/4)$. In the round
changing the larger gap choose a correction of the sign that reduces a shortest
oriented gap and magnitude strictly between $\lambda t$ and $2\lambda t$. At an
antipodal pair choose either shortest orientation. This is possible since
$2\lambda t\le4\lambda a<ca$. In the other round choose a neutral anchor for its
then current drivers. If this comes first, the gaps are unchanged before the
active choice. In either order the new gaps are $a$ and $t'$ with

$$
 t/2<(1-2\lambda)t<t'<(1-\lambda)t.
$$

The larger is still at most twice the smaller. The product decreases by a factor
less than $1-\lambda$. After $n$ blocks the larger gap squared is at most
$2\pi^2(1-\lambda)^n$, which tends to zero. Neither intervening round increases
a gap. This constructs one sequence of choices for the fixed pair, with the
asserted limit for all prefixes. The sequence and limit are quantified over in
the proof. No history makes infinitely many decisions or selects a point by
taking a limit. This existence statement does not estimate how frequently such
behavior occurs.

### 17. Correction after each round (T7)

Let $S$ be a finite set of at least two distinct official marks and let

$$
 \delta=\min\{\|p-q\|:p,q\in S,\ p\ne q\}>0.
$$

At a received point first test identity against the marks. Otherwise compare
alternatives by Similarity to the received point, retaining the nearest and
detecting ties for the minimum. All these comparisons have distinct individuals.
Require the intended exact result $p$ to be the unique nearest mark. A
sufficient condition is an error less than $\delta/2$, since for any other mark
$q$,

$$
 \|z-q\|\ge\|p-q\|-\|z-p\|>\|z-p\|.
$$

At the midpoint of a closest pair both tie and no third mark can be strictly
nearer by the same inequality. Thus the strict uniform threshold cannot be
enlarged for unrestricted errors in the plane.

Let each exact round permute $S$. A corrected round starts at the intended
official mark, performs the round with the stipulated error and replaces the
result by its unique nearest mark. It ends at the exact next mark. Induction
gives the exact composite. Apply the same proof to the inverse permutations in
reverse order, requiring the condition for their errors as well. Four quarter
marks with a quarter turn give the paper's example. The theorem requires
correction between rounds and closure of the alphabet. Neither follows for an
arbitrary chain of §10.

## Part VI. Likelihood and perfect secrecy

### 18. What follows from a record? (paper §§25–26)

Fix the information initially available to Eve. Compare two extensions of the
very same binary mask of §4. Give both messages positive weight and use the same
distribution of keys at either message. In one extension give keep and swap
weights $1/2,1/2$. In the other give them weights $3/4,1/4$. These weights are
an interpretation for the proof. In both extensions **all four histories** are
possible. Their individual Entities, Collections, answers and public records are
the same across extensions. Every statement of Space therefore has the same
truth value in both. They disagree on whether keep and swap are equally likely.

With equal prior weights on the messages, the blue result leaves the probability
of dinner at $1/2$ in the first extension and changes it to $1/4$ in the second.
One can see this by counting the blue cases in Figure 21, or by the calculation
in §20. Thus even the complete list of possible message-key pairs together with
the public rule is insufficient.

Selection in Space §8 concerns the order of arguments to a question. Equal
Contribution concerns shares in an expression. Neither governs a choice of a
member. For example $[A,[A,B]]$ gives shares $3/4,1/4$, whereas $[A,B]$ gives
$1/2,1/2$ with the same support. The expressions have different contributions.
No law prescribes which expression, if either, represents how a private choice
is made.

### 19. Representation of a finite symmetric choice (T8)

Let $S$ be a nonempty finite set of mutually exclusive, exhaustive elementary
cases of an experiment. An event is a subset. Even if two cases give the same
instruction they can be distinct cases. Describing one case twice does not
create another case. A subset in this proof need not be a Collection in the
sense of Space.

**Additional comparison rules.** Write $A\preceq B$ for "event A is at most as
likely as event B." Assume a total transitive preorder. Write $\sim$ here for
mutual comparison and $\prec$ for strict comparison. Require
$\varnothing\prec\{s\}$ for each $s\in S$. For $U$ disjoint from both $A$ and
$B$, require

$$
 A\preceq B\quad\Longleftrightarrow\quad
 A\cup U\preceq B\cup U.
$$

This is the common disjoint addition rule of comparative probability (see
[Suppes, Qualitative Theory of Subjective Probability](https://suppescorpus.stanford.edu/sites/g/files/sbiybj32751/files/media/file/qualitative_theory_of_subjective_probability_321.pdf#page=9)).
It concerns comparisons and contains no numerical weights.

**Symmetry premise.** Specify which permutations preserve the conditions of the
choice before its result is disclosed. Require that for each such permutation
$g$ and all cases $i,j$,

$$
 \{i\}\preceq\{j\}\quad\Longleftrightarrow\quad
 \{g(i)\}\preceq\{g(j)\}.
$$

Whether a proposed rearrangement preserves those conditions is a premise about
the source. A permutation of the names in Eve's incomplete record does not
suffice. In particular, symmetry is imposed on the draw before the selected slip
is interpreted as an instruction. Switching the instructions while holding the
output and message fixed need not preserve the encryption equation.

**When the record itself supplies the symmetry (paper §27.1).** Suppose the sole
input to a likelihood judgment is a complete unmarked stage of Space on the
cases. Require the rule producing the judgment to commute with renaming. That
is, carrying both input and query along a bijection preserves the answer. Every
automorphism of the stage then preserves the comparison, since the transported
input is exactly the original input.

Take $n\ge 2$ points with all pairwise distances equal. Space T1 permits such a
stage, witnessed by $n$ different coordinate unit vectors. Each permutation
extends to a coordinate isometry. The marks of Collections commute with this
isometry by induction on their expressions, and renaming preserves
Participation. Thus every permutation preserves the entire answer system,
including answers about nested Collections. Transpositions supply the required
symmetry between any pair. The same argument works from the distance table
alone, which has zero diagonal and one common off-diagonal entry.

A deterministic rule selecting one individual from this same input and commuting
with renaming would have to return a point fixed by every automorphism.
Transpose the returned point with any other point to get a contradiction. Thus
the restriction on what a judgment may use has real content. It determines a
ranking without providing a mechanism for sampling from it. A private
preference, a distinguished label or additional observations would change the
input. Space itself only constrains the Similarity answers.

**Proof of T8.** Every permutation of a finite set has finite order. If
$\{i\}\prec\{g(i)\}$, repeated application gives a strict chain back to $\{i\}$,
contrary to transitivity. The reverse inequality is impossible by the same
argument. Totality gives a tie. Thus cases tie within each orbit, meaning the
cases reachable from one another by the specified symmetries and their inverses.
This step needs neither disjoint addition nor a scale. Without totality the two
cases could remain incomparable.

Suppose now there is one orbit. Replace a member of an event by a new case
outside it. The two singletons tie, so adding back the common remainder gives a
tie of events. Any two sets of the same size are connected by finitely many such
replacements. Adding a new case strictly increases an event by comparison with
the empty set and disjoint addition. For unequal sizes take a subset of the
larger set matching the smaller size. Thus

$$
 A\preceq B\quad\Longleftrightarrow\quad |A|\le |B|.
$$

Conversely ordering by size satisfies all the rules, so the assumptions are
consistent. Without disjoint addition, ranking the empty event below all others
and tying every nonempty event would also respect all permutations. For at least
two cases that order fails the displayed result.

**The scale.** On the ruler of Space §35 take one step for each case of $S$ and
mark the endpoint. Starting from the same origin, take one such step for each
member of $A$. Identity handles empty events and coincidences, and a comparison
from the origin orders distinct positive lengths. This procedure uses a finite
enumeration, and its result is independent of the enumeration. Normalizing the
whole length to one in the drawing gives

$$
 P(A)=\frac{|A|}{|S|}.
$$

This represents the comparisons and adds on disjoint events by counting. Every
normalized, finitely additive representation has the same value: all singleton
weights tie, their sum is one, and every event is their disjoint union.
Normalization and additivity specify the type of numerical representation
requested. The order alone also admits increasing nonlinear rescalings. The
theorem derives the unique probability representation in this finite symmetric
setting. It supplies no physical random source.

For an observed nonempty event $B$, restrict the cases to $B$ and normalize
their retained shares. This gives $|A\cap B|/|B|=P(A\cap B)/P(B)$. No new
symmetry of the mechanism after observation has to be presumed. The restriction
keeps the original relative weights of the surviving cases.

### 20. The exact condition for perfect secrecy (T9)

Let the message set $M$ and the elementary choice set $S$ be finite and
nonempty. Fix any prior weights $p_m\ge0$ summing to one. Use the same choice
law $w_s\ge0$, $\sum_s w_s=1$, at each message. Thus the joint weights are
$p_m w_s$. This independence is a separate hypothesis. It is sufficient that
these are the laws conditional on all the prior information granted to Eve.
Write $V(m,s)$ for the **entire** public record, allowing more than one $s$ to
prescribe the same key. Put

$$
 B_m(v)=\{s:V(m,s)=v\},\quad
 L_m(v)=\sum_{s\in B_m(v)}w_s,\quad
 Z(v)=\sum_m p_m L_m(v).
$$

**Proof.** Restrict the joint weights to the cases giving $v$. For $Z(v)>0$ the
conditional weight of $m$ is

$$
 p'_m=\frac{p_m L_m(v)}{Z(v)}.
$$

This is the finite definition of conditioning by restriction and normalization.
[Shannon's perfect secrecy criterion, §10](https://web.eecs.umich.edu/~zmao/eecs589/papers/shannon1949.pdf#page=24)
requires unchanged message probabilities at every observable result for every
prior.

If $L_m(v)$ is constant in $m$, its common value is $Z(v)$, so $p'_m=p_m$.
Conversely take one prior positive at every message. If $Z(v)>0$ and $p'_m=p_m$
for all $m$, cancel $p_m$ to get $L_m(v)=Z(v)$ for all $m$. If $Z(v)=0$, every
likelihood is zero by nonnegativity and full support. This proves the
equivalence for all records. A prior excluding some messages only tests the
others.

Under T8, $L_m(v)=|B_m(v)|/|S|$. Thus the condition becomes equality of counts
across messages **at each fixed record**. Equivalently the sets $B_m(v)$ for
different messages can be paired off bijectively. This last statement needs no
probability language. With positive weights, §2's full secrecy demands only that
all of these sets be nonempty at a reachable record. A skewed choice between
keep and swap distinguishes the two conditions.

**A finite counting argument for unequal priors.** Suppose message $m$ occupies
$a_m$ rows of a finite list. Give each row the same full list of elementary
cases and weight all cells equally. If $b_v>0$ cells in each row give $v$, the
fraction for $m$ among retained cells is

$$
 \frac{a_m b_v}{\sum_i a_i b_v}=\frac{a_m}{\sum_i a_i}.
$$

This covers rational priors without a limiting argument. The preceding algebra
proves the result directly even for arbitrary real priors.

**Partial symmetry.** More generally let $O$ range over the orbits of §19. For
any probability law invariant under the given permutations the weights are
constant within each orbit. Writing $q_O$ for its total weight gives

$$
 L_m(v)=\sum_O q_O\frac{|O\cap B_m(v)|}{|O|}.
$$

Hence perfect secrecy for **every** invariant choice law independent of the
message is equivalent to equal counts separately in each orbit at each record.
Sufficiency follows from the formula. Necessity follows by taking a uniform law
on one orbit. If positive weight on every case is required, compare the uniform
law on all cases with its half-and-half mixture with the uniform law on the
chosen orbit. Subtracting their equalities isolates that orbit. Symmetry need
not act transitively on the whole experiment.

### 21. Which keys work? (T9 continued)

For the binary mask at a fixed output the two messages require opposite keys.
They have equal likelihood there exactly when keep and swap each have weight
$1/2$. The word cipher of §4 has exactly one witnessing key word for each input
and output. For fixed output those witnesses run through every key word once as
the message varies, since each key uniquely decrypts that output. Consequently
under independence perfect secrecy holds **if and only if** the whole key word
is uniform. Symmetries reversing any one instruction while preserving the choice
procedure suffice by T8, since a succession of reversals takes any key word to
any other.

For example, give Keep–Keep and Swap–Swap weight $3/8$ each, and each mixed key
word weight $1/8$. Each instruction separately is fair and every word is
possible. Yet output AA has likelihood $3/8$ at message AA and $1/8$ at AB. Nor
does a fair marginal guarantee independence from the message. For example, give
A prior weight $1/3$ and B weight $2/3$. Choose keep with probability $3/4$ at A
and $3/8$ at B. The marginal keep probability is $1/2$. Output A has likelihood
$3/4$ at A and $5/8$ at B. The difference changes the posterior even though the
two keys by themselves have equal weight.

**The unbounded ruler.** The one-point shift in §6 behaves differently. The
recipe grid is countably infinite, since there are countably many finite recipes
and the ruler extends indefinitely. Put the origin at zero. For a
message-independent law on keys the likelihood of $c$ at $m$ is the mass of
$c-m$. Constant likelihood across the grid requires equal mass at every key. A
positive common mass exceeds total mass one on a large enough finite subset, and
zero masses sum to zero under countable additivity. Thus no such probability law
gives perfect secrecy on this whole grid. The conclusion already follows by
comparing two-message priors for arbitrary pairs of grid points. Section 6 still
gives full secrecy in the sense of possibilities.

### 22. Two draws with a possible failure (T10)

Take a private ordered pair from $\{A,B\}^2$ with a common law for all messages.
Assume only that AB and BA have the same weight $u$. Independent draws with the
same distribution suffice, since their mixed weights are both $p(1-p)$ when A
has probability $p$. Neither individual draw has to be fair.

Let AA and BB give a public failure symbol and send nothing. For AB keep the
message, and for BA swap it. This is one attempt of
[von Neumann's procedure, 1951](https://mcnp.lanl.gov/pdf_files/InBook_Computing_1961_Neumann_JohnVonNeumannCollectedWorks_VariousTechniquesUsedinConnectionwithRandomDigits.pdf#page=1).
The receiver knows the private pair. The only public possibilities are failure
and the two possible mugs.

**Proof.** Failure has probability $1-2u$ at either message. Each mug has
probability $u$ at either message because precisely one ordering of the mixed
pair gives it. T9 therefore applies to the entire observation including failure.
For $u>0$ the conditional key weights on success are $u/(2u)=1/2$. For $u=0$ no
message is delivered. The same proof follows by applying the orbit test to the
interchange of draws. The orbits are the two singleton failures and the pair of
mixed outcomes.

With independent draws from Bag B the success probability is $3/8$. A fixed
finite number of independent attempts, stopping at the first success, leaves a
positive probability of failure. For $j$ attempts it is $(5/8)^j$. Repeating
until success without a limit would permit an infinite branch of equal draws,
contrary to the termination requirement of Space §5. This construction makes no
promise of certain delivery with a finite supply of biased choices.

## Lean proof index

The [new Lean development](lean/ReasonCrypto.lean) imports
[the finite history construction](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Recipes.lean)
from Space. Its declarations are in the namespace `ReasonCrypto`.

| Statement                                                    | Declarations                                    |
| ------------------------------------------------------------ | ----------------------------------------------- |
| Fixed-key injectivity and finite bound                       | `publicKey`, `keyBound`                         |
| Binary mask, words and exact reuse test                      | `undoMask`, `maskFull`, `wordFull`, `reuseMask` |
| Two legal midpoint operations in an extending history        | `formula`, `placeFourth`                        |
| Decoding and existence of a witnessing key                   | `undoShift`, `recoverKey`, `keyHistory`         |
| Reuse and the image of the origin                            | `reuseShift`, `originImage`                     |
| Uniqueness from three distances and the doubled opening      | `locate`, `doubleOpening`                       |
| Inversion given a permutation for each fixed driver          | `controlled`, `undoRun`                         |
| Strict nearest point and correction through a list of rounds | `nearest`, `correctedRun`                       |

The [likelihood proofs](lean/ReasonCrypto/Likelihood.lean) check the comparison
and weight arguments. The [applications](lean/ReasonCrypto.lean) specialize them
to words and pairs of draws. The equidistant example in Lean uses the distance
table. The argument for all Collection expressions is in §19.

| Statement                                                    | Declarations                                     |
| ------------------------------------------------------------ | ------------------------------------------------ |
| Equidistant input and the impossibility of a fixed selection | `Ranking.fromDistances`, `Ranking.noFixedChoice` |
| Symmetries force ties and order by size                      | `Ranking.oneCase`, `Ranking.bySize`              |
| Existence and uniqueness of the additive scale               | `Ranking.uniform`, `Ranking.uniqueMass`          |
| Likelihood test and sufficiency of equal counts              | `constantChance`, `necessary`, `balanced`        |
| One witness per word and perfect secrecy                     | `wordCount`, `wordSecret`                        |
| Necessity of equal weights for one letter                    | `maskFair`                                       |
| Equal record likelihoods including failure                   | `pairChance`                                     |

The orbit criterion, impossibility on the unbounded grid and arguments about
repeated attempts are written proofs. Run `lake build` in `cryptography/lean/`.
The bound there uses a total decoder. For a nonempty message type, extend a
partial decoder arbitrarily off its range. For the empty type the cardinal
inequality is immediate. The Lean results on rounds assume the indicated
permutations. The construction of a swing, its angular formula, the query tests
and the analysis of precision are proved in this document. The
[earlier development](archived/lean/PROOF_PLAN.md) uses a different foundation
and is not a dependency of these proofs.
