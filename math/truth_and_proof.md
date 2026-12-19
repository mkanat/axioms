# Truth and Proof on Collection Numerals

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

We give a sentence of first-order arithmetic that is true on Collection
numerals. Neither the sentence nor its negation has a proof in either of the
arithmetic calculi studied here. The sentence is specified by finite
instructions. The proof constructs a numerical check for provability in the
classical calculus and uses that very check to specify the sentence.

Arithmetic can express the existence of a proof. It cannot express truth for all
sentences of the same language. This second result persists under changes of
notation which arithmetic can describe, even if a sentence has many names.

We use two senses of proof. The Observer can check a particular finite
derivation in either calculus. Our proof about those calculi can consider all
possible derivations, of arbitrarily large size, and the meaning of a sentence
at every numeral. In that proof we establish the very sentence the two calculi
miss.

## 1. Can a correct checker miss a true sentence?

There are two ways a proposed proof might fail. The writer could have made a
mistake. Or there may be no proof to write. Can we distinguish these
possibilities without trying every piece of writing?

Consider this plan. For each numeral $i$ we have a certain question $H(i)$. Give
a checker a proposed proof of “no.” Then arrange for the question at one
particular $i$ to be **whether the checker ever accepts such a proof at that
very input**.

What could a proof of “no” accomplish at this input? Its acceptance would make
the answer yes. If an accepted proof justifies its conclusion, there cannot be
one. We have thereby answered the question ourselves. The answer is no.

There are several things to prove before this argument works.

1. The question must be writable in the language whose proofs we are checking.
2. A fixed numerical calculation must check the proposed evidence. It must cover
   every proof in the specified system.
3. We must justify the conclusions drawn from both a negative and a positive
   proof. In particular, a classical proof may use arguments which give no
   procedure for finding a witness.
4. We must actually supply the input with the promised property.

The [preceding paper](what_arithmetic_can_ask.md) dealt with the first and third
requirements and showed how to carry out the fourth given the second. We now
construct the check and put all four parts together.

### 1.1 What are we reasoning about?

The numerals are the finite descriptions beginning at B and pairing with A, with
A and B distinct current individuals. The language has only these numerical
instructions, addition, multiplication, equations and the usual logical
operations with number quantifiers. There is no primitive for truth, provability
or execution.

Our direct calculus is the one in
[What Can an Arithmetic Proof Do?](arithmetic_proofs.md). PA here is the
[precise classical presentation](what_classical_proofs_give.md#2-what-have-we-been-given)
with the additional initial lines $\neg\neg P\to P$. We reason about both
systems by examining finite writing. When we say a sentence is **true here**, we
mean that it holds with variables ranging over Collection numeral descriptions,
under the
[interpretation of the logical operations](lean/ReasonProblem/Logic/Meaning.lean).

## 2. Giving each formula a numeral

To record a pair of numeral descriptions use the previously constructed
$K(x,y)$, obtained by doubling $2y+1$ a total of $x$ times. Its projections
recover $x,y$, both strictly smaller than the code. A number describing a piece
of writing is independent of the number the piece of writing denotes. For
example, the code for the expression zero is $K(1,0)$, which is two.

### 2.1 Where does a variable refer?

In a scope with $n$ places, give the nearest place number zero and each earlier
place its previous number plus one. The valid references are exactly those less
than $n$. This assignment is one-to-one. A new quantifier adds a place to the
**description** of a question. Putting an actual numeral in that place is a
separate calculation.

Use the following codes. A tag $j$ with contents $u$ means $K(j,u)$. For two
contents use $K$ on the contents first.

| Tag | In an expression                | In a formula                     |
| --- | ------------------------------- | -------------------------------- |
| 0   | reference with its place number | unused                           |
| 1   | zero, with contents zero        | absurdity, with contents zero    |
| 2   | step on an expression           | unused                           |
| 3   | unused                          | all, with its body               |
| 4   | unused                          | existence, with its body         |
| 5   | sum of two expressions          | equality of two expressions      |
| 6   | product of two expressions      | conjunction of two formulas      |
| 7   | unused                          | disjunction of two formulas      |
| 8   | unused                          | implication between two formulas |

The grammar specifies whether to read an expression or a formula at each place.
Tags can therefore be reused in the two columns.

**Lemma 1.** With the scope and column fixed, equal codes give identical syntax.

_Proof._ Project the tag and contents. Different tags cannot agree since zero
differs from a step and steps cancel. For a reference, use the one-to-one
assignment of place numbers. For every compound instruction use the same
argument on the contents, increasing the scope in just the two quantifier cases.
$\square$

[Scopes and codes](lean/ReasonProblem/Proofs/Spelling.lean) ·
[Uniqueness](lean/ReasonProblem/Proofs/Unique.lean), `expression` and `unique`.

### 2.2 A calculation which substitutes correctly

Suppose we replace a free reference by an expression referring to the nearest
free input. Inside one additional quantifier that input is now a place farther
out. If we simply copy the replacement, its reference zero will point to the new
variable.

Our traversal takes a rule for replacing references. On entering a quantifier,
make a new rule. Keep reference zero as it stands. For reference $i+1$, use the
old replacement at $i$ and move all the references of that replacement one place
out. The latter calculation is a traversal of an expression, which contains no
quantifiers. Thus there is no circular call to the rule for entering a
quantifier.

For a variable, apply the current replacement. For a constant, leave it alone.
For every other instruction, retain the tag and traverse its children, using the
new rule just in the quantifier cases. We implement this by repeating a bounded
instruction. At depth zero use a default answer. At the next depth allow one
more layer of traversal.

**Lemma 2.** For any legal substitution, a traversal with depth strictly greater
than the code gives exactly the code of the substituted expression or formula.

_Proof._ Every child has smaller code. Induct first on the expression. The
hypothesis on the rule supplies the reference case. Each recursive call on a
child has sufficient depth, so the step and binary operations preserve the
claim. In particular this proves the result for moving all references one place
out. The new rule above therefore realizes exactly the substitution under a
binder. Now induct on the formula, using the expression result at equations and
the new rule in each quantified body. $\square$

We can always supply one more than the code as depth. The check never has to
tell whether an unbounded calculation will finish. This bound can be extremely
wasteful.

[Traversal program](lean/ReasonProblem/Proofs/Traversal.lean) ·
[Expressions](lean/ReasonProblem/Proofs/Walk.lean), `replaceAt` ·
[Binders](lean/ReasonProblem/Proofs/Under.lean), `Represents.under` and
`substitution` · [Applications](lean/ReasonProblem/Proofs/Operations.lean),
`instanceAt`, `weakened` and `inductionAt`.

## 3. Checking every proof

How do we know we covered all the possible ways of presenting a proof? We use a
different kind of evidence from a writer's original proof. The proposed
certificate is just a **table length**.

At each length we can construct a particular finite table. Its entries have
three fields. They give the kind of entry, a scope length and a code. The three
possible kinds assert that the code writes an expression, a formula or a formula
proved in PA.

### 3.1 What can go into the table?

Start empty. Use the
[finite positive rules](what_arithmetic_can_ask.md#33-rules-for-recording-conclusions)
to record entries. Each step supplies numerical parameters. It tests
requirements against the existing table and records the indicated results. Every
parameter row is supplied again beyond every given finite length.

The [actual rules](lean/ReasonProblem/Proofs/Rules.lean) form six groups.

1. Record the expression constructors. To use place $i$ in a scope of length
   $n$, exhibit a remainder $r$ with $i+1+r=n$.
2. Record the formula constructors. The requirements include expressions for
   equations and one more place for the body of a quantifier.
3. Record the propositional initial lines, including classical double negation
   removal, on the required formulas.
4. Record equality and the initial arithmetic calculations on the required
   expressions.
5. Record the initial lines for quantifiers, substitution of equals and
   induction. Use Lemma 2 for every substitution.
6. Apply an implication to its premise or introduce a universal quantifier on a
   proved formula with one more free place.

For example, an induction instance begins with the writing of a formula $P$ with
one extra place. The rule calculates $P(0)$ and $P(S(x))$. It can now write the
implication from the initial case and the universally quantified step to
$\forall x\,P(x)$. There is no requirement to establish each of the infinitely
many instances before writing this line.

### 3.2 Soundness and coverage

Checking one length is a finite calculation. The next assertion about all
lengths has another use. It lets us infer that no proof exists if we can rule
out an entry at every length.

**Theorem 1.** For every scoped formula $P$, its proof entry occurs at some
finite length if and only if PA has a derivation of $P$.

_Proof of soundness._ Require every entry to have the asserted interpretation
for every assignment of reference numbers appropriate to its scope. The two
syntax groups preserve this interpretation by the grammar. Each group of initial
lines yields a genuine initial line. Lemma 2 supplies the substitutions even
when the formulas contain quantifiers. For application, Lemma 1 ensures that the
proved premise is exactly the premise of the proved implication. For
generalization, read the previous proof in the extended scope. The property is
preserved by all rules and therefore holds throughout every finite table.

_Proof of coverage._ Every expression and every formula gives an entry by
induction on its writing. For a proof, induct on its derivation. At every
initial line the needed syntax entries occur. At an inference use the already
obtained proof entries. In all cases a finite list of entries suffices. Once
these have appeared, the schedule will supply the required row again. Its
conclusion then appears. $\square$

Thus a proposed length can be checked by a numerical program. A failed length
says nothing about later ones. The theorem justifies reasoning about the
**absence** of a proof only when we have a separate argument covering all
lengths.

[Meaning of an entry](lean/ReasonProblem/Proofs/Judgment.lean) ·
[Soundness](lean/ReasonProblem/Proofs/Sound.lean), `accepts` ·
[Coverage](lean/ReasonProblem/Proofs/Complete.lean), `includes` and `proof_iff`
· [The checker](lean/ReasonProblem/Proofs/Program.lean), `test` and `exactly`.

## 4. The sentence

The [execution formula](what_arithmetic_can_ask.md#4-one-formula-for-execution)
$E(p,x,y)$ says that the program writing $p$ on data $x$ gives $y$. For an
actual numerical program this holds exactly at the correct result. Recall the
particular arithmetic question

$$
                       H(i)=\exists k\,E(i,K(i,k),0).
$$

A program used in this formula has its own numerical writing. The number of a
program and the number of an arithmetic sentence are used in different places.
No numerical value is given an automatic interpretation as both.

### 4.1 Specifying the input

Make the following program $D$.

1. Read the two projections $i,k$ of the supplied numeral.
2. Write the arithmetic sentence $\neg H(i)$ by substituting the numeral for $i$
   into the formula. Use the program of Lemma 2.
3. Construct the proof table at length $k$.
4. Return zero if it contains the entry for a proof of this sentence in the
   empty scope. Return one otherwise.

Every operation is a direct program. Let $d$ be the program writing of $D$ and
let $G$ be the sentence $\neg H(d)$. This specifies the particular numeral and
sentence by finite constructions. Expanding $d$ as a row of steps would be
impractical. The Lean proof works on the instructions for the numeral and does
not try to print that row.

By the execution theorem and Theorem 1,

$$
\begin{aligned}
 H(d)
 &\longleftrightarrow \exists k\;D(K(d,k))=0\\
 &\longleftrightarrow \text{there is a PA proof of }G.
\end{aligned}
$$

We established the equivalences by reasoning about the meaning of arithmetic on
the numerals. We do not need a PA derivation of the equivalences themselves.

### 4.2 Why neither proof exists

We have finished specifying the sentence. Now we reason about what would follow
from **any** proposed proof of it. We can rule out every length at once.

**Theorem 2.** $G$ is true on Collection numerals. Neither $G$ nor $\neg G$ has
a PA proof. The same holds for the direct calculus.

_Proof._ For this particular $H$, the
[negative translation calculation](what_arithmetic_can_ask.md#63-can-a-proof-itself-serve-as-the-check)
shows that a PA proof of a negative instance gives the truth of the negative
instance. A PA proof of a positive instance gives its double negation. This is
the exact soundness information we will use.

Suppose $H(d)$. The equivalence gives a PA proof of $G$, so $\neg H(d)$. This
contradiction proves $\neg H(d)$, which is $G$.

A PA proof of $G$ would now give $H(d)$ by the other direction of the
equivalence, a contradiction. A PA proof of $\neg G$ would give a PA proof of
$H(d)$ by classical double negation removal. This would justify $\neg\neg H(d)$,
also a contradiction.

Every direct proof translates to PA without changing its conclusion. Therefore
neither direct proof exists. $\square$

This resolves the question in Section 1. On any three distinct current
individuals, even the
[reader for classical proof Collections](what_classical_proofs_give.md#61-what-happens-with-bad-writing)
cannot accept a proof of either answer. Its correctness on every proposed
inscription is consistent with the absence of an acceptable inscription.

[The numerical input and the sentence](lean/ReasonProblem/Proofs/Incompleteness.lean),
`checker`, `number`, `sentence`, `fixed`, `independent`, `direct` and
`no_inscription` ·
[Actual Collections](lean/ReasonProblem/Proofs/Collection.lean), `neither`.

## 5. Could arithmetic describe truth instead?

Theorem 1 and the
[arithmetic description of rule tables](what_arithmetic_can_ask.md#41-what-is-actually-in-the-formula)
supply an arithmetic formula for **provability**. On the code of every sentence
it holds exactly when the sentence has a PA proof. We can now state the
corresponding question about **truth** on precisely the same codes.

Write $[P]$ for the numeral coding a piece of arithmetic writing $P$. Given the
code $u$ of a formula with one free place, let $f(u)$ be the code obtained by
filling that place with the numeral for $u$ itself. To calculate it, write the
step expression for $u$ and substitute. This operation has a direct program. As
a consequence its graph has an arithmetic formula $F(u,v)$.

**Theorem 3.** No formula $T$ of arithmetic holds on the codes of all true
sentences and fails on the codes of all false sentences.

_Proof._ Given $T$, write

$$
                 L(x)=\exists y\,(F(x,y)\land\neg T(y)).
$$

At each $x$ the graph supplies exactly one $y=f(x)$. Take $u=[L]$ and let $Q$ be
the sentence $L(u)$. Then $f(u)=[Q]$, so

$$
                   Q\longleftrightarrow\neg T([Q]).
$$

If $Q$ were true, $T([Q])$ would hold and the equivalence would refute it.
Therefore $Q$ is false. But now $T([Q])$ must fail, so the equivalence gives
$Q$. $\square$

There is no need to assume beforehand that every sentence is either true or
false. The proof obtains the particular negation it uses. The
[Lean proof](lean/ReasonProblem/Proofs/Negative.lean) gives the analogous
obstruction when statements and the proposed truth formula are both interpreted
by the negative translation. The graph calculation in that case uses the double
negation of the equation $f(x)=y$, which suffices against a refutation.

[Provability and the diagonal calculation](lean/ReasonProblem/Proofs/Truth.lean),
`provability`, `writeSelf`, `diagonal` and `no_truth`.

### 5.1 Does the choice of notation matter?

Suppose a sentence can have several alternative names. Let $R(x,y)$ describe
that $y$ is such a name for the sentence with code $x$. Require that every
sentence has at least one name. If $R$ is expressible in arithmetic and an
arithmetic formula $U$ works correctly on every such name, then

$$
                    \exists y\,(R(x,y)\land U(y))
$$

works on the original codes. This contradicts Theorem 3. We did not require a
way to choose a preferred name.

In particular the result applies when both translations and affirmative answers
are specified by finite certificate checks. It even applies to procedures that
only have to find evidence on true instances. A check for arbitrary **true
sentences** differs in this respect from the check for arbitrary **provable
sentences**.

[Representation theorem](lean/ReasonProblem/Proofs/Representation.lean),
`through_iff`, `no_other` and `no_checked_names`.

### 5.2 Can this occur in a calculation?

[Which Programs Name a Number?](../computation/which_programs_name_a_number.md#32-one-specific-sentence-about-a-program)
applies the checker to a specific program for numerical approximations. Every
run returns the interval $[0,0]$, but neither of the two arithmetic calculi
proves or refutes the stated sentence expressing agreement of its answers. The
construction gives the program as well as the sentence.

## 6. What does this tell us about foundations?

We have proved a particular case of
[Gödel's first incompleteness phenomenon](https://doi.org/10.1007/BF01700692)
and a form of
[Tarski's undefinability result](https://plato.stanford.edu/entries/tarski-truth/).
For the general first theorem, its hypotheses and Rosser's strengthening, see
[Gödel's Incompleteness Theorems](https://plato.stanford.edu/entries/goedel-incompleteness/).
We used a proved soundness property of the specified arithmetic. We have made no
argument from mere consistency for all possible theories, and no claim about the
second incompleteness theorem.

The proofs check the syntax, substitution, finite evidence, execution and the
particular missed sentence for this system. They do not assume the consistency
of PA or import an incompleteness theorem. The
[dependency audit](lean/ProblemAudit.lean) checks the numerical argument without
any axiom dependencies or Lean natural numbers. The corollary on current
participants also uses the space formalization.

The distinction at the beginning of
[Proof From Reason Alone](../proof/proof_from_reason_alone.md) is important
here. What follows from given information and what a specified calculus lets us
certify are separate questions. We used reasoning in a language in which we
could discuss all the finite proofs in the calculus. The truth of $G$ is an
example of what that reasoning can establish. It does not add a line to either
calculus or give the Observer a new decision. Any further proposal to describe
truth must specify the language whose truth it describes and the reasoning used
to justify that description.
