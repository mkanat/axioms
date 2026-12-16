# What Changes at Infinity?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

For every finite list of questions about natural numbers we can name the set of
positions whose answers are yes. Can we name an entire infinite sequence of
answers? A single finite set, a rule and an arbitrary family of compatible
finite records give three different answers to this question.

We prove an exact correspondence between coherent families of finite records and
predicates on creation counts. With the full range of families in the proof,
every formula of a two-sorted language of arithmetic has its ordinary truth
value. We also construct a proper countable range of families that preserves
those same truths. This shows what the language can establish about its own
range of quantification.

Signed differences and rational ratios require only finitely many counts. For
real numbers we construct least upper bounds by combining rational answers and
locate where the proof uses a family of answers.

## 1. At what point did we decide to keep going?

Start at the empty stage. Answer yes. Create an individual. Answer no. Create
another. Answer yes. Keep alternating.

After four answers we have the following record.

| Creation count | 0   | 1  | 2   | 3  |
| -------------- | --- | -- | --- | -- |
| Answer         | Yes | No | Yes | No |

The set of yes positions is $\{0,2\}$. Its name in
[Mathematics from Creation](mathematics_from_creation.md) is $2^0+2^2=5$. The
number of questions answered, the largest position asked about and the code of
the answers are all different. To use a creation count itself as the name 5 we
must reach stage 5.

What is the next answer?

If we remember the rule, it is yes. If all we kept is the table, both
continuations are possible. A rule that agrees on every entry of this table and
answers no forever after fits the record just as well.

No single finite set records every yes of the alternating rule. Yet the rule
itself is easy to specify. Does every possible sequence have such a rule? And if
we reason about all possible sequences, could we tell if some were missing?

## 2. Which infinite answers can one set give?

A **pattern** assigns an answer to each possible creation count. First describe
it by the predicate $P(i)$ for its yes positions.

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
selection of these codes can be visited along one lawful history by taking a
bound at least as large as all of them
([`one_history`](lean/ReasonProblem/Stages.lean)).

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

| Expression                  | Ordinary interpretation | Interpretation from histories            |
| --------------------------- | ----------------------- | ---------------------------------------- |
| Number                      | Natural number          | Count of a finite creation history       |
| Zero and successor          | 0 and adding 1          | Empty history and one further Creation   |
| Addition and multiplication | Usual operations        | Iterated successor and iterated addition |
| Set variable                | Subset of the naturals  | Coherent family of finite records        |
| Membership of $i$           | The subset contains $i$ | Read position $i$ at bound $i+1$         |

**Theorem 2.** Using all coherent families, every formula has the same truth
value in the two columns under corresponding assignments, including formulas
with alternating number and set quantifiers.

_Proof._ The counting theorem preserves the values of terms by induction on
their construction. It is a bijection, so equality is reflected as well as
preserved. Membership agrees by Theorem 1. Negation and conjunction preserve the
correspondence of truth values. For a universal quantifier the possible
assignments on the two sides correspond surjectively in both directions. Apply
the induction hypothesis to each assignment. $\square$

[Transfer](lean/ReasonProblem/Transfer.lean) defines the syntax, binding and
semantics. The theorem `transfer` covers arbitrary formulas and environments.
The proof `comprehension` gives a unique pattern for each predicate on counts,
even a predicate referring to other patterns.

This last step uses exactly the range of predicates available to the proof. If
we quantify over all functions assigning coherent codes, Theorem 1 shows that we
have allowed the entire power set of the natural numbers in another form. We
have an interpretation of full second-order arithmetic relative to this
permission. Finite Creation by itself did not grant that permission.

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

No creation count is negative. We can still ask what remains after cancelling a
debit against a credit. Take two counts $(a,b)$. To compare two balances, move
each debit to the other side. We obtain the rule

$$
(a,b)\sim(c,d)\quad\Longleftrightarrow\quad a+d=c+b.
$$

The two sides have the same net integer exactly under this condition. Every
integer occurs. Use its positive and negative parts as the two counts. Swapping
them changes the sign. Addition and multiplication on descriptions are given by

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

Use a balance with net value $a$ and a strictly positive count $b$. Two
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
descriptions have finitely many counts. We have used ordinary integers and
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

## 6. What does this establish about foundations?

Here is the dependence of the results on the kind of reasoning allowed.

| Available data or reasoning                                    | Result                                                          |
| -------------------------------------------------------------- | --------------------------------------------------------------- |
| Empty start, fresh additions and induction on finite histories | Counts with zero, successor, addition and multiplication        |
| A single count interpreted by membership                       | Exactly the patterns eventually answering no                    |
| Finitely many counts interpreted as balances and ratios        | All integers and rationals                                      |
| Every coherent family in the proof                             | All predicates on counts and the truth translation of Section 3 |
| Arbitrary bounded nonempty families of cuts in the proof       | Least upper bounds by combining answers                         |
| The truths of the two-sorted language alone                    | Compatible even with the proper countable range in Section 4    |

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

### 6.1 Open questions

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
