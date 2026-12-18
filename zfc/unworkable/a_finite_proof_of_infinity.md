# A Finite Proof of Infinity

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

With three individuals we can always give a permissible Similarity question
missing from any finite record. We can even require the new Collection to be
absent in every role, under every regrouping. How much of set theory can we
obtain using these questions?

We give a finite proof of the axiom of Infinity under a particular definition of
membership. The formulas and every step of the proof are explicit data checked
in Lean. The proof needs no choice of answers, no sets of predicates and no
induction rule. We also check which other axioms of ZFC hold with that same
definition. Pairing already fails.

## 1. How many questions are there?

Take three existing individuals A, B and C. Start at B. At each step form the
Collection of A with the preceding result. Here are three questions.

- How does C compare A with $(A,B)$?
- How does C compare A with $(A,(A,B))$?
- How does C compare A with $(A,(A,(A,B)))$?

Two facts about such questions appear in the Lean development of
[Space From Reason Alone](../../space/space_from_reason_alone.md).
[Ask.three](../../space/lean/ReasonSpace/ReasonSpace/Foundations/Questions.lean)
gives the minimum number of individuals. In the three-label setting,
[eventual_question](../../space/lean/ReasonSpace/ReasonSpace/Independence/Criteria.lean)
starts with a permissible comparison and gives permissible comparisons
arbitrarily far along a related sequence of mixtures. Its varying alternative
approaches the original second alternative.

We need the result before assuming a number system or a Euclidean
representation. We will also want to go from an arbitrary finite record to a
question outside it. So we use the
[regrouping test](writing_the_space_axioms.md#21-descriptions) and the
[existing proof on numeral writings](../../math/lean/ReasonProblem/Formation/Numeral.lean).

Write $u_0=B$ and $u_{n+1}=(A,u_n)$. The subscripts stand for these very
writings with two designated roles. A zero subscript is the terminating role and
a successor subscript adds one wrapper. Thus when we say “for each $n$” here we
are reasoning about finished expressions. There is no independently supplied set
of natural numbers.

**Theorem 1.** The following conditions on the current stock are equivalent.

1. Some Similarity question is permissible.
2. At least three distinct individuals are present.
3. We have a family of permissible questions with fixed subject and fixed first
   alternative, one distinct question per numeral writing, even disregarding
   order of alternatives.
4. Given any finite record, we can supply a permissible question with a
   Collection that occurs nowhere in the record as a subject or alternative,
   even after regrouping.

_Proof._ Participation gives the three individuals from any permissible
question. For the converse use our displayed family, with $u_{n+1}$ in the
varying position. C, A and B supply the three representatives. Every $u_n$
contains B, so it differs from both A and C. At each step we can actually form
the new Collection.

To check distinctness, track the contribution of B. Start with zero at A and one
at B, and take the mean at a bracket. The three regroupings preserve the result.
It stays positive and strictly decreases with each further wrapper. The
arithmetic of this test uses only substitutions in the writings and ratios of
them. The proofs
[usable and exact](../../math/lean/ReasonProblem/Formation/Numeral.lean)
establish legality and identity under the space paper's original rules. In
particular swapping the two alternatives can never identify two different
questions in our family.

Here is an explicit bound for the last condition. Encode each description as a
binary writing with tags for an individual and for a bracket. Count the forks,
including those in the tags and labels. Let $d(t)$ be this count and let $h_n$
be the contribution of B in $u_n$.

If a description $t$ could be a regrouping of one of the $u_n$, all of its
leaves are A or B. Its contribution of B is either zero or at least $h_{d(t)}$.
This is true at a leaf. At $t=(x,y)$ a positive contribution from either part
contributes at least half its previous lower bound. The whole writing has at
least one more fork than either part. This proves the claim by induction. No
test of whether the description actually regroups to any $u_n$ is needed.

Sum the fork counts in all three positions of every entry of the record, giving
$k$. Use $u_{k+1}$. Its contribution is positive and below the bound for each
such position. The count works even for a proposed record with impossible
answers or malformed writings. This proves condition 4. Taking the first
question of condition 3 or applying condition 4 to a blank record gives
condition 1. $\square$

There is no assertion that the record contains all consequences of its
decisions. An absent question can have a forced answer.

## 2. Can we give these questions arbitrary answers?

Here are two tests of the inference from the number of permissible questions to
the freedom of their answers. Put $v_n=u_{n+1}$.

**Theorem 2.** There is an infinite family of questions on three individuals
whose answers are all forced ties. There is another for which strict answers
favoring the first, then the second, then the first alternative are impossible
at any three successive positions.

_Proof._ Ask $(v_n,C)$ to compare $v_n$ with C. The subject contains all three
individuals, $v_n$ contains just A and B, and C contains only C. They are
distinct and can use A, B and C respectively. Balance forces a tie.

For the other family ask $v_n$ to compare B with C. A is a representative of
$v_n$. A itself may compare B with C as well. Suppose the answers at three
successive positions strictly favor B, C and B in that order.

- If A weakly favors B, Agreement makes the second answer strictly favor B,
  using the first answer.
- If A weakly favors C, Agreement makes the third answer strictly favor C, using
  the second answer.

At least one of these cases holds. All the questions used by Agreement are
permissible, and $v_{n+1}=(A,v_n)$. The same proof by repetition excludes this
pattern with arbitrary gaps. $\square$

The two tests concern particular families. Neither precludes reading an
arbitrary pattern by a different procedure, for instance one which uses earlier
replies to determine the next question. The
[reader argument](sets_from_possible_answers.md#appendix-how-do-we-supply-the-answers)
undertakes this further work under its stated proof convention. The following
interpretation will use **no replies** at all.

## 3. What would count as a proof of Infinity?

We have just established that we can always make another question. In the
language of set theory, the axiom of Infinity asks for a single object $w$. It
must have an empty member. For every member $x$ there must be a member $y$ such
that

$$
\forall z\,\big(z\in y\ \longleftrightarrow\ z\in x\ \lor\ z=x\big).
$$

There is no symbol for successor in this formula. Both the original member and
the new member are sets. The same $\in$ is used between any two sets.

An **interpretation** gives a domain, equality and membership by formulas.
Replace each membership and equality by its definition. At each quantifier
restrict its variable to the domain. To prove Infinity in that interpretation we
must now supply a derivation of this translated sentence.

We distinguish two checks.

1. Does the definition mean what we say it means?
2. Does the derivation consist of permitted steps, even if we remove all the
   theorems in the checking language about that meaning?

The second check is particularly important. A Lean theorem about a type of
numerals can use induction, or quantify over every predicate that Lean can
express. How could we tell whether the argument for Infinity needed either?

### 3.1 The proof language

Use the [finite signs](writing_the_space_axioms.md#2-a-stock-of-current-names)
with blank $o$ and binary writing $[x,y]$. Square brackets are syntax. They
carry no permission to form a Collection of two identical participants. The
[sign coding](../lean/ReasonZFC/Diagrams/Forks.lean) already gives distinct
Collection numeral labels for distinct signs when A and B are available.

Allow variables, literal signs and brackets as terms. Use equality of writings,
falsity, and the usual first-order connectives and quantifiers. There is just
one additional atomic formula, “the mark $t$ can be written according to the
given finite grammar.” Fix the grammar for the whole proof.

The inference rules are as follows.

- Use constructive natural deduction, including substitution and equality.
- A bracket differs from the blank. Equal brackets have equal corresponding
  parts. A literal bracket can be expanded into its two literal parts.
- Establish a mark by a rule of the grammar, or inspect the last rule used to
  establish a mark.

For the last item the proof checker generates a formula from the grammar. Take a
disjunction over the possible rules. For each rule quantify existentially over
its input slots. Require its premise marks and equality of its conclusion to the
mark at issue. We can pass either way between this formula and the mark. This is
exact for finite derivations. Following a last step recovers the rule, slots and
premises. Conversely, the given premises can be followed by that rule. No step
postulates a completed set of marks.

A flag enables one more rule when specified. To prove a formula for all signs we
can prove it for the blank and prove it for a bracket assuming it for the two
parts. We record separately when this structural induction rule is used.

This is a first-order checker for proofs about **syntax**. It uses the same
finite grammar formalism as the
[checker for participant descriptions](writing_the_space_axioms.md#3-how-to-ask-whether-a-mark-can-be-written).
It does not need the latter paper's notation for quantifying over possible
answers. No rule allows a Lean proof of the meaning of a formula to serve as a
proof of the formula. None of the set axioms is an inference rule.

### 3.2 The two rules for membership

Use the following abbreviations.

$$
E=[o,o],\qquad Sx=[E,x],\qquad W=o.
$$

Write $x\prec y$ for a mark $[x,y]$. Here is the whole grammar.

$$
\frac{}{x\prec Sx}
\qquad\qquad
\frac{x\prec y}{x\prec Sy}
$$

The left slot $E$ in $Sx$ distinguishes successors from $E$ itself. In
particular neither $E$ nor $W$ can be the right side of a mark.

Define the following formulas.

$$
\begin{aligned}
N(x)&\quad\Longleftrightarrow\quad x=E\ \lor\ E\prec x,\\
D(x)&\quad\Longleftrightarrow\quad N(x)\ \lor\ x=W,\\
x\in y&\quad\Longleftrightarrow\quad x\prec y\ \lor\ (y=W\land N(x)).
\end{aligned}
$$

Use $D$ for the domain and literal equality for equality. We have designated one
writing, the blank, to refer to all the numeral writings by one uniform test.
This is the substantive choice of interpretation. $W$ is neither an infinitely
nested Collection nor a new individual.

**Theorem 3.** In the reading by finished signs, $W$ has precisely the members
$E,SE,SSE,\ldots$. Membership between these members is the strict order on the
corresponding numeral writings. For each choice of A, B and C as in Theorem 1,
the members correspond one to one with the family of questions in that theorem,
through all regroupings of the varying alternative.

_Proof._ A mark $x\prec y$ has exactly the form obtained by applying $S$ one or
more times to $x$ to obtain $y$. These marks are closed under the two rules, and
each is obtained by the first rule followed by repeated uses of the second. In
particular $N(x)$ holds exactly for the writings starting at $E$ with zero or
more applications of $S$. Two such writings agree exactly when their wrapper
counts agree, by cancellation and the difference between $E$ and any successor.

Thus the first disjunct for membership in $W$ is impossible and the second gives
exactly those writings. Membership between them tests whether adding at least
one wrapper to the first can give the second. This is strict order by
[the definition on the writings](../../math/lean/ReasonProblem/Finite/Order.lean).
Match a member with $n$ wrappers to the question with $u_{n+1}$. Theorem 1 gives
legality and exact identity of the questions. $\square$

This proof that the interpretation has the intended meaning uses induction on
finished expressions. The next argument does not invoke Theorem 3.

## 4. The proof inside the checker

**Theorem 4.** The translations of Empty Set and Infinity have finite
derivations with structural induction disabled.

_Proof._ For any $x$, if $x\prec E$ or $x\prec W$, inspect the last rule. Either
requires a successor in the right position. Both are impossible. Likewise $N(x)$
excludes $x=W$.

It follows that $E$ belongs to the domain and has no members. Also $W$ belongs
to the domain, $E\in W$, and $x\in W$ implies $N(x)$.

Suppose $N(x)$. Then $N(Sx)$, using the first rule if $x=E$ and the second if
$E\prec x$. Therefore $Sx$ is in the domain and $Sx\in W$. For any $z$ in the
domain, inspection gives

$$
z\in Sx\ \longleftrightarrow\ z\prec Sx
\ \longleftrightarrow\ z=x\ \lor\ z\prec x
\ \longleftrightarrow\ z=x\ \lor\ z\in x.
$$

For the middle equivalence read the two rules backwards and then forwards. For
the last, use $x\ne W$. The witnesses for the translated axiom of Infinity are
$W$, $E$ and, at the arbitrary member $x$, the term $Sx$. $\square$

The [actual proofs](../lean/ReasonZFC/Diagrams/DeepInfinity.lean) have types
`Proves false SetLanguage.emptySet` and `Proves false SetLanguage.infinity`,
where `false` switches off the induction rule. The proof of Infinity is one
finite tree. It is possible to supply the successor uniformly because the
grammar itself describes adding a single wrapper.

## 5. Keeping the same membership test

The other sentences use precisely the translation in §3.2. Here is the result of
checking a proof of each sentence or of its negation. A “yes” in the last column
describes the proof supplied. We make no minimality claim.

| Target                           | Proved   | Uses induction |
| -------------------------------- | -------- | -------------- |
| Empty Set                        | Yes      | No             |
| Infinity                         | Yes      | No             |
| Foundation                       | Yes      | No             |
| Choice, by a choice graph        | Yes      | No             |
| Extensionality                   | Yes      | Yes            |
| Union                            | Yes      | Yes            |
| Pairing                          | Negation | No             |
| Separation, one bounded instance | Negation | No             |
| Replacement, one instance        | Negation | No             |
| Power Set                        | Negation | Yes            |

**Theorem 5.** All the certificates in the table exist. Each negative entry
rules out a positive certificate in this interpretation, even with induction
enabled.

_Proof._ Every nonempty set here contains $E$. For a numeral this follows from
the two cases of $N$ and the emptiness of $E$, and for $W$ it follows
immediately. So $E$ is a disjoint member as required by Foundation.

For Choice, consider a set all of whose members are nonempty. It can have no
members, since otherwise $E$ is one of them. The empty graph has exactly the
required domain and chooses one member of each set in that domain. This is a
very weak success. We have checked the sentence with ordered pairs, totality and
uniqueness, but the interpretation supplies no nonempty family to which it
applies. We have used no choice principle in making the proof.

Three consequences of structural induction will be useful.

1. If $x\prec y$ and $y\prec z$, then $x\prec z$. Induct on $z$. A mark entering
   a bracket requires it to be $St$ for its right part $t$. Inspection gives
   $y=t$ or $y\prec t$. In the second case apply the induction hypothesis. In
   either case use the second rule to finish.
2. There is no $z\prec z$. Again a bracket with such a mark would be $St$. Since
   $t\prec St$, either $St=t$ or $St\prec t$ would give $t\prec t$, using
   transitivity in the second case.
3. If $N(y)$ and $x\prec y$, then $N(x)$. For $y=St$, $N(t)$ follows by
   inspection of $E\prec St$. We have $x=t$ or $x\prec t$, and can apply
   induction in the latter case.

For Extensionality, $E$ is distinguished from every nonempty set, and each
numeral is distinguished from $W$ by the numeral itself. Every nonzero numeral
is $Sx$ for a numeral $x$, by inspection. If $Sx$ and $Sy$ have the same
members, each contains the other's final member. Thus $x=y$ or both $x\prec y$
and $y\prec x$. The latter gives a loop.

For Union the witnesses for $E,Sx,W$ are $E,x,W$ respectively. Each member of
$x$ belongs to a member of $Sx$ via $x$ itself. For the converse inspect the
intermediate member and use transitivity. Each member of $W$ belongs to its
successor in $W$, and every member of a member of $W$ is a numeral by item 3.

Now let $1=SE$. There is no set whose only member is $1$. Any such set would
also contain $E$. This refutes Pairing applied to $1,1$. Separating the nonempty
members of $W$ would keep $1$ and omit $E$, also impossible. Replacement for the
formula $y=p$ with parameter $p=1$ and input set $1$ would give the missing
singleton. Here we use the version requiring the exact image.

Finally $W$ is a subset of itself. Its power set would contain $W$. But every
member of every set is a numeral by item 3 and the definition of membership, and
$W$ is no numeral.

Each deduction has a corresponding proof tree. For the last assertion check
soundness by induction on proof trees. The logical rules preserve satisfaction,
the mark rules use the last-step equivalence in §3.1, and structural induction
is valid by induction on a finished sign. A positive certificate and a
certificate of its negation would give a contradiction under the same reading of
the same formula. $\square$

## 6. What came from the space axioms?

Three individuals give us the questions. The comparison laws constrain their
answers in Theorem 2. The proof of the translated Infinity sentence itself uses
only finite syntax, which we could use in another subject entirely. The
interpretation supplies one sign whose members correspond to these questions. It
neither forms an infinite Collection nor ensures that every group of questions
determines a set.

The [Lean index](../lean/README.md#a-finite-proof-of-infinity) lists the proofs.
Theorems 1–3 concern the meanings of the writings and the laws. The entries of
§5 also have proof trees in the first-order calculus. Neither check uses Lean
axioms, built-in numbers, creation histories or Euclidean representation. See
also the
[limit for a stronger proof language](limits_of_proofs_about_possible_answers.md).
