# Reading the Participant

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Suppose I give you a Collection and withhold the expression I used to make it.
Can you still say whether it belongs to every third position in our
construction?

We exhibit a finite procedure on three individual Entities. It uses legal
Similarity questions, even at the step identifying the input. It works for a
specified range of participants with common references. It also lets us recover
a finite message from one participant under an agreed convention.

We give a single interpretation containing every repeating pattern of
membership, with any finite initial exceptions. It includes the families of all
finite initial portions of those patterns. There is no common bound on the
lengths of the repeating blocks. We prove the eight fixed set sentences and
finite transfer, and give a bounded instance of Separation that still fails.

## 1. What can I find out without the writing?

A symbol can tell me exactly what to do to construct a participant. What can the
participant tell me once I have lost the symbol?

We use the same three individuals and the same successful starting comparison as
in
[Every Other Collection](every_other_collection.md#11-the-starting-participants).
Keep these references fixed throughout. Here is what we need from that
construction.

- $Q$ is one of the individuals. $M$ is a Collection. The participant $X=(Q,M)$
  ties the alternatives $M,Q$.
- Write $J(T)=(X,T)$. We have two respondents $R,S$ whose Collection is $X$.
  Asked about $M,Q$, the first favors $M$ and the second favors $Q$.
- $X,M,R,S$ each contain all three individuals. Starting from either respondent
  we can apply $J$ as many times as requested. Every result remains distinct
  from $X,M,Q$ and contains all three individuals.

The
[proof of the opposite answers](every_other_collection.md#12-two-opposite-answers)
uses structural exchange, Balance and Agreement. The
[proof of distinctness](every_other_collection.md#13-a-rule-on-the-two-respondents)
checks the pairings without giving the individuals numerical contributions.

### 1.1 Two trials at each position

Write $R_e=R$, $S_e=S$. If $s(i)$ denotes one further application, write

$$
R_{s(i)}=J(R_i),\qquad S_{s(i)}=J(S_i).
$$

We use $i<j$ to mean the instruction for $j$ extends the one for $i$ by at least
one application. This is an order on the instructions. No order of consideration
of individuals is involved.

At every position the two answers remain opposite by Agreement. The respondents
together still form $X$, since by exchange

$$
[(X,R_i),(X,S_i)]=[X,(R_i,S_i)]=X.
$$

Thus $X$ ties the two respondents by Balance. Each respondent is distinguishable
from $X$ by its strict answer about $M,Q$. Affinity therefore gives strict
preference at $X$ for each new respondent over its own source. Transitivity with
the ties gives strict preference for either new respondent over either old one,
and then over both respondents at any earlier position. All these comparisons
are permissible by the same support and distinctness checks as in the previous
paper.

### 1.2 A comparison that stays legal at the answer

**Theorem 1.** Suppose $T$ is supplied as a participant, with the promise that
it is one of the $R_i,S_i$. Its position and branch can be recovered by a
terminating procedure using Similarity. We need neither its description nor an
operation testing whether two proposed alternatives are identical.

_Proof._ Ask $T$ about $M,Q$. If it favors $M$, begin the trials at $S$. If it
favors $Q$, begin at $R$. For the current trial $V$ ask $X$ about $T,V$.

| Answer at $X$ | Action                             |
| ------------- | ---------------------------------- |
| Favors $T$    | Replace $V$ by $J(V)$ and repeat.  |
| Tie           | Return the current trial position. |
| Favors $V$    | The trial has passed the input.    |

The last case cannot occur with single steps from the start. The trial always
gives the opposite answer from $T$ about $M,Q$. Thus $T,V$ are distinct even
when we reach the right position. Both differ from $X$. The three full supports
supply Participation. By §1.1 the tie is unique and occurs after precisely the
finite instruction giving the position of $T$. $\square$

A tie does not identify $T$ with $V$. They are distinguishable respondents. It
identifies their position relative to $X$ in this construction.

For the
[older alternatives](the_greatest_member_under_selection.md#2-a-fixed-subject-that-makes-all-the-comparisons)
$Y_i$ beginning at $P$, use $J(J(Y_i))$ as input. This is $R_i$ because
$R=J(J(P))$. Both new pairings are legal by the older construction.

### 1.3 Every third participant

Use the same table but advance by

$$
V\longmapsto J(J(J(V))).
$$

A tie gives yes. If $X$ favors $V$, return no. Otherwise continue. We must reach
or pass the input, and we cannot skip a position of the requested pattern.

For example, suppose $T$ favors $M$ over $Q$. The trials begin at $S$. If $X$
favors $T$ over $S$ and then favors $J(J(J(S)))$ over $T$, the input lies
strictly between those trials. We can exclude it without learning which
intermediate position it has.

The test gives the same result for every writing of the input. Only the
participants and their answers enter the comparisons. In particular we need no
new answer permanently attached to each position to test another spacing.

### 1.4 What the promise means

An arbitrary Collection need not tell us which grouping produced it. For
example, all the pairs $(R_i,S_i)$ considered as whole Collections give exactly
$X$. A procedure given just this $X$ could not recover the index of the pair.
Theorem 1 asks for one of the two respondents separately, with the references
used to construct the branches. We make no claim that the procedure recognizes
arbitrary inputs outside that range.

We can compare the positions of two promised inputs even when they might be the
same participant. Read each separately against the opposite branch. The tie
steps agree exactly when their positions agree. If the starting answers agree as
well, both are the very same respondent. We never have to put the two supplied
inputs together in a question that might violate Participation.

We can nevertheless carry any finite binary message in a single participant.
Agree on the following convention. Generate the empty word and then all words of
each successive length, with the two letters in a fixed order. Advance the $R$
branch by one application per word, beginning at $R$ for the empty word. To read
a promised message, generate the words alongside the opposite trials of §1.2.
Return the word at the unique tie. Every finite word occurs after finite work.
This proves both directions of the convention.

Thus a finite list, a formula or a finite table written with delimiters can be
carried by a participant. The meaning of its fields comes from the convention.
We do not infer that the generating tree of an arbitrary Collection is itself
readable.

## 2. One language for all repeating patterns

Starting at the first trial, take a finite list of yes and no answers and then
repeat a nonempty finite block of answers. Call this an **eventually periodic**
test. We allow an empty initial list. To apply it, advance through the answers
with the trials of Theorem 1 and use the answer at the tie.

For example the empty initial list and the block yes, no, no give §1.3. An
initial no followed by a repeating no, yes, no gives every third position
starting at the third trial. The block is an instruction supplied with the
question. An input's answer is independent of the spelling of either instruction
when they give the same pattern.

Write $W$ for the positions. As in the
[earlier interpretation](the_greatest_member_under_selection.md#1-what-can-be-greatest)
we use the empty list $e$ and the list $s(i)$ of $i$ and its predecessors as
marks for positions. The comparison order agrees with membership between these
marks. Theorem 1 gives a reading of them on actual respondents.

Use the following variables and atomic questions.

- A position variable ranges over the finite trial instructions. We may compare
  positions and use fixed positions.
- A pattern variable ranges over all eventually periodic tests. We may ask for
  its answer at a position. Fixed patterns are permitted.
- Use ordinary logical operations and quantifiers of both kinds.

The range of a pattern variable is specified by **finite words**. We have no
variable for arbitrary functions from positions to truth values. Equality of
patterns means agreement at every position. Finiteness of the yes positions is
expressed by the existence of a position beyond which all answers are no. Thus
we can quantify over finite groups too.

We need to know that a question in this language has an answer we can find, even
when it asks about tests with arbitrarily long periods. We give the argument on
finite writings to avoid relying on a general theorem about infinite words.

### 2.1 Finite tables

Write one column of bits per variable. For a position write exactly one yes in
its column. A tuple of inputs has a common description $u,v$ consisting of a
finite beginning $u$ of rows and a nonempty block $v$ of rows to repeat. Indeed
extend the beginning far enough for every individual repetition to have started,
and take a common multiple of the block lengths, for instance their product.
Rotate each block to start at the right place. We write the result as
$uv^\omega$.

**Lemma 1.** For every formula we can construct a finite table of values, with
an associative product and an identity, assigning a value $h(w)$ to each finite
list of rows $w$ such that

$$
h(ab)=h(a)h(b).
$$

A list of accepting pairs decides the formula from $h(u),h(v)$ on every
presentation $uv^\omega$ of an input. In particular the answer is independent of
the presentation.

_Proof._ A finite procedure with finitely many states, reading one row at a
time, gives such a product table. Use the functions on its states induced by
finite words, multiplying in reading order. One can just list all functions on
the finite state list.

For a position column check that the beginning has exactly one yes and the
repeated block none. This uses a count stopped at two. Order and equality of two
positions use the order or coincidence of their yes answers in the beginning.
For a pattern at a position read the bit in the same row as that position's yes.
Fixed patterns can be generated by a finite list of states for the beginning and
a cycle for the block. To refer to a fixed position, introduce an existential
position variable and require it to satisfy the fixed pattern whose only yes is
there. The quantifier step below allows the beginning to extend that far even if
the given presentation has an empty beginning. These constructions need only
finite tables. Combine tables by recording both values together and apply the
requested logical operation to the answers.

Here is the quantifier step. Suppose $h$ works for a formula with an extra
variable. For a position variable include the validity test on that column in
the formula to be projected. For each word $w$ of retained columns take

$$
H(w)=\{h(w'):w'\text{ extends }w\text{ by one bit per row}\}.
$$

This is a sublist of the finite table. Multiply sublists by taking all products
and dropping repetitions. Extensions of a concatenation split exactly into
independent extensions of the two parts, so $H(ab)=H(a)H(b)$. The identity is
the singleton of the old identity.

Put $A=H(u)$ and $B=H(v)$. For existence try all pairs

$$
x\in AB^a,\qquad y\in B^b,\qquad a\geq 0,\quad b\geq 1
$$

and ask whether any is an accepting pair of the old table. There are only
finitely many powers to try. Multiply repeatedly by $B$ until a sublist recurs,
keeping the positive powers separately if necessary. Once a value repeats all
its successors repeat as well.

A successful trial supplies lifted words for the beginning $uv^a$ and the block
$v^b$. Repeat that lifted block. The retained columns are unchanged and the
extra column supplies a witness. Conversely any permitted witness has a finite
beginning and a repeating block. Take enough copies of $v$ to pass that
beginning, and then enough to form a multiple of the witness period. For a
position witness pass its one yes. This presents the combined input in exactly
the tested form, so success is necessary. Negation gives the universal
quantifier. This completes the induction. $\square$

In particular every existential search in this language is decidable. After a
positive answer we can find a witness by enumerating finite presentations. This
uses no simultaneous selection from infinitely many nonempty sets.

### 2.2 Consequences of the table

**Lemma 2.** The following procedures work uniformly in a given formula and
fixed parameters.

1. A unary test on positions gives an eventually periodic answer. We can compute
   a beginning and a repeating block.
2. We can decide whether a condition on patterns holds for only finitely many
   distinct patterns, and list them if so.

_Proof._ For the first part substitute the fixed parameters by their formulas or
finite generators. A position input consists of a string of no answers followed
by one yes, then forever no. Compute the successive powers of the value for no
in Lemma 1. They repeat from some point onward, so the answers after appending
the yes and using the fixed no block repeat too.

For the second part test whether there is a position $k$ such that any two
qualifying patterns agreeing before $k$ agree everywhere. This is a formula of
§2. For finitely many patterns choose a bound beyond a first difference for
every distinct pair. Conversely such a bound permits only finitely many
different initial lists. Find a successful $k$ by search, try each initial list
and find a representative for each successful one by Lemma 1. $\square$

The same finiteness argument works on tuples. Conditions specifying the graph of
a selector can now be checked for a unique selected member on each nonempty
finite input. Projecting away unused variables simply uses the quantifiers of
§2. There is no longer a requirement to keep a bounded number of intervals from
each input group.

## 3. The interpretation

We start with the [five kinds of rows](every_other_collection.md#51-rows) of the
prior paper. The two changes are the tests allowed on the rows and the infinite
subsets represented in a finite calculation. We repeat the arguments affected by
those changes. The earlier papers supply proofs on finite writings. We do not
assume any of the set sentences we are testing.

### 3.1 What a name can request

A name contains finitely many explicit entries, rows and power arguments.
Entries and arguments are shorter names. A plain name has only explicit entries.
A power argument must be large, meaning other than plain. It contributes all
subsets of its value. We will justify this reading in §4.

Let $p$ denote the intended power set of $W$. With $F$ finite and $O$ an
omission pattern use

$$
\begin{aligned}
D_O&=W\setminus O,\\
N_F&=\{Z\in p:Z\cap F=\varnothing\},\\
H_F&=\{Z\in p:Z\cap F\ne\varnothing\}.
\end{aligned}
$$

A **mixed** pattern has infinitely many yes and infinitely many no answers. It
has a repeating block with both answers. Every pattern is finite, cofinite or
mixed.

A row outputs a finite brace template on each permitted input. The condition on
the inputs may be **any formula of §2**. A selector $f$ on a nonempty finite
group is given by a formula of §2 with unique value in that group. Write $q(F)$
for the first position absent from $F$. Use any finite number of selectors, as
well as fixed ordinary lists.

| Kind             | Inputs              | Variable leaves           | Required in the output |
| ---------------- | ------------------- | ------------------------- | ---------------------- |
| Ordinary         | Tuple of marks      | Tuple entries             | Every input            |
| Finite group     | Finite nonmark $F$  | $F,f(F),q(F)$             | $F$                    |
| Finite omissions | Nonempty finite $F$ | $F,f(F),q(F),D_F$         | $D_F$                  |
| Mixed omissions  | Mixed $O$           | $D_O,\min D_O$            | $D_O$                  |
| Family           | Nonempty finite $F$ | $F,f(F),q(F),D_F,N_F,H_F$ | $N_F$ or $H_F$         |

Use $D_e=W$ separately. As before, finite inputs may have size thresholds and
fixed-size versions. In fixed-size rows the increasing tuple gives all members
of $F$. At a specified size we can split into cases according to the tuple entry
returned by each selector. The first omission is among the first $|F|+1$ marks.
Thus we can raise a size threshold by supplying the removed sizes separately. At
a mark $F=i$, membership in $F$ means being earlier than $i$. All these
substitutions are formulas of §2.

Normalize finite ranges into explicit entries. For ordinary tuples use Lemma 2
on the input coordinates, each of which appears in the output. For other rows
use Lemma 2 on their patterns. Distinct inputs will be recoverable in §3.3. For
a fixed input every $D_O$ is an ordinary row using a fixed pattern. Expand $N_F$
by the power argument $D_F$. For $H_F$ use the four cases for a proposed subset
of $W$.

- A mark or a finite nonmark must meet $F$.
- For a cofinite or mixed $D_O$ require $F\nsubseteq O$.

These tests use only the lower rows. The previous instructions on two sides are
included, since either side is a fixed repeating pattern.

### 3.2 Representing all the continuations

Use the
[three finite ranges](every_other_collection.md#52-three-possible-infinite-continuations).
Take $n$ sufficiently late, then $r$ sufficiently late depending on $n$, then
$m$ sufficiently late depending on $n,r$. Each bound is an ordinary finite mark.
Write $m$ also for the list of all earlier positions.

At $r$ allow every omission pattern $O$ with a beginning of length at most $r$
and a repeating block of positive length at most $r$. Require its complement to
be infinite. Thus finite omissions are just the sublists of $r$. The remaining
omissions are mixed. Enumerate all the permitted finite presentations and
discard duplicates by equality of patterns. Every fixed permitted pattern occurs
for all sufficiently late $r$.

Reserve the list

$$
d_O=\{i<m:i\notin O\}
$$

for $D_O$. Take $r$ positive. For two periods of length at most $r$, a common
multiple is at most $r^2$, by taking their product. If two patterns differ from
$r$ onward their disagreement is witnessed in the first $r^2$ positions from
$r$. Thus the reservation uniquely determines the full pattern once $m$ extends
this far. The same argument applies to failure of inclusion or disjointness.

At a common size bound $k$ take $m$ at least $(k+2)r^2$ positions beyond $r$.
Each reservation has more than $k$ entries, since every repeating block for
$D_O$ has at least one yes. A cofinite reservation contains the final mark
before $m$. A mixed one has a selected position above a missing one. Neither is
an earlier mark. All sublists of $r$ are unreserved.

Keep the other finite calculations unchanged.

- Use ordinary tuples below $m$ and finite nonmarks from unreserved sublists of
  $m$.
- Read the deletion rows on the indicated reservations. Test their **full
  recovered patterns**, even when a shorter period or beginning gives the same
  reading.
- Use nonempty $F\subseteq n$ in family rows. Read $N_F,H_F$ as $u_F,v_F$, the
  sublists of $m$ missing or meeting $F$, respectively. These agree with the
  expansions in §3.1 because earlier marks, unreserved finite nonmarks and the
  two kinds of reservations exhaust the sublists.
- Calculate explicit entries recursively. Take all sublists of the result at
  each power argument.

Write $c(a)$ for the resulting ordinary list at $a$. All selected members used
in the templates are earlier than $m$. An unreserved group misses a position at
or after $r$ below $m$, since otherwise it would be a cofinite reservation. This
also bounds the first missing position. The first member of any reserved
deletion is already present.

### 3.3 What the truncation can distinguish

The [earlier output test](every_other_collection.md#53-recognizing-an-output)
still applies. Raise all finite thresholds past the common bound on braces,
fixed sizes and constants. Inspect each output tree until the first node in a
branch exceeding the bound that is no earlier mark.

An ordinary output has no such node. A finite group output reveals its
unreserved input. An omission output reveals exactly one distinct reserved
sublist. The full pattern recovered in §3.2 distinguishes finite and mixed
omissions. A family output has a stop outside the sublists of $m$. Its
membership at $e$ distinguishes the two family leaves, and its answers on
singletons recover $F$.

Thus the kinds of row outputs are disjoint and all but ordinary outputs
determine their input. For equality at a common input use the
[brace comparison](../unworkable/leaving_out_a_collection.md#42-comparing-outputs-at-the-same-input).
Large nonmark leaves can be treated as distinct letters. When the omitted group
is a mark use $F=q(F)$. The comparisons of mark values left over are formulas of
§2 by substitution of the definitions of the selectors. At ordinary tuples use
the same finite comparison of small marks, larger mark variables and braces. The
test for equality of outputs in each case belongs to its allowed row language.

## 4. Membership across all names

**Theorem 2.** For fixed names, inclusion and membership of the finite readings
eventually settle in the order of §3.2. When inclusion fails a fixed name
witnesses the failure. The subsets of $W$ in the interpretation are exactly the
eventually periodic patterns. For any fixed name $a$, membership of a subset of
$W$ in $a$ is expressible in the language of §2.

_Proof._ The main concern is that a test proved correct for each fixed period
separately could fail when the periods of the trials grow. We establish the
uniform tests used by
[the preceding membership proof](every_other_collection.md#6-do-the-readings-give-the-intended-sets).

### 4.1 Lower rows

By §3.3 any infinite row gives arbitrarily many distinct fixed outputs
eventually present together. Ordinary tuples use the fact that all free inputs
occur in the template, so finitely many output trees can use only finitely many
inputs. At a power argument take singletons of the fixed entries available by
induction.

A large name has a fixed named entry eventually outside $m$ unless its only
contributions are ordinary variable rows and explicit mark entries. Indeed an
infinite ordinary row with a bounded brace at its root supplies a nonmark, the
other four kinds supply nonmarks by §3.3, and a power argument supplies a
singleton of a nonempty entry. In the remaining case the result is $B\cap m$ for
an infinite pattern $B$ given by Lemma 2. This is a reservation once $r$
includes its beginning and period. In particular a large name never gives an
earlier mark at sufficiently late ranges. For a plain name check its explicit
entries as before.

Membership of ordinary templates in $c(a)$ remains a formula of §2 by the
[ordinary induction](../unworkable/leaving_out_a_collection.md#52-the-three-lower-kinds-of-rows).
At a row ask for a matching tuple under its condition. Every mark in such a
tuple occurs in the output, so it is earlier than $m$. At a power argument
descend through the children of a brace, or through all earlier marks of a mark.
The other kinds of rows cannot match ordinary outputs after the common size
adjustment.

In particular the marks belonging to $c(a)$ are, uniformly below $m$, given by a
fixed pattern $B_a$ by Lemma 2. Choose $r$ past the beginnings and periods for
all the finitely many fixed names in the induction. The following tests are now
uniform.

1. Inclusion of a finite input $F$ in $c(a)$ asks for $F\subseteq B_a$. A
   sufficiently large unreserved $F$ cannot equal a fixed result. A finite
   result is too small and an infinite subset of the marks is reserved.
2. Inclusion of $d_O$ in $c(a)$ asks for $W\setminus B_a\subseteq O$. The
   reverse inclusion requires $c(a)\subseteq m$ and $B_a\cap O=\varnothing$. A
   disagreement in the repeating part occurs within the common comparison length
   in §3.2.
3. For a part of a finite-omission template that loses the deletion but keeps
   $F$, the input $F\subseteq r$ is unreserved. Use the finite group case on
   nonmarks. For marks use the ordinary test after substituting the initial
   segment for $F$. On a mixed template losing its deletion, only the first
   member of $D_O$ can remain as a variable.

Together with §3.3 these are all the leaf changes in the
[earlier induction on rows](every_other_collection.md#62-testing-row-outputs).
At a bounded brace use the earlier matching of children against explicit
entries. At a power argument test membership of each child in the shorter
argument or use inclusion at a bare leaf. All the tests are formulas of §2,
including tests of membership of an unreserved sublist $Z$ or a reservation
$d_O$ in a given fixed name.

### 4.2 Family leaves and fixed witnesses

At $u_F,v_F$, test an unreserved sublist by disjointness from $F$ or its
negation. For a reservation test $F\subseteq O$ or its negation. For inclusion
from $c(a)$ also check that its entries are sublists of $m$, by the
[earlier sublist argument](../unworkable/leaving_out_a_collection.md#53-tests-on-every-sublist).
At ordinary rows quantify over tuples by Lemma 1. Among templates required to
contain a finite group or a deletion, only the bare group or deletion can pass
after normalization. A family leaf never passes. A power argument must itself be
a sublist of $m$.

If the required sublist check fails, inclusion already fails. Otherwise search
for a counterexample over all finite $Z$ and all $O$ with infinite complement.
These are formulas of §2. A failure at the cutoff supplies such an input.
Conversely, fix $n$. For each of the finitely many $F\subseteq n$ in use, decide
existence by Lemma 1. In every positive search take one fixed presentation of a
witness. Increase $r$ to fit all the beginnings and periods of required omission
witnesses. Then take $m$ sufficiently late for the ordinary finite witnesses to
fit and be smaller than all the reservations. This proves uniformity on the
family inputs. It also handles all comparisons at family templates by the
[earlier family induction](../unworkable/leaving_out_a_collection.md#54-family-rows).

Finally apply the
[induction on pairs of names](../unworkable/leaving_out_a_collection.md#6-reading-the-names-together).
Membership tests against rows, and failure of inclusion on a row, use the
uniform formulas above. A successful input search has a fixed witness which
eventually fits. At a fixed pattern the special values have fixed names by §3.1.

For a power argument reading $B\cap m$, test all finite $Z\subseteq B$ and all
reservations with $W\setminus B\subseteq O$ against the target name. The same
witness argument works. For a power argument with a fixed entry outside $m$ the
earlier proof combines it with witnesses against competing powers and enough
fixed entries to exceed opposing brace sizes. This bounded list cannot be a
reservation or a family leaf, since they grow uniformly. This exhausts the power
cases.

Use eventual equality and membership. Substitution takes common bounds, and the
fixed witnesses identify inclusion with inclusion on all named members. Section
4.1 now proves the claimed description of subsets of $W$, since each fixed
pattern is also an ordinary row. To test membership of such a subset in a fixed
$a$, split into finite, cofinite and mixed cases. On finite inputs use the
unreserved test, and otherwise use the omission test with the complementary
pattern. These are formulas of §2. $\square$

## 5. What can we collect together?

**Theorem 3.** In this one interpretation the eight
[fixed set sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
and
[finite transfer](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
hold together. The families inside $p$ are exactly the ones given by formulas of
§2 with a pattern as input. The graphs of the permitted finite selectors and of
$D_F,N_F,H_F$ exist on any family of finite inputs given by such a formula,
excluding empty inputs for selectors.

### 5.1 Realizing a formula

For a proposed family inside $p$, put its test on the ordinary row of marks, the
finite group row and the two omission rows, using the actual candidate as the
input to the formula. For a mark use its initial segment and for a deletion use
the complement of the omission pattern. Supply $W$ separately if it qualifies.
These substitutions are expressed by agreement at every position. The four cases
cover $p$ by Theorem 2, which also proves the converse.

In particular $\operatorname{Fin}(W)$, the family of all finite groups of marks,
exists. On a qualifying nonmark $F$ a selector graph uses the template
$\langle F,f(F)\rangle$, where $\langle x,y\rangle=\{\{x\},\{x,y\}\}$. On a mark
use an ordinary pair template and the formula defining the selector. For the
other graphs use the required deletion or family leaf in the second place and
include the empty case explicitly if needed. The corresponding ranges use just
the output leaf, or existential projection for a selected mark.

### 5.2 Union

Take the union of the contributions as in
[Every Other Collection](every_other_collection.md#72-union). An ordinary
unbounded variable row contributes $W$. For a bare finite group or deletion ask
whether the proposed position occurs in some qualifying output. Quantify over
its input in §2. Lemma 2 gives the resulting ordinary row.

For a bare family leaf let $K(F)$ include the qualifying condition and all size
requirements. A candidate $Z\in p$ is in the union of the $N_F$ exactly when

$$
\exists F\,\bigl(F\text{ finite}\ \land K(F)\land
\forall i\,(i\in F\ \Rightarrow\ i\notin Z)\bigr).
$$

For the union of the $H_F$, replace the last condition by
$\exists i\,(i\in F\land i\in Z)$. Both give sets by §5.1. These two short
projections replace the previous separate proofs about retaining intervals.

For a brace take one output per child. Retain any special leaf still required by
that child and use its row kind. If only a finite parameter $F$ and mark values
remain, split into marks and nonmarks. If only mark values remain, project the
defining condition onto them. This is still a formula of §2 even when the lost
parameter was a mixed pattern. Use explicit entries for constant children when
the input condition is satisfiable. Power arguments and explicit entries
contribute their members as before.

### 5.3 The other fixed sentences

Theorem 2 gives Extensionality and proves that power arguments give all the
intended subsets. For a plain name use the explicit sublists. Plain names supply
the empty set and pairs. The ordinary row $W$ gives Infinity since it contains
$e$ and is closed under $s$.

[Foundation](../unworkable/leaving_out_a_collection.md#73-foundation) uses the
same induction through ordinary lists, subsets of $W$, families inside $p$ and
brace templates. These exhaust the row outputs. Induction on names then proves
the inherited property on all their subsets, as each member of such a subset is
an explicit entry, a row output or a subset of a shorter argument.

For [Choice](every_other_collection.md#73-choice-and-the-other-fixed-sentences)
a family of nonempty sets has no power argument. Normalize and retain the first
written row giving an output. At ordinary rows retain the lexicographically
first matching tuple. There are only finitely many matching tuples for a fixed
output because each input occurs. At other rows the input is recoverable by
§3.3. All overlap tests are formulas of §2.

Choose a written child of a brace. From a bare group or deletion choose its
least member, from $N_F$ the empty mark, and from $H_F$ the singleton of the
least member of $F$. The ordered-pair templates retain the required leaves. The
mixed deletion uses only its allowed $\min D_O$. For remaining explicit entries
find a member from an explicit entry, a successful row search or the empty
subset supplied by a power argument. Use Lemma 1 to settle the searches. This
constructs the choice function.

### 5.4 Finite transfer

For a finite list of specified names take the translation from
[the previous proof](every_other_collection.md#74-transfer), with the expanded
reservations of §3.2. Here are the checks for unbounded periods.

Close the specified list under entries and arguments and include $W$. Choose $n$
large enough to include the parameters of any specified values equal to
nonempty-input family leaves. Choose $r$ large enough for the beginnings and
periods of all specified infinite subsets of $W$. The needed parameters are
found by the finite searches of §§2–4. Reserve specified large readings for
their names, $u_F,v_F$ for $N_F,H_F$ when $e\ne F\subseteq n$, and all $d_O$ for
$D_O$ over the pattern range of §3.2.

Agreement on inclusion with specified names is uniform by §4. For fixed $n,r$
only finitely many reservations remain to compare. Their literal readings depend
only on $m$ once their parameters fit. Thus agreement with actual inclusion
follows by applying Theorem 2 at enlarged auxiliary cutoffs as in the
[original comparison proof](../unworkable/leaving_out_a_collection.md#81-why-the-reservations-agree).

Use plain translation of children off the reservations. The same argument gives
an injection recovering the specified names, since the reserved outputs are
infinite, the other outputs finite, and the reservations agree on equality.
Exactly the earlier marks are marks in the image. Among sublists of $m$ only the
$d_O$ are reserved. On each such sublist the translation preserves membership at
every earlier position, so it preserves the tests at $u_F$ and $v_F$.

In the row argument, a preimage of a required deletion leaf forces its parameter
to lie in the chosen range. A family leaf similarly forces its parameter below
$n$. A finite group input is unchanged on its unreserved sublist. Every
recovered parameter has its full original meaning, including the repeating part.
Quantified row tests are always evaluated by §2 on their full ranges, so the
tests on the same inputs agree. All used mark values are earlier than $m$. The
[final induction through membership and inclusion](../unworkable/leaving_out_a_collection.md#83-the-row-test-under-translation)
now proves preservation and reflection throughout, as required. This proves
Theorem 3. $\square$

## 6. Every third, every fourth and beyond

For **any** fixed eventually periodic pattern $A$, take all finite $F$
satisfying

$$
F\subseteq A\quad\land\quad
\forall i\in F\ \forall j<i\ (j\in A\Rightarrow j\in F).
$$

These are exactly the finite initial portions of $A$. Theorem 3 gives this
family, and its union is $A$. For each $i\in A$ the part of $A$ through $i$
witnesses membership in the union.

This settles the
[every-third example](every_other_collection.md#8-which-restriction-remains).
Sending qualifying finite groups to themselves and the others to $e$ gives the
same family as its image. Thus we have both the missing Separation instance and
the missing Replacement instance. The very same interpretation works at every
other finite spacing. It even contains the initial portions of any pattern
formed by a finite beginning and a repeating block.

There is a distinction between having each of these sets and having a set of
ordered pairs taking every pattern to its family of initial portions. We proved
the former here. The latter needs a separate graph construction.

### 6.1 Where does the interpretation still fail?

Consider a different test on a mark.

> Start with a single place. Double the number of places as often as desired.
> Can we reach exactly the proposed mark?

Here is a bounded set formula for this request. Write $1=s(e)$. For $i<j$ say
$j$ doubles $i$ if the members of $i$ can be put in bijection with the members
of $j$ outside $i$. The witness is a graph in $\mathcal P^3(W)$. Indeed each
ordered pair of marks is in $\mathcal P^2(W)$ and a graph is a subset of that
set. For each member of $i$ require exactly one mate in $j$ outside $i$ and
conversely, allowing only those pairs in the graph. Checking a proposed ordered
pair uses only its entries and their entries to test the two braces in the
definition of §5.1. Thus all quantifiers can be bounded. Every needed finite
graph has a plain name.

Ask for $F\in\operatorname{Fin}(W)$ with least member $1$, greatest member the
proposed mark, and with each pair of successive members of $F$ satisfying this
doubling test. For succession in $F$ check that there is no intervening member
of $F$.

A mark has exactly its earlier positions as members. Finite matching therefore
forces the steps uniquely. Matching each position with one fresh position gives
the next step, and a shorter or longer second part would leave an unmatched
position. Induction on the finite list gives exactly

$$
1,\quad 2,\quad 4,\quad 8,\quad 16,\quad\ldots
$$

where the numerals abbreviate the lengths of the corresponding marks. The gaps
are unbounded. Each doubling increases the length by its entire present length,
which itself grows beyond every fixed bound. An infinite eventually periodic
pattern, on the other hand, has a yes in every complete repeating block and
therefore bounded gaps after its finite beginning.

By Theorem 2 the requested subset of $W$ does not exist here. Separation would
give it. Replacement would give it as well, by keeping the successes and sending
every failure to $1$. The missing formula quantifies over **graphs of pairs**.
The pattern variables in §2 describe groups of positions. The finite table proof
never eliminated a quantifier over arbitrary graphs of pairs.

## 7. What came from the Entities?

The rule in §1.3 reads a spacing directly from a participant in the promised
range relative to the supplied references. It works after the writing has been
lost. The finite message convention uses that same reading to justify more
elaborate codes. It cannot tell us the history of an arbitrary Collection.

The proofs about all patterns use elementary logic including classical cases and
induction on finished writings. The size bounds and finite tables are part of
those proofs. They do not assign numbers to individual Entities. The
construction uses no numerical Equal Contribution, prior set universe or
external choice principle. The remaining failure belongs to the interpretation.
Full ZFC remains open.
