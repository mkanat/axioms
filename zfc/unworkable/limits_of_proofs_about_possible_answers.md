# Can Reasoning About All Answers Prove ZFC?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

In one interpretation of sets we got everything except Power Set. In another we
got Power Set and lost even a simple case of Separation. Could we change the
interpretation completely, including what we call the natural numbers?

We specify a language for proofs about finished writings and possible answers.
As a deliberate upper bound we give it classical logic, induction on writings
and comprehension for **every** formula of the language. There is a particular
question this calculus cannot settle. We exhibit the question and check the
result in Lean, including the syntax of the inference rules and the consistency
of the calculus.

We then give a written proof that any interpretation of ZFC provable in this
calculus would settle that question. A finite part of set theory suffices. The
argument allows new interpretations of equality, membership and the numbers. It
does not assume a set-theoretic universe or import any incompleteness theorem.

The conclusion depends on specifying the rules of proof. The space paper does
not prescribe a formal calculus for all mathematical reasoning.

## 1. What counts as a proof?

Suppose we write in Lean

$$
\text{a predicate is a function from writings to propositions.}
$$

Now we give Lean a formula $F$ with a free writing $x$. Can Lean supply the
predicate whose answer at $x$ is $F(x)$? Certainly. We can write the function
directly.

Did we thereby prove from the axioms about Similarity that such a predicate is
available? There is a missing step. The construction used a permission of Lean's
own logic. Even a check reporting that the theorem uses **no Lean axioms** would
leave that step to be justified.

This is the distinction between two uses of Lean.

- In a **shallow embedding** we can reason directly about what an interpretation
  means. For example, we can prove that a proposed membership relation has a
  particular property.
- In a **deep embedding** the formulas and the possible steps of a proof are
  themselves writings. To say there is a proof requires a derivation built with
  those steps. Lean can check a proof or prove a theorem about all the
  derivations.

Both uses matter. The [diagram proofs](sets_from_possible_answers.md) include
syntax for the set formulas. They reason about the predicates interpreting them
in Lean. They do not supply derivations of those set axioms in a formal source
calculus.

Here we ask what such derivations could achieve.

### 1.1 Which reasoning should we test?

[Space From Reason Alone, §26](../../space/space_from_reason_alone.md#26-collections-of-collections)
requires any particular Collection to have a finished writing.
[Sections 36–39](../../space/space_from_reason_alone.md#36-proof-vs-construction)
allow a proof to consider answers to all permissible questions together. See
also
[§5 of the formalization](../../space/formalized.md#5-records-and-consistency).

There are two natural kinds of variable for this purpose.

1. A finite writing.
2. A predicate on finite writings.

We may use the second kind to give each complete system of answers. A single
writable question can carry its participants and the order in which we are
testing a weak preference. One predicate records the weak preferences. We can
ask by a formula whether the predicate obeys the comparison laws.

We give the calculus **more** than just quantification over lawful systems. It
can quantify over arbitrary predicates, and form a predicate for any condition
expressed using either kind of quantifier, including with parameters. This last
rule is called **comprehension**. We include it explicitly to test even the
generous convention in
[Sets from Possible Answers, §1.1](sets_from_possible_answers.md#11-which-reasoning-are-we-using).
We do not attribute it to the Collection axiom.

Call this calculus $T$. Its exact rules are given in §2. The question is whether
we can prove all of ZFC by giving its terms a meaning in $T$.

### 1.2 The result

An **interpretation** specifies which descriptions are sets, which ones give the
same set, and what counts as membership. Each description may use a fixed finite
tuple of writings and predicates. All three tests must be formulas of $T$. We
can use parameters, provided the proof supplies them. Equality must be an
equivalence on the domain and membership must respect it in both arguments.
Quantifiers about sets range over the domain.

To **prove** the interpretation works, we must prove these conditions and the
translations of the set axioms in $T$. If we use parameters we must be able to
establish the conditions together with the translated axioms for the **same**
parameters. It suffices to ask for this separately for each finite list of
axioms, keeping the formulas fixed.

**Theorem 1.** There is no such provable interpretation of Extensionality, Empty
Set, Pairing, Union, Infinity, Power Set and the Separation scheme. In
particular there is none of ZFC. A fixed finite list of instances of Separation
suffices for the conclusion.

This concerns what the calculus can prove. It does not say that a description of
a model could never be given under additional assumptions. Nor does it impose a
bound on the depth of a Collection, require the old
[diagrams to survive](../support/combining_power_set_and_separation.md), or
identify the interpretation's natural numbers with the original writings.

## 2. A calculus we can read

Start with one sign $o$. If $x,y$ are signs, $[x,y]$ is a sign. These are
writing instructions. Neither repeated letters nor the order of the letters in a
writing has been identified away.

We can label these signs with the existing Collection numerals. Use B for $o$
and the [pair code](../../math/lean/ReasonProblem/Finite/Key.lean) for brackets.
In the binary answers for that code put as many initial no answers as there are
wrappers on the first numeral, then one yes, then the answers for the second.
Every nonzero code decodes uniquely, with both parts smaller. Induction
therefore gives exactly one sign per numeral. This is proved in
[Forks](../lean/ReasonZFC/Diagrams/Forks.lean). The brackets used for the
**code** are not a physical Collection of two possibly identical participants.
The construction of the numerals themselves is explained
[here](power_sets_from_possible_answers.md#12-are-we-assuming-numbers).

### 2.1 Formulas

Sign terms have variables, the literal $\bar t$ for each finished sign $t$, and
pairing. The atoms say two terms are equal or a given predicate holds at a term.
The other forms are falsehood $\bot$, conjunction, implication and the two
universal quantifiers. Use the usual definitions $\neg p=(p\to\bot)$,
$\exists x\,p=\neg\forall x\,\neg p$ and
$p\leftrightarrow q=(p\to q)\land(q\to p)$. Disjunction may be written
$\neg p\to q$. The logic of $T$ is classical.

A variable position is written $o$ for the nearest slot of its kind. Write
$[o,i]$ for one slot farther out. Binding an additional variable of one kind
leaves the positions of the other kind alone. Formula constructors have
different tags. For instance, with $a$ the tag for implication we write
$[a,[p,q]]$ for an implication between the writings $p,q$.

Bracketing the writing $x$ with itself is a very different operation from
inserting the **value** $x$ into a general formula. Keeping this distinction
will simplify the proof.

### 2.2 Proofs

A proof uses a fixed finite list of rules. The
[exact list](../lean/ReasonZFC/Diagrams/ProofBook.lean) includes
[the rules for substitutions](../lean/ReasonZFC/Diagrams/RewriteBook.lean). Here
are its operations on well-formed formulas.

- Use $p\to(q\to p)$ and $(p\to(q\to r))\to((p\to q)\to(p\to r))$. From $p\to q$
  and $p$ infer $q$.
- Use $p\to(q\to(p\land q))$ and both projections. Use $\neg\neg p\to p$.
- Generalize a theorem on either kind of variable. Specialize a universal
  statement at any term for a sign or any letter for a predicate. Use
  $(\forall x\,(p\to q))\to(p\to\forall x\,q)$ with $x$ absent from $p$,
  likewise for predicate variables.
- Use reflexivity and substitution of equal terms in any formula. A literal
  bracket equals the bracket of its two literals. A bracket never equals
  $\bar o$. Equal brackets have equal first parts and equal second parts.
- Use induction for a predicate $P$. If $P(o)$ and $P(x),P(y)$ always imply
  $P([x,y])$ in the induction step, we may conclude $\forall x\,P(x)$. More
  precisely the formula is $$
  P(o)\to
  \big((\forall x\,\forall y\,(P(x)\to(P(y)\to P([x,y]))))
  \to\forall x\,P(x)\big).
  $$
- Use comprehension $\exists U\,\forall x\,(U(x)\leftrightarrow p(x))$ for each
  formula $p$ with $U$ fresh.

In the description of the quantifier rules we have suppressed the changes of
slot positions. The substitution rules check them explicitly. A lookup can leave
positions unchanged, skip a new slot, supply a term or letter at the nearest
slot, or pass under a binder. In the last case it preserves the newly bound
letter and shifts a supplied term if necessary. The rules for atoms use these
lookups. The rules for compound formulas proceed through each connective and
pass the substitution through each binder. This gives a finite check of the
required substitution by induction on the formula. In comprehension the new
predicate position is skipped throughout $p$.

All the familiar uses of temporary assumptions in this paper can be expanded
into these rules. Bundle the assumptions by conjunction. An assumption follows
by projection, a theorem can be prefixed by an assumption by the first
implication rule, and the second passes application through a common assumption.
To discharge a premise use these three steps by induction on the argument. For
generalization, move the assumption into the enlarged context with a skipped
slot. Generalize the implication already proved there and use the quantifier
rule with the common assumption outside. A new predicate or sign used to open an
existential must be absent from the other assumptions and the conclusion.
Otherwise this last step would be invalid. To see the existential rule, assume
the negation of the conclusion, deduce a contradiction for an arbitrary witness,
and generalize its denial. Apply double-negation elimination. Comprehension
followed by predicate induction therefore gives induction for any fixed formula.

### 2.3 A mark for a conclusion at a given input

Fix a tag $b$. Use the further rule

$$
\frac{\text{proved }(x=\bar t\to p(x))}{[b,[t,\ulcorner p\urcorner]]}.
$$

Here $x$ is the nearest sign position and $\ulcorner p\urcorner$ is the writing
of $p$. This is an output mark. There is no rule inferring a theorem from such a
mark.

All of the rules now have the following simple form. Supply arbitrary signs at a
finite list of slots. If certain marks are present, put down another mark. The
pattern for each mark uses just literals, slots and brackets. An initial rule
has no required marks. Even facts about successful substitutions are marks of
this kind.

The rules can be applied to raw signs. In particular, to check their soundness
we will not rely on somebody having screened the signs for correct syntax
beforehand. A formula without the required form is read by a default clause, and
all applications of the rules have to work with this convention too.

## 3. One question the calculus cannot settle

For any predicate $U$ on signs, let $C(U)$ say it is **closed** under the rules.
Write the conjunction of the rules with “put down mark $t$” replaced by $U(t)$,
the required marks moved into the premises, and universal quantifiers over the
slots. This is a single formula, however many applications of these rules there
might be.

Use the abbreviation

$$
D(z)=\forall U\, (C(U)\to U(z)).
$$

For any actual finite proof of a mark $z$, every closed predicate must hold at
$z$. This follows by applying the corresponding clause of $C$ at each step.
Conversely the predicate “has a finite proof” is closed. If all required marks
have proofs, we can use those finitely many proofs and apply the rule. This last
observation is in the reasoning **about** the calculus. We have not inferred
that an arbitrary interpretation of $T$ contains exactly the predicates we use
outside it.

Now write a formula $q$ of one free sign variable $x$.

$$
q(x)=\neg D([b,[x,x]]).
$$

Let $a=\ulcorner q\urcorner$ and $g=[b,[a,a]]$. The question $q$ at the literal
input $a$ says that $g$ is missing from some closed predicate, in classical
language. What would a proof that $q$ holds at $a$ put down? Precisely the mark
$g$.

There was no instruction to write a formula containing its own writing. First
write $q$, with the same **variable** in two slots. After that, we can supply
the writing of $q$ at its input.

### 3.1 How to inspect the inferences

Suppose we have a predicate $W$ with both of these properties.

1. $C(W)$.
2. Whenever $W([b,[t,\ulcorner p\urcorner]])$ holds, the formula $p$ holds at
   $t$. We need this only for the one formula $q$.

If $D(g)$, then $W(g)$ by property 1. Property 2 gives $q(a)$, which says
$\neg D(g)$. Thus $\neg D(g)$. This argument needs no case distinction. The main
work is showing where we can obtain $W$.

**Lemma 2.** The rules have a sound reading on the actual finished signs. In
that reading we can perform the inspection in §3.1 without any assumption of
excluded middle or Choice in the checking argument.

_Proof._ Call a proposition $p$ stable under double negation when
$\neg\neg p\to p$. Use as predicates the rows whose answers are stable under
double negation at every sign. In this reading the quantifier over predicate
letters ranges over those rows.

Equality of signs is stable. Compare the two outermost marks and, for two
brackets, compare the two pairs of parts recursively. Falsehood is stable.
Conjunction of stable propositions, implication with stable conclusion, and
universal quantification of stable propositions all preserve stability. For
example, given $\neg\neg(p\to r)$ and $p$, a denial of $r$ denies the
implication. Thus $\neg\neg r$, and stability of $r$ gives $r$.

We evaluate terms and formulas with a sign and a row assigned at each respective
position. A quantifier adds a slot at the front. Read an unrecognized term as
$o$ and an unrecognized formula as false. For a recognized constructor use its
specified meaning, continuing on its immediate arguments. Thus every formula
evaluation is stable.

Give each kind of mark the following test.

- The two kinds of lookup are correct when the indicated assignment change gives
  the stated value at the selected slot.
- A term or formula substitution is correct when the original expression at the
  changed assignment agrees with the result at the given assignment.
- A theorem is correct when its formula holds at all assignments.
- An output at $t$ is correct when the formula holds with $t$ at the front of
  the sign assignment, whatever the other slots contain.

These tests are closed under the rules. For example, to pass through a binder we
put the same value at the front on both sides of the relation between
assignments. The rule for the new position reads this very value. The rule for
the remaining positions skips over it. The two quantifiers then give equivalent
answers because every possible value was covered. For substitution of equals,
the two changed assignments insert equal signs. Induction is induction on a
finished sign. For comprehension take the row giving the value of the proposed
formula at each input. Its entries are stable and the skipped slot ensures that
the new letter does not change the formula. Double-negation elimination works
because we proved stability of the formulas. Each remaining rule is checked
directly in [CheckInference](../lean/ReasonZFC/Diagrams/CheckInference.lean).

To obtain a row that is itself in the range of the predicate quantifier, use
double negation of correctness of a mark. This preserves closure. For one
implication, if $u$ would give $v$, then $\neg\neg u$ gives $\neg\neg v$. Repeat
for the finitely many required marks, handling each assignment of the slots
separately. At an output the double negation can be removed by stability of the
formula. This gives $W$. $\square$

**Corollary 3.** There is no finite proof in $T$ of falsehood, of
$x=\bar a\to q(x)$, or of $x=\bar a\to\neg q(x)$.

_Proof._ The first conclusion follows from the test for theorem marks. A proof
of the second formula would put down $g$, contradicting §3.1. For the third,
give the nearest sign slot the value $a$. The soundness test and §3.1 give
opposite answers. $\square$

This is a result about the actual proof rules. It does not matter whether Lean
itself can express a proposition equivalent to $q(a)$ and prove it. Indeed
[Lean does so](../lean/ReasonZFC/Diagrams/MissingProof.lean).

## 4. What would the proposed set axioms prove?

Now work **inside a proposed interpretation** satisfying the set axioms listed
in Theorem 1. Every set used in this section is internal to that argument. We
will only use the conclusion of this section as a consequence of the proposed
axioms.

**Lemma 4.** Those axioms give a set $F$ of signs, with a blank and a pairing
operation, and a subset $W$ of $F$ satisfying $C(W)$ and missing $g$, all read
using those operations.

### 4.1 How much arithmetic is needed?

Take an inductive set from Infinity. Within it separate out the elements
belonging to every inductive subset, using zero $\varnothing$ and successor
$Sx=x\cup\{x\}$. The resulting $\omega$ is inductive. Intersecting it with any
inductive condition by Separation proves induction for that condition.

Here and below the finite products and function spaces used as bounds are
available. For $x\in X,y\in Y$ the ordered pair $\{\{x\},\{x,y\}\}$ is in
$\mathcal P(\mathcal P(X\cup Y))$. The only element common to all its members
recovers $x$. The union recovers the two entries together, hence $y$ as well.
Separate the pairs to make the product, and the graphs in its power set to make
the functions.

Every member of $\omega$ is transitive and contains only members of $\omega$, by
induction. Thus $\bigcup Sx=x$ there, so successor is injective. Zero is no
successor. Every nonzero member is a successor, again by induction.

For clarity, the elementary recursions used below require no Replacement. For a
given start value in $\omega$ and a single-valued total next step on $\omega$,
intersect all subrelations of $\omega\times\omega$ containing the start pair and
closed under the step. Every pair in this intersection is the start or obtained
by one step from another pair in the intersection. Indeed those two kinds of
pairs already form a closed subrelation. Induction on the first coordinate now
proves existence and uniqueness at every input. The same construction works with
any fixed set of possible values and a step that also reads the input.

Iteration of successor starting at $m$ gives $m+n$. Iteration of addition of $m$
starting at zero gives $mn$. The elementary laws needed here can be checked as
follows. Inducting on the last argument gives $0+n=n$, $S(m)+n=S(m+n)$,
associativity of addition, and cancellation of a common last summand. The first
two identities and another induction give commutativity. Induction in the second
factor gives $(m+n)k=mk+nk$ and $1k=k$, whence also $(Sm)k=mk+k$ and
commutativity of multiplication. Define $m<n$ by $n=m+S(k)$ for some $k$.
Comparing zeros and then cancelling simultaneous successors proves trichotomy by
induction. In particular a number cannot equal itself plus a successor, by
cancellation. Distributing sums in products gives monotonicity for nonnegative
factors.

Use zero as blank and put

$$
J(m,n)=(m+n+1)^2+m.
$$

Both arguments are smaller than the result. For $s=m+n$ all results lie between
$(s+1)^2$ and $(s+1)^2+s$, strictly below $(s+2)^2$. Equality therefore forces
the same sum, then the same first argument and then the same second. Separate in
$\omega$ the least subset containing zero and closed under $J$, by the same
intersection argument. Call it $F$. Induction on $F$ follows by Separation.
Every nonblank sign has unique parts in $F$.

These signs are the interpretation's own signs. We have made no assertion that
each of them is named by a literal of the external proof language.

### 4.2 One set for all the evaluations

Put $U=\mathcal P(F)$. There are sets $N$ of assignments of signs to sign
positions and $V$ of assignments of members of $U$ to predicate positions. They
are the functions $F\to F$ and $F\to U$. At a new binding the blank position
reads the newly supplied value and position $J(h,i)$ reads the old value at $i$.
This also specifies what to do with unused position codes.

For **each internal sign** $s$ we want a term evaluation $N\to F$ and a truth
table contained in $N\times V$. We can construct both tables together.

First work below an arbitrary numerical bound $k$. The graph of all the rows up
to $k$ is bounded by the product of $\omega$ with

$$
F^N\times\mathcal P(N\times V).
$$

Here $F^N$ denotes the functions $N\to F$. At the next input skip a code outside
$F$. For a literal, variable, equality or application of a predicate use its
defining test from §2.1. For each connective use the already recorded answers of
its parts. For a quantifier test all the assignments obtained by adding one sign
or one predicate. All expression parts used in this test have smaller codes.
Give malformed terms and formulas the defaults of §3.1. The new function graph
and the new truth table are obtained by Separation with the preceding table as a
parameter. Appending the row only requires a pair and a union.

Induction gives one such table for every bound. It is unique below its bound by
the same induction. Separate the entries that occur in some such table from the
displayed bound on graphs. This supplies all rows together. The rules for
changing assignments under substitution can be checked the same way. Their rows
are relations on $N\times N$ or $V\times V$. An identity, a skipped slot and a
supplied value use the indicated assignments. A change passed through a binder
uses the relation for its smaller code and puts an identical new value in front
of both assignments.

This construction is uniform even for the comprehension rule. Given the code of
a formula, a sign assignment and a predicate assignment, take the subset of $F$
at which that formula's row says yes with the new input. **One instance of
Separation with the table as a parameter** gives it. There is no appeal to a
different set axiom for each of the interpretation's formula codes.

### 4.3 A missing mark

Use the tests of §3.1 on these tables. Take by Separation the signs in $F$
passing the test for their kind of mark. Ordinary classical reasoning inside the
interpretation allows every predicate in $U$ and needs no double-negation
modification. The same check of the finitely many rules gives closure. For the
particular formula $q$ of §3, unfolding the truth clauses gives exactly the
internal assertion $\neg D(g)$. This unfolding has fixed finite length. It makes
no assumption about the lengths of arbitrary proofs in the interpretation.

Consequently $D(g)$ would give a correct output at $a$ and thus $\neg D(g)$. In
classical logic $\neg D(g)$ supplies some $W\subseteq F$ with $C(W)$ and
$g\notin W$. The set of correct marks need not itself be this last witness. This
proves Lemma 4.

All the uses of Separation in §4 have fixed formulas with parameters. The
induction arguments are likewise a finite list. Only the values of the
parameters, such as $k$ and a proposed formula code, vary. This is why we only
need a finite part of the scheme.

## 5. But what if the two kinds of signs disagree?

We are back in $T$. Suppose the proposed proofs of the translated set axioms are
available. Translate the finite argument of §4. Atoms become their specified
tests, and quantifiers are restricted to descriptions in the domain. The usual
inference steps transfer. For example, universal specialization now requires the
domain premise, and in generalization that premise is discharged. Equality
substitution uses the congruence conditions, extended to formulas by induction
through their connectives and quantifiers. A uniquely specified operation in the
set argument is shorthand for existence with a defining condition, with
uniqueness up to the interpreted equality. We never infer uniqueness of a
description.

This gives, in $T$, descriptions for $F$ and $W$ as in Lemma 4. If parameters
are supplied existentially we work temporarily with witnesses. All the
conditions on the interpreted values in this section are formulas in the
original two sorts, with these parameters.

**Lemma 5.** There is a predicate $U$ of the source language with $C(U)$ and
$\neg U(g)$.

_Proof._ We will read each source sign as an interpreted sign. The chief
difficulty is that there may be no single formula choosing a description for
each interpreted value.

First, one predicate can name any particular finite tuple of signs and
predicates. Give the slots different fixed tags. For a sign slot answer yes at
the tagged sign and nowhere else in that slot. For a predicate slot give the
tagged answers of the predicate. Comprehension gives the name. The tests on it
can quantify over a tuple it encodes. Two decoded tuples agree in their signs
and the answers of their predicates, which suffices for every formula. Use this
convention for names of members of $F$.

### 5.1 Only local tables are needed

Use two predicates to record a table. The first says which source signs are in
it. The second, at $[u,i]$, gives answer $i$ of the name at $u$. Test the
following conditions.

- Every included sign has a name of an interpreted sign.
- If $o$ is included it names the interpreted blank.
- If $[u,v]$ is included then $u$ and $v$ are included and the value at $[u,v]$
  is the interpreted pairing of the values at $u,v$.

Let $R(u,y)$ say some such table includes $u$ with value $y$. The following are
proofs by induction on the source signs, using comprehension on the displayed
conditions. Each use of a table is a quantification over two predicates.

First, in any two tables containing the same sign, its values are equal in the
interpretation. This holds at the blank. At a bracket it follows from the two
equalities for the parts and the uniqueness of pairing.

Second, any two tables can be combined. Keep the whole first table and the rows
of the second at new signs. Both the domain and the new row bits are given by
formulas. Where the domains overlap the preceding argument says that the values
agree, even if the names disagree. Thus all required equations are retained.

Third, every sign occurs in some table. For $o$ a single row suffices. For
$[u,v]$ combine tables for its parts. If necessary, take one name of the paired
value and append this one row. This also proves that whenever $R(u,x)$ and
$R(v,y)$, their respective brackets are related by $R$. These arguments use only
the existence and uniqueness of **values**. They do not require a choice
function for the names.

### 5.2 The rules pass through the relation

Form the predicate

$$
U(u)\quad\Longleftrightarrow\quad
\exists y\,(R(u,y)\land y\in W).
$$

Both the quantification over names and the membership on the right stand for
their translations. If $R(u,y)$, then $U(u)$ is equivalent to $y\in W$ by the
uniqueness just proved. Since the literal $g$ is related to its interpreted
reading, this gives $\neg U(g)$.

For a rule, supply arbitrary source signs at its finitely many slots. Obtain
related interpreted signs one at a time. The mark at each premise is related to
its interpreted reading, since it is a fixed pattern of literals, slots and
brackets. The same holds for the conclusion. Membership of the premises in $U$
therefore gives their membership in $W$. Closure of $W$ puts the conclusion in
$W$, hence in $U$. Repeat for the finite list of rules. This proves $C(U)$.
$\square$

We did not pull back the **truth** of arbitrary formulas. New values for
quantified variables could spoil such an argument. We pulled back closure under
the particular rules of §2.3. We needed no claim that every interpreted sign
came from a source sign.

## 6. The contradiction

_Proof of Theorem 1._ Suppose we have the specified proofs for the finite list
of set axioms used in §4. Lemma 5 gives a derivation in $T$ of the existence of
a closed predicate missing $g$. It no longer mentions the parameters or any
interpreted objects. Thus $T$ proves $\neg D(g)$.

Given $x=\bar a$, substitute in the two occurrences of $x$ in $[b,[x,x]]$. The
literal equations identify the result with $\bar g$. So $T$ proves
$x=\bar a\to q(x)$, contrary to Corollary 3. $\square$

There is a useful way to locate the problem. The proposed set axioms put all the
source predicate assignments into one set of assignments, on their own reading
of the writings. They can then inspect **all** the source inferences at once.
But the result of this inspection passes back to the source as a particular
sentence that no finite source proof can establish.

We have not used Choice, Foundation, Replacement, a well-order of all
predicates, a completed real line or a result proved by assuming ZFC. All
set-theoretic steps in §4 are deductions from the fragment **under test**.
Nothing there is supplied as a premise to an argument for that fragment.

## 7. What can we conclude about the space axioms?

A finite stock of individual labels, finite descriptions on them and a complete
system on those descriptions can all be coded in the two sorts. For example, for
identity of participants one can use
[the regrouping rules](../../space/formalized.md#8-formation-and-domain).
Membership in the relation they generate is expressible by the same
closed-predicate test as in §3. Participation asks for three different labels in
the three supports and for distinct participants. Stability asks for some finite
iteration of a given bracketing rule. There is no variable ranging over a set of
all families of answer systems in these tests.

When these conditions define the admissible systems, a quantifier over them is a
restricted predicate quantifier. A proposed interpretation whose proofs expand
into $T$ therefore faces Theorem 1. This includes proofs using less than full
comprehension if their remaining rules expand into the ones we checked.

This leaves a real specification issue. Giving a mathematical meaning to “every
possible system” need not tell us which steps count as proofs. If a new
inference rule is proposed, we have to examine its justification and whether the
resulting proofs can be translated into $T$. No theorem here rules out every
imaginable reading of informal mathematical reasoning. In particular, treating
every semantic consequence as an available proof would change the question.

### 7.1 What did Lean check?

The [Lean index](../lean/README.md#can-reasoning-about-all-answers-prove-zfc)
distinguishes the following results.

- The formulas, finite proofs and rule patterns are explicit data. Lean verifies
  the fixed question, each clause of the soundness check, and Corollary 3 for
  this concrete list of rules.
- Lean verifies the closure transfer in §5, including construction and
  comparison of the local tables, for abstract alphabets with the stated
  properties. These are theorems about the construction in the checking logic.
- The construction in §4 using arithmetic and the proof transformation in §§5–6
  are written arguments. A later
  [Lean proof of the full conclusion](a_finite_obstruction_to_interpreting_zfc.md)
  uses a different construction. It checks the
  [internal inspection](inspecting_the_proof_rules_from_within.md), the
  [translation](translating_set_axioms.md) and a compactness argument. With
  classical cases explicit in the metatheory it excludes proofs for a single
  finite list even if the interpretation changes with the list.

In particular, the consistency check is not a proof in $T$ of its own
consistency. Nor is the use of full comprehension in our upper bound a
derivation of comprehension from Similarity.
