# Leaving Out a Collection

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A pair of omitted objects is itself a Collection. We can group it with another
object and repeat. Can we vary this one parameter over all finished groupings
and collect what remains?

We give one interpretation in which the answer is yes. It contains a set of all
finite subsets of an infinite set $W$, a set of all their complements, and the
graph mapping each finite group to its complement. We also collect the power
sets of those complements and the families of groups meeting each omitted group.
These results hold at every finite size and together across all finite sizes. We
can also restrict the inputs by which patterns occur among their members, for
example by forbidding consecutive positions.

We prove the eight fixed set axioms and the finite transfer property. The proof
separates what the grouping rules supply from the work needed to read one
writing as a family of sets. We give explicit failures of unrestricted
Separation and Replacement.

## 1. Which objects should disappear?

Suppose we want to leave the desk and the lamp out of every comparison about a
chair. We can treat the desk and lamp together as one participant, by
[Collection](../../space/space_from_reason_alone.md#7-collection). If we removed
just the participant $(D,L)$, a question mentioning $D$ alone would still
remain. Our intended operation removes every question using either individual.

Read the **support** of a participant, meaning which individuals occur anywhere
inside it. The support of a pair is obtained by combining the two supports and
dropping repetitions. For a question combine the supports of its subject and
both alternatives. This rule respects each of the
[structural identities](../support/repeating_collections_without_arithmetic.md#11-what-we-take-from-the-space-paper)
including exchange and repeated reference. Thus a change of writing that
preserves the participant preserves the omissions. We never need a numerical
form of Equal Contribution.

**Proposition 1.** Any nonempty finite selection of existing individuals is the
support of a single participant. A question survives the omission exactly when
its support is disjoint from that participant's support.

_Proof._ Begin with one selected individual. Pair in each of the others once.
Each new individual is absent from the preceding support, so the two sides are
distinct. The support rule proves both assertions. $\square$

Different groupings with the same support need not be the same participant. They
give the same omissions. For an empty selection use the instruction to leave
everything in place. No empty physical Collection is needed.

### 1.1 What varies in the mathematical proof?

For infinite reasoning we use positions named by finished writings. We do not
assume infinitely many created individuals. As in
[Leaving Out One Object](leaving_out_one_object.md#1-the-desk-and-the-lamp), two
existing individuals suffice to write finite words by pairing, and a third makes
the indicated comparisons possible. Each word determines its letters by
structural identity.

There is an important distinction here. If every position has a word on the same
two individuals, **physical support would give the same pair for all the
words**. For these positions we encode the grouping itself as one word. At a
leaf read the indicated position. At a branch combine the returned lists of
positions and remove repetitions. A singleton needs only the leaf. For a given
nonempty finite list of different positions the construction of Proposition 1
gives such a grouping of the labels. Tags, brackets and leaf words are all
finite strings. One can store the resulting list in increasing order. This makes
the omitted positions recoverable without using physical identity to distinguish
arbitrary groupings.

Thus the varying parameter is a single finished writing $S$. We have a rule for
any such input. The existence of one **set of all outputs** still needs a proof.

### 1.2 What we will prove

Build ordinary lists starting with the empty list and putting any finite number
of finished lists inside braces. Store them in a fixed order with repetitions
discarded. The empty list $e$ is the first mark. Each next mark is the list of
all earlier marks. Write $i<j$ for earlier. A finite bound can always be
recorded by a mark with that many entries. The order belongs to the writings,
independently of the order in which the Observer considers individuals.

Let $W$ name all marks and let $p=\mathcal P(W)$ in the interpretation. For a
finite list $S$ of marks write

$$
\begin{aligned}
D_S&=W\setminus S,\\
N_S&=\{X\in p:X\cap S=\varnothing\},\\
H_S&=\{X\in p:X\cap S\ne\varnothing\}.
\end{aligned}
$$

Thus $N_S=\mathcal P(D_S)$. For the desk and lamp we have

$$
N_{\{D,L\}}=N_{\{D\}}\cap N_{\{L\}},\qquad
H_{\{D,L\}}=H_{\{D\}}\cup H_{\{L\}}.
$$

A surviving group must avoid both. A removed group can contain just the desk,
just the lamp, or both.

We want all the following in the **same** interpretation.

- The finite subsets of $W$ as a set, written $\operatorname{Fin}(W)$.
- For each of the three operations, its range and its ordered-pair graph on
  $\operatorname{Fin}(W)$.
- The same results with the input restricted to any specified finite size.

The empty input gives $W,p,e$ respectively. The proof will use subscripted
instructions on nonempty inputs for $N,H$, adding the empty case explicitly. For
$D$ we allow every finite input directly. A subset of the marks is **cofinite**
if it omits only finitely many. We will show that every available subset is
finite or cofinite.

## 2. Finite tests

### 2.1 Order and prescribed positions

An order condition uses comparisons and equality of marks, fixed marks, logical
connectives and quantifiers over marks. We use the
[finite order test](which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
It records ties, order and gaps up to a bound obtained by induction on the
formula. In particular a unary order condition holds at finitely many positions
or at all except finitely many, with computable exceptions.

A **position test** on a finite list $S$ is any Boolean combination of finitely
many questions $i\in S$ at fixed marks $i$. Split it into a finite list of cases
by specifying each of those positions as required or forbidden. Consistency with
a fixed size or lower bound can be tested by counting the required positions and
filling any remaining places with fresh marks.

Two facts will be useful. For nonempty finite $S$ let $t$ be its first member
and $q$ the first mark missing from it.

1. Either $t=e$ or $q=e$. Any order condition on $t,q$ reduces to a position
   test on $S$. Indeed each case leaves a unary order condition. Whether the
   first member or first omission is a particular mark needs only that position
   and the earlier ones.
2. For an increasing tuple of a fixed length, specifying that its $j$th entry
   equals a fixed mark is a position test on its list. Check that the mark
   occurs and that exactly the required number of earlier positions occur.

### 2.2 Deciding whether any finite list works

In the **proof of the tests** we will also quantify over finite lists of marks,
with the relation $i\in S$. We need the following finite procedure. We give it
here to avoid any appeal to an existence theorem about infinite collections of
predicates.

**Lemma 1.** Questions built from the order language, membership of marks in
finite lists, and quantifiers over marks and finite lists can be decided on
given inputs. Existence of an input satisfying any such condition is decidable
too.

_Proof._ Use a finite word with one column per variable. At each successive mark
write a bit for membership in each list. A mark variable uses exactly one yes in
its column. Additional rows of all no answers are harmless. Every tuple has such
a word. Include the empty word when possible.

A finite table with an initial state, a next state for each row of bits and a
list of accepting states can check valid columns, order of the marked positions,
ties and membership at a marked position. Fixed marks require only a finite
initial count. For conjunction keep the two table states together. For negation
reverse the final test on valid words.

For an existential variable erase its column. Track the finite list of all
possible states while trying both bits in each row. At the end also allow
arbitrarily many further rows with all retained bits zero and either erased bit.
Close the reached list under these two transitions until no new state occurs.
Accept if some reached state accepts. Keep the old validity checks inside the
table whose column we erase. This procedure allows a witness going beyond the
last visible position, and any accepting path supplies a finite witness. Every
step uses only sublists of a finite list of states. Induction on the formula
proves the assertion. $\square$

We allow these tests in the reasoning about writings. Only the particular
conditions listed below will be used to **name** sets. The two permissions have
different consequences.

### 2.3 Which patterns occur in a group?

Say a pattern occurs in $S$ if **some tuple of members of $S$** satisfies a
specified order condition. The condition can mention fixed marks and quantify
over marks. It has no access to $S$ except for the tuple we give it. A **pattern
test** combines finitely many such questions by the logical connectives,
including negation.

For example, asking whether some two entries are consecutive is one pattern. Ask
for $i,j$ in the group with $i<j$ and with no mark strictly between them. We can
also forbid this pattern. Every position test is a pattern test, by asking for
individual fixed marks. So is any size threshold, by asking for that many
distinct entries.

At a specified size a pattern test on a list reduces to an order condition on
its increasing tuple. Conversely any order condition on that tuple is a pattern
test at that size. Ask for an increasing tuple of the full length satisfying the
condition. At a mark $S=i$ any pattern test reduces to an order condition on
$i$, by requiring each tuple entry to be earlier than $i$.

**Keeping witnesses.** Given a pattern test there is a fixed bound on how many
entries of a finite list $S$ we need to retain to preserve the test. For each
pattern present keep one witnessing tuple. The sum of the tuple lengths bounds
the number of retained entries. Every sublist containing them still has all the
patterns present originally. No absent pattern can appear on passing to a
sublist. This works for every Boolean combination, including the size
conditions.

Three consequences will be used in taking unions.

1. Whether a given mark occurs in **some** qualifying $S$ is an order condition
   on that mark. Retain that entry in addition to the witnesses. If $S$ must be
   a nonmark, preserve a gap by retaining one selected entry with an earlier
   missing mark. With a pattern test alone we need no gap. We can now quantify
   over boundedly many entries and test the resulting list by order alone.
2. On a nonempty qualifying list we may prescribe the first member $t$ and first
   omission $q$ together. Retain $t$, the witnesses, any required evidence of a
   gap, and **all** marks earlier than $q$. The last part can be arbitrarily
   long. But the resulting list consists of that initial segment and a tuple of
   bounded length. In each test replace membership by being earlier than $q$ or
   equal to one of those tuple entries. Check also that $q$ is absent and $t$ is
   first. This gives an order condition on $t,q$. If a mark is required, simply
   use $S=q$ and $t=e$.
3. Given a finite list $R$, the existence of a qualifying $S$ contained in $R$
   is a pattern test on $R$. Try each bounded witness length and ask for such an
   increasing tuple from $R$ whose list qualifies. In this assertion the
   qualification is a pattern test, without a separate requirement that $S$ be a
   mark.

### 2.4 Can a qualifying group avoid a given finite list?

**Avoidance.** Fix a pattern test on $S$. For a finite list $X$, whether some
qualifying $S$ is disjoint from $X$ is a position test on $X$.

_Proof._ By keeping witnesses we need only consider finitely many tuple lengths.
For each length use the order condition on the increasing tuple. Consider each
realizable record of order, ties and truncated gaps accepted by the finite order
test of §2.1. Include the fixed marks and $e$ in the record.

Beyond the last fixed mark look for the first gap recorded as at least the
truncation bound, including the gap from that fixed mark to the first later
entry. Up to the left end of this gap the entries lie in a bounded region.
Before the last fixed mark they are bounded already, and the subsequent smaller
gaps have specified lengths. If no such gap occurs all entries are bounded.

For each possible placement of the bounded entries require that $X$ miss them.
When the indicated gap occurs, place the entire remaining part of the tuple past
$X$ by increasing this gap. All other gaps can stay as they were. This preserves
the record and avoids $X$. Conversely any solution avoids $X$ at the bounded
entries. The finitely many placements therefore give just a position test.
$\square$

For instance, after deleting any finite group of marks we can still find two
consecutive marks. If one of the pair has to be a particular fixed mark, only it
and its immediate neighbors matter.

## 3. What may a name contain?

Keep the form of
[the one-object names](leaving_out_one_object.md#2-the-writings-and-their-finite-readings).
A name has finitely many explicit entries, rows and power arguments. Explicit
entries and arguments are shorter names. Include each explicit entry itself. A
row gives all the outputs of one template at the permitted inputs. An argument
$g$ is intended to contribute every subset of $g$. These are instructions whose
meanings we justify in §§4–6.

Use finite brace templates. A single allowed variable or leaf is a template, and
a finite list of templates is a template. Fixed ordinary lists can always be
written in full. The following four kinds of rows specify the allowed leaves and
tests. All bounds and tuple lengths are fixed in an individual instruction.
There is no common bound imposed on all instructions.

### 3.1 Ordinary rows

These give templates on a finite tuple of marks under an order condition. Every
free input occurs in the template. Quantify out any unused input in the
condition. In particular $W$ is the row giving each mark. Any fixed $D_F$ is an
ordinary row omitting the listed positions of $F$.

### 3.2 Finite groups

Take a finite nonmark $S$ with more than $d$ members. Require $S$ to pass a
pattern test. Use templates in $S,t,q$ in which $S$ occurs. Here and below $t,q$
have the meanings of §2.1. Marks are handled separately by ordinary rows.

### 3.3 Deletions

Require $D_S$ to occur in the template. There are two forms.

- For a specified size $j$ of $S$, use its increasing tuple and $D_S$ under an
  order condition on the tuple. This permits $j=0$.
- For $|S|>d$ use $D_S,S,t,q$ under a pattern test on $S$, optionally specifying
  whether $S$ is a mark. Here $|S|>d$ means that the finite list exceeds the
  indicated length.

The subscript on $D_S$ retains all the input positions even when none occurs
separately. The deletion of a mark $S$ means omitting its **members**.

### 3.4 Families

Require $N_S$ or $H_S$ to occur. The input $S$ is nonempty.

- For a specified positive size use its increasing tuple and any of
  $D_S,N_S,H_S$.
- For $|S|>d$ use $S,t,D_S,N_S,H_S$.

In both cases allow a pattern test on $S$. At fixed size this permits every
order condition on the tuple. There is no separate test of whether $S$ is a
mark. We explain this restriction when taking unions.

### 3.5 Normalizing the instructions

Call a name with only explicit entries **plain**, and any other name **large**.
A **pure** name contains no large part anywhere. Require power arguments to be
large. Expand any row with finitely many outputs into explicit entries.

Here is how these conventions can be applied. Ordinary rows use the
[earlier finite test](which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
For fixed-size deletion rows use that same test on the increasing tuples. For
any remaining input condition, test whether a member of the input list can be
arbitrarily late. Lemma 1 decides this, and if there is a bound one can find it
by testing successive bounds. Unbounded inputs give infinitely many distinct
outputs, as the recognition argument of §4 will show. Use no instruction for an
empty range.

For an individual output use plain braces and the following fixed names for the
leaves. We already have $D_F$ as an ordinary row. Use a power argument $D_F$ for
$N_F$. For $H_F$ take the list of all subsets meeting $F$ by the following
instructions.

- Use marks containing some member of $F$, by an ordinary order test.
- Use finite nonmarks meeting $F$, by a finite group row.
- Use deletions $D_R$ with some member of $F$ outside $R$. This is a position
  test on $R$. Include $R=e$ separately if it qualifies.

These expansions terminate. In particular writing a fixed $H_F$ uses no family
row.

We may raise the lower bounds of the variable-size instructions to any common
larger $k$. Supply each removed size separately. Finite nonmarks become ordinary
rows on their increasing tuples. The test for a nonmark asks for an earlier
position missing below a listed one. In a deletion row use its fixed-size form.
A tuple of length $j$ has its first omission among the first $j+1$ marks, so we
may split into those finitely many cases for $q$. For family rows, $t$ is just
the first tuple entry. Substituting the tuple as a list for $S$ creates no brace
with more than $k$ children.

## 4. Three finite ranges

Write $n,r,m$ for three marks. Use **eventually** in this order.

1. Take $n$ sufficiently late.
2. For each such $n$ take $r$ sufficiently late depending on $n$.
3. For each such pair take $m$ sufficiently late depending on both.

We can meet finitely many such requirements by taking the latest bounds at each
step. Always take $n<r<m$. The gaps can be made as large as needed. These are
test ranges in a proof. They do not describe a sequence of physical creations.

Calculate an ordinary list $c(a)=c_{n,r,m}(a)$ at every name. Use the results
for explicit entries and all sublists of the result for each argument. Enumerate
sublists by keeping or dropping each entry. Evaluate order conditions in the
full order by §2.1.

| Row          | Inputs at the cutoff                                                                  |
| ------------ | ------------------------------------------------------------------------------------- |
| Ordinary     | Marks earlier than $m$                                                                |
| Finite group | Sublists of $m$ satisfying the row conditions, excluding the reserved deletions below |
| Deletion     | All qualifying $R\subseteq r$                                                         |
| Family       | All qualifying nonempty $S\subseteq n$                                                |

Here $R\subseteq r$ means that every entry of $R$ is earlier than $r$. Reserve
as deletion inputs precisely

$$
d_R=m\setminus R\qquad(R\subseteq r).
$$

Read $D_R$ by $d_R$. For $S\subseteq n$ use

$$
u_S=\{X\subseteq m:X\cap S=\varnothing\},\qquad
v_S=\{X\subseteq m:X\cap S\ne\varnothing\}
$$

for $N_S,H_S$. All these lists are finite. The fixed leaf names in §3.5 give
exactly these readings for the indicated parameters. Indeed earlier marks,
finite nonmarks outside the reservations and reserved deletions exhaust the
sublists of $m$. Each $d_R$ contains the last mark before $m$, so it is no
earlier mark. When $R$ is empty it is $m$ itself. A finite group input misses at
least one position between $r$ inclusive and $m$ exclusive, so its first
omission is earlier than $m$.

The larger omission range matters. When testing a family at $S$ we must allow
deletions involving positions later than everything in $S$. We will be able to
do that uniformly because all members of $S$ are earlier than $n$ and we can
still increase $r$.

### 4.1 Recovering the varying group

Fix a common bound $k$ on brace sizes, expanding constants. Raise the row
thresholds as in §3.5, including all fixed tuple sizes in the bound. Take $m$
far enough beyond $r$ that every $d_R$ has more than $k$ entries.

Inspect the output tree starting at the root. Stop on each branch at the
**first** node with more than $k$ entries that is no mark earlier than $m$.
Ignore branches with no such node.

- Ordinary outputs have no stopping nodes.
- A finite group output stops at its input $S$, a nonreserved sublist of $m$.
- A deletion output stops at $d_R$ and possibly at $R$ itself. Exactly one
  distinct reserved sublist occurs among these stops, namely $d_R$. The input
  $R\subseteq r$ omits the last mark before $m$.
- Family outputs have a stop which is **not a sublist of $m$**. These stops are
  precisely $u_S$ and $v_S$ when used. The former contains $d_S$ and the latter
  $m$. Both have more than $k$ entries uniformly for $S\subseteq n$ nonempty,
  since one can vary the positions beyond $n$. The first contains $e$ and the
  second excludes it. Testing singletons of positions below $m$ recovers exactly
  $S$, by absence in the first case and presence in the second.

Repetitions may merge but at least one occurrence of each required leaf remains.
Hence the four kinds are disjoint. Each of the last three determines its input.
The same tests distinguish any finitely many fixed inputs at all sufficiently
late cutoffs.

### 4.2 Comparing outputs at the same input

**Lemma 2.** At common bounds, agreement of two outputs of the same kind at the
same input can be tested by the conditions allowed for that row.

_Proof._ Ordinary template equality is an
[order test](which_parts_of_a_power_set_can_we_recover.md#23-comparing-outputs).
Expand small marks and regard each distinct mark larger than every brace as its
own letter. Compare the remaining braces as finite lists with repetitions
discarded.

In finite group rows replace $S$ by a letter. It exceeds the brace bound and
cannot equal a mark in the remaining tree. What remains is an order test on
$t,q$, hence a position test.

For deletions replace $d_R$ by a letter. For bounded omission size use the same
ordinary argument on the increasing tuple. For a larger nonmark $R$, treat $R$
as a second distinct letter and use §2.1 on its first member and first omission.
If $R$ is a mark, the first member is $e$ and the first omission is $R$ itself.
Replace both occurrences of that mark by the same letter. Thus here too the
permitted tests suffice.

For family rows give $u_S,v_S,d_S$ three distinct letters. At a fixed size, all
sufficiently large tuple entries have a known order and are distinct. To compare
templates we need only specify which entries are small and their exact values.
These are position tests by §2.1. At a larger size the remaining leaves are
$S,t$. The list $S$ exceeds the brace bound, differs from $d_S$ and cannot occur
in $t$, since $t\in S$ and $t$ is a mark. Even when $S$ is a mark we can treat
it as a distinct letter here. What remains is a unary order test on $t$, again a
position test. This explains why we omitted $q$ from the last template of §3.4.
$\square$

For deletion rows an explicit test that a large $R$ is a mark is available.
Equivalently one could test whether its first omission is $R$ itself. No such
test was used in the last paragraph.

## 5. Uniform membership tests

We prove that the row calculations really settle membership before we use them
as an interpretation. In what follows a **uniform** answer holds eventually at
every allowed input within the stated cutoffs at once.

### 5.1 Recognizing marks

**Lemma 3.** Every large name eventually supplies arbitrarily many distinct
fixed named entries, in the sense that for each requested finite number we can
give that many names whose results are eventually distinct and present together.
Its result is eventually no earlier mark. Either that result is eventually
$m\setminus F$ for a fixed finite $F$, or a fixed entry eventually lies outside
$m$.

_Proof._ For the last three sorts of rows use §4.1 at finitely many different
fixed inputs. Each output has a node which is no earlier mark. Thus it lies
outside $m$. A fixed legal finite group eventually avoids all reservations since
they grow beyond any bound. For ordinary rows take fixed outputs. A brace row
with infinitely many outputs supplies a nonmark by its bounded size. A variable
row is cofinite and includes the last mark before $m$. A power instruction
supplies singletons of the distinct fixed entries given by induction, including
a singleton of a nonempty entry, which is no mark.

Thus a large result either has an entry outside $m$ or contains the last earlier
mark. Neither is possible in an earlier mark. Following explicit entries to a
large part shows that any nonpure name eventually cannot give an earlier mark.
Only variable ordinary rows with pure mark entries can remain in the case with
no witness outside $m$. They give exactly a fixed cofinite list cut at $m$.
$\square$

For any fixed name $a$ we can therefore test whether $c(a)$ is eventually a
sublist of $m$. In that case it is the restriction to $m$ of a known finite or
cofinite list of marks. For a plain name inspect its explicit entries.

### 5.2 The three lower kinds of rows

**Lemma 4.** For a fixed name $a$, membership of a row output in $c(a)$ has the
following uniform tests after a sufficient common size adjustment.

1. On ordinary templates it is an order condition on their inputs.
2. On finite group templates it is a pattern test on the group.
3. On deletion templates it is an order condition at each bounded size of the
   omission list. Above the bound it is a pattern test allowing a separate case
   when the omission list is a mark.

The same tests give equality with a fixed calculated value.

_Proof._ We give details of the induction since the bounds in the three cases
must work together.

For ordinary outputs use the
[ordinary template argument](leaving_out_one_object.md#32-what-survives-from-the-earlier-tests).
Take a bound on all the braces in the proposed template and normalize the target
rows. The other three kinds cannot match. A nonpure explicit entry has a large
part and cannot match either. Compare pure entries and ordinary rows by order
conditions. Any matching tuple must have all its values below $m$ since they
occur in the output tree as marks. For an argument $g$, test inclusion of the
output in $c(g)$. At a brace test its children by induction on $g$. At an input
mark $i$ test every mark earlier than $i$. This also gives equality by using a
singleton container.

In particular, for each argument $g$ in the finite writings we know the unary
condition for a mark to belong to $c(g)$. Call the positions satisfying it
$B_g$. They are finite or cofinite by §2.1. This condition itself is independent
of the cutoffs and agrees at all earlier marks. The following inclusion tests
need only the finite lists it supplies.

- To have $S\subseteq c(g)$ for a finite group $S$ above the bound, a finite
  $B_g$ is too small once the bound exceeds its size. Otherwise require
  avoidance of the finitely many omissions.
- To have $d_R\subseteq c(g)$ also requires cofinite $B_g$, since $d_R$ grows
  uniformly. Require all omissions of $B_g$ to belong to $R$.
- To have $c(g)\subseteq d_R$ first require $c(g)\subseteq m$ by Lemma 3. If
  this is a finite list, require that $R$ avoid it. If it is $m\setminus F$,
  require $R\subseteq F$. At large sizes the latter fails.

Increase the common bound $k$ beyond the finite sizes just encountered, the
fixed tuple lengths, ordinary constant sizes, plain list lengths and initial row
thresholds. Use all subnames of the specified names when setting these bounds.
Normalize as in §3.5. At every size we combine the comparison with the target
row's input condition. At fixed sizes pattern tests become order conditions. At
larger sizes every position test is already a pattern test. When a finite
ordinary or deletion row arises during the proof we can leave it as a row for
these comparisons. Its finitely many outputs agree eventually with the expanded
version.

For a finite group template containing $S$, the other kinds of rows cannot
match. For its own kind use Lemma 2. For equality with an explicit entry descend
at braces, matching children both ways against plain entries. A large entry
exceeds the brace bound. At $S$ itself a plain value is too small. A large value
that is a sublist of $m$ has the form $m\setminus F$, which is reserved once $r$
includes $F$. Thus it cannot equal $S$. Subtemplates in $t,q$ alone use the
ordinary result and §2.1. For a power instruction use the first inclusion test
above at $S$, or test membership of the children of a brace recursively against
the argument.

For a deletion template use the row comparison of Lemma 2 and the two tests on
$d_R$ above. Explicit equality at the leaf $d_R$ uses inclusion both ways. At
braces proceed as before. For any part without $d_R$, at bounded size use the
ordinary result on the increasing tuple. At a larger size we may encounter the
omission list $R$ itself. If it is a nonmark, $R\subseteq r$ makes it an
unreserved finite group and the preceding result applies. If it is a mark, it is
at most $r$ and the ordinary test applies at that mark. A unary order condition
on a mark $R$ can be tested by positions of $R$, since its members are precisely
the earlier marks. The case $R=e$ is covered by the fixed size zero.

All recursive uses at a power instruction descend to the shorter argument. The
order of the proof first establishes the ordinary case, then the finite group
case, then the deletion case. This gives the asserted tests without a call back
to a later case. $\square$

### 5.3 Tests on every sublist

Two consequences of Lemma 4 will be useful.

First, for a fixed $a$ we now have two tests, each expressible in the language
of Lemma 1.

- $P_a(X)$ tests membership in $c(a)$ for an unreserved sublist $X\subseteq m$.
  For a mark or a bounded size use the ordinary case. For a larger nonmark use
  the finite group case.
- $Q_a(R)$ tests membership of $d_R$ in $c(a)$ for $R\subseteq r$, by the
  deletion case.

These are formulas on finite lists with no cutoff parameter. A finite list is a
mark exactly when it contains every position earlier than any of its members. To
apply the mark case of $P_a$ at $i$, require
$\forall j\,(j\in X\leftrightarrow j<i)$. A fixed size can be tested by listing
an increasing tuple. This expresses all the cases in that language.

Second, we can decide whether **every** member of $c(a)$ is itself a sublist of
$m$. For explicit entries use Lemma 3. For ordinary rows test whether every
output is a mark or has only mark entries, using the order test on tuples. A
mark child must lie below $m$ since it is an input or has bounded size. Any
failure has a fixed tuple. For finite group and deletion rows only a bare group
or bare deletion qualifies after the common size adjustment. A brace above the
required leaf has a proper descendant which is no earlier mark. Family rows
cannot qualify by §4.1. For a power argument $g$ require $c(g)\subseteq m$,
since $c(g)$ itself is among its sublists.

### 5.4 Family rows

**Lemma 5.** Inclusion in either direction between $c(a)$ and $u_S$ or $v_S$ is
uniformly a test in the language of Lemma 1 for every nonempty $S\subseteq n$.
The same holds for membership of a family template in $c(a)$ and equality to a
fixed result.

_Proof._ On unreserved inputs the conditions for membership in $u_S,v_S$ are
respectively

$$
X\cap S=\varnothing,\qquad X\cap S\ne\varnothing.
$$

At $d_R$ the corresponding conditions are $S\subseteq R$ and its negation. Use
$P_a(X)$ and $Q_a(R)$ for the other side of the comparison. To test inclusion
look for failure of the corresponding implication, once on all finite $X$ and
once on all finite $R$. For inclusion from $c(a)$ also require that all its
entries be sublists of $m$ as in §5.3.

Why may we search all finite lists in these two questions? A counterexample at
the cutoff already gives a finite list. Conversely fix $n$. For each of its
finitely many nonempty sublists $S$, decide the two questions by Lemma 1. In
each positive search for a failure, take a finite witness by enumerating words
until the test succeeds. Take $r$ late enough to include all entries of the
required omission witnesses $R$. Take $m$ late enough to include the finite
witnesses $X$ and make every reserved $d_R$ larger than each of those $X$. This
works for every later $r$ with $m$ sufficiently late after it. There is no
constraint forcing a witness for $S$ to fit inside $n$. This is precisely where
the extra range is used.

Finally, at subscripted family leaves test equality by mutual inclusion. At
bounded braces match both ways against a plain fixed value. Subtemplates without
family leaves use Lemma 4, splitting into its finitely many size and mark cases.
In particular $S\subseteq n$ is an unreserved sublist and its deletion is a
reserved one. Comparison with another row uses §4.1 and Lemma 2. For a power
argument test inclusion at a leaf and use membership recursively on the children
of a brace. All the tests are expressible in the language of Lemma 1. $\square$

We have used the stronger language to decide whether an input exists. To **write
a family row** we still use only §3.4.

## 6. Reading the names together

**Theorem 1.** Inclusion and membership of the calculated lists of any two fixed
names eventually settle. If inclusion fails, a fixed name eventually gives an
entry in the first list missing from the second.

_Proof._ Induct on the two names together. Allow exchange of sides. Calls
involving a pair of names shorten at least one and enlarge neither.

For membership, equality to explicit entries uses inclusion in both directions.
A power argument uses inclusion against the argument. To match a fixed value
with a row, use the equality tests of Lemmas 4 and 5 with the row condition.
Decide existence by Lemma 1. A fixed successful input eventually occurs at its
own range. In the finite group case its size is eventually below every
reservation size. For ordinary tuples the order test suffices.

For inclusion, an explicit entry that fails membership serves as witness. For a
row look for failure of the membership test of Lemmas 4 and 5. As before a
successful search yields a fixed input. At a fixed input every output has a
fixed name by §3.5. In particular a family output may itself be infinite.

It remains to cover all sublists supplied by a power argument $g$. If $c(g)$
eventually gives $m\setminus F$, test the two kinds of sublists against the
target $b$ by §5.3. On unreserved sublists look for $X$ disjoint from $F$
failing $P_b(X)$. On the reservations look for $R$ containing $F$ failing
$Q_b(R)$. A finite witness from Lemma 1 gives the fixed name $X$ or $D_R$
respectively. Each such $X$ is eventually unreserved because every $d_R$ grows
beyond its size. If neither search succeeds all the sublists are covered.

Otherwise Lemma 3 supplies a fixed named entry of $g$ eventually outside $m$. If
$g$ passes inclusion against some power argument of $b$, all sublists are
covered. If none works take a fixed witness against each by induction. Make a
plain list of these witnesses and the entry outside $m$. Adjoin sufficiently
many distinct fixed entries from Lemma 3 for $g$ to exceed every brace root size
and every plain explicit entry length on the other side.

This list eventually represents a sublist of $c(g)$. The witnesses exclude every
opposing power. The entry outside $m$ excludes marks and bare finite group
inputs. The size exceeds all the bounded possibilities chosen above. Yet it
stays bounded as the cutoffs increase, so it cannot equal a large explicit
entry, a bare deletion or either bare family leaf. This completes the induction.
$\square$

Use eventual equality and membership of the calculated lists. Equality permits
substitution on both sides of membership by taking common bounds for the
finitely many comparisons at issue. We have

$$
c(a)\subseteq c(b)\ \text{eventually}
\quad\Longleftrightarrow\quad
\forall z\,(z\in a\Rightarrow z\in b).
$$

In the forward direction take a bound for the proposed $z$ and the two
membership tests. In the converse direction use the fixed witness of Theorem 1.
This proves Extensionality and justifies every power argument.

Lemma 3 proves that a large name has infinitely many members. Every subset of
$W$ is a finite or cofinite list of marks, by the same lemma and the plain case.
Conversely each such list has a name. The fixed-input witnesses for membership
in Theorem 1 show that rows give exactly their specified outputs. Thus the three
special leaves have exactly the meanings in §1.2.

### 6.1 Which parts of the first power set are available?

For any named $a$, testing membership in $a$ on $X\subseteq W$ has exactly the
following permitted form for some bound $k$.

| Candidate $X$                             | Permitted test                                           |
| ----------------------------------------- | -------------------------------------------------------- |
| A mark                                    | Order condition on the mark                              |
| A finite nonmark of each size at most $k$ | Order condition on its increasing tuple                  |
| Any larger finite nonmark                 | Pattern test on $X$                                      |
| $D_R$ for each omission size at most $k$  | Order condition on the increasing tuple of $R$           |
| $D_R$ for larger omission sizes           | Pattern test on $R$, with a separate case for a mark $R$ |

Necessity follows by applying Lemma 4 to the bare inputs and fixing each trial.
For sufficiency write the corresponding rows with the identity output or the
bare deletion output. Every test of the displayed form therefore gives a set.

These cases are closed under Boolean operations. To combine two bounds take the
larger and supply the intervening fixed sizes by the order tests. Thus we retain
relative complements inside $p$, intersections there with any named set, and
[quantifier-free Separation on $p$ with parameters](every_group_containing_the_chair.md#62-a-full-description-inside-p).
We can also distinguish **finite** from **cofinite** directly. In particular the
set of nonempty finite subsets, previously missing in the
[last-member example](every_group_containing_the_chair.md#63-two-requests-that-still-fail),
now has a name.

## 7. All finite omissions

**Theorem 2.** In this one interpretation the eight
[fixed set sentences](one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
hold together with all the range and graph assertions of §1.2. The assertions
continue to hold when the input groups are restricted by any pattern test of
§2.3.

_Proof._ The empty list and plain pairs give Empty Set and Pairing. The members
of $W$ are precisely the marks, beginning with $e$ and closed under adjoining
each mark to its members. This proves Infinity. Extensionality is in §6. For
Power Set use a single argument for a large input. For a plain input list all
sublists of its entries. Every proposed subset agrees by Extensionality with the
sublist retaining exactly its members.

### 7.1 The graphs

Write $\langle x,y\rangle=\{\{x\},\{x,y\}\}$. The sole common member of the
members recovers $x$. The other member of their union, if present, recovers $y$.
Otherwise $y=x$.

Section 6.1 supplies $\operatorname{Fin}(W)$ and every fixed size part. Over all
nonempty finite $S$ the following are legal templates with lower bound zero and
no further restrictions.

| Kind     | Range output | Graph output           |
| -------- | ------------ | ---------------------- |
| Deletion | $D_S$        | $\langle S,D_S\rangle$ |
| Family   | $N_S$        | $\langle S,N_S\rangle$ |
| Family   | $H_S$        | $\langle S,H_S\rangle$ |

Supply the empty cases explicitly. For any specified positive size use the
fixed-size rows and the list of tuple entries for $S$. These are functions by
the membership descriptions in §1.2 and Extensionality. In particular the set of
all results of deleting two different positions is the fixed-size deletion row
on $i<j$.

To restrict the inputs, impose the pattern test on each row and check the empty
case separately. Section 6.1 supplies the restricted domain too, using §2.3 for
its mark and fixed-size parts.

### 7.2 Union

Binary union joins instructions. For the union of all members combine the
contributions of the instructions, starting at $e$. An explicit entry
contributes its members. A power argument also contributes its members since it
is among its own subsets.

A bare variable ordinary row contributes $W$ since its marks are unbounded. For
a bare finite group row use §2.3 to test which marks occur in some qualifying
nonmark. This gives an ordinary row.

For a bare deletion row, a mark survives in the union exactly when some
qualifying omission list misses it. This set is cofinite if there is any
qualifying list at all. Take one such list as witness. Only its finitely many
entries can be missing from the union. Use Lemma 1 on each to determine which.
Thus one ordinary row suffices.

For a bare family row include all size restrictions in its pattern test on $S$.
Consider a proposed member $X\in p$ of the union.

- Some qualifying $H_S$ contains $X$ exactly when $X$ meets the marks occurring
  in some qualifying $S$. By §2.3 these marks satisfy an order condition and so
  form a finite or cofinite list. For a finite list this asks about finitely
  many positions. For a cofinite list it excludes just the sublists of its
  finite complement.
- Some qualifying $N_S$ contains $X$ exactly when some qualifying $S$ avoids
  $X$. For finite $X$ use §2.4. For $X=D_R$ we are asking whether some
  qualifying $S$ is contained in $R$. This is a pattern test on $R$ by §2.3.

These tests give sets by §6.1. The argument for $N_S$ uses the fact that any
qualifying group can be reduced to boundedly many entries while still
qualifying. This explains the restriction on family rows in §3.4.

For brace outputs take one row per child, retaining the condition. Here are the
details when a child loses a required variable.

- For ordinary tuples existentially quantify the unused inputs. The same applies
  at fixed omission size once all special leaves are gone, since a pattern test
  on a fixed tuple is an order test.
- A child retaining a family leaf can use the same family row. With only a
  deletion leaf remaining it can use a deletion row.
- With neither kind of leaf but with $S$ itself present, split into marks and
  nonmarks if needed. Nonmarks give finite group rows. For a nonempty mark $S$
  use $t=e$ and $q=S$ in an ordinary row.
- If only $t,q$ are needed, use the order condition of §2.3 on the proposed
  values. Project away any unused variable. A constant child needs only one
  explicit entry.

All cases of Union follow.

### 7.3 Foundation

Suppose a property respecting equality follows at a name whenever it holds at
all its members. It holds first at ordinary lists by induction on their
writings. Thus it holds at subsets of $W$, then families of these subsets, and
then all finite brace expressions over the leaves used here. In particular it
holds at every row output.

Induct on a name $a$ to prove the property at all $x\subseteq a$. A member of
$x$ is an explicit entry of $a$, a row output or a subset of an argument. For an
explicit entry use induction at its inclusion in itself. For a subset of an
argument use induction there. This proves the step, and taking $x=a$ gives
induction for all names. If a nonempty set had no member disjoint from it, being
outside that set would pass this induction step, making the set empty. This
proves Foundation by classical cases.

### 7.4 Choice

A family of nonempty sets has no power instruction since that would give it $e$
as a member. Normalize to common bounds. Section 4.1 at fixed inputs shows the
four kinds of row outputs are disjoint. Within each kind retain the first
written row giving an output.

For ordinary rows also keep only the lexicographically first tuple giving that
output. Each input occurs in the finite output tree, so there are only finitely
many possibilities there. These restrictions use ordinary order conditions. For
the other three kinds of rows, equal outputs determine the same input. Lemma 2
shows that removing overlap with the earlier rows uses only the tests allowed in
that row. For fixed sizes use only rows of that same size, since the input is
recoverable. Split a pattern test into cases as needed and expand any finite
resulting rows.

For a brace choose the first written child. The choices for bare inputs are as
follows.

| Input              | Chosen member                  |
| ------------------ | ------------------------------ |
| Nonempty mark      | $e$                            |
| Finite nonmark $S$ | $t$, the first member          |
| Deletion $D_S$     | $q$, the first omission of $S$ |
| $N_S$              | $e$                            |
| $H_S$              | $\{t\}$                        |

For a fixed omission size the first omission needs only finitely many cases as
in §3.5. For $D_e=W$ it is $e$. Pair each input with the selected value. The
resulting template still contains the original input template and therefore
every required leaf. In particular the graph for a bare deletion can use $q$
while the graph for $H_S$ only needs $t$.

Finally handle the explicit entries not already served, taking one per distinct
value. Choose a member by an explicit entry, a qualifying input for a row, or
the empty list from a power instruction. Existence of a qualifying input is
decidable by §2, and finite words can be searched for one. Adjoin these ordered
pairs explicitly. Thus the graph has exactly the required domain and values. No
choice principle was used in the construction. $\square$

## 8. Can we still transfer finite tests?

**Theorem 3.** Given finitely many specified names we can take $n,r,m$ and a
translation $J$ from ordinary lists to names satisfying

$$
\begin{aligned}
J(c(a))&=a &&\text{for every specified name},\\
J(u)=J(v)&\ \Longleftrightarrow\ u=v &&\text{for all ordinary lists},\\
J(u)\in J(v)&\ \Longleftrightarrow\ u\in v &&\text{for all ordinary lists}.
\end{aligned}
$$

_Proof._ Include $W$ and close the list under explicit entries and arguments. As
in the
[one-object transfer](leaving_out_one_object.md#6-finite-transfer-with-a-moving-list-of-reservations),
we will reserve the results of the large specified names for their intended
values. We must also reserve all of

$$
d_R\longmapsto D_R\quad(R\subseteq r),\qquad
u_S\longmapsto N_S,\quad v_S\longmapsto H_S
\quad(e\ne S\subseteq n).
$$

### 8.1 Why the reservations agree

Take cutoffs for Theorem 1 on the fixed list, the size and position bounds of
§§4–5, and the uniform comparisons of Lemmas 4 and 5. More precisely we use the
following facts.

- For any specified name and every $R\subseteq r$, inclusion both ways with
  $d_R$ has the uniform tests in the proof of Lemma 4. For every nonempty
  $S\subseteq n$ use Lemma 5 for the two family leaves. Each test agrees with
  actual inclusion by fixing the particular finite parameter and applying
  Theorem 1. Its uniformity then gives agreement at the chosen cutoffs for all
  the indicated parameters together.
- Take $n$ beyond all positions in any nonempty $S$ for which $N_S$ or $H_S$
  equals a specified name. Take $r$ beyond the omissions of any specified
  cofinite value. These are finite requirements. Each leaf determines its input
  by §4.1 at fixed inputs, and Lemmas 1, 4 and 5 decide the equality searches.
  Also take $r$ beyond every fixed position in a written test.
- For comparisons among the additional leaves themselves, take $m$ sufficiently
  late after choosing $n,r$. Only finitely many pairs remain. For each fixed
  pair the literal readings depend only on $m$ once the relevant inputs fit.
  Apply Theorem 1 at arbitrarily enlarged auxiliary first and second cutoffs.
  The literal lists for that pair stay identical at the original $n,r$ for all
  sufficiently late $m$, so their inclusions agree there as well.

Require that every reserved input have more entries than all written brace
sizes, expanded constant sizes and row thresholds, and be no earlier mark. Lemma
3 and §4.1 permit these bounds. Every reserved input is thus assigned a unique
value up to equality, and conversely. In particular $m$ is reserved for $W$.

Use the specified value at a reservation, choosing the first writing in case of
repetition. At any other input take the plain list of the translations of its
entries. A plain specified name cannot collide with a reservation by the
inclusion agreements. Induction therefore proves recovery. A reserved output is
infinite and an unreserved one finite. To prove injectivity on unreserved inputs
match translated entries in both directions and apply induction on the two
lists.

### 8.2 Finite or cofinite?

All earlier marks are fixed by $J$. If an output is a mark then its input is
unreserved, and all its entries translate to marks. By induction they are
unchanged earlier marks, so the input equals the output. It cannot be $m$, which
is reserved, or any later mark, which would have $m$ as an entry.

Consequently

$$
J(u)\subseteq W\quad\Longleftrightarrow\quad u\subseteq m.
$$

For reserved inputs this is agreement on inclusion with $W$. For unreserved
inputs it follows from the fact just proved about marks. Among sublists of $m$
the reserved ones are precisely the $d_R$ for $R\subseteq r$. Indeed each
specified infinite subset of $W$ is cofinite with all its omissions below $r$,
and the two family leaves are not subsets of $W$. Thus all other sublists of $m$
translate to themselves. For every sublist, membership at each earlier position
is preserved.

This proves membership preservation on all three additional kinds of reserved
containers. For $D_R$ use the earlier marks and their omissions. For $N_S,H_S$
use the displayed equivalence and the positions of $S$, all earlier than $m$.

Conversely $D_R$ is in the image of $J$ precisely at $R\subseteq r$. For
nonempty $S$, the values $N_S,H_S$ are in the image precisely at $S\subseteq n$.
All these values are infinite, so this follows from the complete list of
reservations and our choice of bounds.

### 8.3 The row test under translation

For each specified row, $J(v)$ is an output exactly when $v$ is an output of its
finite calculation. To check this, observe first that translation commutes with
the bounded braces in the templates. They are too small to be reserved.
Conversely, if a translated output matches a template, descend through those
braces. Each such brace has only unreserved preimages, so each required leaf has
a preimage. This gives the following checks.

- For an ordinary row all variable marks must have preimages. They are earlier
  marks.
- For a finite group row $S$ must have a preimage. This is an unreserved sublist
  of $m$, unchanged under translation. Its first member and first missing
  position are earlier marks.
- For a deletion row a preimage of $D_R$ requires $R\subseteq r$. The sublist
  $R$ itself is unchanged since it misses the last mark below $m$. Its tuple
  entries, first member when used, and first omission are earlier marks.
- For a family row a family leaf forces $S\subseteq n$. This gives all
  preimages, including that of $D_S$ if needed.

Thus the required inputs satisfy the same conditions. In each case the forward
translation of the recovered template gives $J(v)$, and injectivity identifies
its finite value with $v$.

Finally for all specified large $a$ prove together

$$
\begin{aligned}
J(u)\subseteq a &\ \Longleftrightarrow\ u\subseteq c(a),\\
J(u)\in a &\ \Longleftrightarrow\ u\in c(a).
\end{aligned}
$$

Induct on $u$. Inclusion on a reservation is the agreement of §8.1. Otherwise
use membership for the smaller entries. Now for membership use recovery and
injectivity at explicit entries, the row test just proved, and inclusion at this
same input for each argument. This settles all specified large containers.
Section 8.2 covers the additional reservations. Membership in every other
translated container follows by plain translation and injectivity. $\square$

The
[substitution argument](one_power_set_for_all_the_trials.md#53-what-is-left-of-the-earlier-dependence-condition)
therefore still applies under its restriction on dependencies. Any finite
membership cycle is excluded by Theorem 1 at common cutoffs.

## 9. What if the condition looks inside the group?

We can now collect **all finite groups with no consecutive pair**. Forbid the
pattern of §2.3. Theorem 2 even gives the families of subsets meeting or
avoiding each such group. Here is a small change of the question that defeats
this interpretation.

> Take all finite groups in which no consecutive pair ends at the greatest
> selected mark.

For a group $X$, exclude it precisely if there are $i,j\in X$ with $i\in j$, no
$h\in j$ with $i\in h$, and every $z\in X$ equal to $j$ or a member of $j$. On
marks membership is strict order. This is a bounded formula. The empty group
passes.

Suppose the requested family had a name. Take the pattern test for large finite
nonmarks in §6.1. For each of its finitely many patterns that can occur at all,
take one witnessing tuple. We can find them by the order test and finite search.
Combine their entries into a single group and add enough marks to exceed the
size bound. Every finite extension gives the same answers. Each possible pattern
in the test already occurs, and the others can never occur.

Leave a gap past the group. Add two later marks, in one case consecutive and in
the other separated by a gap. Both extensions are nonmarks of the same size.
Just one should be retained. The test cannot tell them apart, proving failure of
this instance of Separation.

Replacement on $\operatorname{Fin}(W)$ asks for the same family if we send a
group passing the test to itself and every other group to $e$. The output is
unique for each input, and the empty group itself passes. Thus the image would
be exactly the requested family.

Lemma 1 decides the question for each input. Collecting all the answers in one
set fails in this interpretation. This gives no impossibility result about the
space axioms.

The argument uses structural identity, induction on finite writings and ordinary
logic including classical cases. A single writing records the omissions at every
finite size. We used no arithmetic form of Equal Contribution, external choice
principle or assumed set universe.
