# Comparing Families of Rules

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Give me the answers to as many questions as I like, as long as I finish. Can I
tell that a rule always says no? Give me the written rule instead, and for a
useful class of rules I can decide this and even compare two rules on all
inputs.

We use only finite rules for the members of our families. We distinguish two
families that agree on the results of every finite experiment, even when each
question can depend on the preceding replies. We give exact conditions for
representing a power set and for removing the empty set under one way of naming
families. A different way handles both operations. It also allows Separation and
images at that level. We show where the difficulty returns when we want the
results themselves to serve as inputs.

## 1. What is an answer to every question?

Write $o$ for a blank. Given two writings $x,y$, we can make the writing
$[x,y]$. A question can have any such finite writing as its address.

The following is a complete rule.

> Answer no.

So is this one.

> Answer no except at $[o,o]$ and $[o,[o,o]]$.

When we use a rule we may only have asked one question. We can still ask whether
the two rules ever differ. A single address proves they do.

More generally, write a **default** answer and a finite list of exceptions. An
address on the list gets the opposite answer, however often it occurs. These are
called _rules_ throughout this paper. A rule can say yes at finitely many
addresses or at all but finitely many. The latter is called cofinite. There are
other perfectly good finite instructions, such as saying yes just at writings
with two identical parts. We are deliberately testing how far we can get with
the simple ones.

A list is a writing, with $o$ for an empty list and $[x,s]$ for an entry
followed by the rest. Let $r(x)$ mean that rule $r$ answers yes at $x$. Two
rules agree if $r(x)\leftrightarrow t(x)$ at every address. In calling a rule
the same as another we mean agreement, including when one list repeats some
entries or gives them in another order.

### 1.1 How do we compare addresses?

Encode a blank by $L$. Encode a bracket by $R$ followed by the codes of the two
entries, in order. For example $[o,[o,o]]$ has code $RLRLL$.

If two codes with continuations give the same word, both first writings match
and both continuations match. To see this, inspect the first letter. For $L$ we
are done. For $R$ apply the argument first to the left entry and its
continuation, then to the right entry and its continuation. This is induction on
the first writing.

By [Comparing Two Patterns with Collections](comparing_two_patterns.md), after
three initial decisions on three individuals, a single permissible Similarity
question compares any two such codes. Its answer is a tie exactly when the
writings agree. The same decisions work for all the comparisons in this paper.
We code the brackets, so even $[o,o]$ never asks the Observer to put two copies
of one participant in a Collection.

**Lemma.** Given the texts of two rules, it takes only finitely many of these
comparisons to decide whether the rules agree on every address.

_Proof._ A list never contains itself. Each entry is a proper part of the
writing. Join the two lists of exceptions. The joined list is itself an address
absent from both lists, so agreement requires equal defaults. With equal
defaults we need exactly that each entry of either list occurs in the other.
These tests suffice for all addresses. $\square$

Thus a text can answer a question about an infinity of possible uses. We have
made no assumption that any infinite record of uses has been realized.

## 2. How far can a finite experiment go?

Suppose we receive only replies. We can decide what to ask next from the answers
already given.

**Theorem 1.** No such experiment can recognize even one specified rule up to
agreement on all inputs. This applies even if it only has to finish and say yes
on matches, and may continue forever on other inputs.

_Proof._ Follow a successful run on the specified rule $r$. Let $s$ list the
addresses asked. Join $s$ with the exceptions of $r$ to obtain a fresh address.
Add that address to the exceptions of $r$. The new rule answers every question
in this run the same way, so every subsequent choice and the final verdict are
the same. The two rules disagree at the fresh address. $\square$

For example, after a successful run on “always no,” take the record of asked
addresses itself as the one exception in the second rule. This works even for
the empty record.

The [Lean test](lean/ReasonProblem/Diagrams/AdaptiveReplies.lean) allows an
arbitrary instruction at each named state. It can stop with a verdict or ask at
a specified address and give the next state for either reply. The theorem
concerns any finished run. It requires neither a bound on run lengths nor an
axiom providing histories.

## 3. Compare one family with another

A family is a condition on rules that respects agreement. The comparison we will
use asks whether two families meet, meaning that some rule belongs to both.

Consider two families.

- $F$ contains all rules.
- $G$ contains rules that answer yes at least once.

For each finite sample of answers an experiment could see from $F$, it could see
the same answers from $G$. The reverse is immediate. Nevertheless compare both
families with $N$, the family containing just “always no.” $F$ meets $N$,
whereas $G$ does not.

**Theorem 2.** Call a test _local_ if, for each rule passing it, some finite
list of that rule's answers suffices to guarantee a pass. Two families meet
exactly the same local tests if and only if they meet exactly the same tests for
matching a specified rule on a finite list. In particular $F$ and $G$ meet
exactly the same local tests.

_Proof._ Matching a sample is local. Conversely take a rule witnessing that the
first family meets a local test. Use a sufficient list for that rule. A member
of the second family matching that sample witnesses the same meeting. Exchange
the families for the other direction.

For the particular families $F,G$, any rule passing a local test gives a
sufficient list. At a fresh address we can obtain either answer while preserving
the list, as in Theorem 1. Use the rule giving yes. $\square$

Every particular verdict of an adaptive experiment is local. The condition
“belongs to $N$” is a test on a **whole pattern**. We have just shown that it
distinguishes families which even all the finite experiments taken together
cannot distinguish by overlap.

For any rule $r$ the family containing just $r$ up to agreement is called a
singleton. A family meets this singleton exactly when it contains $r$.
Consequently agreement on all singleton comparisons is equivalent to agreement
on membership. The lemma in §1 gives a finite comparison for membership in a
specified singleton when we can read the rule.

## 4. Can the family itself be another rule?

We have seen a rule answer questions at writing addresses. Try using it to mark
the names of the rules in a family.

Fix any reading $d$ of writings as rules. Require that every rule has at least
one name up to agreement. Allow as many names as we like. A rule $m$
**presents** a family if, for each rule $r$,

$$
r\text{ belongs }\ \longleftrightarrow\
\exists u\,\big(m(u)\land r\text{ agrees with }d(u)\big).
$$

Only one name has to be marked for each member. Other names for it can go
unmarked.

Say that $t$ is a subset of $r$ if every yes of $t$ is a yes of $r$. We seek the
power set **among these rules**. It must contain exactly the rules that are
subsets. This is an internal test. We never ask to name a rule of some other
kind.

**Theorem 3.** For every complete reading $d$, the family of all subsets of $r$
has a presentation exactly in these two cases.

- $r$ has default no.
- $r$ answers yes everywhere.

_Proof._ In the first case produce all sublists of the list of exceptions.
Starting with the empty list as the sole sublist, at each step keep the old
sublists and also put the current entry at the front of each one. Use default no
with each resulting list. All are subsets. Any subset agrees with one of them,
obtained by retaining just those entries of the original list where that subset
says yes. The construction allows repetitions throughout.

For this finite list of rules there exists a finite list of names under $d$.
Induct on the list, using existence of one name at the extra entry. The
presenting rule has default no and marks these names. In the second case the
rule that says yes everywhere marks all names, and every rule is a subset.

Now suppose the original rule has default yes and rejects some address $a$. For
any finite list of names, join the exceptions of all their readings into one
list $s$. Every rule agreeing with one of these readings has all its exceptions
in $s$, by §1.

If $m$ has default no, apply this observation to its marked names. We can take
an address outside $s$ and outside the exceptions of $r$ by joining the two
lists. The rule saying yes only there is a subset. Its sole exception is missing
from $s$.

If $m$ has default yes, use its **unmarked** names instead. Every rule outside
the proposed family has a name and every one of its names must be unmarked. But
the rule saying yes at $a$ and at $s$ itself, with default no, is outside the
family. It has an exception missing from $s$. $\square$

Here is a direct failure of Separation at this level. Start with the family of
all rules. Keep only rules whose answers at $a$ are no. These are exactly the
subsets of “yes except at $a$.” Theorem 3 shows that no change of the reading
$d$ makes the resulting family presentable.

### 4.1 What if we just remove the empty set?

This time the naming convention matters.

**Theorem 4.** The family $G$ of §3 has a presentation exactly when the names
for “always no” form a finite list.

_Proof._ A presenting rule cannot have default no, since a finite list of names
misses some rule giving exactly one yes, by the argument in §4. So there are
only finitely many unmarked names. All names for the empty rule must be among
them. Filter them with the agreement test of §1. Conversely, use default yes
except at the listed names for the empty rule. $\square$

Here are two complete readings.

1. Read $o$ as the empty rule, $[o,s]$ with default yes, and $[[i,j],s]$ with
   default no. The exceptions are $s$. There are infinitely many names
   $[[i,o],o]$ for the empty rule. Given a proposed finite list, use the list
   itself as $i$. The resulting name cannot be an entry, since it contains the
   list as a proper part.
2. Reserve $o$ for the empty rule. At $[i,t]$ use the first reading of $t$
   except that if it gives the empty rule, return “always yes.” Every rule still
   has a name and the empty rule has exactly one.

Thus the second reading fixes this particular failure. Both readings have the
failure at the end of §4.

## 5. Use a written test for membership

Now let a family be given by a **formula** on the text of a proposed member. We
can use a formula with variables for writings, the blank, literal writings,
brackets, equality, the usual logical operations and quantifiers over writings.
We also allow the [finite grammar](writing_the_space_axioms.md) for Collection
descriptions. It already has the test for an address occurring in a list. We
need no quantifier over arbitrary families.

Use the first reading in §4.1. Requiring a family formula to respect agreement
means that it must hold at all texts of any rule it accepts. By inspecting the
default and the exceptions we have a formula $Y(t,x)$ for “the rule with text
$t$ says yes at $x$.” Agreement itself has the formula

$$
\forall x\,\big(Y(t,x)\leftrightarrow Y(u,x)\big).
$$

Here are some things we can do in this language.

- For every rule $r$ with text $u$ we have the family of all its subsets. Use
  $\forall x\,(Y(t,x)\to Y(u,x))$.
- Remove the empty subset by adding $\exists x\,Y(t,x)$. More generally, given
  any family condition we can restrict another family by conjunction.
- Take the image of a family $P$ under a written relation $R$ that respects
  agreement in each variable. Use $\exists t\,(P(t)\land R(t,u))$ on the
  proposed output $u$. The image includes all related outputs, even if the
  relation is many-valued.
- To compare two given families $P,Q$, write $\exists t\,(P(t)\land Q(t))$.

All these formulas describe exactly the indicated families or comparisons. Every
rule has a text, and agreement lets us move between any two texts of the same
rule. The [proofs](lean/ReasonProblem/Diagrams/ImagesOfRules.lean) check the
changes of variables when introducing the quantifiers.

Writing a formula does not imply that we can decide its truth on every input. We
have also been careful about the input to each operation. The power set
operation here accepts a rule and gives a family of rules. Can we supply the new
family itself as an input by writing down its name?

## 6. Comparing the results as inputs

Write $J_x$ for the rule giving yes only at $x$. It has a text we can form
directly from $x$. Let $S_x$ be the singleton family containing $J_x$.

Given a family formula $P$, we can write one formula of $x$ saying that $P$
meets $S_x$. A finite list of family formulas can share a single formula
$D(c,x)$, with $c$ specifying which one. Even if we already use a comparison
formula, we can add another family. Give it the name $o$ and let $[o,c]$ do what
$c$ used to do. Repeat for each family on the list.

**Theorem 5.** No fixed formula $D(c,x)$ of this language handles the
comparisons of every written family with all the $S_x$, even with a free choice
of the name $c$ for each family. The same holds for a finite list of comparison
formulas, even with a free choice of method for each family.

_Proof._ Take **any** written condition $B(x)$ on addresses. Form the family

$$
P_B(t)\ \longleftrightarrow\
\exists x\,\big(B(x)\land t\text{ agrees with }J_x\big).
$$

This is a formula of §5 respecting agreement. Since $J_x$ agrees with $J_y$
exactly when $x=y$, the family $P_B$ meets $S_x$ exactly when $B(x)$ holds.

Now supply $B(x)=\neg D(x,x)$. For any proposed name $c$ for this family,
correctness of the comparison at just the address $c$ requires

$$
D(c,c)\ \longleftrightarrow\ \neg D(c,c).
$$

The forward implication proves $\neg D(c,c)$, and then the backward implication
proves $D(c,c)$.

For several formulas, combine two of them by accepting names $[o,c]$ for the
first and $[[o,o],c]$ for the second. Repeat to obtain a single formula. The
missed family for that formula gives a missed family for every method on the
original list. $\square$

The constructed $P_B$ can itself be added to the method using the extension
above. This keeps all the old comparisons and gains one the old method provably
lacked. We can repeat this procedure. At every step the extension has a finite
writing.

### 6.1 How much reasoning did the contradiction take?

The [finite proof](lean/ReasonProblem/Diagrams/DiagonalTest.lean) takes an
arbitrary binary formula $D$ and constructs the proof tree for the sentence

$$
\forall c\,\neg\forall x\,
  \big(D(c,x)\leftrightarrow\neg D(x,x)\big).
$$

It specializes at $c$ and uses the two implications above. The tree uses neither
induction nor any interpretation of the grammar marks. The check that
substituting a name into a written formula gives the claimed expression uses
induction on finite syntax. The
[connection to families](lean/ReasonProblem/Diagrams/FamilyOfTests.lean) checks
the reading of the formulas separately. No arbitrary Lean predicate is a
constructor of the formula language.

## 7. What does this tell us about ZFC?

A proof about a pattern can give a conclusion for every finite use. It can even
supply a test that looks at a rule as a whole, such as the agreement test in §1.
Comparing families by overlap also recovers membership exactly.

The obstacle in §4 is a restriction on the **form of the answers** available to
name families. Section 5 removes that restriction. The obstacle in §6 is the
demand that the **same formula** compare all names, including names for families
defined with that very formula.

ZFC does not require every set to have a finite text for a name. Theorem 5
leaves open a change of the kinds of inputs, or of the language, as we go up a
level. And the operations in §5 alone give no interpretation of ZFC with a
single domain, equality and membership. For the more generous calculus with
variables for predicates on writings, see
[A Finite Obstruction to Interpreting ZFC](a_finite_obstruction_to_interpreting_zfc.md).
That result concerns the specified proof rules.

The [Lean checks](lean/README.md#comparing-families-of-rules) here use neither
Choice nor excluded middle. The negative assertions about arbitrary readings and
experiments are conditional on the proposed operations. The proofs construct the
finite examples directly. The comparison of addresses uses the three initial
decisions from §1.1. Their joint possibility is proved separately in the
preceding paper.
