# Families Without Individual Definitions

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Suppose we give a question every individual subset of the base as a possible
parameter. May some family of those subsets still be beyond every definition by
such questions? We give a construction in which this happens repeatedly. Even
after naming any finite group of the new families, none of the others is
definable from them and individual subsets. There is no depth bound in this
assertion.

We retain the power sets, choice functions and answer sets of the previous
construction. We can also quantify over all families of subsets in collecting
answers on the base, through any fixed depth. The proof uses partial assignments
of answers. We give the argument directly, including how to find the
assignments, how to combine them and what can still be recovered from a
definition in their presence.

## 1. Is it necessary to name a family by an earlier question?

Use $M,B,p$ from
[Questions with Any Family as a Parameter](questions_with_any_family_as_a_parameter.md).
We will first do the work with just two kinds of arguments, members of $M$ and
rows giving their membership in a subset. In the resulting set interpretation
$B$ contains exactly the members of $M$ and $p$ is the power set of $B$. The
earlier construction let us use any $F\subseteq p$ as a parameter. But it
required **every such $F$** to have a definition of bounded depth on the two
kinds of arguments. This gave a
[diagonal on the codes](questions_with_any_family_as_a_parameter.md#5-where-is-the-new-diagonal).

We will remove even the assumption that **some** formula of the two kinds with
individual parameters can describe a given $F$. An arbitrary new predicate could
destroy the power set we already have. For example its answers on a designated
list of subsets might give a pattern absent from $p$. We therefore have to prove
that the new answers can be given together.

### 1.1 What we will prove

Say a formula on $M$ and the rows is **ordinary** if it uses the base tests, row
application, equality and quantification over the two domains. Parameters of
both kinds are allowed. If we name some families as well, the formula can ask of
any row whether it belongs to any named family.

**Theorem 1.** There is an interpretation with the conclusions of
[the previous Theorem 1](questions_with_any_family_as_a_parameter.md#12-the-quantifiers)
for any prescribed finite depths there, with the following additional
properties.

1. There are families $F_i\subseteq p$ indexed in the proof by the finite
   records. Given any one index $i$, no ordinary formula, even with any finitely
   many other $F_j$ named, defines $F_i$. All the individual members of $B$ and
   $p$ remain available as parameters.
2. The earlier tests on $p$ can also name any finite group of the $F_i$. We can
   include the particular missing family of the previous diagonal, using its
   bounded question at the prescribed earlier depth.
3. Put $q=\mathcal P(p)$. On any subset of $B$ we can collect the answers to
   questions with quantifiers over $B,p,q$ and with parameters from these
   domains, through any further prescribed finite depth. Here count both $p$ and
   $q$ quantifiers along a path. There is no count on quantifiers over $B$. With
   outputs in $B$ the graph and range conclusions hold too.

The nondefinability in item 1 concerns the two domains. Quantifying over all
families is allowed in item 3. Also, a finite record used in the proof to
request a particular family need not give a definition of that family **within
the two domains**.

We use the
[same proof convention](questions_about_subsets.md#11-what-stays-fixed) and the
[relative base coding](questions_with_any_family_as_a_parameter.md#2-keeping-the-earlier-objects).
Thus we can work with finite positions $D$ for $M$ and use its supplied graphs.
We write $X(u)$ for a row answer and use pairs of positions to record tables. An
initial position, an order with finite predecessor segments and the next
position all come from the construction of $D$. The argument about choices of
witnesses below is given in full to avoid assuming a choice principle in the
proof.

## 2. Partial assignments

Begin with the range $C$ from
[Lemma 1 on the common range](questions_about_subsets.md#2-finding-a-common-range-of-answers),
with its order and the desired initial data. We need two of its properties.

- For each fixed formula on positions and $C$, allowing the order and
  parameters, the condition on a free position gives a row in $C$.
- An inhabited condition on $C$ expressible in the outer proof has a first
  witness in the order.

In particular finite tuples of rows, columns of a row and copies of a given row
with new tags are available. We will later pass to a range $H$ supplied on
finite labels. For now the definitions below are given in either range, using
just the rows of that range.

A **condition** is a row coding a partial assignment of yes or no to questions
$$
G(i,X), \qquad i\in D,\quad X\text{ a row}.
$$ Use positions for the entries. At an occupied position record $i$, a bit, and
all the answers of $X$ as a column. Require agreement at repeated arguments,
comparing $X$ by all its answers. A condition extends another if it keeps all
its assignments, with no requirement on how it lists them. Write $s\le r$ when
$s$ extends $r$. Validity and extension have fixed ordinary formulas. We can
keep malformed entries out by requiring exactly one label and bit at each
occupied position. The empty condition works.

We can take the union of any two compatible conditions using tags. In particular
we can assign a previously unused argument either answer. For each fixed $i$
some $X$ is unused in a given condition. At each position take the opposite of
the answer there of the recorded row at that very position, using the empty row
for a blank. The resulting row disagrees with every listed row. This is an
ordinary definition on positions.

### 2.1 What answers can we guarantee?

Expand the ordinary language by the binary question $G$. Use as logical
operations negation, conjunction and existential quantification over either kind
of argument. Write $s\Vdash\varphi$ and say $s$ **forces** $\varphi$ according
to the following recursion.

- For an ordinary atom use its actual truth. For $G(i,X)$ require the
  affirmative assignment in $s$.
- For a conjunction force both parts. For an existential statement force its
  body at some witness in the indicated domain.
- For a negation $\neg\psi$, require that no extension forces $\psi$.

Throughout we use assignments to the free arguments. For each fixed formula this
is a fixed ordinary test of the condition and the supplied arguments, since the
last clause quantifies over condition rows. It uses no order of rows. The
definition is our direct use of forcing in this proof. No existence or
preservation theorem about forcing is assumed.

Extension preserves forcing by induction. A condition cannot force both a
formula and its negation. Every condition has an extension forcing the formula
or its negation. If some extension forces the formula use it, and otherwise the
starting condition already forces the negation. For a formula with no $G$ at
all, every condition forces it just when it is true, by induction using the
unchanged quantifier domains.

### 2.2 Can we settle a whole row together?

**Lemma 1.** In $(D,C)$, for each fixed formula $\psi(u)$ of the expanded
language, allowing parameters, every condition $r$ has an extension $s$ and a
row $Y$ such that at all positions $u$, $$
\begin{aligned}
Y(u)&\ \Longrightarrow\ s\Vdash\psi(u),\\
\neg Y(u)&\ \Longrightarrow\ s\Vdash\neg\psi(u).
\end{aligned}
$$

_Proof._ Starting with $r$ use at each position the first extension of the
previous condition deciding the formula at that position. It exists by §2.1 and
the order of $C$. The test for this step is fixed. Through each finite position
the result is unique. A finite record of the steps uses a finite tuple of rows
with tags, so the result at a variable position is specified by one formula in
$(D,C)$ with the order. Existence of the record for each position follows by
adjoining one step. We can therefore give one row with the conditions as
columns, by requiring at an input the answer of the unique result at the
indicated position. This is a use of the first property in §2.

Read all their entries together by pairing the position of the condition with
the position within it. The assignments agree, since each condition extends all
its predecessors. This gives $s$ in $C$, and the affirmative decisions give $Y$
in $C$ by the same property. Extension preserves the decisions. $\square$

Notice that the **statement** of Lemma 1 is an ordinary sentence after universal
closure of the parameters and expansion of the fixed forcing clauses. It
mentions neither a sequence of chosen witnesses nor the order. The order was
used to prove the sentence.

## 3. A range on which we can meet the requests

Fix for the moment a finite list of formulas $\psi$ as in Lemma 1. We will
specify a sufficient list in §4. Use
[Lemmas 2 and 3 for a fixed depth](questions_about_subsets.md#21-how-much-truth-can-we-test-at-once)
to take a range $H$ given on finite labels which agrees with $(D,C)$ on the
finitely many resulting ordinary sentences. Use a depth at least as large as all
the expanded sentences need. We can also require agreement through any further
fixed depth of ordinary questions. We retain the given base data.

This gives Lemma 1 **in $(D,H)$** for the indicated formulas, with all
parameters from there. We need no claim that the forcing relations in the two
ranges agree for unrestricted formulas. Conditions will from now on be rows of
$H$. Ordinary depth zero closure gives their columns, finite tuple operations,
consistent unions of two tables and the unused row from §2. The ordinary tests
of row equality ignore repeated labels.

### 3.1 Independent decisions

Use a list of requests on finite records in the outer proof, keeping one
condition at a time and always extending it. The first condition is empty.

1. For every expanded formula at every assignment decide it by §2.1.
2. For each $\psi$ in the finite list, at each assignment to the parameters
   other than $u$, make the simultaneous decision of Lemma 1, with a row in $H$.
3. For every $i$, every formula $\varphi(X)$ with parameters using just the
   other named families, and every assignment to those parameters, require a
   disagreement between $G(i,X)$ and $\varphi(X)$ at some row $X$. Here a name
   for family $j$ means the atom $G(j,Z)$ with $j$ a **fixed** index different
   from $i$.

The last request is always possible. Choose a row $X$ unused for $i$ in the
present condition. Decide $\varphi(X)$ by an extension. Delete from that
extension all new entries with index $i$, then assign $G(i,X)$ the opposite
answer. To justify the deletion, the forcing of a formula using only fixed
indices in a given finite group depends only on the restriction of the condition
to those indices. At atoms, conjunctions and existentials this follows directly
by induction. At negation, if one condition had an extension forcing the body,
take just its restriction to the group and combine it with the other condition
agreeing there. The two are compatible. By induction we would again force the
body. The argument works in either direction. Restriction and union of these two
tables use only depth zero tests.

All the requests, even the first and third with **unbounded** formula depth, can
be made on one list. At this point $H$ has finite labels in the outer proof. On
a given finite formula tree keep slots for a condition label and an assignment
of labels or positions. Use the equations of §2.1 at each occurrence, ranging
over the valid labels of extensions at negation. The
[truth table argument on finite records](all_questions_on_the_base.md#22-satisfaction)
applies. For any actual formula the table exists and is correct by induction on
that tree. We therefore have one outer test on formula records. This reasoning
gives no table of that kind **in $H$**.

We can take the first successful witness records at each request, including
records for all the data needed there. Thus each finite part of the schedule is
uniquely specified by finite recursion. Give a positive answer to $G(i,X)$ when
some reached condition assigns it. The atom request ensures it is settled, since
an unassigned atom can always be made affirmative and hence its negation cannot
yet be forced. Answers agree on equal $X$.

**Lemma 2.** In $(D,H)$ with these answers to $G$, an expanded formula is true
exactly when some reached condition forces it.

_Proof._ Atoms follow by definition. At a conjunction take the later of any two
witnessing conditions. At an existential use the same witness on the two sides,
by induction. A reached condition forcing a negation excludes every reached
condition forcing the body, by common extension. Conversely if the body fails,
by induction no reached condition forces it, so the request to decide the body
must force its negation. $\square$

It follows that the formulas on the finite list give rows in $H$, at every
allowed parameter assignment. Also, with $F_i(X)$ defined as $G(i,X)$, request 3
proves the asserted independence. The proof did not require a row listing $H$,
or a completed condition in $H$ making all the decisions.

## 4. How many formulas suffice?

We need $H$ to have answer rows for **every** expanded question on one finite
position through a prescribed depth $k$ of row quantifiers. We allow the index
in $G(i,X)$ to vary over positions in these computations. The independence in
§3.1 uses fixed indices for a different purpose.

**Lemma 3.** A finite list of formulas in §3 suffices for this closure. There is
also a single expanded formula $V_k$ evaluating variable expanded questions
through depth $k$.

_Proof._ First include the formula $G(u,X)$ on the list. For each fixed $X$ its
answers are now available as a row. Thus a depth zero question with given row
parameters reduces to an ordinary depth zero question with additional rows. Its
answers on positions are available in $H$. Use the syntax with row variables as
the only row arguments at atoms, expanding any abbreviations before counting
depth.

For a uniform $V_0$ use a proposed row of truth entries on subformula
occurrences and assignments of finite arguments, with the tuple of row
parameters held fixed. At a $G$ atom require the prescribed answer on the
indicated index and parameter column. Each column exists by ordinary closure. At
each particular formula the truth row exists by the depth zero result and finite
substitution of the actual subformulas. The usual induction gives correctness of
the reader.

Given the text of $V_j$, include **one more** formula in the list. With free
position $\rho$ for a finite assignment, parameters for a body code $c$, a slot
and a tuple of row arguments $t$, ask whether there exists a row $X$ such that
$$
V_j(c,\rho,t[X])
$$ holds. Here $t[X]$ is the tuple with the indicated slot updated. Use a
quantified row for that tuple and check all its columns, keeping a canonical
empty default off the tuple. The update always exists by the ordinary
operations. A position can encode a whole assignment since it is a finite
record.

For a question through depth $j+1$ stop at each first row quantifier, writing
universals by negated existentials. Use the newly obtained row at the
appropriate finite assignment to that occurrence. The rest of the formula has
only finite quantifiers with those rows available, so its answers form a row.
This argument works for every actual subformula. Consequently at depth $j+1$ we
can again ask for a truth row on the remaining occurrences and all finite
assignments, using the displayed test at the stopping occurrences. This gives
$V_{j+1}$ and verifies it by induction. The construction of the texts is finite
for the specified $k$. We make the list **before** applying §3, and the
verification just given then applies in the resulting expansion. $\square$

The proof needs no assertion that the formula $V_k$ itself has depth at most
$k$. It uses only the existence of the indicated rows and correctness of the
earlier reader.

## 5. Putting the families in the interpretation

Choose a finite depth $d$ for the tests on $L_1$ in the
[preceding construction](questions_with_any_family_as_a_parameter.md#3-admit-questions-using-the-whole-power-set).
It can exceed the requested depth there. Use every question of this depth or
less with **any finite group of named $F_i$** in addition to members of $M$ and
individual rows. Each such formula has a finite record. All answers can be read
in the proof from the table of $H$ and the outer condition defining $G$.
Continue to use all the earlier test forms above $L_1$.

Here is the distinction between two uses of $G$. Within a question defining a
family we permit any finite group of the separate predicates $F_i$. The proof
can mention $G$ with a variable index to evaluate **all** these questions. We do
not infer that the joint assignment of the $F_i$ is itself a family in the
interpretation. Section 6 examines the effect of still having such an assignment
in the proof.

### 5.1 Which families occur?

Take $k$ in Lemma 3 at least $d+e$, where $e$ is the requested depth for the
answers on the base with arbitrary parameters. We may increase $k$ further
below. A set $F\subseteq p$ now corresponds exactly to a question through depth
$d$ on a row variable, with parameters of the indicated kinds and finitely many
$F_i$ named.

Indeed, the part of a family on $M$ is an individual row. Its part on the new
subsets is an admitted test. Combine them by the depth zero test of having an
old value. Conversely take any such question. To give its trace on old values at
$a\in M$, ask for the row giving exactly the members of $a$ and apply the
question to it. This costs at most one extra quantifier, so gives a row by
Lemma 3. The two portions give a set. This also puts each $F_i$ itself into $q$.

For Union and the group of chosen members on $L_1$ we need just the two formulas
of
[the earlier projection lemma](questions_with_any_family_as_a_parameter.md#3-admit-questions-using-the-whole-power-set).
These cost at most $d+1$. All the proofs for higher levels work with the same
finite record requirements. For a question on $B$ through depth $e$ with
arbitrary set parameters use the same
[atomic translations](questions_with_any_family_as_a_parameter.md#4-which-new-instances-of-separation-hold)
with the finitely many relevant $F_i$. They cost at most $d+e$ on any path. On
$p$ use the tests through depth $d$ just given.

For any **earlier specified** depth $d_0$ the formula in
[the preceding diagonal](questions_with_any_family_as_a_parameter.md#5-where-is-the-new-diagonal)
has a fixed finite text using just the two domains and base tests. Take $d$
large enough to include that text and at least $d_0$. Thus the family for that
question, evaluated on the present domains, is available. This is stronger than
retaining its answers on an older list. Independently, request 3 in §3.1
excludes any ordinary definition of the new $F_i$ at **any** finite depth.

### 5.2 Quantifying over all the families

Use a row to code a question of §5.1, its base data, the fixed indices in its
atoms and its tuple of row parameters. These use only finite records and a
finite tuple of rows. Every such description has a code. For a malformed code
take the empty family. We have one expanded formula $$
A(c,X)
$$ reading membership of the row value $X$ in the family given by $c$. Use $V_d$
with the indicated parameters and the indices at the atoms. In particular a
different choice of the finite group of predicates requires no change to the
formula $A$.

To translate a question involving $q$ use these codes wherever a family is
requested. Here are the details needed for comparisons between different
domains. Every member of $B$ is itself a subset of $B$, by transitivity of $M$.
Thus $$
B\subseteq p,\qquad p\subseteq q.
$$ A variable in $B$ has its membership row. A variable in $p$ has that row
directly. To test whether a member of $p$ belongs to another, use the
[old-value test](questions_with_any_family_as_a_parameter.md#21-the-first-new-sets).
A variable in $q$ tests for a member of $p$ by $A$. Consequently we can compare
any two arguments for equality by checking their members throughout $p$. To use
a member of $q$ as a proposed element, ask for a row with that same value and
use the test just given on it. This works because every possible container here
is a subset of $p$. Extensionality supplies the asserted equivalences, including
when several codes give the same answers.

These are finitely many fixed atomic translations. Quantification over $q$ uses
a row quantifier over codes. Every such code gives a family, and every family is
available by some code. Induction on a question gives agreement. Each path of a
question of prescribed depth $l$ uses at most $l$ row quantifiers before an
atomic translation. Use base codes directly for $B$ variables, doing any
conversion to rows inside the atoms. Thus we need $k$ at least $l$ plus the
largest depth in these finitely many translations. All the texts they use,
including $V_d$, were constructed independently of this increase of $k$.

Now Lemma 3 gives the answer row on the base. Ordered pairs in $M$ and
quantification over the first coordinate give the graph and the range as before.
This proves Theorem 1. $\square$

### 5.3 Could one family encode every new family?

There is no ordinary formula with any fixed finite list of parameters from $q$
such that varying the parameters from $B,p$ gives every family, if quantifiers
range only over $B,p$. Indeed replace those fixed family parameters by their
descriptions from §5.1, using the same membership and equality reductions as
above on each separate description. Only finitely many $F_j$ now occur. Choose a
different $i$ and apply §3.1. Even supplying a different ordinary formula for
each desired family would fail if the fixed group of named families were the
same throughout.

## 6. Can we still recover the ordinary definitions?

The last conclusion concerns **all** families. To make a diagonal, could it
suffice to describe just those families which have some ordinary definition? It
would be enough if the diagonal itself had an ordinary definition. We now show
that this happens.

**Theorem 2.** Suppose every family in $q$ can be described using one fixed
formula $A(c,X)$ in the expanded language with the joint assignment $G$,
allowing row codes $c$ and finite data. Assume $G$ was supplied as in §3, with
its decisions for arbitrary expanded formulas. Then some ordinary formula on a
row input fails to give a family in $q$. In particular bounded Separation on $p$
still fails in Theorem 1.

_Proof._ Use a code $z$ in $H$ storing both a condition $r$ in $H$ and a
parameter $c$ for $A$, incorporating any other finite data. Define an
**ordinary** test $$
U(z,X)\quad\longleftrightarrow\quad
\exists s\in H\ (s\le r\ \land\ s\Vdash A(c,X)).
$$ Check the condition and coding requirements and use a negative answer on
failures. This is one fixed formula. In particular, at occurrences of $G$ the
forcing test just looks for the assignment in the proposed condition. It does
not have to read any of the actual new families.

Let $\psi(X)$ be an ordinary question with parameters whose answers do form a
family in $q$. By hypothesis some $c$ gives exactly those answers by $A$.
Express agreement as the absence of a witness to either kind of disagreement. By
Lemma 2 some reached condition $r$ forces both absences. Use this $c,r$ for $z$.

For each $X$ with $\psi(X)$ true, a reached condition forces $A(c,X)$ by
Lemma 2. A common continuation with $r$ witnesses $U(z,X)$. When $\psi(X)$ is
false **every** condition forces $\neg\psi(X)$ by the last observation of §2.1.
So any extension of $r$ forcing $A(c,X)$ would force a witness to a forbidden
disagreement. This proves $$
\forall X\in H\ (U(z,X)\longleftrightarrow\psi(X)).
$$ Only the forward search in the true case required a reached condition. The
negative case excluded all the extensions, including those never used in the
construction.

The ordinary question $\neg U(X,X)$ therefore cannot give a represented family.
If it did, at its code $z$ we would have $U(z,z)\longleftrightarrow\neg U(z,z)$.
All the ordinary tests use only the two indicated domains and the supplied base
graphs, so their set translations are bounded. $\square$

There is no conflict with the independence result. The formula $U$ need only
read the families already definable without the new predicates. In particular it
need never give the answers of **any** of the independent $F_i$.

The proof isolates two separate restrictions. We removed the need for each
family to be definable in the earlier language, even when the parameters there
are left free. We still gave all families a common description using one joint
assignment that arose by the specified partial decisions. Changing how many
independent indices we use cannot by itself address Theorem 2 while retaining
its hypotheses. The theorem makes no assertion about an arbitrary representation
with no such joint description or decision rule.
