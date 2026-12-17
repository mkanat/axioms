# What Can One System Describe?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

One lawful system on three individuals can answer every question about
membership in a specified selection of numerals, even an infinite selection.
Could another system describe a selection of **systems**?

We give an exact answer for properties supported by finite evidence. One table
suffices for all inputs and even for countably many such properties at once. A
single search rule works for all the tables. For a numerical result we obtain a
corresponding criterion for approximation. In particular each continuous
function on the real line can be described this way.

For arbitrary properties the answer is no. Even allowing a countable sequence of
systems of unbounded finite sizes as a description, and unrestricted reasoning
to interpret it, leaves some properties undescribed.

_Construction and proof._ §§1–2 specify an input representation by infinite
reasoning over possible answers. §3 gives finite instructions for using a
supplied input. §4 proves the classification with unrestricted reasoning. §5
distinguishes finite approximation from the proof that an appropriate table
exists. §6 uses infinite reasoning throughout. The Observer never has to consult
another universe.

## 1. What counts as a description?

Fix a finite stock of individuals. By a system we mean a complete assignment of
Similarity answers satisfying the laws in
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).
We can allow every possible system or restrict the inputs, for example to those
satisfying a given record.

For a property of the input we can ask three different questions.

1. Is there a description that identifies the property in the proof?
2. Given that description and an input in a specified form, can a fixed rule
   **recognize** the property? A positive answer must be returned after finite
   work whenever the property holds, and never otherwise.
3. Can the rule **decide** the property, always returning the correct yes or no
   after finite work?

An unsuccessful search supplies no completed construction. Recognizing a
property gives a terminating procedure on the positive cases only, unless we
separately establish termination on the others.

Here is a constraint on the second and third questions. Suppose the rule looks
up its answer in a table. If whoever supplies the input can also fill in the
table for that input, the rule has very little to do. We require the table to be
**fixed independently of the input**. Conversely the way of describing the input
will be fixed independently of the property.

We do not assume a way to construct the whole table. We first ask what tables
can occur and what a rule can accomplish if given access to one. All quantifiers
over whole systems, tables and ways of assigning them in what follows belong to
the proof.

## 2. How can a single input contain both?

### 2.1 Listing the questions in the proof

For every permissible question take both directions of the comparison. A tie
gives two yes answers. There are only countably many questions on a fixed finite
stock, since every participant has a finite description. Choose a list covering
both directions, allowing repetitions and blanks. Blanks get a no. For each
possible input $x$, let $p_x$ be its sequence of replies.

Two properties of this representation will be important.

- Every finite beginning of the sequence is determined by finitely many
  comparisons.
- Every finite list of comparisons is completely determined by a sufficiently
  long beginning of the sequence.

The first follows by taking the indicated questions, the second by going far
enough to include both directions of every question in the list. In particular
two different complete systems have different sequences.

This choice of a list is in the proof. Our result does not require an effective
procedure to find an entry from a question. The same argument works with any
countable catalogue of questions and any domain of inputs giving their answers.

[The two directions](lean/ReasonProblem/Higher/Names.lean), `forward`,
`backward` and `distinct`

### 2.2 Putting two sequences on three individuals

Let $t$ be another sequence, our table. Use the
[three-individual reader](possible_answers.md) with these addresses, starting at
zero.

| Address | Reply                |
| ------- | -------------------- |
| $2n$    | Input reply $p_x(n)$ |
| $2n+1$  | Table reply $t(n)$   |

All these assignments together are one predicate on Collection numerals. Use the
particular lawful system supplied by the three-individual proof for that
predicate. Call it $B(t,x)$. It has just $A,B,X$, with $A$ strictly favoring $X$
over $B$.

We have specified the **whole system** used to represent each input. Merely
requiring replies at some addresses could leave other comparisons free to give
away the result. The following consequence of the particular choice prevents
that problem.

**Lemma.** For any finite list of permissible comparisons on $B(t,x)$,
sufficiently long initial parts of $t$ and $p_x$ determine every answer on the
list, including ties.

**Proof.** By
[finite dependence](lean/ReasonProblem/Possibility/Dependence.lean), a finite
beginning of the interleaved sequence settles all the comparisons. Only finitely
many positions of each sequence occur there. $\square$

Thus a fixed table never changes the fact that a completed run inspects only
finite evidence about its input. The lemma applies even to a strategy that never
asks a question used by our reader.

[Single-system representation](lean/ReasonProblem/Higher/Bundle.lean),
`at_data`, `at_table` and `finite_bundle`

### 2.3 What is supplied?

The input to the construction is **one** such system already present. The
original $x$ and the table $t$ specify its answers in the surrounding proof. The
Observer is given neither a second universe to examine nor a way of converting
an arbitrary existing system to this representation. The proof can also exhibit
a system describing $t$ alone, before any input is chosen.

## 3. One finite rule

### 3.1 The current record

Return to the Observer's instructions. Use the operations $F$ and $K$ of
[Which Finite Selections Can We Make?](finite_membership.md). $F(\text{no},w)$
doubles a numeral and $F(\text{yes},w)$ adds one to the double. $K(u,v)$ puts
$u$ no answers and a yes in front of the answers of $v$. Both constructions are
unambiguous.

Keep two numerals $n,w$, initially both zero. To include another reply, read the
input at $2n$. Replace $w$ by $F(\text{reply},w)$ and $n$ by its successor. This
records the latest reply first. After three no answers $w$ is still zero, but
$n$ is three. The two entries together distinguish every finite string of
answers.

### 3.2 Consulting the table

Supply a numeral $i$ specifying which question we want answered. For each of the
two possible results $b$, use the following entry of the table.

$$
              K(F(b,i), K(n,w)).
$$

A table entry at $a$ is read at address $2a+1$ of the supplied system.

1. If the entry for yes is marked, return yes.
2. If the entry for no is marked, return no.
3. Include another input reply as in §3.1 and repeat.

Each trial is finite. Each address lookup is made by the same finite Similarity
instructions. A marked entry tells the rule when to stop. The rule never has to
infer whether an unmarked entry will stay unmarked after further input.

[State and addresses](lean/ReasonProblem/Higher/Loop.lean) ·
[Fixed instructions](lean/ReasonProblem/Higher/Control.lean), `run` ·
[Expansion into permissible comparisons](lean/ReasonProblem/Higher/Expand.lean),
`exact_run`

## 4. Which tasks does this solve?

### 4.1 Finite evidence

We reason over all possible inputs and strategies. A case $x$ has finite
evidence for a claim if some finite list of comparisons answered as at $x$
forces the claim among the admitted inputs. Call the claim **observable** when
every case where it holds has such evidence. This is the definition of
[What Changes at Infinity?](what_changes_at_infinity.md#2-how-much-can-finite-evidence-settle).

For each request $i$ and reply $b$ specify the property $P_{i,b}(x)$ that the
run should return $b$. We allow neither reply to be required on a given input,
in which case the run is to continue without returning. This includes
recognition by leaving the no property empty. Decision requires exactly one of
the two properties on every input.

**Theorem 1.** The following conditions are equivalent.

1. Some fixed table and deterministic comparison strategy on the supplied
   systems return exactly the specified replies.
2. For each $i$ the two properties are disjoint and each is observable.
3. Some fixed table gives exactly those replies using the rule of §3 for all
   requests and inputs.

The strategy in 1 can have arbitrary states and can choose questions in response
to earlier answers.

### 4.2 Why one rule suffices

**Proof.** Suppose 1 holds. A deterministic run cannot return two different
answers. A successful run gives a finite list of comparisons. Repeating their
answers repeats the run. By the lemma in §2.2, with $t$ fixed, only a finite
part of $p_x$ need agree. By §2.1 finitely many original comparisons give that
agreement. This proves 2.

Suppose 2 holds. In the proof specify the table by a single condition. Mark the
entry for $i,b,n,w$ exactly when **every admitted input with that length and
record** has property $P_{i,b}$. We can leave unused addresses unmarked. Pairing
uniqueness makes the prescription consistent. The three-individual theorem
supplies the required system.

The current input is one of the inputs covered by its record. Consequently a
marked entry always gives a correct answer. Conversely if $P_{i,b}(x)$ holds,
take a finite list witnessing it. By §2.1 some finite beginning of $p_x$
determines that list's answers. At that stage the entry for $b$ is marked. Every
earlier success must also give $b$, by disjointness. This proves 3. The fixed
rule is itself a deterministic comparison strategy, so 3 implies 1. $\square$

In general the word “every” in the definition of the table requires reasoning
about infinitely many systems. It appears in the proof of availability. The
instructions in §3 just read one entry at a time.

[The table prescription](lean/ReasonProblem/Higher/Tables.lean), `cell` and
`recognizes` ·
[Termination and soundness](lean/ReasonProblem/Higher/Execution.lean), `wins`
and `sound` · [General theorem](lean/ReasonProblem/Higher/Classification.lean),
`classification` and `fixed`

### 4.3 Recognition without decision

For example, fix a reference system from the coding family of
[What Can Three Individuals Say About Infinity?](possible_answers.md). Let the
task be to recognize a difference between the input and that reference. Any
difference has a witness in one permissible comparison. Theorem 1 therefore
gives a table and the fixed rule for recognizing it.

At the reference itself every finite list of comparisons still agrees with some
different system. Thus equality to the reference lacks finite evidence there. No
table and strategy of Theorem 1 always decide whether there is a difference.

[Example on actual systems](lean/ReasonProblem/Higher/Example.lean), `unequal`

## 5. Numerical answers

### 5.1 A condition on the input

Take values on
[the real line derived from possible answers](the_real_line_from_possible_answers.md).
For any function $f$ of an admitted input $x$, ask for a rational $q$ satisfying

$$
                      |q-f(x)|<\frac{1}{n+1}.
$$

We allow any answer meeting this condition. We require a result on every input
at every requested precision $n$.

**Theorem 2.** Some fixed table and deterministic comparison strategy always
give such answers exactly when the following condition holds.

For each $x$ and each $e>0$ there is a finite list of comparisons at $x$ such
that every input $y$ agreeing on them satisfies

$$
                            |f(y)-f(x)|<e.
$$

Again a single search rule suffices for all $f$ meeting the condition.

**Necessity in the proof.** Choose $n$ with $1/(n+1)<e/2$. A completed run gives
a rational $q$. As in Theorem 1 there are finitely many original comparisons
whose answers suffice for exactly the same result. On any input $y$ agreeing on
them, both $f(y)$ and $f(x)$ are within $e/2$ of $q$.

[Arbitrary strategies with rational output](lean/ReasonProblem/Higher/OutputRule.lean),
`unavoidable`

### 5.2 What to put in the table

For the sufficiency proof use one row for each $n$ and each spelling of a
rational $q$. The claim on the row is the strict inequality in §5.1. If it holds
at $x$, let $d$ be the difference between $1/(n+1)$ and $|q-f(x)|$. The
condition in Theorem 2 gives finite evidence keeping the change in $f$ below
$d$. The claim remains true. Thus each row is observable.

Use the marking prescription of §4.2 for this family of claims. A single table
suffices. For each $x,n$ some rational is strictly close enough by density. We
now have to show that the rule actually finds one without knowing which row or
how much evidence to use.

### 5.3 Finite instructions for finding a reply

Use the request spelling $(c,d,t)$ of
[The Real Line from Possible Answers](the_real_line_from_possible_answers.md#11-asking-one-question)
and its address $u=K(c,K(d,t))$. Try successive numerals $z$ starting at zero.

1. Read $z$ as $K(u,k)$ and read $u$ as the address of a rational request. To
   read $K(a,b)$, count the initial no answers up to the first yes and keep the
   remainder after that yes. Stop after at most the supplied numeral's own
   number of steps. A missing delimiter gives a default pair. Each trial thus
   proposes some rational spelling and some length.
2. Read the first $k$ input replies to form the record of §3.1. Ask the table
   about this record on row $K(n,u')$, where $u'$ is the address of the proposed
   spelling. Recompute the address so even a default proposal refers to a
   genuine row.
3. Return the proposal if the entry is marked. Otherwise try the next numeral.

**Proof of termination.** For every spelling and length the numeral
$K(K(c,K(d,t)),k)$ recovers exactly that proposal. A correct rational with a
finite witness therefore has a trial that would succeed. All trials through it
are finite. Any earlier success is also correct. This completes Theorem 2.
$\square$

A separate search for each rational in turn could get stuck on the first bad
proposal. The procedure above gives each trial a finite amount to inspect. The
numerals used for addressing can be large. The theorem is about existence and
termination.

[Pair decoder](lean/ReasonProblem/Higher/Unpair.lean), `parts_key` ·
[Finite trial](lean/ReasonProblem/Higher/Try.lean), `tryAt` and `tries` ·
[First successful return](lean/ReasonProblem/Higher/Return.lean),
`returns_output` ·
[Full equivalence](lean/ReasonProblem/Higher/Characterization.lean),
`any_strategy` and `realized`

### 5.4 Which functions of a real number can we describe?

Return to the proof. Use as inputs the systems from
[The Real Line from Possible Answers](the_real_line_from_possible_answers.md).
Each input $s$ gives a number $x$. If $f$ is continuous in the ordinary sense,
for every $e>0$ there is a $d>0$ such that $|y-x|<d$ implies $|f(y)-f(x)|<e$.

Choose rationals $a,b$ with $x-d<a<x<b<x+d$. The two readings at $a$ and $b$
force the value to lie in $(a,b]$. This proves the condition in Theorem 2. Thus
for **each** continuous function a single table works at every input and every
accuracy. A table that works this way identifies at most one function. Otherwise
the same rational reply would have to come arbitrarily close to two different
values on a single input.

Continuity is sufficient. The exact condition in Theorem 2 refers to the chosen
representation. For example, negation satisfies the condition, yet a fixed table
still cannot always decide $0<-x$. By Theorem 1 such a decision would need
finite evidence at zero that the input is nonnegative. The
[threshold proof](the_real_line_from_possible_answers.md#62-two-different-ways-a-threshold-can-fail)
rules this out. In fact the whole classification of exact questions about
nonconstant affine functions in that paper persists with a fixed table.

[Continuous functions and exact affine questions](lean/ReasonProblem/Higher/Characterization.lean),
`continuous_functions`, `function_names` and `exact_change` ·
[Negation](lean/ReasonProblem/Higher/Values.lean), `reflection`

## 6. If we allow arbitrary reasoning to interpret the description

### 6.1 Counting descriptions in the proof

Drop every requirement about how to obtain an answer. We allow any fixed
interpretation of a description. To name a thing it suffices that the
interpretation distinguish it from the others in question.

Every property of inputs on a countable list without repetition can be named by
one system. Use membership at the corresponding positions of the
three-individual reader. Now consider larger domains.

Say a type of description **fits** if different descriptions can be assigned
different sequences of yes-or-no replies. This is equivalent to being able to
assign them distinct systems on three individuals with the preference of §2.2.
In one direction use the three-individual theorem. In the other use §2.1.

All of the following fit.

- Systems on any fixed finite stock, by §2.1.
- Systems on stocks labelled $0,\ldots,n-1$ with $n$ varying. Interleave a
  sequence marking $n$ with the answers describing the system.
- Countable sequences of such descriptions. Assign the position for the $j$th
  reply of the $i$th description by a fixed pairing of the two indices. The
  inverse reading recovers every component.
- Observable properties for a fixed countable catalogue. Use the table of §4.2.
  Two different properties must give different tables.
- Continuous functions of a number, by §5.4.

We count the labels as positions. Allowing a label to carry extra information
that does not occur in any comparison would change the representation.

A countable sequence in this argument is a family in the proof. Even a sequence
of complete systems on larger and larger finite stocks does not require a single
universe containing them all.

[Size of descriptions](lean/ReasonProblem/Higher/Capacity.lean), `fits_iff`,
`choice_of_stock`, `sequence` and `library` ·
[All observable properties](lean/ReasonProblem/Higher/Example.lean),
`all_observable`

### 6.2 A property missing from the list

**Theorem 3.** Suppose the inputs can distinguish all sequences of yes-or-no
answers, in the sense that there is an injection from sequences to inputs. For
any type of descriptions that fits, and any interpretation of them as properties
of the inputs, some property has no description.

**Proof.** Assign each description $s$ a different input $x_s$ by the two
injections. Let the proposed interpretation be $H(s,x)$. Consider the property

$$
           D(x)\quad\Longleftrightarrow\quad
           \exists s,\quad x=x_s\quad\text{and}\quad\neg H(s,x).
$$

At $x_s$ only $s$ could be a witness. Consequently $D$ disagrees with the
property described by $s$ at that input. This holds for every $s$. $\square$

This proof rules out even a different decoding scheme that uses infinite
reasoning. The missing property depends on the proposed scheme.

[Diagonal argument](lean/ReasonProblem/Higher/Diagonal.lean), `omitted`

### 6.3 Where does the obstruction apply?

First take all possible systems on three individuals. We already have the
injection. More generally prescribe any family of individual Similarity answers
on a fixed finite stock. If **two** distinct completions remain,
[When Two Completions Are Possible](when_two_completions_are_possible.md)
supplies the injection into the remaining inputs. This conclusion concerns a
list of required answers. An arbitrary further condition on a system could
itself single out two possibilities.

It holds also for the numbers of
[The Real Line from Possible Answers](the_real_line_from_possible_answers.md).
To see the injection directly, use the nested rational intervals for any reply
sequence in §2 of the
[three-individual proof](possible_answers.md#2-can-every-pattern-occur). Take
the least upper bound of their left endpoints, using the completeness proved for
the readings. It lies in every interval. Each step places the next interval
strictly on the side of the middle indicated by that reply. The first differing
reply therefore separates the numbers.

Thus even a countable sequence of systems of varying finite sizes cannot name
all properties of numbers. It cannot name all functions of a number either. If
it could, interpreting a value of one as yes would cover every property by its
zero-or-one function.

[Prescribed inputs](lean/ReasonProblem/Higher/Capacity.lean), `prescribed` and
`no_list` · [Numbers and functions](lean/ReasonProblem/Higher/Separation.lean),
`separated` and `missed_functions`

## 7. Scope of the result

The first two theorems concern finite access after a specified representation
has been supplied. The proof that a table exists can quantify over all the
inputs at once. For a particular table there may be no finite evidence that the
whole table has been supplied correctly. The choice of enumerations and of
descriptions for whole families in §6 also belongs to the surrounding proof.

The third theorem concerns the size of a proposed range of names. It places no
prohibition on reasoning about a property without giving it a name of that type.
Indeed its proof does exactly that.

[Lean verification and dependency audit](lean/README.md#what-can-one-system-describe)
