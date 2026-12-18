# One Scheme for Separation and Replacement

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a rule can return at most one answer to each question on a given list.
It might leave some questions unanswered. Can we form the set of all the answers
it returns?

In the membership language this is **partial Replacement**. We prove it is
exactly as strong as Separation and total Replacement together. One direction
uses the test "Does this question have an answer?" The other uses a rule that
returns its input unchanged whenever the input passes a test.

We give programs that translate proofs in both directions. The programs preserve
the result of the [proof checker](checking_a_set_theory_proof.md) on every
input. We can therefore work with one scheme in the search for a common
interpretation of ZFC. The obligation to justify that scheme remains.

## 1. What counts as an answer?

Consider a family $a$ of sets. For each $x$ in $a$, ask for the unique member of
$x$ if there is one. A singleton contributes its one member. The empty set
contributes nothing. A pair of distinct objects contributes nothing either. Two
different questions could in general have the same answer.

Let $P(a,x,y)$ mean that $y$ answers the question about $x$. In this example the
formula can ignore $a$. We allow it to refer to $a$ and to any finite list of
additional parameters. The uniqueness condition is

$$
\forall x\in a\ \forall y\,\forall z\
   ((P(a,x,y)\land P(a,x,z))\to y=z).
$$

The desired conclusion is

$$
\exists b\ \forall y\
  (y\in b\leftrightarrow \exists x\in a\ P(a,x,y)).
$$

Partial Replacement gives this conclusion under the uniqueness condition alone.
Total Replacement also requires $\forall x\in a\ \exists y\ P(a,x,y)$ before
giving the conclusion. Separation permits us to keep just the members of $a$
meeting a test.

The formulas here have only equality, membership, logical operations and
variables. A "rule" can be any such formula, including a formula that quantifies
over sets. It need not be an algorithm. In particular there need be no procedure
for deciding that a given question will go unanswered.

### 1.1 A useful convention from another library

We compared our reader with the statements for
[Separation and Replacement in PaperLib](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/ModelTheory/SequentialTheory/FirstOrderZFC.lean#L701-L742).
PaperLib gives the matrix a place for $a$ in addition to the ordinary parameter
places and uses partial Replacement. Our earlier reader lets us include $a$
among the ordinary parameters and uses total Replacement.

We wrote the extra places and the partial condition in our language. We checked
the meaning of each place, at arbitrary assignments, with equality and
membership given by two relations. Taking equality to be identity gives the
order of arguments and conditions above. This comparison concerns the statements
of the schemes. All translations below are between our own readers. They import
no proofs or models from PaperLib or mathlib.

## 2. Passing between the two forms

**Theorem 1.** In the deduction rules for equality and membership, each instance
of partial Replacement follows from one instance of total Replacement and one
instance of Separation. Each instance of either of the latter schemes follows
from one instance of partial Replacement.

**Proof.** Suppose $P$ meets the uniqueness condition on $a$. By Separation,
take $d$ such that

$$
x\in d\leftrightarrow (x\in a\land\exists y\ P(a,x,y)).
$$

Each $x$ in $d$ has an answer, and the answer is unique since $x$ belongs to
$a$. Apply total Replacement on $d$ with $a$ as a parameter. Its result $b$
satisfies

$$
y\in b\leftrightarrow\exists x\in d\ P(a,x,y).
$$

A witness on the right belongs to $a$. Conversely, a witness $x$ in $a$ with
$P(a,x,y)$ belongs to $d$, since this very $y$ witnesses the existence of an
answer. This proves the desired description of $b$.

It matters that the formula still says $P(a,x,y)$ when we pass to $d$. For
example, ask for $a$ itself whenever $x$ has a member. If $a$ contains both an
empty and an inhabited set, the filtered input $d$ differs from $a$. Replacing
$a$ by $d$ inside the question would change the answer.

For the converse, total Replacement follows by retaining just the uniqueness
part of its hypothesis. For a Separation test $Q(a,y)$ apply partial Replacement
on $a$ to

$$
P(a,x,y)\quad\text{given by}\quad x=y\land Q(a,y).
$$

Any two outputs for one input are equal since both equal that input. If $y$ is
an output, some $x$ in $a$ equals $y$, so $y$ belongs to $a$ and passes the
test. If $y$ belongs to $a$ and passes the test, use $y$ itself as the input.

Writing the test on the **output** makes the equality step especially small. We
substitute in the single assertion $x\in a$. No substitution through the
possibly complicated formula $Q$ is needed. This completes the proof.

These are finite deductions even if $a$ is infinite. The argument never has to
decide which questions have answers or select a witness for each input at once.

## 3. What the checker verifies

We keep the eight fixed citations of the
[earlier checker](checking_a_set_theory_proof.md). They are Extensionality,
Empty Set, Pairing, Union, Power Set, Infinity, Foundation and Choice. Consider
three rules for the other citations.

| Format         | Separation                   | Replacement                                |
| -------------- | ---------------------------- | ------------------------------------------ |
| Original       | Ordinary parameters          | Total                                      |
| Explicit input | A place for the original set | Partial, with a place for the original set |
| One scheme     | No citation allowed          | Partial, with a place for the original set |

A citation binds all the remaining parameter places. The number of places is
arbitrary. We first use the deduction reader without separate classical
citations.

**Theorem 2.** There are functions of finite writings converting proofs from the
original format to either other format and back. For each conversion $T$ and all
target writings $u$ and proof writings $w$,

$$
\operatorname{check}_{\mathrm{new}}(u,T(w)) =
\operatorname{check}_{\mathrm{old}}(u,w).
$$

**Proof.** Read the old premises. For each valid citation, write a tree of new
citations and a deduction of the old formula from their conjunction. For a fixed
axiom we keep the citation. For a scheme we use Theorem 1.

A citation can begin with a binder. Work inside it and then put a binder around
each new premise separately. For example, a proof of $H(t)$ from
$A(t)\land B(t)$ gives a proof of $\forall t\, H(t)$ from

$$
(\forall t\, A(t))\land(\forall t\, B(t)).
$$

In the proof tree we open a fresh place, specialize both premises at that same
place, join them, use the deduction inside the binder and generalize. This works
for the extra place for $a$ as well as for the original parameters.

For a pair of premise trees we join the new trees. Each half of the new
conjunction gives the corresponding half of the old conjunction. This yields one
deduction of the entire old premise from the new premise.

Finally put this deduction in front of the old argument. The reader checks that
the intermediate formula is exactly the old premise. It therefore asks the old
argument to prove exactly the original target from exactly the original premise.
This part succeeds precisely when it succeeded before.

A malformed target still fails to parse. If reading the old premises fails, the
converter writes a blank, which fails the proof check. If only the old argument
fails, that argument is still required after the new prefix. This proves the
equality also on rejected inputs.

## 4. What remains to prove

The earlier [elimination of classical citations](choosing_from_two_sets.md) lets
us compare the **sentences provable** with each of these readers to those
provable with the classical reader. In that step the formula of Choice can occur
as an explicitly cited premise of a target proof. The translations of Theorem 2
require no such citation to be added.

In particular, the following conditions are equivalent.

1. The classical ZFC reader rejects every proof of falsity.
2. The original reader without classical citations rejects every proof of
   falsity.
3. The explicit input reader rejects every proof of falsity.
4. The one scheme reader rejects every proof of falsity.

The equivalence also concerns the **same** proposed interpretation. Fix a
domain, equality and membership, with equality an equivalence allowing
substitution in membership. If the eight fixed axioms and every closed instance
of partial Replacement hold, every ZFC axiom holds there. The converse holds
there too. This follows by applying soundness to the deductions in both
directions. It works for ordinary truth and separately for the
[relative reading of formulas](one_interpretation_on_finite_writings.md).

Thus the specific interpretation on finite writings satisfies the shorter list
under the double-negation reading exactly when condition 1 holds. For ordinary
truth we have the same equivalence if we allow case analysis on whether a finite
proof exists for each sentence.

We gained a single question to ask of a proposed interpretation. Given any
definable question with at most one answer per input, where in that
interpretation is the object whose members are precisely its answers? The
ability to compare any two proposed answers alone does not supply this object.
The equivalences above establish none of conditions 1 through 4 by themselves.

## 5. Verification

The [Lean guide](../lean/README.md#one-scheme-for-separation-and-replacement)
lists the deductions, programs and checks. The proof rules build finite trees of
formulas. No step accepts truth in Lean as a substitute for such a tree. The
proofs of the translations use neither Choice nor classical case analysis in
Lean. The extra case assumption for ordinary truth on finite writings is a
hypothesis of the stated theorem.
