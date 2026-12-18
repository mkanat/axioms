# Positive Evidence for Membership

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose that every set has a finite name. Is there a rule that will eventually
say yes whenever the first named set belongs to the second? We let the rule run
forever when the answer is no. We even let a set have many names, with no
requirement that we can tell when two names denote the same set.

We prove that no such tape machine exists for a model of a fragment of ZFC. More
generally, no formula of the model can check finite certificates for exactly the
true membership claims. We use Extensionality, Empty Set, Pairing, Union,
Infinity, Power Set and formula Separation. The proofs work without Choice,
Foundation, Replacement or a general law of excluded middle.

## 1. Why ask only for a yes?

Suppose we can inspect any proposed proof in finitely many steps. We may have no
idea how to tell whether a proof exists. Still, for any statement that does have
a proof we can eventually find one by trying finite writings. The same search on
a statement with no proof might never finish.

Could membership work this way? Perhaps the Observer can reason about an
infinite pattern by giving a finite method of confirming each of its positive
answers. We test this suggestion in an interpretation of set theory where every
object has at least one finite name. No method of finding a name from an object
is assumed.

A writing is a blank $o$ or a bracket $[i,j]$ of writings. Let $f(i)$ be the
object named by $i$. The naming convention $f$ can be arbitrary and external to
the interpretation.

**Theorem 1.** Suppose the interpretation satisfies the axioms in the abstract.
There is no finite tape machine that accepts the pair $i,j$ exactly when

$$
f(i)\in f(j).
$$

The input is the prefix spelling of $[i,j]$ in two symbols, one for the blank
and one for the bracket. No upper bound on the time before acceptance is
required. A machine is allowed either to reject or to run indefinitely on any
input it does not accept.

A different kind of evidence might be much more powerful. We let a candidate
certificate be an actual finite writing $w$. We let any formula of the
interpretation check it, even a formula quantifying over **all** the sets of the
interpretation. Fixed parameters are allowed.

**Theorem 2.** With the same hypotheses, there is no such formula $V$ for which

$$
f(i)\in f(j)\quad\Longleftrightarrow\quad
\exists w\ \ V(\ulcorner i\urcorner,\ulcorner j\urcorner,\ulcorner w\urcorner).
$$

The quantifier here ranges over actual finite writings. The corners indicate
codes inside the interpretation. We specify the coding in §2. The proof of
Theorem 2 occupies §§2–5. In §6 we prove Theorem 1 by using an accepting run as
a certificate.

There is an important distinction between this question and proof checking. The
[proof checker](checking_a_set_theory_proof.md) checks a deduction from
specified sentences. Here a certificate must exist for every true membership
claim in **one** interpretation and for no false one.

## 2. Finite names and internal codes

Work in a proposed interpretation $M$ of the fragment. Use its equality and
membership throughout. A code for a writing will usually be one of the internal
signs constructed in
[Recursion in a Proposed Interpretation](recursion_in_a_proposed_interpretation.md).
Write $S$ for their set. There is a blank and a bracketing operation on $S$. The
blank is distinct from every bracket, and a bracket determines both its parts.
In particular, each actual writing $i$ has a code $\bar i\in S$.

We need two precautions.

1. $\bar i$ and $f(i)$ have different jobs. The former represents the writing.
   The latter is the set the writing names. There need be no relation between
   them we can describe inside $M$.
2. We have no reason to assume that every element of $S$ is $\bar i$ for some
   actual writing $i$. In particular, allowing $M$ to search all of $S$ for
   certificates could give a false positive.

We use the batches of
[Reading Membership from Finite Names](reading_membership_from_finite_names.md).
The initial batch is empty. An enlargement retains the old entries and adds the
blank and every bracket of two old entries. The internal batches form the least
family closed under these rules inside the power set of $S$. The defining
property is a formula in $M$.

Call a batch **ordinary** when every entry has an actual spelling. We use the
following two results, including their proofs in the Lean development.

- Any finite group of actual writings fits in an ordinary batch. Starting with
  any ordinary batch, we can enlarge sufficiently often to include them.
- For any batch $d$ and any fixed actual writing $i$, either $\bar i\in d$ or
  $d$ is ordinary.

For the second result, every batch is empty or the immediate enlargement of
another batch. This follows by separating those two possibilities and checking
closure. Induct on $i$. In the bracket case, if both parts occur in the previous
batch, the bracket occurs now. If either induction gives that the previous batch
is ordinary, so is its enlargement. Thus we can compare a batch with any finite
group of writings without deciding whether the batch is ordinary.

For now write the verifier as a binary formula $V$ on the code of $[i,j]$ and
the code of $w$. Declare a positive test on two codes $x,y$ **seen in $d$** if

$$
\exists w\in d\quad V([x,y],w).
$$

On actual input codes a seen test in an ordinary batch tells the truth about the
named objects. Conversely each true membership has a witness seen in every batch
containing that witness.

## 3. Getting a name using only positive tests

The critical operation is to go from an actual writing $s$ to a name for a
particular object constructed from $\bar s$. We have no access to the assignment
$f$ inside $M$. We may use a few fixed parameters.

For $x\in S$ form

$$
N(x)=\{\varnothing,\{x\}\},\qquad
L(x)=\{N(x)\},\qquad
R(x)=\{m,N(x)\},\qquad m=\{\varnothing\}.
$$

$N$ is injective. Use the table of triples

$$
\{L(x),R(y),N([x,y])\}\qquad(x,y\in S)
$$

from the earlier paper. To check its bound, put $W(a)=a\cup\mathcal P(a)$. The
nodes $N(x)$ belong to $W(W(S))$. All three entries in each triple belong to
$B=W(W(W(S)))$. Separate the table from $\mathcal P(B)$.

The earlier reader identified a left entry in a triple by checking that neither
$\varnothing$ nor $m$ belongs to it. This would require two negative tests.
Instead use Separation once to form each of these two sets in $M$.

$$
L_*=\{u\in B:\varnothing\notin u\land m\notin u\},\qquad
R_*=\{u\in B:\varnothing\notin u\land m\in u\}.
$$

Now membership in $L_*$ is a single **positive** test. The same holds for $R_*$.
This step uses the existence of the sets inside $M$. We never ask an external
search procedure to establish the failure of a membership.

Fix names for $N(\varnothing)$, $\varnothing$, the table, $L_*$ and $R_*$. Here
the internal blank is $\varnothing$. Suppose we have names for $N(x)$ and
$N(y)$. Look for four names of objects $k,l,r,z$ satisfying the following nine
positive tests.

| Object being checked | Required memberships              |
| -------------------- | --------------------------------- |
| Record $k$           | $k$ belongs to the table          |
| Output $z$           | $z\in k$, $\varnothing\in z$      |
| Left entry $l$       | $l\in k$, $l\in L_*$, $N(x)\in l$ |
| Right entry $r$      | $r\in k$, $r\in R_*$, $N(y)\in r$ |

These conditions force $z=N([x,y])$. Indeed the three kinds of entry are
distinguished by the markers. Also $N(y)\ne m$, so its presence in the right
entry recovers the intended second input. Conversely the genuine record supplies
all nine memberships.

## 4. Comparing the evidence for two sets

Within $M$ use one batch $d$ throughout a search. The four new names and the
certificates for all nine tests must come from $d$. Enter the fixed starting
name at the blank. At each bracket allow any output name obtained from two
earlier results by the record test. Write $H_d(s,u)$ for the relation so
generated, where $u$ is a code for a name.

This is a formula. Require the pair to occur in every closed graph, and separate
those pairs inside $S\times S$. We will need the converse to closure too. Each
entry of this least graph comes from one of the rules. In fact the set of
entries obtainable by one application of the rules to the least graph is
contained in it by closure. That new set is itself closed, since every use of a
previous entry is positive. Minimality gives the reverse inclusion.

Induction on an actual writing $s$ now gives two facts.

1. In an ordinary batch every output at $\bar s$ names $N(\bar s)$. Use the
   converse to closure to see the last rule. The two internal parts of the
   bracket are precisely the codes of the two actual subwritings. Apply
   induction to the two earlier results and §3 to the last record.
2. There is an actual name for $N(\bar s)$ which is an output in every batch
   containing a certain finite group of writings. Combine the two requirements
   given by induction with the four names of one genuine record and the nine
   certificates for it. This needs only finitely many witnesses.

Say that $d$ **supports** the claim about $s$ and a name $i$ if for some $u$,
$H_d(\bar s,u)$ holds and the test on $u,\bar i$ is seen in $d$. Thus

- in an ordinary batch, support implies $N(\bar s)\in f(i)$, and
- if $N(\bar s)\in f(i)$ then some ordinary batch supports it, and every batch
  either supports it or is ordinary.

The last conclusion follows by applying §2 to the finite group of writings in
item 2, including one more certificate for the final membership.

## 5. The pair of names that defeats the verifier

For two internal codes $a,b$ consider their bracket $s=[a,b]$. Compare the two
possible claims about $N(s)$. Put $N(s)$ in a set $D$ just when

> There is a batch supporting the claim for the second code $b$ and lacking
> support for the first code $a$.

In this definition use the formula for support with $s,a,b$ as internal
variables. The negative condition concerns only the indicated batch. We can form
$D$ by Separation inside $W(W(S))$. Injectivity of $N$ and of bracketing ensures
that this test gives exactly the stated answer on each bracket. Let
$E=W(W(S))\setminus D$.

Take actual names $i,j$ for $D,E$ respectively and set $s=[\bar i,\bar j]$. Now
ask about $N(s)$ itself.

**Suppose $N(s)\in D$.** Take the batch witnessing the definition of $D$. It
lacks support for the first name. Since the first claim is true, §4 forces the
batch to be ordinary. Its support for the second name therefore gives
$N(s)\in E$, a contradiction.

**Hence $N(s)\notin D$.** Now $N(s)\in E$. Take an ordinary batch supporting the
second name. It cannot support the first name, since that would put $N(s)$ in
$D$. This very batch witnesses $N(s)\in D$, again a contradiction. $\square$

We did not need to decide membership in $D$ by cases. The first argument
established a negation, which the second used directly.

This proves Theorem 2 also with three independent coding conventions, one for
each input and one for the certificate. Each convention can start at any object
and must have a formula for bracketing which gives the correct unique output on
actual codes. As proved in
[Reading Membership from Finite Names](reading_membership_from_finite_names.md),
one can translate the literal codes to any such codes on actual inputs by a
formula. To reduce a three-input verifier to the binary one, split its first
input into the two signs, translate both and translate the certificate. There is
no assumption that all codes form a set in $M$.

## 6. From a machine to a verifier

We give the reduction explicitly so that the meaning of a finite procedure can
be checked.

### 6.1. A program on writings

The program has two finite expressions. The first makes a configuration from the
input $[i,j]$. The other takes a configuration to a result. Expressions may use
the current writing, constants, bracketing, either part of a bracket, and a
conditional testing equality of writings. A part of the blank is the blank. The
program can also ask for a bit from a fixed pattern if a formula of $M$ gives
that bit on actual codes.

For the step expression, output $o$ means accept, $[o,y]$ means continue at
configuration $y$, and any other output means reject. Define an accepting trace
recursively.

- The trace $o$ at $x$ requires that the step at $x$ return $o$.
- A trace $[y,w]$ at $x$ requires that the step return $[o,y]$ and that $w$ be
  an accepting trace at $y$.

A trace is proposed finite evidence. We never assume the existence of a
completed history of the machine. If no trace works, the machine need never
answer.

By induction on an expression its result on an actual input has a defining
formula in $M$. This assertion includes uniqueness up to equality. For taking a
part use uniqueness of the decomposition of an actual bracket. For a conditional
use equality of the two actual writings, which agrees with equality of their
codes. For an optional pattern query use its formula and the given bit at that
writing.

Use the least closed graph construction of §4 again, this time for the trace
rules. Induction on an actual proposed trace proves that the formula succeeds
exactly when the trace is correct. The extra internal objects cannot change any
step on an actual configuration. Combine this formula with that of the initial
expression to get the verifier forbidden by Theorem 2.

### 6.2. A tape machine

Represent the tape by two stacks of symbols. The left stack has the nearest
symbol first. The right stack starts at the head. Beyond either stack the tape
is blank. A configuration consists of a state and these two stacks. State labels
and symbols can be arbitrary writings. The transition table is finite. Compare
the state and current symbol with each row, using the first match or a default
instruction.

Each transition has an expression as above. For example, after writing a symbol
$a$ and moving left, pop the left stack, replace the old current symbol by $a$
and push the popped symbol onto the right stack as the new current symbol.
Moving right pushes $a$ onto the left stack and pops the right one. A stationary
write just replaces the current symbol.

We also check the input conversion. The two input symbols are different from the
unwritten tape symbol. Record a blank by the first symbol and a bracket by the
second followed by the spellings of its two parts. This is uniquely readable
even with more symbols following the input.

To prepare the tape from the writing $[i,j]$, start with one task for that
writing and an empty output stack. A blank task prepends the first symbol.
Replace a bracket task by three successive tasks for its right part, its left
part and finally the bracket symbol. Since each task prepends its output, this
gives prefix order. Induction on the input proves that preparation terminates
with the required stack. The simulated machine then starts with the left stack
empty.

Induction on an accepting tape run gives an accepting trace of the program.
Conversely induction on an accepting trace after preparation gives an accepting
tape run. This proves Theorem 1. $\square$

## 7. Where a pattern can help

In
[A System of Answers for Every Pattern](a_system_of_answers_for_every_pattern.md)
we showed how a fixed finite reader can recover any one bit of a suitable
pattern by comparing Collections on three individuals. If the equality and
membership thus decoded satisfy ZFC, the program above cannot generate all the
positive membership answers on its own.

There is a further consequence. Suppose there were a set of internal signs in
that model containing the code of $u$ exactly when the reader gives a yes at
$u$. A program could form the membership address of $i,j$ and consult that set.
Section 6.1 rules this out. Thus even though each individual bit is accessible
by finite comparisons, the pattern that supplies the answers is missing from the
decoded model's own sets of signs.

The [Lean proofs](../lean/README.md#positive-evidence-for-membership) concern
one procedure on finite names covering all sets. Other domains and proofs about
infinite patterns remain possible.
