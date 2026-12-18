# What Remains When We Erase the Names?

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

An Entity has no inherent identity. Did we make the consistency problem harder
by giving a separate name to each example used in a proof?

We give a test with no named examples. A finite drawing records just membership
and which places are available to a question. Even equality can be read from
membership. The test has exactly the strength of the earlier consistency
condition. When we return to the earlier problem, we can require identical
answer patterns to use the same example.

This change in viewpoint also solves a class of previously unsettled tests. We
can let Infinity supply its witness to the other axioms and feed arbitrarily
many of their results back into Infinity. The proof preserves relationships
while changing what the names refer to. We specify where it still fails to
settle the general case.

## 1. What does a letter commit us to?

The [space paper, §3](../../space/space_from_reason_alone.md#3-creation) says
that Entities have no identity or qualities. The letters we give them are
conveniences. [Difference](../../space/space_from_reason_alone.md#4-difference)
allows Entities that are different from each other.
[Selection](../../space/space_from_reason_alone.md#25-selection) gives no
priority to the order in which we write them.

Consider just the question of forming a Collection. The description $(A,B)$
survives an exchange of the letters. It would cease to be a permissible grouping
if we made both letters stand for one Entity. So there is a difference between
exchanging two roles and identifying them. The distinction lives in the
requirement on the pair. It needs no intrinsic property of either Entity.

Our
[earlier test](which_substitutions_could_give_a_contradiction.md#2-a-finite-test)
went much further with names. It gave each occurrence of a quantifier a letter
for its example, depending on the surrounding arguments. Different letters were
always allowed to refer to the same value. What required justification was that
repeated uses of a letter had to keep that value, even when we could have used a
different example of the same pattern.

Here is the question that matters for the
[common interpretation of ZFC](one_interpretation_on_finite_writings.md). Let
$C$ mean that every proposed classical ZFC certificate for falsehood fails the
finite proof check. Can we formulate a condition equivalent to $C$ using only
relationships, without selecting examples at all?

### 1.1 Two kinds of relationship

In space, [Separation](../../space/space_from_reason_alone.md#32-separation)
requires distinct individual Entities to be distinguishable by Similarity once
there are at least three. The paper explicitly makes a separate provision for
Collections. We will not identify two Collections simply because they give the
same answers as subjects.

In the proposed set interpretation we have a different requirement. If two sets
differ, some candidate member must belong to one and be missing from the other.
This is the content we want from Extensionality. We put it to the test. We
assume no way to turn an arbitrary membership claim into a single Similarity
question.

All the drawings below are finite writings. They can be coded on two individuals
by the
[structural word construction](../support/repeating_collections_without_arithmetic.md#71-writing-any-finite-list).
We use no numerical version of Equal Contribution. The indices on lists and
layers let us refer to positions in a finished proof. There is no history of
creation or of previous decisions in the construction.

## 2. A test with no designated examples

Give a finite list $F$ of closed set axioms, including Extensionality. We may
always add it to a list. Write $q$ for the greatest nesting depth of quantifiers
in those formulas. More precisely, atoms and falsehood have depth zero, a
connective takes the greatest depth of its parts, and a quantifier adds one to
the depth of its body.

Ask for any finite number $h$ of steps, with at least $q+1$ steps. Draw one
finite array of places, with arrows for membership. Write $x\to y$ for the arrow
saying that $x$ belongs to $y$. Forbid directed cycles, including loops. Mark
nested ranges of the places

$$
D_0\subseteq D_1\subseteq\cdots\subseteq D_h.
$$

Begin with a single place in $D_0$. All places occur in $D_h$. A place can be in
several ranges. Keep the arrows fixed throughout. The ranges specify which
questions we will check together.

### 2.1 Reading equality

For $x,y$ available in $D_i$, with a next range, give the answer to $x=y$ by the
following test.

$$
\text{For every }z\text{ in }D_{i+1},\qquad
(z\to x)\ \longleftrightarrow\ (z\to y).
$$

Require that a yes implies agreement on **all** incoming and outgoing arrows
throughout $D_h$. This includes arrows to or from places beyond $D_{i+1}$. Thus
a distinction used anywhere in the drawing between two objects already available
together must have a witness among the next candidates.

We could merge places having the same incoming and outgoing arrows. Take the
union of their range markings. Every old arrow between classes is well defined
since replacing either endpoint preserves its presence. A cycle after merging
would lift to a cycle before merging, since any representatives work. Every
question has the same answer on the merged drawing. For quantifiers each old
candidate has an image and every new candidate in a range has a representative
in that range. This proves the assertion by induction on the question. After
merging, equality as read above is exactly agreement of places wherever equality
is asked.

### 2.2 Reading a formula

At range $D_i$ let the free arguments of a formula $B$ be available there. Read
it when $i+\operatorname{depth}(B)<h$, reserving a further range for equality.
Write the answer as $[B]_i$.

- For membership inspect the arrow. For equality use §2.1.
- Use the usual truth tables at the current range.
- For $\forall x\,B$ require $[B]_{i+1}$ at every candidate in $D_{i+1}$. For
  $\exists x\,B$ require it at some candidate there.

Require the following two properties.

1. **Agreement across ranges.** For every subformula of $F$, including the whole
   formulas, and every assignment from $D_i$, moving the question from $i$ to
   $i+1$ with those same arguments preserves its answer whenever both readings
   are defined.
2. **Citations.** Each formula of $F$ gives yes at the first range.

There is no column marking which candidate was responsible for a yes, and no
rule for breaking ties among possible witnesses. Renaming all the places or
reordering the display changes none of the tests.

### 2.3 A finite bound

There is even a sufficient size bound for the search. Start with one blank
position. At each step keep the current positions. For each quantifier
occurrence in $F$ allow one additional position per tuple of current positions
for its enclosing variables. An empty tuple gives one possibility. Repeat for
the requested steps.

These are bounds on the space available at each range. We assign no meaning to
individual positions in this calculation. We can try all drawings within the
bounds by finite branching. Each condition in §2 can be checked by following
finite lists.

**Theorem 1.** $C$ holds exactly when every such request $F,h$ has a drawing.
The same equivalence holds with the bounds of §2.3 imposed and with them
omitted.

## 3. Removing the letters and putting them back

We use the
[finite substitution theorem](which_substitutions_could_give_a_contradiction.md#22-which-substitutions-matter).
Here is exactly the result needed. Start with a letter $o$. For a quantifier at
occurrence $j$ and a tuple $u$ of letters for the enclosing binders, we may
write the letter $d_j(u)$. The arguments are proper parts of the writing. Read
each quantified formula at its designated example $d_j(u)$, continuing down the
formula. Let $|B|_u$ denote this reading with enclosing arguments $u$.

A test asks that all citations read true. It can also specify any finite list of
trials $t$, each at some $j,u$. With $B$ denoting the body, require

$$
\begin{aligned}
\forall x\,B\quad &\text{requires}\quad
 |B|_{u,d_j(u)}\ \Rightarrow\ |B|_{u,t},\\
\exists x\,B\quad &\text{requires}\quad
 |B|_{u,t}\ \Rightarrow\ |B|_{u,d_j(u)}.
\end{aligned}
$$

The values of all letters in one test must give a single finite diagram of
equality and membership. Equal letters can be interchanged in either argument of
membership. After identifying equal letters, membership has no cycles. These are
exactly the diagrams realizable by
[ordinary finite lists](which_substitutions_could_give_a_contradiction.md#23-why-trying-finite-lists-is-a-finite-problem).

The earlier theorem says that $C$ is equivalent to solvability of every such
test. Its proof turns a failure into a deduction from the cited axioms and some
further available citations, and turns a deduction of falsehood into a failed
test. The axioms of the target theory supply instructions inside that deduction.
No truth assumption about them enters this equivalence.

### 3.1 From letters to relationships

Assume $C$. Start a list $L_0$ containing just $o$. Form $L_{i+1}$ by retaining
$L_i$ and appending all $d_j(u)$ with $u$ from $L_i$. Keep only one copy of a
repeated writing. Continue through $L_h$.

Take one test with all citations of $F$. At each step include every request at
$j,u$ with $u$ from $L_i$ and trial $t$ from $L_{i+1}$. There are only finitely
many. Take a solution. Include all the letters in the lists, giving any unused
ones the value of $o$. Take the distinct values in each $L_i$ for $D_i$ and keep
the membership arrows among them.

**Why does equality have a witness?** Take two letters from $L_i$ with different
values. In the reading of Extensionality try the first at the first universal
and the second at the next universal with the first supplied. Both requests were
included. At these arguments we now have the reading of

$$
\big(\forall z\,(z\in x\leftrightarrow z\in y)\big)\to x=y.
$$

Its consequent is false. The designated example for the remaining universal
therefore gives opposite membership answers. It belongs to $L_{i+1}$, since its
only parameters are the two given letters. This works even at the last step.
Thus §2.1 reads equality correctly.

Now for every occurrence $B$ with arguments from $L_i$ the reading $[B]_i$ at
their values equals $|B|_u$ whenever the former is defined. Prove this by
induction on the formula. At a universal the designated example belongs to the
next list, and a yes there implies a yes at every trial from that list. At an
existential any yes on the list implies a yes at the designated example, which
itself occurs there. Use the induction hypothesis on the bodies. The atomic and
connective steps follow by construction.

For an assignment from $D_i$, give each argument a representing letter in $L_i$.
Those same letters remain in $L_{i+1}$. Thus when both readings are defined they
agree with the same designated reading. The citations also agree, and the lists
give the bounds in §2.3.

### 3.2 From relationships to letters

Conversely suppose we have the drawings, with no size restriction. Take any one
of the earlier tests. Add Extensionality to the citations if necessary. Expand
every reading in advance, recording each call for a designated letter, including
calls where the bound variable is unused. Keep all trial letters, arguments and
subletters too.

Give $o$ depth zero. Give a designated letter depth one greater than the maximum
of zero and the depths of its arguments. Take $k$ at least one and at least
every recorded depth. Use a drawing with $h>k+q$. Merge agreeing places as in
§2.1. We will use $D_k$ as the common supply of trials.

Give $o$ the value in $D_0$. Process letters with their arguments already
assigned, keeping a letter of depth $r$ within $D_r$. For $d_j(u)$ of depth $r$,
all arguments therefore belong to $D_{r-1}$. Ask the following question at
**every** $x$ in $D_k$.

- At an existential, does $[B]_k$ give yes at $u,x$?
- At a universal, does $[B]_k$ give no at $u,x$?

Call the resulting string of answers the row. We compare rows at the same
candidates throughout, in whatever order we display them. A yes in the row means
the candidate is a witness or a counterexample, respectively.

**If there is a yes anywhere, there is one in $D_r$.** Indeed, a yes anywhere
says that the existential holds or the universal fails as read at $k-1$. Move
that quantified question back to $r-1$. Its arguments were already available
there. Agreement across ranges preserves the answer. Thus a suitable example
occurs in $D_r$ with the body read at $r$. Move that body reading forward to $k$
with this example fixed. The candidate still gives yes.

Use a candidate from the earliest range containing a yes. For an empty row use
the initial place. Make the selection the same for every identical row. For
example, for this finite proof we can put the places in a temporary order and
take the first of the earliest qualifying candidates. Every such order works.
There is no order in the statement of the test. This procedure also assigns
values to subletters we need only as arguments. It uses no choice over an
infinite family.

For a quantified occurrence used in an expansion, reading the body at the
selected place with range $k$ now gives exactly the answer of the quantifier at
range $k-1$. The latter agrees with its answer at $k$. Inducting on the
expansion therefore gives

$$
|B|_u=[B]_k
$$

at all the calls used in the original test. In particular the citations are true
by agreement with the first range. Every requested trial is in $D_k$, so both
kinds of implication hold. The membership diagram on these values is acyclic.
This solves the original test and completes the proof of Theorem 1.

### 3.3 What did the symbols cost us?

The construction proves more than agreement for repeated letters. Two
appearances of a quantifier may come from different axioms, use different
formulas and have different arguments. Whenever the same candidates qualify
throughout the common supply, **we can use the same example for both**. This
even covers an existential witness and a counterexample to a universal.

There is no requirement that this example be uniquely determined by the
relationships. If several candidates work we can leave them all in the drawing.
The earlier symbols made us select one. Theorem 1 shows that eliminating this
selection leaves the consistency question intact.

## 4. What must two parts agree on?

The distinction between a name and its relationships gives a way to solve more
tests. We work with the equivalent substitution tests of §3. Expand the
citations and requested implications. Each now mentions letters only at atoms.
Divide the requirements into two groups. A letter is shared if it occurs at
atoms on both sides. Merely finding one letter inside the spelling of another
does not make it shared.

Suppose we have a solution on each side. May we change the actual lists used in
the solutions and keep their recorded answers? Here are the exact conditions for
keeping both entire atomic diagrams.

1. Equality and membership agree on the shared letters.
2. In each diagram record on the shared values every path of positive length
   through membership, including paths through private values. The two records
   together must have no directed cycle.

Necessity follows by tracing the arrows in any joint solution. For sufficiency
take the two diagrams with equal letters already identified. Match the values of
the shared letters and leave the remaining places separate. Agreement ensures
that no answer within either diagram changes when we take all the indicated
arrows. Any cycle would have to pass between the diagrams. Breaking it at the
shared places would produce a cycle in the two records together. The combined
diagram is therefore realized by ordinary lists, as in §3.

As a result, **two solvable groups sharing just one letter always fit
together**. The original lists assigned to that letter can be entirely
different. With two letters a return path can matter. One group could require
$x\in u$ and $u\in y$, the other $y\in v$ and $v\in x$. The two groups can agree
that $x,y$ differ and neither belongs directly to the other. The paths still
preclude a joint solution.

There is a further consequence for a test selected minimal under deletion of
individual requirements. If it fails, every split into two nonempty groups must
have at least two shared letters. There is no need to treat a single shared
reference as an obstruction, even if it has many occurrences.

## 5. Keeping specified values while changing an interpretation

Recall the
[two list interpretations](which_substitutions_could_give_a_contradiction.md#51-two-ways-to-read-a-letter).

- In $H$ every list at every depth is ordinary. An entry is a member.
- In $S$ we allow a special flag. Starting with the ordinary empty list $e$,
  repeatedly form the ordinary list of all earlier terms of this sequence. Call
  the terms marks. A special list includes all marks as members as well as its
  written entries. Omit marks from its written entries. Write $W$ for the
  special list with no written entries.

In both interpretations use canonical lists, sorting the finite entries and
dropping repetitions. In particular $S$ also has ordinary lists with special
entries. We use letters $H,S$ here just for these two readings of membership.

The
[axiom checks](../support/repeating_collections_without_arithmetic.md#73-checking-the-axioms-together)
give $W$ as a witness to Infinity in $S$. The interpretation $H$ satisfies every
set citation other than Infinity. In particular its power set of a list is the
list of all its sublists. At any given formula, Separation and Replacement in
$H$ need only cases on the finite list and finitely many existential
eliminations. As in those checks, we use classical reasoning about the formulas.
We do not assume the existence of a set collecting all the names or the truth of
ZFC.

**Theorem 2.** Specify any finite list of values of $S$. We can give them
stand-ins in $H$ and a single translation $J$ from $H$ to $S$ such that

$$
\begin{aligned}
J(x)=J(y)&\quad\Longleftrightarrow\quad x=y,\\
J(x)\in J(y)&\quad\Longleftrightarrow\quad x\in y.
\end{aligned}
$$

Each stand-in is translated back to its specified value. This works on **all**
inputs of $H$, including any constructed after the stand-ins are fixed.

### 5.1 The case of one specified value

Suppose we want $W$ back. Pick a nonempty mark $m$. It is the list of all marks
before it. Translate $m$ to $W$. Translate every other list to the ordinary list
of its translated entries.

The earlier marks stay fixed. No other list translates to a mark. Indeed if the
output is a mark, every translated entry is an earlier mark of that output. By
induction every such entry was unchanged and precedes $m$. The input must
therefore itself be the output mark. It cannot be $m$, which has a special
output, or any later mark, which would contain $m$.

Ordinary outputs can be compared by comparing their entries, and only $m$ gives
a special output. Thus the translation is injective by induction. Membership in
an ordinary output is preserved and reflected by construction and injectivity.
For the exceptional output $W$, the inputs translating to its members are
exactly the earlier marks, precisely the members of $m$.

### 5.2 Any finite list of specifications

Include $W$ and close the given list under taking written entries. This still
finishes because the written parts are shorter. Take a prefix of the marks
containing every mark in this closure, with more terms than any list of explicit
entries there. Write $m$ for the next mark, the ordinary list of the entire
prefix.

Encode each value $a$ in the closure by $c(a)$ in $H$. At an ordinary list
encode its entries. At a special list include all the prefix marks and the
encodings of its written entries. In particular $c(W)=m$.

Here are the details ensuring we can undo these encodings.

- Each prefix mark encodes as itself. A special list has an encoding with at
  least the whole prefix as entries, so it cannot encode as a prefix mark. An
  ordinary list with any special descendant cannot encode as a prefix mark
  either, since every descendant of a prefix mark is again a prefix mark.
  Writings with no flags are unchanged.
- An ordinary list in the closure has fewer written entries than the prefix, so
  its encoding differs from every special encoding. Among special encodings
  remove the prefix entries. What remain are exactly the encodings of the
  explicit entries, since those entries were nonmarks. Among ordinary encodings
  just keep all the entries. By induction the encoding is injective on the
  closure.

For an arbitrary input $x$ of $H$, if $x=c(a)$ for a special $a$ in the closure,
let $J(x)=a$. Otherwise let $J(x)$ be the ordinary list of the translations of
its entries. Then $J(c(a))=a$ throughout the closure, by induction on the
original writing.

The proof of §5.1 still shows that precisely the prefix marks translate to
marks. They are fixed, $m$ is reserved for $W$, and all the additional
exceptions have special outputs. Distinct exceptions give distinct special
outputs. Ordinary outputs agree only for identical inputs, by induction on the
pair of writings, since each entry on either side must match a translated entry
on the other. This proves injectivity.

For membership in a special output $a$, the possible inputs giving members are
exactly the prefix marks and the encodings of the explicit entries of $a$. For
the latter assertion use injectivity and $J(c(b))=b$ at each such entry $b$.
These are exactly the entries of $c(a)$. Ordinary outputs work as before. This
proves Theorem 2.

## 6. Letting the witnesses come back

We now allow a group of axioms true in $S$ to use the results of calculations
made in $H$, even when those calculations use the first group's own examples. We
need to distinguish the use of a letter in a trial from its use in **determining
a further example**.

### 6.1 Which letters need to be known first?

Divide the citations into two groups. Put Infinity in the first and allow it any
companions true in $S$. The second may have every other citation, including
Power Set and arbitrary instances of Separation and Replacement. Keep each
request with the axiom containing its quantifier.

Expand the readings as in §3. Record a call for $d_j(u)$ wherever a quantifier
is read at its designated example. A request at $j,u$ includes a call for
$d_j(u)$ even if the bound variable is unused. Each call belongs to the group of
its occurrence. For letters used as arguments but never called for as examples,
we can fix an arbitrary value. Their spellings alone impose no requirements.

Draw an arrow from one called letter to another when the first supplies an
argument to the second's formula at a free variable actually used there. Arrows
go from proper subwritings to larger writings. We ignore unused arguments, since
the choice of a witness or counterexample need never depend on them. The trial
$t$ at $j,u$ does not itself change $u$. It may supply an argument to calls
**inside** the trial body.

Mark every first-group call whose value is used by the second group at an atom
or as a used argument of a call. Trace its arrows backwards to find everything
needed to determine these values.

**Theorem 3.** If the backwards search reaches no second-group call, the test
has a solution. There is no restriction on how many results of the second group
can be tried in the first group.

_Proof._ In $S$ give $o$ and the letters never called for as examples the empty
list. Determine the marked calls and their predecessors, taking arguments before
the calls using them. For an existential that holds take a witness. For a
universal that fails take a counterexample. Otherwise use $e$. This is possible
because a finite list of calls uses just the fixed formulas in the test. We can
leave an unused argument blank. Changing its value later has no effect on truth.

Apply Theorem 2 to all values just fixed. Give the second group their stand-ins
in $H$. Determine all calls of the second group in $H$ by the same witness
policy in order of proper subwriting. Every first-group value needed here has
already been supplied. By induction on the formulas, each reading in this group
agrees with the truth of the corresponding formula in $H$. This gives the
citations and all the requested implications of this group.

Apply $J$ to all the resulting values. The previously fixed values are exactly
restored. Every equality and membership answer used in the second group is
preserved. Its expanded requirements are Boolean combinations of those answers,
so all still succeed.

Finally determine the remaining first-group examples in $S$. The earlier
first-group choices are still correct there, since their used arguments have
been restored. The new ones can use every returned value. Again induction gives
agreement with truth for the first group's readings. No late choice can change
an atom of the second group. This gives one joint assignment. Transfer its
finite diagram to ordinary lists by §3. The diagram has no cycle, since descent
through a written entry shortens the writing and descent into the marks stays
among earlier marks. $\square$

In particular, if the first group consists of Infinity alone, a failed test must
return a result to Infinity, use it in obtaining a further example there, and
use the dependent example back on the other side. Just testing the result in
Infinity does not suffice.

### 6.2 Which uses really have to stay together?

We can combine Theorem 3 with the
[earlier criterion on whole axioms](which_substitutions_could_give_a_contradiction.md#52-following-the-letters).
In fact the unit of that earlier test can be made smaller.

Start with a separate line for each citation and each requested implication. Put
two lines together whenever both call for the **same** $d_j(u)$ as a designated
example. Continue joining groups with a shared call until none remain. Merely
using an example as a trial or as a parameter does not yet join two groups.

Every resulting group can be treated in either interpretation in which its
citations are true. For the implications alone, the witness policy of §6.1 works
in either interpretation. This is because each implication asks for the
appropriate relationship between two readings. It never requires the quantified
formula itself to be true. Keeping the calls together ensures that a repeated
designation actually uses the same witness policy at the same argument values.

Now draw an arrow from a group producing a designated letter to another group
using the letter at an atom or as a used argument of a call. Put the groups that
can reach each other into a single block. Process blocks with all arrows between
blocks going forward. Such an order exists since, in any remaining finite
drawing, following incoming arrows between different blocks must stop before a
repetition.

If a whole block can use one interpretation, give the incoming letters their
already determined values and make its calls in order of proper subwriting.
Before starting a block we may always work with the old finite diagram in
ordinary lists, using §3. The same lists are available in $S$. Only already
settled atomic answers must be preserved.

For a mixed block try dividing its groups between $S$ and $H$ and apply the
backwards search of §6.1 within that block. The proof applies unchanged with one
precaution. Include all previously assigned values in the finite specifications
of Theorem 2 instead of giving incoming letters arbitrary values. The return map
then restores them all. A letter never called for anywhere can be fixed at the
start.

Thus a failure requires a block with citations that cannot be treated together
by either of our two interpretations. Within that block the backwards search
must fail for every permissible division. In particular an unrelated request in
a scheme cannot create this obstruction merely by using the same axiom label.

### 6.3 Example with arbitrary further substitutions

Let $w$ be the outer witness of Infinity. Allow every other axiom and any number
of requests there, with **only $w$** needed from the calls of Infinity. Allow
arbitrary results back as trials in Infinity. The letter $w$ has no arguments.
Consequently Theorem 3 always applies.

Here is a particular family. Try Power Set at $w$, then at its designated power
set, then at the next one, for any finished list of such requests. Try all the
resulting names in the successor requirement of Infinity. We can also try them
inside further formulas on either side under the same proviso.

Use $W$ for $w$ in $S$ and a nonempty mark $m$ for it in $H$. The second group
lists the sublists of $m$ to obtain its power set, then the sublists of that
result to obtain the next power set, and so on. When we return these values to
$S$, membership between any of them, including the witness of Infinity, is
exactly preserved. There is no need to retain the literal writing $m$ as the
value of $w$.

What about the largest member of $m$? A formula in the second group can find it.
Its translated value is still a member of $W$. The first group can now supply
its successor in $W$. There was no such successor in $m$. This answers the
[last-member trial](which_substitutions_could_give_a_contradiction.md#54-can-we-always-use-a-longer-initial-list)
even in the presence of the other set citations, provided no such dependent
answer is needed back by the second group.

### 6.4 What did the translation lose?

The statement that a given $b$ is a member of $m$ is preserved. The statement
that $b$ is its last mark involves a universal question about **every** member.
All the earlier members are still there, but $W$ has others as well. Similarly
the translated power set of $m$ cannot be a power set of $W$ in $S$. It has only
finitely many entries, whereas $W$ has arbitrarily many different singleton
subsets in $S$.

We preserved the answers to all the actual atomic questions of the second group.
A later trial involving a new first-group answer may require a different atomic
diagram. Theorem 3 does not supply a solution when such a dependence reaches
back into the earlier work.

## 7. What remains of the identity problem?

We can erase the names entirely from the statement of the finite test. We can
merge repeated descriptions when all the required relationships agree. We can
even preserve those relationships while replacing a finite list with an infinite
pattern for some purposes.

There are still two different assertions.

- For any two available objects that differ, there is a candidate member telling
  them apart.
- For every finite request of §2, there is a drawing of membership relationships
  giving all the required answers together.

The first is built into the test. The second would give $C$. Theorem 1 shows
that a proof of the second is exactly what is still needed on this route. In
particular the small example of a
[last member](#64-what-did-the-translation-lose) shows a limitation of our
method of transfer. It gives no contradiction in ZFC.

These are written arguments. We have used the structural formulation of the
space rules for the coding and ordinary logic about finite writings. The
equivalences use the earlier result about certificates. The transfers use
classical cases on the given formulas. We have not assumed a law identifying
anonymous Entities with sets or asserted that a new inference about all finite
drawings follows from Selection.
