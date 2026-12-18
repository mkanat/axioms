# Can One Formula Recognize Membership?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

The construction in [Membership Before Writings](membership_before_writings.md)
uses repeated pairing. Could we dispense with that test by looking at more
Collections or by using a different interpretation of membership?

For every fixed finite stock of at least three individuals we give lawful
answers to all Similarity questions at that stock. In this example no
first-order formulas on participants can interpret even Empty Set and Pairing
together. We allow every participant as an input to a question, all structural
groupings, parameters, tuples and identifying several representatives of the
same set. We explain why Stability still holds and why the result changes when
we use repetition as a relation in its own right.

## 1. How much can we ask in a single formula?

Suppose we try to define $x\in y$ by asking whether $x$ gives a particular
answer about two alternatives determined by $y$. If different participants
$x,x'$ both qualify, then by
[Agreement](../../space/space_from_reason_alone.md#29-agreement) their
Collection qualifies too whenever the questions are legal. If the three are
different objects of the interpretation, we could never obtain exactly the pair
of $x,x'$ in this case.

It would be easy to change the test. Ask about the proposed member as an
alternative too. Let the Observer group it with other participants. Ask whether
**there exist** further participants giving certain answers, or whether **all**
participants meeting one condition meet another. How far can this go?

Take the
[formation and comparison laws](../../space/formalized.md#8-formation-and-domain)
at a fixed stock. For identity use the structural formulation by bracket
replacements, including both directions of its criterion. We allow the following
language.

- Variables range over all individual Entities and finished Collections at that
  stock. We may ask for identity, whether a participant is an individual and
  which individuals occur in it.
- We may group two participants, with $[x,x]=x$ as a repeated reference. We may
  test actual formation by requiring different participants.
- We may ask whether a Similarity comparison is legal and which answer it gives.
  We may use any finite collection of fixed parameters.
- Use any first-order formula with these operations, including nested
  quantifiers and negation. Each formula has fixed finite length. Quantifiers
  have no bound on the depth of the Collections they inspect.

An interpretation specifies a domain of tuples of some fixed finite length, an
equivalence relation on them for set equality and a membership relation
respecting that equivalence in both arguments. Each specification is a formula
of this language. The case of one participant with actual identity is included.

**Theorem.** For every fixed finite stock of at least three individuals there is
a lawful system of answers at which no such interpretation with at least two
different sets satisfies Pairing. In particular none satisfies Empty Set and
Pairing together.

The same conclusion holds if we also allow a predicate for the particular family
of Collections used in
[Membership Before Writings](membership_before_writings.md#2-a-question-about-a-whole),
as we show in §3.4.

We prove this with elementary arguments about finite groupings and finite
calculations. The calculations describe a limitation of the formulas. They
impose no restriction on the decisions available to the Observer.

## 2. One lawful system of answers

### 2.1 Two colors for a comparison

Use two signs $L,H$ for the purposes of constructing answers. A color is a
finished bracket description on those signs. Identify colors by the same
structural replacements as for participants. We can compare any two colors. Pad
by repeated references to a common final layer and match the occurrences of $H$.
The one with excess occurrences is higher. When neither has an excess, the
occurrences of $L$ match too.

By the
[permutation proof](repeating_collections_without_arithmetic.md#21-a-fact-about-brackets)
and
[strict matching test](the_greatest_member_under_selection.md#11-the-structural-test-we-use)
this gives a linear order. For totality, pair off occurrences until one side
runs out. Padding preserves the result and the replacements preserve matches.
Pairing preserves weak order in each argument and preserves strictness when
either comparison is strict and the other weak. In particular the bracket of
unequal colors lies strictly between them. This uses matches of finite
occurrences throughout.

Assign distinct colors to the individuals. For instance use $L,H$, then $[L,H]$,
then repeatedly pair the last with $L$ until there are enough. This is a finite
prescription for a possible system of relationships. The colors are devices for
specifying answers. They are neither new Entities nor extra qualities to which a
question can refer.

Compute the color of any participant by substituting in a description. The
bracket identities ensure independence of the description. Two participants of
the same color retain their separate structural identities if their individual
occurrences differ.

For a legal question take the following rule.

- Alternatives of the same color always tie.
- For colors $p<q$ of the alternatives, compare the subject's color with
  $[p,q]$. Below it the lower alternative is favored, above it the higher is
  favored and at it the answer is a tie.

For example with three individuals of colors $L,H,[L,H]$, take the first and
third together against the second and third together. All three individuals can
answer this one question. They favor the first alternative, favor the second and
tie, respectively.

### 2.2 Verifying the laws

Use exactly the
[Participation](../../space/space_from_reason_alone.md#28-participation) test on
the original individuals, irrespective of color. The rule gives a unique answer
for every permissible question, with no priority among questions or between
alternatives.

**Transitivity.** For three different alternative colors $p<q<r$, the three
dividing colors satisfy

$$
[p,q]<[p,r]<[q,r].
$$

As the subject passes these in order, the preference orders, best first, are
$p,q,r$ then $q,p,r$ then $q,r,p$ then $r,q,p$. At each dividing color just the
two changing places tie. Equal colors of alternatives are interchangeable in
this check. Restricting the rule to legal comparisons preserves each required
implication.

**Agreement, Balance and Affinity.** Two subjects on the same weak side of a
dividing color have their bracket on that side, strictly if either is strictly
on that side. A Collection has the dividing color of its members.
Distinguishable subjects must have unequal colors. For $p<q$ the dividing color
between $[p,q]$ and $q$ is strictly above $p$. Thus the lower member favors the
Collection over the other member. Reversing the order gives the other strict
preference.

We will need the following elementary fact twice.

**Preserving a strict comparison.** In a fixed bracket expression replace an
input of color $y$ by a color obtained by starting at $p$ and repeatedly
bracketing with $y$. Any given strict comparison of two such expressions at the
original input still holds after sufficiently many repetitions.

To see this, pad the original comparison to a common layer, with the occurrences
of the input indicated. At a greater depth every old occurrence of $H$ supplies
a full block of occurrences. In particular each strict surplus supplies a full
block. But in the replacement for one input only one copy of $y$ among repeated
copies is changed to $p$. Pad $y,p$ alike before this calculation. Thus the
possible loss across all changed copies on the two sides together fits in a
**fixed** finite group of places, independent of the repetitions. A block
doubled repeatedly can exceed any such group, by adding at least one place at
each doubling. The original strict surplus then survives. The argument works
also for several specified replacements made together. Use the same depth for
all the repeated pairings.

**Separation.** Given two individuals $A,B$ of colors $p<q$, choose a third $C$.
Starting at $C$ repeatedly pair with $A$ to get $U$. Do the same with $B$ to get
$V$. After sufficiently many steps the colors of $U,V$ are still in the order of
$p,q$, and their dividing color lies strictly between $p,q$. Apply the fact just
proved to $p<q$ and $p<[p,q]<q$ with the replacements on the alternatives. Thus
$A,B$ answer differently. For the question at $A$ use $C,B$ from $U,V$
respectively. At $B$ use $A,C$. The supports guarantee distinct participants.

**Stability.** Suppose the subject $P$ favors $U$ over $V$. This is given by two
strict comparisons, the order of the alternatives and the side of their dividing
color on which $P$ falls. Both persist when we start at $P$ and pair often
enough with $V$. Call the result $T$. The original representatives for $P,U,V$
still work for $P,U,T$. The strict color order separates $T$ from $U$. Also
$P\ne V$ as participants. Some individual has unequal occurrences in the
original descriptions after matching at a common depth. The strict matching test
on this individual keeps every new participant strictly between $P$ and $V$ in
that test. Thus all actual pairings are legal and $T\ne P$. The required final
comparison is permissible. No intermediate comparison is needed.

This verifies the
[comparison laws](../../space/formalized.md#9-laws-of-comparison). In particular
the proof of Stability places no uniform bound on its number of pairings.

## 3. Recognizing participants by finite calculations

We need a way to reason about every formula at once. For this proof only, we
will write down a participant in columns. In a tuple use a column for the same
depth across all the participants, padding at the end with absences. Our claim
will be that each fixed formula admits a test reading these columns with only
finitely many possible states, independent of the depth. The tests need not
share a bound.

### 3.1 A column for each depth

Pad a description to a full tree. For a given individual start with one block
for each of its final occurrences. Whenever we have two blocks at the same
depth, join them into a block one level nearer the root. Do this from the last
depth toward the root. Record presence at exactly the depths at which a block
remains unpaired, including the root if appropriate. Use one such record for
each individual. The word for the participant has one column at each depth, root
first, giving the presence or absence for each individual.

Joining corresponds to putting two identical full blocks together by a
permutation of final occurrences. All joins preserve the matching test. Padding
further makes no difference since the new copies immediately join back. To see
uniqueness, consider two records of one individual at the first differing
column. The one with a block there has strictly more final occurrences of that
individual, regardless of what follows. Split the block. One child can match the
other record's next block if present, leaving the other child for all remaining
depths. Repeat to the last depth. There is still an unmatched occurrence. Thus
equality of all records is exactly structural identity, and the first differing
column gives the direction of strict matching on that individual.

We may pad by any number of all-absent columns at the end. With these removed,
each participant has exactly one word.

### 3.2 Which words and which groupings?

**Domain.** Starting at the deepest column, take the blocks indicated there and
join in pairs, irrespective of individual. At each successive column include all
the incoming joined blocks. Require no leftover block below the root and just
one block at the root. For a word of a participant this always succeeds. Erase
the individual labels. The joins within each individual were legitimate
preliminary joins on this single record. Completing the joins must give exactly
one root block by §3.1, since expanding all the blocks fills the original full
tree. Conversely the successful joins themselves exhibit a tree. Use homogeneous
subtrees for the original blocks. Collapse any repeated references. Its records
are the supplied ones by §3.1.

Only boundedly many blocks are carried. If there are $m$ individuals, each
column brings at most $m$ original blocks, and at most $m$ carried blocks can
therefore produce at most $m$ new pairs. The calculation uses finitely many
states. The letter $m$ counts places used by this proof. It assigns no share to
an individual.

**Grouping.** To check $c=[a,b]$, move the records of $a,b$ one column deeper.
For each individual join their blocks, now joining only blocks of that
individual. The unpaired blocks must be exactly the record of $c$ for that
individual. The same carry bound applies. A shift by one column requires
remembering only one adjacent column. Allow an extra all-absent column at the
end before shifting. Test $a\ne b$ as well when checking actual formation.

**Individuals and Participation.** A root block on a record specifies the
corresponding individual. Presence anywhere on the record tests support. For
Participation test the three inequalities and try each of the finitely many
assignments of distinct individual representatives.

**Colors.** To recover a participant's color it suffices to compute the record
of $H$ after substitution. At a block for a given individual insert that
individual's fixed record of $H$, starting at the depth of the block. This
follows by expanding the block and substituting the same color at all its
leaves. Repeated equal references reduce to that color. Join all the resulting
$H$ blocks as before.

The deepest assigned color has a fixed finite depth. Only that many neighboring
columns and the current one can supply blocks at a column. Thus there is a fixed
bound on the new blocks there. The same bound suffices for carries by the
argument for the domain. Pad enough at the end for all the insertions. The first
differing column of two normalized $H$ records compares the colors. To get the
dividing color use the grouping test on the alternatives. This verifies the
Similarity test of §2 with finitely many states.

### 3.3 From the primitives to every formula

We give details because existential questions may have witnesses much longer
than the supplied participants.

A test reading backwards can be read forwards. Begin with the possible accepting
states of the backwards test. At each column keep all their predecessors under
that column. Finish by checking for the original starting state. All groups of
states needed here fit into finitely many possibilities by successive retention
or omission. A special test at the root and a fixed amount of extra blank
padding can be incorporated at the endpoints.

For a conjunction keep both states. Negation reverses acceptance on valid
inputs. For an existential quantifier, include the validity check on the
witness. At each column keep all states reachable by any choice of the hidden
record there. After the visible columns finish, allow any finite continuation
with the visible records absent. Close the current group of states under those
steps until none can be added. Accept if an accepting state is present. Each
state added has a finite way to reach it, and every finite witness is covered.
This gives exactly the required test.

Parameters can be supplied on fixed records and checked against their finite
words with trailing absences. Hide these records by the same existential test,
which also handles parameters longer than all visible inputs. For composite
terms introduce variables for their results and use the grouping test. This
proves the claim for all the formulas in §1 by induction. The same argument for
a smaller domain appeared in
[Questions About Whole Collections](questions_about_whole_collections.md#41-a-finite-calculation-derived-from-the-questions).

### 3.4 Even granting the domain of the finite construction

The argument also works if we allow a predicate for the family $D$ in
[Membership Before Writings](membership_before_writings.md#2-a-question-about-a-whole)
for fixed $X,R$. Indeed, the family starts at $X$ and uses either $[X,[X,t]]$ or
$[R,[X,t]]$. Starting at the root, guess one of these forms or the final $X$. In
either continuing case insert the two fixed participants at their indicated
depths and begin the next guess two levels deeper. Stop exactly once with $X$.
These instructions have only finitely many stages to distinguish at a column.
Require a finish, allowing further guesses beyond the displayed word by the
continuation test in §3.3.

For each individual verify the resulting record by the bounded insertions and
joins of §3.2. Each fixed insertion has bounded depth and only boundedly many
overlap at any column. One can check the guesses in forward order, the joins in
reverse order, and use §3.3 to combine the checks and hide the guesses. Every
successful finite guess exhibits a construction and conversely.

This is a proof about the power of the language even with that extra predicate.
It does not assert that the original language defines $D$.

## 4. Pairing supplies too many different outputs

Suppose now that we have the formulas in the theorem, including the domain and
possibly a new equality. For valid tuples $x,y,z$ the formula

$$
\forall t\ \big(t\in z\ \longleftrightarrow\
(t=x\ \lor\ t=y)\big)
$$

uses the proposed membership and equality, with $t$ restricted to the proposed
domain. Include the validity of all three inputs in this test. By §3 it can be
read with some fixed finite number $s$ of states.

**Lemma.** If the words of $x,y$ have length at most $n$ and there is any
successful $z$, there is one of length at most $n+s$.

_Proof._ Take a successful output of shortest length. If its length exceeds
$n+s$, in the portion after $n$ the test visits a state twice. Delete the
intervening nonempty stretch of columns. Both input words were already blank
there. The test still accepts, so in particular the shorter output is valid.
This contradicts minimality. $\square$

We do not need a rule selecting representatives. Even if different outputs are
interchangeable under the proposed equality, every pair of represented sets now
has a short representative for its result.

For each length $n$ let $M_n$ count how many different sets have some
representative of length at most $n$. This is a finite count. One can group the
finitely many words by the proposed equality. If a column on a tuple has $K$
possibilities, then

$$
M_n\leq K^n
$$

by padding to length $n$. Here we use ordinary finite counts to bound a
calculation, independently of the contribution laws. Take $K$ at least two.

For every unordered pair of these sets, including repeated inputs, Pairing
supplies a result at length at most $n+s$. Distinct unordered pairs give
distinct sets because their membership answers differ. Consequently

$$
M_{n+s}\ \geq\ \frac{M_n(M_n+1)}{2}.
$$

For completeness, each different-input pair is counted twice among the ordered
pairs and each repeated-input pair once. Adding a second copy of every
repeated-input pair before grouping in twos gives this bound.

If two different sets are available, both occur by some common length. From then
on the lower bound increases the count by at least one at each step of length
$s$. Hence at some length $l$ the count exceeds $4K^s$. After that, at each step
the count grows by a factor greater than $2K^s$, whereas the word bound grows by
a factor of $K^s$. After finitely many steps we exceed the word bound, since
repeated doubling exceeds $K^l$. This contradiction proves the first claim.
Empty Set and Pairing already give the empty set and its singleton as different
sets, proving the second. $\square$

We used only that membership respects equality, so two outputs with different
members cannot be identified. We never needed Extensionality, which says that
outputs with the same members must be identified.

## 5. Why the repeated question matters

The obstruction applies to arbitrary finite nesting of quantifiers over **all**
participants. It even lets a set have arbitrarily many representatives. Their
lengths matter in the proof because for each fixed formula the shortest
successful output can exceed the longest input by only a bounded amount.

Consider now the
[test on two atomic parts](membership_before_writings.md#52-what-repeated-pairing-adds).
Supply two wholes in $D$, each with two atomic parts. Does repeated pairing with
$X$ turn the first into the second? The test can say that two different pairs of
atoms have the same spacing. It works on pairs arbitrarily far apart.

If that relation were definable here, we could use §3.4 and the
[single formula for membership](membership_before_writings.md#53-checking-the-correspondence)
to get Pairing with distinct sets, contradicting §4. Thus even this restricted
repetition test is unavailable by the formulas of §1 in our example. Yet the
system satisfies Stability. The demand that a strict answer recur at some finite
step and the power to recognize arbitrary endpoints by a fixed formula have
different consequences.

This proves a limitation on **uniform first-order interpretations at a fixed
stock**. It leaves open arguments that reason about finished iterations in their
own right, allow other operations on proofs or use changes of stock. It makes no
claim that the space axioms forbid such reasoning. It does show why changing the
spelling of an object or looking for a cleverer combination of the same static
questions cannot by itself yield a general derivation.
