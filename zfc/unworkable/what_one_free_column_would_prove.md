# What One Free Column Would Prove

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Given a family of subsets, keep every subset that agrees with a member of that
family outside one specified column. In the preceding paper the construction
worked for finite changes but failed for this request. Here we drop the
construction altogether.

We give a finite list of other requirements, met together by that construction.
They are consequences of ZFC. Together with the request they permit the
interpretation to check the rules of a calculus of finite records and
predicates. From a proof in that calculus that the combined requirements are
consistent we can construct a proof of falsehood in the calculus. This holds
even if there is no proposed representation in the proof.

The result concerns a specified calculus. It does not identify all possible uses
of Proof Reasoning with that calculus.

## 1. One question about two families

Let $N$ be the set being used for finite records, $p=\mathcal P(N)$ and
$q=\mathcal P(p)$. Given $A\in p$ and $F\in q$, the request is to have in $q$
the family $$
L_A(F)=\{Y\in p:\exists X\in F\
     \forall u\in N\
      (u\notin A\longrightarrow(u\in X\longleftrightarrow u\in Y))\}.
$$ As in [Leaving Out a Column](../support/leaving_out_a_column.md), we will
need this only when $A$ is a column of an ordered-pair coding of records. We can
even use the same one column throughout if we can transfer a family under
interchanging two columns.

We impose no rule about how sets are represented. The interpretation can have
objects it regards as finite which have no external finite spelling. A subset of
$N$ need have no description on the finite records. A family may be defined by
any means or have no name in any earlier domain. We require neither external
induction along membership nor any particular way to make choices.

### 1.1 The proof rules being tested

Use a two-sorted classical calculus $W$. Its first sort has a blank $0$, a
successor, addition and multiplication. The second sort consists of predicates
on the first. Its nonlogical axioms are the following.

- The blank is no successor. Successor is injective. Addition and multiplication
  satisfy their usual initial and successor equations on the second argument.
- Predicates agreeing everywhere are equal. Use induction on the first sort for
  every formula, and predicate comprehension for every formula, in both cases
  allowing parameters and quantification over either sort.

A proof is a finite first-order natural deduction with equality at these sorts.
In particular the universal quantifier has the ordinary generalization and
specialization rules. Comprehension has the form
$\exists X\ \forall i\ (X(i)\longleftrightarrow\varphi(i))$, with $X$ fresh.
There is no rule allowing an infinite list of premises.

These are deliberately generous rules for **testing proofs**. We do not add
numerical or predicate axioms to the space paper. Finite positions can be read
by the [order of the finite objects](../support/membership_before_writings.md).
Initial segments are finite, successor passes to the next position, and the
addition and multiplication calculations can be made by adjoining blocks and
repeating adjoining blocks, using finite matchings. In particular no numerical
interpretation of Equal Contribution is needed. In $W$ one can encode a finite
record by its position and a table of answers by a predicate on positions.
Arbitrary predicate comprehension is an explicit permission of the calculus
under test.

### 1.2 The finite test

**Theorem 1.** There is a finite list $E$ of first-order consequences of ZFC
with the following properties.

1. The interpretation of
   [Leaving Out a Column](../support/leaving_out_a_column.md#2-substitute-a-question-for-an-argument)
   at suitable fixed depths satisfies $E$.
2. Let $U$ ask for the same witnesses to $E$ and the operation of §1 on the
   indicated columns. $U$ too is a consequence of ZFC. Given any $W$ proof that
   there is no finite classical contradiction proof from $U$, we can construct a
   $W$ proof of falsehood.

We will specify the list by giving one finite deduction and taking the finitely
many instances it uses. It does not depend on how anyone proposes to interpret
the sets. We will also explain the consequence for proofs of interpretations in
§6.

## 2. What does the list require?

All requirements are internal to the proposed set theory. Use Extensionality and
require a set $N$ with a zero and graphs of successor, addition and
multiplication satisfying the equations in §1.1 on $N$. Use ordinary
ordered-pair graphs and require the relevant tuples to exist. Require $p$ and
$q$ as in §1, with their full **internal** power set specifications. Require
induction for every member of $p$, meaning that each such member containing zero
and closed under successor contains all of $N$.

Use the following further requirements. Where particular formulas are called
for, include just the instances used below with their parameters universally
quantified in the indicated domains.

1. **Answers on records.** For a fixed formula on $N,p,q$ with a free argument
   in $N$, require a member of $p$ giving its answers. All quantifiers range
   over these three domains. We may use the operations on $N$ and application,
   meaning membership in the next sort.
2. **Elementary tests of subsets.** For a fixed formula on $N,p$ with a free
   argument in $p$, require a member of $q$ giving its answers. There is no
   parameter or quantifier from $q$ in this requirement.
3. **Boolean operations.** Require intersections, unions and differences of two
   members of $q$ in $q$.

These are first-order statements. For instance the first requirement at a
formula $\varphi$ has conclusion $$
\exists X\in p\ \forall u\in N\
             (u\in X\longleftrightarrow\varphi(u)).
$$ In the deduction below we can therefore use induction on $N$ for each formula
of the three indicated sorts that occurs in the deduction. Separate its truth
set by requirement 1 and apply induction for members of $p$. This applies also
to a formula which asks for the existence of a family in $q$. Requirement 2 is
more limited in its parameters, a distinction that matters for the result.

All three requirements are available in the preceding interpretation for any
**given finite list** of the formulas. Take $N=B$ there and use the positions
described in §1.1. The arithmetic graphs are rows on finite tuple records. For
example, the initial segment for a sum can be split into two successive
intervals matched to the two given initial segments. A product uses one such
block for each entry of the first segment with the size of the second. The
matches have finite records. This gives first-order tests on the original base,
so gives the graphs. Induction for members of $p$ follows by induction on actual
finite segments. Use
[the questions involving $q$](../support/families_without_individual_definitions.md#52-quantifying-over-all-the-families)
for requirement 1 and the tests on the first power set for requirement 2.
Increase the finitely many prescribed depths to cover the list. None of those
proofs requires the operation in §1.

ZFC gives these requirements directly. Take the least inductive subset of an
inductive set, beginning with the empty set and adjoining each previous value to
itself to form its successor. Separation using all inductive subsets gives this
least one. Induction shows all its elements are transitive and that each
successor has its preceding value as its greatest member under membership,
giving the successor laws. The initial and successor equations for addition and
multiplication give unique answers by finite graphs starting at the prescribed
value and extending by one pair. Induction proves existence and agreement
through each argument. Separate the operation graphs from the finite products.
Power Set, Separation and the Boolean operations now give the remaining
assertions, including §1. This implication uses set theory only as the proposed
**target**. We have used none of these set existences as a premise about space.

## 3. A particular finite proof question

We give the syntax details that matter for transferring an assertion from one
arithmetic to another. Use the coding argument of
[Proofs with Families at Every Finite Level](proofs_with_families_at_every_finite_level.md#2-a-question-about-the-proof-checker)
with only our two sorts. The following is the version needed here.

### 3.1 Calculations

Use the pairing $$
J(i,j)=(i+j+1)^2+i.
$$ At fixed sum $s$ the answers start at $(s+1)^2$ and end at $(s+1)^2+s$, below
$(s+2)^2$. Thus the sum and then both inputs are determined. Both inputs are
smaller than the result. Bounded search decodes the pair, reporting failure
where appropriate. These calculations and inequalities follow by induction from
the arithmetic equations, with $u<v$ meaning $u$ with a positive increment gives
$v$. In particular repeated use of the successor equations gives the
distributive law and the expansion of the next square.

Every fixed primitive recursive calculation used below has a graph with provable
existence, uniqueness and the defining equations in $W$. The same proof works in
§2 using finitely many of its instances. Here are details for the recursion
step. Code tuples by $J$. Fix the parameters and suppose the initial and step
calculations are already verified. Take the intersection, by a predicate
definition, of all predicates on paired arguments containing the initial pair
and closed under adjoining $$
(i+1,h(i,v))\qquad\text{from }(i,v).
$$ Require only paired entries in the intersection by the test at the input. The
intersection is closed. The initial pair together with all one-step results from
the intersection is itself a predicate, included in the intersection and already
closed. Hence it gives exactly the intersection. Induction on $i$ proves
existence and uniqueness at each place and the recursion equations. Zero,
successor, the argument projections and composition use just their definitions.
In §2 these graphs and the intermediate predicates use requirement 1. Only
positions and predicates on them are required.

We can use finite lists with zero for the empty list and $J$ for adjoining a
head to a tail. A finite tree uses constructor tags, with arguments recorded by
lists. Use numerical variable indices with their sorts. Use terms built from the
indicated function symbols and variables. The only predicate terms are
variables. Formulas use equality at each sort, application of a predicate,
falsehood, negation, conjunction and existential quantification. Other
connectives can be taken as abbreviations. Equivalently one can use implication
and the universal quantifier as additional constructors, with their clauses
below. All immediate subexpressions have smaller codes.

### 3.2 Checking a deduction

Use the finite proof nodes of
[the earlier proof check](proofs_with_families_at_every_finite_level.md#22-what-is-checked)
with our two sorts. At a node give the list of hypotheses, the conclusion, the
rule, the codes of the immediate proofs and any data for checking a substitution
or an axiom instance. Use the classical introduction and elimination rules,
assumption, weakening, explosion, double-negation elimination, reflexivity and
substitution of equals. Check the variables required to be fresh, including the
variable used to open an existential, and require substitutions free of capture.
The check of an axiom instance includes all its formula data. Require a closed
conclusion with no hypotheses at the root.

Write $c(t,u)=1$ for acceptance of a $W$ proof with code $t$ and conclusion code
$u$, and zero for failure. Write $d(x)$ for the code obtained by putting the
numeral for $x$ in the designated sole free number place of formula $x$, with
default zero on unsuitable input. A numeral is the blank with the indicated
successor operations.

Both are fixed primitive recursive calculations. Read a tree by building the
list of results for smaller codes, using the constructor and the earlier entries
for its immediate arguments. Record syntax, sort and free variables in this
manner. For substitution keep the variable and term as extra arguments, leaving
a body untouched at a binder of that variable and checking capture at the other
binders. Build numerals by adjoining one successor at a time. For the proof
check the earlier answers include correctness at the immediate premises. List
lookup, bounded searches and concatenation all use iteration on their finite
codes or lengths. This gives fixed calculations of the kind in §3.1. No bound on
the lengths of proofs or on the depths of their formulas has been used.

Write the formula with one free variable $$
D(x)\quad\longleftrightarrow\quad
            \forall t\ (c(t,d(x))\ne 1).
$$ Use the actual graph formulas of §3.1 **in the text** before taking its code
$a$. Write $G=D(\bar a)$ and $g=d(a)$, so $g$ is the code of $G$. Both
arithmetics verify the particular calculation of $d(a)$ by expanding its
finitely many steps. Thus in $W$, $$
G\quad\longleftrightarrow\quad\forall t\ (c(t,\bar g)\ne 1).
$$

**Lemma 1.** Given a $W$ proof of $G$ we can produce a $W$ proof of falsehood.

_Proof._ Take the actual proof's code $t$. Verification of its finite
calculation proves $c(\bar t,\bar g)=1$ in $W$. The displayed equivalence and
the given proof give its denial. $\square$

This argument about finite proofs does not require a premise that $W$ is sound
or consistent.

## 4. Verifying every formula in a proposed proof

Work internally with the requirements of §2. Assume also the operation of §1 for
each column $$
A_i=\{J(i,b):b\in N\}.
$$ These columns are available by requirement 1. The crucial point is to verify
a proof with a **variable** code. A different construction of a family for each
externally supplied formula would not suffice.

### 4.1 Assignments and an extra column

Use one $Y\in p$ to give a tag and an assignment to all variable positions.
Column zero holds the tag by a single positive entry. Use columns $2i+1$ for
number variables and $2i+2$ for predicate variables. Each number column must
have exactly one positive entry. A predicate column has arbitrary entries.
Require no entries outside these addresses. All these are tests on $N,p$. Column
extraction and an update of one column, including a change of tag, give members
of $p$ by requirement 1. Put zero in every number slot, the empty predicate in
every predicate slot and any given tag to obtain a default assignment.

The tag will be the code of a formula. For each tag $u$ the valid assignments
with that tag form a family $V_u\in q$ by requirement 2. There is also a fixed
test of an atomic formula at the indicated assignment, with the atom code
variable. For terms, give an entry of a predicate on numerical pairs for each
subterm code and its value. Require a unique value at each needed code and
impose the clauses for variables and the four function symbols. Existence
through a bound follows by induction on the bound, adjoining each next entry by
requirement 1. Earlier entries suffice for the next constructor. Uniqueness
follows by the same induction. At equality or application use the term values
and the indicated predicate columns, comparing predicates at every argument for
equality. Thus the family of successful assignments at an atomic tag uses one
instance of requirement 2. It has no previous family as a parameter.

In the following argument a **table through $n$** is a single member of $q$. It
contains successful tagged assignments just at valid formula codes less than
$n$. Require absence elsewhere and the truth equations at these codes. The
equations check atoms as just described, use the usual Boolean clauses and at an
existential require some update of the bound slot making the body true, with the
body's tag. All these are fixed conditions on $N,p,q$. At a universal use every
update. There is no variable for arbitrary collections of members of $q$.

### 4.2 Making the next entry

Suppose $T$ is a table through $n$ and $v<n$ is a child formula of formula $n$.
Get the successful assignments at $v$, now retagged with $n$, by forming $$
V_n\cap L_{A_0}(T\cap V_v).
$$ Only the tag column is left free. Agreement at every other position requires
exactly the same assignment. This retagging is why the proof needs no general
image operation on arbitrary families.

At a conjunction intersect the retagged families. At a negation take difference
from $V_n$. Falsehood has the empty family, available from the same Boolean
tests. For an existential with bound slot column $i$, write $R$ for the retagged
body family. Use $$
V_n\cap L_{A_i}(R).
$$ A matching assignment supplies an allowed value of the variable. In the other
direction every value in its domain can be used in the one-column update by
§4.1. This gives the existential equation. Universal quantification follows by
two complements and this same operation. Implication uses Boolean operations. At
an atom use requirement 2 as above. At a malformed code add nothing.

Adjoin the new family to $T$ by Boolean union. The tags ensure no change at
earlier codes. All these constructions use the one assertion about $L$ and
finitely many fixed tests. To see that a table exists for every $n$, use the
empty table at zero and this step. Induction on the formula “there exists a
table through $n$” is justified by requirement 1. The formula quantifies over
$q$. It never quantifies over a sequence of tables.

Any two tables agree at all the codes they have in common. Induct on a code
using the uniqueness of the term values and agreement at the immediate
subformulas. The induction assertion quantifies over two tables in $q$ and
assignments in $p$, so again requires only a fixed instance of requirement 1.

Consequently a fixed formula of $N,p,q$ can now express truth of a formula at an
assignment. Ask for a table through one more than the given code that accepts
the corresponding tagged assignment. The truth equations hold for this test at
all formula codes. For any particular equation the child and parent entries can
be read in a single table by agreement. We have made no set of all successful
tagged assignments for all bounds at once.

## 5. What this verifies about proofs

**Lemma 2.** The requirements including the column operation prove
$\forall t\in N\ (c(t,\bar g)\ne 1)$ in their internal arithmetic.

_Proof._ First check the two substitution facts for the truth test of §4. The
result depends only on the values of free variables. Substituting a term free
for a variable has the effect of changing the corresponding slot to the term
value. Induct on expression codes with the substitutions and assignments as
arguments. The variable and constructor clauses prove the term assertions. At an
atom apply those assertions and column lookup. The Boolean clauses preserve both
facts. At a binder of the variable being replaced the old slot is irrelevant. At
any other binder, capture avoidance makes the inserted value independent of the
bound slot whenever the substitution is needed. The two different slot updates
then commute, and matching the same bound value on both sides proves the claim.
If the substituted variable has no free occurrence use the first fact. This
works for both sorts. The facts refer to the single truth formula just
constructed, so each induction uses a fixed instance of requirement 1.

Induct next on a proof code. At each accepted node and every assignment, truth
of its hypotheses implies truth of its conclusion. We give the checks to specify
the strength of this induction.

- Assumption and weakening follow by inspection of the hypothesis list. The
  Boolean rules use the truth equations with the same assignment. In implication
  introduction use the child conclusion when its additional hypothesis is true.
  Explosion has an impossible premise and double negation uses classical cases.
- At specialization and introduction with a witness, use the substitution
  assertion. For generalization vary the fresh slot while keeping the hypotheses
  true by the free-variable assertion. For elimination of an existential, insert
  the value witnessing the premise in the fresh slot. The other hypotheses and
  the conclusion are unchanged.
- Reflexivity and substitution of equals follow from equality of values and the
  substitution assertion. The arithmetic equations hold by §2 and predicate
  extensionality by Extensionality.
- At a comprehension instance with body code $v$ and assignment $\rho$, use the
  predicate on numbers asking whether the truth test at $v$ succeeds when the
  free number slot in $\rho$ is updated to the input. Requirement 1 supplies
  this subset of $N$. The fresh predicate slot does not affect the test of the
  body. We have the witness required by the comprehension sentence.
- For an induction instance make the same predicate. The two premises give
  membership of zero and closure under successor. Induction for members of $p$
  gives the conclusion.

The last two checks use the body **code as a variable** in the one fixed test.
They do not introduce one new set axiom for each possible body. Reading lists of
hypotheses, changing assignments, and checking that every accepted child obeys
the induction assertion all use only $N,p,q$. Thus the proof induction costs a
fixed instance of requirement 1 as well.

Suppose $c(t,\bar g)=1$. The closed root gives truth of $G$. For this particular
fixed formula expand the truth equations through its actual text. The number
quantifiers use $N$ and the predicate quantifiers use $p$. These are exactly the
domains in the graph definitions of §3.1. Therefore the verified calculation of
$d(a)$ makes the assertion of $G$ the denial of every such acceptance, including
$c(t,\bar g)=1$. This contradiction proves the lemma. $\square$

Take for $E$ the requirements of §2 used in §§3–5. More explicitly use the
finite calculations for the two checks and syntax operations, the assignment,
term and tag tests, construction and agreement of tables, the substitution and
proof inductions, the truth sections at the axiom checks and the corresponding
basic arithmetic inductions. Every use has been on a fixed formula, with
parameters universally allowed, using primitive recursion on a **fixed finite
definition** where indicated. No use of requirement 2 has a family parameter.
The one additional operation is stated separately in $U$. Conjoin the
requirements and bind the witnesses of §2 by existential quantifiers on the
outside. The deduction gives a sentence with the arithmetic conclusion for any
such witnesses in $U$.

The proof uses only this finite part of the two forms of Separation. In
particular we did not take a set of truth values for arbitrary third-sort
formulas or use the Replacement or Choice schemes in the verification.

## 6. Removing requirements on the representation

### 6.1 Transfer through any supplied interpretation

First suppose that $W$ proves an interpretation of $U$. Allow a domain of tuples
of either sort, arbitrary formulas for validity, equality and membership and
parameters supplied by proofs. Require a nonempty domain and equality allowing
substitution. The ordinary induction on a finite deduction translates Lemma 2
into $W$. At a quantifier use valid tuples and at each equality use
substitution. Fix witnesses for the internal arithmetic until we have a
conclusion independent of them.

Here is a detail needed when a name can involve predicate slots. Relate a source
index $i$ to a name $v$ for an interpreted number when a list of names starting
at the interpreted zero and proceeding by its successor has last entry $v$ at
$i$. The witness for this relation in $W$ can be a **single predicate**. Use $J$
and tags for the list places, tuple slots and arguments of predicates. In a
numerical slot require a single value. A predicate slot is given by the answers
at all its arguments. Read back any tuple by comprehension on its columns. Bound
the required places by $i$.

A one-entry list exists. A given list can be extended by any name of the next
successor, by comprehension with its finitely many slots as parameters.
Induction in $W$ therefore gives a related name at every $i$. Induction also
shows all related names at $i$ have the same interpreted value, by the initial
test and the uniqueness of successor. Replacement by an equal last entry is
allowed. There is no list of choices of names for all indices in this argument.

Related inputs give related results of each fixed calculation of §3.1. For
addition and multiplication use induction on the second source input and the
defining equations on both sides. For primitive recursion use the initial
equations and induction on the source recursion argument with the step
equations. Composition passes through the intermediate values. This argument
proceeds along the fixed definitions. It does not transfer arbitrary quantifiers
from one collection of predicates to the other.

Consequently if some source $t$ passed the $W$ check for $\bar g$, a related
input would pass the interpreted check at the same literal code, contradicting
the translated Lemma 2. Thus $W$ proves $G$, and Lemma 1 produces a proof of
falsehood.

### 6.2 What if no interpretation is given at all?

We give the proof for a consistency assertion, which dispenses even with the
specified form of tuples in §6.1. Suppose $W$ proves that no finite first-order
deduction of falsehood from $U$ passes the ordinary classical proof check. Use
the set language with equality, membership and a supply of fresh individual
letters. Since $U$ is fixed, all checks of premises and proof rules are finite
calculations as in §3.2.

Inside $W$ carry out the following construction, the
[finite-condition proof](one_interpretation_on_finite_writings.md#2-a-finite-request)
for the single premise $U$.

1. Start with $U$. Keep a finite conjunction from which falsehood is not
   deducible. List all sentences with the additional letters by finite codes. At
   each sentence append it if that keeps the condition consistent and append its
   negation otherwise. A refutation after each of the two choices would give a
   refutation before the decision by classical cases.
2. When the decision affirms an existential, append its body at a fresh letter
   as well. A refutation after this addition would give a refutation before it
   by existential elimination with that letter. Take the first unused letter in
   the finite data. Universal statements can be written using negation and
   existence.
3. Use deducibility from some reached condition for the positive answers. The
   step uses a fixed predicate of finite proofs, so comprehension and induction
   in $W$ give the unique finite prefix through any specified place. The proof
   transformations in steps 1 and 2 append the indicated logical rules,
   weakening hypotheses and renaming letters when necessary. Induction on a
   finite proof checks these operations. The starting consistency assertion and
   induction on positions give consistency at every step.
4. Take letters as names and the answers on the two atoms as equality and
   membership. Two deductions are available together by passing to the later
   condition. Equality and substitution follow by the proof rules. The answers
   respect negation by decision and consistency, conjunction by common
   continuation and projection, and existence by the fresh witness and
   existential introduction.

For the last assertion about existence, if the existential was decided
negatively, no later condition can prove it. Thus any positive answer has a
witness from its decision stage. An induction through the **fixed text of $U$**
now gives the translation of $U$ in $W$. All that was used in making the
interpretation was computation on the finite proof records, the assumed
consistency statement, induction and predicate definitions. No compactness
theorem or choice of representatives from set theory was used.

Section 6.1 applies to this interpretation. This proves Theorem 1. $\square$
