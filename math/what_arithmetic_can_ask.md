# What Can Arithmetic Ask?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can a statement made entirely of equations and logic ask whether a calculation
ever gives an answer? We construct one formula of first-order arithmetic that
describes every execution of our numerical programs. Its only free places are
for three Collection numerals, the writing of the program, the input and the
proposed output.

We use it to give a particular question with a classical proof that a correct
zero or one exists for every input. There is no program giving that answer, even
if it may search without a time bound for a finite certificate. For any proposed
sound check of negative answers we construct a particular true negative answer
the check misses.

This also limits what we can mean by a predicate in a foundation for
mathematics. Even the requirement that every arithmetic formula with one free
numeral determine a predicate fails if every predicate must admit finite checks
of its positive instances. It also fails if we require such checks only of the
negative instances.

Writing a formula and checking a proposed execution are finite constructions.
The proof can ask about every candidate execution or every program, even when
the Observer cannot decide the resulting question. Section 6 examines the
consequences for our two arithmetic calculi and for the range of predicates.

## 1. What is missing from the earlier argument?

[What Does a Classical Proof Give Us?](what_classical_proofs_give.md) gave a
classical proof of a choice for **any** arithmetic condition $P$. Given $x$,
there is a $y$ satisfying

$$
             (P(x)\land y=1)\lor(\neg P(x)\land y=0).
$$

For many requests we can extract a program even from a classical proof. We want
to know whether a restriction on the request is really necessary.

We already know
[a question no program can decide](limits_of_increasing_sequences.md). But we
stated it using the execution of a program. In the arithmetic language there is
no symbol for a program or a run. Substituting an arbitrary predicate for $P$
would leave open whether the problem ever arises in arithmetic itself.

We therefore allow only variables, zero, step, addition, multiplication,
equality, absurdity, the propositional operations and the two number
quantifiers. Zero is B and a step pairs A with the current numeral. The two
distinct individuals are already present. As in
[Why Does Induction Work?](why_induction_works.md), the continued contribution
of B makes each pairing legal. A variable ranges over such finite descriptions.
An assertion about all of them provides no operation which visits them all.

## 2. Can two numerals record a whole calculation?

Consider a row with three entries, two, zero and one. Take $b=6$ and $x=1521$.
Divide $x$ in turn by $7,13,19$. The remainders are exactly the three entries.
The divisors are $1+(i+1)b$ for $i=0,1,2$.

We can ask the question about an entry without a division instruction. Write
$a\le c$ for the existence of an $r$ with $a+r=c$, and $a<c$ for $S(a)\le c$.
Write

$$
 u\equiv_m v \quad\text{when}\quad
       \exists a\,\exists c\;(am+u=cm+v).
$$

Say that position $i$ in the record $(b,x)$ reads $v$ when

$$
            v<b \quad\text{and}\quad x\equiv_{1+(i+1)b}v.
$$

These abbreviations use only the permitted language.

### 2.1 Why is the answer unique?

The displayed congruence is reflexive, symmetric and transitive. For
transitivity add the two equalities with the shared middle term and cancel it.
We may add and multiply congruences by distributivity. A whole multiple of the
modulus is congruent to zero.

If $u,v<m$ and $am+u=cm+v$, then $a<c$ would put the left side strictly below
$cm$, an impossibility. Similarly $c<a$ is impossible. Cancel the common
multiple. Thus $u=v$. Each of our moduli is larger than $b$, so two answers at
the same position agree. A badly chosen record might give no answer.

### 2.2 Can we write any finite row?

**Theorem 1.** Given entries $v_i$ for $i<n$, there are $b,x$ reading $v_i$ at
every such $i$.

_Proof._ Starting with one, at each position $i$ multiply the current scale by
$(v_i+1)(i+1)$. The final positive scale $b$ exceeds every entry and is a
multiple of each positive number through $n$.

Put $m_i=1+(i+1)b$. To add an entry at $i$ we will use a number $z$ congruent to
one at $m_i$ and zero at every earlier modulus. We give the calculation because
assuming simultaneous solutions to systems of congruences would bypass the main
point.

For $j<i$ write $j+d=i$ and $ds=b$. Then $m_j+db=m_i$. Hence

$$
             m_j^2\equiv_{m_i}(db)^2.
$$

Indeed, when a sum is congruent to zero, multiply by each summand in turn and
cancel the common product. Put $w=s(i+1)^2$. We have

$$
          dbw=((i+1)b)^2\equiv_{m_i}1.
$$

The same sum argument applies to $(i+1)b+1=m_i$. Thus $m_j^2w^2$ is congruent to
one at $m_i$ and zero at $m_j$. Multiply one such factor for each $j<i$,
starting from one, to obtain $z$.

Starting with $x=0$, replace the current record number by

$$
                   x+z\big((i+1)bx+v_i\big).
$$

At earlier positions the correction is zero modulo their respective moduli. At
$i$ the expression is congruent to $m_ix+v_i$, hence to $v_i$. Induction on the
supplied length finishes the construction. $\square$

The replacement here is a calculation of another numeral. No participant is
moved, and no previous arrangement of participants is consulted. The formal
statement allows the entries to be given by a function. The proof uses it only
at the indicated finite positions.

[Congruence and cancellation](lean/ReasonProblem/Coding/Congruence.lean) ·
[Construction](lean/ReasonProblem/Coding/Row.lean), `cover`, `At.unique`,
`correction`, `selector` and `row`.

## 3. From rows to programs

### 3.1 Repetition

Suppose a formula describes the graph of $f$. To say that $n$ applications of
$f$ to $u$ give $y$, ask for a record reading $u$ at zero and $y$ at $n$.
Require that for every $i<n$ there is a value $v$ at $i$ and the value $f(v)$ at
$i+1$. The latter uses the given graph formula. A real calculation supplies the
row by Theorem 1. Conversely, by uniqueness of reading, induction from position
zero forces every answer through $n$.

In particular we can describe the
[pair code](../computation/finite_evidence_and_computation.md#11-giving-a-program-as-input)
$K(x,y)$. Start at $2y+1$ and double $x$ times. This code distinguishes the two
positions. The earlier proofs give a unique decomposition for every nonzero
code. We assign both projections of zero the value zero. We can now describe
repetition whose next step also depends on its index, by carrying the index with
the current value in a pair.

### 3.2 Finite membership and insertion

Discarding one place from a binary membership description amounts to asking for
$q$ with $2q=x$ or $2q+1=x$. Discard $i$ places by the preceding repetition and
test the remaining numeral for oddness. This is the membership question of
[Which Finite Selections Can We Make?](finite_membership.md).

Insertion of $u$ into a selection $a$ gives the unique $b$ satisfying

$$
          \forall i\;(i\in b\;\longleftrightarrow\;i=u\lor i\in a).
$$

Here membership abbreviates the arithmetic question just described. The
existence of the result and its uniqueness follow from the earlier finite
construction and equality by membership answers. This argument uses no operation
of collecting all solutions to a general formula.

### 3.3 Rules for recording conclusions

Use the
[finite tables](../computation/finite_evidence_and_computation.md#31-finite-rules-on-numerals)
which begin empty. A rule may record an entry, require that an entry is already
present before using another rule, or apply two rules. The requirements read the
table at the start of the step. The results accumulate by insertion.

At step $n$ read the first projection of $n$ to supply the fields for the rules.
Any desired row code $r$ will be supplied again after any stage $k$, since
$K(r,k)>k$. Thus a conclusion of a rule whose finitely many premises have all
appeared will also appear. Conversely, every entry at a finite stage follows by
the rules. This is the
[earlier closure theorem](../computation/lean/ReasonProblem/Derivation/Closure.lean).

If the fields have arithmetic descriptions, Section 3.2 describes a rule
application. Section 3.1 describes the resulting table at each stage. One
existential number quantifier now says that an entry occurs at **some** stage.

[Formula construction](lean/ReasonProblem/Coding/Formula.lean) ·
[Iteration](lean/ReasonProblem/Coding/Iteration.lean) ·
[Lookups](lean/ReasonProblem/Coding/Lookups.lean) ·
[Tables](lean/ReasonProblem/Coding/Table.lean).

## 4. One formula for execution

Record a triple $(p,x,y)$ meaning that program writing $p$ on data $x$ gives
data $y$. A triple abbreviates $K(p,K(x,y))$. Here are three of the rules.

- For the instruction that returns its input, record the input as the output.
- For composition, require that the first program on the input gives an
  intermediate result and the second on that result gives the output. Record the
  composition on the original input with that output.
- For a retained rule, require that the first calculation gives a body together
  with its saved entries, that a second calculation gives the argument and that
  the body on the saved entries and argument gives the output. Record that
  output for the application.

There are sixteen cases, one for each constructor of
[finite execution](lean/ReasonProblem/Logic/Execution.lean). At a repetition the
smaller repetition carries the writing for the previous counter value. That
writing is itself formed by repetition. Seven number fields suffice for the
largest rule. They are read by projections of pairs, and every assignment of the
seven fields has a code.

Let $E(p,x,y)$ be the formula from Section 3.3 for occurrence of this triple.

**Theorem 2.** For every written program $c$ with numeral input and output, and
every $x,y$,

$$
        E(\operatorname{write}(c),x,y)
        \quad\longleftrightarrow\quad c(x)=y.
$$

_Proof._ Each of the sixteen rules preserves the interpreter guarantee from
[Finite Evidence and Computation, §2.2](../computation/finite_evidence_and_computation.md#22-safety-and-eventual-success).
At every depth the result is pending or the indicated output, and from some
depth on it is the indicated output. Induct on finite table steps. Two reported
outputs must therefore agree, as we may take a depth sufficient for both.

Conversely, induct on an actual run. For each immediate instruction its entry is
a conclusion of a rule. For an instruction with subruns, use their entries and
the closure theorem. In the repetition step, the writing of the constant program
agrees with that obtained by counting the steps. Every typed program on a
numeral has such a finite run and all its runs give its calculated result. This
gives existence and uniqueness at the required output. $\square$

For arbitrary numbers $p$ the same rules still specify a question, with at most
one output. We claim totality only for the indicated programs.

### 4.1 What is actually in the formula?

The [construction](lean/ReasonProblem/Coding/Execution.lean) produces a formula
of the earlier language with **no predicate parameters**. A proof accompanies it
for every assignment of its three numeral roles. The Lean verification counts
237,970 nodes in the expanded formula, including its arithmetic expressions.
References to intermediate results use bound variables. This is a measurement of
this particular writing.

Specializing $p$ gives an arithmetic description for any direct numerical
program. One can describe the program writing by its instructions and pair
codes, without first expanding its numerical value as a string of steps. In
particular, every relation given by the earlier finite certificate checks has an
arithmetic description. Describe the checking program on the supplied input and
a candidate, and quantify over the candidate. This last consequence now applies
even to an arbitrary positive rule table whose fields have programs, because we
have its table-building program.

[Soundness](lean/ReasonProblem/Coding/Valid.lean), `sound` and `unique` ·
[Coverage](lean/ReasonProblem/Coding/Derive.lean), `complete` and `present` ·
[Theorem 2](lean/ReasonProblem/Coding/Universal.lean), `Execution.exact`,
`Names.label` and `Names.compiled` ·
[Certificates](lean/ReasonProblem/Coding/Certificates.lean), `described`,
`query_iff` and `derivable`.

## 5. Which question defeats a proposed check?

Take the following single formula with one free numeral,

$$
                 H(i) \quad\equiv\quad \exists k\; E(i,K(i,k),0).
$$

In words, when the writing $i$ is used as a program, can some additional input
$k$ make it return zero on the pair of its own writing and $k$?

The expanded formula has 238,245 nodes. A positive answer has a finite check.
Supply $k$ and a table length together in a pair and test membership of the
proposed line at that length. Conversely every true instance has such a pair.
This already holds for numbers which fail to write a typed program.

### 5.1 Producing a missed case

Let $s(i,k)$ be **any** written, terminating check in the sense of the
[certificate language](../computation/finite_evidence_and_computation.md#4-how-much-does-a-finite-certificate-give-us).
Let $A_s(i)$ mean that some candidate passes it. Suppose we want to certify
negative answers and insist on soundness,

$$
                         A_s(i)\to\neg H(i).
$$

**Theorem 3.** From $s$ we can specify an $i$ for which $\neg H(i)$ holds and no
candidate passes $s$.

_Proof._ Write the program which reads the two projections of its input, uses
$s$ on them, and returns zero if the check passes and one otherwise. Take $i$ to
be the writing of this program. Theorem 2 gives

$$
                         H(i)\longleftrightarrow A_s(i).
$$

If $H(i)$ held, the check would accept a candidate and soundness would refute
$H(i)$. Thus $\neg H(i)$. The same equivalence excludes every accepted
candidate. $\square$

This is a construction of the missed case from the proposed check. We have used
no general rule deciding whether a check will ever pass.

### 5.2 What if we allow as much search as we need?

There is no bound here on how many candidates a construction may try. The
restriction is that it must give its answer after finitely many trials on each
input. We can reason about the entire range of trials in the proof.

Suppose every input has some accepted certificate for a yes or no reply, and
that every accepted reply is correct. Accept a candidate for the negative check
precisely when this certificate is accepted and its reply is no. This is a sound
negative check. At the input given by Theorem 3 there must be an accepted reply
and it must be no. That contradicts the theorem. Even total procedures allowed
to seek an arbitrarily late certificate fail here. In particular a direct
program fails, since its answer could be checked with a dummy certificate.

Nor can a single program filter every supplied finite selection by $H$.
Filtering the singleton containing $i$ and testing whether $i$ remains would
decide the question.

[The formula and its check](lean/ReasonProblem/Coding/Diagonal.lean),
`meaning_iff` and `found` ·
[Theorem 3](lean/ReasonProblem/Coding/Diagonal.lean), `index`, `diagonal`,
`omission` and `missing` · [Filtering](lean/ReasonProblem/Coding/Limits.lean),
`no_filter`.

## 6. What follows for a foundation?

### 6.1 Classical and direct proof differ

The impossibility just proved concerns a procedure. For a proof system it
matters whether an existence proof in that system would supply such a procedure.

Put $H$ in place of $P$ in Section 1 and universally quantify $x$. The classical
arithmetic PA of the preceding paper has a proof of this particular statement.
Its negative translation has a direct proof. The **original** statement has no
direct proof. Such a proof would give a direct program by
[extraction](arithmetic_proofs.md), contradicting Section 5. The same applies to
a direct proof of $\forall x\,(H(x)\lor\neg H(x))$.

We have therefore separated the two proof systems using an actual sentence of
their common language. The positive recovery theorem of the preceding paper
cannot cover arbitrary arithmetic conditions.

### 6.2 The range of predicates matters

Take any proposed way of giving predicates of numerals. The minimum requirement
we test here is that for every formula $P(i)$ of the arithmetic language there
be a predicate in the range which holds at exactly the $i$ satisfying $P$. This
is already a part of arithmetic comprehension. It involves no predicate
parameters.

**Theorem 4.** Each of the following conditions on the proposed range separately
prevents it from meeting this requirement.

- For each predicate, some written finite check accepts a candidate exactly at
  the inputs where that predicate fails.
- For each predicate, some written finite check accepts a candidate exactly at
  the inputs where that predicate holds.

_Proof._ In the first case apply the requirement to $H$. In the second apply it
to $\neg H$. Either would give a sound negative check for $H$ missing no true
negative instance. Theorem 3 excludes both. $\square$

The checks may differ from predicate to predicate. We have assumed no way to
find them uniformly. Thus changing the representation within either class cannot
solve the problem. We have **not** ruled out a larger domain of predicates in
which the stated checks need not exist.

[Classical proof and separation](lean/ReasonProblem/Coding/Limits.lean),
`classically`, `translated`, `no_solution`, `no_direct` and
`no_universal_decision` · [Theorem 4](lean/ReasonProblem/Coding/Limits.lean),
`no_comprehension` and `no_positive_domain`.

### 6.3 Can a proof itself serve as the check?

To apply Theorem 3 to a proposed proof system we must supply the check and prove
that it accepts the right claims. There is a further issue for PA. We have
translated PA proofs, but have we justified their use on individual instances of
this question?

Here is the precise guarantee we need. For each formula $T$ made by the
description procedure, let $P$ be what it was built to express. At every
assignment the formula has meaning $P$, and the negative translation $T^\bot$ of
the
[preceding paper](what_classical_proofs_give.md#3-what-if-we-already-know-what-answer-we-need)
has meaning $\neg\neg P$.

_Proof._ The first assertion is the verification of each description. For the
second, the assertion for equations is immediate. Two double negations can be
combined for conjunction by using them in succession against a refutation of the
pair. For disjunction and existence a refutation must reject each alternative or
each witness, so the added double negations inside the offer make no difference.

For implication use the equivalence

$$
        (\neg\neg P\to\neg\neg Q)
        \quad\longleftrightarrow\quad\neg\neg(P\to Q).
$$

For example, a refutation of $P\to Q$ implies both $\neg\neg P$ and $\neg Q$. In
the reverse direction, given $\neg\neg P$ and $\neg Q$ we can refute any
proposed $P\to Q$.

Universal quantification requires care. In the check of a row there are only $n$
obligations. Induct on $n$, combining the previous obligations with one more.
For insertion the condition at each position is decidable by equality and
membership. A double negation at that position therefore gives the condition
itself. These are the only two uses of this passage to a universal statement.
$\square$

Consequently a PA proof of $H(i)$ gives $\neg\neg H(i)$, and a PA proof of its
denial gives $\neg H(i)$. In
[Truth and Proof on Collection Numerals](truth_and_proof.md) we construct a
finite candidate check for PA proofs of these denials in the numerical program
language. Applying Theorem 3 to that check gives a specific instance whose
denial is true and for which neither answer has a PA proof.

[Double negation](lean/ReasonProblem/Coding/Double.lean), `bounded` and `fixed`
· [Formula invariant](lean/ReasonProblem/Coding/Formula.lean),
`States.negativeAt` ·
[Individual sentences](lean/ReasonProblem/Coding/Truth.lean), `affirmed`,
`denied` and `gap`.

## 7. Scope and earlier work

We have used the previously justified operations on numeral descriptions, finite
programs, logical deductions and induction on finished syntax. Each application
of an arithmetic abbreviation expands to an actual formula. There is no extra
decision on infinite writing, and the formal results apply on the current
numerals without a history of creations. The
[Lean guide](lean/README.md#what-can-arithmetic-ask) locates the proofs and
separates them from the external check which counts syntax nodes.

The finite row argument is a version of
[Gödel's coding by remainders](https://assets.cambridge.org/97811089/86991/excerpt/9781108986991_excerpt.pdf#page=10).
For the classical background to a universal computation relation, finite
certificates and diagonal arguments, see
[Recursive Functions](https://plato.stanford.edu/entries/recursive-functions/).
The standard obstruction to interpreting arithmetic comprehension with
computable predicates is discussed in
[Reverse Mathematics](https://plato.stanford.edu/entries/reverse-mathematics/).
The work here derives the coding, the checks and the obstruction for the
particular programs and arithmetic language obtained on Collections. No
identification with an external class of functions is needed for Theorems 1–4.
