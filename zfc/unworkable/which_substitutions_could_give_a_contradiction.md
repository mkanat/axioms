# Which Substitutions Could Give a Contradiction?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Can one example stand for every substitution in a proof? We return to the
consistency condition for
[one interpretation of all of ZFC](one_interpretation_on_finite_writings.md). We
reduce it to finite tests. Each quantifier has a designated example. A test asks
that certain substitutions agree with what the example says in one specified
direction. We need only the quantifiers in the axioms being tested. Even a proof
introducing entirely different questions is covered.

We solve the tests whenever no chain of substitutions goes from Infinity to
Power Set or an instance of Separation or Replacement and back. We also solve
some tests with such a return. Each test can be written using just three
possible participants and the requirement that two given participants can form a
Collection.

We have no proof that every test passes. We show that the two-sorted calculus of
writings and predicates cannot prove the consistency condition itself, even for
a certain fixed finite list of set axioms.

## 1. What would finish the earlier construction?

Write $C$ for the following assertion.

> Every finite writing offered as a classical ZFC certificate for falsehood
> fails the
> [checker](checking_a_set_theory_proof.md#4-which-premises-can-we-cite).

Given $C$, the earlier construction supplies **the same** equality and
membership for all the axioms. A decision is retained only when its addition
leaves no refutation. An accepted existential is given a witness. A denied
universal is given a counterexample. Once we have shown that the initial
condition admits no refutation, the proof that this remains so is uniform.
Establishing it initially is exactly the problem.

Consider the statement $\forall x\,B(x)$. Suppose we wish to use one instance
$B(d)$ to give its answer. A yes at $d$ must be respected by every other
substitution. For $\exists x\,B(x)$ it is a no at $d$ that must be respected.
Thus we should try to choose a counterexample when a universal is false, or a
witness when an existential is true.

We will ask for this agreement on **only finitely many substitutions at a
time**. The example is permitted to change from one test to the next. We will
not start by assuming that $B$ has a meaning in a universe of sets.

### 1.1 What we use

Use finite writings, substitution and structural induction. A letter is a
writing. All needed syntax can be written using a blank and ordered brackets,
with distinct tags for different constructors. These are marks in the writing.
For a Collection code write a blank as left and a bracket as right followed by
the two codes in order. Read the result by the
[structural word construction](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list)
on two distinct individuals. Parsing the prefix determines where each code ends.
The bracket of the syntax need never be the Collection of its two entries.

We use the [regrouping rules](../../space/formalized.md#8-formation-and-domain)
without arithmetic. The proof about the checker treats ZFC citations as writings
allowed inside a certificate. Their truth supplies no premise for the proof. We
identify where we use classical reasoning about the tests. We do not use a
choice principle.

## 2. A finite test

Choose a finite list $F$ of closed set axioms, including any particular
instances of the schemes. Use the
[formulas of the checker](checking_a_set_theory_proof.md#4-which-premises-can-we-cite).
Keep classical case splits available to deductions. They need no place on this
list.

### 2.1 Letters for examples

Give each occurrence of a quantifier in $F$ its own label $j$. Even identical
formulas in two axioms can have separate labels. The free letters for our tests
are built as follows.

- There is an initial letter $o$.
- Given a tuple $u$ of letters for all enclosing binders of occurrence $j$, in
  order, we have the letter $d_j(u)$.

Include a place for an enclosing binder even if its variable goes unused. The
label and tuple can be recovered from the letter, and each argument is a proper
subwriting. The same label and tuple always give the same letter. A letter is
only a name. Two letters may receive the same value.

In reading a subformula with its enclosing variables supplied, leave atoms and
falsehood alone. Read each connective on the readings of its parts. At
**either** kind of quantifier $Q_j$ with body $B$ use

$$
|Q_j|_u = |B|_{u,d_j(u)}.
$$

This gives a propositional formula on equality and membership atoms. It
terminates because the formula gets shorter at each descent, even while the
letters get longer.

### 2.2 Which substitutions matter?

A test requires $|A|$ for every axiom $A$ on the list. Add any finite list of
requests. A request gives an occurrence $j$, arguments $u$ and one trial letter
$t$. Require the following implication.

$$
\begin{aligned}
\forall x\,B \quad &\text{requires}\quad |B|_{u,d_j(u)}\to |B|_{u,t},\\
\exists x\,B \quad &\text{requires}\quad |B|_{u,t}\to |B|_{u,d_j(u)}.
\end{aligned}
$$

Only occurrences in $F$ can be requested. The letters may be nested as deeply as
desired, subject to finishing the writing.

For values use ordinary finite lists nested in ordinary finite lists. Keep each
list in dictionary order without repetitions, as in
[the list convention](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list).
Equality is identical writing and membership is being a direct entry. A solution
assigns values to the letters involved so that all requirements give yes. There
is no requirement that a universal be tried at every finite list.

**Theorem 1.** The condition $C$ is equivalent to solvability of every finite
test. From an unsolvable test we obtain a checked certificate of falsehood. In
the other direction a certificate of falsehood yields an unsolvable test using
just its set citations. In particular one need never request a quantifier
introduced only in the middle of the proof.

### 2.3 Why trying finite lists is a finite problem

Draw one place for each letter used. Try all ways of identifying places and all
directions of membership between the resulting distinct places. Keep only
diagrams with no directed cycle, including no loop. Write $i\to j$ when $i$ is
to be a member of $j$. Every assignment of ordinary lists passes this check on
the diagram, since entries are shorter than their lists.

Conversely give each place a different tag, using the singleton of the empty
list, its singleton, and so on. Give a value to a place as soon as all its
incoming neighbors have values. Write the list of those values together with the
empty list and the place's tag. If we were stuck, following unassigned incoming
neighbors would give a cycle.

Every value has at least two entries, so it cannot be a tag or the empty list.
Its only singleton entry is its own tag. Distinct places therefore have distinct
values, and direct membership between the values is exactly the prescribed
diagram. This proves the claim. In particular we can transfer **any** finite
diagram with these properties to ordinary lists while preserving every atomic
answer.

## 3. Turning a failed test into a contradiction

Suppose the finite search failed. We build a deduction in the language of the
checker.

Give the finitely many letters different variable slots. For each distinct pair
$(j,u)$ expanded in the test, take just one temporary assumption

$$
Q_j(u)\ \longleftrightarrow\ B(u,d_j(u)).
$$

Use the original formulas on both sides, with the indicated free variables.
Include the assumptions for the inner expansions too. Induction on a formula now
proves its equivalence to its propositional reading wherever it was expanded.
Thus the set citations yield their readings. Universal specialization and
existential introduction give every requested implication.

### 3.1 Exhausting the atomic answers

In the deduction take classical cases on all equality and membership atoms
between the letters. We can cite the universal closure of each case split and
specialize. Cases violating equivalence or substitution contradict the equality
rules. For each remaining case use the indicated membership edges on the
equality classes.

If there is a cycle, form a set containing exactly its vertices. Start by
pairing the first vertex with itself. To adjoin another, take the union of the
pair of the previous set and the new singleton. Each member of the resulting
nonempty set has a member in that set, contrary to Foundation. Repeated vertices
make no difference to this deduction.

If there is no cycle, §2.3 realizes the case. The failed search therefore
identifies a false requirement. Derive its denial from the case by the truth
tables, contradicting the derivation of that requirement. For instance a false
implication has true antecedent and false consequent. Their two derivations give
the denial by implication introduction. All these steps are finite operations on
formulas and deductions.

### 3.2 Removing all the temporary assumptions

Select a remaining designated letter $d=d_j(u)$ that is a proper subwriting of
no other remaining designated letter. Such a letter exists by finiteness. It
cannot be a parameter of any other remaining assumption, since the parameters
occur properly inside that assumption's designated letter. It is absent from $u$
and from all closed citations.

Here is why we can discharge its assumption. We already have a deduction of
falsehood whenever the equivalence for this $d$ holds. Rename $d$ to a fresh
slot. Put $Q=Q_j(u)$ and take the classical cases on $Q$.

- For an existential, if $Q$ holds, use an actual witness in the fresh slot. If
  $Q$ fails, every candidate fails the body.
- For a universal, if $Q$ holds, every candidate satisfies the body. If $Q$
  fails, use a counterexample. In the classical deduction denial of an
  existential counterexample would give the body at every variable by
  double-negation elimination, proving $Q$.

In the cases allowing any candidate we can use an empty set, supplied by a
citation. In every case the equivalence holds and the contradiction follows
without the assumption. This is ordinary elimination of an existential with a
fresh slot. The
[renaming argument](one_interpretation_on_finite_writings.md#2-a-finite-request)
allows us to replace the old variable throughout the deduction. Repeat, and
close any spare slots using the same empty set.

The extra set citations used here are among Empty Set, Pairing, Union and
Foundation. We have constructed a proof from available citations, so the
[checker theorem](checking_a_set_theory_proof.md#4-which-premises-can-we-cite)
gives the required certificate. In particular, if $C$ holds, the finite search
succeeds.

## 4. Why the proof's other formulas can be omitted

Suppose we are given a deduction of falsehood. Take its set citations for $F$.
If there are none we may add Empty Set. A difficulty remains. The deduction
might introduce complicated quantified formulas at which we have allowed no
requests.

We give a direct way around this problem. It is useful because it works with the
two immediate parts of each formula, whatever the depth of the deduction. It
also explains the importance of retaining an answer when the same question
occurs elsewhere.

### 4.1 Conditions

A condition $c$ is a propositional formula on the atoms of letters. Write

$$
c\Rightarrow_f b
$$

when we have a finite test on $F$ such that every solution satisfying $c$
satisfies $b$. Include any additional letters of $c,b$ when trying assignments,
with no extra requirements on their values. Enlarging the test preserves this
assertion. We can put together finitely many such implications by joining their
lists of requests. In particular we have composition, strengthening of
conditions and every valid propositional inference. A test for
$c\Rightarrow_f\bot$ excludes $c$.

Write $c\Vdash A$ for the following assertion about an arbitrary formula whose
free variables have received letters. A strengthening of $c$ means $c$ conjoined
with another condition. Allow any finite repetition, including none.

- For an atom or falsehood use $c\Rightarrow_f A$.
- For a conjunction require both assertions.
- For $A\to B$ require that every strengthening forcing $A$ forces $B$.
- For $\forall x\,A(x)$ require $c\Vdash A(t)$ for each letter $t$.
- For $A\lor B$ require every strengthening forcing both $\neg A$ and $\neg B$
  to force falsehood.
- For $\exists x\,A(x)$ require every strengthening forcing $\neg A(t)$ for
  every letter $t$ to force falsehood.

Here forcing $\neg A$ means that every further strengthening forcing $A$ forces
falsehood. Thus the last two clauses refer only to the forcing of their
immediate parts and falsehood. The definitions expand over the finite formula
under discussion.

### 4.2 Checking the rules

Forcing persists under strengthening. Forcing falsehood gives every formula, by
induction. Also, forcing $\neg\neg A$ gives forcing $A$.

For the last assertion, an equivalent hypothesis is that every strengthening
forcing $\neg A$ forces falsehood. For an atom strengthen by its propositional
denial. This forces its negation, so we obtain a test excluding that
strengthening. The same test forces the atom at the original condition. This
also works for falsehood.

For each conjunct, a strengthening forcing its negation would force the negation
of the conjunction. Apply the induction hypothesis for that conjunct. Likewise
for every instance of a universal. For an implication, at a strengthening
forcing the antecedent, a further strengthening forcing the denial of the
consequent would force the denial of the implication. Apply the induction
hypothesis for the consequent. For a disjunction, forcing both denials forces
denial of the disjunction by its very clause. The same applies to all the
denials for an existential. This proves the assertion.

If a deduction gives $h\vdash A$, forcing $h$ gives forcing $A$ at every
assignment of letters. Induct on the
[deduction rules](../lean/ReasonZFC/Diagrams/MembershipDeductions.lean).
Conjunction and implication use their clauses and persistence. Introduction of a
disjunction or existential supplies a part or an instance, contradicting the
corresponding denial. In elimination, suppose a strengthening forces the denial
of the desired conclusion. The subsidiary deductions then force denial of each
alternative or each instance there. We get falsehood, and the double-negation
argument gives the conclusion.

Universal introduction uses the subsidiary deduction with any letter in the
fresh slot. Its premise is unchanged. Specialization uses the given letter. That
supplying a slot agrees with evaluating at the extended assignment follows by
induction on the formula, keeping the new slot when passing a binder. The
equality and membership rules hold on every list assignment, and the finite
tests for their premises can be joined. Finally $A\lor\neg A$ is forced, since
forcing both $\neg A$ and $\neg\neg A$ gives falsehood. This handles all the
classical citations, regardless of their formulas.

### 4.3 At an axiom, the example suffices

For each occurrence $A$ in $F$, with any supplied arguments, we claim

$$
c\Vdash A\quad\Longleftrightarrow\quad c\Rightarrow_f |A|.
$$

Induct through that occurrence. Atoms and conjunctions follow at once. For
implication, strengthen by the reading of the antecedent. This forces the
antecedent, so forcing the implication supplies a finite test giving the
consequent there. That test gives the propositional implication at $c$.
Conversely join a test giving the implication with the test supplied by any
forced antecedent. This argument also handles negation of any part for which we
have the claim.

For a disjunction strengthen by the denial of its propositional reading. This
forces both negations. If the disjunction is forced, we get a finite test
excluding the strengthening, as required. Conversely a test giving the reading
contradicts the two forced negations at any strengthening, by joining the three
tests.

For a universal take the instance at the designated letter. Its test is exactly
the required one. Conversely a test giving that instance can be joined with the
single request for any given $t$ to give the instance at $t$.

For an existential put $b=|B|_{u,d_j(u)}$. At the strengthening $c\land\neg b$,
each trial $t$ has its own request $|B|_{u,t}\to b$. This forces the negation of
that instance there. If the existential is forced we get one finite test
excluding $c\land\neg b$. Conversely a test giving $b$ forces the designated
instance, hence the existential.

This proves the claim. The empty condition, written $\bot\to\bot$, therefore
forces each cited set axiom by its reading. It forces all the classical
citations too. The supposed deduction now supplies a finite test excluding the
empty condition. That is an unsolvable test, proving Theorem 1.

Notice the order of operations in the existential step. We supplied a method for
any particular trial letter. We never put the requests for all letters into one
finite test. These arguments use classical cases inside the certificates and
truth tables on finite data. No decision about the existence of an arbitrary
proof is needed.

## 5. When different interpretations can work together

Here is a class of tests we can solve, even when every kind of set axiom occurs.
This section uses classical reasoning about each of the finitely many formulas
at hand.

### 5.1 Two ways to read a letter

Use the two sorts of lists in
[Repeating Collections Without Arithmetic, §7](../support/repeating_collections_without_arithmetic.md#7-giving-the-pair-as-much-writing-as-it-needs).

- In the first interpretation every list at every depth is ordinary. Take
  equality and membership as in §2.2.
- In the second interpretation allow the special flag. Begin with the empty list
  $e$, then repeatedly write the ordinary list of all earlier terms of this
  sequence. Call the terms marks. A special list includes every mark as well as
  its explicit entries. Omit marks from its explicit entries. Again use identity
  of canonical writings for equality.

The first satisfies every set citation except Infinity. Here are the checks.
Extensionality follows by sorting. We have the empty list, the list of any pair
and the merged entries of the members of a list. For Foundation take a shortest
member. For Power Set list all sublists. For Separation take cases on the given
formula at each entry. For Replacement take the unique outputs in turn and list
them, dropping duplicates. For Choice take the first entry of each nonempty
member and list the ordered pairs as in the
[choice graph check](../support/repeating_collections_without_arithmetic.md#73-checking-the-axioms-together).
Infinity would require all marks, which grow past any finite writing.

The second satisfies every fixed axiom except Power Set by the same paper's
[joint check](../support/repeating_collections_without_arithmetic.md#73-checking-the-axioms-together).
We will make no general demand on its interpretation of the two schemes. In
particular the special list with no explicit entries witnesses Infinity.

We can move any finite tuple from either interpretation to the other preserving
all equality and membership answers within the tuple. Going to the second, keep
the ordinary writings. Coming back, use §2.3. The diagram has no cycle. Along
membership toward a member either we pass to a shorter explicit entry or we
enter the sequence of marks. From a mark every further member is an earlier
mark.

The transfer only promises the atomic answers on the tuple. That is enough to
keep every previously settled propositional reading correct.

### 5.2 Following the letters

Draw one vertex for each cited set axiom on $F$. Keep each occurrence of a
scheme instance separate. A letter $d_j(u)$ comes from the axiom in which $j$
occurs. For every request at an occurrence in axiom $D$, look at the supplied
letters in the tuple $u$ and the trial $t$. For each one coming from $A$, draw
an arrow $A\to D$. Ignore $o$.

Only the outer constructor of a supplied letter matters here. If we are given
$d_j(u)$ as an argument, we use its value. We have no obligation to evaluate the
quantifier at $j$ unless a reading calls for that evaluation. Whenever a reading
does call for a designated example, all the enclosing arguments are either
supplied letters or examples generated within that same axiom.

**Theorem 2.** A test has a solution unless Infinity and at least one of Power
Set, a Separation instance or a Replacement instance can reach one another by
arrows.

_Proof._ Group vertices that reach each other, allowing a path of no steps.
Treat the groups in an order in which every arrow between groups goes forward.
To find a first group, follow incoming arrows from other groups until there are
none. A repetition would have put those groups together. Proceed on the
remaining groups.

Under the stated absence of mutual reachability, use the second interpretation
for a group containing Infinity and the first for the other groups. Each group
has all its citations true there. Keep the values of the letters already
treated, transferring their finite diagram whenever we switch. Give $o$ an
initial value, for instance $e$.

For precision, collect all letters used by the readings of all axioms and
requests, including the arguments of every designation. Record each call for a
designated example, even if the quantified variable is unused. An earlier group
cannot already have needed a value from a later group. An occurrence generated
internally belongs to its own group, and an outside letter used as an argument
gives an arrow.

Within the current group give values to its letters in order of proper
subwriting, earlier parts first. At a call for $d_j(u)$ the parameters have
values. For an existential use a witness if it holds. For a universal use a
counterexample if it fails. In the remaining cases take the empty list. Give a
letter never called for as a designation any value if it is needed as an
argument. The list of calls is known before doing this. A repeated call has the
same parameters and formula. A finite succession of existential eliminations
supplies the tuple of values. For a given list of citations only their
subformulas need be considered. We can expand the ordinary truth clauses
separately for each such formula.

Now induction on the parts actually read proves that every reading in this group
agrees with the truth of its formula at the given parameters in this
interpretation. In particular the designated example gets the quantifier right.
Every requested implication follows, and the citations hold. We will preserve
their readings on every subsequent transfer, even though the truth of the
original quantified formulas may change.

Finally transfer to ordinary lists. This supplies a solution. $\square$

For example, a request can ask Power Set to take the witness of Infinity as its
input. That arrow alone causes no difficulty. The earlier tests of Infinity have
used only a finite diagram, which we can preserve on the way to the first
interpretation. The issue is what happens when that interpretation must supply
an example back to Infinity.

### 5.3 A return we can handle

Take one citation of Infinity and write $w$ for its outer designated letter. The
[actual formula](../lean/ReasonZFC/Diagrams/SetSentences.lean) requires an empty
member and has a universal part

$$
D(w)=\forall x\,
  (x\in w\to\exists y\,(y\in w\land\operatorname{After}(y,x))).
$$

Here $\operatorname{After}(y,x)$ says that the members of $y$ are exactly $x$
and the members of $x$. Take the Power Set axiom. Request its outer universal at
$w$. Let $p$ be the designated power set at that input. Request $D(w)$ at $p$.
There are now arrows both ways.

We can solve this test with **arbitrarily many additional requests in Power
Set**. In ordinary lists give $w$ the list $\{e\}$. Make all the Power Set
designations according to truth as in §5.2. In particular

$$
p=\{e,\{e\}\}.
$$

Use $e$ for the required empty member. Use $w$ itself for the designated trial
of $D(w)$. Both $w$ and $p$ are outside $w$, so the implication succeeds at
both. All quantifiers inside the implication may be read using actual truth in
ordinary lists. The special values for $w$ and the designated trial of $D(w)$
can be given first, even if the extra Power Set requests mention them.

This solution does not give a finite inductive set. A further trial of $D(w)$ at
the letter designated for its empty member would expose the failure. That letter
has value $e$, whose successor is missing from $w$. Here the inner quantifiers
still use actual truth in ordinary lists.

### 5.4 Can we always use a longer initial list?

Try taking $w$ to be a longer nonempty prefix of the marks, with all quantifiers
other than the outer Infinity quantifier and $D(w)$ read by actual truth in
ordinary lists. Now $D(w)$ needs to avoid just one trial, the last included
mark. The proof of the successor condition works for every earlier one.

A fixed pair of requests can find the missing case regardless of the length. Use
this formula with parameter $a$.

$$
L(a)=\exists z\,\big(z\in a\land
                \forall v\,(v\in a\to(v\in z\lor v=z))\big).
$$

To make it available, take a Separation instance whose test on the candidate
member $r$ is $(r=r)\land L(a)$, and close the parameter universally. Choose one
occurrence of $L$ in the expanded formula. There supply $w$ for $a$ and $o$ for
any unused enclosing arguments. Write $\ell$ for its designated letter. Include
a request at this occurrence, say with trial $o$, and request $D(w)$ at $\ell$.

For every such prefix, $L(w)$ has exactly the last mark as witness. The proposed
strategy must therefore give $\ell$ that value. Its successor is missing from
$w$. The trial of $D(w)$ now fails, whereas the Infinity reading requires $D(w)$
to succeed.

This refutes the strategy, without refuting the test. For instance use the
second interpretation of §5.1, with $w$ the list of all marks. The particular
Separation instance holds for every input there. Its test either keeps the
entire input or keeps nothing. The witness policy of §5.2 in that single
interpretation solves the test.

## 6. Just two participants at a time

We can make the local question particularly simple. Given two distinct
individuals $A,B$, permit three values at each place in a drawing,

$$
A,\quad B,\quad M=(A,B).
$$

For each drawn edge require that its two values can form a Collection. The
values are distinct by their supports, so this just tests inequality. With
another individual $D$ the same requirement says that $D$ may compare the values
by Similarity. Any two distinct values in the list can supply representatives
$A,B$ in some order, and $D$ represents itself. Identical values violate
[Participation](../../space/space_from_reason_alone.md#28-participation). We use
the permission to ask the question. We need no particular answer.

**Theorem 3.** For each $F$ we can specify one drawing by finite instructions.
The condition $C$ holds exactly when, for every $F$, every finite selection of
edges in its drawing can be met.

### 6.1 What to put in the drawing

For all letters allow bits for equality and membership. Ask for the equivalence
laws, substitution in membership and exclusion of each finite cycle of
membership, including loops. Include the propositional readings of the axioms
and all the possible requests of §2.2.

If every finite test has a solution, every finite selection of these conditions
does too. Include the selected requests in a test and give any further letters
the empty list. Conversely for a given test include all the atomic laws on its
finite list of letters. For the cycles it suffices to forbid the ones on lists
without repetitions. A cycle on the equality classes would give one of these by
choosing representatives and using substitution. Section 2.3 now gives a
solution of the test.

### 6.2 Drawing the bits

Use three mutually adjacent places called true, false and spare. Each bit has
two adjacent places for itself and its negation. Join both to spare. Their
values have to be true and false in some order.

Use a bit for the result at each connective. Prohibit each wrong row of its
truth table by one disjunction saying at least one entry differs from that row.
Require the final bit to be true. This uses clauses with at most three literals,
since each table has at most two inputs and an output. Use a binary writing of
longer formulas first. Repeat literals to fill short clauses. Give all private
places distinct addresses using the condition and the position of the operation
inside it.

To require that three bits $x,y,z$ do not all agree, make a new triangle and
join its places respectively to $x,y,z$. If all agree, the triangle has only two
values available. If they disagree, put true opposite one false, false opposite
one true and spare at the remaining place. Call this requirement $N(x,y,z)$.

For a clause $x\lor y\lor z$ use a fresh bit $s$ and require

$$
N(x,y,s),\qquad N(\neg s,z,\mathrm{false}).
$$

When $x,y$ are both false, $s$ must be true and $z$ must be true. Otherwise $s$
can be false and both requirements hold. This proves the clause test.

Any finite selection of edges involves only finitely many conditions. Complete
their drawings and use a solution of those conditions. Conversely the complete
drawings of finitely many conditions are finite and enforce those conditions.
This proves Theorem 3.

### 6.3 What does repetition preserve?

Consider four places each joined to every other. Each individual edge can be
met. Even if we unfold the drawing into a tree of walks starting at one place,
every finite part of that tree can be met just by alternating $A$ and $B$ as we
descend. But the original drawing would require four distinct values.

What was lost? Two walks ending at the same place must return the same value.
The unfolding gave them separate opportunities to answer. This small drawing
illustrates a danger in a proposed proof. It supplies no failed test for ZFC. A
proof for our particular drawings must exploit their restrictions, such as the
source of the substitutions in §5.

## 7. Can the calculus of writings prove the consistency condition?

There is a potential way around the earlier
[finite obstruction](a_finite_obstruction_to_interpreting_zfc.md). Instead of
proving an interpretation inside the calculus, only try to prove that a finite
checker always rejects certificates of falsehood. The distinction between
interpreting membership and checking a finite proof makes this a separate
question.

Let $T$ be the
[two-sorted calculus](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read).
It grants classical reasoning, induction on writings and comprehension for every
formula on writings and predicates on writings. For a fixed list $F$ write $C_F$
for rejection of every certificate of falsehood whose set citations come from
$F$. Allow all the usual classical case splits. Use the same checker, with a
further check at the citation leaves against the fixed list. In particular $C$
implies $C_F$ by dropping that additional check.

**Theorem 4.** There is a fixed finite $F$ taken from Extensionality, Empty Set,
Pairing, Union, Infinity, Power Set and instances of Separation for which $T$
has no proof of $C_F$. Consequently it has no proof of $C$.

This is a result about particular rules of proof. We use the earlier
obstruction's classical argument about those rules. We detail the additional
steps, since merely saying that the earlier interpretation is available in the
reasoning _about_ $T$ would not suffice here.

### 7.1 The model used to test the rules

Use the
[model $M$ of $T$](a_model_for_the_proof_rules.md#1-why-construct-another-model)
from the earlier work. We need the following facts.

- Every theorem of $T$ holds in $M$. It satisfies comprehension with parameters
  and induction for all its predicates. Its blank differs from every bracket and
  bracketing is injective in the ordered pair of arguments.
- For some fixed $F$ as in the theorem there is no interpretation in $M$ with
  formulas for valid names, equality and membership that satisfies $F$ and
  substitution. We need just the case of one writing slot for each name. This is
  the `NoReading` conclusion of
  [`Approximation.readings`](../lean/ReasonZFC/Diagrams/FiniteInterpretations.lean)
  in the
  [earlier obstruction](a_finite_obstruction_to_interpreting_zfc.md#42-reaching-a-presented-structure).
  Include Empty Set, Extensionality, Pairing and Union by enlarging $F$ if
  necessary.

The earlier obstruction concerns only the syntax and proof rules of the
calculus. Its set deductions are under the hypothesis being tested. We need no
numerical account of Collection identity or semantics of Similarity for either
fact.

### 7.2 A finite failure that the checker can see

In this section only, permit **cycles** in the assignments of §2.3. The
assignment now consists of bits for equality and membership with the equivalence
and substitution laws. We can still turn failure of this easier test into an
accepted contradiction from $F$. In §3.1 we simply omit the cycle argument.
Every case respecting equivalence and substitution is itself an allowed
assignment. Thus we need no Foundation citation.

Suppose $M$ satisfies $C_F$. Then every such finite test **in $M$** must have an
assignment in $M$. Here are details about carrying out the argument internally.

Write lists by blank and head-tail brackets. All predicates used to recognize
the syntax or check a deduction can be given by finite recursions. To express a
recursion, use a predicate on bracketed input-output pairs and require
membership in every predicate closed under its initial and step clauses. This
relation satisfies the clauses. Every entry has a last clause, since the entries
obtained by one application to the relation already form a closed predicate.
Induction on the writing gives totality and uniqueness for deterministic
recursion on its parts, using a failure value for malformed syntax. Additional
arguments can be carried through the clauses, and induction can quantify over
their values. Lists admit the same operations. This expresses the checker using
its constructor rules, including the tests for closed citations and supplied
variable slots.

For the conversion in §3 we need only the following manipulations.

1. The formulas in $F$ are fixed. Substitute the supplied letters and list the
   equivalences and atomic questions in the finite expansions. Induction on
   lists joins the results. Repeated occurrences use the same slot by lookup in
   the accumulated letter list.
2. Split on the next atom in the list. An assignment failing an equivalence or
   substitution rule gives its indicated deduction from the atomic decisions.
   Otherwise failure specifies a false requirement. Induction through its truth
   table gives a deduction of its denial from the decisions. At each return from
   a split, disjunction elimination combines the two deductions with the
   specialized case citation. Thus induction on the list of undecided atoms
   proves that failure at every completion gives a deduction from the current
   decisions.
3. Order the designated letters with proper subwritings first. For example,
   visit both children before a bracket in the list of all their writings and
   keep first occurrences. A proper subwriting precedes the first occurrence of
   its parent by this traversal. Work back down the list as in §3.2. Each step
   renames slots in a deduction and attaches the given quantifier rules and
   classical citations. Induction on the deduction verifies renaming, lifting
   the slot map through each binder. Induction on the remaining list removes all
   the assumptions.
4. Keep citations in a list, joining two lists by conjunction and taking their
   projections when combining deductions. Writing out the last rule and its
   immediate deductions gives accepted instructions by induction on the proof
   tree. The checks are precisely those of
   [the certificate reader](checking_a_set_theory_proof.md#3-what-counts-as-a-correct-deduction).

In these inductions we require that the resulting writing passes the specified
syntactic checks. We never infer that everything $M$ calls a deduction has a
true conclusion. Thus the proof of correctness is internal to $M$, even at
lengths that we cannot supply as literal writings.

### 7.3 Completing the atomic answers inside the model

We continue the argument in $M$. Use as requirements the readings of $F$, the
requests and the atomic equivalence and substitution laws. By §7.2 every finite
list of requirements can be satisfied. Indeed take the test with all its
requests, include any other letters mentioned, and enforce the atomic laws on
that list. Extra letters can also be assigned by repeating the value of an old
letter, using $o$ if needed.

A finite list of atomic decisions is **safe** if for every finite list of
requirements there is a finite assignment satisfying those requirements and
decisions. The only free variables of this formula are writings. Its recursion
tests may quantify over predicates. At a safe list take the next atom positively
if that keeps safety, negatively otherwise. If both failed, the two lists
witnessing their failures could be joined, contradicting safety. This uses
classical cases in $M$. No decision algorithm for safety is asserted.

To reach all atoms, start with the list consisting of the blank writing. Retain
every entry and append all ordered brackets of entries of that list. At each
round process the entries as proposed codes of atoms, ignoring malformed codes
and retaining previous decisions. The operation is deterministic. Express a
reached state by a finite list of states checked from the start. Induction
proves that each such state is safe and admits a next state. Any two runs agree
as far as both go, by comparing their finite lists from the common beginning.

Every writing is reached by induction on writings. The two parts of a bracket
occur in two runs, so the longer run includes both and the next round includes
their bracket. The predicate saying that a positive decision on an atom occurs
in some run is therefore total as a yes or no answer, with a negative decision
somewhere for every no. Comprehension supplies this predicate in $M$. For any
one requirement, collect the decisions on its atoms in a common run by induction
on their list. Safety with the singleton list of that requirement proves that
the decisions satisfy it.

### 7.4 Returning to the fixed formulas

Now from outside $M$ give the set language a structure on the letters recognized
by $M$. Use the completed equality and membership bits. The atomic laws give
substitution and an equivalence. We can work with related names throughout.
There is no need to form a set of equivalence classes.

For each of the **fixed formulas** of $F$, at every assignment of letters in
$M$, its ordinary truth in this structure agrees with its reading. This is
external induction on that formula. For a universal, the reading gives every
instance by the request at each letter, and all instances include the designated
one. For an existential, the designated instance suffices and any instance
implies the reading by its request. The other clauses follow immediately. The
letters in the assignments may be arbitrary elements of the indicated domain in
$M$. We have used no external induction on their lengths.

Consequently the structure satisfies $F$. Use one writing slot for a name. The
formula recognizing a letter gives validity, with $o$ available. The completed
answers give formulas for equality and membership, using the decision predicate
as a parameter. The atomic laws give substitution. This is precisely an
interpretation excluded by §7.1.

It follows that $M$ does not satisfy $C_F$. By soundness in $M$ there is no $T$
proof of $C_F$, proving Theorem 4. In particular it would not help to grant a
$T$ proof of the solvability of all the tests in Theorem 1. Their assignments
also satisfy the easier tests allowing cycles, so §7.3 would apply directly.

### 7.5 Is there a contradiction certificate?

The result says that **$M$ regards some writing as such a certificate**. This
argument produces no actual certificate. If $C$ holds, this writing must differ
from every literal finished writing. A computation on any particular literal can
be followed in $M$ through its finitely many defining equations, with the same
result.

This gives an example closely related to substitution at arbitrary depth. Every
writing in $M$ is blank or a bracket, by induction in $M$. If a writing is
different from every literal, it must be a bracket with at least one part
different from every literal. Otherwise the bracket of the two literals would be
a literal for the whole. We can repeat this argument to any depth we specify
from outside. We have made no choice of a completed infinite path.

The property of being equal to some external literal cannot then be expressed by
a predicate of $M$. It holds at the blank and passes from both children to their
bracket. Induction in $M$ would make it hold everywhere. This explains how the
model can satisfy the induction and substitution rules throughout and still give
a different answer to a question about **all** writings.

### 7.6 Allowing families of families

There is a related conditional result for the
[higher-type calculus $H$](proofs_with_families_at_every_finite_level.md#11-the-calculus-h).
That calculus allows predicates at every fixed finite type level. Its
[finite obstruction](proofs_with_families_at_every_finite_level.md#12-the-test)
constructs a proof of falsehood in $H$ from proofs in $H$ of a particular finite
interpretation. Again include Empty Set, Pairing and Union in that finite list.

An $H$ proof of $C$ would supply such proofs. Use the ground codes and
[recursions of $H$](proofs_with_families_at_every_finite_level.md#21-finite-calculations)
for the finite checks in §7.2. Use a ground predicate for finite runs, with the
safety formula of §7.3 in the step test. Induction applies to formulas with that
test and comprehension gives the positive decisions. The fixed list requires
only finitely many applications of the argument in §7.4, now giving deductions
in $H$ for the translations with ground codes as names. Validity is just the
letter test, and the completed bits give the two atomic formulas. Thus a proof
of $C$ in $H$ would give a proof of falsehood in $H$. For this conclusion we
have not presumed that $H$ is consistent.

## 8. What would remain to prove?

There is now a precise version of the proposal to settle the question using only
pairs of participants. It suffices to assign the values $A,B,(A,B)$ consistently
on every finite piece of the particular drawings of §6. In testing this it
suffices to consider lists with the mutual dependence identified in §5. We can
change the assignment for a larger test. The demand is that repeated occurrences
**within one test** agree.

A proof of this assertion for all the drawings would give $C$ and so return us
to the common interpretation. The finite searches and the transfers in §5 do not
give that proof. Section 7 shows why the earlier change of objective from
membership to certificates does not by itself avoid the limitation of the
specified proof rules.

The space paper permits reasoning about all finished expressions and all lawful
completions. It gives no exhaustive calculus of inferences for such reasoning.
Theorem 4 concerns proofs expressible in $T$. It does not exclude every possible
account of that permission.

The new reductions and the connection to the earlier obstruction are written
arguments. The linked Lean checks of the earlier results do not verify these new
steps.
