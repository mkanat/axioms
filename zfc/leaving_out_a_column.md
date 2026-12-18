# Leaving Out a Column

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Take a family of subsets. Ignore some of the membership questions and keep every
subset that now agrees with some member of the family. Can we collect all those
subsets?

We give one interpretation in which this works for every finite group of ignored
questions and every family. It also admits infinite groups of changes given
together by a table, and arbitrary substitutions of rows defined on the base. We
find a failure when all the answers on one infinite column are left free. We
show why the last operation would give much more than any particular change to a
subset.

## 1. A chair and a lamp

Suppose a group contains the chair, the desk and the lamp. Leave out the chair
when comparing groups. Both the original group and the group consisting of the
desk and the lamp now qualify as matches. Leave out the lamp as well. The
questions about both the chair and the lamp are now open, with all other answers
fixed.

Start with **any family** of groups. We want all the groups which match at least
one of them on the questions still being asked. Write $B$ for the set of
possible entries, $p=\mathcal P(B)$, and $q=\mathcal P(p)$. For $A\in p$ and
$F\in q$ the requested family is $$
L_A(F)=\{Y\in p:\exists X\in F\
  \forall b\in B\
   (b\notin A\longrightarrow(b\in Y\longleftrightarrow b\in X))\}.
$$ The notation states the membership question. Existence as a set is what we
have to prove. This is one instance of bounded Separation with parameters. $A$
itself can be specified by a single question however many members it has.

Use $M=D$ in
[Families Without Individual Definitions](families_without_individual_definitions.md).
Thus $B$ has exactly the finite objects as its members. All claims below concern
the interpreted membership. The objects used to code answers retain their
original [structural identities](membership_before_writings.md#11-any-depth). No
order of consideration or numerical contribution rule enters the argument.

## 2. Substitute a question for an argument

Recall the two kinds of arguments at the bottom of the construction. We can use
a finite object $b$ or a row $X$ giving its answers on all finite objects. The
range $H$ of rows gives the members of $p$ exactly. A question of depth zero can
quantify over the finite objects freely but uses the rows only as parameters.

In giving the tests on $L_1$, remove the restriction that a named family $F_i$
can be asked just about one of the row variables. Give it any row specified by a
depth zero ordinary question. For instance, from $X$ and $a\in B$ we can ask
$F_i$ about the row which reverses the answer of $X$ just at $a$. We can also
ask $F_i$ about the row whose answer at $b$ is the answer of $X$ at the record
of $(a,b)$. There is no requirement that this change preserve even a single
answer.

In detail, allow atoms of the form $$
F_i(\{b:\theta(b,\bar X,\bar t)\})
$$ where $\theta$ uses just the ordinary language on the base with the indicated
row and base parameters. It contains no $F_j$ and no row quantifiers. Its
arguments may include variables bound further out in the formula. Depth zero
closure in $H$ supplies the row uniquely. As before allow any finite group of
named families in a test.

**Lemma 1.** The enlarged tests through any fixed depth $d$ give one
interpretation with all the properties in
[Theorem 1 of the preceding paper](families_without_individual_definitions.md#11-what-we-will-prove).

_Proof._ Replace a displayed atom by $$
\exists Y\in H\
  \bigl(\forall b\in B\ (Y(b)\longleftrightarrow\theta(b,\bar X,\bar t))
        \ \land\ F_i(Y)\bigr)
$$ with a fresh variable. The expansion raises the depth of a question by at
most one, whatever the length of the condition or the number of these atoms. Use
the
[reader and closure construction](families_without_individual_definitions.md#4-how-many-formulas-suffice)
with the bounds for $d+1$. The prescribed depth for the new tests counts before
this expansion.

On $p$ the resulting families are exactly the ones given by the new tests of
depth at most $d$. Use the test of an old value to combine the base and nonbase
portions as in
[the previous proof](families_without_individual_definitions.md#51-which-families-occur).
That test uses just a finite-object quantifier for finding an old value. In the
other direction taking the trace of any proposed family on old objects costs at
most one further row quantifier after expansion. The union and choice
projections on $L_1$ have the same bound. For the questions quantifying over $q$
use the reader at $d+1$ with the syntax check for the new tests. The expansion
is a fixed operation on finite syntax. Thus all earlier calculations use fixed
finite depths chosen before retaining $H$.

The additional families use the same independent predicates, with variable row
arguments given by ordinary formulas. Even the expanded text of any one test
uses only finitely many of them. All these tests have finite descriptions in the
proof, so the higher-level arguments are unchanged. This proves the lemma.
$\square$

## 3. Which changes can we now make?

**Theorem 1.** For any $F\in q$ let a transformation $T(Y,t)$ of a row $Y$ be
specified at every argument by an ordinary depth zero formula, allowing any
fixed rows as parameters and any finite tuple of base variables $t$. Then $$
\{Y\in p:T(Y,t)\in F\}
$$ exists. So does the family given by any formula with finite-object
quantifiers and Boolean operations applied to finitely many such questions with
arbitrary family parameters.

_Proof._ Take a test describing $F$ as in Lemma 1. Wherever the row input is
read at an argument, substitute the condition for the new answer there. Rename
bound variables to avoid capture. A transformed argument to a named family
remains an ordinary depth zero condition after this substitution. Equality of
rows is expanded as agreement on every finite object. Induction on the test
proves that the result gives exactly the required answers. This process adds no
row quantifiers. Combining finitely many results with the stated operations
still gives an admitted test. $\square$

For example the transformation can prescribe the new answer at $b$ by looking at
all the answers of $Y$, or take its complement. No effectiveness of the test on
a given row is needed.

**Corollary 1.** $L_A(F)$ exists for every $F\in q$ and every finite $A$. For
arbitrary $A\in p$ we can allow every reassignment supplied as a row of one
table in $p$, including changes at infinitely many members of $A$.

_Proof._ Let the table $R$ record the new answers at $(t,b)$. Keep the answer of
$Y$ outside $A$ and use $R(t,b)$ on $A$. Ask whether there is some $t\in B$ for
which the resulting row is in $F$. This is allowed by Theorem 1. It gives
exactly those $Y$ having a match whose answers on $A$ are supplied by the table.

For finite $A$ we can simply use the condition $b\in t$ on $A$. Every choice of
the retained members of $A$ is a finite group and has such a $t$. The same
formula works regardless of the size of $A$. $\square$

We can also allow agreement except on **some** finite group with no fixed group
given in advance. Quantify over the finite group as well. For an infinite group
the table version still makes sense. It does not establish that one table
supplies every reassignment there.

## 4. A single infinite column

Choose an ordered-pair record $J(i,b)$ on $D$ with recoverable entries and put
$$
A_i=\{J(i,b):b\in B\}.
$$ We can use the ordinary ordered pair of finite sets. We need disjoint columns
and a base test for their entries. Every $A_i$ and its complement are infinite.
A row at the paired positions gives one column for each $i$. Each column of a
given row is a row in $H$ by depth zero closure.

**Lemma 2.** If $L_{A_i}(F)$ exists for all columns and all families $F\in q$ in
the construction of §2, every ordinary question on a row input with parameters
from $B,p$ gives a represented family in $q$. There is no bound on its row
quantifiers in this assertion.

_Proof._ Give each variable of the formula its own column, renaming bound
variables apart. Use a single yes for the value of a base variable, and use any
column for a row variable. Require every base variable column to have exactly
one yes. This validity test defines a family by depth zero closure on $p$.
Unused positions are immaterial.

Every assignment is available. Write the finitely many given rows into their
columns by their answers and put the indicated singletons in the base variable
columns. Every valid assignment row decodes to an actual assignment by column
extraction. Replacing one column of a supplied row by any row, or by any
singleton, is available by depth zero closure on the base.

By induction on formulas form a family of exactly the valid assignment rows
giving truth. Atoms use the indicated columns, with only finite-object
quantifiers. Negation takes difference from the valid assignments and
conjunction takes intersection. At an existential quantifier for the variable
with column $i$, apply $L_{A_i}$ to the family for the body and intersect with
the valid assignments.

Indeed a matching assignment supplies the required witness. Conversely a witness
can be written into the column leaving **every** other entry unchanged, even at
positions which have no assigned purpose. This proves the induction step. The
same family of valid assignments can be used throughout a formula, including at
a subformula with fewer free slots.

Finally for a row input $Y$, put it in the free slot, write any other parameters
in their slots, and use fixed defaults for the bound slots. This is a depth zero
transformation. Apply Theorem 1 to the family of successful assignments. The
result is the desired family on $Y$. $\square$

We can omit the bound on depth from Lemma 2 because each individual formula here
uses just finitely many applications of the proposed operation. No uniform
interpretation of a variable formula has been asserted in that lemma.

## 5. The exact distinction in this interpretation

**Theorem 2.** Fix $A\in p$ in the interpretation of Lemma 1. Then $L_A(F)$
exists for **every** $F\in q$ if and only if $A$ is finite or $B\setminus A$ is
finite.

_Proof._ Corollary 1 handles a finite $A$. When $B\setminus A$ is finite, there
are just finitely many patterns on it. Decide by classical cases on each pattern
whether any member of $F$ gives that pattern. For the positive cases form the
families agreeing at those finitely many entries, by depth zero tests, and take
their finite union. This works also when $F$ is empty or the group of retained
entries is empty.

Suppose now both parts are infinite and the operation works at $A$ for every
family. Fix $i$. Match $A_i$ to $A$ in the order on $D$, and match their
complements in that order too. In each match take elements in corresponding
positions, using the finite order-preserving bijection of their predecessor
segments within the indicated groups. The test has depth zero with $A$ a
parameter. Both sides always have a next member since no finite segment exhausts
either. Induction on finite predecessors shows that this is a bijection in each
case.

Together the matches give a permutation $\sigma$ of the base. Its action on
rows, carrying the answer at $b$ to the position $\sigma(b)$, and the reverse
action are depth zero transformations. Theorem 1 therefore lets us transport any
represented family in **either** direction by taking the preimage under the
inverse transformation. Agreement outside $A_i$ becomes agreement outside $A$.
Transport the proposed family, apply $L_A$, and transport back. This gives
$L_{A_i}$ on every family.

By Lemma 2 all ordinary questions on a row would now give families. But
[the recovery argument](families_without_individual_definitions.md#6-can-we-still-recover-the-ordinary-definitions)
still applies. The formula $A(c,X)$ there can use the expanded syntax check and
the reader at $d+1$ from Lemma 1 here. The same construction of the joint
assignment makes all the required decisions. The question $\neg U(X,X)$ of that
argument is ordinary and gives no represented family. This is a contradiction.
$\square$

### 5.1 Which restriction is responsible?

In this interpretation even an arbitrary permutation of the positions given by a
depth zero test is available in both directions on families. This is why making
the omitted positions sparse, regular or particularly easy to specify cannot
help when both groups are infinite.

There are still two restrictions in the proof of failure. We used one joint
assignment from partial conditions. We also used one formula reading every
represented family with that assignment and row parameters. Without these
requirements the argument producing the missing ordinary family need no longer
apply.

The operation itself makes no mention of partial assignments, codes of families,
a special choice function or a depth bound. We can therefore ask what follows
from the operation in an interpretation where we leave all those matters open.
