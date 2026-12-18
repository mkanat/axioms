# Does Change Help Us Derive Set Theory?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

If a hand can move between two positions, the Observer can use it to display a
sequence of yes and no answers. What does this add to the possibility of
reasoning about all such sequences?

We write the conditions on a move and on a creation triggered by a move. We then
test an extra rule of proof. For any written instructions that determine a valid
next state, grant a table recording the state after every finite input. We allow
each state to contain a complete system of answers. Even with this grant, a
finite part of ZFC has no provable interpretation in the calculus we test.

## 1. What can a moving hand show?

Consider the two stops of the hand in
[Relational Foundations of Observable Time, §3.1](../../time/relational_foundations_of_observable_time.md#31-an-oscillator-with-three-points).
At one stop the hand $H$ favors $C$ over $A$. At the other it ties them. The
question “Is $A$ at least as similar to $H$ as $C$ is?” gets a no at the first
stop and a yes at the second.

The time paper calls the ability to change the relationships of an existing
Entity **Change**, formerly **Variation**. It separately permits a rule under
which a specified change causes the Observer to act. See
[§2.2](../../time/relational_foundations_of_observable_time.md#22-variation-and-rule-governed-creation).
Here we consider a proposed use of those abilities. The proofs below do not
import the geometry of the clock or assume the availability of any particular
pair of stops.

### 1.1 Keeping track of the answers

Use the [formulas for space](writing_the_space_axioms.md). We have two kinds of
variable.

- A writing is a blank $o$ or a bracket $[u,v]$ of writings. We use these as
  labels and to write participants, questions and instructions.
- A row gives a yes or no answer at each writing. It can record a complete
  system of Similarity answers by giving the weak preference for $x$ over $y$ at
  $p$ as its bit at $[p,[x,y]]$. Testing both orders includes ties.

When reasoning about ordinary writings here we let rows range over predicates on
those writings. In the model of the proof rules in §3 we will specify the range
separately.

Take a current stock $s$ and one individual $i$ in it. A pair of rows $a,b$
passes the following test.

1. Both rows obey the comparison laws on $s$.
2. On every permissible question in which $i$ contributes to none of the three
   participants, the weak preference is the same in $a,b$.

Call this the move test. It allows waiting. For an actual change of a particular
answer we can also demand that the corresponding bit is absent in $a$ and
present in $b$. This test forces $i$ to contribute to at least one participant.
There is no limit on the depth at which it contributes.

For a creation triggered by that change, adjoin a fresh label $j$ to $s$.
Require a lawful row $c$ on the enlarged stock and preserve every old answer
**from $b$**. In particular, $c$ has the new answer. Requiring preservation from
$a$ in this last step would make the trigger impossible.

These are tests on the possible results of actions. They do not tell the
Observer how to force a particular complete system by finitely many decisions.
[ChangingAnswers](../lean/ReasonZFC/Diagrams/ChangingAnswers.lean) checks the
tests in the two-sorted language.

### 1.2 How much information did the hand supply?

**Theorem 1.** Suppose $a,b$ pass the move test for $i$ and give opposite
answers to the specified weak preference. Given a schedule $k$ of decided yes or
no answers at writing addresses, there is a table of positions which displays
exactly $k$. Every pair of entries passes the move test.

_Proof._ At address $t$ put $b$ if $k(t)$ is yes and $a$ otherwise. Formally the
table at $[t,z]$ has answer

$$
(k(t)\land b(z))\lor(\neg k(t)\land a(z)).
$$

The move test allows either order of $a,b$ and allows either position to be
kept. Reading the specified preference recovers $k(t)$. $\square$

In particular no list indexed by writings gives every such schedule. Given a
proposed list $L$, reverse the answer of $L(t)$ at $t$ itself. The resulting
schedule disagrees with each entry. This argument requires only that the answers
on the diagonal are decided.

A schedule here is input to a mathematical construction. Theorem 1 gives no
finite instructions for computing an arbitrary schedule. One can read the table
in any specified order, and no sequence of previous physical events is a
premise.

## 2. Suppose a rule supplies the answers

We now let a formula specify a test $V(i)$ for a valid state and another formula
specify a possible response $R(a,i,j)$ to instruction $a$ in state $i$, giving
state $j$. The states are rows. A row can include several kinds of information
by using separate tags, for instance the stock and the answers on that stock. We
allow arbitrary parameters. The formulas can quantify over both writings and
rows.

Use $o$ for the empty input. Read $[a,x]$ as “do $x$, then give instruction
$a$.” For a repeated operation there need be only one instruction of interest.
We consider every finite input. This includes a separate address for each branch
of an adaptive experiment.

Let $i_0$ be a valid initial state. Require that

$$
\forall a,i\quad V(i)\ \longrightarrow\
\exists j\, (V(j)\land R(a,i,j)).
$$

We call the rule **determinate** when, at any such $a,i$, all the valid
responses agree at every writing. Equality of rows means agreement of their
answers. We need no identity test on the names of rows.

A **record** uses two predicates. One says which inputs have been recorded. The
other has bit $[x,z]$ for the answer at $z$ in the state recorded for $x$. We
impose three conditions.

1. Each recorded state is valid.
2. If $o$ is recorded, its state agrees with $i_0$.
3. Recording $[a,x]$ requires recording $x$. The states there must satisfy $R$
   in the indicated order.

Consider the following additional permissions in a proof, subject to the
hypotheses just stated.

- For every input $x$, there exists a record covering $x$.
- For a determinate rule, there exists one record covering every input.

These permissions form a **scheme**. For each pair of formulas we put the
hypotheses, the two conclusions and the quantifiers over all parameters into one
sentence. See
[EvolutionSentence](../lean/ReasonZFC/Diagrams/EvolutionSentence.lean). The
second permission grants an entire table even if there is no bound on the
lengths of the inputs. The first also covers rules with multiple possible
responses. It makes no choice of one infinite course of action through such a
rule.

## 3. Testing the extra rule

Use the
[calculus $T$](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read).
It allows classical logic, induction on writings and comprehension for
predicates given by formulas with parameters. These are generous rules for an
upper bound on this kind of reasoning. We have no derivation of all these rules
from Similarity. Neither time axiom is being added to the space paper.

**Theorem 2.** Every instance of the scheme of §2 holds in the
[model $M$ of the proof rules](a_model_for_the_proof_rules.md).

_Proof._ Recall that $M$ has writing terms with an equality relation and
predicate names with answers respecting that equality. All tests used below have
formulas in $M$. In particular, the test for a state at $x$ being named by $i$
is

$$
\forall z\,\big(i(z)\longleftrightarrow r([x,z])\big)
$$

where $r$ is the data predicate. Every such slice has a name by comprehension.
We never select names for all the slices at once.

Say that $i$ is **reached** at $x$ if there is some record covering $x$ whose
state at $x$ agrees with $i$. Quantifying over a domain and data predicate
suffices to say this. Thus “some state is reached at $x$” has a formula and we
can use induction inside $M$.

Start by recording just $o$ with state $i_0$. For $[a,x]$ take a record covering
$x$. If it already covers $[a,x]$, use it. Otherwise, take any one valid
response to $a$ at the state recorded for $x$. Add the new address and give it
this response. Keep all the old rows. The enlarged domain and data both have
formulas, and comprehension supplies the two predicates. Every earlier check
still passes because an entry already in the record had its required predecessor
there. This proves the first permission. The induction hypothesis on the
instruction itself is unused.

Suppose the rule is determinate. By a second induction, any two states reached
at the same input agree. At $o$ both agree with $i_0$. At $[a,x]$ the
predecessor states agree by induction. The formula $R$ respects this agreement,
so determinacy gives the result.

Use one more comprehension. Mark $[x,z]$ if some state reached at $x$ gives yes
at $z$. This is a single condition on pairs of writings. Existence and agreement
show that the resulting table has the answers of every reached state at its own
address. At $[a,x]$ take a record covering that input. The two states needed to
check the transition agree with the rows of the new table. Use the whole domain
for the new record. This gives the second permission. $\square$

The use of induction **inside** the model matters. The model can have writing
terms that differ from every literal writing. Checking records for the ordinary
finite inputs alone would leave a gap.

### 3.1 What if we allow those sentences in proofs?

Allow a closed theorem of $T$, any instance of §2 with its parameters
universally bound, conjunction of two results, and application of a proved
implication to a proved premise. In particular we can prove a conditional in $T$
from a finite list of instances and discharge the premises by the extra rule.

**Theorem 3.** Even with these permissions there is a finite conjunction of set
axioms with no provable interpretation of the following kind. For each finite
demand, a proposed set can be named by a finite tuple of writings and
predicates. The domain, equality and membership have formulas. The proof must
supply any parameters and establish substitution in membership and the
translated demand together. All choices may vary with the demand.

_Proof._ By Theorem 2 every extra sentence holds in $M$. All closed theorems of
$T$ hold there, and conjunction and implication preserve truth. But the
[finite obstruction](a_finite_obstruction_to_interpreting_zfc.md#4-one-formula-to-take-back)
gives one conjunction for which **no** such interpretation in $M$ works, for any
parameter values. A proof of a proposed translation would give those very values
and that interpretation. $\square$

## 4. What did we learn about Change?

A finite physical record can end after any number of moves. A proof about a rule
can still apply to every finite input. Granting even a table of all the results
for a determinate rule does not remove the obstruction in this proof language.

The extra rule assumes each instruction has a valid response. Proving physical
possibility or causation would be a separate task. Also, $M$ quantifies over its
own predicates. The limit concerns the stated proof rules and leaves other
readings of the papers open.

The [Lean proofs](../lean/README.md#does-change-help-us-derive-set-theory) about
the model take classical cases explicitly. No proof assumes Choice, a history, a
time parameter or a number system.
