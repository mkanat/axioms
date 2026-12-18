# One Representative of Each Answer Pattern

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose we can tell any two objects of interest apart by asking questions from
one common supply. Can we put all those objects in one set? If some objects are
indistinguishable by our questions, could we keep just one object giving each
pattern of answers?

With Extensionality, Infinity and Foundation, the first request gives exactly
ZF. Allowing indistinguishable objects and asking for at least one of each kind
still gives ZF. Asking for exactly one gives ZFC. We give first-order proofs in
both directions. In particular we explain how to find a set of candidates even
when the questions range over respondents of arbitrarily great complexity.

These equivalences give a target for a derivation from the space axioms. We do
not assume any of the requests as an additional law of Collections.

## 1. Which part is a question about proof?

Suppose each possible pattern can be given by a complete system of Similarity
answers on three individuals. This gives an opportunity to reason about a
pattern even if the Observer will never finish reading all its bits.

Now consider two claims.

1. For every proposed object, we can say in a proof which questions it answers
   yes.
2. There is a single set containing a representative of every answer pattern
   that occurs.

The first lets us compare two proposed objects by reasoning about _all_ the
questions. Even when we can do this, the second needs justification. We will
measure what follows if we can supply it. The argument concerns proof
throughout. We impose no finite reading procedure on membership.

Use one proposed interpretation of sets with equality and membership. Equality
allows substitution. A question can be any formula $R(t,x)$ in this language,
with parameters. The index is $t$, the respondent is $x$, and yes means that the
formula holds. These questions can themselves express facts about entire
families of sets.

This generality is deliberate. A Similarity question on three Collections is a
much more specific relation. The space paper's
[Separation of individuals](../../space/space_from_reason_alone.md#32-separation)
does not say that an arbitrary formula can be asked as a Similarity question.

## 2. One scheme with three strengths

Given a set $a$, permit the following indices.

$$
Q_a(t)\quad\longleftrightarrow\quad
t=a\ \lor\ t\in a\ \lor\ \exists s\in a\ (t\in s).
$$

We can ask about $a$, its members, or their members. This is a formula. At this
stage we have no need of a set collecting those indices. The extra index $a$
will let even an empty subset say yes to something.

An object is **active** if it answers yes at a permitted index. Two objects
**agree** if they give the same answers throughout.

$$
\begin{aligned}
A(x)&\quad\longleftrightarrow\quad\exists t\,(Q_a(t)\land R(t,x)),\\
x\equiv y&\quad\longleftrightarrow\quad
\forall t\,(Q_a(t)\to(R(t,x)\leftrightarrow R(t,y))).
\end{aligned}
$$

An answer pattern here means just these answers. We have introduced no object
for a pattern and no variable ranging over arbitrary families. An active
respondent can be any set in the proposed interpretation. We are given no set of
all active respondents.

Consider the following three requests, each for every formula $R$. Bind $a$ and
the other parameters universally.

- **Distinguished respondents.** Suppose any two active respondents that agree
  are equal. Require a set of exactly the active respondents.
- **Coverage.** Without the supposition, require a set $b$ such that every
  member of $b$ is active and every active respondent agrees with some member of
  $b$.
- **One representative.** Require coverage and, in the same $b$, require any two
  members that agree to be equal.

Coverage implies the first request. For an active $x$ its representative then
equals $x$, so $x$ belongs to $b$. The last request implies coverage.

**Theorem 1.** In classical first-order logic, start with Extensionality,
Infinity and Foundation as in the
[set language](../lean/ReasonZFC/Diagrams/SetSentences.lean).

| Additional scheme         | Resulting theory |
| ------------------------- | ---------------- |
| Distinguished respondents | ZF               |
| Coverage                  | ZF               |
| One representative        | ZFC              |

Here equality of theories means that each side proves all the axioms of the
other. We use the
[checker’s conventions](checking_a_set_theory_proof.md#4-which-premises-can-we-cite)
for Separation, Replacement and the choice function axiom. Everything below
involving a set operation is a deduction at a stage where that operation has
been justified. In particular the argument _from_ the schemes will use no set
theory obtained in the converse direction.

## 3. What distinguishability alone gives us

Work with the first request. For each application we give a single formula and
check the distinguishing condition.

### 3.1 Empty Set, Pairing and Union

The constantly false question gives an empty set. Infinity also gives an
inductive set $a$ containing an empty $e$ and a successor $s$ of $e$. They
differ since $e\in s$ and $e\notin e$.

For arbitrary $u,v$ take

$$
R(t,x)\quad\longleftrightarrow\quad
(t=e\land x=u)\lor(t=s\land x=v).
$$

The active respondents are precisely $u,v$. If two active respondents agree, any
yes of the first is a yes of the second and fixes the same respondent. This
gives Pairing, including $u=v$.

For the union of an arbitrary $a$ take

$$
R(t,x)\quad\longleftrightarrow\quad t=x\land\exists s\in a\ (t\in s).
$$

The third part of $Q_a$ permits every required question. A yes identifies the
respondent. The active respondents are exactly the members of members of $a$,
giving Union.

### 3.2 Separation and Replacement

For Separation on $a$ use

$$
R(t,x)\quad\longleftrightarrow\quad t\in a\land t=x\land\varphi(t).
$$

A yes again identifies the respondent. The result keeps exactly the members of
$a$ satisfying $\varphi$.

For Replacement let $\psi(t,x)$ have at most one output $x$ for each $t\in a$.
Use $R(t,x)$ meaning $t\in a\land\psi(t,x)$. A common yes at $t$ forces the two
outputs to agree by uniqueness there. This supplies the entire image even when
some inputs have no output. It gives the
[partial form of Replacement](one_scheme_for_separation_and_replacement.md).

### 3.3 Power Set

We have singletons. Foundation applied to the singleton of $a$ gives
$a\notin a$. Use

$$
R(t,x)\quad\longleftrightarrow\quad
(\forall u\in x\ (u\in a))\land(t=a\lor t\in x).
$$

Every subset of $a$ answers yes at $a$. No other respondent is active. For
$t\in a$ the question recovers membership in $x$ since $t\ne a$. Thus agreement
gives the same members, by the subset condition in both directions.
Extensionality gives equality. The requested set is the power set of $a$.

There is even a way to carry out this step without Foundation. By §3.2 take
$d=\{t\in a\mid t\notin t\}$. If $d\in a$ then
$d\in d\leftrightarrow d\notin d$, which gives a contradiction. Use
$Q_{a\cup\{d\}}$ and replace $t=a$ in the displayed test by $t=d$, keeping the
subset condition on the original $a$. Now $d$ supplies the extra yes and lies
outside $a$ as required.

This illustrates a difference between questions. In §3.2 a single yes identifies
the respondent. Here every active respondent gives the same yes at $a$. We can
need the whole comparison to infer equality.

## 4. Where Choice enters

Suppose now we can demand one representative. Let $a$ be a set of nonempty sets.
With ordered pairs written as $\langle t,y\rangle=\{\{t\},\{t,y\}\}$, use

$$
R(t,x)\quad\longleftrightarrow\quad
t\in a\land\exists y\in t\ (x=\langle t,y\rangle).
$$

These pairs are available by §3.1. The first component is the unique element
common to all members of the pair. The union then recovers the two entries
together, determining the second as well. More explicitly, if $\{t,y\}=\{t,z\}$,
then $y=z$ or $y=t$. In the latter case $z=t$ also.

Every active pair answers yes just at its first component. For each $t\in a$
take any witness of its nonemptiness in the proof about this one $t$. Its pair
is active, so coverage puts some pair with first component $t$ in $b$. Two such
pairs in $b$ agree and hence are equal. The set $b$ itself is a choice function
on $a$. We used no simultaneous selection of the witnesses of nonemptiness.

For instance if $t=\{u,v\}$ with $u\ne v$, the two pairs
$\langle t,u\rangle,\langle t,v\rangle$ pass exactly the same tests. Coverage
could keep them both. The extra requirement makes the output single valued.

The deductions in §§3–4 also work without a general rule of classical cases.
With the last scheme the choice graph, Separation and Pairing then give cases on
arbitrary set formulas by the
[two-set argument](choosing_from_two_sets.md#2-hiding-a-question-in-two-sets).

## 5. The converse when no set of candidates is given

Now reason conditionally **from ZF** to test how strong the requests are. No
existence proved in this section is a premise for §§3–4.

Union and Pairing give a set $I$ of exactly the permitted indices. By Power Set
and Separation form

$$
S=\{p\in\mathcal P(I)\mid
  \exists x\,(A(x)\land\forall t\in I\ (t\in p\leftrightarrow R(t,x)))\}.
$$

Each active $x$ gives such a $p$ by Separation on $I$. If the respondents are
distinguished, each $p\in S$ determines exactly one $x$. Replacement in this
**reverse** direction gives the set of all active respondents. This proves the
first converse.

When several respondents agree, it is tempting to say "for each $p$ take the set
of all the respondents giving $p$." A question that is always answered yes could
make this the set of all sets. Even the choice function axiom needs a _set_ of
nonempty sets as its input. We need a bound.

### 5.1 A bound for witnesses

**Lemma 2.** In ZF let $S$ be a set. Suppose for each $p\in S$ there is some $x$
with $\theta(p,x)$. There is a formula specifying for each $p\in S$ a unique
nonempty **set** $B_p$ of such witnesses. Parameters in $\theta$ are allowed.

_Proof._ We give the details to keep the argument independent of any assumed
hierarchy of ranks. Associate to each $x$ the set

$$
L(x)=\bigcup_{u\in x}\mathcal P(L(u)).
$$

First justify the recursion. There is a transitive set containing $x$ as a
member. Begin with $\{x\}$ and repeatedly take the union of the preceding stage.
Use the union of the set of all stages. For this step take the least inductive
subset of an inductive set by Separation, intersecting all its inductive
subsets. It admits induction by Separation. Each finite list of stages through a
given index exists and is unique by induction, appending one pair to its graph.
Replacement collects the last stages over the indices. Any member of a member of
the resulting union occurs at the next stage, proving transitivity.

On this transitive set consider partial functions with domains closed under
taking members, satisfying the displayed equation wherever defined. Two such
functions agree on their common domain. Otherwise by Separation and Foundation
take a disagreement with no member a disagreement. The values on its members
already agree, so the equation gives equality there too. This proof also
compares partial functions on different transitive sets.

If some argument is missing from every such domain, take one such argument $y$
with no member missing, again by Separation and Foundation. Take the subset of
the transitive set consisting of arguments occurring in some partial function.
On it the value is uniquely specified by existence of such a function.
Replacement on this subset collects the graph of the values, by returning an
ordered pair at each argument. The graph satisfies the equation, since at each
argument it agrees with a witnessing function also on every member. It can now
be extended to $y$ using Replacement, Power Set and Union, a contradiction. This
proves existence and uniqueness of $L(x)$ by one formula, with no function on
the class of all sets required.

We need three properties of the levels so obtained.

1. $x\subseteq L(x)$. Indeed by induction each $u\in x$ satisfies
   $u\subseteq L(u)$ and hence $u\in L(x)$.
2. $L(x)$ is transitive and closed under subsets of its members. If $z\in L(x)$
   then $z\subseteq L(u)$ for some $u\in x$. This gives the subset claim
   immediately. Each $w\in z$ belongs to $L(u)$, hence is a subset of $L(u)$ by
   transitivity there, giving $w\in L(x)$.
3. If $L(x)$ is not a subset of $L(y)$, then $L(y)\in L(x)$. Prove this for all
   $y$ by induction on $x$. Take $z\subseteq L(u)$ for some $u\in x$ with
   $z\notin L(y)$. For every $v\in y$ we must have $L(u)\nsubseteq L(v)$, since
   otherwise $z\in L(y)$. The induction hypothesis gives $L(v)\in L(u)$. By the
   subset claim all subsets of every such $L(v)$ belong to $L(u)$. Thus
   $L(y)\subseteq L(u)$, giving $L(y)\in L(x)$.

Each induction is justified by taking a minimal counterexample in a transitive
set containing a proposed counterexample. This uses Separation and Foundation.

Fix $p$ and one witness $x_0$. In $L(x_0)\cup\{L(x_0)\}$ keep just the levels
attained by witnesses for $p$. The result is nonempty. By Foundation take a
member $m$ with no member in this result. By transitivity of the bound, no
attained level belongs to $m$. Property 3 makes $m$ a subset of every attained
level, since otherwise that level would belong to $m$. This least attained level
is unique and its defining property is independent of $x_0$.

By property 1 all witnesses attaining $m$ are subsets of $m$. Take

$$
B_p=\{x\in\mathcal P(m)\mid \theta(p,x)\land L(x)=m\}.
$$

It is nonempty because $m$ was attained. Its definition is single valued as
required. $\square$

### 5.2 Finishing the converse

Apply Lemma 2 with $\theta(p,x)$ saying that $x$ is active and gives pattern
$p$. Replacement supplies the set of the $B_p$. Its union consists entirely of
active respondents and covers every realized pattern. This proves coverage using
ZF.

In the argument from ZFC we can now use Choice on the set of the $B_p$. The
range of the resulting function contains one member of each $B_p$. Different
patterns have disjoint witness sets, since each respondent gives only one
pattern. The range therefore meets the exact requirement. This finishes
Theorem 1. $\square$

## 6. Does proof reasoning over Collections supply the scheme?

Consider the [diagram interpretation](sets_from_possible_answers.md). In the
restricted reading of §8.2 of that paper, Extensionality, Infinity, Foundation
and even the choice function axiom hold. On the internal set of numerals ask the
questions of §3.3. Every permitted subset is active. The questions distinguish
the subsets. Even coverage fails.

In fact, given a proposed covering diagram $b$, use its labels to make the
subset which includes numeral $i$ just when the object at label $i$ omits
numeral $i$. The
[diagram construction](sets_from_possible_answers.md#7-is-there-a-power-set)
supplies that subset in the same interpretation. Any child of $b$ agreeing with
it would differ from it at the child's own label. This is a counterexample to
coverage **in that interpretation**. It survives reasoning about every answer
together.

There is also a constraint on new proposals. If they use the
[two-sorted proof rules](limits_of_proofs_about_possible_answers.md) and a
common interpretation of the kind tested there, the deductions in §3 would give
the translated axioms ruled out by the
[finite obstruction](a_finite_obstruction_to_interpreting_zfc.md). The same
issue persists in a consistent calculus allowing
[families at every finite type](proofs_with_families_at_every_finite_level.md).

The question for a new representation is where the **respondents** come together
as one set. We can have a formula comparing them on every question while still
lacking that set.
