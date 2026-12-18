# Can We Choose All the Presentations?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

For each numeral there may be many possible diagrams giving the right answer. A
different diagram may be needed at every numeral. Where would one table
containing a good answer for every numeral come from?

We build a range of predicates on Collection numerals. Each new predicate has a
first definition in a specified order. We prove that a condition on the whole
range still defines a predicate in the range. For this we construct a smaller
table that gives the same answer to the condition at every numeral. The order
then lets us pick the first witness for each input and keep all the picks
together. Applied to membership diagrams this gives every instance of
Replacement. The proof uses no choice of representatives and no results from set
theory.

## 1. What has to be proved?

Write $k(i,j)$ for the
[pair code on Collection numerals](../unworkable/sets_from_possible_answers.md#2-a-membership-question-takes-two-inputs).
Given a predicate $W$, read row $i$ by asking $W(k(i,j))$ at column $j$.

We want a range $C$ of predicates with the following two properties.

1. **Closure under definition.** Let $\varphi(j)$ be a formula with numeral and
   predicate variables and with parameters. Its predicate variables, free and
   bound, take values in $C$. There is a predicate in $C$ answering exactly as
   $\varphi$ does at every $j$.
2. **Simultaneous witnesses.** Suppose that for each $i$ at least one $Y$ in $C$
   satisfies $\theta(i,Y)$. There is one $W$ in $C$ whose row $i$ is such a $Y$
   for every $i$.

Every predicate is compared by its answers, independently of which system
supplies them. We will allow a comparison of predicates by a specified strict
order in the formulas as well. That extra symbol will be **defined** by the
construction.

If we tried to take the first witness before constructing the order we would
already be assuming some way to choose. Even after we have an order it will take
a proof that the selected rows fit together in $C$.

### 1.1 What can we use?

All indices below are the numeral expressions on A and B. We use the classical
proof reading described and justified in
[Sets from Possible Answers](../unworkable/sets_from_possible_answers.md). The
proof may ask a question about every finite expression and every possible
complete system on A, B and X. We use the following consequence there, one
formula at a time.

> A stated condition on a numeral, with quantifiers over numerals and possible
> systems and with given parameters, can itself serve as the answers read from
> one possible system.

Call this the **outer** reading. We use ordinary classical inference, induction
on finite writings and the substitution of stated conditions for answer
predicates in proof. The
[direct construction](../unworkable/sets_from_possible_answers.md#appendix-how-do-we-supply-the-answers)
explains precisely this use of infinite reasoning. A predicate need not come
with instructions for deciding its values. We will say explicitly when a formula
uses the smaller range $C$ instead.

A table is a predicate on numerals with a convention for reading its fields by
repeated pairing. For example, a row predicate $X$ of table $T$ at label $b$ is
given by $X(j)$ if and only if $T(k(b,j))$. Finite strings can use zero for the
empty string and $k(i,j)$ for adjoining the entry $i$ to the string $j$. The two
components are smaller than the pair code. Induction gives parsing and all
finite syntax checks. A finite tuple of predicates can use the first few rows of
one predicate. We may prove the existence of a finite tuple of witnesses given
existence at each of finitely many places, by adjoining one witness at a time.
The analogue with infinitely many places is the very issue being investigated.

Here are restrictions on the argument that matter below.

- We can describe an entire table by a formula giving the answer at any
  specified place. We cannot combine a sequence of separate existence proofs
  into a table by fiat.
- We can use a formula about all tables. We have no variable for an arbitrary
  family of tables.
- The word “stage” below refers to an index in a proposed table. The Observer
  does no construction of transfinite length.

## 2. How can a table describe definitions?

Use the language of numbers and predicates with zero, successor, addition,
multiplication, equality of numbers, application of a predicate to a number, and
a strict order on predicates. Equality of predicates abbreviates agreement on
all numerals. The connectives and quantifiers have their ordinary classical
readings.

A table for the predicates of a structure gives a domain of row labels, the
answer of each row at each numeral, and the order between rows. It has no
duplicate rows. Relation symbols and domains on labels are themselves given by
fields of the table. This paragraph places no restriction on the number of
predicates in the outer reading. It describes a structure whose rows have been
supplied together.

**Lemma 1.** For such a table, truth of a formula given by a numeral, with
arguments given by labels and numerals, is one uniform condition in the outer
reading.

_Proof._ Use a predicate with slots for a subformula occurrence and a finite
assignment to its free places. Require the correct value at atoms, the usual
operations at connectives and the appropriate quantifiers on numerals or row
labels at bound variables. For instance, at an existential predicate quantifier
an entry is yes if some row label gives yes in the body with the new assignment.

For a fixed formula, induction on its finite syntax gives existence of the
predicate. At a join of two formulas combine their two tables with tags and
define the new root entries by the connective. At a quantifier all assignments
to the body are already supplied by the one induction hypothesis. No selection
over assignments is needed. Uniqueness of the relevant entries follows by the
same induction. We can therefore ask whether some predicate meeting the checks
gives yes at the requested root entry. This single test works on the code of any
formula. $\square$

The restriction to a supplied table is important. Its variable assignments are
coded by numerals. We have given no single truth test for formulas quantifying
over all outer predicates.

### 2.1 Well-orders on labels

A strict linear order on some labels is a **well-order** if every inhabited
condition on its labels has a least witness. We test this with the outer
predicates. Induction along such an order follows by taking the least failure of
the proposed conclusion. An initial part is downward closed. A proper initial
part ends just before the least missing label.

We need the comparison of two such orders. Say two labels correspond when their
strict predecessor orders are isomorphic. This is a condition on two labels. A
proposed isomorphism is a predicate on pairs, checked for being a bijection
preserving and reflecting the orders.

An isomorphism between initial parts is unique on their common domain. At the
first possible disagreement the images have exactly the same predecessors, hence
agree. Apply the argument also to inverses. Thus the correspondence is
functional in both directions, and its domain and range are initial parts.
Indeed, a witnessing isomorphism restricts below each matched predecessor,
giving every predecessor match. If both orders had an unmatched label, the graph
of the correspondence would witness the match of their first unmatched labels.
That is impossible. One whole order therefore agrees with an initial part of the
other. This proof uses the formula for correspondence to give the graph, without
selecting isomorphisms.

## 3. The rule at one stage

A **history** is a table giving a well-order of stage labels, a domain of row
labels, their predicate values, their stages of first appearance and a
well-order of the rows. Earlier stages precede later ones. The empty history is
permitted.

The word “history” here means a proposed table of definitions. It may have
infinitely many rows. No record of earlier acts of creation or decisions is
supplied to the Observer. We must prove the existence of each table that the
argument uses, starting with the empty table.

At stage $t$, take the rows born strictly earlier, with their order. Consider
all definitions of a predicate on a free numeral $j$ in the language of §2,
using those earlier rows as parameters and as the range of predicate
quantifiers. A definition has a numerical part, coding the formula and its
numerical parameters, and an ordered tuple of earlier row parameters of the
required length.

Order definitions by the numerical part first, then lexicographically by the row
parameters in their existing order. This is a well-order. Given an inhabited
condition on definitions, take the least numerical part which occurs. For that
part choose each of the finitely many coordinates successively, taking the first
that still has an extension satisfying the condition. This argument includes the
empty tuple.

At $t$ add exactly the distinct values of definitions that are absent from the
earlier rows. Order the new rows by the first definition of each value. A value
of a definition is determined at all positions by Lemma 1. Equality can be
checked by quantifying over numerals. Thus all the requirements on a proposed
history can be stated with just numeral and outer predicate variables.

**Lemma 2.** We can cut a history before or just after any stage, or extend a
given history by a final stage.

_Proof._ Cutting changes nothing used to define a retained stage. To extend, use
fresh tags for the new stage and its rows. Use the numerical code of each first
definition, including its tuple of old row labels, as the new row label inside
its tag. Check firstness with the order on definitions, independently of the
numerical codes used for row labels. Lemma 1 supplies the new answers by one
formula. The order is the old order followed by the well-ordered new part.
$\square$

### 3.1 Do two histories ever disagree?

**Lemma 3.** At corresponding stages of two histories the same predicates appear
for the first time, in the same order.

_Proof._ Compare the stage orders by §2.1. Induct on the common part. At a
corresponding stage, agreement at every preceding stage identifies the earlier
domains by equality of answers. It also identifies their orders. The graph of
the row correspondence is given simply by agreement on every numeral. Thus the
two structures give the same truth value on corresponding inputs, by induction
on formulas. Exactly the same values are new, with corresponding first
definitions in the same order. $\square$

Call two stage occurrences the same if their strict predecessor orders are
isomorphic. We can compare any two stages by cutting their histories just after
them and using §2.1. These comparisons are transitive because the initial-part
isomorphisms compose. Individual stages can be referred to by a table and a
label. Equality and order of these references are tests on the references. We
never require a table of all stages.

Write $C(X)$ if the predicate $X$ occurs in some history. For two such
predicates, compare them in any history containing both. Such a history exists
by comparison of the two histories witnessing occurrence. Lemma 3 makes this
order independent of the history. Each history presents an initial part of $C$,
with the same birth stages and the same order. Likewise the rows strictly before
a specified stage are available together from any history witnessing the stage.
Denote this earlier structure by $C_{<t}$.

**Lemma 4.** Any inhabited condition on $C$ stated in the outer reading, with
parameters, has a least witness in this order. The same holds for stages.

_Proof._ Take one witness and a history containing it. Use the condition on the
labels in that history and take the least witness there. Any earlier witness
would already occur in that history. For stages use the same argument on stage
labels. $\square$

It follows that an operation of taking a first witness has a definable graph
whenever the test has one. Its output is unique as a predicate or a stage. We
have no corresponding order on the different tables by which that value might
happen to be presented.

## 4. How can a question about all histories have an answer in a history?

Fix a formula $\varphi(j)$ with parameters in the structure of all numerals and
$C$ with the order of §3.1. The goal is one row in $C$ giving its answers for
all $j$.

When talking about this **fixed** formula we can replace its predicate
quantifiers by quantifiers over outer predicates satisfying $C(X)$ and replace
the order symbol by its definition. This yields a specific outer formula, with
exactly the same answers. The same applies to each of its finitely many
subformulas. We will use Lemma 1 for variable formula codes only at earlier
structures $C_{<t}$.

### 4.1 Which parameters will we need?

We describe certain predicates and stages by finite expressions. Allow every
numeral and the finitely many given parameters. Permit the following operations
on values already described. An operation requiring a witness may be used only
when one exists.

1. For a predicate, take its birth stage. Given a position in its tuple of row
   parameters, take that parameter of its first definition there.
2. Given a stage, a formula code and appropriate parameters from earlier stages,
   take the predicate it defines on numerals over that earlier structure. The
   result can have been present already.
3. At a given stage take the first earlier predicate satisfying a given formula
   with appropriate earlier parameters and numerical arguments, as evaluated
   over the earlier structure.
4. For each existential predicate quantifier in the fixed formula take the first
   witness in $C$ for its body, with any described values for the other
   arguments. Write universal quantifiers using negation and existence for this
   instruction.

In (2) and (3) the formula code varies. Lemma 1 applies since any representative
of the stage supplies the whole earlier structure. By Lemma 3, using a different
representative changes none of the results. In (4) the search is over the entire
range $C$. There are only finitely many different bodies to consider, and Lemma
4 applies. All four operations have unique values when defined.

**Lemma 5.** The described stages and predicates, with their orders, births and
answers, have one table of labels.

_Proof._ Use the codes of the finite expressions. Ask if the expression can be
evaluated with a specified result. This is one outer condition. A proposed
evaluation supplies finitely many predicates and stage references at the nodes
of the expression. Pack them with numerical tags. At each node check the
corresponding operation above. The finitely many alternatives for (4) are part
of this particular condition.

Induction on the expression proves uniqueness of the result up to agreement of
predicates and identity of stages. It also proves existence whenever the stated
operations have arguments and are defined. It requires evaluations of only
finitely many immediate subexpressions. In particular any applicable operation
on a finite tuple of described arguments again has a described result.

Use the least numerical expression code for each value among the successful
expressions. The test for keeping a code asks about that code and the smaller
codes. To read an answer, ask if an evaluation gives a predicate with that
answer. To compare two stage labels, ask if there are evaluations giving stages
in the specified order. Do the same for the other fields. Each test is a formula
on numerals. Together they give the required table. At no point do we take a
sequence of representatives for the stages. $\square$

Write $H$ for these predicate rows and $I$ for these stages. Both orders on
their labels are well-orders. For example, given a nonempty predicate on
retained row labels, apply Lemma 4 to the condition on values that some retained
label for the value satisfies the predicate. Use the resulting value's label.
The order tests on the labels are exactly those on their values. Operation (1)
guarantees a retained birth stage for every retained row.

### 4.2 Why can we omit stages?

For $t$ in $I$, let $H_{<t}$ consist of the retained rows born before $t$. We
have made no assumption so far that $I$ is an initial part or that the table of
Lemma 5 is a history.

**Lemma 6.** For each $t$ in $I$, every formula over $H_{<t}$ agrees with its
interpretation over $C_{<t}$ on arguments in the smaller structure. Also,
$\varphi$ and its subformulas agree between $H$ and $C$ on all retained
arguments.

_Proof._ For the first assertion induct on the formula. The numbers are
unchanged, as are the answers and order of retained rows. Connectives preserve
agreement. At a number quantifier the range is identical. At an existential
predicate quantifier a witness in the smaller structure works in the larger by
induction. When there is a witness in the larger, (3) retains a witness and
induction transfers the body back. For the second assertion perform the same
induction just on the subformulas of $\varphi$ and use (4) at the existential
predicate step. $\square$

**Lemma 7.** The retained table is a history.

_Proof._ Fix $t$ in $I$. A definition using earlier retained parameters has the
same value in the two earlier structures by Lemma 6, applied separately at each
numeral. Operation (2) retained that value. If it was present before $t$, its
birth stage is also retained, so the value is present before $t$ in the smaller
table. Otherwise it must be one of the rows born at $t$ in the larger history,
and its retained birth is $t$ as well.

Conversely, for any retained row born at $t$, operation (1) retained all
parameters of its original first definition. Lemma 6 makes that definition work
over $H_{<t}$. No earlier definition in the restricted order can give the value,
since such a definition would have done so in the original order. In particular
the first definitions and their ordering agree on the retained new rows. Both
directions of the rule of §3 are verified at every retained stage. The table is
a history. $\square$

### 4.3 One more stage

**Theorem 8.** The range $C$ has closure under definition.

_Proof._ Apply Lemma 2 to the history of Lemma 7, extending it by one stage. The
predicate defined by $\varphi$ over the retained rows is either already present
or appears at that stage. The parameters were retained and Lemma 6 gives
agreement with the original interpretation at **every numeral**. This predicate
belongs to $C$. $\square$

The smaller history depends on the formula and its parameters. Claiming there is
one such table giving answers for all formulas with arbitrary parameters would
require a different argument.

**Theorem 9.** The range $C$ has simultaneous witnesses.

_Proof._ Given $\theta$ as in §1, use Theorem 8 on the formula which answers yes
at $k(i,j)$ precisely if there exists $Y$ such that

- $\theta(i,Y)$ holds,
- no earlier predicate in $C$ satisfies $\theta(i,\cdot)$, and
- $Y(j)$ holds.

Use no at unused codes. Lemma 4 applied to the translation of this fixed
condition supplies the first witness at each $i$. It is unique by agreement of
answers. Thus row $i$ of the new predicate is exactly this witness. The formula
for one position has produced the whole table in $C$. $\square$

## 5. What does this give for sets?

Use the [membership interpretation](../unworkable/sets_from_possible_answers.md)
with its predicate variables restricted to $C$. This includes variables in the
induction test, in the matching test and in the definitions of the names
themselves. Every instance of predicate formation used in those proofs has a
fixed formula with numeral and predicate parameters. Theorem 8 supplies those
predicates. To be precise, rows and columns of an admitted table are available
in $C$ by applying Theorem 8 with a fixed row or column argument. All the
matching, induction and membership arguments thus work inside the restriction.

For an instance of Replacement, fix the formula $R$ and the name of the input
set. The condition at a child label $i$ on a proposed predicate $Y$ says that it
passes the diagram induction test and that the name with these arrows rooted at
zero is an allowed output under $R$ for the child. At an unused label require
the diagram without arrows. This is a single formula in the language of §2. All
the parameters are available in $C$. Existence at each index follows from the
premise of Replacement and the construction putting a root at zero. Theorem 9
gives all the output diagrams in one table. The assembly of copies gives the
image set.

Thus this interpretation satisfies the Replacement scheme. In fact the same
argument applied to a relation with possibly many outputs gives a set containing
at least one witness per input. This is the Collection scheme of set theory. The
internal axiom of Choice has its own proof using first occurrences in a single
input diagram.

The diagonal against Power Set is still available. For each proposed name $b$
the condition at label $i$ saying that the ordinal for $i$ fails to belong to
the name at label $i$ in $b$ is a formula in this restricted language. Theorem 8
gives its predicate in $C$, so the missing subset is in the very range being
tested.

## 6. What did the argument assume?

The stages were arbitrary numeral-labelled orders satisfying a test. No
existence axiom for an ordinal, a hierarchy of sets, a sequence of chosen
representatives or a power set of predicates was used. In particular we never
asserted that a history of each possible order type exists. The construction
needed only the empty history, the ability to compare histories, the operations
on finitely many parameters, the table of Lemma 5 and extension by **one**
stage.

A useful way to audit the quantifiers is to expand the definitions in this
order.

1. The local evaluation in Lemma 1 uses a predicate on numerical assignment
   codes. Stage comparison uses a predicate on pairs. These two tests contain no
   reference to $C$.
2. Checking a history uses only these local tests and the outer test for a
   well-order. Occurrence in some history and comparison of occurrences now
   define $C$ and its order.
3. The graph of evaluation of a finite description in Lemma 5 uses the preceding
   definitions and a finite list of translations of fixed subformulas. It never
   calls a truth test for arbitrary formulas of $C$.
4. Lemma 5 gives one outer predicate coding the smaller table. The predicates
   asserted in Theorems 8 and 9 occur as rows of histories. That last assertion
   is the additional conclusion required to use the table **within** the
   interpretation.

This is a written proof. It uses classical logic and infinite reasoning in the
sense of §1.1. The restriction to $C$ is a choice of interpretation. There is no
conclusion that $C$ exhausts all possible predicates, or that the Observer can
locate the first witness by a finite search.
