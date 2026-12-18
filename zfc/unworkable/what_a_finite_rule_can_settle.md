# What a Finite Rule Can Settle

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Three Rules give answers for as many steps as we care to take. When can a single
finished Collection comparison determine whether the answers will always agree?

We do this for three autonomous finite tables. The result can itself be written
as a table. A Rule with a short description can also keep enlarging its working
record. We give such a Rule for proof search and prove an exact criterion for
replacing it by a finite table. Applying the criterion to ZFC identifies which
part of a proposed proof of consistency still needs justification.

## 1. A pattern with a finite description

Here is a Rule. Start with a blank sheet. Write a blank symbol. Then, on each
new sheet, keep every symbol on the previous one and add all possible ordered
pairs of those symbols. Regard an ordered pair as a new symbol written with
brackets.

A different Rule starts with a blank symbol, shows a zero, switches to a second
symbol, shows a one and switches back. We can write both Rules in a sentence.
The second needs only two possible states. The first will eventually handle any
finite bracket expression we give it.

The
[time paper](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
considers a Rule under which a specified change can trigger further creation or
change. Here we study the logical part of that proposal. An instruction can be
applied again, and a proof can cover every finite number of applications. We
assume no physical clock, history of past events or law ensuring that arbitrary
moves of Entities can be carried out. The two kinds of Rule above refer to
writings.

A writing is a blank $o$ or an ordered bracket $[a,b]$ of writings. A list uses
$o$ for the end and $[a,b]$ for the entry $a$ followed by the list $b$. Order
and repetition in the _writing_ are significant. The
[code for a writing](comparing_families_of_rules.md#11-how-do-we-compare-addresses)
uses two letters, so that even $[o,o]$ never requires forming a Collection of
two copies of one participant.

## 2. Three finite words on three individuals

First we want a comparison whose answer the space laws force once we have made
three initial decisions. We will put all three words in its subject. For the
alternative of letting the marks themselves belong to separate groups, see
[One Comparison of Three Infinite Patterns](one_comparison_of_three_infinite_patterns.md).
The test below uses only finitely many given bits, including in its setup.

Take distinct individuals $A,B,C$. Set $M=(A,B)$, $U=(A,C)$, $V=(B,C)$. Decide
that $A$ favors $U$ over $V$, $B$ favors $V$ over $U$, and $M$ ties them. These
decisions are jointly possible, for instance with positions $0,1,1/2$ in that
order for $A,B,C$.

Use the following notation from
[Comparing Two Patterns with Collections, §2](comparing_two_patterns.md#2-two-fixed-alternatives).
The empty word is $e$ and a bar exchanges $L,R$.

$$
T(e)=M,\qquad T(Lp)=(A,T(p)),\qquad T(Rp)=(B,T(p)).
$$

The earlier proof uses regrouping and Agreement to show that $T(Lp)$ favors $U$
and $T(Rp)$ favors $V$. The subject

$$
S(p,q)=(T(Lp),T(R\bar q))
$$

compares $p,q$ by their first different letter, with $L$ preceding $R$. The
earlier proof checks Participation and the distinctness of both members of every
actual pairing.

**Theorem 1.** Write each zero as $LL$ and each one as $RR$. For three bit
strings of the same finite length let $p,q,r$ denote the resulting words. Form

$$
Z=\big(S(Lp,Rq),S(Rp,Lr)\big).
$$

Ask $Z$ about $U,V$. Every lawful extension of the three decisions gives a tie
precisely when all three strings agree. At the first nonunanimous column the
first string's bit decides the answer, zero for $U$ and one for $V$. Appending
any further columns preserves a strict answer.

_Proof._ The two members of $Z$ give opposite strict answers, so they are
distinct. The subject has only $A,B$ as contributors. The alternatives also use
$C$, and the three roles can supply $A,C,B$ in that order.

Consider the auxiliary description

$$
K(p,q,r)=(T(p),(T(\bar q),T(\bar r))).
$$

In identities we may use $(x,x)$ to stand for $x$. Only the displayed formation
of $Z$ needs to be executed. When two auxiliary subjects coincide, their
combination denotes that same subject and keeps its answer. Otherwise we use
Agreement on the distinct subjects. Use exchange $((a,b),(c,d))=((a,c),(b,d))$
and its consequence $(a,(b,c))=((a,b),(a,c))$. Each $S(v,w)$ regroups to
$(M,(T(v),T(\bar w)))$. Applying this to both members of $Z$ gives

$$
Z=(M,(M,K(p,q,r))).
$$

In detail, after collecting the two outside copies of $M$, the inside pair has
the form $((A,(T(p),T(\bar q))),(B,(T(p),T(\bar r))))$. Exchange groups $A,B$
into $M$, and the two copies of $T(p)$ combine by the same identity. Adding a
tied subject $M$ preserves the answer.

For a common leading letter, the first entry of $K$ begins with one endpoint,
and the two reflected entries begin with the opposite endpoint. Exchange gives
$(M,K(p',q',r'))$ with that letter stripped. When the words run out together,
the result is $M$.

At a first difference suppose the first string has zero. At least one reflected
word now starts with $LL$. Put it second by swapping the inner pair if needed.
With $x,y,z$ denoting the remaining marks the identity is

$$
((A,(A,x)),((A,(A,y)),z))=(A,(z,(x,(A,y)))).
$$

Indeed exchange after swapping $z$ to the front of the inner pair gives
$((A,z),((A,x),(A,(A,y))))$, which contracts to the right side. Distribute its
outside $A$ twice. The three resulting subjects $(A,z),(A,x),(A,(A,y))$ all
favor $U$. Agreement gives the result. For one, exchange $A,B$ and $U,V$. Only
the first difference entered the argument. $\square$

In particular a strict preference here has meaning even if the three patterns
are represented just by symbols and the Observer has never drawn a line.

## 3. A finite test of every future step

Use a starting state and a finite table. Each entry gives a state, its output
bit and the next state. Use the first matching entry. A missing state answers
zero and stays put. All states are finite writings. The table itself has a
finite writing.

**Theorem 2.** From the three tables alone we can prepare an instance of Theorem
1 that ties exactly when the three Rules agree at every step.

_Proof._ For each table list its starting state and all the destinations in its
entries. This list contains the start and is closed under the transition,
including at missing states. Make a list $L$ of all triples with one entry from
each list. To form it we can loop through three finite lists and write
$[a,[b,c]]$. Its length is only a bound. Repetitions do no harm.

Start at the joint initial state. For each entry of $L$, record the three
current bits and move once. Compare the three resulting strings by Theorem 1.

To see why this suffices, suppose we visit a new joint state at each recording.
Each new state uses up at least one place in $L$. We can cross out its first
remaining occurrence, since none of its occurrences was crossed out by a
different state. By the end there is no place for a further new state. Otherwise
a state already repeated during recording. In either case we have a first repeat
by the next state at the latest. Every state up to that repeat has its successor
among those states. Induction on any further list of steps now puts the current
state among the recorded ones. All three outputs are determined by that state.
$\square$

For example, compare a table alternating zero and one with a cycle of four
states showing zero, one, zero, one and a third table alternating like the
first. They tie even with unrelated state names. Change the fourth output of the
longer cycle to zero. The fourth column decides the comparison.

A second comparison can use the result. Write the one-state table that always
says one for a tie or always says zero for a strict answer. This really is
another table in the same language. It carries the truth of the agreement claim.
It discards the original three patterns.

## 4. A short Rule with growing memory

Let $P$ be a sentence in the language of sets. A proposed certificate for $P$ is
any finite writing. Use the [proof checker](checking_a_set_theory_proof.md) for
ZFC including the specified classical citations. Write $H(P)$ for the
proposition that some writing passes. We use the checker as a finite test of
syntax. Accepting a citation to Power Set, for instance, requires recognizing
the formula. It requires no power set in the proof about the checker.

Start with an empty file. In each round keep the old entries, add the blank $o$,
and add $[x,y]$ for every ordered pair of old entries. At each stage, including
the initial one, report one if some current entry passes the check for $P$ and
zero otherwise.

Every writing occurs. The blank occurs after one round. Given bounds for $x$ and
$y$, perform both lists of rounds one after the other, then one more round. Both
entries were present before the last round, so the bracket is now present. This
induction on writings works starting from any file. There is no fixed finite
list of all entries that will occur. Such a list would itself be a writing and
would have to occur on itself. Each entry is a proper part of the list.

Although this Rule can reach arbitrarily large files, its report can only change
once. That gives a tempting suggestion. Could a finite table always tell us just
as much?

**Theorem 3.** For a particular $P$ the following are equivalent, without a
general case principle in the reasoning about the checker.

1. Some autonomous finite table gives the report of the growing file at every
   finite stage.
2. There is a finite stage by which a passing certificate occurs if one exists
   at all.
3. We have $H(P)\lor\neg H(P)$.

_Proof._ From a correct table take the list of its start and destinations. Run
the file expansion once per list entry. If any certificate ever passes, the
table eventually reports one. By the single-table version of the proof of
Theorem 2, the state reporting one already occurred during the listed steps. By
the simulation claim and persistence of successful checks, the file at the
stated bound reports one. This proves 2.

Test the file at the bound. A yes gives a certificate. A no excludes any such
certificate by 2. This proves 3.

From a certificate use the explicit inclusion bound for its writing. Record the
actual reports up to that stage and thereafter stay at one. A finite chain of
states followed by a loop implements this table. If no certificate exists, the
one-state zero table works. This proves

1. $\square$

### 4.1 A table for each sentence

There is a difference between proving existence separately at every $P$ and
supplying a function giving a table on input $P$.

A function giving correct tables yields a function giving bounds by the first
step of the proof. Conversely from a function giving bounds, run the finite test
to the specified bound and use the recorded chain and loop on success or the
constant zero table on failure. The two transformations are explicit. They also
turn a program of one kind into a program of the other kind. No step chooses a
function from a proof that there is a table for each $P$.

### 4.2 A universal agreement that we can prove

A proof about all inputs can succeed even without a bound on the sizes of those
inputs. Fix a target writing. For each proposed proof writing record three bits.

- Check it in the original format for Separation and Replacement.
- Translate it to use just partial Replacement and check it there.
- Translate the second proof into the format permitting an explicit Separation
  citation and check it there.

Use the readers without separate classical citations for this example.
[The proof translations](one_scheme_for_separation_and_replacement.md#3-what-the-checker-verifies)
preserve acceptance and rejection on each writing. The inserted derivation
returns the old premise to the old proof. A malformed premise gives a rejected
writing, and an invalid old argument is still required to pass. Thus all three
answers agree on every writing. This proves that _every_ finite list gives a tie
in Theorem 1. We have used the way the three checks are related. Testing more
and more individual writings would not by itself give this conclusion.

## 5. Could this prove ZFC?

Take $P$ to be falsity. Suppose we have a table and a proof that it reproduces
the report of the growing file. Compare it with two tables that are always zero.
By Theorem 2 this comparison ties exactly when no certificate for falsity passes
the ZFC checker.

Now suppose we propose the always-zero table in the first place. The comparison
is easy. The entire consistency claim is in the proof that this proposed table
simulates the search. Conversely, merely knowing there is _some_ correct table
also allows the case in which a certificate for falsity eventually passes.

Under the proof cases of
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md),
proving that the zero table works would justify the one interpretation of all
the axioms, including both schemes and Choice. These cases allow
$H(P)\lor\neg H(P)$ for each sentence. Theorem 3 identifies their exact content
for the simulation problem. They do not select the negative answer for falsity.

The result narrows what we should ask of a finite Rule. For this route to ZFC we
need an invariant of the checker establishing that **every** accepted derivation
avoids falsity. A new representation would have to justify such an invariant or
establish the translated axioms by some other argument. The distinction between
a finite description and a finite list of possible states matters even when the
only output is one bit.
