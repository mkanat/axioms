# Can We Write a Question about Truth?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

For each arithmetic sentence we can ask whether it is true. Can we write **one**
question that does this given the number of **any** arithmetic sentence?
Arithmetic cannot. One existential quantifier over arithmetic writings suffices.
One universal quantifier works too.

We construct both questions and show that they agree even on numbers which do
not name sentences. There is no arithmetic writing giving the same answers. We
then construct a second range of finite writings which has such a writing. Both
ranges justify all the proof rules of
[Quantifying over Written Questions](quantifying_over_written_questions.md).
They give opposite results for the proposed enlargement of comprehension. This
proves independence in each of the two specified calculi.

The Observer can form a finite inscription of a question. In the proof we
interpret its quantifiers over all numerals or all the writings in the given
range. This lets us prove what a question means without giving an instruction
for deciding its answer.

## 1. Can you hand me the question?

Ask whether there is an $x$ satisfying $x+x=1$. You can hand me an arithmetic
writing of this question. I can put the numeral $3$ in place of $1$, or I can
replace $1$ by a variable. These operations on the writing make no use of the
answer.

Now number the sentences of arithmetic. I want a question $T$ with one open
number place. If I put the number of our sentence in that place, $T$ should say
just what the sentence says. And this should work for every sentence.

There are two requirements worth distinguishing.

1. Can we ask such a question in the language which lets us quantify over
   arithmetic writings?
2. Can we produce one of those arithmetic writings whose answers agree with it?

We will answer yes to the first and no to the second. We will also determine
what additional writings suffice.

### 1.1 What is given?

The numerals are the [Collections](why_induction_works.md) starting at B and
pairing with A. The question arguments in our first interpretation are the
[writings](quantifying_over_written_questions.md#12-what-is-a-question) of
formulas of first-order arithmetic with one available place. Arithmetic
comprehension constructs another such writing from a formula which binds only
numbers and may use any given question arguments.

In the proof call a range **adequate** if every such request with arguments from
that range has a representative in it. A representative is a question agreeing
at every numeral. We have already constructed one adequate range. We will
construct another. We use no premise that all predicates, all sequences of
answers or all subsets of numbers are available.

We give the proof first for the direct reading. Section 5 accounts for the
classical calculus.

## 2. A table that can be written

Use the
[numbering of arithmetic expressions and formulas](truth_and_proof.md#2-giving-each-formula-a-numeral).
The code $K(x,y)$ of two numerals is obtained from $2y+1$ by doubling $x$ times.
Both projections are calculations on numerals, and each entry is strictly
smaller than the code. The tag of a formula and the codes of its parts are
recorded by this pairing. In particular each immediate part of a formula has a
smaller code.

We also need to know what numbers to supply for open places. Use zero for the
initial assignment. Given an assignment $e$, use $K(i,e)$ to supply $i$ at a new
nearest place. Take the second projection once per place skipped, then the
first. This recovers the supplied value at every legitimate reference.

### 2.1 What is in one row?

For a proposed question $P$, abbreviate $P(K(c,e))$ by $P[c,e]$. Read this as
the proposed answer about formula $c$ at assignment $e$. The whole table will be
**one question**. A row may still ask about every assignment.

Specify a local requirement $L(P,c,e)$ by reading the tag of $c$. Each reference
to a row $j$ means the conjunction of $j<c$ and the request about that row.

| Tag                                     | Requirement                                                                  |
| --------------------------------------- | ---------------------------------------------------------------------------- |
| Equality                                | Evaluate the two coded expressions at $e$ and compare the results.           |
| Conjunction, disjunction or implication | Combine the requests about the two parts at $e$ by the indicated connective. |
| Universal number quantifier             | For every $i$, request the body at $K(i,e)$.                                 |
| Existential number quantifier           | For some $i$, request the body at $K(i,e)$.                                  |
| Any other tag, including absurdity      | Absurdity.                                                                   |

Evaluating a coded number expression is a finite calculation. Start with a rule
returning zero. At the next step read the tag, fetching a variable or performing
the indicated arithmetic with the previous rule on the parts. On a code $w$ use
$Sw$ steps. Induction on a valid expression proves that any number of steps
greater than its code gives its value. The program has a specified answer even
when the code is meaningless. Its arithmetic graph is supplied by the
[description of calculations](what_arithmetic_can_ask.md).

Thus $L$ is an actual arithmetic formula with the one question parameter $P$.
The instructions for it expand into the language. They introduce no truth test.

[Expression program](lean/ReasonProblem/Questions/Calculate.lean), `expression`
and `calculation` ·
[Building formulas](lean/ReasonProblem/Questions/Define.lean), `Defines` ·
[Local clauses](lean/ReasonProblem/Questions/Clause.lean), `clause` and
`formula`.

### 2.2 How many rows?

Say $P$ is correct below $n$ if

$$
       C(P,n) \quad\text{means}\quad
       \forall c<n\ \forall e\ (P[c,e]\leftrightarrow L(P,c,e)).
$$

The bound on rows leaves the number quantifier over $e$ unrestricted.

**Theorem 1.** Given $n$ we can write an arithmetic question $P_n$ correct below
$n$. Any two correct questions below $n$ agree on every such row, at every
assignment.

_Proof._ Start with the question always giving absurdity. There is no
requirement below zero. Given $P_n$, write a question using its argument as a
pair. If the row is $n$, use $L(P_n,n,e)$. Otherwise keep the old question.
Arithmetic comprehension supplies this writing by substitution. Every earlier
row is unchanged. The requirement at $n$ can refer only to earlier rows, so it
still holds with the new question in place of $P_n$. This proves the
construction step.

For uniqueness, if two correct questions agree below a row, the local
requirements at the row agree. Hence the two questions agree there too.
Induction gives agreement below $n$. We claim neither agreement at later rows
nor identical spellings. $\square$

This construction writes a formula by finitely many substitutions. **It does not
fill in infinitely many answers.** In particular, writing the universal clause
produces a quantified formula. It never calls for a run over every numeral.

[Arithmetic requirement](lean/ReasonProblem/Questions/Clause.lean),
`requirements` ·
[Construction and uniqueness](lean/ReasonProblem/Questions/Rows.lean), `table`,
`built` and `forced`.

## 3. One question quantifier

Section 2 gave a procedure for a supplied bound. We now use reasoning about
infinitely many possible writings to say what one formula means for **all**
bounds.

Consider the two formulas

$$
\begin{aligned}
 T(c) &\equiv \exists P\, (C(P,Sc)\land P[c,0]),\\
 U(c) &\equiv \forall P\, (C(P,Sc)\to P[c,0]).
\end{aligned}
$$

All quantifiers inside the displayed question quantifiers range over numbers.

**Theorem 2.** On the Collection numerals in any adequate range, $T(c)$ and
$U(c)$ agree for every $c$. Their meaning is independent of the adequate range.
At the code of a closed arithmetic sentence they agree with that sentence.

_Proof._ The arithmetic question $P_{Sc}$ of Theorem 1 has a representative in
any adequate range. Apply comprehension to its formula without any question
parameters. This supplies at least one candidate for either displayed test. By
uniqueness every candidate satisfying $C$ has the same answer at $[c,0]$. Both
tests therefore agree with $P_{Sc}[c,0]$. The proof has yet to use that $c$ is a
sentence code.

For a valid formula proceed by its form, allowing any assignment supplying its
free places. For an equation use the correctness of the expression program. For
each connective the parts have smaller codes. Apply the local requirement and
then the result for each part. For a number binder extend the assignment by the
new numeral and apply the result for the body. The initial assignment suffices
for a closed sentence. $\square$

[Agreement on formulas](lean/ReasonProblem/Questions/Check.lean), `agrees_on` ·
[Sentence theorem](lean/ReasonProblem/Questions/Truth.lean), `supply` and
`sentence` ·
[All inputs and ranges](lean/ReasonProblem/Questions/Boundary.lean), `hasTable`,
`uniform`, `universal_iff` and `coincide`.

### 3.1 Why can't the result itself be a question argument?

Suppose an arithmetic writing $W$ agreed with $T$ at every numeral. Then $W$
would agree with every arithmetic sentence at that sentence's code. The
[diagonal construction](truth_and_proof.md#5-could-arithmetic-describe-truth-instead)
gives a sentence $D$ equivalent to the denial of $W$ at the code of $D$. This
would make $D$ equivalent to its own denial, an impossibility even in direct
reasoning.

Each supplied $c$ gives a finite writing $P_{Sc}$. The obstruction is to one
**arithmetic formula** doing the job for the variable $c$. The construction of
the individual writings and the formula $T$ do not contradict the obstruction.

[Failure of comprehension in the first range](lean/ReasonProblem/Questions/Truth.lean),
`omitted`, `fails` and `boundary`.

## 4. What additional writing suffices?

Here we change the interpretation used in the proof. The only new item to write
is a symbol in a formula. Assigning a meaning to that symbol provides no new
test the Observer can perform.

Permit one fixed letter in an otherwise arithmetic writing. Applying it at $c$
means asking $T(c)$ with question arguments from the **first** range. We already
have this formula and have specified everything it refers to. It makes no
reference to the enlarged range. We can still store the result as a finite
string of the two marks. We interpret a malformed page as the always false
formula, so it adds no answers.

**Theorem 3.** The enlarged range is adequate. It strictly covers the first
range. An adequate range covers the enlarged one exactly when it has a
representative for $T$.

_Proof._ At each question argument splice in its formula, retaining the fixed
letter. Substitute numeral parameters and leave one number place open as before.
This proves closure. The fixed letter applied to that place gives a question
agreeing with $T$ in the new range, by Theorem 2. Section 3.1 shows strictness.

Any range covering these pages must in particular represent that page.
Conversely, given a representative of $T$, treat the fixed letter on any page as
a question parameter and supply the representative at that parameter. Induction
over the number binders and the other clauses shows that the meaning of the page
is unchanged. Arithmetic comprehension now gives a representative. $\square$

The enlarged range introduces a way of **writing** a question. It supplies no
operation deciding general arithmetic truth. The theorem compares meanings. It
does not choose a simultaneous translation into an arbitrary adequate range.

[Pages and substitution](lean/ReasonProblem/Questions/Extension.lean),
`describes`, `adequate` and `names` ·
[Minimality](lean/ReasonProblem/Questions/Least.lean), `minimum`, `strict` and
`exactly_larger`.

### 4.1 What can the calculus prove?

Write $E(F)$ for $\exists Q\ \forall x\ (Q(x)\leftrightarrow F(x))$. The new
letter is **absent** from each of the following sentences.

$$
       E(T),\qquad E(U),\qquad
       (\forall c\ (T(c)\leftrightarrow U(c)))\to E(T).
$$

**Theorem 4.** In each specified calculus, none of these three sentences has a
proof and none has a proof of its denial.

_Proof for the direct calculus._ Both ranges validate every rule, including
induction for the entire language. The first range refutes the three sentences
by Theorem 2 and Section 3.1. The second validates all three by Theorems 2
and 3. A proof would have to hold in the first range. A proof of the denial
would have to hold in the second. $\square$

The third sentence matters because it includes its own hypothesis. We proved the
equivalence in its premise by reasoning **about** the interpretations on
Collection numerals. The independence argument does not require a proof of that
premise inside the calculus.

[Independence](lean/ReasonProblem/Questions/Independent.lean), `independent`,
`independent_universal` and `independent_conditional` ·
[On actual proof inscriptions](lean/ReasonProblem/Questions/Participants.lean),
`separate`.

### 4.2 Two existential formulas

There is a common formulation using two existential question quantifiers, one in
each of two separate formulas. Write

$$
          N(c)\equiv \exists P\,(C(P,Sc)\land\neg P[c,0]).
$$

For every $c$, $N(c)$ is equivalent to $\neg T(c)$. For the forward direction
use agreement of any two correct tables. For the reverse, take the particular
table already constructed. Its answer at the stated entry would imply $T(c)$, so
the denial of that answer follows.

The same independence conclusion holds for

$$
              (\forall c\ (N(c)\leftrightarrow\neg T(c)))\to E(N).
$$

Indeed a representative of $N$ in the first range could itself be negated. The
result would hold on codes of true sentences and be refuted on codes of refuted
sentences. The [diagonal argument](lean/ReasonProblem/Proofs/Truth.lean),
`no_truth`, needs just those two implications. In the second range use the
denial of the fixed letter. This choice of order in the premise avoids removing
a double negation in the direct proof.

Both the existential and the negated existential here have arithmetic bodies.
For the conventional scheme called $\Delta^1_1$ comprehension see
[Montalbán, _On the $\Pi^1_1$ Separation Principle_, §1](https://math.berkeley.edu/~antonio/papers/piseparation.pdf#page=1).
We have tested one specific instance in the two calculi defined here.

[Both proofs](lean/ReasonProblem/Questions/Dual.lean), `opposite_holds`,
`misses`, `has_negative` and `independent_delta`.

## 5. Why does the classical result follow?

Use the
[negative reading of the classical calculus](quantifying_over_written_questions.md#42-can-we-use-classical-reasoning).
Each logical operation now has its specified interpretation. In particular the
existence of a question is read under two negations. We cannot simply extract
the named question from a classical theorem.

The construction of $P_n$ operates on the same formulas. In a local requirement,
interpret disjunction and number existence under two negations. Conjunction of
stable readings is stable. An equation can be decided by numeral comparison.
Thus the same local formula has the required reading. The proof of uniqueness
still works one row at a time.

For $T(c)$, the success of any witness implies the indicated entry of the
particular table. That entry is stable, so the double negation on existence
suffices to give it. In the other direction we have the particular table to
offer. The universal formulation works directly because a table is available. We
obtain Theorem 2 for the **negative reading** of every arithmetic sentence.
Likewise the construction of Section 4 gives a particular representative in the
enlarged range, with the fixed letter interpreted using the negative reading.

To refute comprehension in the first range we refute every possible
representative. This contradicts even double-negated existence. The
[negative diagonal calculation](lean/ReasonProblem/Proofs/Negative.lean),
`no_negative_truth`, proves the required obstruction. The verification in the
two ranges now excludes both kinds of proof just as in Section 4.1. For Section
4.2 the negative entry is itself stable. This completes the classical argument.

Theorem 3 compares **actual representatives**. Under the negative interpretation
the conditional in Section 4.1 expresses double-negated coverage. The
[precise comparison](lean/ReasonProblem/Questions/Least.lean) is
`conditional_iff`.

## 6. Which limitation have we found?

A single quantifier over writings lets us describe truth for the **earlier**
language. We have not obtained a description of truth for the language
containing that quantifier, a decision procedure for truth, or an interpretation
of every question as an individual.

The least range argument concerns closure under the given operations. For
comparison with the conventional minimum model on the natural numbers see
[Simpson, §I.3](https://assets.cambridge.org/97805218/84396/excerpt/9780521884396_excerpt.pdf#page=8).
Our ranges consist of writings and we compare their answers without forming a
quotient of them. The proof uses induction on expressions and on Collection
numerals in the surrounding logic. The two interpretations are exhibited, and
the obstruction is to derivability in the specified proof systems. It is no
claim of independence from every possible expression of the space axioms.
