# Proofs with Families at Every Finite Level

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a proof can take a pattern of possible answers, a family of those
patterns, a family of those families and so on. Each proof can go as high as it
likes. At every level allow a new family defined by any formula, even one
quantifying over still higher levels. Does that give enough proof reasoning to
derive ZFC?

We specify a calculus with all these permissions. It can verify its own proofs
up to **each separately specified level**. There is nevertheless one finite list
of set axioms such that a provable interpretation of that list would give an
outright contradiction in the calculus. The list uses neither Replacement nor
Choice nor Foundation. The distinction turns on how a proof handles a level
supplied as a variable.

## 1. What can we do with a whole family?

Given a system of answers, we can ask whether it answers yes at any address.
Given a family of systems we can ask whether some member answers no everywhere.
We can form a new family of all families that pass this last test. It is natural
to try to use the result in the next question.

The
[space formalization, §5](../../space/formalized.md#5-records-and-consistency)
expressly allows proofs to range over all finite expressions and all completions
of a record. A completion has a description by a predicate on writings, with a
condition for being lawful. Here we deliberately grant much more in a proposed
proof language. We put no effectiveness condition on the answers or their
membership in families. The proofs themselves are finite.

### 1.1 The calculus $H$

Use the following simple types.

- The ground type $N$ has zero and successor. It serves to index finished
  writings.
- From $\sigma,\tau$ form a product $\sigma\times\tau$.
- From $\sigma$ form a predicate type $P\sigma$. Its objects can be applied to
  objects of type $\sigma$.

Use variables at each type, pairing and the two projections. Atomic formulas are
equality at a type and predicate application. Use classical first-order natural
deduction with equality at these sorts. Add the following axioms, allowing
parameters.

1. Zero is no successor and successor is injective. Use induction on $N$ for
   every formula.
2. The projections of a pair are its entries, and pairing the projections
   recovers the pair.
3. Predicates agreeing at every argument are equal. For every formula
   $\varphi(x)$ with $x$ of type $\sigma$ use $$
   \exists U:P\sigma\ \forall x:\sigma\
      (U(x)\leftrightarrow\varphi(x)),
   $$ with $U$ fresh.

These are types in the proposed language. We have assumed no set of all their
values in our argument about the language. We grant a ground arithmetic to test
a stronger proposal. Its indices can be written as
[Collection numerals](a_finite_proof_of_infinity.md). We do not infer the
comprehension axioms from the existence of those writings.

Give $N$ height zero. The height of a product is one more than the larger height
of its two types, and applying $P$ adds one. There are finitely many type
expressions up to each fixed height. There is no fixed height limit on $H$.

For example, if $r$ has type $PN$, the condition $\forall i:N\,\neg r(i)$
defines a family of type $P(PN)$. A condition on those families can in turn
define an object of type $P(P(PN))$. Equality of families is already available
in the language.

### 1.2 The test

Allow each set name to consist of any fixed finite tuple of entries of any of
these types. Validity, equality of the values named, and membership are three
formulas of $H$. Require a nonempty domain, an equivalence for equality and
substitution in both places of membership. Translate the set quantifiers by
ranging over valid names. Allow parameters if the proofs supply them for the
entire list being interpreted. There need be no unique name for a set. The
proofs may use types higher than any in the interpretation.

**Theorem 1.** There is a fixed finite list from Extensionality, Empty Set,
Pairing, Union, Infinity, Power Set and instances of Separation with this
property. Given $H$ proofs of such an interpretation of the list, one can
construct an $H$ proof of falsehood.

Thus if $H$ is consistent it cannot prove such an interpretation of ZFC. We
prove the implication about finite proofs. We have no need to assume the
consistency of $H$, or of ZFC, in proving that implication.

The earlier [finite obstruction](a_finite_obstruction_to_interpreting_zfc.md)
used a particular model of a language with just writings and their predicates.
That model need not support our higher types. We give a new argument. The
crucial step will be to give each proposed proof its own bound _inside_ the set
argument.

## 2. A question about the proof checker

We spell out how to handle syntax because there will be different
interpretations of the indices, and no reason for them to agree on all their
objects.

### 2.1 Finite calculations

Every fixed primitive recursive calculation on indices has a graph expressible
in $H$, with provable existence, uniqueness and defining equations. Here
primitive recursion permits zero, successor, projections, composition and
recursion with parameters.

For the recursion step, suppose the initial value $f(x)$ and the step $h(x,i,y)$
have already been justified. Fix the parameter tuple $x$. Take the intersection
$R$ of all predicates on $N\times N$ containing $(0,f(x))$ and closed under

$$
(i,y)\longmapsto (i+1,h(x,i,y)).
$$

This is a comprehension formula quantifying over predicates. The result is
closed. The initial pair together with the images of all pairs in $R$ give
exactly $R$. Indeed they lie in $R$ and already form a closed predicate, since
stepping from any of them is stepping from $R$. Induction on $i$ now proves
existence and uniqueness of $y$, and the equations follow. This handles
arbitrary fixed nesting of the definitions. Consequently $H$ can verify any
actual calculation on literal inputs by a finite proof using the equations.

### 2.2 What is checked?

Fix a coding once. One can use zero for a blank and

$$
J(i,j)=(i+j+1)^2+i
$$

for an ordered bracket. Both inputs are smaller than the result. For a fixed sum
$s$ the results are between $(s+1)^2$ and $(s+1)^2+s$, below $(s+2)^2$. Thus the
sum and then the two entries are unique. Bounded searches decode brackets, with
a failure flag for unused codes. Lists are blank or a bracket of a head and a
tail. Use distinct numeral tags for the following constructors.

- Code each type by its constructor and argument types. A variable has a type
  code and a numerical index. A binder gives its variable.
- Code terms by variable, zero, successor, ordered pair and the two projections.
  Code formulas by the two atoms, falsehood, conjunction, implication and
  universal quantification. Other connectives and quantifiers can be expanded
  classically.
- A proof node contains a finite list of open hypotheses, its conclusion, its
  rule, any subsidiary data and the list of its immediate proofs. Use
  assumption, weakening, the introduction and elimination rules for conjunction
  and implication, universal introduction and specialization, explosion and
  double-negation elimination. Use reflexivity and substitution of equals.
  Include the axioms of §1.1 as leaves. Use the same hypotheses in parallel
  premises, weakening as necessary. Implication introduction discharges the
  additional hypothesis. Universal introduction requires the variable absent
  free from the hypotheses. Substitutions must be free for the indicated
  variable. Supply the formula and terms of any schema or substitution as data
  at the node so that matching requires no search for an unknown formula.

Check the types, free variables, side conditions and displayed equations of the
rule at every node. Require a closed conclusion with no hypotheses at the root.
Malformed data fail. Put $c(p,u)=1$ for a successful proof check with proof $p$
and conclusion code $u$, and zero otherwise. Let $d(x)$ be the code obtained by
substituting the numeral for $x$ in the one free ground variable of the formula
coded by $x$. Use a distinguished variable and return zero on an inappropriate
code.

These are primitive recursive calculations. More explicitly, list processing and
bounded search iterate one step per entry or per index up to the bound. For
parsing a tree, retain a list of answers for smaller codes and append the next
answer by inspecting the constructor and looking up its children. For
substitution with fixed term and variable, record also the free-variable lists,
checking capture when passing a binder. At a binder for the substituted variable
leave the body unchanged. The numeral for $x$ is built by $x$ successor steps.
Verify the proof tree from the leaves by the same smaller-code calculation. The
largest height appearing anywhere in a valid proof is computed along with the
check. Count the inferred type of **every subterm**, including an intermediate
pair immediately projected away. Count all types in hypotheses and subsidiary
data as well. Denote this height by $h(p)$, using zero for errors. All required
lists can grow during the calculation. No bound on the numerical size of the
_answers_ to a recursion is needed.

Only these fixed operations need graph formulas. The calculus has no symbol
which evaluates all primitive recursive definitions given their codes.

### 2.3 The sentence

Write the formula

$$
L(x)\quad\longleftrightarrow\quad \forall p:N\quad c(p,d(x))\ne 1 .
$$

Expand the function notation by the graphs in §2.1 **before** taking the code
$a$ of this formula. Put $G=L(\bar a)$, where $\bar a$ is the numeral for $a$,
and put $g=d(a)$. Thus $g$ is exactly the code of $G$. Literal calculation
proves in $H$ that

$$
G\quad\longleftrightarrow\quad\forall p:N\quad c(p,\bar g)\ne 1 .
$$

**Lemma 2.** From any actual $H$ proof of $G$ we can produce an actual $H$ proof
of falsehood.

_Proof._ Given the proof with code $k$, the calculation $c(k,g)=1$ succeeds.
Verify this particular calculation in $H$ by §2.1. Specializing the proved
sentence at $\bar k$ gives its denial. $\square$

We have used no assumption that the conclusions of all $H$ proofs are true.

## 3. What can a proof verify about other proofs?

**Lemma 3.** For each actual finite height $m$ there is an $H$ proof of

$$
B(\bar m) \quad\text{where}\quad
B(n)\ \longleftrightarrow\
\forall p:N\ (h(p)\le n\to c(p,\bar g)\ne 1).
$$

Moreover we can write such a proof from the given height.

_Proof._ Increase the working bound if needed to include the types in $G$. We
describe how to build the proof. At this point the bound is fixed while we are
writing it.

List the finitely many types through the working bound. For this fixed bound $H$
proves that every valid type code below or at the bound occurs on that list.
Unfold the height test through the given number of levels. At height zero only
the ground code passes. At each further level the two constructors use only
codes from the previous list, so literal calculation covers every combination.
For each type $\sigma$ an assignment of values to its named slots is a predicate
on $N\times\sigma$ that is the graph of a total function. Take a finite product
of all these assignment types, restricting to the indicated graphs. Call a valid
tuple an environment. We can supply one. Give each slot the default of its type,
zero at ground type, the pair of defaults at a product and the always-false
predicate at a predicate type. Changing a single slot is given by comprehension.
The types used to discuss these environments can be higher than the bound.

### 3.1 Evaluating the formulas

In $H$ form a table saying whether a formula code holds at an environment. At
the same time form, for each of the listed types, a table giving the value of a
term of that type at an environment. More precisely the first table is a
predicate of a code and an environment, and each further table has also a
proposed value as argument. Use no entries for invalid codes or types outside
the bound.

The tables are specified by the following clauses.

- For zero and variables use zero and lookup. For successor, pairing and
  projections use the indicated operations on the values of the immediate
  subterms.
- Equality compares the values of the terms at their type. Application applies
  the predicate value to the argument value. For falsehood give no entry. For
  conjunction and implication use their truth conditions.
- For a universal quantifier use the row of the body at **every** change of the
  bound slot, leaving the other slots fixed.

Each clause that refers to a varying type is a finite list of cases, one per
permitted type. For example, the quantifier clause at type $\sigma$ contains an
actual quantifier of type $\sigma$ in the proof we are writing.

For existence, first ask for the tables restricted to codes below $k$. The empty
tables work at zero. At $k$ add the specified rows using comprehension and the
previous tables. The referenced subexpressions have smaller codes. Induction
gives tables through every bound, unique up to agreement there, with a unique
value at each well-typed term. A second induction, or restriction to the smaller
bound, gives agreement between any two lengths on their overlap. Use
comprehension for the entries that appear in some such tables. This gives a
single evaluation for all expressions of the indicated heights. No choice of
tables has been made.

### 3.2 Verifying the rules

Induction on expression codes gives dependence only on free slots and the
substitution identity. Substituting a term free for a variable has the same
effect as inserting the term's value in the corresponding slot. For a variable
this is the slot update. For operations, atoms and connectives it follows from
their clauses. At a binder for that same variable the new value overwrites the
update. At another binder with a substitution to perform, the freedom condition
makes the inserted value independent of the bound slot. The updates then commute
and the same range of values is tested on both sides.

Now induct through a checked proof tree, requiring at each node that the
conclusion hold at every environment satisfying its hypotheses. Assumption and
weakening use inclusion of hypotheses. Conjunction and implication use their
clauses, including the extra hypothesis when introducing implication. Falsehood
has no satisfying environment and the checking logic is classical. Equality
substitution and universal specialization use the substitution identity.
Universal introduction varies a slot absent free from the hypotheses. The
product equations and extensionality hold at the actual listed types. The
numerical axioms hold at $N$.

Two checks account for entire schemes.

- An induction leaf supplies its formula code and environment. Apply induction
  to the condition that the indicated **table entry** holds when the numerical
  slot is varied.
- For a comprehension leaf at $\sigma$, form by comprehension the predicate on
  $\sigma$ given by the corresponding table entry with the input slot varied. It
  supplies the required witness, since its fresh slot has no effect on the
  defining formula.

Thus we use ordinary typed formulas for the checks even though the formula
_being checked_ is supplied as data. For the particular closed formula $G$,
expand its finitely many evaluation clauses. This gives $G$ itself. In
particular the graph formulas have their original quantifier ranges because the
required types were included.

It follows in $H$ that if $h(p)\le\bar m$ and $c(p,\bar g)=1$, then $G$. But $G$
denies success at this very $p$. This proves $B(\bar m)$. Each use of the finite
list of types in writing the proof was prescribed by $m$. $\square$

This proves more than the failure of each individual proposed proof. Each
assertion $B(\bar m)$ already covers proofs of arbitrary length and formulas of
arbitrary length within the height bound.

## 4. A variable height in the proposed set theory

We now make a **conditional deduction in the language of sets**. Assume
Extensionality, Empty Set, Pairing, Union, Infinity, Power Set and the
Separation scheme. This entire deduction will be translated as part of the test.
It provides no premises for the calculus $H$.

**Lemma 4.** In this set theory we can prove the numerical statement

$$
\forall p\in\omega \quad c(p,g)\ne 1
$$

for its own interpretation of the calculations of §2.1.

_Proof._ As in
[the internal arithmetic construction](limits_of_proofs_about_possible_answers.md#41-how-much-arithmetic-is-needed),
take the least inductive subset $\omega$ of an inductive set by Separation.
Induction for each formula follows by separating the members satisfying that
formula. Successor is injective since the union of a successor of a natural
number recovers the number. This uses transitivity of the natural numbers,
proved by induction. Zero is no successor.

We have products. The ordered pair $\{\{x\},\{x,y\}\}$ for $x\in X,y\in Y$
belongs to $\mathcal P(\mathcal P(X\cup Y))$. Separate out the pairs to make the
product. Functions are graphs selected from its power set. The intersection of
§2.1 is now a subset of a product of natural numbers, defined by Separation.
Thus all the fixed calculations have graphs with the same equations here.

### 4.1 The bound is allowed to depend on the proof

Suppose $c(p,g)=1$ and let $n$ be the larger of $h(p)$ and the fixed height
required for $G$. We need to evaluate only types through $n$. Build a sequence
of sets as far as $2n$.

$$
V_0=\omega,\qquad V_{i+1}=V_i\cup\mathcal P(V_i).
$$

Why is there such a sequence when $n$ is a variable? Apply induction to the
assertion that a function on the indices through $k$ exists with the displayed
initial value and successor equations. At zero take a singleton graph. Given the
graph through $k$, Power Set, Pairing and Union give the next value and let us
adjoin one ordered pair to the graph. The induction uses Separation on $\omega$
with the **existence of this graph** in the condition. The graph can have values
of unbounded complexity as $k$ varies.

This supplies one graph as far as the given $2n$. We never collect a set of the
graphs for all $n$.

### 4.2 Evaluating arbitrary internal type codes

Let $V=V_{2n}$. The values of a type of height $i\le n$ lie in $V_{2i}$. This
holds at zero. A predicate on a domain inside $V_j$ is a subset of $V_j$ and so
lies in $V_{j+1}$. An ordered pair of elements of $V_j$ lies in $V_{j+2}$. The
stages are increasing.

Consequently a table of type domains can be given as a subset of
$\omega\times V$. At the ground code use $\omega$. At a product code use the
product of the two earlier domains, and at a predicate code use all subsets of
the earlier domain. In the latter clause a proposed value belongs precisely when
all its members are in the indicated row. The bound just proved ensures that no
required value is lost. Exclude invalid codes and heights above $n$.

For precision, construct tables below a numerical code bound first. The next row
is specified by Separation using the earlier rows. Induct on the bound for
existence, uniqueness, the stated height estimate and nonemptiness of each valid
domain. Separate out the entries occurring in some initial table, as in §3.1. By
the same recursion the default values of the types have a graph contained in
$\omega\times V$.

The environments are now a **set** of graphs on the numerical variable codes
with values in $V$, using the appropriate type row at each valid slot. Use zero
at unused slots. The default graph provides an environment, and single-slot
updates are available by Separation. For the set $E$ of environments the truth
and term tables are subsets of

$$
\omega\times E,\qquad (\omega\times E)\times V.
$$

Use exactly the clauses of §3.1, replacing the separate cases for each actual
type by one test using its domain row. For a quantifier of type code $s$ range
over all $v\in V$ in row $s$ and update the indicated slot. The initial-table
argument again uses only Separation within fixed bounds.

Now the checks of §3.2 are uniform in $n$. For example, one Separation instance
forms the subset of the type domain where the given formula's entry holds. The
predicate domain contains it by the domain clause. Induction at a numerical
axiom uses Separation on $\omega$ with the truth table as parameter. The proofs
of the substitution identity and of correctness at each node are inductions on
codes with the same tables as parameters. None of this requires that every
internal code be the numeral for some writing we can externally produce.

For the particular conclusion $G$, expand its fixed clauses as before. Its
ground variables range over $\omega$, its product variables over the
corresponding products and its predicate variables over their power sets. Thus
the graphs in $G$ are precisely the calculations of the first paragraph of this
proof. The fixed computation $d(a)=g$ holds by the equations. We have obtained
the denial of $c(p,g)=1$ from that very supposition. This proves Lemma 4.
$\square$

The deduction uses only finitely many instances of Separation. In particular the
height, the code, the tower, the assignments and the tables occur as variables
in fixed formulas. The set axioms cited in this deduction are the finite list of
Theorem 1.

## 5. How does the conclusion come back?

Suppose we have the proofs required by the proposed interpretation. Translate
the finite deduction of §4 into $H$. The logical steps translate by induction on
the deduction. At a universal specialization supply the validity of the
argument. In a generalization discharge that condition. Substitution at
arbitrary formulas follows by induction from substitution at membership and the
equivalence for equality. Every abbreviation for a set operation denotes a value
proved to exist uniquely up to that equality. Work with witnesses for any
supplied interpretation parameters until the conclusion no longer mentions them.

We now have a theorem about the interpretation's own numbers. Perhaps some of
them have no connection at all to our indices. We need a transfer only in one
direction.

### 5.1 Relating the two zeros and the two successors

Use a product type $\rho$ for the tuple naming a set. A dummy ground slot can be
added if necessary. In $H$ let $R$ be the intersection of all predicates on
$N\times\rho$ satisfying the following two conditions.

1. They contain $(0,z)$ for every valid name $z$ of the interpreted zero.
2. If the predicate contains $(i,u)$ and $u$ names an interpreted number, it
   contains $(i+1,v)$ for every name $v$ of its interpreted successor.

Comprehension permits this intersection. As in §2.1 the initial and one-step
pairs obtained from $R$ exhaust it. They form a subpredicate of $R$ which
already satisfies the two conditions. Consequently every related name is valid
and names an interpreted number. Induction on $i$ shows that it has a related
name, and that all its related names have the same interpreted value. The
successor step uses existence and uniqueness of the interpreted successor. Every
name of the same value is related by the clauses. We have chosen no sequence of
representatives.

### 5.2 The checker respects this relation

For each fixed primitive recursive calculation, related inputs give related
results. For zero, successor and projections this follows directly. For
composition, pass through the intervening values. For recursion, induct on the
source index. The initial equations give the start. At a successor the two step
equations use related indices and previous results, so the assertion for the
step function gives related new results. This is an argument on the finite
definition of the calculation, using the equations on both sides. There is no
need to transfer the quantifiers over all predicates in the definitions of the
graphs.

In particular, if the source checker gave $c(p,\bar g)=1$, take a related name
for $p$. The numeral $\bar g$ is related to the interpreted numeral by its
finitely many successors. The interpreted computation must then give the
interpreted one, contradicting the translation of Lemma 4. Hence in $H$ we have
proved

$$
\forall p:N\quad c(p,\bar g)\ne 1.
$$

This conclusion is independent of the interpretation parameters, so we can
discharge the temporary witnesses. Section 2.3 gives $G$. Lemma 2 now produces a
finite $H$ proof of falsehood. This proves Theorem 1. $\square$

## 6. What if a proof ranges over all finished writings?

Section 3 supplies a striking example of the difference between the following
assertions.

- For every finished numeral $\bar m$ we can write a proof of $B(\bar m)$.
- We can write a proof of $\forall n:N\ B(n)$ in $H$.

If we had the second proof we could specialize it at $h(p)$ for an arbitrary
$p$, giving $G$ and hence a contradiction. The proof in §3 depends on its bound
even in the **types of the variables** it uses to reason about assignments. It
cannot generalize on that bound as if it were just a free numerical variable in
one derivation.

A proposed extra inference, the **omega rule**, accepts a proof of
$\forall n\,B(n)$ from separate proofs of $B(\bar m)$ for every finished
numeral. Even if we ask for one finite instruction supplying all the individual
proofs, §3 meets that demand. The rule would therefore let us prove $G$ in an
enlarged calculus. The checker $c$ still checks only the original finite proofs.
The new proof supplies no input to Lemma 2.

Would the same move settle ZFC? Consider the particular condition from
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md).
For each proposed classical ZFC certificate $w$ of falsity, let $B'(w)$ say the
finite checker rejects it. Each individual computation terminates. We can give a
finite calculation proving rejection **when the result is rejection**. If a
certificate passed, the calculation would instead verify acceptance. To justify
this use of the rule by calculations we therefore need to show that every input
gives the first outcome. This is exactly the consistency condition. In §3 we
supplied a reason valid at every height. The corresponding reason for the ZFC
checker is still missing.

## 7. Scope

A proof can use families as objects repeatedly at every finite type height in
this test. A fixed formula can quantify over whole families of possible answers.
Nothing in the argument bounds how many such quantifiers a proof may introduce,
or how many Similarity comparisons it may discuss.

For instance the
[scheme for distinguished respondents](one_representative_of_each_answer_pattern.md)
would suffice, together with Extensionality and Infinity, to give the finite
list of Theorem 1. Use the variant in §3.3 of that argument which avoids
Foundation. Thus the problem appears already in collecting objects distinguished
by a common supply of tests, before the issue of selecting representatives of
indistinguishable groups arises.

The theorem concerns finite derivations in the specified calculus. It leaves
open a proof language with different inferences, or one in which a single
variable ranges across all the levels with suitable operations. It establishes
no general limit on informal mathematical reasoning. In particular a permission
to _quantify_ over all finite expressions still leaves the question of which
_inferences_ establish such a quantified assertion. The distinction matters even
when every individual instance has a proof.

The new argument is a written proof. The earlier formal results about the
two-sorted language do not constitute a Lean verification of the higher-type
argument.
