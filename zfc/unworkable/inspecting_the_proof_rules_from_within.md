# Inspecting the Proof Rules from Within

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Three individuals give us infinitely many Collection questions. Suppose we can
prove enough about possible replies to get both Power Set and Separation,
together with the elementary set operations and Infinity. We show that any
successful interpretation would then be able to inspect the very proof rules
used to establish it.

We build the inspection inside the proposed interpretation. A single use of
Separation suffices to supply the predicate required by the comprehension rule,
uniformly in the formula being inspected. We verify every rule and show how a
particular question defeats the proposed interpretation in a model of the proof
rules. Lean checks the argument.

## 1. The problem

Imagine three stages in an argument.

1. We can form arbitrarily many distinct questions.
2. We can reason with a whole system of answers to questions.
3. We can put the systems themselves into a set and form subsets of that set by
   testing conditions on the systems.

[The first stage](a_finite_proof_of_infinity.md#1-how-many-questions-are-there)
follows already on three individuals. The
[space paper](../../space/space_from_reason_alone.md#37-euclidean-space-is-formed-from-logical-consistency)
uses the second. We want to know whether a proposed proof can reach the third in
the sense required by ZFC.

We have to specify our rules for stage 2. Here we continue to use the
[calculus $T$](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read).
One sort of variable ranges over writings made from a blank and binary brackets.
The other ranges over predicates on writings. The proof rules include classical
logic, induction on writings and comprehension for every formula with parameters
of both sorts. These are generous rules for testing a proposed proof. They are
not attributed to the space axioms.

The [model $M$](a_model_for_the_proof_rules.md) satisfies every closed
well-formed theorem of $T$. Each predicate of $M$ has a name called a predicate
letter. The letters are interchangeable whenever the predicates give the same
answers.

**Theorem 1.** Consider any proposed interpretation of sets in $M$ satisfying
the following conditions.

- Every set has a name given by a predicate letter. A letter can be invalid and
  a set can have several names. A valid name determines its value up to the
  proposed equality. Letters with identical answers are interchangeable.
- Validity and membership between named sets have formulas in $M$, possibly with
  fixed parameters.
- Substitution of equals preserves membership in both arguments.

Such an interpretation cannot satisfy Extensionality, Empty Set, Pairing, Union,
Infinity, Power Set and all the closed instances of Separation.

We allow the proposed interpretation to disagree with us about which sets are
numbers and which numbers exist. We do not stipulate that a set of answers in
the proposed interpretation has the same range of members as an external family
of predicates.

### 1.1 What will give the contradiction?

Recall the proof book of $T$. Each step permits a mark if its premise marks are
already available. A predicate $U$ on marks is **closed** if it preserves all
these steps at all inputs. Write $C(U)$ for this finite condition and put

$$
D(t)=\forall U\,(C(U)\to U(t)).
$$

For an output tag $b$, the rule for an assertion $p$ at input $t$ puts down the
mark $[b,[t,\ulcorner p\urcorner]]$. Consider

$$
q(x)=\neg D([b,[x,x]]),\qquad
a=\ulcorner q\urcorner,\qquad g=[b,[a,a]].
$$

[The transfer theorem](a_model_for_the_proof_rules.md#4-transferring-one-closed-predicate)
says something special about $M$. If we can describe another alphabet and a
closed predicate on it using the specified tests on names in $M$, the predicate
must contain that alphabet's reading of $g$.

We prove the following statement about the **hypotheses under test**.

**Theorem 2.** In any interpretation satisfying the set axioms listed in Theorem
1, there is a set $F$ of signs with a blank and bracketing operation, and a
subset $W$ closed under the proof rules on those signs, with $g$ absent.

Thus we need only verify that the data of Theorem 2 have the required tests on
names. The transfer theorem will then give a contradiction.

## 2. What can be put into one table?

Work in the proposed sets. We use the
[alphabet and recursion theorems](recursion_in_a_proposed_interpretation.md).
Write $o$ for the blank, $J(x,y)$ for a bracket, $F$ for the signs and $L$ for
the set of labels. Each sign is a subset of $L$. In particular $o$ is empty.
Every sign other than $o$ has two uniquely determined parts in $F$. A formula
preserved by bracketing and true of $o$ holds of every sign.

The recursion theorem allows us to form a table on $F\times Y$ for any fixed set
$Y$ of columns. An entry in the row at $s$ can use the results at the children
and grandchildren of $s$. Its rule must be given by a formula of membership. It
can refer to other **completed** tables as parameters.

### 2.1 Assignments

Inside the interpretation form

$$
U=\mathcal P(F),\qquad N=F^F,\qquad V=U^F.
$$

The exponent denotes the set of functions, obtained by Separation in the power
set of the product. For instance, $V$ is the set of assignments of predicates to
the predicate slots. For any assignment $r$ and new value $x$ of the appropriate
kind, form $r+x$ with the following answers.

$$
(r+x)(o)=x,\qquad (r+x)(J(h,i))=r(i).
$$

The graph is given by Separation. The two equations cover every position and
give a unique answer there, even when the position would never be used by a
well-formed expression.

### 2.2 Reading terms

For the first table take $Y=N\times L$. At expression code $s$ and assignment
$r\in N$, collect the labels in $L$ receiving positive answers. This defines a
value $v(r,s)$. With $n,l,j$ the tags for a variable, literal and bracket term,
use the following equations.

$$
\begin{aligned}
v(r,J(n,i))&=r(i),\\
v(r,J(l,x))&=x,\\
v(r,J(j,J(p,q)))&=J(v(r,p),v(r,q)).
\end{aligned}
$$

The test for a label is membership in the right side. Give no positive answers
in any other case. The third equation reads rows at two grandchildren.

Why is the result in $F$? Induct on a sign, requiring also that the assertion
hold at its children. The two hypotheses at a bracket give it for all the
grandchildren. The variable case uses the assignment's range. A literal is
already a sign. The bracket case uses closure under $J$. In every other case we
get $o$. We can decide whether a sign is a particular tag by following the fixed
finite tag through the sign's parts. There is no need for a function deciding
equality on all the internal signs.

### 2.3 Reading formulas

Now use $Y=N\times V$. Write $H(p,r,d)$ for a positive answer at the formula
code $p$, sign assignment $r$ and predicate assignment $d$. At the six formula
constructors the entry tests are as follows. We abbreviate the tagged writings
by the usual logical notation.

| Formula        | Test                         |
| -------------- | ---------------------------- |
| $t=u$          | $v(r,t)=v(r,u)$              |
| $P_i(t)$       | $v(r,t)\in d(i)$             |
| $p\land q$     | $H(p,r,d)\land H(q,r,d)$     |
| $p\to q$       | $H(p,r,d)\to H(q,r,d)$       |
| $\forall x\,p$ | $\forall x\in F\;H(p,r+x,d)$ |
| $\forall P\,p$ | $\forall Z\in U\;H(p,r,d+Z)$ |

Falsehood is written as the blank. Give a negative answer at the blank and every
other code outside the six cases.

A binary connective has the form $J(t,J(p,q))$. Its test uses the two rows at
$p,q$. A quantifier has the form $J(t,p)$ and uses the row at $p$. This explains
why we arranged for the recursion theorem to allow both children and
grandchildren. There is no monotonicity restriction on the rule, even for the
premise of an implication.

### 2.4 Changing assignments

In the proof book a substitution has its own code $s$. For each code we want the
relation between an assignment in which we read the rewritten expression and an
assignment in which we read the original. For signs this requires a table with
columns $N\times N$. For predicates the columns are $V\times V$. Write
$R_s(r,t)$ for either test, using the corresponding sort of assignment.

- Keeping all slots requires $r=t$.
- Skipping a slot requires $r=t+x$ for some $x$ of the right sort.
- Supplying a value requires $t=r+x$. For signs $x$ is the value of the supplied
  term at $r$. For predicates $x$ is the predicate at the supplied slot of $r$.
- Passing a change $u$ through a binder requires $r=r'+x$, $t=t'+x$ and
  $R_u(r',t')$ for some $r',t',x$.

Use the four corresponding code patterns of the
[rule book](../lean/ReasonZFC/Diagrams/SymbolRules.lean), allowing any payload
at the skip tag, and give a negative answer outside those patterns. Only the
last clause consults the table being built. The code $u$ is a child of the
current code. Here again a single rule gives an entire relation, even on codes
that an external proof would never use.

## 3. Checking a proof

The objects of §2 are now sets available as parameters in subsequent formulas.
Form one subset $B$ of $F$ by Separation, recognizing the following six kinds of
mark by their tags.

1. A sign lookup gives the right value at the indicated slot under every change
   of assignments specified by the code.
2. A predicate lookup gives the right predicate under every indicated change.
3. A term translation preserves its value under the indicated sign change.
4. A formula translation preserves truth under the indicated changes of both
   assignments.
5. A proof mark for $p$ requires $H(p,r,d)$ at every pair of assignments.
6. An output mark at $x$ for $p$ requires $H(p,r+x,d)$ at every pair of
   assignments.

**Lemma 3.** $C(B)$ holds inside the proposed interpretation.

_Proof._ Apply the tests to the actual patterns of the
[proof book](../lean/ReasonZFC/Diagrams/ProofBook.lean).

For a lookup with no change use equality of the assignments. For a skip use the
old value at a bracket position. For a supplied value use the new value at the
blank and the old one behind it. When passing a binder, both assignments have
the same new value. For an old sign position, one premise of the rule gives its
value before passing the binder. The other says that rewriting the resulting
term to skip the new position gives that same value. For an old predicate
position both lookups just skip the new value.

Term translation now follows at a variable, at a literal and by taking brackets
of equal values. For formulas the truth table gives the atomic rules and the two
connective rules. Through a quantifier, extend both related assignments by the
same value, using §2.4. The result holds for every such value. This verifies
substitution into each kind of expression.

The implication and conjunction patterns hold at each pair of assignments. Use
classical cases to eliminate a double negation, and apply the implication test
for modus ponens. Generalization tests the proof at an extended assignment.
Specialization uses the supply relation. To move a premise out of a quantifier,
the skip relation ensures its truth at the original assignment agrees with that
of the shifted premise at the extended assignment.

Equality is reflexive. Given two equal term values, the extensions supplying
them agree in every slot, so the two corresponding substitutions preserve the
same truth value. The remaining equations use the literal reading of a bracket,
its difference from the blank and unique recovery of the two arguments.

For the **induction rule** the proposed predicate $d(i)$ is an internal set.
Apply induction on $F$ to the formula $x\in d(i)$. The two premises of the
induction test give precisely the blank case and the bracket case.

For **comprehension** take a formula code $p$ and assignments $r,d$. By
Separation form

$$
Z=\{x\in F\mid H(p,r+x,d)\}.
$$

This uses **one fixed formula** with the truth table and the arguments as
parameters. In particular the rule works for every code $p$. The premise of the
comprehension rule says that $q$ is the result of skipping the new predicate
position in $p$. Hence

$$
H(q,r+x,d+Z)\quad\longleftrightarrow\quad H(p,r+x,d)
\quad\longleftrightarrow\quad x\in Z.
$$

So we can use $Z$ in the predicate position required by the conclusion. No
variable of the checking language was converted into a subset merely by
declaring it to be a predicate.

Finally, for an output at $x$, evaluate the proof of the implication with $x$ at
the first sign slot. The slot and the literal for $x$ agree. This gives exactly
the required output test. $\square$

### 3.1 One output that cannot be forced

_Proof of Theorem 2._ Read a finished writing in $F$ by replacing the blank and
brackets with $o$ and $J$. Distinct finished writings have distinct readings, by
unique parts and the difference between blank and bracket. Continue to use $a,g$
for their readings.

Suppose $g$ belongs to every closed member of $U$. By Lemma 3 it belongs to $B$.
The output test then gives the truth of $q$ at $a$. There are assignments at
which to apply this test, for instance the constant assignments of the blank and
the empty predicate.

Let us check this particular use of truth. Each term pattern of a proof rule is
made of slots, literals and brackets. With the indicated values in the slots,
§2.2 gives precisely the value of the pattern in $F$, by induction on the
pattern. A mark in the closure test asks whether this value belongs to the
predicate being tested. A premise becomes an implication and simultaneous rules
become a conjunction. Quantification over another slot extends the assignment by
each sign in $F$. The old slots all retain their values one place further back.
Induction on the fixed writing of the book therefore identifies its evaluated
closure condition with $C$ on $F$.

In $q$ we bind a predicate and test this condition. For each $Z\in U$ satisfying
it, the conclusion required is membership of $J(b,J(a,a))$ in $Z$. This is
exactly our supposition. But $q$ negates this statement. Hence the supposition
is false. By classical cases there is a closed $W\in U$ omitting $g$. $\square$

The proof uses $B$ to obtain a contradiction under the supposition. It does not
identify $B$ with the final witness $W$. Also, only the specific finite formula
$q$ has been evaluated against the external rule patterns. We have made no claim
that all the interpretation's signs are external writings.

## 4. From a proposed interpretation to a contradiction

_Proof of Theorem 1._ Return to the model $M$. Suppose we had the indicated
interpretation. Its equality agrees with having the same members, by
Extensionality and substitution. We can thus use the
[representation of values by existing names](recursion_in_a_proposed_interpretation.md#11-what-can-we-write-as-a-set)
in the inspection proof.

First, the closed Separation instances in the hypothesis are sufficient for that
proof. A formula can be presented with a large type of possible free positions.
Only finitely many of them occur. For an atom take its two parameters. For a
connective combine the stacks of parameters for its parts. At a binder, keep the
bound place distinct when passing to the body. Relabeling each occurrence with
the right value preserves truth by induction on the formula. Thus the matrix
used to separate a subset can be given a finite stack of parameter positions,
leaving the input position free. Apply the corresponding universally closed
instance and supply these parameters one by one. This reasoning needs no choice
of names for a large family.

Next fix a valid letter naming the empty set. For convenience let every invalid
letter read as this value. The incidence test remains definable. For each input
use a letter with the same answers if the input is valid, and a letter agreeing
with the fixed letter otherwise. Apply the original test on the two resulting
valid names. Every letter now has a unique value up to the interpreted equality.
Formally, we use the membership test of that value, with the proof that an
existing name gives that test.

Write $v(i)$ for the value of letter $i$. Every set has such a letter. Equality
of $v(i)$ and $v(j)$ can be tested by asking whether they have the same members
$v(k)$ for all letters $k$. Any formula of membership on these values has a
formula in $M$. For the quantifier step, range over all letters and use the fact
that every required value has some letter. This works even if many letters have
the same value.

By Theorem 2, take $F,o,J,W$ in this interpretation. The following are exactly
the five tests needed for transfer.

| Test         | Condition on the letters                |
| ------------ | --------------------------------------- |
| Names a sign | $v(i)\in F$                             |
| Same sign    | $v(i)\in F\land v(i)=v(j)$              |
| Blank        | $v(i)=o$                                |
| Bracket      | $v(i),v(j)\in F\land v(k)=J(v(i),v(j))$ |
| Marked sign  | $v(i)\in F\land v(i)\in W$              |

Each is definable by the preceding argument. For the bracket, use the graph
formula from the alphabet construction. The transfer theorem in $M$ puts $g$
into $W$, contradicting Theorem 2. $\square$

## 5. The scope of the check

The [Lean index](../lean/README.md#inspecting-the-proof-rules-from-within)
locates the proofs of Theorems 1 and 2 and Lemma 3. The argument uses classical
cases as an explicit hypothesis in the reasoning about the proof calculus. It
uses no Choice, Foundation or Replacement. Every set-theoretic operation of §2
or §3 is justified from the fragment **under test**.

This proves a limitation on what can be interpreted in one specific model of the
proof rules. It applies to a proposed proof once its translation yields the
specified data in that model. Theorem 1 on its own is a statement about names,
formulas and satisfaction. It leaves open how to check a proof using several
slots for each set description or different parameters for different finite
fragments.
