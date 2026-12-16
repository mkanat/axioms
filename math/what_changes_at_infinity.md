# What Changes at Infinity?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

For every finite list of questions about natural numbers we can name the set of
positions whose answers are yes. Can we name an entire infinite sequence of
answers? A single finite set, a rule and an arbitrary family of compatible
finite records give three different answers to this question.

We prove an exact correspondence between coherent families of finite records and
predicates on numerals. With the full range of families in the proof, every
formula of a two-sorted language of arithmetic has its ordinary truth value. We
also construct a proper countable range of families that preserves those same
truths. This shows what the language can establish about its own range of
quantification.

Signed differences and rational ratios require only finitely many numerals. For
real numbers we construct least upper bounds by combining rational answers and
locate where the proof uses a family of answers. We then return to actual
Similarity questions. On just three individuals any countable catalogue of
conclusions admits a countable selection of completions preserving all its
possible answers. Preserving every conclusion with finite positive evidence
requires all completions.

## 1. At what point did we decide to keep going?

Take two distinct current individuals A and B. Start with B and answer yes. Form
$(A,B)$ and answer no. Form $(A,(A,B))$ and answer yes. At each further pairing
with A, switch the answer. This is a rule we choose for labeling the numerals.
No Similarity question is asked.

After four answers we have the following record.

| Numeral | 0   | 1  | 2   | 3  |
| ------- | --- | -- | --- | -- |
| Answer  | Yes | No | Yes | No |

The set of yes positions is $\{0,2\}$. Its name in
[Mathematics from Collections](mathematics_from_creation.md) is $2^0+2^2=5$. The
number of questions answered, the largest position asked about and the code of
the answers are all different. To form the numeral for 5, pair with A five times
starting at B. All the expressions use those same individuals.

What is the next answer?

If we remember the rule, it is yes. If all we kept is the table, both
continuations are possible. A rule that agrees on every entry of this table and
answers no forever after fits the record just as well.

No single finite set records every yes of the alternating rule. Yet the rule
itself is easy to specify. Does every possible sequence have such a rule? And if
we reason about all possible sequences, could we tell if some were missing?

## 2. Which infinite answers can one set give?

A **pattern** assigns an answer to each possible numeral. First describe it by
the predicate $P(i)$ for its yes positions.

If a single finite set with code $a$ supplies all the answers by membership,
then every answer from $a$ onward is no. Indeed, a member always has a smaller
code than its containing set. Conversely, if the answers are all no from some
$n$ onward, keep the yes positions below $n$. We have proved

$$
(\exists a\,\forall i,\ (i\in M(a)\iff P(i)))
\quad\Longleftrightarrow\quad
(\exists n\,\forall i\geq n,\ \neg P(i)).
$$

Here $M(a)$ is the finite selection named by $a$. The restriction is on using
membership directly as the answer. A program encoded by a natural number can
answer yes infinitely often on different inputs.

### 2.1 A family of finite records

For each bound $n$ write down all the answers below $n$. A record consists of
the bound together with the code

$$
a_n=B(\{i<n\mid P(i)\}),\qquad B(S)=\sum_{i\in S}2^i.
$$

In the other direction, start with a family of codes. We impose just two
requirements.

1. Every member of $M(a_n)$ is smaller than $n$.
2. If $i<n$ and $i<m$, the records at $n$ and $m$ agree on $i$.

**Theorem 1.** These coherent families correspond one-to-one with predicates on
natural numbers.

_Proof._ Recover $P(i)$ by asking whether $i$ belongs to $M(a_{i+1})$. Agreement
gives the same answer at every larger bound. The first condition excludes every
extra member. Packing the recovered answers therefore gives the original code at
every bound. Starting from a predicate and recovering it plainly gives the
original answers. $\square$

For the alternating rule, the successive codes starting at bound 0 are
$0,1,1,5,5,21,21,\ldots$. Agreement means that old answers survive. Any finite
selection of these codes can be formed using the same A and B
([`present`](lean/ReasonProblem/Current.lean)).

The quantifiers matter. For **each** finite bound there is a finite description.
In the theorem the entire assignment of a code to each bound is a function in
the proof. No single action of the Observer supplies it. See
[Patterns](lean/ReasonProblem/Patterns.lean), `single_code`, `read_pattern` and
`all_patterns`.

### 2.2 How much can finite observations establish?

Consider only patterns which eventually give the same answer forever. They
include all finite sets and their complements. Any Boolean combination of two
such patterns settles down once both inputs have settled down. They can agree
with any prescribed finite record, simply by answering no after its end. They
omit the alternating rule, which changes at every step.

Thus even the ability to fit all finite data and take Boolean combinations
leaves the range of patterns undetermined. This particular restriction is easy
to detect in arithmetic. We will find a much harder one in Section 4.

### 2.3 Can all patterns have finite names?

Suppose a book numbered by natural numbers lists patterns $P_0,P_1,\ldots$.
Define an answer to question $i$ by reversing the answer of $P_i$ to that same
question. By Theorem 1 these answers form a coherent family. It differs from
every entry, including any duplicates. The argument applies to any countable
system of names, even one whose interpretation need not be computable.

This is the diagonal argument checked in `diagonal` and `no_list`. It concerns
the full range of patterns. It uses the freedom to form the diagonal predicate
in the proof.

## 3. What mathematics does the full range give us?

We can state the result for a language, so that a new formula does not need a
new representation proof. Use two kinds of variable, one for numbers and one for
sets of numbers. Terms have zero, successor, addition and multiplication. Atomic
formulas assert equality of numbers or membership of a number in a set.
Negation, conjunction and universal quantification over either kind of variable
generate the formulas. All expressions are finite. Existence can be written by
negating a universal negation.

| Expression                  | Ordinary interpretation | Interpretation using Collections         |
| --------------------------- | ----------------------- | ---------------------------------------- |
| Number                      | Natural number          | Numeral on A and B                       |
| Zero and successor          | 0 and adding 1          | B and pairing with A                     |
| Addition and multiplication | Usual operations        | Iterated successor and iterated addition |
| Set variable                | Subset of the naturals  | Coherent family of finite records        |
| Membership of $i$           | The subset contains $i$ | Read position $i$ at bound $i+1$         |

**Theorem 2.** Using all coherent families, every formula has the same truth
value in the two columns under corresponding assignments, including formulas
with alternating number and set quantifiers.

_Proof._ The numeral bijection preserves the values of terms by induction on
their construction. It is a bijection, so equality is reflected as well as
preserved. Membership agrees by Theorem 1. Negation and conjunction preserve the
correspondence of truth values. For a universal quantifier the possible
assignments on the two sides correspond surjectively in both directions. Apply
the induction hypothesis to each assignment. $\square$

[Transfer](lean/ReasonProblem/Transfer.lean) defines the syntax, binding and
semantics. The theorem `transfer` covers arbitrary formulas and environments.
The proof `comprehension` gives a unique pattern for each predicate on numerals,
even a predicate referring to other patterns.

This last step uses exactly the range of predicates available to the proof. If
we quantify over all functions assigning coherent codes, Theorem 1 shows that we
have allowed the entire power set of the natural numbers in another form. We
have an interpretation of full second-order arithmetic relative to this
permission. Forming a Collection gives no such permission.

The distinction between a number domain and a chosen domain of subsets is
standard in
[second-order arithmetic](https://plato.stanford.edu/entries/reverse-mathematics/).
Our translation makes the role of each domain explicit.

## 4. Could a missing set ever escape every question?

Taking only eventually constant patterns was too restrictive. For instance, the
statement asserting a set whose members are precisely the doubles of natural
numbers is true with the full range. It fails if all answers must eventually
settle down.

Could a proper restriction escape detection by **every** sentence in the
language of Section 3?

**Theorem 3.** There is a countable family of predicates containing all finite
sets and omitting some predicates such that restricting the set quantifiers to
that family preserves truth for every formula with finite lists of parameters
from the family. The numbers and the operations on them stay the same.

### 4.1 How to make the restriction

The difficulty is a universal statement about sets. When it is true, dropping
sets gives it fewer tests to pass. When it is false, we must retain at least one
counterexample. We also have to do this for statements involving the
counterexamples we just retained.

Use finite descriptions built by the following rules.

1. Start with the empty list or a name for a finite set.
2. Put a described set at the front of a described list.
3. Give a formula, a finite list of number parameters and a described list of
   set parameters. Request a set making the formula false when supplied as the
   next set parameter. If there is such a set in the full interpretation, select
   one. Otherwise return the empty set.

For precision, each description gives a list. A request returns a one-element
list. Read a description as a single set by taking its first entry, using the
empty set if the list is empty. Fill unused parameter positions with zero or the
empty set. This makes the interpretation total. Select consistently for the same
formula and parameters.

Descriptions are finite trees over a countable vocabulary. Interpreting one can
involve deciding a statement about the **full** universe and making a choice
from it. This step uses classical reasoning. There is no assertion that a
program can carry it out.

### 4.2 Why it works

_Proof of Theorem 3._ Use the sets denoted by descriptions as the new range. It
is countable and contains every finite set. By the diagonal argument some
predicate is missing.

Induct on a formula with the given parameters. Number operations do not change.
Membership gives the same answer by the interpretation of the parameters. The
cases for negation, conjunction and quantification over numbers follow directly
from the induction hypothesis.

If a universal statement about sets holds with the full range, every described
set passes its matrix. Apply the induction hypothesis to that matrix.
Conversely, if the full statement fails, bundle the present parameters into a
request for a counterexample to the matrix. The description returned by that
very rule witnesses failure in the smaller range, again by the induction
hypothesis. $\square$

Lean uses descriptions directly as the values of set variables in the restricted
interpretation. Several descriptions can give the same set. The language can
observe a set only through membership. Theorems
[`every_finite`, `proper` and `elementary`](lean/ReasonProblem/SmallModel.lean)
give the three assertions. The parameters in `elementary` are lists, so the
result includes all closed sentences.

This is a concrete application of the
[Tarski–Vaught witness criterion](https://academicweb.nd.edu/~apillay/pdf/lecturenotes_modeltheory.pdf#page=5)
and the
[downward Löwenheim–Skolem phenomenon](https://plato.stanford.edu/entries/paradox-skolem/).
The syntax treats number and set variables as two sorts. Restricting the set
sort changes the semantics. The theorem does not turn the full power set into a
countable set.

### 4.3 Why the diagonal argument still works

From outside the smaller interpretation, list its descriptions and reverse the
$i$th answer of the $i$th description. This gives an omitted predicate. To
repeat that argument inside the language we would need access to the relation
giving the answers of that external enumeration. Individual names for the
entries do not supply such a relation.

Theorems 2 and 3 answer different questions. Agreement about all sentences does
not determine which objects are available to serve as values of the variables.
Requiring all coherent families fixes the intended range by definition. The
truth of the sentences alone cannot enforce it.

## 5. At what point do numbers need an infinite description?

### 5.1 Differences

No numeral is negative. We can still ask what remains after cancelling a debit
against a credit. Write a credit and a debit as an ordered record $(a,b)$. These
are roles in a description. They may agree, so this notation does not mean
forming a Collection. To compare two balances, move each debit to the other
side. We obtain the rule

$$
(a,b)\sim(c,d)\quad\Longleftrightarrow\quad a+d=c+b.
$$

The two sides have the same net integer exactly under this condition. Every
integer occurs. Use its positive and negative parts as the two numerals.
Swapping them changes the sign. Addition and multiplication on descriptions are
given by

$$
(a,b)+(c,d)=(a+c,b+d),\qquad
(a,b)(c,d)=(ac+bd,ad+bc).
$$

Their net values are the sum and product of the net values of the inputs. The
criterion for an
[operation on objects](mathematics_from_creation.md#22-when-is-a-rule-an-operation)
therefore applies. For example $(5,3)$ and $(4,2)$ have equal net values. No
operation on the resulting integer can depend on which credit was used.

### 5.2 Ratios

Use a balance with net value $a$ and a strictly positive numeral $b$. Two
descriptions $(a,b)$ and $(c,d)$ give the same rational answer exactly when
$ad=cb$. Strict order is given by $ad<cb$. Positivity makes both tests valid.
Addition and multiplication give

$$
(ad+cb,bd),\qquad (ac,bd).
$$

If $a$ is nonzero, the reciprocal can be written $(ab,a^2)$, which keeps a
positive denominator even for a negative numerator. Every rational occurs by
taking its integer numerator and positive denominator.

[Ratios](lean/ReasonProblem/Ratios.lean) checks the comparison maps, their
coverage, the equality and order tests and the operation formulas. All these
descriptions have finitely many numerals. We have used ordinary integers and
rationals in the proof to check the interpretation.

### 5.3 A real number as answers to rational questions

For every rational $q$, ask whether $q$ is strictly below the number. Write $L$
for the rationals receiving yes. Require that

- at least one answer is yes and at least one is no,
- a yes implies yes for every smaller rational,
- above any yes there is another yes.

The third condition decides how we treat a rational endpoint. For the number
two, the answer at two is no.

Such an $L$ is a
[Dedekind cut](https://sgslogic.net/t20/courses/math140/dedekind-book.pdf#page=12)
in the convention used here. Order cuts by inclusion. Rational questions
distinguish any two different cuts. Handle the same rational written in
different ways by the equivalence in Section 5.2.

### 5.4 Why there is a least upper bound

**Theorem 4.** Every nonempty family of cuts bounded above by a cut has a least
upper bound.

_Proof._ Answer yes to $q$ if **some** cut in the family answers yes. At least
one yes survives. An answer omitted by the upper bound is still omitted. Every
yes has a witness cut. That same cut supplies the lower answers and a larger
yes. Thus the combined answers form a cut. It contains every cut in the family,
and any upper bound must contain every yes we used. $\square$

This construction uses only predicates on rationals and the given family. The
word “some” in the proof may range over an arbitrary family. A request to the
Observer to finish searching that family would require a different
justification.

To compare with the ordinary real line, send $r$ to the rationals strictly below
$r$. Density of the rationals shows that this map reflects and preserves order.
Conversely take the usual real supremum of the rationals in a cut. Such a
supremum exists since a missing rational bounds the cut. Every yes is strictly
below it by the larger-yes condition. Every rational strictly below it has a
larger rational in the cut and so receives yes. This proves a bijection. The
comparison uses the existing real line after the proof of Theorem 4.

[Cuts](lean/ReasonProblem/Cuts.lean) checks `lub`, `recognizes_order` and
`real_line`. Number the rational questions in any bijective way. Theorem 1 now
gives a coherent family for each cut (`cut_index` and `read_cut`). The theorem
`unnameable` uses uncountability of the ordinary reals to show that no countable
system of descriptions names all cuts. A particular cut can still have a very
short description, as the example of two shows.

## 6. How much can finite evidence settle?

Return to one fixed finite stock. A **completion** specifies lawful answers to
all permissible Similarity questions on its individuals and their finite
Collections. Two completions can agree on everything asked so far. Neither
supplies another individual for a construction. We use them in the proof to ask
what the answers already obtained entail.

### 6.1 Does a terminating search have a finite bound?

Suppose A, B and X are present and A strictly favors X over B. Form $(B,A)$.
Does A already favor X over this Collection? If it does not, pair the Collection
with B and ask again. Starting with $T_0=A$, the successive participants are
$T_{k+1}=(B,T_k)$. We ask only at positive indices. Each pairing is legal by the
numeral construction with the roles interchanged. A, X and B witness
Participation.

**Theorem 5.** In each lawful completion satisfying the premise, the search
eventually succeeds. For any finite list of positive indices, some lawful
completion satisfying the premise gives the opposite strict preference at every
listed index.

_Proof._ The first assertion is Stability in the space paper. For the second,
let $N$ bound the list. Use the converse representation theorem to certify
lawful answers on these same three individuals. In the drawing for the proof put
A at 0, B at 1 and X at $-(1-2^{-(N+1)})$. Then $T_k$ is represented by
$1-2^{-k}$. Up through $N$ it is strictly closer to A than X is. Yet X is
strictly closer to A than B is. $\square$

See [StabilitySearch](lean/ReasonProblem/StabilitySearch.lean), `formed`,
`permitted`, `terminates`, `late` and `no_finite_list`. The bound concerns
finding a witness by these trials. Knowing that some witness exists already
follows from the premise. No coordinate is an argument to any trial.

This gives a precise failure of a tempting inference. Require the premise and
require A to favor $T_k$ over X for every positive $k$. Each finite part admits
a completion. The whole specification admits none. A branch of answers extending
to every finite length need not describe a lawful completion. This matters for
the distinction in _Proof From Reason Alone_, §11.2, between preserving an
assertion at every finite step and proving termination.

### 6.2 Which implication does finite evidence give us?

Say a statement $P$ has **finite evidence** at a completion $s$ if some finite
list of answers there forces $P$ in every agreeing completion. Write $E(P)$ for
the assertion that such evidence exists. Call $P$ **observable** if it has
finite evidence wherever it is true. This is a semantic condition. As in _Proof
From Reason Alone_, §§2.2–2.3 and 12.2, it matters whether we can also supply a
certificate or a program for finding one.

$E(P)$ implies $P$ since $s$ agrees with itself. It is observable since the same
list works at each agreeing completion. And if an observable $R$ implies $P$,
evidence for $R$ also establishes $P$. Thus $E(P)$ is the weakest observable
statement sufficient for $P$.

An answer to one permissible question is observable. For a conjunction combine
the two lists. For a disjunction use the list for a true alternative. The same
reasoning gives existence over any family of observable statements by using the
list for one witness. For a universal assertion we must ask whether **one** list
forces every instance.

Write $R\vdash T$ for truth of $T$ wherever $R$ holds. Among observable
statements there is exactly one meaning of implication satisfying the deduction
rule

$$
R\vdash (P\Rightarrow Q)
\quad\Longleftrightarrow\quad
R\land P\vdash Q
$$

for every observable $R$. Take $E(P\to Q)$, using ordinary implication inside
$E$. The property just proved gives the equivalence. Two proposed solutions
imply one another by taking each in turn for $R$.

These are familiar operations on open propositions. See
[Vickers on observation](https://pages.jh.edu/rrynasi1/FoundationsOFMath/Literature/Topology/Vickers1989TopologyViaLogic.pdf#page=22)
and
[Swan on intuitionistic logic](https://awswan.github.io/files/intuitionisticlogicnotes.pdf#page=26).
[Evidence](lean/ReasonProblem/Evidence.lean) proves `greatest`, `meet`, `join`,
`exists_open`, `unique_implication` and `every`. The conclusion depends on
requiring finite evidence. The proof itself uses ordinary logic.

### 6.3 Can we check just countably many completions?

Choose in advance a countable catalogue of statements about completions. They
need not be observable.

**Theorem 6.** There is a countable selection of completions preserving every
possible finite answer record and, after each such record, every possible truth
value of each statement in the catalogue. But a selection preserves universal
truth for **all** observable statements exactly when it includes every
completion. Already on three individuals this requires uncountably many
completions.

_Proof._ Each participant has contributions given by integers with a common
power of two as denominator. On a finite stock there are at most countably many
such descriptions. Hence there are at most countably many permissible questions
and finite answer records. For each realized record choose one completion. For
each record, catalogue entry and truth value realized together, choose one
completion realizing them together. This proves the first assertion and
preserves counterexamples as well as witnesses.

Suppose a completion $t$ is omitted. Consider the statement that the completion
differs from $t$. Wherever true it has a witness consisting of one question,
since answers to all permissible questions determine the system. It holds
throughout the selection and fails at $t$. The converse is immediate.

Finally use the drawings from Section 6.1 with X at $-r$ for any real $0<r<1$.
The ratio of the distances AX and AB is $r$. The space paper proves that
representations of the same system agree on this ratio. Different values
therefore give different lawful systems. $\square$

The quantifier order is essential. The selection can depend on the catalogue.
Selecting witnesses uses choice in the proof. This gives no procedure for
listing the completions. The statement about an omitted $t$ uses $t$ as a
parameter in the proof. We have given the Observer no way to store it or to
decide agreement with it.

### 6.4 Can every observable statement be settled either way?

A finite refutation of $P$ is $E(\neg P)$. For an observable $P$, we have either
$P$ or a finite refutation everywhere precisely when its complement is
observable. A single question has this property. Here is a case where it fails.

Take a countable selection covering every finite record on three individuals and
an omitted $t$. Use $P(s)$ meaning $s\ne t$ as above. At $t$ the statement is
false. Every finite list there agrees with some selected completion, where the
statement is true. So no list refutes it at $t$. In fact no completion has a
finite refutation, and the empty list establishes that fact everywhere. This
separates double refutation from truth under the finite evidence rule. It makes
no claim against classical logic in the surrounding proof.

See [Completions](lean/ReasonProblem/Completions.lean), `sample`, `separate`,
`necessity`, `too_many` and `failure`. The converse for possibility is useful
too (`possibility`). Covering every finite record is exactly what it takes to
retain a witness to every possible observable statement. In one direction retain
a record witnessing the statement. In the other direction use agreement with a
specified finite record as the observable statement.

## 7. What does this establish about foundations?

Here is the dependence of the results on the kind of reasoning allowed.

| Available data or reasoning                               | Result                                                                      |
| --------------------------------------------------------- | --------------------------------------------------------------------------- |
| Two individuals, Collection and induction on expressions  | Numerals with zero, successor, addition and multiplication                  |
| A single numeral interpreted by membership                | Exactly the patterns eventually answering no                                |
| Finitely many numerals interpreted as balances and ratios | All integers and rationals                                                  |
| Every coherent family in the proof                        | All predicates on numerals and the truth translation of Section 3           |
| Arbitrary bounded nonempty families of cuts in the proof  | Least upper bounds by combining answers                                     |
| The truths of the two-sorted language alone               | Compatible even with the proper countable range in Section 4                |
| Finite evidence on a fixed stock                          | A unique observable implication satisfying the deduction rule               |
| A fixed countable catalogue of statements                 | A countable selection preserving possible answers after every finite record |

One might hope to remove the distinction between predicates and members by
making every predicate on a universe into a member of that same universe. For
any proposed membership relation, take the predicate “does not belong to
itself.” A member representing that predicate would belong to itself exactly
when it did not. The argument in [`russell`](lean/ReasonProblem/Patterns.lean)
applies regardless of how we choose membership.

We have kept the space paper's restriction on construction throughout. No
completed infinite stock of Entities occurs. The proof of Theorem 2 requires a
specified interpretation of the set quantifier. Theorem 3 shows that even
knowing all the true sentences of this language would not specify that
interpretation. Neither result rules out another interpretation of infinity, or
establishes an independence theorem for an axiomatization of the Observer.

### 7.1 Open questions

- Which observable claims have certificates in the calculus of _Proof From
  Reason Alone_? Can we exhibit the failure in Section 6.4 for a statement given
  by a finite effective rule without a completion as a parameter?

- Which predicates and cuts admit a program in the sense of
  [Computation on a Line](../computation/)? Can we characterize a useful class
  closed under specified operations on real numbers and determine the cost of a
  requested accuracy?
- How far can we weaken comprehension and the underlying induction used in these
  proofs? The present verification uses Lean's ordinary mathematical logic,
  including classical choice. A proof using less would give a stronger answer
  about what the Observer's principles require.
- Can one give a formal language for the Observer's principles themselves and
  compare the resulting provable statements with the semantic interpretations
  used here? That would allow a question about derivability from a specified
  calculus in place of a question about a model.

[Lean verification and dependency audit](lean/README.md)
