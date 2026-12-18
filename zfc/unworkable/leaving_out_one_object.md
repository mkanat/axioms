# Leaving Out One Object

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Consider the desk and lamp together. Compare them to everything else in the room
except the chair. Now vary which object we leave out.

We give one interpretation on finite Collection writings with an infinite set
$W$. As $b$ ranges over $W$ we collect all the sets $W$ with $b$ omitted, all
the power sets of those results, and all the families of subsets of $W$
containing $b$. The last of these was a missing instance of Replacement in
[Every Group Containing the Chair](every_group_containing_the_chair.md#63-two-requests-that-still-fail).

The proof uses a different finite range for omissions than for the objects we
can test. We prove the eight fixed axioms, retain the finite transfer property
and identify a limitation already at two omissions.

## 1. The desk and the lamp

Let $D$ be the desk and $L$ the lamp. For each other object $X$ ask whether
$(D,L)$ is more similar to $D$ or to $X$, allowing a tie.
[Participation](../../space/space_from_reason_alone.md#28-participation) permits
the question. Take $L$ from the subject, $D$ from the first alternative and $X$
from the second.

Now leave the chair out of the questions. We can tell this restriction from the
one that leaves the bookshelf out by asking which list of questions includes the
question about the chair. We need no assumption about how similar the objects
actually are. In particular, exchanging the chair and bookshelf in a writing
need not preserve the answer.

Two features matter. The comparison has a fixed part, and a single varying
position tells us which question to omit. The chair is still there. We can use
it in a question about the restriction itself.

For a mathematical reading keep the stock of individuals finite. As in the
[word construction](every_group_containing_the_chair.md#12-from-a-question-to-an-infinite-family),
with a third individual $A$ we can use a word on $L,A$ as $X$. These are
permissible questions too. The word always contains $A$ and its structural
identity determines the word. We can use the words for the candidate positions
without postulating infinitely many actual objects.

### 1.1 Three uses of a position

Let $W$ consist of the marks of the preceding paper. The first mark is the empty
list $e$. Each next mark is the list of the earlier marks. These lists are
finite, with order of storage ignored and duplicates removed. Write $i<j$ for
earlier. We use marks as positions. The ordering comes from the writings alone.

Write $p$ for the power set of $W$ in the proposed interpretation. For each
position $i$ we want

$$
\begin{aligned}
D_i &= W\setminus\{i\},\\
N_i &= \{X\in p:i\notin X\}=\mathcal P(D_i),\\
H_i &= \{X\in p:i\in X\}.
\end{aligned}
$$

Here $D_i$ denotes a deletion, and the desk no longer occurs in the notation.
For any specified $i$ the previous paper gives all three. Now we want the three
**ranges** as sets as well.

Even the first range was missing. By
[the previous classification](every_group_containing_the_chair.md#62-a-full-description-inside-p),
on cofinite inputs a name for a family inside $p$ could use only finitely many
tests of individual positions and finitely many exceptional cofinite inputs.
Choose different $i,j$ later than all positions tested or omitted by the
exceptions. Deleting $i$ and deleting both $i,j$ give identical answers to those
tests. Just the first should belong to the range of $D$.

### 1.2 Why a single cutoff gives a wrong answer

Suppose we use all the marks earlier than $m$ for a finite calculation. Their
list is $m$. Let $t$ be the last of them.

- Omitting $t$ from $m$ gives $t$ itself. Our finite range of deletions would
  share a member with $m$. In the intended interpretation a deletion is infinite
  and no mark is.
- Every sublist of $m$ containing $t$ fails to be an earlier mark. But every
  $H_i$ should contain a mark, the successor of $i$.

Both defects have the same cause. We used the last position as a parameter while
leaving no room to test its consequences.

Use two marks $n,m$. For the new ranges take indices $i<n$. Use all positions
below $m$ to test the results, taking $m$ sufficiently late for the chosen $n$.
Every fixed index eventually occurs. One needs to check the new boundary at $n$
too. In particular, every time we test a position $i<n$ against the other
indices we must show that we have enough of them.

## 2. The writings and their finite readings

We keep the
[ordinary rows, group rows and power instructions](every_group_containing_the_chair.md#2-let-a-whole-group-vary)
with the changes specified here. All of them use finite lists of instructions
encoded by the words of §1. No range of outputs is assumed to exist as a set.

An **ordinary row** supplies the outputs of a finite brace template on mark
variables under an order condition. A template is a variable or a finite list of
templates. Every input must occur in the output tree. Conditions use order,
equality, fixed marks, ordinary connectives and quantifiers over marks. We use
the
[finite order and template tests](which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
In particular we can decide these conditions, and a condition on one variable
holds at a finite or cofinite list of positions with computable exceptions.
Cofinite means that only finitely many positions are missing. Write $L_F$ for
the ordinary row of marks omitting the finite list $F$, so $W=L_{\varnothing}$.

An **index row** has one mark variable $i$ subject to an order condition. Its
output is a finite brace template in

$$
i,\quad D_i,\quad N_i,\quad H_i
$$

with at least one of the last three occurring. As in ordinary rows we allow
fixed ordinary finite lists as constants. For example, the template
$\{D_i,H_i\}$ groups the deletion with the family that would be lost by that
deletion. The leaves with subscripts have the literal finite readings below.
They will also have separate names with the same meanings at any fixed index.

A **group row** uses as variable a finite or cofinite subset $X$ of the marks,
with the following restrictions.

- Exclude marks and **exclude the single deletions** $D_i$. These have their own
  rows. Require more than a stated finite number of members.
- Require or forbid finitely many positions, with no conflict. We may also
  exclude finitely many specified cofinite inputs $L_F$.

The output is a finite brace template $T(X,q)$ where $X$ must occur and $q$ is
the earliest element of $X$. This exists since $e$ was excluded and every input
is specified by finite entries or omissions. We allow fixed ordinary constants
here too.

A name combines finitely many rows, explicit entries and arguments. Entries and
arguments are shorter names. Expand finite ordinary and index rows into explicit
outputs, using the fixed names below. Call a name with only explicit entries
**plain**. Otherwise it is **large**. Each argument must be large. A **pure**
name contains no large part anywhere. Use its ordinary list as its value.

### 2.1 Finite calculation

Write $c(a)$ for $c_{n,m}(a)$, an ordinary finite list. Include the results for
explicit entries and every sublist of the result for each argument. List
sublists by keeping or dropping each entry. Use the following readings of rows.

- In ordinary rows use positions below $m$. Evaluate all order conditions in the
  full order by the finite tests.
- In index rows use positions below $n$. Write $d_i=m\setminus\{i\}$. Use $d_i$
  for $D_i$ and use $n_i,h_i$ for the lists of sublists of $m$ omitting or
  containing $i$ respectively.
- In group rows use sublists $X$ of $m$, excluding earlier marks **and exactly
  the deletions $d_i$ for $i<n$**. Apply the size and position requirements.
  Exclude each specified exception in the form $m\setminus F$. The list $m$
  itself can represent $W$.

Thus the deletion of a position between $n$ and $m$ can still occur, through the
ordinary or group part of the calculation. No such fixed position stays between
the cutoffs.

For any fixed $i$ use $L_{\{i\}}$ for $D_i$ and its power instruction for $N_i$.
To name $H_i$ take the ordinary row of marks later than $i$, the group row with
output $X$ requiring $i$ and size above zero, and the index row $D_j$ for
$j\ne i$. For $i<n$ these give precisely $d_i,n_i,h_i$ as soon as there is a
position between $n$ and $m$. These fixed names require only the deletion leaf
in an index row. Thus using them for finite outputs involves no circular
expansion.

More generally we retain the earlier group instructions. To allow the deletions
again, add the index row of the qualifying $D_i$ with the required template. The
first member of $D_i$ is $e$ unless $i=e$, when it is the next mark. Split these
two cases. The other restrictions on $D_i$ are order conditions. At sufficiently
late cutoffs this restores precisely the earlier calculation.

## 3. A uniform test on positions

Use **eventually** to mean

$$
\text{for all sufficiently late }n,\quad
\text{for all sufficiently late }m\text{ depending on }n.
$$

We take $m$ at least two successors past $n$. Finite conjunctions of eventual
assertions are eventual by taking the latest bounds, first for $n$, then for
$m$. An assertion **uniform for $i<n$** must work at the same cutoffs for every
such $i$.

### 3.1 Recognizing the three rows

Fix a bound $k$ on brace sizes, expanding ordinary constants. In group rows we
may increase the lower size threshold to $k$ if it was smaller. As in
[the earlier calculation](every_group_containing_the_chair.md#32-tests-on-ordinary-rows)
give each removed size its own ordinary row on an increasing tuple of members.
The first one gives $q$. The excluded deletions and cofinite exceptions are
eventually larger than $k$.

Look down each output tree. On each branch stop at the **first** node that has
more than $k$ entries and is no mark earlier than $m$.

- An ordinary output has no stopping node.
- For a group output the stopping nodes all equal $X$, a sublist of $m$ distinct
  from every $d_i$ at $i<n$.
- For an index output the stopping nodes are the subscripted leaves. All are
  large enough eventually, uniformly for $i<n$. The list $d_i$ contains the last
  mark below $m$ and so is no earlier mark. Both $h_i,n_i$ contain a sublist of
  $m$ that is no earlier mark, for instance $m$ in the first case and $d_i$ in
  the second. Neither is a sublist of $m$.

At least one stopping node survives removal of repetitions in each of the last
two cases. We stop at the first such node because, for example, a deletion may
be **inside** $h_i$. The three sorts of outputs therefore do not overlap after
the size adjustment.

The leaves $d_i$ determine $i$ by the omission. The lists $h_i,n_i$ are
distinguished by absence or presence of $e$. For a mark $j<m$, the singleton
$\{j\}$ belongs to $h_i$ exactly when $j=i$ and to $n_i$ exactly when $j\ne i$.
Thus each leaf determines its kind and index. Two index outputs can agree only
at the same index. To compare there replace the three kinds of stopping nodes by
three distinct letters. Equality of the remaining templates is an order
condition on $i$, by the ordinary template test. The letters cannot equal any of
the other parts at which we are comparing.

### 3.2 What survives from the earlier tests?

Here are the forms of the
[earlier lemmas](every_group_containing_the_chair.md#3-testing-the-reading-on-finite-lists)
we need, with the changes in their proofs.

**Lemma 1.** Each large name supplies arbitrarily many fixed named entries whose
results eventually occur together and are pairwise distinct. Its calculation is
eventually no earlier mark. Either it eventually gives $m\setminus F$ for a
fixed finite $F$, or a fixed name gives an entry eventually outside $m$.

_Proof._ For an infinite index row take any desired finite number of qualifying
indices and the fixed names for their outputs. Section 3.1 proves distinctness
and each output has a node that is no earlier mark. Thus the output lies outside
$m$. These entries can themselves be infinite in the interpretation. This is why
we allow fixed **names** here.

For ordinary and group rows the old proof still works. A variable ordinary row
contains all sufficiently late marks below $m$, including the last one. A brace
ordinary row supplies a fixed nonmark by bounded size and infinitely many
outputs. For a group row vary large finite nonmarks satisfying its restrictions.
Leave a gap before the last entry. Any fixed finite input eventually avoids all
the growing deletions. For an argument take singletons of the fixed named
entries obtained by induction. A singleton of a nonempty entry is no mark.

Consequently a nonpure name cannot give an earlier mark, by descent to a large
part. For the last assertion only variable ordinary rows and pure mark entries
can occur without supplying a witness outside $m$. In that case the unary order
test gives the finite omissions. $\square$

**Lemma 2.** For a fixed name $a$ we have these two uniform tests.

1. For an ordinary template $S(\vec j)$, membership in $c(a)$ is eventually an
   order condition for all inputs below $m$.
2. For a template $T(X,q)$ on group inputs larger than a sufficiently large $k$,
   membership in $c(a)$ is eventually a Boolean combination of the tests
   $r\in X$ and $X=m\setminus F$ for finitely many fixed $r,F$. This applies to
   every sublist $X$ of that size except earlier marks and the $d_i$ for $i<n$.

_Proof._ Use
[Lemmas 2 and 3 of the chair paper](every_group_containing_the_chair.md#32-tests-on-ordinary-rows).
Here are the details that matter for uniformity. An ordinary template can match
no index output by §3.1. A nonpure explicit entry is also impossible since at a
large part it exceeds every fixed brace bound and is no earlier mark. Compare
with other ordinary outputs by order conditions, moving the bounded group sizes
to ordinary rows. Against a power instruction test each child recursively, or
for a mark $j$ every mark earlier than $j$. This proves part 1.

For part 2, a group template containing $X$ cannot match an index output or an
ordinary output after the size adjustment. Against another group row the input
must agree, leaving the finite requirements and a unary condition on $q$. A
unary order test on $q$ is finite or cofinite and $q=r$ requires $r$ present
with all earlier marks absent. For equality against an explicit entry descend
through bounded braces, matching children both ways. At $X$ use Lemma 1 for a
large entry, and a plain entry is too small. At a subtemplate omitting $X$ use
part 1 with a singleton container.

For inclusion of the output in an argument use membership recursively on the
children of a brace. At $X$ itself ask whether every position in $X$ passes the
argument's mark test. Increase $k$ beyond the sizes of all finite such tests in
the given writings. These then fail to cover $X$, and cofinite tests require
only finitely many absences. These steps descend through the arguments.
$\square$

### 3.3 How far must the indices go?

At an input $m\setminus F$ the position tests in Lemma 2 read off the omissions
in $F$ once $m$ exceeds all positions mentioned. Equality to $m\setminus G$ then
means $F=G$. For a singleton $F$ we must use the deletion test below because the
input falls outside part 2.

For arbitrary inputs of part 2, to test existence under any Boolean combination
of the stated conditions first try the finitely many exceptional $m\setminus F$,
omitting the single deletions. Outside these exceptions every assignment of
finitely many present and absent positions occurs at an arbitrarily large fixed
finite nonmark. Thus a positive existential answer gives a fixed finite or
cofinite witness. The same method decides existence with the extra requirement
$i\in X$ or $i\notin X$, uniformly for $i<n$. On an exception this just tests
$i\notin F$ or $i\in F$. Outside the exceptions the requirement must agree with
the fixed assignment if $i$ was mentioned. Otherwise it is free. For each $i<n$
any required finite witness can be included by taking $m$ sufficiently late
after $n$.

There are two different rules for quantified positions.

- With a fixed order formula in $i$ and a tuple of other marks, testing for a
  qualifying tuple below $m$ agrees eventually with testing the full order,
  uniformly for $i<n$. For a given $n$ there are only finitely many such $i$.
  Use the order decision and, for each yes, search for one tuple. Take $m$
  beyond their entries.
- For another **index** $j<n$ this argument would be wrong. For example $j>i$
  can fail to have a solution below $n$ at its last position. We will only need
  $j=i$ or $j\ne i$ together with a fixed unary condition on $j$. Equality is
  immediate. For inequality the qualifying list is empty, has a unique member,
  or has at least two. As soon as $n$ includes the unique member or two
  witnesses, the answer is correct for all $i<n$ simultaneously.

### 3.4 Comparing with the varying leaves

**Lemma 3.** For each fixed $a$, inclusion in either direction between $c(a)$
and each of $d_i,n_i,h_i$ is eventually an order condition on $i$, uniform for
$i<n$. The same holds for membership of any index template in $c(a)$.

_Proof._ We give the tests in the order in which they can be proved.

**Deletions.** For $d_i\subseteq c(a)$ ask whether every earlier mark other than
$i$ belongs to $c(a)$. Use Lemma 2 and §3.3. For $c(a)\subseteq d_i$ first test
$c(a)\subseteq m$. Lemma 1 handles large names. For a plain name this requires
every explicit entry to be a pure mark. Now require $i\notin c(a)$.

We also obtain the membership test for $d_j\in c(a)$. Explicit entries use the
two inclusions. The only possible row match is another bare deletion at $j$, by
§3.1. In particular a brace is too small. At a power instruction use deletion
inclusion against its argument.

**From a family into $c(a)$.** To test $h_i\subseteq c(a)$ look for a sublist of
$m$ containing $i$ and missing from $c(a)$. For $n_i$ seek one omitting $i$.
Split the trials as follows.

1. For a mark $j<m$ inclusion of $i$ means $i<j$. For a bounded sublist use the
   increasing tuple of entries and test for occurrence of $i$. Lemma 2 and the
   first rule of §3.3 apply.
2. For $d_j$ with $j<n$, inclusion of $i$ means exactly $j\ne i$. Apply the
   membership test just obtained and the second rule of §3.3.
3. All remaining sublists beyond the bound of Lemma 2 use its second part and
   the extra position test in §3.3.

This covers every trial, including a deletion at a position beyond the index
range. Such a sublist was left in the ordinary or group case.

**From $c(a)$ into a family.** Every entry must be a sublist of $m$ and meet the
presence or absence requirement at $i$.

- For explicit entries test containment in $m$ as above, then test $i$ by
  Lemma 2.
- For an ordinary output, being a sublist of $m$ is an order test. A mark always
  qualifies. At a brace each child must equal an earlier mark, tested by the
  ordinary template comparison. For large $m$ a child which is a mark already
  lies below $m$ since it is either an input or of bounded size. Test presence
  of $i$ by membership in the template. Use the first rule of §3.3 for any
  counterexample.
- For a group row only a bare $X$ can be a sublist of $m$. A brace above $X$ has
  a descendant which is no earlier mark, whereas every proper descendant of a
  sublist of $m$ is an earlier mark. For the bare case test for a violating
  input by §3.3 after moving bounded sizes to ordinary rows.
- For an index row only a bare $d_j$ qualifies. Check its condition together
  with $j=i$ or $j\ne i$ by the second rule of §3.3.
- A power instruction fails for $h_i$ since it contributes $e$. For $n_i$ it
  passes exactly when its argument is included in $d_i$, since the argument
  itself is among its sublists.

This establishes all six inclusions.

**Index templates.** To test equality of an index output with a fixed entry, at
a subscripted leaf use the corresponding two inclusions. At a brace compare
against a plain entry by matching children in both directions. A large entry is
eventually too big. For parts using only $i$ use Lemma 2 with a singleton
container.

We now test membership. Explicit entries use this equality procedure. Rows use
the same-index template test of §3.1 after moving bounded group sizes. For a
power instruction, at a leaf use the inclusion already proved against the
argument. At a brace apply the membership test to each child with the shorter
argument as container. This completes the finite descent. $\square$

The uniformity for $i<n$ is important. Proving a result separately at each fixed
index would have allowed a failed test to follow the last index forever.

## 4. Inclusion in the full interpretation

**Theorem 1.** For any two fixed names, membership and inclusion of their
calculated lists stabilize. If inclusion fails, one fixed name eventually gives
an entry in the first result missing from the second.

_Proof._ Induct on the two names together, permitting exchange of sides. A
recursive call on two names shortens at least one without enlarging the other.

For membership in a name, use mutual inclusion against explicit entries and
inclusion against power arguments. For rows use the following.

- A pure candidate in the ordinary rows uses Lemma 2. A nonpure one has a large
  part and eventually cannot match an ordinary output.
- For group rows transfer the smaller sizes to ordinary rows. The explicit
  equality test of Lemma 2 followed by §3.3 decides existence of a match, with a
  fixed witness if successful.
- For index rows use the explicit equality test of Lemma 3. A satisfying index
  in the full order is eventually below $n$.

For inclusion in a target, a failed explicit entry test gives that entry. For
ordinary, group and index rows use Lemmas 2 and 3 to test for a missing output.
A successful search gives respectively a fixed tuple, a fixed finite or cofinite
input, or a fixed index by §3.3. Each gives a fixed name for the missing output.
For a cofinite input the first member too is eventually fixed.

It remains to cover all sublists contributed by a power argument $g$.

**If $c(g)$ eventually equals $m\setminus F$**, test the sublists in the same
three parts as in Lemma 3, requiring avoidance of $F$. For a deletion $d_j$ this
is just $F\subseteq\{j\}$. The ordinary and group cases use Lemma 2. Any failure
again gives a fixed name.

**Otherwise**, Lemma 1 supplies a named entry of $g$ outside $m$ eventually. If
some opposing power argument covers $g$ by inclusion, all sublists are covered.
If none does, use induction to get one fixed witness of failure per opposing
argument. Make a plain list of these witnesses and the entry outside $m$. Adjoin
enough of the distinct named entries of Lemma 1 for $g$ to exceed every opposing
brace root size and plain explicit entry length.

Eventually this fixed list is a sublist of $c(g)$. Its bounded size excludes
every large explicit entry and every bare subscripted leaf. It exceeds the other
fixed bounds. Its entry outside $m$ excludes an earlier mark and a bare group
input. The individual witnesses exclude all opposing powers. This completes the
proof. $\square$

As before, take eventual equality and direct membership. A common bound for the
finitely many relevant comparisons gives substitution. The fixed witness gives
the converse in

$$
c(a)\subseteq c(b)\ \text{eventually}
\quad\Longleftrightarrow\quad
\forall z\,(z\in a\Rightarrow z\in b).
$$

For the forward direction take the bound separately at each trial $z$. This
proves Extensionality. Lemma 1 now shows that a large name is infinite. The
subsets of $W$ are precisely the finite and cofinite lists of marks, by Lemma 1
for large names and the explicit entries for plain names.

Every fixed legal row input gives its specified output, by taking late cutoffs.
Conversely the membership proof found fixed matches. Thus all row instructions
have exactly their stated meanings. For a power instruction this follows from
the displayed equivalence. In particular $D_i,N_i,H_i$ of §2 have exactly the
meanings in §1.1.

### 4.1 The first power set

For any fixed $a$, membership of $X\subseteq W$ in $a$ has the following
description for a sufficiently large bound $k$.

1. On marks and on nonmarks of each size at most $k$, use order conditions on
   the mark or the increasing tuple of entries, by Lemma 2.
2. On single deletions $D_i$, use an order condition on $i$ by Lemma 3.
3. On the remaining inputs use Boolean combinations of finitely many tests
   $r\in X$ and $X=L_F$ by Lemma 2.

Conversely each such test gives a family in $p$'s power set. Use ordinary rows
for the first part, with the tuple cases restricted to nonmarks. Use an index
row for the second. In the third handle the successful exceptional inputs
explicitly. Outside the exceptions split on presence or absence of the finitely
many specified marks and use bare group rows. This gives the exact
classification, including relative complements and all quantifier-free
Separation on $p$ with parameters by the
[same atomic tests](every_group_containing_the_chair.md#62-a-full-description-inside-p).

## 5. Which set operations hold?

**Theorem 2.** All eight fixed axioms of the
[set theory checker](one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
hold together. One interpretation also contains the three ranges

$$
\{D_i:i\in W\},\quad\{N_i:i\in W\},\quad\{H_i:i\in W\}
$$

and the graphs sending $i$ to each of these values.

_Proof._ Use the three bare index rows for the ranges, and the templates
$\langle i,D_i\rangle$, $\langle i,N_i\rangle$ and $\langle i,H_i\rangle$ for
the graphs. We use the ordered pair $\langle x,y\rangle=\{\{x\},\{x,y\}\}$. The
common member of its members recovers $x$. If their union has any other element
it is $y$, and otherwise $y=x$.

Extensionality was proved in §4. Plain lists give Empty Set and Pairing. The
marks in $W$ start at $e$ and are closed under adjoining the previous mark to
its members. This proves Infinity. For Power Set use one argument for a large
name. For a plain name take the list of all sublists, which suffices by
Extensionality since we can retain precisely the entries in a proposed subset.

**Union.** Binary union combines instructions. To take the union of all members
combine the contributions of the individual instructions. An explicit entry
supplies its members, as does a power argument since it is itself among its
subsets. Use the
[ordinary and group row proof](every_group_containing_the_chair.md#5-the-eight-fixed-axioms).
For clarity, a variable ordinary row has union $W$. A bare group row has union
$W$ minus the forbidden positions. Every allowed position can occur in a finite
qualifying input with a gap. Brace rows give a row for each child. Project
unused ordinary inputs by existential quantification. If only $q$ is needed from
a group row, its possible values are exactly the allowed marks no later than any
required position, again by the finite construction with a gap. Constant
children give explicit entries.

An index brace row also gives one row per child. A child using only the mark
becomes an ordinary row. For a bare index leaf the remaining index list $I$ is
cofinite since finite rows were expanded. Write $F$ for its finite complement.

- The union of the $D_i$ for $i\in I$ is $W$, since there are at least two
  different omissions.
- The union of the $H_i$ is $p$ with the subsets of $F$ removed. These are
  precisely the groups missing every index in $I$.
- The union of the $N_i$ is $p$ with the groups containing all of $I$ removed.
  Those excluded are precisely $L_G$ for $G\subseteq F$.

Both removals are finite and supplied by §4.1.

**Foundation.** Suppose an equality-invariant property follows at any name
whenever it holds at all its members. It holds at ordinary lists by induction,
hence at subsets of $W$ and then at all families of these subsets. This includes
the subscripted leaves. Induction on finite braces gives the property at all row
outputs.

Induct on a name $a$ to prove the property at every $x\subseteq a$. Each member
of $x$ is an explicit entry, a row output or a subset of an argument. For
explicit entries apply induction there using inclusion in themselves. For
arguments apply it to the indicated subset. This proves the step. Take $x=a$. If
a nonempty set had no member disjoint from it, being outside that set would pass
this induction step and make it empty. This proves Foundation by classical
reasoning.

**Choice.** A family of nonempty sets has no power instruction since that would
include $e$. Use the adjustment of sizes in §3.1. The three sorts of row outputs
are then disjoint by that section and Theorem 1 at fixed inputs.

For index rows keep the first row producing the value. Equality of outputs
forces the same index and is then an order condition, so this restriction is
permitted. Choose the first child of a brace. For the bare leaves use the
following choices.

| Input               | Chosen member |
| ------------------- | ------------- |
| $D_i$ with $i\ne e$ | $e$           |
| $D_e$               | $\{e\}$       |
| $N_i$               | $e$           |
| $H_i$               | $\{i\}$       |

The ordered pair of input and chosen member is an index template, with the
exceptional index handled separately.

For ordinary and group rows use the
[previous choice construction](every_group_containing_the_chair.md#5-the-eight-fixed-axioms).
In ordinary rows keep the first row and the first tuple giving the output, using
the order conditions. In group rows the input $X$ is recoverable. Equality of
templates at that input is a unary order test on $q$, so retaining the first row
only needs finite presence tests and cofinite exceptions. Those restrictions
stay inside the group domain. Choose a brace child, $e$ from a nonempty mark or
$q$ from a bare group. The ordered pairs again retain the inputs. Finally handle
the finitely many explicit entries not already served, once per value. A member
can be obtained from an explicit entry, a qualifying row input, or $e$ from a
power instruction. This gives one graph of the required kind without using a
choice principle in the proof. $\square$

## 6. Finite transfer with a moving list of reservations

We need more than stabilization if one part of a substitution test uses ordinary
finite lists and another part uses the new names.

**Theorem 3.** For any finite list of specified names we can take cutoffs $n,m$
and a translation $J$ from ordinary lists to names such that

$$
\begin{aligned}
J(c(a))&=a &&\text{for each specified name},\\
J(u)=J(v)&\ \Longleftrightarrow\ u=v &&\text{for all ordinary lists},\\
J(u)\in J(v)&\ \Longleftrightarrow\ u\in v &&\text{for all ordinary lists}.
\end{aligned}
$$

_Proof._ Add $W$ to the specifications, close under explicit entries and
arguments, and include every cofinite exception in the group rows. First take
$n$ sufficiently late for the preceding results on this finite list. Take it
beyond any fixed positions mentioned in the requirements. Also take it beyond
every $i$ for which some specified name equals $D_i,N_i$ or $H_i$. There are
only finitely many such $i$ by §3.1. They can also be found by the unary
equality tests of Lemma 3, since agreement at each fixed index gives actual
equality.

We want to reserve all three leaves at **every** index $i<n$ as well as the
large specified names. We must justify this increase in the list. Theorem 1
applied to a fixed list alone would not suffice.

### 6.1 Comparisons for the enlarged list

Take $m$ sufficiently late for the following agreements.

- Between specified names take Theorem 1. For inclusion both ways between any
  specified name and any of the additional leaves use Lemma 3. Its order
  conditions hold uniformly, and at each fixed $i$ the conditions give the
  actual inclusions by Theorem 1. Thus they give the correct answer even at the
  last $i<n$.
- For comparisons between two newly reserved leaves use the literal lists
  $d_i,n_i,h_i$. For fixed $i,j$ these formulas involve $m$ alone once the
  indices are included. To see why this is enough, apply Theorem 1 at a
  sufficiently late auxiliary $n'\ge n$ for the fixed pair. The literal lists at
  $n$ and $n'$ are identical for all sufficiently late $m$. Thus the inclusions
  eventually agree with actual inclusion at our chosen $n$ too. We may now take
  $m$ late enough for the finitely many pairs below the chosen $n$, without
  moving $n$ again.

Require the size and node bounds of Lemma 1 and §3.1 on this list. In particular
each reservation, both input and output, exceeds every specified brace size,
expanded constant size and group row threshold. None of the reserved inputs is
an earlier mark. For a specified large name representing $L_F$ require
$c(L_F)=m\setminus F$ and this same result at the specified name, using Lemma 1.
Require the uniform mark test of Lemma 2 for the specifications too.

Reserve $c(a)$ for each indicated large $a$. Equal inputs specify equal values
and conversely by the inclusions. Use one representative at each reservation. On
a reserved input take the specified value. On any other input give $J$ by a
plain list of translations of the entries. No specified plain name collides with
a reservation, by the same agreement on inclusion. Induction at plain entries
gives recovery. A reserved and an unreserved input have outputs of different
sizes, infinite and finite. For two unreserved inputs match translated entries
both ways and use induction. This proves injectivity.

### 6.2 What can be translated to a leaf?

The marks before $m$ are fixed. Only they translate to marks. Indeed any
preimage of a mark must be unreserved and its entries must translate to marks.
Induction makes those entries unchanged earlier marks. So the input equals the
mark. It cannot be $m$, reserved for $W$, or a later mark having $m$ as an
entry.

For every ordinary input $u$ this gives

$$
J(u)\subseteq W\quad\Longleftrightarrow\quad u\subseteq m.
$$

Use agreement on inclusion with $W$ at reservations and the assertion about
marks otherwise. An unreserved sublist of $m$ therefore stays fixed. A reserved
one gives a cofinite subset whose earlier entries are precisely the input. In
fact only the specified cofinite values and the additional $D_i$ can occur here.

Each $D_i,N_i,H_i$ is infinite, so it can occur in the image only at a
reservation. By our choice of $n$ and injectivity its preimage exists exactly
for $i<n$ and is respectively $d_i,n_i,h_i$.

Membership in each additional reserved value is now preserved on **all** inputs.
For $D_i$ use the assertion about marks, excluding $i$. For $N_i,H_i$ test
inclusion in $W$ and the absence or presence of $i$. We just proved that both
tests agree.

### 6.3 Rows and arbitrary containers

For each specified row, $J(v)$ occurs in its output exactly when $v$ occurs in
its finite reading.

- For index rows the additional reservations realize every allowed leaf.
  Conversely, descend the bounded braces of a proposed match to a subscripted
  leaf. A preimage there forces $i<n$. All the other leaves and $i$ therefore
  have the required preimages.
- For group rows, sublists of $m$ correspond in the image to subsets of $W$ as
  proved above. The exclusion of earlier marks agrees with the exclusion of
  marks, and the exclusion of the $d_i$ for $i<n$ agrees exactly with exclusion
  of **all** single deletions. Cofinite exceptions agree by their reservations.
  The size and finite position tests agree on reservations by the bounds and the
  earlier entries, and elsewhere by literal equality. For a qualifying input its
  first entry is preserved.
- For ordinary rows each variable is a mark in the tree, so any match in the
  image uses only earlier marks.

In these arguments translation commutes with every displayed bounded brace
because the input brace is too small to be reserved. Conversely above any
variable in a matching output the bounded braces have only unreserved preimages,
so we can descend to a preimage of the variable. Translating the recovered
inputs forward gives the whole match by injectivity.

For each specified large $a$ prove together

$$
\begin{aligned}
J(u)\subseteq a &\ \Longleftrightarrow\ u\subseteq c(a),\\
J(u)\in a &\ \Longleftrightarrow\ u\in c(a).
\end{aligned}
$$

Induct on $u$. Inclusion at a reservation was checked in §6.1. For unreserved
inputs use membership at their smaller entries. For membership use recovery and
injectivity on explicit entries, the row tests above and inclusion just proved
at the same input for each argument. This settles membership on all reserved
containers. On other containers plain translation and injectivity suffice.
$\square$

Thus the
[earlier substitution argument](one_power_set_for_all_the_trials.md#53-what-is-left-of-the-earlier-dependence-condition)
continues to work with its stated dependency restriction. A finite membership
cycle is excluded by taking common cutoffs for its arrows.

## 7. Can we now leave out two objects?

We can leave out **any specified two**. Even with one omission fixed, we can
test which groups avoid that position. What if we want exactly the family of all
the results of deleting two different positions?

It has no name in this interpretation. In §4.1 choose three different positions
later than all the tested positions and all the omissions in the exceptional
cases. Delete the first two. Then delete all three. Both results are cofinite,
neither is a single deletion and both give the same answers in part 3. Exactly
one should be included.

This gives a bounded failure of Separation on $p$. Ask whether there are
distinct $i,j\in W$ such that, for every $r\in W$,

$$
r\in X\quad\Longleftrightarrow\quad r\ne i\ \land\ r\ne j.
$$

It also gives a failure of Replacement on the available set of all two-member
subsets of $W$. That domain is an ordinary row on $i<j$. For each pair there is
exactly one output obtained by leaving out its members. The full image is the
family just excluded.

The new step was to vary a single omission **as a parameter** while retaining
enough other positions to test the resulting family. When two positions vary,
comparisons among the parameters can ask for another index beyond a proposed
one. Section 3.3 explains why such a step would need its own proof. The failure
here concerns the chosen interpretation and leaves other constructions open.

These are written arguments using the structural rules on Collections, induction
on finite writings and ordinary logic including classical cases. They use no
numerical form of Equal Contribution, separate choice principle or assumed
universe of sets.
