# Every Other Collection

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Which Entity is even? There is no such inherent quality. But on three individual
Entities we can form Collections with a surprising property. One subject
strictly prefers each new alternative to every preceding one. Asked about two
fixed participants, the alternatives themselves favor opposite sides at each
successive step.

We use these answers to collect every other position and its complement in a
single interpretation. We also collect the whole family of finite initial
portions of either side. This settles the missing instances of Separation and
Replacement in the previous paper. We prove the eight fixed set sentences and
finite transfer again, and show which restriction on our language remains.

## 1. Ask the participants

The space paper gives us
[Entities and Difference](../../space/space_from_reason_alone.md#4-difference).
The names we give individuals are conveniences. A mark in our set interpretation
is a way of referring to a particular construction. Writing a different symbol
on the page cannot change a Similarity answer.

Consider the question at the end of
[The Greatest Member Under Selection](the_greatest_member_under_selection.md#8-a-consequence-and-a-limit).
We could express the order of the participants we had built. We could even
describe finite groups that included every other one. But every available subset
of the marks was finite or had finite complement.

What information did we keep? Given two alternatives we asked which one a fixed
subject favored. We kept the order these answers gave us. What happens if we
also let the alternatives answer a question themselves?

### 1.1 The starting participants

Take three distinct existing individuals. We use the
[six starting questions](the_greatest_member_under_selection.md#21-six-possible-starting-questions)
of the previous paper. They give a Collection $P$ containing all three
individuals and one of the individuals $Q$. Put

$$
M=(P,Q),\qquad X=(Q,M),\qquad J(T)=(X,T).
$$

The successful starting answer is that $P$ favors $M$ over $Q$. By
[Balance](../../space/space_from_reason_alone.md#33-balance) $X$ ties these same
alternatives. By
[Agreement](../../space/space_from_reason_alone.md#29-agreement) $J(T)$ gives
the same answer about $M,Q$ as $T$ whenever all the questions and the pairing
are legal.

This already shows a limitation of the old construction. Starting at $P$ and
applying $J$ repeatedly gives the **same** strict answer throughout. More
generally, take any fixed question that $X$ and every respondent in the chain
can answer. A tie at $X$ preserves every answer, and a strict preference at $X$
preserves agreement with it. Neither case permits strict alternation.

### 1.2 Two opposite answers

Write

$$
R=J(J(P)),\qquad H=(X,Q),\qquad S=(H,Q).
$$

The
[structural test](the_greatest_member_under_selection.md#11-the-structural-test-we-use)
marks an individual of $P$ other than $Q$. The
[distinctness proof](the_greatest_member_under_selection.md#22-why-the-questions-stay-legal)
gives $X\prec R\prec M$. Pairing between distinct bounds gives

$$
Q\prec S\prec H\prec X\prec R\prec M.
$$

Now consider $R$ and $S$ as one Collection. Use square brackets for descriptions
in the following calculation, with repeated references collapsed. Reverse sides
and use exchange.

$$
\begin{aligned}
[R,S]
 &= [[X,[X,P]],[H,Q]]\\
 &= [[X,H],[[X,P],Q]]\\
 &= [[X,H],[H,M]]\\
 &= [[X,M],[H,H]]\\
 &= [[X,M],[X,Q]]\\
 &= [X,[M,Q]]=X.
\end{aligned}
$$

In the third line expand $Q$ as $[Q,Q]$. In the last line $[M,Q]=X$. No
numerical contribution was calculated.

We know $R$ favors $M$ over $Q$. If $S$ agreed or tied, their Collection would
favor $M$. But that Collection is $X$, which ties. Therefore **$S$ favors $Q$
over $M$**.

### 1.3 A rule on the two respondents

Begin with $U=R,V=S$. Give $U$ the role of the respondent whose answer we read,
and $V$ the role of the other respondent. Apply this rule as often as desired.

$$
(U_{\mathrm{new}},V_{\mathrm{new}})=(J(V),J(U)).
$$

The displayed pairs here record two roles. They do not give an order to the
members of a Collection. At the start the respondent to be read is distinguished
by favoring $M$. Thereafter we take the new respondent from the other member of
the preceding pair. The rule uses the two respondents separately. Their
Collection alone cannot record which one we asked. In fact it will always be
$X$.

**Theorem 1.** At every application the answer of the designated respondent
about $M,Q$ reverses. The same fixed subject $X$ strictly prefers the new
designated respondent to every earlier one.

_Proof._ Throughout, one respondent lies strictly between $Q$ and $X$ in the
structural test and the other strictly between $X$ and $M$. Pairing with $X$
preserves each of these conditions. All respondents contain the three
individuals. The questions about $M,Q$ use $Q$ and the other two individuals.
Comparisons at $X$ use three full supports. This checks
[Participation](../../space/space_from_reason_alone.md#28-participation)
whenever the indicated participants are distinct.

Each respondent retains its answer on pairing with $X$, so exchanging the roles
reverses the designated answer. The two respondents continue to form $X$
together, since

$$
[[X,V],[X,U]]=[[X,X],[V,U]]=X.
$$

Balance makes $X$ tie them. Both are distinguishable from $X$ by their strict
answers to the common question. By
[Affinity](../../space/space_from_reason_alone.md#34-affinity), $X$ strictly
prefers $J(V)$ to $V$. Since $X$ ties $V$ and $U$, Transitivity gives the strict
preference for $J(V)$ over $U$. These alternatives lie on opposite sides of $X$
in the structural test.

Along either side each application moves strictly toward $X$ in that test. Thus
participants from different steps are always distinct, and Transitivity applies
to all the earlier steps. $\square$

The construction has no physical clock. Each application just describes another
finite grouping of the same individuals. Renaming the individuals throughout
preserves the argument.

### 1.4 Which other patterns can the participants give?

**Corollary.** Fix any nonempty finite pattern of the answers “favors $M$” and
“favors $Q$”. On the same individuals we can give a finite instruction repeating
this pattern for as many steps as desired, still with strict preference at $X$
for every later respondent.

_Proof._ Begin with the respondent that gives the first required answer. At
every step form both $J(U)$ and $J(V)$. For equal successive answers retain
$J(U)$ in the designated role. For different successive answers put $J(V)$ in
that role. Apply this also at the boundary from the end of the pattern back to
its beginning. The pair as a whole continues to be $X$. By Balance $X$ ties the
two sources. By Affinity $X$ favors each new respondent over its own source.
Transitivity gives strict preference over both sources. The same distinctness
and Participation checks apply. $\square$

For example, to read $M,Q,Q$ repeatedly, exchange the roles, keep them, exchange
them and repeat these three instructions. The repeated pattern is supplied by
the rule. We have derived how to realize it in Similarity answers without
assigning any quality to the underlying individuals.

## 2. What was lost in the interpretation?

Use $e$ for the starting position and $s(i)$ for the position obtained by one
application to position $i$. As in
[the earlier construction](the_greatest_member_under_selection.md#1-what-can-be-greatest),
we can write the positions as the empty list and each list of all earlier
positions. They are the marks. We can translate either way between a mark and
the corresponding instruction. There is no need for a supply of individuals
indexed by marks.

Call the two answers **sides**, writing $C_M$ for the positions favoring $M$ and
$C_Q$ for those favoring $Q$. Theorem 1 gives

$$
e\in C_M,\qquad s(i)\in C_M\ \Longleftrightarrow\ i\in C_Q.
$$

For now these expressions abbreviate tests on a given input. We have yet to
construct sets for them. If we keep the previous participants $Y_i$ as well, the
member of the new pair favoring $M$ at position $i$ is exactly $J(J(Y_i))$. This
follows by induction, starting with $R$ and pairing with $X$ on both sides. We
have added an answer we can read at the same position.

Even a whole finite group from one side retains the answer. Combine its
participants in any grouping of distinct members. At each step Agreement
preserves their common answer. All intermediate results lie strictly between $Q$
and $M$ in the structural test and have full support. Repeated references may be
collapsed. For a group with both answers the answer of the whole need not
identify its parts. We have just seen a pair collapse to $X$.

### 2.1 What a single input test can see

The
[former order language](../unworkable/leaving_out_a_collection.md#21-order-and-prescribed-positions)
allowed only comparisons, fixed marks and quantifiers over marks. Its unary
tests give the same answer at all sufficiently late positions. Neither side can
be described this way.

Add the answer of §1 as a unary test. We can compare positions, refer to fixed
positions, ask their sides and use logical connectives and quantifiers over
positions. Call these **order formulas with sides**. The extra test is evaluated
by a finite construction from the previous axioms.

**Lemma 1.** These formulas are decidable on supplied marks. Every unary formula
is eventually constant on each side separately. The two answers and a bound for
their exceptions can be found.

_Proof._ Group successive positions into blocks, the first position of each
block in $C_M$ and the second in $C_Q$. A block is specified by a finished
instruction to repeat the two steps together. Translate each variable into its
block and its side. For a quantifier try both sides and quantify over blocks.
Compare blocks first and sides only within a block. This gives ordinary order
formulas on the blocks. Apply the
[finite order test](../unworkable/which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions).
It uses the order of the blocks, ties and the gaps between them truncated at a
computable finite bound. $\square$

A separate
[finite table procedure](../unworkable/leaving_out_a_collection.md#22-deciding-whether-any-finite-list-works)
also allows variables for finite lists of positions. Include a state that starts
on $C_M$ and switches at each successive row. When a quantified variable needs
more rows, continue switching in the extension search. This decides the same
questions as before with the new unary test.

### 2.2 Why adding a single row would be insufficient

Write $W$ for all positions and $p$ for its power set in the proposed
interpretation. If $C_M$ is given by an ordinary row, then $C_M$ is also a
member of $p$. It has a power set of its own. For every fixed finite group $F$,
the family of subsets of $W$ meeting $F$ must include $C_M$ exactly when $C_M$
meets $F$. The same applies to every finite alteration of either side.

In the previous finite readings, a sublist of a large cutoff represented either
itself or a set with finitely many omissions. Neither reading works for $C_M$ at
every cutoff. We must change which sets the finite sublists can represent. We
will prove that in the enlarged interpretation the subsets of $W$ are exactly
the finite alterations of

$$
\varnothing,\qquad C_M,\qquad C_Q,\qquad W.
$$

## 3. Retaining enough of a group

We use the instructions and proofs of
[The Greatest Member Under Selection](the_greatest_member_under_selection.md#6-reading-all-the-answers-as-sets),
with the following changes. All formulas in this section are order formulas with
sides. A formula about a group may additionally ask whether a mark belongs to
that group. Its quantifiers range over marks.

### 3.1 Finite inputs

Use two kinds of intervals.

- A whole interval contains both sides between its endpoints, including the
  endpoints.
- An interval on a side takes just the members of that side between the
  endpoints.

Keep the
[condition on tests](the_greatest_member_under_selection.md#41-a-condition-on-tests).
For a formula $K(F)$ on a finite group supply a bound $b$. For each $F$ there
must be a $T\subseteq F$ made of at most $b$ intervals such that $K$ has the
same answer throughout

$$
T\subseteq U\subseteq F .
$$

Call the test a **whole interval test** when the retained intervals must be
whole. Call it a **side interval test** when they may be taken on separate
sides. A whole interval splits into at most two side intervals. The second
permission therefore includes the first. In either case allow the
[earlier selectors](the_greatest_member_under_selection.md#42-selecting-members)
with the corresponding kind of retention. A selector must keep the same selected
value on every nonempty intermediate input. Also keep the first omission $q(F)$,
preserved by retaining the initial interval before it.

The proof for Boolean combinations and order tests on selected values is
unchanged. Take all the witnesses together. Check a proposed bound by the finite
table procedure, quantifying over the finite inputs, the retained intervals and
the intermediate lists. For fixed sizes use increasing tuples. At a mark $F=i$
replace membership in $F$ by being earlier than $i$.

**Example.** Test whether $F$ is an initial portion of $C_M$. When true retain
$F$ as a single side interval, or nothing if empty. When false retain a member
of the wrong side or a selected member above a missing member of $C_M$. This is
a side interval test.

### 3.2 Infinite inputs with one side eventually present

Say a group is **mixed** if beyond some position it contains every position of
one side and none of the other. For a mixed subset $D$ of $W$ use its actual
omissions $O=W\setminus D$. These are mixed too. Specify which side the
omissions eventually contain.

Allow a formula $K(O)$ with the following retention condition. We may retain
boundedly many side intervals and side rays. A side ray takes all positions of a
specified side from some position onward. The retained $T$ must be a subset of
$O$. Require the answer to stay unchanged on every intermediate $U$ with the
same eventual side as $O$. We may always include a sufficiently late ray so that
$T$ itself has that side.

The answers to all these tests and the stated retention condition can be checked
by the finite table procedure. Represent $O$ for this calculation by its
eventual side and the finite list of positions where its membership differs from
that side. Membership in $O$ can be read from these data. Thus quantification
over mixed inputs of a given eventual side uses only quantification over finite
lists.

The distinction between the omissions and the list of changes matters. Our
condition concerns removing actual omissions. We make no assertion that removing
a change from a list of changes has the same effect.

For example, the first member of $D$ is the first omission of $O$. Retain the
initial interval in $O$ before it. For a fixed group $B$ eventually constant on
each side, both

$$
B\subseteq O,\qquad B\cap O=\varnothing
$$

are allowed tests. In the first case a true answer is preserved by retaining $B$
itself, a finite union of side intervals and rays. A false answer stays false
under removals. In the second case a true answer survives all removals and a
false one needs only one witness. As before we can combine the tests by Boolean
operations.

## 4. Forgetting which group we started with

The following three facts will give Union. They also explain why we distinguish
the two kinds of intervals.

**Lemma 2.** Given a test as in §3, whether there is a qualifying group
containing a prescribed member, missing a prescribed member, or giving
prescribed values for the allowed selectors and first omission is an order
formula with sides. On a mixed omission input we use only the first omission as
an output.

_Proof._ Retain the witnesses for the test and the prescribed values. Retain
each required member as well. Missing members stay missing. In the mixed case
include a late enough ray of the eventual side. We have reduced existence to
existence of a bounded number of intervals and possibly rays. Quantify over
their endpoints and substitute the resulting order condition for membership
everywhere. This also handles any finite number of the prescribed requirements
together. $\square$

For families indexed by a nonempty finite $F$ we will split the inputs according
to which sides occur. When both occur, require whole interval tests and
selectors. When only one occurs, allow intervals in that side. In the latter
case preservation is required on intermediate nonempty subsets of that side. We
may retain a member from each side present. Every old whole interval witness is
still available. Each case extends to a side interval test on arbitrary finite
inputs by testing the sides present first. If a selector needs a value outside
its case, use the least member on nonempty inputs there.

**Lemma 3.** Let $K(F)$ be such a family condition, including its case. For
finite or mixed $O$, the question whether some qualifying $F$ lies inside $O$
gives a test of §3.1 using side intervals or of §3.2, respectively.

_Proof._ Shrink a successful $F$ to its witnesses, keeping the sides present.
Try the bounded number of intervals using endpoints, requiring all their
positions to lie inside $O$. This gives the required formula. When true retain
the resulting smaller $F$ inside $O$. When false arbitrary removals from $O$
preserve failure. $\square$

**Lemma 4.** For finite $Z$, whether some qualifying $F$ is disjoint from $Z$
depends on only finitely many fixed positions of $Z$. These positions and the
test can be found.

_Proof._ Shrink $F$ as in Lemma 3. In the case of one side use intervals in the
order of that side. On substituting the intervals, the endpoint condition
reduces to an order formula on blocks by Lemma 1. We avoid the blocks of the
entries of $Z$ on this side. Apply the
[earlier finite avoidance proof](the_greatest_member_under_selection.md#53-avoiding-another-group)
in block order.

In the case of both sides the intervals are whole. Here are the details needed
to keep the side tests correct. Record the endpoints, the fixed marks and $e$ in
order with ties, their sides and the lengths of the intervening gaps truncated
at a bound $d$. These data decide the endpoint condition for large enough $d$.
In the
[order induction](../unworkable/which_parts_of_a_power_set_can_we_recover.md#22-a-finite-test-for-order-conditions),
to insert a quantified position increase the previous bound $d$ to $2d+2$. A gap
at least this long permits either side with at least $d$ positions remaining on
both sides of the insertion. Shorter required distances to an endpoint can be
tried individually with their forced sides. Above the last position both sides
are always available arbitrarily far out.

With $h$ endpoints take $B>h(d+2)$ and $B>d$. After the last fixed mark locate
the first gap of length at least $B$, counting the gap starting at that mark as
a possibility. Up to its left end all positions are bounded by the last fixed
mark and $h$ steps of length $B+1$. If there is no such gap everything is
bounded.

- At a gap outside all the intervals, move the whole suffix by complete blocks
  past $Z$. This keeps every side and every truncated gap. A bounded prefix
  missing $Z$ with such a free continuation suffices.
- At a gap covered by an interval, shorten this and each later gap to the
  shortest length agreeing with its record and sides. Each uses at most $d+1$
  intermediate positions. All the new endpoints after the left end fit inside
  the old filled gap. Every newly used position was already selected there, so
  it misses $Z$.

Trying all bounded trials and bounded prefixes with free continuations now gives
just a finite test of fixed positions as in the earlier proof. The second step
uses every position in the filled gap, which is why we kept whole intervals when
both sides occur. $\square$

## 5. The names and the finite readings

### 5.1 Rows

Use the
[previous names](the_greatest_member_under_selection.md#61-the-instructions)
with explicit entries, rows and power arguments. Explicit entries and arguments
are shorter names. A plain name has only explicit entries. A power argument must
be large, meaning other than plain. The template of a row uses finite braces and
the allowed leaves. For finite $F$ write

$$
D_F=W\setminus F,\qquad
N_F=\{Z\in p:Z\cap F=\varnothing\},\qquad
H_F=\{Z\in p:Z\cap F\ne\varnothing\}.
$$

Use the following instructions. An output may also use fixed ordinary lists.

- **Ordinary.** Use a tuple of marks and an order formula with sides. All inputs
  occur in the output.
- **Finite group.** Use a finite nonmark $F$, selectors and $q(F)$, requiring
  $F$ in the output. Use side interval tests and selectors.
- **Finite omissions.** Use these same permissions on nonempty finite $F$, now
  allowing marks too and requiring $D_F$ in the output in place of the
  requirement to use $F$. Both may occur. Supply $D_e=W$ separately.
- **Mixed omissions.** Use $D=W\setminus O$ and, if desired, $\min D$. Require
  $D$. Use the conditions of §3.2 on the actual omissions $O$ for one specified
  eventual side.
- **Family.** Use a nonempty finite $F$, selectors, $q(F)$, $D_F,N_F,H_F$,
  requiring $N_F$ or $H_F$. Use the conditions preceding Lemma 3.

On finite inputs keep the previous size thresholds and fixed-size versions. At
fixed sizes the increasing tuple allows any order formula with sides. All the
old instructions are available.

Normalize as before. To decide whether a mixed row has finitely many outputs,
test whether any entry of the **exception list** can be arbitrarily late, by
§2.1. For either eventual side this list uniquely determines the input. Every
bounded range can be enumerated and written explicitly. The same proof as before
applies to finite inputs. For a fixed mixed $D$ use an ordinary row, since a
side and finitely many changes are an order test with sides.

One earlier expansion changes. To name a fixed $H_F$ include marks, finite
nonmarks and finite-omission values meeting $F$ as before. Also use both mixed
rows with $F\nsubseteq O$, allowed by §3.2. For $N_F$ a power argument $D_F$
still suffices. All special leaves at fixed inputs now have names.

### 5.2 Three possible infinite continuations

Use
[the same three ranges](../unworkable/leaving_out_a_collection.md#4-three-finite-ranges).
Take a sufficiently late $n$, then a sufficiently late $r$ depending on $n$,
then a sufficiently late $m$ depending on both. We write $i<m$ for a position
before $m$ and use $m$ also for the list of all these positions.

Reserve a sublist of $m$ for each of the following omission groups $O$.

1. A finite sublist of $r$.
2. A group agreeing with $C_M$ from $r$ onward.
3. A group agreeing with $C_Q$ from $r$ onward.

In every case the reserved list is

$$
d_O=\{i<m:i\notin O\}.
$$

From $r$ to $m$ the list contains both sides, only the second side or only the
first. With a long enough gap these distinguish the cases and the list
determines all of $O$. No two reservations coincide. For example, using dots for
omitted positions, the following continuations are possible when $r$ starts a
block.

| Omissions from $r$ onward | Next three blocks of the reserved list        |
| ------------------------- | --------------------------------------------- |
| None                      | $C_M\,C_Q\quad C_M\,C_Q\quad C_M\,C_Q$        |
| All of $C_M$              | $\cdot\, C_Q\quad\cdot\, C_Q\quad\cdot\, C_Q$ |
| All of $C_Q$              | $C_M\,\cdot\quad C_M\,\cdot\quad C_M\,\cdot$  |

Here a side symbol means that the corresponding position is present. Each list
grows beyond any given size uniformly as $m$ increases past $r$. The first kind
contains the final position before $m$. The other two contain a position above a
missing one. Thus no reserved list is an earlier mark.

Calculate $c(a)$ for a name $a$ using its explicit entries and all sublists of
each power argument's calculation. Ordinary tuples use positions earlier than
$m$. Finite group rows use the unreserved nonmark sublists of $m$. Finite and
mixed omissions use all the indicated reservations satisfying their conditions.
Evaluate a mixed condition on the **full** $O$ recovered above. Read $D$ as
$d_O$, and its first member as the first member of $d_O$.

Family rows use nonempty $F\subseteq n$ and the readings

$$
u_F=\{Z\subseteq m:Z\cap F=\varnothing\},\qquad
v_F=\{Z\subseteq m:Z\cap F\ne\varnothing\}
$$

for $N_F,H_F$, respectively. These are exactly the readings of the fixed
expansions in §5.1 once the input fits. Every unreserved sublist misses a
position from $r$ to $m$ since otherwise it would have the first continuation.
All first omissions and selected values used by the rows are earlier than $m$.

### 5.3 Recognizing an output

Raise the finite size thresholds past a common brace bound $k$, supplying the
smaller sizes by tuple cases as before. Take $m$ far enough beyond $r$ that all
reserved lists have more than $k$ entries, and all sublists of $r$ are
unreserved.

The
[previous recognition test](the_greatest_member_under_selection.md#62-finite-readings)
stops at the first node on each branch larger than $k$ that is no earlier mark.
It still works.

- Ordinary outputs have no stop.
- Finite group outputs stop at the unreserved input.
- An omission output has exactly one distinct reserved sublist among its stops.
  Its continuation distinguishes finite from mixed omissions and recovers the
  input. An additional finite omission parameter in the template is a sublist of
  $r$.
- A family output has a stop outside the sublists of $m$, determined as $u_F$ or
  $v_F$ by membership of the empty mark. Its singleton tests recover $F$.

Thus the kinds are disjoint and all but ordinary rows recover their inputs. For
comparisons at the same input the old brace test treats large exceptional leaves
as distinct letters. The new mixed templates need only one such letter and the
first member of $D$. The remaining order test on that member is allowed by
retaining the initial interval of omissions. For finite inputs, comparing
selected values uses the retention bounds of §3.1, splitting mark inputs as
before. On family rows use the same side case on both templates. These
comparisons are available inside their respective row conditions.

## 6. Do the readings give the intended sets?

**Theorem 2.** Inclusion and membership of any two fixed names settle at
sufficiently late ranges in the order of §5.2. A failure of inclusion has a
fixed name as witness. Under the resulting interpretation the subsets of $W$ are
exactly the finite alterations of the four groups in §2.2.

_Proof._ We follow the
[uniform membership induction](../unworkable/leaving_out_a_collection.md#5-uniform-membership-tests)
with the
[changes for selectors](the_greatest_member_under_selection.md#63-uniform-membership-and-fixed-witnesses).
We give the changes for the new infinite values explicitly. Uniformity here
requires that the tests hold at once for all inputs admitted at the cutoffs.

### 6.1 Which names give only marks?

Every large name supplies arbitrarily many fixed named entries eventually
present and distinct together. For rows use §5.3 at finitely many fixed inputs
and the ordinary tuple proof. For a power argument use singletons of its fixed
entries.

If a large name supplies only earlier marks, only ordinary variable rows and
explicit mark entries can contribute. Indeed each other infinite row has a fixed
output that is no mark. For an ordinary brace row use bounded root size and
infinitely many distinct outputs. For the other kinds use the stopping test on a
fixed input. A power argument supplies a singleton of a nonempty entry, which is
no mark.

Consequently the reading of a large name is either eventually $B\cap m$ for a
fixed infinite $B$ as in §2.2, or contains a fixed named entry eventually
outside $m$. Here we used Lemma 1 on each ordinary variable row. In the first
case the result is a reservation once $r$ exceeds the exceptions. It is no
earlier mark. In the second case it cannot be an earlier mark either. These
arguments induct through explicit entries and power arguments as in
[the original large name proof](../unworkable/leaving_out_a_collection.md#51-recognizing-marks).
A plain name is a sublist of $m$ eventually just when each entry is a fixed
mark.

### 6.2 Testing row outputs

Ordinary template membership in a fixed name remains an order formula with
sides. The new rows do not match ordinary outputs by §5.3. The earlier induction
through braces and power arguments uses only order quantifiers and comparisons
of ordinary templates. Thus for every fixed $a$ we know a group $B_a$ such that
for all $i<m$ together, eventually

$$
i\in c(a)\ \Longleftrightarrow\ i\in B_a .
$$

Each $B_a$ is eventually constant on each side. Take $r$ beyond the exceptions
of all the finitely many such groups in use.

For a finite group $F$ inclusion in $c(a)$ asks whether $F\subseteq B_a$. A true
answer survives removals. A false answer retains one offending position. This is
a side interval test. Equality of a sufficiently large unreserved $F$ with a
fixed name is impossible. A fixed finite list is too small, and a fixed infinite
group of marks is reserved.

For either kind of omission row the inclusion tests are

$$
\begin{aligned}
d_O\subseteq c(a)&\quad\Longleftrightarrow\quad
W\setminus B_a\subseteq O,\\
c(a)\subseteq d_O&\quad\Longleftrightarrow\quad
c(a)\subseteq m\ \text{and}\ B_a\cap O=\varnothing.
\end{aligned}
$$

The condition $c(a)\subseteq m$ was decided in §6.1. For the other conditions
any failure from $r$ onward appears already in the first complete block beyond
$r$. This proves the equivalences uniformly. The right sides are allowed by §3.2
for mixed inputs. For finite omissions use the same argument on disjointness.
Containment of $W\setminus B_a$ requires a fixed finite list to be included, or
fails if that complement is infinite.

These are exactly the extra leaf tests required by the
[three lower kinds of rows](../unworkable/leaving_out_a_collection.md#52-the-three-lower-kinds-of-rows).
At mixed rows descend through bounded braces, using the two inclusions at $d_O$,
ordinary comparisons at $\min D$, and §5.3 to compare against other rows. This
uses no template variable for the finite list of changes. The argument for
finite omissions that expose their input still works since that input is an
unreserved sublist of $r$. Ordinary parts using selectors give the permitted
tests by §3.1. Recursive membership tests at powers shorten the argument as
before.

It follows that membership in $c(a)$ on sublists of $m$ has the following
uniform description.

| Candidate                        | Test                                |
| -------------------------------- | ----------------------------------- |
| Earlier mark                     | Order formula with sides            |
| Unreserved finite nonmark        | Side interval test                  |
| Reservation for finite omissions | Side interval test on the omissions |
| Reservation for mixed omissions  | Test of §3.2 on the omissions       |

At each bounded size an order condition on the tuple gives a side interval test
by retaining that tuple. One may retain enough entries to detect excessive size
on larger inputs.

### 6.3 Family leaves and power arguments

For each nonempty $F\subseteq n$, membership of a reservation in $u_F$ is
precisely $F\subseteq O$. For $v_F$ negate that condition. On unreserved $Z$ use
disjointness from $F$ or its negation. Thus for inclusion between a family leaf
and $c(a)$ we can look for a counterexample among all finite lists and all three
kinds of infinite continuations using §2.1. In the direction from $c(a)$ also
require every entry to be a sublist of $m$. The
[earlier test for this requirement](../unworkable/leaving_out_a_collection.md#53-tests-on-every-sublist)
extends directly. Only a bare $D$ qualifies in a mixed row, since a brace above
it has a descendant that is no earlier mark.

A counterexample at the cutoff gives an input to one of these searches.
Conversely fix $n$. There are finitely many $F$ to consider. Whenever a search
succeeds, find a witness by finite enumeration after the decision. Take $r$
beyond the entries of all finite omission witnesses and the exceptions of all
mixed ones. Take $m$ large enough for the finite group witnesses to fit and be
smaller than every reservation. This proves uniformity for the family
comparisons. Descent through family templates uses the same finite table tests
as in
[the earlier Lemma 5](../unworkable/leaving_out_a_collection.md#54-family-rows).

Now use the
[fixed witness induction](../unworkable/leaving_out_a_collection.md#6-reading-the-names-together).
Rows again give fixed outputs whenever the membership or failure search
succeeds. For a mixed row this uses the finite list of exceptions to write down
a fixed ordinary name for $D$.

For a power argument giving $B\cap m$, every sublist is either unreserved or one
of our reservations. To look for a sublist missing from the other name, use the
table in §6.2 and require

$$
Z\subseteq B\quad\text{or, for a reservation,}\quad
W\setminus B\subseteq O.
$$

A fixed successful input eventually gives the required sublist. If no search
succeeds, all sublists are covered. If the power argument instead has a fixed
entry outside $m$, the previous proof builds a bounded list containing that
entry, witnesses against opposing powers and enough further entries to exceed
the brace sizes. The list cannot be any bare reservation since all three kinds
grow uniformly.

This completes the induction. Eventual equality allows substitution and the
fixed witness identifies inclusion with inclusion tested on all named members.
Each infinite subset of $W$ is therefore as in §6.1. Conversely every such group
has an ordinary name by §2.1. This proves Theorem 2. $\square$

## 7. Keeping the set axioms together

**Theorem 3.** The eight
[fixed set sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
and
[finite transfer](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
hold in this interpretation. The earlier results about finite groups, their
selectors and the families indexed by them still hold. Both sides of §2 and the
families of all their finite initial portions exist as sets, including the
graphs taking those portions $F$ to $D_F,N_F,H_F$.

### 7.1 Specifying a family of subsets

The table of §6.2 now describes membership on actual subsets of $W$. Fix any
particular input and take sufficiently late ranges in Theorem 2. Conversely each
combination of the listed tests gives a family inside $p$. Use the bare rows and
supply the empty omission separately. Thus we still have Boolean operations
inside $p$, intersection with any named set and
[quantifier-free Separation there](../unworkable/every_group_containing_the_chair.md#62-a-full-description-inside-p).

In particular the set of all finite groups of marks exists by using the always
true test on finite inputs and the always false test on all other inputs.

For the finite groups passing a side interval test, use ordinary rows on mark
inputs and finite group rows on nonmarks. The ordered-pair construction of
[the preceding paper](the_greatest_member_under_selection.md#71-subsets-of-the-marks-and-their-families)
gives the selector graphs and the finite-omission graphs. For the family
conditions preceding Lemma 3 it also gives the $N_F,H_F$ graphs. In particular,
initial portions of one side use just one interval on that side. Supply the
empty input by the values $W,p,e$ for the three operations respectively.

### 7.2 Union

We check the changes to
[the earlier Union proof](the_greatest_member_under_selection.md#72-union). An
unbounded ordinary variable row still contributes all of $W$ to the union, since
each of its outputs contains all earlier marks. For a bare finite group use
Lemma 2. For either kind of bare deletion, a mark occurs exactly when some
qualifying omission group misses it. Lemma 2 gives an ordinary row for this too.

For a bare $H_F$, by Lemma 2 the positions occurring in any qualifying input
form a group $B$ eventually constant on each side. We want the subsets meeting
$B$.

- On a finite input this test can retain a single point of intersection when
  true. A negative answer survives removals.
- For a deletion with omissions $O$ ask whether $B\nsubseteq O$. This is allowed
  for both kinds of omissions by §6.2.

For a bare $N_F$ we want the subsets disjoint from some qualifying $F$. On
finite inputs use Lemma 4. For either kind of deletion use Lemma 3 to ask
whether some qualifying $F$ lies inside $O$. These contributions are all
available by §7.1.

At braces split into the immediate children. If a family leaf remains keep the
same condition. If a child needs only a finite omission or finite group row, the
original family condition and selectors are permitted there by §4. On a mark
input use the order definitions. If all that remains of the parameter is a tuple
of selected values or a first omission use Lemma 2. In particular, when $D$
disappears from a mixed row its only possible remaining variable is $\min D$.
Ordinary and fixed-size rows project as before. Explicit entries and power
arguments contribute their members. This proves Union.

### 7.3 Choice and the other fixed sentences

For a family of nonempty sets no power instruction is present. Follow the
[previous choice graph proof](the_greatest_member_under_selection.md#73-the-remaining-fixed-sentences).
Normalize to common bounds. In ordinary rows keep the first tuple giving each
output in the first matching row. In other rows remove repetitions by the
recovered input and the equality tests of §5.3. These use only permitted Boolean
combinations. An output and its ordered pair with a chosen member can therefore
be generated in the same kind of row.

For a bare mixed $D$ choose $\min D$. For finite omissions choose the first
omission of the parameter. For $N_F$ choose $e$, and for $H_F$ use the singleton
of the first member of $F$. The latter selector works on either family case.
Choose the first member of a finite nonmark, $e$ in a nonempty mark, and a
written child at a brace. Handle remaining explicit entries by the finite tests
of Theorem 2 as before. This proves Choice by constructing the graph.

Theorem 2 gives Extensionality and correctness of all power arguments. Plain
inputs use all sublists for Power Set. Plain names give Empty Set and Pairing,
and $W$ gives Infinity. The
[Foundation induction](../unworkable/leaving_out_a_collection.md#73-foundation)
uses ordinary lists, then subsets of $W$, families of such subsets and finite
braces, before inducting over names and their subsets. All new leaves belong to
these same cases.

### 7.4 Transfer

For finitely many specified names we again obtain a translation of ordinary
lists preserving and reflecting equality and membership and recovering those
names at their finite readings. We detail the changes to the
[reservation argument](../unworkable/leaving_out_a_collection.md#81-why-the-reservations-agree).

Include $W$ and close the specified list under entries and arguments. Reserve
the results of specified large names for those names, and the family leaves for
all nonempty sublists of $n$ as before. Reserve every $d_O$ of §5.2 for the
actual $W\setminus O$. Choose $n$ late enough for every specified value equal to
a nonempty-input family leaf. Choose $r$ beyond all exceptions in specified
infinite subsets of $W$. Theorem 2 and the finite searches of §6 give these
bounds. Comparisons with the specified names use the uniform tests of §6. For
any fixed $n,r$ only finitely many extra reservations remain. Their literal
readings depend only on $m$ once the parameters fit, so their mutual inclusion
tests agree by taking $m$ late enough, as in the earlier proof.

Translate other lists by plain translation of their entries. The earlier
recovery and injectivity proofs use only these agreements and the fact that
reserved values are infinite. The marks in the image are precisely those earlier
than $m$. Among sublists of $m$ the reserved ones are exactly the $d_O$. Each
such translation preserves membership at every earlier position. This suffices
for membership at the reserved family leaves since their parameters lie below
$n$.

For mixed rows an image value $D$ can occur only at its reservation. The finite
input recovers its entire omission group, including the correct eventual side.
The test is therefore unchanged, and the first member is an earlier mark. The
other rows use the previous preimage argument with unchanged finite inputs and
unchanged sides of earlier positions. The
[final inclusion and membership induction](../unworkable/leaving_out_a_collection.md#83-the-row-test-under-translation)
now applies without alteration. This proves Theorem 3. $\square$

## 8. Which restriction remains?

The
[missing family](the_greatest_member_under_selection.md#8-a-consequence-and-a-limit)
consists precisely of the finite initial portions of $C_M$, including the empty
one. Its union is $C_M$. We now have the family and its union. On the set of all
finite groups of marks, keep each qualifying group and send every other group to
the empty group. Its range is the same family. This settles both instances from
that paper.

Consider instead finite groups beginning at $e$ with **two** intermediate
positions between successive selected members. Include the empty input. This is
again a bounded condition on a proposed group. For successive selected $i<j$,
quantify over members of $j$ to check how many lie strictly above $i$.

The union of this proposed family would take every third position starting at
$e$. Group successive positions in blocks of six, beginning at $e$. In every
block the union takes the first and fourth. On each side there are positions in
the union and positions outside it arbitrarily far out. This contradicts
Theorem 2. Thus this instance of Separation and the corresponding Replacement
instance fail here.

The space axioms did not impose the former finite or cofinite restriction. We
had kept one kind of comparison and discarded another. Allowing the answers of
the participants themselves changed the sets we could collect. The new
restriction comes from retaining just the order and this one additional answer
in ordinary rows. Section 1.4 shows that the same Entities can exhibit the very
pattern missing here. To collect it in this interpretation we would need to
admit more tests and justify their joint use in the set operations.

We used ordinary proof logic including classical cases and induction on finite
writings. The two sides required neither an assumed numbering of the Entities
nor a numerical reading of Equal Contribution. The proof of the set sentences
used no prior set universe or external choice principle. A derivation of all of
ZFC remains open.
