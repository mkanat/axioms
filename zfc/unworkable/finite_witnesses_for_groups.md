# Finite Witnesses for Groups

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Does a finite group contain some member together with its double? We could ask
the question of each group and even collect the graph of doubling. We could not
collect the family of successful groups.

Here we let a witness give the member, its double and the checks on the whole
group. The same method admits every question about a finite input whose positive
answers have finite checkable evidence. It puts no fixed bound on the
information retained during a comparison.

We give a single interpretation with these rows, Power Set, the other seven
fixed sentences and finite transfer. The argument uses ordinary classical case
analysis on statements about finite writings. It gives up the earlier decision
procedure for all fixed names. We also allow any specified finite list of
logical tests on finite writings in one version of the proof. A diagonal
question shows exactly why a requirement of positive evidence on the first
infinite set still falls short of ZFC.

## 1. Keep the evidence

Consider three questions about a proposed group.

1. Are these two cuts both in the group?
2. Does moving the whole selection for the first cut give the selection for the
   second?
3. Is there a positive cut in the group for which both checks succeed with some
   second cut?

The first question opens a group. The second uses the members themselves as
participants in a new comparison. The third asks for evidence joining the first
two.

For a finite group we can carry out every check. The
[earlier restriction](../support/questions_about_whole_collections.md#71-which-restriction-matters-now)
was in the questions permitted to supply a family of groups. Let us use the same
kind of evidence however many times we have to open a **finite** group.

### 1.1 What comes from the participants?

Use the derived order of the trials $W$, with first trial $e$ and successor $s$.
A mark for a trial records all its predecessors. We have the following
operations on three existing individual Entities.

- Read the trial of a promised participant by
  [opposite comparisons](../support/reading_the_participant.md#12-a-comparison-that-stays-legal-at-the-answer).
- Carry any finite selection by a whole participant, recover it, and test
  disjoint union by
  [a fixed Similarity question](../support/questions_about_whole_collections.md#2-one-question-about-four-whole-participants).
- Decide whether a cut is the double of another by
  [moving a selection](../support/questions_about_whole_collections.md#31-why-this-move-gives-doubling).

In particular any finite string of two answers can be carried this way. Include
one final presence and keep exactly the yes trials of the string before it.
Recovery through the last presence preserves even the final no answers of the
original string. This also works for an empty string.

Write a blank with one letter and a pair with the other letter followed by the
writings of its two children. The first complete expression ends as soon as all
required children have been supplied. This gives unambiguous writings for finite
trees. Lists, including lists of other lists, then use a blank for the end or a
pair of an entry with the remaining list. We can carry all of these by the
preceding construction. The writing convention fixes no identity or order on the
individuals.

The trials and their finite comparison proofs are all we take as inputs from the
physical construction. We do not use arithmetic Equal Contribution, a physical
history or a further axiom about Rules.

### 1.2 What counts as evidence?

Here is a precise convention to avoid appealing to a universe of all possible
functions. An instruction is a finite list of clauses. Each clause has a
conclusion and finitely many premises, possibly none. Each is a label applied to
a tuple of finite tree expressions, which can contain variables. Use fixed
finite writings for the labels and variable names.

A certificate for a proposed conclusion is a finite tree. At each node give a
clause and finite writings for all its variables. Check that the substitution
gives the conclusion there and that the children give exactly the substituted
premises. The root must give the proposed answer at the designated label. These
checks terminate by descent through the supplied writing. Only actual finite
certificates count. A clause requiring its own conclusion as its sole premise
supplies no certificate by itself.

Call a condition **positively witnessed** if such an instruction supplies a
certificate exactly on its successful inputs. Use the same definition for the
graph of an operation. Here are some closure facts.

- Join finite proofs under a new root to require all their conclusions. Use
  alternative clauses to accept any one of them. Rename labels first.
- To ask for some additional writing, use a variable in a premise and leave it
  out of the conclusion. Its value occurs in the certificate.
- Calculations by cases on a blank or pair and recursion through a given finite
  tree can be checked by this convention. Give one clause per case with premises
  for the results on the children and any further calculations on these results.
  Induction verifies the graph. Comparing trees for equality or difference works
  by the same descent.
- More generally a finite program manipulating writings by pairing, opening
  pairs and branching on a blank can give a clause for each step. Use
  configurations consisting of a program location and the current writings. A
  concluding configuration has a clause with no premises. Otherwise require the
  conclusion for the next configuration, passing the result back. Induction on
  the finite certificate in one direction and on a terminating computation in
  the other proves equivalence. In particular the certificate checker itself,
  with the instruction as input, can be expressed this way.

Thus a terminating test on finite writings of the specified kind can supply
either answer. A positive search alone need never finish on a failure.

A family condition may use a different instruction from another family
condition. Each is part of the finite question asked. The amount of information
in one proposed certificate can grow without bound. There is no assumption that
every true statement in the set interpretation has a certificate.

## 2. What about an infinite input?

Use a positively witnessed condition on a single cut as a presentation of a
subset of $W$. We will prove that exactly these subsets occur. A presentation
may have many other writings with the same members. The interpretation compares
the actual answers on every cut.

A subset is finite if bounded, cofinite if its complement is finite, and mixed
if both it and its complement are unbounded. Each assertion makes sense by
quantifying over finite cuts and finite certificates. We use ordinary classical
logic in making these distinctions. In particular we make no claim that we can
inspect an arbitrary instruction and decide which case holds.

### 2.1 Specifying a range of mixed groups

We need the following two ways to ask about a mixed group $Y$.

- We may know some trials it includes and some it omits.
- We may be able to specify the entire group by a presentation.

Allow a single kind of evidence covering both. An instruction can certify a
triple $A,B,t$, where $A,B$ present subsets of $W$ and $t$ is a cut. Require
every certified triple to satisfy

$$
A\subseteq B,\qquad \min A=\min B=t,\qquad
W\setminus A\text{ unbounded},\qquad B\text{ unbounded}.
$$

A mixed presented group $Y$ qualifies if for some such triple

$$
A\subseteq Y\subseteq B.
$$

These inclusions concern all cuts. There need be no single finite proof of the
inclusions. A finite certificate specifies the bounds. This is a condition on
$Y$ itself, independent of the writing used for it.

Exact specification takes $A=B=Y$ with its least cut. For finitely many required
presences and absences, try each proposed minimum $t$ compatible with the
probes. Include $t$ and exclude all earlier cuts. Take $A$ to be the now
required presences and $B$ everything except the required absences. This
procedure works uniformly when the list of probes is itself supplied by a
certificate.

### 2.2 Why supply both bounds and the minimum?

**Lemma 1.** For any such instruction, the cuts appearing in at least one
qualifying group are positively witnessed. So are the possible minima.

_Proof._ Each certified triple has a mixed presented group between its bounds.
If $A$ is infinite, it is already mixed. If $A$ is finite, begin at $t$ in $B$.
Given a chosen cut, search finite certificates for a member of $B$ beyond its
immediate successor, using a fixed enumeration by length and then by letters.
This terminates by unboundedness. The selected trials are unbounded and leave a
gap after each. Membership has finite witnesses by a finite run of this search.
Adjoin the finite $A$. The result is mixed, lies between the bounds and has
minimum $t$.

For any particular $i\in B$ we may also include $i$. Hence occurrence of $i$
requires just a certified triple and a certificate for $i\in B$. A possible
minimum requires just a certified triple giving it. Both have the required form.
$\square$

The two projections are used by Union. Dropping the group and keeping only its
least member must still produce an available group of cuts. In general a
certificate for membership of $t$ alone would give no information about the
absence of earlier members.

These bounds are one sufficient convention for varying mixed inputs. All the
positive tests on **finite** inputs below are unrestricted by this convention.

## 3. A single construction

A name is a finite writing containing explicit entries, rows and power arguments
as in
[Reading the Participant](../support/reading_the_participant.md#31-what-a-name-can-request).
Entries and arguments are shorter names. A plain name contains only explicit
entries. A large name has at least one row with infinite range or a power
argument. Use only large names as power arguments. A finite set given by a plain
name may itself have infinite members.

For $F$ finite use the previous notation

$$
\begin{aligned}
D_F&=W\setminus F,\\
N_F&=\{Z\subseteq W:Z\text{ avoids }F\},\\
H_F&=\{Z\subseteq W:Z\text{ meets }F\}.
\end{aligned}
$$

The subsets in these expressions range over the presentations of §2. Write
$q(F)$ for the first missing trial and $\vec t$ for a tuple of selected members
of $F$ of a length specified by the row. The tuple may be empty.

### 3.1 Row instructions

Each row supplies one fixed finite brace expression on the indicated leaves for
each qualifying input. Allow fixed ordinary finite lists as constants. These are
finite lists of lists all the way down.

| Input                         | Available variable leaves   | Required in output |
| ----------------------------- | --------------------------- | ------------------ |
| Tuple of marks                | Those marks                 | Every input        |
| Finite nonmark $F$, $\vec t$  | $F,\vec t,q(F)$             | $F$                |
| Nonempty finite $F$, $\vec t$ | $D_F,F,\vec t,q(F)$         | $D_F$              |
| Mixed retained group $Y$      | $Y,\min Y$                  | $Y$                |
| Nonempty finite $F$, $\vec t$ | $N_F,H_F,D_F,F,\vec t,q(F)$ | $N_F$ or $H_F$     |

For all finite inputs use **any positively witnessed condition** on the entire
input. A finite group is written in increasing order, so testing it cannot
depend on its original presentation. All qualifying tuples are allowed. We do
not have to choose one way to point to members of the input. Use §2.1 for the
mixed row. There only the retained group has to be presented. Its entire
complement might have no positive presentation.

The qualifications on an instruction, such as correctness of its bounds, are
conditions on admissible writings. They are statements about finite writings
with ordinary quantifiers. Before using a particular instruction we must prove
these conditions. We have no general algorithm for this.

Take the following normalizations.

1. If a row has only finitely many inputs, counting each mixed group just once,
   give the outputs explicitly. A fixed $D_F$ or $Y$ has an ordinary row by its
   presentation. For $N_F$ take the power argument $D_F$. For $H_F$ take all
   groups meeting $F$. Test finite groups and cofinite groups directly, and on a
   mixed group require a presence from $F$ using §2.1. Supply $W$ separately
   when needed. Thus every fixed input gives a fixed name.
2. Split off bounded sizes whenever required by template comparisons. A finite
   group of a given size can be written on its increasing tuple of marks. The
   selected members use that tuple and $q(F)$ has finitely many possible values.
   Split into these cases by finite checks. If a deletion or family leaf
   remains, keep its original row kind with this size condition.
3. On a finite mark $F=i$ we can reconstruct the whole input from $i$ by listing
   earlier cuts. Hence a positive test on finite groups restricts to a positive
   ordinary condition on marks.

Whether a range is finite is again a classical case distinction. For ordinary
inputs infinitely many tuples require infinitely many outputs because each
coordinate occurs. For other inputs only finitely many tuples can refer to one
fixed group. The recovery argument below distinguishes different groups after
normalization. These conventions thus permit a description by finite writings
with large names normalized to have only infinite rows. Powers of plain
arguments can always be listed explicitly.

### 3.2 The finite readings

As in
[Matching Two Collections](../support/matching_two_collections.md#51-names-and-readings),
take successive bounds $n,r,m$. All are finite marks. Sufficiently late means
for all sufficiently late $n$, then for all sufficiently late $r$ depending on
$n$, then for all sufficiently late $m$ depending on both. Write $m$ also for
the list of its earlier cuts.

At $r$ use every $D_F$ for $F\subseteq r$, including $W$, and all mixed groups
with a presentation of length at most $r$. Take each group just once by
agreement of answers. For each retained infinite group $Y$ on that list reserve
the sublist

$$
d_Y=Y\cap m.
$$

Here the subscript gives the retained group. Use $u_F,v_F$ for all sublists of
$m$ avoiding or meeting $F$, respectively, for nonempty $F\subseteq n$.

At fixed $r$ the list of presentations under consideration is finite. For each
pair of groups on the list and any fixed groups used in the comparisons below,
take a witness to each failure of equality, inclusion or disjointness. Take $m$
beyond all those witnesses. Make every $d_Y$ larger than the common bound on
braces and fixed sizes, with a member at or beyond $r$. For a mixed group ensure
a member above a gap. These finite requirements are possible by unboundedness. A
cofinite reservation contains the last cut before $m$. Hence every reservation
is distinct from every earlier mark, and it determines its full retained group.
Every sublist of $r$ is unreserved. Every unreserved sublist misses a cut at or
beyond $r$ below $m$, since otherwise it would be reserved.

Use ordinary rows on tuples below $m$, finite nonmarks on the unreserved
sublists and infinite groups at their reservations. Use cofinite rows on
nonempty $F\subseteq r$ and family rows on nonempty $F\subseteq n$, with
$u_F,v_F$ at the family leaves. For each finite input take all qualifying tuples
from that same group. Always apply the **full input condition**. For a mixed
group, for example, the certificate for the bounds can have any length. The
range at $r$ restricts which inputs are represented and places no bound on
evidence. In a power argument take all sublists of its reading. Read explicit
entries recursively. Call the result $c(a)$ at name $a$.

These readings are finite lists. To prove existence of one we use classical
cases on the finitely many statements about its candidate entries and induction
on the writing. This does not supply a terminating calculation of $c(a)$ from
arbitrary $a,n,r,m$. A single formula on finite writings can specify a record of
the readings of all subnames, requiring at each that the entries be exactly
those above. This uses the fixed certificate checker, including for quantified
statements about presentations. We need no truth predicate for arbitrary
formulas.

All existence arguments for finite lists of witnesses use repeated finite
conjunction or induction on a finite list. No choice over an infinite family is
used.

## 4. Do the answers settle?

**Theorem 1.** At sufficiently late bounds, any two fixed names have settled
membership and inclusion answers. Each failed inclusion has a fixed named
witness. In the resulting interpretation the subsets of $W$ are exactly the
positively witnessed groups.

_Proof._ We detail the hypotheses of the
[fixed witness induction](leaving_out_a_collection.md#6-reading-the-names-together).
Two different claims are needed. Membership of a mark in a fixed name will have
positive evidence. The other comparisons need only agree with conditions
independent of the bounds. The difference permits classical cases without
requiring that absence of evidence have a finite certificate.

### 4.1 Recognizing the inputs

Use the
[earlier output test](../support/reading_the_participant.md#33-what-the-truncation-can-distinguish).
Beyond the common size bound on fixed ordinary lists, braces and exceptional
sizes, stop at the first large nonmark on each branch. Ordinary templates have
no stop. A finite nonmark row reveals its unreserved group. A cofinite or mixed
row reveals its distinct reserved sublist, possibly along with the finite
omissions. The full group is recovered by §3.2. Family leaves are outside the
sublists of $m$. They have nonmark entries, their answers at $e$ distinguish the
two kinds and their answers on singletons recover $F$. Each required leaf
actually occurs in the template.

The test recovers the underlying group. It need not recover every selected
member used as an input. At a common finite $F$ there are only finitely many
possible tuples of the prescribed length in each row. For comparisons try them
all under their full conditions. At common inputs the
[brace comparison](leaving_out_a_collection.md#42-comparing-outputs-at-the-same-input)
uses only equality of finite leaves, marks and distinguished large leaves. The
same reasoning applies when a mark $F$ coincides with $q(F)$. For mixed inputs
the only remaining variable is the true minimum, already below $m$.

Each infinite row thus supplies arbitrarily many distinct fixed entries
eventually present together. A power argument supplies singletons of such
entries by induction. As in the
[large name argument](../support/every_other_collection.md#61-which-names-give-only-marks),
a large name either has a fixed entry outside $m$ or has only ordinary variable
rows and explicit mark entries. Indeed a power supplies the singleton of a
nonempty entry, an infinite ordinary brace row of bounded root size supplies a
nonmark, and every other infinite kind supplies nonmarks. In the second case we
have the restriction of an infinite positively witnessed group to $m$. It is
therefore reserved eventually. In either case a large reading cannot be an
earlier mark. A plain name containing a large part cannot be an earlier mark
either, by following entries to that part.

### 4.2 Why membership of a cut still has evidence

For every fixed name $a$ there is a positively witnessed group $B_a$ such that
eventually for **all** $i<m$,

$$
i\in c(a)\quad\Longleftrightarrow\quad i\in B_a.
$$

For explicit entries retain just the fixed ordinary marks. For an ordinary row
use a certificate for a tuple and a finite comparison of its output with the
mark $i$. Every coordinate occurs in the template, so if the output is $i$ the
coordinates are $i$ or earlier. The other rows after normalization cannot supply
a mark.

For a power contribution with argument $g$, a mark $i$ qualifies precisely when
every $j<i$ belongs to $B_g$. Require a list of certificates, one for each of
the finitely many earlier cuts. The list length can depend on $i$. This gives
the required instruction by induction through the arguments. Combine the
contributions by disjunction.

This step is essential even for names having many entries outside $W$. For
example a power argument need not itself be a subset of $W$ for the test on its
mark members to apply.

### 4.3 Uniform tests on outputs

We now require statements giving the right answer for every admitted input
together once the bounds are late enough. We may use logical operations
including negation. Such tests are part of the proof of agreement. They are
never placed on a row merely because we used them in this proof.

In the
[ordinary and lower inductions](../support/reading_the_participant.md#41-lower-rows)
match an ordinary template against explicit entries or other ordinary rows.
Matching tuples automatically fit, since their coordinates occur in the output
as marks. Compare braces in both directions. At a power test the children
against the shorter argument, or all the earlier positions for a mark.

Include the finitely many $B_a$ of §4.2 needed in this induction in the
comparisons of §3.2. Now use the following uniform tests at larger leaves.

- For an unreserved $F$ test $F\subseteq B_a$ for inclusion in $c(a)$. A
  sufficiently large unreserved nonmark cannot equal a fixed reading. A fixed
  finite list is too small, an infinite group of marks is reserved and any entry
  outside $m$ rules out equality.
- For $d_Y$ test $Y\subseteq B_a$. For the reverse inclusion require
  $c(a)\subseteq m$ and $B_a\subseteq Y$. These are uniform by the failure
  witnesses of §3.2. The sublist requirement follows from §4.1 or inspection of
  plain entries.
- When a child of a cofinite template loses its deletion, its parameter
  $F\subseteq r$ is unreserved. Use the finite group case or the ordinary test
  at a mark, as appropriate. Losing the mixed leaf leaves at most its minimum.
  Selected members and first omissions are earlier marks.

Equality with a fixed value descends through bounded braces to these tests.
Against a row use §4.1. Every recursive call through a power argument shortens
that argument. The resulting conditions are statements on finite inputs or full
presentations independent of the cutoffs. In particular we have both membership
answers for bare unreserved sublists and reservations in any fixed name.

### 4.4 Families and fixed counterexamples

For $u_F,v_F$ test avoidance or meeting of $F$ directly on an unreserved $Z$ and
on the full group $Y$ at $d_Y$. The latter is correct because $F\subseteq n$.
When testing inclusion from a fixed name also check that all its entries are
sublists of $m$ by the
[earlier sublist test](leaving_out_a_collection.md#53-tests-on-every-sublist).
Its ordinary test uses the statement that no qualifying tuple fails. A failure
has a fixed tuple, which eventually fits. The other row shapes and power cases
are unchanged.

For either direction of inclusion with a family leaf ask whether there exists a
counterexample, using §4.3 on all finite $Z$ and all presented infinite $Y$. A
failure in a reading supplies such a counterexample. Conversely, fix $n$. There
are only finitely many nonempty $F\subseteq n$. For each search either there is
no witness or there is a particular finite input or presentation. In the latter
case take one. Fit these finitely many witnesses at $r$ and $m$, keeping all the
finite ones below the size of every reservation. This proves uniformity. The
[family template induction](leaving_out_a_collection.md#54-family-rows) now uses
the same comparisons at braces and shorter power arguments as §4.3.

Finally compare two fixed names by the
[induction on pairs](leaving_out_a_collection.md#6-reading-the-names-together).

- For a row contribution to membership ask if a qualifying input gives equality.
  For a failed inclusion on a row ask if a qualifying output misses the opposing
  name. By uniformity a positive case gives a fixed successful input and §3.1
  supplies a fixed name for the output.
- For all sublists of an argument giving $B\cap m$, ask for a missing finite
  $Z\subseteq B$ or a missing presented infinite $Y\subseteq B$. Use the same
  fixed witness argument.
- For a power argument with a fixed entry outside $m$, inclusion in an opposing
  power argument suffices. Otherwise take witnesses against each opposing
  argument by induction, the outside entry and enough additional fixed entries
  to exceed the opposing brace and plain list bounds. This bounded list is no
  sublist of $m$, misses each competing power and is too small to equal a large
  explicit entry or a family leaf.

Explicit entries use the shorter calls as before. This proves stabilization with
fixed witnesses. Identify names by eventual equality and use eventual
membership. Substitution uses common bounds. Inclusion on all named members
agrees with eventual inclusion by the fixed witnesses. Section 4.2 now covers
every subset of $W$, and every positively witnessed group is supplied by an
ordinary row or a finite explicit list. $\square$

## 5. The fixed sentences and finite transfer

**Theorem 2.** The interpretation of Theorem 1 satisfies the eight
[fixed sentences](one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
and
[finite transfer](leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests).

_Proof._ The fixed witnesses give Extensionality and justify all power
arguments. At a plain name take the explicitly listed subcollections. Each named
subset of that finite value agrees with one of them by Extensionality. Plain
lists give Empty Set and Pairing. The ordinary row of all marks gives Infinity.
The [Foundation argument](leaving_out_a_collection.md#73-foundation) uses
induction through ordinary lists, subsets of $W$, families of these subsets and
finite braces, then on names and their subsets. The output forms exhaust the
same cases. That proof does not require a decision procedure for the row
conditions.

### 5.1 Union

An explicit entry or a power contribution with argument $g$ contributes the
members of that entry or of $g$. An unbounded ordinary variable row contributes
$W$. From a bare finite group or cofinite deletion we can certify a proposed
member by giving the input, its qualification and the direct check there. Lemma
1 supplies the analogous union for a bare mixed group.

Consider the union of qualifying $N_F$ contributions. A subset $Z$ of $W$ must
avoid some qualifying finite $F$. For $H_F$ it must meet some such $F$. A
witness gives $F$, its selected members and the input certificate. On a finite
or cofinite $Z$, checking the indicated interaction is finite. On a mixed $Z$
the check only requires the finitely many absences in $F$ or one presence in
$F$. Use the bounds construction in §2.1. This supplies precisely the desired
row. Handle $W$ itself by the empty omission case.

For bounded braces take a contribution for each child. If a required leaf
remains use its original kind of row. If a family leaf disappears keep a
cofinite row where its deletion remains, or use a finite group row for a
remaining finite nonmark. Use an ordinary row when the remaining finite group is
a mark. If only marks remain, project to their values by supplying the original
finite inputs as witnesses. For a mixed input that disappears, the only possible
remaining variable is its minimum. Use the second conclusion of Lemma 1. For a
constant child use the classical case of whether any qualifying input exists.
The finite union of these contributions gives the required name.

### 5.2 Choice without removing earlier rows

A family of nonempty sets has no power argument, since one of its contributions
would be the empty set. The
[earlier Choice proof](../support/questions_about_whole_collections.md#55-union-choice-and-the-other-fixed-sentences)
removed an output of a row when an earlier row already gave it. Failure of an
earlier certificate search need not be positively witnessed. We need the same
choice at every occurrence of an output.

For this purpose fix an order on finite brace expressions. Use fewer immediate
children first for two ordinary finite expressions. Break ties by their sorted
writings, removing duplicate children recursively. Use additional letters for
infinite retained groups, avoiding families and meeting families, in a fixed
order relative to finite expressions. More precisely, use a distinct letter for
each of these three kinds, and sort braces recursively by number of distinct
children then by the ordered lists of children. Put the letters before braces.
Expand finite leaves as ordinary lists.

Why can a single letter suffice for every retained infinite group in this
calculation? Within one output there is at most one such group, and at most one
family leaf of each kind. Each infinite leaf is different from a finite brace. A
retained group contains only marks, whereas both kinds of family leaf have
nonmark members. The two kinds differ at $e$. If two outputs agree, the actual
infinite leaves of each kind agree as well. Indeed matching equal finite braces
in both directions leads to equal infinite leaves wherever one occurs. This
argument uses Theorem 1 on the actual outputs. We never compare two unrelated
infinite groups by their spelling.

Thus at a nonempty finite brace choose its least child in this order. For equal
outputs every presentation chooses the same member. At a bare nonempty mark this
gives $e$, and at a bare finite nonmark group it gives its least mark, since
marks have successively more children. For infinite outputs choose as follows.

| Output    | Chosen member                        |
| --------- | ------------------------------------ |
| $D_F$     | $q(F)$                               |
| Mixed $Y$ | $\min Y$                             |
| $N_F$     | $e$                                  |
| $H_F$     | Singleton of the least member of $F$ |

On a finite input all the brace comparisons use only finite data after replacing
infinite leaves by their letters. On a mixed input they depend only on the
minimum and the fixed template. Split the bounds certificates according to this
check on their supplied $t$. A choice of one among duplicate written children
can always take the first occurrence after identifying the least value.

On a finite group, any further selected member needed in the output can be
included by adding one coordinate with the corresponding finite check. For an
ordinary brace the chosen child is one of the written subexpressions. Pair each
output with its chosen member. All required leaves remain in the first
coordinate of the pair. Hence each of these graphs uses permitted rows.

For the finitely many explicit entries use classical cases to omit those already
covered by the rows, then choose a member of each remaining distinct entry by
finite conjunction of their nonemptiness statements. The resulting relation is a
choice function. The ordering of writings was a convention for producing one
such function. Its existence requires no preferred order of consideration of
Entities.

### 5.3 Finite transfer

Given finitely many specified names, we again have a translation of ordinary
lists into names that preserves and reflects equality and membership and
recovers the specified names at their readings.

Use the
[reservation argument](leaving_out_a_collection.md#81-why-the-reservations-agree).
Include $W$ and close the list under entries and power arguments. Each specified
value can equal at most one $N_F$ and at most one $H_F$ for nonempty $F$, by the
singletons. By classical cases take $n$ large enough for all such parameters.
Fit every specified infinite subset of $W$ at $r$, using §4.2. Reserve the
specified large readings and all $d_Y$, $u_F,v_F$ in range. Comparisons with
specified names are uniform by §§4.3–4.4. For fixed $n,r$ the additional
reservations are finite in number. Their literal readings depend only on $m$
once their parameters fit. Hence comparisons among them agree by Theorem 1 at
enlarged auxiliary bounds.

Translate unreserved lists recursively by their entries. As in the
[earlier transfer](../support/questions_about_whole_collections.md#56-finite-transfer),
the reserved values are infinite, the others finite, and equality agreement
gives injectivity. Exactly the earlier marks appear as marks. Among sublists of
$m$ only the $d_Y$ are reserved, and every earlier cut keeps its membership
answer. This preserves all tests at $u_F,v_F$.

For the
[row test](leaving_out_a_collection.md#83-the-row-test-under-translation) a
required finite nonmark is unchanged at its unreserved preimage. Its selected
members are earlier cuts. A cofinite or family leaf forces its finite parameter
into the corresponding range. A mixed leaf forces the retained group into the
chosen list at $r$. The full condition at the same group, including all
presentations witnessing its bounds, agrees in both directions. Ordinary tuple
inputs occur in the output and hence are earlier marks when a preimage exists.
The same induction through entries and powers proves the claimed transfer.
$\square$

## 6. Which questions did this answer?

### 6.1 The family and the witnesses

For every positively witnessed condition on finite groups, collect the finite
nonmarks directly and the marks by the substitution of §3.1. The empty input is
a mark. Thus we have $\operatorname{Fin}(W)$ and every such subfamily.

In particular we now have

$$
\{F\in\operatorname{Fin}(W):
  \exists i\in F\;(i\ne e\ \land\ D(i)\in F)\},
$$

where $D(i)$ is the double, distinguished by parentheses from the deletion
$D_F$. The witness gives $i,j\in F$, checks $i\ne e$ and compares $j$ with the
move of the selection for $i$. These are the questions in §1. The converse
failure on a given finite input can also be checked by inspecting all its pairs.
Both families have names.

We can even collect the triples $\langle F,i,j\rangle$ giving all the successful
matches. For nonmarks take the two selected members as row coordinates. For
marks use ordinary tuples. Use ordered pairs
$\langle x,y\rangle=\{\{x\},\{x,y\}\}$ twice to form a triple. Thus the exact
[failed Separation and Replacement instances](../support/questions_about_whole_collections.md#7-a-question-about-an-entire-family)
of the previous interpretation have their required output here.

The same argument handles any fixed number of selected members under a positive
test incorporating the entire input. All positively witnessed relations on
tuples of cuts also have their graphs as ordinary rows. This includes doubling,
addition and multiplication. For multiplication, match the proposed result to
the concatenation of one copy of the first initial interval per member of the
second. A proposed list of finite matches and the coverage of the intervals can
all be checked on finite writings.

### 6.2 Relation to the preceding interpretation

The new proofs do not require a finite-state decision procedure. We can
nevertheless retain the earlier specific questions.

- On finite inputs the preceding decision procedures yield certificates by §1.2.
- For a previous mixed row, generate descriptions of the previous patterns and
  keep the ones satisfying the old mixedness and row tests, using their old
  quantifier range. Every success supplies a positive presentation $Y$ by the
  old decision procedure and its true minimum by search. Certify the exact
  bounds $A=B=Y$ with that minimum. Conversely each such certificate describes
  an old qualifying input.

This preserves the indicated row conditions on their original ranges. Power
arguments and $N_F,H_F$ always use the full current range. In particular a power
set can acquire further members. We make no assertion that all quantified
sentences keep their truth after this change.

## 7. A missing complement

The requirement of positive evidence on $W$ now has a sharp consequence. List
all finite strings in order of length, then by their two letters within a
length. Associate them with successive cuts starting at $e$. This is an
enumeration of writings only. For a cut $i$, read its string as a clause
instruction with one input cut, taking malformed strings to have no successful
certificates. Every instruction has at least one cut.

Form the question

> Is there a finite certificate in the instruction at $i$ accepting the input
> $i$ itself?

Let $K$ be the cuts answering yes. This is positively witnessed by the uniform
certificate check of §1.2. Hence $K$ is a set in our interpretation.

**Theorem 3.** The complement of $K$ in $W$ has no name.

_Proof._ If it had a name, Theorem 1 would give an instruction for membership in
that complement. Take a cut $b$ for its writing. Then

$$
\begin{aligned}
 b\in K
 &\iff \text{the instruction at }b\text{ accepts }b\\
 &\iff b\notin K .
\end{aligned}
$$

This is impossible. $\square$

Separation on $W$ with parameter $K$ would give this complement using only the
formula $i\notin K$. Replacement also fails. Fix a cut for an instruction with
no clauses. It is outside $K$. Keep every input outside $K$ and send every input
inside to that fixed cut. The resulting unique outputs would give the same
missing complement.

In particular there can be no uniform decision procedure for all fixed
membership questions here. Such a procedure would accept precisely the
complementary cuts by reversing its answer about $K$. The failure occurs even
though every finite certificate can be carried by a Collection, and even though
a comparison may use every part of that writing.

Theorem 3 uses only the classification of subsets of $W$ in this interpretation.
There is no argument here that every group the Observer can reason about must
have positive certificates for its members. That was our choice of which groups
to supply. A derivation of all of ZFC would have to go beyond this choice.

### 7.1 Could we simply use both answers about $K$?

Yes, for this particular $K$. It is worth checking what that reply achieves.

**Theorem 4.** For any given finite list of formulas on finite writings, with
quantifiers over finite writings, one version of the construction can use each
formula and its negation on finite inputs. The eight fixed sentences and finite
transfer still hold. Each such version has a further missing complement.

_Proof._ Fix the list before defining the version. Allow terminal checks asking
whether the supplied finite arguments satisfy one particular formula on the list
or its negation. A check is justified by the indicated formula itself. We have
made no assumption about which answer holds.

For precision, the new verification condition on a finite tree is an ordinary
formula on writings. Require the former structural checks and at each new
terminal apply the corresponding formula to its written arguments. There are
only the specified finitely many cases, so we can write them out in full. The
formulas refer to the original language of finite trees and fixed operations on
them. They do not refer to truth for the new verifier.

The check need no longer be computable. Use positive witnesses **relative to
these checks** throughout. The verifier itself can still be expressed by the
extended instructions. Traverse the finite tree, using the indicated test at
each new terminal. Either outcome of checking a proposed tree can be expressed
this way, since both signs of each fixed test are available. In particular in
the proof of Lemma 1, witnessing the first success of a finite search can
include checks of all preceding failures. The projections, finite conjunctions
and disjunctions and tests on ordinary finite trees still work. All the other
case distinctions in Theorems 1 and 2 were logical statements about finite
writings. Substituting the new verification formula gives those same proofs.

A row may now use either sign of any of the fixed tests directly. But we can
list these extended instructions too. Ask whether the instruction at each cut
accepts its own cut under the **new** verification condition. The new version of
§4.2 and the same diagonal argument give another missing complement. $\square$

In particular, specify the original formula for $K$ on the list. We now have $K$
and its complement together, as well as the group questions of §6. This explains
the difference between treating any given finite list of external questions and
satisfying Separation in one interpretation. Even its single instance taking the
complement of an arbitrary parameter inside $W$ has to work on the new diagonal
group as well.
