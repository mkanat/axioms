# Every Group Containing the Chair

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Look at a chair. In how many ways can we compare it to other objects in the
room, grouped however we please? Which groups of objects occur in those
questions?

We first give the exact answer for existing individuals. Next we give a single
interpretation of sets on finite Collection writings in which, for every mark
$b$ in an infinite set $W$, there is a set of **all** subsets of $W$ containing
$b$. This includes the case where $b$ is the empty set. We can require or forbid
any finite list of marks, take complements inside the first power set, and
choose a member of every nonempty subset in one function.

We verify the eight fixed axioms of the set theory checker, including arbitrary
finite iterations of Power Set. We prove which parts of the first power set are
available. A bounded instance of Separation and an instance of Replacement still
fail. In particular we can fix the chair in every possible way but cannot
collect the resulting families as the chair varies.

## 1. What can we ask about the chair?

Call the chair $B$. We ask whether $B$ is more similar to one alternative or the
other, allowing a tie. Write $B\,;\,X,Y$ for the question, including all three
possible answers. The alternatives may be Collections. Count an individual as
present in a question if it occurs anywhere in the subject or either
alternative. Call these individuals the **support** of the question.

| Question            | Support     |
| ------------------- | ----------- |
| $B\,;\,A,C$         | $A,B,C$     |
| $B\,;\,(A,B),C$     | $A,B,C$     |
| $B\,;\,A,(C,D)$     | $A,B,C,D$   |
| $B\,;\,(A,E),(C,D)$ | $A,B,C,D,E$ |

We use the
[structural rules](../support/repeating_collections_without_arithmetic.md#11-what-we-take-from-the-space-paper)
for identity of Collections. Exchanging two sides, regrouping $[[x,y],[u,v]]$ as
$[[x,u],[y,v]]$ and reducing $[x,x]$ to $x$ all preserve which individuals
occur. Thus support is independent of the writing. No calculation of
contributions is needed.

**Proposition 1.** The supports of permissible questions about $B$ as subject
are exactly the finite groups of existing individuals containing $B$ and at
least two others.

_Proof._
[Participation](../../space/space_from_reason_alone.md#28-participation)
requires three distinct individuals, one from each of three distinct
participants. Each writing finishes. Conversely choose another individual $A$ of
the group. Use $A$ as one alternative and group all the remaining individuals
except $B$ as the other. A single remaining individual works by itself. For
more, pair in one fresh individual at a time. The supports differ at each
pairing. The three participants have disjoint nonempty supports and cover the
group. $\square$

Many different questions can give the same group. Keeping the chair fixed
guarantees that **every group we obtain contains the chair**.
[Universal Similarity](../../space/space_from_reason_alone.md#6-universal-similarity)
gives each permitted question an answer.
[Selection](../../space/space_from_reason_alone.md#25-selection) removes any
priority due to the order of consideration. We used no preference of the chair
in obtaining the group.

### 1.1 The chair alone

With at least two other existing individuals $A,C$ we can even code the smaller
groups. Give $A$ and $C$ the roles of reference objects. Use this convention for
_all_ the groups containing $B$.

1. Start the alternatives at $A$ and $C$.
2. Pair the first with $B$ if the group includes $A$. Pair the second with $B$
   if the group includes $C$.
3. Pair each remaining selected individual other than $B$ into the first
   alternative.

Every pairing is legal by different supports. The chair, $A$ and $C$ still
witness Participation. We can tell the alternatives apart by which reference
they contain. Retain each reference in the decoded group exactly when its
alternative contains the chair. Keep the chair and all the other individuals
appearing. This recovers the group even if the alternatives are reversed.

For instance the first two questions in the table now code $\{B\}$ and
$\{A,B\}$. Their literal supports are unchanged. The convention is a way to read
the questions. In a universe with fewer than three individuals no question could
do this work.

### 1.2 From a question to an infinite family

The
[space paper, §8.2](../../space/space_from_reason_alone.md#82-collections-are-not-a-loophole)
prevents us from filling an office with uncreated points. For the infinite
argument we change what varies. Keep the three individuals and use the
[finite words on two individuals](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list)
to write the alternatives. Start with $(A,C)$ and prepend letters by pairing
with $A$ or $C$. Every such word $U$ contains both and determines its letters by
structural identity. The question $B\,;\,A,U$ is always permissible, with
representatives $B,A,C$.

This lets us use a **word** for the varying group. For example, fix a mark $b$
as the subject of a membership test. One kind of word lists finitely many
additional marks. Another lists finitely many omissions, none equal to $b$. The
first describes a finite group containing $b$. The second describes all marks
except those listed. In both cases retaining $b$ is built into the possible
variations. It is the question's writing that carries this information. Its
three-way answer cannot tell us which word we used.

There is a real step left. In the
[previous interpretation, §5.3](which_parts_of_a_power_set_can_we_recover.md#53-where-does-this-interpretation-stop)
we could already write all these words. Yet there was no **set** of precisely
the groups containing the empty mark. We need a way to give the whole variation
one name that works in every membership test, even after taking further power
sets.

## 2. Let a whole group vary

### 2.1 What we keep

We recall the ingredients of
[Which Parts of a Power Set Can We Recover?](which_parts_of_a_power_set_can_we_recover.md).
An ordinary list consists of ordinary finite lists. Sort the entries and discard
repetitions throughout. Write braces for these lists. Starting with the empty
list $e$, let each next **mark** be the list of all previous marks.

$$
e,\quad \{e\},\quad \{e,\{e\}\},\quad\ldots
$$

We write $i<j$ for earlier in this sequence. Each mark is a finished writing.
The order is an order on these writings, with no order on individual Entities. A
finite bound in a proof can be given by a mark with that many entries.

A template is a variable alone or a finite list of templates in braces,
including the empty list. An **ordinary row** gives all the outputs of a fixed
finite brace template $T(\vec i)$ at marks satisfying a specified order
condition. Every input occurs in the output tree. The condition uses earlier
than, equality, fixed marks, connectives and quantifiers over marks. For example
$\{i,j\}$ with $i<j$ gives all two-member groups of marks.

We use two
[finite tests from §2](which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
Order conditions are decidable by recording the order, ties and gaps up to a
finite bound. A unary condition holds at finitely many marks or at all except
finitely many, with the exceptions computable. Equality of templates on variable
marks is an order condition. The proof treats a mark larger than every brace
size as a separate letter. It works unchanged with an additional formal letter
distinct from all marks and braces.

A finite list of marks $D$ gives a name $L_D$ by the ordinary row of marks
outside $D$. Write $W=L_{\varnothing}$. A set of marks omitting only finitely
many is called **cofinite**. We intend $L_D$ to be the cofinite set omitting
$D$.

### 2.2 The new instruction

We can now vary one whole subset $X$ of the marks at a time. Take finite lists
$I,D$ of marks, disjoint, and make the requirements

$$
I\subseteq X,\qquad X\cap D=\varnothing.
$$

For the chair take $I=\{b\}$ and leave $D$ empty. We also allow both lists
empty. A **group row** has the following instructions.

- Use a finite or cofinite $X$ meeting the requirements. Leave out marks
  themselves and require more than $d$ members for a specified finite bound $d$.
  Marks and smaller groups can be taken care of by ordinary rows.
- Optionally skip finitely many specified cofinite inputs $L_F$.
- Give the output $T(X,q)$, where $q$ is the earliest mark belonging to $X$.
  This is a fixed finite brace template over $X,q$ and fixed ordinary constants.
  The variable $X$ must occur. Use of $q$ is optional.

Each input has a first member since it is nonempty and is given by a finite list
or a finite list of omissions. The simplest template is $X$ itself. Another is
the ordered pair $\langle X,q\rangle$, which will let us choose a member even
when no particular chair was fixed.

A **name** is a finite list of instructions of the following kinds.

- Include an explicit entry, itself a shorter name.
- Include the outputs of an ordinary row or a group row.
- For a shorter name $g$ called an argument, include all subsets of $g$.

Expand any ordinary row with finitely many outputs into explicit entries as in
the previous paper. A name with only explicit entries is **plain**. Otherwise
call it **large**. Require each argument to be large. A **pure** name contains
no large part, even inside its entries. Such a name has an ordinary finite list
as its value.

Everything in a name is finite syntax, using the word construction of §1.2. We
have yet to justify these meanings. In particular we must prove that every
subset of $W$ in the resulting interpretation really is finite or cofinite and
that power instructions miss nothing.

## 3. Testing the reading on finite lists

For each mark $m$ calculate an ordinary finite list $c_m(a)$ for any name $a$,
working from the inner names outwards.

- Include $c_m(x)$ for each explicit entry $x$.
- For an ordinary row take all inputs earlier than $m$. Use the order condition
  in the full order, decided by the finite test.
- For a group row use all sublists $X$ of $m$ meeting the requirements,
  excluding marks **earlier than** $m$ and excluding the listed exceptions in
  the form $m\setminus F$. Take $q$ to be the first entry of $X$ in mark order.
  Evaluate the template.
- For each argument $g$ include all sublists of $c_m(g)$.

List sublists by keeping or dropping each entry. We have
$c_m(L_D)=m\setminus D$. It is essential that the list $m$ itself can serve as a
group input. It stands for $W$. We have excluded all earlier marks and $W$ will
differ from every one of them.

Use **eventually** for all sufficiently late $m$. A finite list of bounds can be
replaced by its latest bound. We will take the eventual answers to membership
and equality. The proof has to give a fixed witness for any failure of
inclusion, since in principle the only failures might keep moving out to the end
of the list.

### 3.1 Large names

**Lemma 1.** For every large $a$, arbitrarily many distinct fixed ordinary
entries eventually occur together in $c_m(a)$. Moreover $c_m(a)$ eventually
differs from every mark earlier than $m$.

_Proof._ An ordinary row supplies any finite number of fixed outputs. A group
row does too. Include the required marks, add as many fresh ones as desired away
from the prohibitions and leave a gap before the last one. These finite nonmarks
eventually avoid the finitely many growing exceptions. Each input occurs in its
output tree, so a finite supply of output trees cannot suffice. For an argument,
take singletons of fixed entries obtained by induction there.

A variable ordinary row includes the last mark before $m$ for all sufficiently
late $m$, since its unary condition is cofinite. No earlier mark contains that
last mark. An ordinary brace row has bounded output size, so among its
infinitely many outputs there is a fixed nonmark. A group row also gives a fixed
nonmark since the tree of a mark contains only marks. An argument supplies the
singleton of a fixed nonempty entry, again a nonmark. This proves the second
assertion. $\square$

Fix a bound $k$. Call an ordinary tree small for this calculation if each node
is an earlier mark or has at most $k$ entries. A nonpure name eventually cannot
give such a tree. Follow its entries to a large part and apply Lemma 1. Sorting
and removing duplicates retains an equal copy. In particular no nonpure name
eventually gives any earlier mark.

**Corollary.** For a large $a$ one of the following holds.

1. Eventually $c_m(a)=m\setminus F$ for a fixed finite list $F$ of marks.
2. A fixed name $v$ eventually gives an entry of $c_m(a)$ outside $m$.

Indeed a power argument, group row or ordinary brace row gives the fixed nonmark
just proved. A nonpure explicit entry or a fixed pure nonmark also gives the
second case. Otherwise only variable ordinary rows and pure mark entries remain,
giving exactly the first case.

### 3.2 Tests on ordinary rows

We will often increase the bound $d$ of a group row to $k\ge d$. Transfer the
sizes $d+1$ through $k$ to ordinary rows. For each size take the increasing
tuple of its members, substitute its list for $X$ and its first member for $q$.
The required and forbidden entries give order tests. To exclude marks ask that
some mark earlier than a listed one is absent. The cofinite exceptions have more
than $k$ members at late cutoffs. Thus the change is exact there. We can keep
finite rows temporarily in this argument, since all their tuples occur by a
fixed cutoff.

**Lemma 2.** For any ordinary template $S(\vec i)$ and fixed name $a$ there is
an order condition for

$$
S(\vec i)\in c_m(a)
$$

correct eventually for **every** tuple below $m$ at once.

_Proof._ Bound the braces of $S$ by $k$ and increase the group row bounds to at
least $k$, transferring the removed sizes. Every output of $S$ is small in the
sense of §3.1. Every remaining group output contains a node $X$ with more than
$k$ entries which is no earlier mark. Nonpure explicit entries are also
excluded.

Compare with pure entries and ordinary rows by the order tests. In a matching
row every input occurs in the output. Thus each is earlier than $m$ once $m$ has
more than $k$ entries. We may quantify over the full order to find a match.

For an argument $g$, test whether the output is a sublist of $c_m(g)$. At a
brace apply induction on $g$ to each child template. At a variable $i$ require
that every $j<i$ pass the membership test for $g$. Every input used is still
below $m$. This completes the induction. $\square$

### 3.3 Tests on whole groups

For $X\subseteq m$ we use two kinds of elementary test. These are

$$
i\in X,\qquad X=m\setminus F
$$

for fixed marks $i$ and finite lists $F$ of marks. We use only finitely many
such tests in any one formula. A unary order condition on the first member $q$
of $X$ is a Boolean combination of these tests. Indeed it is finite or cofinite,
and $q=i$ asks for $i$ and excludes each earlier mark.

**Lemma 3.** Given a name $a$ and template $T(X,q)$, choose $k$ sufficiently
large. For every $X\subseteq m$ with more than $k$ entries which is no earlier
mark, the answer to

$$
T(X,q)\in c_m(a)
$$

is eventually a fixed Boolean combination of the elementary tests, uniformly for
all such $X$ at the cutoff.

_Proof._ Take $k$ bounding every brace size, including expanded constants, all
plain list lengths and group row bounds in the finitely many writings involved.
For each argument $g$ use Lemma 2 to obtain the unary test $i\in c_m(g)$ for
earlier marks. When it is finite let $k$ also bound the number of its solutions.
Transfer smaller sizes to ordinary rows as in §3.2. This creates no brace larger
than $k$.

A subtemplate using only $q$ is covered by Lemma 2 and the unary observation
above. Suppose now $X$ occurs. The nodes with more than $k$ entries that are no
earlier mark are all equal to $X$. Its own entries are earlier marks, and at
least one occurrence of $X$ survives removing repetitions. This gives the
following tests.

**Rows.** An ordinary output cannot match. Two group outputs can match only at
the same $X$. Replace that input throughout by one formal letter. Compare the
two resulting templates on $q$ by the order test of §2.1. The letter cannot
equal any remaining node. The row requirements and exceptions use elementary
tests.

**Explicit entries.** Compare $T(X,q)$ with $c_m(v)$ for the specified entry
$v$. At the bare variable $X$ a plain $v$ is too small. For a large $v$ the
corollary to Lemma 1 gives either failure or the test $X=m\setminus F$. At a
brace a large $v$ is too big. For a plain $v$ match the entries both ways by
descent through the two writings. For any subtemplate without $X$, equality with
$c_m(w)$ is given by Lemma 2 using the plain singleton of $w$ as container.

**Arguments.** At a brace test membership of each child in $c_m(g)$ by induction
on the shorter argument $g$. At the bare variable $X$ every entry must pass the
unary test for $g$. In the finite case there are too few solutions. In the
cofinite case require just the absence of the finitely many exceptions.

Taking the disjunction gives the result. The bounds work throughout the finite
descent, and any larger $k$ works as well. $\square$

### 3.4 Does a failing case have a fixed witness?

**Lemma 4.** On the inputs of Lemma 3, any Boolean combination of elementary
tests either eventually has no solution or eventually has a solution given by
one fixed finite nonmark or one fixed cofinite name $L_F$.

_Proof._ First try the finitely many exceptional inputs $m\setminus F$ mentioned
in the tests. Each contains the last earlier mark at every sufficiently late
cutoff, so it is no earlier mark. Its size grows beyond $k$. Equalities between
such inputs and all required membership answers stabilize by taking $m$ beyond
the finitely many marks mentioned.

Outside these cases, split on presence or absence of the finitely many specified
marks. Every such assignment works on arbitrarily large finite nonmarks. Keep
the prescribed entries, add fresh ones and skip a mark before adding a later
one. The resulting fixed input eventually avoids all the growing exceptions.
Testing the finite assignments exhausts the remaining cases. $\square$

For a witness of this lemma, $q$ too is eventually fixed. Consequently $T(X,q)$
at that witness is given by a fixed name, using plain braces over the finite or
cofinite name and the specified mark.

## 4. Why Power Set still works

**Theorem 1.** For every two names $a,b$, membership and inclusion of $c_m(a)$
in $c_m(b)$ eventually settle. If inclusion fails there is one name $z$ with

$$
c_m(z)\in c_m(a),\qquad c_m(z)\notin c_m(b)
$$

at all sufficiently late cutoffs. All tests use finite writings.

_Proof._ Induct on the two names together, allowing exchange of sides. Calls
involving two names shorten at least one without enlarging the other.

For membership, equality with an explicit entry uses inclusion both ways, and
membership through an argument uses inclusion against that argument. For the
rows together the pure case follows by Lemma 2 on the part of $b$ consisting of
rows. For a nonpure $a$ take a common $k$ as in Lemma 3 and transfer smaller
sizes. Ordinary outputs are small and cannot match $c_m(a)$. For each remaining
group row use the explicit equality test of Lemma 3 against $a$ and apply Lemma
4 to existence of a matching input.

For inclusion check each source of entries of $a$.

- An explicit entry uses the membership result on a shorter name. It serves as
  witness in case of failure.
- For an ordinary row use Lemma 2 on $b$. Ask by the order test whether a
  qualifying tuple fails. A fixed such tuple eventually lies below every cutoff.
  If none exists all outputs are covered.
- For a group row use Lemma 3 on $b$ after transferring smaller sizes to
  ordinary rows. Conjoin the row requirements with failure of the test. Lemma 4
  and the observation following it give the result.

Consider now an argument $g$ of $a$. We must cover **all** sublists of $c_m(g)$.
The old shortcut of asking whether one argument of $b$ covers $g$ is
insufficient. For instance, all groups containing a fixed chair and all groups
omitting it together exhaust the power set.

**Case 1.** Eventually $c_m(g)=m\setminus D$. Split the sublists into three
kinds.

1. An earlier mark $i$ qualifies exactly when no member of $D$ is earlier than
   $i$. Apply Lemma 2 to membership in $b$.
2. Sublists of size at most $k$ are given by increasing tuples avoiding $D$.
   Include the empty tuple. Use Lemma 2 again.
3. For every other sublist apply Lemma 3 to the bare template $X$ with $k$
   chosen for that lemma, requiring avoidance of $D$. Lemma 4 handles failures.

Overlap of the first two tests is harmless. The third includes $m$ itself when
allowed. A failure gives a fixed name, and otherwise all sublists are covered
eventually.

**Case 2.** A fixed name $v$ eventually gives an entry of $c_m(g)$ outside $m$.
If $c_m(g)$ is eventually included in $c_m(h)$ for some argument $h$ of $b$,
that argument covers all the sublists. Otherwise, for each $h$ use induction to
get a fixed entry of $g$ missing from $h$ at all late cutoffs.

Put those witnesses and $v$ into a plain list $z$. Adjoin enough distinct fixed
ordinary entries from Lemma 1 for $g$ to exceed all brace root sizes in the rows
of $b$ and all plain explicit entry lengths there. The result $c_m(z)$ is
eventually a sublist of $c_m(g)$. Its size is bounded, so it cannot equal any
large explicit entry. It is too big for the plain entries or brace outputs. It
has an entry outside $m$, so it cannot be an earlier mark or any bare group
input. And the individual witnesses exclude it from every opposing power. This
finishes Case 2. The corollary to Lemma 1 exhausts the possibilities. $\square$

### 4.1 Reading all the names together

Use eventual equality and direct membership as equality and membership. Equality
permits substitution on both sides of membership by taking a common late cutoff
for the comparisons at issue. Theorem 1 gives

$$
c_m(a)\subseteq c_m(b)\ \text{eventually}
\quad\Longleftrightarrow\quad
\forall z\,(z\in a\Rightarrow z\in b).
$$

For the forward direction use a common bound for the proposed $z$. For the
converse use the fixed witness. This proves Extensionality.

Every subset of $W$ here is finite or cofinite. For a large name use the
corollary to Lemma 1. A plain name has only its explicit entries, which must all
be marks in this case. Conversely the plain lists of marks and the $L_D$ give
all the stated subsets.

Each row contributes exactly the entries specified in §2. For one direction
substitute any fixed legal tuple or finite or cofinite input. Its representative
qualifies at every sufficiently late cutoff, with the correct first member.
Conversely the membership proof uses a fixed matching tuple, one of the smaller
sizes transferred to ordinary rows, or a fixed successful group input from
Lemma 4. Thus no additional value enters a row just because the matching input
could vary with the cutoff. Each argument contributes exactly the subsets of
that argument by the equivalence just proved.

The common rule takes any proposed name, regardless of where it came from. No
single cutoff has to answer all questions correctly.

## 5. The eight fixed axioms

We use the same
[set sentences and choice graph](one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
as in the previous papers. We have proved Extensionality.

**Empty Set, Pairing, Infinity.** Use a plain empty list and a plain list of the
two given entries. The members of $W$ are exactly the marks. The first is empty
and the next after each $i$ has exactly $i$ and the members of $i$ as entries.

**Power Set.** For a large set give the instruction with that one argument. For
a plain set list all the sublists of its entries. Any subset is equal by
Extensionality to the sublist retaining exactly its members. This covers the new
names too. We may iterate the operation to every finished depth.

**Union.** For binary union concatenate the instructions. For the union of all
members take the binary union, starting with $e$, of the following finitely many
contributions.

- Each explicit entry itself.
- Each argument $g$ itself. Every subset contributes only members of $g$, and
  $g$ is a subset of itself.
- For a variable ordinary row take $W$, since its marks are unbounded. For a
  brace ordinary row take a row for each child and quantify out the inputs no
  longer occurring.
- For a bare group row take $L_D$. Every allowed mark occurs in some finite
  qualifying nonmark by adjoining fresh entries and leaving a gap.
- For a brace group row take a row for each child still containing $X$, with the
  same requirements. For any child using only $q$ and constants, use an ordinary
  row at the possible first marks. These are precisely the $q$ outside $D$ no
  later than any required mark in $I$. Indeed, include $q$ and the required
  marks, then complete with sufficient later entries and a gap. A constant child
  needs just one explicit entry.

**Foundation.** Consider any property invariant under equality which follows at
a set if it holds at all its members. It holds first at every ordinary list by
induction. It therefore holds at every subset of $W$, and then at every brace
expression over these inputs. Thus it holds at all row outputs.

Induct on the name $a$ to prove the property at every $x\subseteq a$. Each
member of $x$ is either an explicit entry of $a$, a row output, or a subset of
an argument. For an explicit entry apply induction to its inclusion in itself.
For a subset of an argument apply induction at that argument. This proves the
assertion at $x$ and in particular at $a$. If a nonempty set had no member
disjoint from it, being outside that set would pass this induction step, making
it empty. This proves Foundation by classical reasoning.

**Choice.** Suppose every member of a family is nonempty. There can be no power
argument, which would contribute $e$. We construct a graph. Use the ordered pair
$\langle x,y\rangle=\{\{x\},\{x,y\}\}$. The common member of its members
determines $x$. Any other member of their union determines $y$, with $y=x$ if
there is none.

Take a common bound $k$ as in Lemma 3 and transfer smaller sizes. We serve the
group rows first, the ordinary rows next and any remaining explicit entries
last.

For a group row, the input $X$ is recoverable from the output by the node test
of Lemma 3. Here use a node with more than $k$ members that is no mark, allowing
a cofinite $X$. Equivalently use the test on any sufficiently late cutoff for
the two fixed outputs being compared. Different rows can serve the same input to
the choice function only when they use this same $X$ and their templates agree.
That agreement is a unary order test on $q$. Retain an output only at the first
row serving it.

This restriction can itself be written. Split on the finitely many marks tested
for presence and on equality to each of the finitely many exceptional cofinite
inputs. Outside the exceptions each successful case gives one group row with
extra required or forbidden marks and the exceptions skipped. Each successful
exception gives one explicit output. For a bare template choose $q$ and for a
brace choose the first written child $U$. In either case the graph entry

$$
\langle T(X,q),U(X,q)\rangle
$$

with $U=q$ in the bare case is again a template containing $X$. Use this
template on the retained cases.

No ordinary row now overlaps these group rows. Its nodes are marks or have at
most $k$ entries. Among ordinary rows keep the first row producing the value and
the lexicographically first qualifying tuple there. These are order conditions
by the template test. There are only finitely many tuples at any one output
because all inputs occur in its finite tree. Choose $e$ for a nonempty mark or
the first written child of a brace. The graph template again retains every
input.

Finally keep one occurrence of each explicit value still unserved, using Theorem
1 to test membership in the original rows and equality. For each choose a member
from an explicit entry, a qualifying row output or the empty set from a power
instruction. Ordinary rows with outputs have a tuple found by searching finite
prefixes. For group rows the finite construction with a gap suffices. Include
the resulting graph entries explicitly.

The graph has exactly the required domain and one allowed value at each input.
The priority among writings exhibits one function. It places no priority on the
Observer's comparisons and uses no external choice principle. In particular one
graph chooses a mark from **every nonempty subset of $W$** once we form that
family below.

## 6. What did fixing the chair accomplish?

Put $p=\mathcal P(W)$.

### 6.1 The family that was missing

For **any** $b\in W$ form a name $H_b$ with two rows.

1. Take the ordinary row of marks $i$ later than $b$.
2. Take the group row with output $X$, required list $\{b\}$, no forbidden
   marks, no exceptions and bound zero.

For every name $x$ we now have

$$
x\in H_b\quad\Longleftrightarrow\quad x\subseteq W\ \land\ b\in x.
$$

Indeed the marks containing $b$ are exactly the later ones, and every other
qualifying subset is a nonempty nonmark. This includes $W$ itself. With $b=e$
this solves the
[empty set question](which_parts_of_a_power_set_can_we_recover.md#53-where-does-this-interpretation-stop).
With any $b$ it also gives the graph constantly choosing $b$ on $H_b$ by using
$\langle i,b\rangle$ and $\langle X,b\rangle$ in the rows.

We can impose any finite list of positive and negative requirements in the same
way, adjusting the test on marks. Inconsistent requirements give $e$. With no
requirements, omitting just the empty mark from the ordinary row gives the
family of all nonempty subsets. Thus the groups belonging to at least one $H_b$
form a set. We have yet to collect the families $H_b$ themselves.

### 6.2 A full description inside $p$

**Theorem 2.** A family of the available subsets of $W$ has a name exactly when
for some finite bound $k$ it can be specified as follows.

1. On marks use an order condition.
2. On nonmarks of each size at most $k$ use an order condition on the increasing
   tuple of entries.
3. On all remaining subsets use a Boolean combination of tests $i\in X$ and
   $X=L_F$, for finitely many fixed marks $i$ and finite lists $F$.

In fact, for every name $a$ the test $X\in a$ on $X\subseteq W$ has this form,
even if $a$ contains other objects too.

_Proof._ Apply Lemma 3 to the bare variable and $a$, obtaining $k$. For the
first two parts use Lemma 2, including the test that the specified tuple gives a
nonmark. Each fixed input in the last part is represented eventually by itself
if finite and by $m\setminus D$ if cofinite with omissions $D$. It has more than
$k$ entries at late cutoffs and is no earlier mark. Each elementary test agrees
eventually with its stated reading since distinct cofinite lists of omissions
differ at a fixed mark. Theorem 1 gives actual membership in all three parts.

Conversely use ordinary rows for the first two parts. For the third, check the
finitely many exceptional cofinite inputs separately and include the successful
ones explicitly. Outside them split on presence of the finitely many specified
marks. Each successful assignment is a bare group row, skipping the exceptions.
$\square$

**Consequences.** We can take complements relative to $p$ and arbitrary finite
Boolean combinations of the indicated families. When combining bounds, tests on
whole groups restrict to order tests on each extra fixed size. In particular the
omitted-chair family and $H_b$ really are complementary parts of the same $p$.

We have **every instance of quantifier-free Separation on $p$ with parameters**
in the language of equality and membership. For $x\in a$ use the last assertion
of the theorem. For $a\in x$ the answer is always no unless $a$ is a mark, in
which case use $H_a$. For $x=a$ use the singleton of $a$ if $a\subseteq W$, and
otherwise the empty list. The remaining atomic questions have constant answers,
including $x\in x$ by Foundation. Use the Boolean operations for the
connectives. The same proof works on any named subfamily of $p$ by intersection.

### 6.3 Two requests that still fail

**Separation.** On $p$ ask whether a candidate has a last member in mark order.

$$
\exists i\in X\ \forall j\in X\ (j=i\ \lor\ j\in i).
$$

This is a bounded formula. It holds exactly for the nonempty finite subsets.
Suppose Theorem 2 gave a name. Beyond its bound take a finite nonmark containing
none of the finitely many marks tested. Also take a cofinite set omitting those
marks and differing from all the specified cofinite exceptions. To obtain it
omit one additional mark later than every omission mentioned in any exception.
Both candidates give the same answers in part 3. Just the first has a last
member. This contradiction excludes the proposed name.

**Replacement.** For each $b\in W$ we have precisely one $H_b$ by §6.1 and
Extensionality. These sets are distinct since the singleton of $b$ belongs to
$H_b$ and to no other $H_c$ with $c\in W$. Each $H_b$ is infinite, since it
includes all later marks. Each has a nonmark member, for instance a finite set
of marks including $b$ with a gap before its last entry. Thus $H_b$ is never a
subset of $W$.

Suppose a single name collected exactly these families. It could have no power
argument because that would contribute $e$. Ordinary outputs and brace outputs
are finite, and bare group outputs are subsets of $W$. Only the finitely many
explicit entries remain. They cannot cover all the $H_b$.

Replacement on $W$ with the defining formula in §6.1 demands exactly this name.
So does bounded Separation on $\mathcal P(p)$. For a candidate $Y$ in that power
set, ask

$$
\exists b\in W\ \forall X\in p\ (X\in Y\ \longleftrightarrow\ b\in X).
$$

Since $Y\subseteq p$, this identifies precisely the $H_b$. The difference
between **fix any chair** and **collect the families for all chairs** thus
survives the construction. This is a limitation of these names. Other
interpretations of the space axioms remain open.

## 7. Returning from an arbitrary finite calculation

The
[earlier substitution argument](one_power_set_for_all_the_trials.md#53-what-is-left-of-the-earlier-dependence-condition)
needs one additional fact. We must represent finitely many specified values by
ordinary lists, then translate **any** ordinary lists back while preserving the
membership and equality questions.

**Theorem 3.** For any finite list of names there is a mark $m$ and a
translation $J$ on ordinary lists such that

$$
\begin{aligned}
J(c_m(a))&=a &&\text{for every specified name},\\
J(u)=J(v)&\ \Longleftrightarrow\ u=v &&\text{for all ordinary lists},\\
J(u)\in J(v)&\ \Longleftrightarrow\ u\in v &&\text{for all ordinary lists}.
\end{aligned}
$$

_Proof._ Add $W$, close under explicit entries and arguments, and add **every
cofinite exception** $L_F$ in the specified group rows. These extra names have
only ordinary rows. Take a late cutoff giving correct membership, equality and
inclusion on this finite list. Choose it beyond all required, forbidden and
omitted marks, satisfying also Lemma 1 and its corollary for the large names on
the list. Take all their results larger than every specified brace size and row
bound, including the sizes in expanded constants. Require $m$ itself to exceed
the same bounds.

Reserve $c_m(a)$ for each large $a$ on this list. Choose the first writing for
equivalent reservations. On a reserved input $J$ gives the specified name.
Otherwise give the plain list of the translations of the entries. No specified
plain name gives a reserved input by the comparison on the list. Thus we recover
every specified name by induction on plain entries. Two reserved inputs agree
exactly when their outputs agree. A reserved input has large output and an
unreserved one plain output. For two unreserved inputs match their entries both
ways by induction. This proves injectivity.

The marks earlier than $m$ are fixed since no such mark is reserved by Lemma 1.
Only these inputs translate to marks. Indeed, if an output is a mark the input
is unreserved, and all its entries translate to marks. By induction the entries
are unchanged earlier marks. So the input is the very same mark. It cannot be
$m$, reserved for $W$, or any later mark, which would have $m$ as an entry.

We next prove

$$
J(u)\subseteq W\quad\Longleftrightarrow\quad u\subseteq m.
$$

For a reserved input this is the finite agreement with $W$. For an unreserved
input it follows from the preceding assertion about marks. In particular on
sublists of $m$ an unreserved input stays fixed. A reserved one gives a cofinite
result with precisely the earlier entries on the input list, by the corollary to
Lemma 1 and our choice of cutoff.

Thus for any specified group row the test on an ordinary input $u$ at the cutoff
agrees with the test on $J(u)$ in the interpretation. The size bound agrees even
at a reservation by our choice of $m$. The mark exclusion agrees by the
statement about marks. Required and forbidden positions have the same answers,
and equality to a cofinite exception agrees by its reservation and injectivity.
For qualifying inputs the earliest member agrees too, since there is a member
below $m$ and all members below $m$ agree.

Consequently $J(v)$ occurs as an output of a specified group row exactly when
$v$ occurs in the cutoff row. In the forward translation of a template, all
braces above the variable are too small to have reserved inputs. They translate
entry by entry. Conversely if $J(v)$ equals such a template output, descend
through its finite braces to an occurrence of $X$. Above it every output has a
plain preimage since a reserved output is too large. Hence $X$ itself has a
preimage $u$. The preceding test shows it qualifies. Translating the template at
$u$ now gives $J(v)$, so by injectivity its value at the cutoff is $v$. Repeated
occurrences cause no ambiguity.

For an ordinary row, every output below the cutoff is fixed by $J$. Its nodes
are earlier marks or bounded braces. Conversely all variable values in an output
occur in its tree. If that output equals $J(v)$, descend through the bounded
braces as above. Every variable value must therefore be a mark in the image,
hence earlier than $m$. Injectivity gives the required match.

Finally prove together for every specified large $a$

$$
\begin{aligned}
J(u)\subseteq a&\ \Longleftrightarrow\ u\subseteq c_m(a),\\
J(u)\in a&\ \Longleftrightarrow\ u\in c_m(a).
\end{aligned}
$$

Induct on $u$. Inclusion on a reservation is the finite agreement. On other
inputs use membership at their smaller entries. For membership use recovery and
injectivity at explicit entries, the row checks above, and inclusion just proved
at this same input for each argument. This gives the required membership result
on reserved containers. Plain translation and injectivity give it on the rest.
$\square$

The earlier transfer therefore still applies with its stated restriction on
dependencies. A proposed finite membership cycle is excluded by Theorem 1 at a
common late cutoff.

These are written proofs. We used structural identity, induction on finite
writings and ordinary logic including classical cases. The mathematical
interpretation uses no arithmetic version of Equal Contribution, external choice
principle or assumed set universe. The contribution of the chair example is the
instruction to keep one participant fixed while varying the whole group. The
proofs above justify making that variation a set for this interpretation. The
existence of an answer to every permissible Similarity question alone would
leave that step open.
