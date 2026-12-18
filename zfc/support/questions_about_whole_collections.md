# Questions About Whole Collections

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Can we ask whether two selections together make a third, using just the whole
participants? We give one Similarity question whose tie says exactly that the
selections are disjoint and their union is the third. The question has the same
form for every finite size. A fourth selection allows overlap on both sides.

Moving every selected respondent one step toward a fixed subject is another
operation on the whole. Applied to the selections that describe cuts, it gives
precisely doubling. We collect the graph of doubling, keeping the eight fixed
set sentences and finite transfer in a single interpretation. We also obtain
addition.

We specify the new questions by operations on Collections. Finite tables enter
the proof that certain searches finish. We identify a remaining restriction on
asking questions about families and give instances of Separation and Replacement
that still fail.

## 1. The question we want to ask

Consider a chair, a desk and a lamp. Put the chair and desk in one group and the
desk and lamp in another. If we put all three in a third group, have we
accounted for every participation? The desk occurs in both of the first two
groups. We need a fourth group containing just the desk to balance the
comparison.

We want to distinguish exactly these cases, even if the four groups are given to
us as whole Collections and we do not know how many participants to look for.

We work with the
[family built on three individuals](matching_two_collections.md#1-which-two-groups).
The room example describes the intended question. The proof will concern
selections from this particular family. No ability to read the contents of an
arbitrary Collection is assumed.

### 1.1 What the axioms supply

Keep the references $M,Q,X,R,S$ of the
[opposite answers construction](every_other_collection.md#12-two-opposite-answers).
For clarity, $Q$ is an individual and the other four contain all three
individuals. Asked about $M,Q$, the respondent $R$ favors $M$, $S$ favors $Q$,
and $X=(R,S)$ ties. Put

$$
J(U)=[X,U].
$$

In identities square brackets describe a grouping, with $[U,U]=U$ denoting a
repeated reference. We will check distinctness for actual pairings. We use
exchange,

$$
[[A,B],[C,D]]=[[A,C],[B,D]],
$$

reversal of a pair, and substitution, as in the
[structural proof](the_greatest_member_under_selection.md#11-the-structural-test-we-use).
Applying this test to the starting participants as in
[Every Other Collection](every_other_collection.md#12-two-opposite-answers)
gives the strict bounds

$$
Q\prec S\prec X\prec R\prec M.
$$

These bounds distinguish participants by padded descriptions. They make no
assignment of numerical weights. A pairing of strictly separated endpoints lies
strictly between them in this test.

Write $W$ for the trials beginning with $R$ and continuing by $J$. The first
trial is $e$ and $s(i)$ is the successor of $i$. Asked about two distinct
trials, $X$ strictly favors the later one by the
[derived comparisons](reading_the_participant.md#11-two-trials-at-each-position).
We use this order alone to specify a selection. A different order of
presentation of the participants has no effect.

### 1.2 Two ways of participating in the same question

A selection here is any finite group of trials. A trial can be present or
absent. For each selection $A$ form two participants $P(A),N(A)$, one for use on
each side of a comparison. They carry the very same selection.

For the empty selection take $X$ in either role. Otherwise let $A'$ be the
selection whose trial $i$ is present just when $s(i)$ is present in $A$. Set

$$
\begin{aligned}
P(A)&=[a,J(P(A'))],&
a&=\begin{cases}R & e\in A,\\ X & e\notin A,\end{cases}\\
N(A)&=[c,J(N(A'))],&
c&=\begin{cases}S & e\in A,\\ X & e\notin A.\end{cases}
\end{aligned}
$$

At the last selected trial this simply gives $(R,X)$ or $(S,X)$. Stop there when
forming actual pairs. Additional absences at the end would leave $X$ unchanged.
Thus an empty selection uses an existing reference and requires no empty
physical Collection.

For example, selecting just the first and third trials gives the positive
participant

$$
[R,J(J(J([R,X])))] .
$$

The third trial supplies $[R,X]$, the absent second trial applies $J$ twice, and
the first completes the displayed expression.

Induction gives $X\prec P(A)\prec R$ and $S\prec N(A)\prec X$ for nonempty $A$.
Each actual pairing is legal by these bounds. Agreement gives the strict answer
of its side for every nonempty selection. Empty selections tie.

There is a reason for the extra $J$ in the definition. If we used just
$[a,P(A')]$, a selection of the second trial alone would give $[X,[R,X]]$. Two
copies of this description would already equal the grouping of a selection of
the first trial alone with an empty selection. The test below must distinguish
those cases. We will prove that one extra neutral pairing suffices.

## 2. One question about four whole participants

### 2.1 Making every pairing legal

We will combine participants whose equality we cannot assume we know. For $U,V$
assembled from $R,S,X$ with an occurrence of $X$ in each expression, use

$$
L(U,V)=((R,U),(S,V)).
$$

Every such expression lies strictly between $S$ and $R$. In particular the first
two pairings are legal.

To see why $(R,U)$ favors $M$, distribute $R$ through the description of $U$ by

$$
[R,[Y,Z]]=[[R,Y],[R,Z]] .
$$

At the leaves $[R,R]=R$ favors $M$, $[R,S]=X$ ties and $[R,X]$ favors $M$. At
least one leaf is of the last kind. Agreement therefore gives the strict answer.
If two descriptions in this calculation coincide, their common answer suffices
by repeated reference. Equivalently an answer contrary to the asserted strict
preference would first force the relevant children to differ, allowing Agreement
as in the
[proof for two patterns](../unworkable/comparing_two_patterns.md#2-two-fixed-alternatives).
We use only that argument about Agreement.

Likewise $(S,V)$ favors $Q$. Thus the final pairing is legal. All the
respondents in these calculations have full support and lie strictly between $Q$
and $M$. They pass Participation for the question about $M,Q$ by using $Q$
itself and the other two individuals.

Exchange gives

$$
L(U,V)=[X,[U,V]]=J([U,V]).
$$

It has exactly the answer of $[U,V]$ by Agreement and the tie at $X$, even when
$U=V$. This also lets us apply $L$ again.

### 2.2 The comparison

**Theorem 1.** Given four finite selections $A,B,C,D$, ask the following
respondent about $M,Q$.

$$
L\big(L(P(A),P(B)),L(N(C),N(D))\big)
$$

At each trial compare how it participates on the left in $A,B$ with how it
participates on the right in $C,D$. The possibilities on each side are neither,
one and both. The first trial where they differ decides the answer, favoring $M$
for an excess on the left or $Q$ for an excess on the right. A tie means
agreement everywhere.

_Proof._ By exchange the displayed participant is $J(J(T))$, where

$$
T=[[P(A),P(B)],[N(C),N(D)]] .
$$

We only need the answer at $T$. Use $a,b,c,d$ for the first contributions as in
§1.2 and $T'$ for the same expression on the remaining selections. Exchange and
$[J(U),J(V)]=J([U,V])$ give

$$
T=[H,J(T')],\qquad H=[[a,b],[c,d]] .
$$

The description of $H$ reduces as follows. Write $J^2(U)=J(J(U))$.

| Left participation | Neither on right | One on right | Both on right |
| ------------------ | ---------------- | ------------ | ------------- |
| Neither            | $X$              | $J^2(S)$     | $J(S)$        |
| One                | $J^2(R)$         | $X$          | $J^2(S)$      |
| Both               | $J(R)$           | $J^2(R)$     | $X$           |

For example, both on the left and one on the right give

$$
[R,[S,X]]=[[R,S],[R,X]]=J^2(R).
$$

One on each side gives $[J(R),J(S)]=J(X)=X$. The other entries follow by the
same exchange or by repeated reference.

When $H=X$, the answer is that of $T'$. When $H=J(R)$, it is that of $[R,T']$,
strictly favoring $M$ by §2.1. For $H=J^2(R)$ it is that of $[J(R),T']$. Put
$U=[P(A'),P(B')]$ and $V=[N(C'),N(D')]$. Then

$$
[J(R),T']=[[X,U],[R,V]] .
$$

The first child ties or favors $M$. The second strictly favors $M$ by §2.1.
Hence the whole favors $M$. The two cases involving $S$ interchange the sides.
Removing a common trial eventually gives a difference or leaves all four
selections empty. In the latter case $T=X$. $\square$

### 2.3 What a tie lets us do

Write $A\sqcup B=C$ for the tie with $D$ empty. It requires that every trial in
$C$ be in exactly one of $A,B$ and that every other trial be in neither. Thus it
tests disjoint union. Taking $B$ empty as well tests equality. Inclusion of $A$
in $C$ asks for a selection $B$ completing this disjoint union. When it exists,
that selection consists precisely of the trials left over.

For ordinary union and intersection ask for a tie on $A,B,U,I$ with $I$ included
in $U$. A trial in neither input occurs in neither output. A trial in both must
occur in both. One in just one input must occur in $U$ alone. Thus the question
determines both outputs.

The single final question assumes participants supplied in the appropriate
roles. Even if we receive just $P(A)$, the opposite role can be constructed. A
tie at $P(A)$ itself detects the empty case. Otherwise take the part already
recovered, initially empty. Propose that the next trial is present and that no
later one is. Compare $P(A)$ against the negative of this proposal by Theorem 1,
using the other two inputs empty.

- A strict $Q$ means that trial is absent.
- A strict $M$ means it is present with more to come.
- A tie finishes the entire recovery.

In either strict case advance to the next trial, retaining the answer just
obtained. This terminates at the last selection. The reverse procedure works
from $N(A)$.

The question in Theorem 1 has fixed size once its inputs are given. The work to
supply those inputs can grow. For infinite proposed selections the same question
works on each finite initial segment. A first disagreement persists through all
longer segments. Agreement through one segment gives no right to conclude
agreement forever.

## 3. Moving the whole selection

Let $\sigma A$ select exactly the successors of the trials in $A$. The
definition of §1.2 gives

$$
P(\sigma A)=J^2(P(A)),\qquad N(\sigma A)=J^2(N(A)).
$$

This is a fixed operation on the whole participant. For a nonempty selection
both pairings with $X$ are legal by strictness. In the empty case retain $X$.
Theorem 1 can now test that one selection is the move of another.

### 3.1 Why this move gives doubling

Order the finite selections by their **greatest difference**. At the greatest
trial where they differ, the selection containing that trial comes later. This
uses the order derived from $X$. A nonempty finite group of distinct trials has
a greatest member by the
[comparison argument under Selection](the_greatest_member_under_selection.md#2-a-fixed-subject-that-makes-all-the-comparisons).

Theorem 1 reads the earliest difference. We are using the greatest one here to
order the selections, so that each has only finitely many predecessors. Every
selection belongs to exactly one of the two forms

$$
\sigma A,\qquad \sigma A\sqcup\{e\}.
$$

These two are consecutive in the stated order. A difference in the parents
outranks either decision about $e$. Removing the first trial and moving the
remainder back repeatedly reaches the empty selection. Equivalently on extending
a finite initial interval by one trial, the list of all its selections consists
of the old list followed by that very list with the new greatest trial included.
Thus the selections are exhausted by listing in this order, with only finitely
many before each one.

Associate the selections in order with the cuts of $W$. Write $A_i$ for the
selection at cut $i$. The empty selection corresponds to $e$. This
correspondence is forced once the two orders are specified. It can be computed
in either direction on each finite input.

**Theorem 2.** Moving all selected trials forward once gives the selection at
the double of the original cut.

_Proof._ The move of the empty selection is empty. On passing to the next parent
its first child advances by two trials, by the consecutive pairs just proved.
The double of a cut has exactly this property by
[the match of two adjacent intervals](matching_two_collections.md#3-a-new-way-to-read-the-trials).
Indeed advancing the starting cut advances the start of the second interval once
and gives one more trial to be matched. Thus from the empty match onward,

$$
A_{D(i)}=\sigma A_i,\qquad
A_{s(D(i))}=\sigma A_i\sqcup\{e\}.
$$

Here $D(i)$ denotes the unique cut giving the match. $\square$

For example, writing $0,1,2,\ldots$ for successive trials, the selections at
cuts $5$ and $10$ are $\{0,2\}$ and $\{1,3\}$. The whole operation on the first
is just two pairings with $X$. We can test the second by the equality case of
Theorem 1.

A trial in $A_i$ is a component of this representation of the cut. In the set
interpretation the **members of the mark** $i$ are still every cut earlier than
$i$. The two groups have different purposes. For example the mark $5$ has all
five earlier marks as members.

### 3.2 Questions made from the comparisons

Use finite selections as variables and allow the empty selection, disjoint union
and the move $\sigma$, with logical operations and quantifiers. Call these
**questions on selections**. All three basic tests have just been realized on
whole participants.

We can say that a selection is a singleton. It is nonempty and cannot split into
two nonempty selections. Membership of a trial means inclusion of its singleton.
Even the order on singletons can be recovered. For singletons $u,v$, ask for a
finite selection containing both, in which the successor of every member except
$v$ also belongs. If $u$ is at or before $v$, the interval works. Conversely the
greatest member of any such selection must be $v$.

It follows that all questions using the order on trials, membership in finite
selections, and quantifiers over both can be expressed here. The converse holds
as well. Disjoint union can be tested at every trial, and a move can be tested
by the successor relation from the order. We may use either formulation.

Through $i\mapsto A_i$ these questions apply to any finite tuple of cuts. For
example, comparing two cuts asks for the greatest difference of their
selections, and doubling asks for the move. No bound on the number of trials
represented by one input occurs in the question.

### 3.3 Matching intervals with different starts

Here is a further use. Given cuts $i,j,k$, ask whether the interval from $i$ to
$k$ exclusive of $k$ matches the interval before $j$. Require $i\le k$. We show
how to express this relation, written $i+j=k$, in §3.2.

Use a finite selection $C$ of trials that receive a carry, excluding $e$. At
each trial ask about the three participations in $A_i,A_j,C$. Require the
following conditions.

- The trial belongs to $A_k$ just when exactly one or all three participate.
- Its successor belongs to $C$ just when at least two participate.

These are finite cases of the membership questions above. The first carry is
absent. Each trial determines the next carry and the present output. Beyond the
last selected input trial any remaining carry disappears after one step. Thus
both selections exist uniquely.

To verify the interpretation, start with $j=e$. There is no carry and the output
is $i$. Advancing a cut by one changes its selection by replacing the initial
run of presences with absences and including the first absent trial. This is the
immediate successor by the greatest difference rule.

We check that advancing $j$ advances the output once. For any initial segment of
trials, the carry rule equates the total contributions of the two inputs in that
segment with the output there and the carry leaving the segment. Here the
contribution at a trial is the length of the interval represented by its
singleton. The first such length is one trial and the next is two copies of the
preceding one by Theorem 2. Hence each outgoing carry replaces exactly two equal
pieces. Concatenating the pieces of a selection gives its cut length by the
successor description above. Indeed a run of the first pieces followed by one
more unit combines successively into the next single piece. This proves the
assertion by induction, or directly by taking a segment beyond the final carry.

All length calculations here mean concatenations and matches of finite lists. No
contributions of individual Entities to Similarity were assigned numbers.

## 4. Which questions will we use together?

A set name in the earlier construction can supply entries in two ways relevant
here. One kind of instruction, an ordinary row, takes some cuts as inputs.
Another takes a group of cuts as a single input. For example, an ordinary row
can supply the ordered pair of two cuts. A group row can supply a finite group
together with its complement in $W$.

We keep these input types. The choice of available questions is a decision about
the interpretation. We will show exactly where it still restricts us.

1. **On cuts**, use any question on their finite selections as in §3.2. In
   particular we can operate on all the constituents of each cut together.
2. **On groups of cuts**, let a pattern be any question of the first kind with
   one cut as input. Use order on cuts, membership of a cut in a pattern, fixed
   parameters, logical operations and quantification over cuts and patterns.
   This includes every finite group, since we can list its cuts.

Call the two languages $U$ and $L$ respectively. In the second, a pattern
variable ranges over answers specified by finite formulas of the first. We
identify patterns that agree at every cut. There is no domain of arbitrary
infinite sequences assumed here.

The second language can ask if a group contains the least cut, or if every group
of a specified kind meets it. The first can ask if one cut doubles another. We
have yet to authorize a comparison of the internal selections of two variable
cuts while quantifying over arbitrary groups of cuts. We prove the consequences
of this distinction in §7.

### 4.1 A finite calculation derived from the questions

We need to know how to search for inputs to the rows, including when there is no
successful input. We now derive a calculation for $U$.

Write the selections of a tuple side by side, beginning at trial $e$. At each
trial record each selection's presence or absence. Stop anywhere after the last
presence. Allow the empty writing when all are empty. Appending columns of
absences must make no difference.

**Lemma 1.** A relation on tuples of cuts has a formula of $U$ exactly when a
finite procedure with a fixed finite list of states can read these columns in
order, updating its state on each, and recognize the relation independently of
the stopping point. The conversions work in both directions.

_Proof._ Empty, disjoint union and the move all have such tests. For the move
remember the preceding source bit, initially absent, and check it against the
current target. Require the final source bit absent so no unwritten target is
needed. Use tuples of states for logical operations and reverse acceptance for
negation.

For an existential quantifier omit one track. At every column keep all states
attainable by supplying either answer on the missing track. At the end also
allow any number of further columns with all visible tracks absent and the
missing track free. Close the finite state list under those steps until it stops
growing. Accept if an accepting state is attainable. Every successful finite
path gives a finite witness, and every witness has such a path. This proves the
first direction and gives a decision procedure for sentences.

Conversely take a finite initial segment containing all the selected trials,
allowed to extend past them. Use one finite selection for each state to say at
which trials that state is entered after reading the column. Require exactly one
at each trial of the segment and none outside it. Check the initial transition,
each successive transition and acceptance at the last trial. One may always take
a nonempty segment by padding. These are formulas by §3.2. Independence of
padding gives the claimed relation. $\square$

The order of reading can be reversed. Start with the possible accepting states
and at each column take all predecessors under that column. At the end test for
the starting state. Thus the same relations are recognized on the binary
addresses of
[Matching Two Collections](matching_two_collections.md#31-addresses) read
together with leading zeros as needed. Indeed Theorem 2 identifies the trial at
$e$ with the final digit and moving the selection with appending a zero for
positive cuts. The empty selection represents zero.

Consequently the unary patterns of §4 are **exactly** the previous binary
automatic patterns. A test expecting the canonical address skips leading zeros
and gives the answer for zero when no one appears. A test expecting padded
columns can use the canonical address. Lemma 1 also decides finiteness of a
relation on tuples, by asking for a bound above all coordinates, and lists the
tuples in the finite case.

The earlier
[proof for questions on patterns](matching_two_collections.md#4-can-we-ask-about-all-these-tables)
now applies to $L$ without a change of range. It decides sentences, recognizes
unary answers as patterns, and decides finiteness of a range of patterns with
enumeration in the finite case. Its proof that an existential witness has a
finite description is needed here. A separate answer on every finite segment
would not suffice.

### 4.2 Keeping several cuts at once

**Lemma 2.** Every $L$ question with just a tuple of free cuts and fixed
parameters can be written in $U$.

_Proof._ We extend the
[calculation for one free cut](matching_two_collections.md#44-what-can-be-collected-by-a-test-on-one-cut).
Recall its ingredients. A column for a free cut marks that cut just once among
the trials of $W$. A row at a trial contains all such marks and the answers of
the fixed parameters there. The earlier Lemma 3 assigns each row a value in a
finite associative multiplication table with identity. A beginning product and
the product of each repeated group of whole blocks decide the answer. The blocks
$B_k$ after $e$ consist of addresses with one followed by $k$ further digits.

Give the input cuts a common address width $d$, padding on the left. The
complete binary tree of depth $d$ lists in order exactly $e,B_0,\ldots,B_{d-1}$.
Generate the fixed parameters together by a state $q$ that ignores leading zeros
and supplies the value at $e$ if all digits are zero. With all free marks
absent, write $V_j(q)$ for the product on the continuations of length $j$. Its
value at zero depth comes from the current row. With $q_0,q_1$ the two
transitions,

$$
V_{j+1}(q)=V_j(q_0)V_j(q_1).
$$

Thus the vector repeats after a finite beginning. So do the unmarked whole-block
products. For sufficiently large $d$ take the entire tree as the beginning and
use one period starting with $B_d$ for the repeating product. Its value is given
by the phase of $d$. The finitely many shorter widths can be decided
individually.

To get the marked beginning product, retain just the paths to the input cuts. At
each depth keep in order

- the current nodes containing at least one mark, with their states and the
  indices of those marks,
- the products of the unmarked gaps before, between and after these nodes.

At a split, send each mark according to its next digit. An unmarked child
contributes its whole product from the vector at the remaining depth. Multiply
adjacent gap products in their order. At the leaves supply every mark assigned
there, including coincidences. Multiplying the resulting entries gives the
required product. There are at most as many retained nodes as input cuts.

The vectors and phases needed in descending order are available by the
[verified predecessor calculation](matching_two_collections.md#43-recovering-a-single-table-for-the-witness).
Keep all prospective depth states, checking each forward transition in reverse
and requiring the known depth-zero state at the end. Determinism in the forward
direction leaves exactly one complete depth sequence. Hence the entire
computation uses a fixed finite list of states for the given formula. Lemma 1
gives the $U$ question. $\square$

### 4.3 Searches that use both kinds of question

Suppose we are looking for a finite group satisfying an $L$ condition whose
least member doubles to its greatest. We can first ask which pairs of cuts occur
as the least and greatest members of some such group. This is an $L$ question on
two cuts. Lemma 2 puts the answer in $U$, where we can apply doubling and search
for a pair.

More generally use finite disjunctions of searches of the form

$$
\exists \vec i\,\exists \vec Z\,
\bigl(U_0(\vec i)\ \land\ L_0(\vec F,\vec Z,\vec i)\bigr).
$$

Here $\vec F$ denotes any remaining group inputs, $\vec Z$ denotes pattern
witnesses, and $\vec i$ denotes cut witnesses. For fixed $\vec F$ the argument
just given decides the search. We can also bind the remaining groups
existentially before deciding. After a positive decision find witnesses by
enumeration, since every pattern has a finite description and each fixed test is
decidable.

We can conjoin two searches by giving their witnesses different names and
combining their respective conditions. Disjunction and further existential
quantification are available as well. We will call this form an **existential
search**. In general we have no rule here to negate one and keep this form with
free group inputs.

There is an important case where both answers have this form. Suppose some cuts
are determined uniquely by $L$ questions on the group inputs. Then any $U$ test
at those cuts, or its negation, can be used. Bind the cuts and require their
defining conditions in the $L$ part. Put the desired test or its negation in the
$U$ part. This works on any stated case where the cuts exist uniquely. Ordinary
$L$ case distinctions and Boolean combinations of such two-sided tests are
therefore available.

## 5. One membership relation

**Theorem 3.** There is a single interpretation retaining the earlier rows in
which the following hold.

- Every $U$ relation on cut tuples can supply all its tuples as a set.
  Membership of an ordinary template in a fixed name is a $U$ question on the
  inputs.
- The subsets of $W$ are exactly the unary $U$ questions.
- The eight
  [fixed set sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
  and
  [finite transfer](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
  hold together.

_Proof._ We give the changes to
[the preceding interpretation](matching_two_collections.md#5-one-interpretation).
There is a difficulty here. If an ordinary pair of cuts in a larger group is
compared by $U$, the result need not be an $L$ question about that group. We
track which answers the proof actually needs.

### 5.1 Names and finite readings

Keep explicit entries, rows and power arguments, with entries and arguments
shorter names. A plain name has only explicit entries. A power argument is a
name other than plain. Use the
[five row templates](reading_the_participant.md#31-what-a-name-can-request) with
the following conditions.

| Input                            | Required in the output | Condition |
| -------------------------------- | ---------------------- | --------- |
| Ordinary tuple of cuts           | All input cuts         | $U$       |
| Finite nonmark $F$               | $F$                    | $L$       |
| Nonempty finite omissions $F$    | $D_F$                  | $L$       |
| Mixed omissions $O$              | $D_O$                  | $L$       |
| Nonempty finite $F$ for a family | $N_F$ or $H_F$         | $L$       |

Here $D_O=W\setminus O$ as before. A mixed omission has infinitely many cuts on
each side. The two family leaves are the groups of subsets of $W$ avoiding $F$
or meeting $F$, respectively. They are distinct from the two ways of carrying a
selection in §1.

Use the same auxiliary leaves and selectors as before, with their definitions in
$L$. A row forms a fixed finite expression in braces on the indicated leaves.
Quantification over its inputs is always over the specified full range. In
particular only the ordinary row conditions have changed, and they include all
the previous ones by Lemma 2.

For finite ranges supply explicit entries as before. For this step use Lemma 1
on cut tuples and the earlier finite range test on $L$ inputs. When raising size
thresholds, write small finite groups on increasing tuples. Their old conditions
on tuples are available in $U$ by Lemma 2. A fixed-size row still retaining a
deletion or family leaf keeps its $L$ condition. Its tuple entries are uniquely
determined by its input. This distinction will matter for Union.

Keep exactly the
[three successive bounds and reservations](matching_two_collections.md#51-names-and-readings).
Choose $n$ sufficiently late, then $r$ sufficiently late for $n$, then $m$
sufficiently late for both. The bound $m$ also denotes all earlier cuts.

- Use ordinary tuples below $m$. Use finite nonmarks on unreserved sublists of
  $m$.
- At $r$ include all finite omissions inside $r$ and a finite list of mixed
  omissions eventually covering each fixed one. For example use all formulas of
  $U$ of writing length at most $r$, with parameters written out in full over a
  fixed finite alphabet. Check mixedness and remove duplicates. Reserve
  $d_O=m\setminus O$ for $D_O$.
- For nonempty $F\subseteq n$ take $u_F,v_F$ to be the sublists of $m$ avoiding
  or meeting $F$. These read $N_F,H_F$.

As before take $m$ beyond witnesses to differences, failed inclusions and failed
disjointness among the listed patterns, their complements and all fixed patterns
needed in each proof. Require every reservation $d_O$ to exceed the common size
bound and have an entry at or beyond $r$, and every mixed one to have an entry
above a gap. Thus $d_O$ determines its full omission. Every sublist of $r$ is
unreserved. We can make all these finite checks by Lemma 1. No particular
enumeration of formulas changes the argument, since it only uses finiteness at
each bound and eventual inclusion of each fixed presentation.

Read explicit entries recursively and take all sublists at power arguments.
Write $c(a)$ for the resulting reading. Uniformity below means eventual
agreement at **all** permitted inputs in the ranges together.

### 5.2 Ordinary and lower outputs

The
[structural output test](reading_the_participant.md#33-what-the-truncation-can-distinguish)
is unchanged. After expanding the bounded sizes, ordinary outputs have no large
nonmark leaf. An unreserved large finite group, a reserved deletion and a family
leaf are distinguishable. The first two determine their inputs, and a family
leaf reveals its kind at $e$ and its input at the singletons. Equality between
outputs of the same nonordinary kind uses only $L$ tests at a common input. In
particular the new relation between two cuts plays no part in comparing the
shapes of brace expressions.

Every large name gives arbitrarily many fixed distinct entries eventually
present together. The earlier
[large name proof](every_other_collection.md#61-which-names-give-only-marks)
uses occurrence of every ordinary input in the output and recovery of the other
inputs. A power argument supplies singletons. Thus a large name either supplies
a fixed entry outside $m$, or gives $B\cap m$ for an infinite pattern $B$
supplied by ordinary variable rows and explicit marks. In this last case it is
reserved once $r$ includes the complementary omission.

For an ordinary template tested against a fixed name $a$, apply the
[ordinary induction](../unworkable/leaving_out_a_collection.md#52-the-three-lower-kinds-of-rows)
using $U$. Compare bounded braces and marks, and ask for a tuple matching an
ordinary row under its condition. Every cut of a matching tuple occurs in the
output, so all of them already fit below $m$. Other row kinds cannot match after
normalization. At a power argument test each child, or every cut earlier than an
input mark, against the shorter argument. These are $U$ questions. In particular
membership of earlier marks in $c(a)$ is uniformly given by a unary pattern
$B_a$. Include these finitely many patterns in the comparisons of §5.1.

For each of the three kinds of group or omission output **both** membership and
nonmembership in $c(a)$ are existential searches of §4.3. The same holds for
equality and inequality with a fixed reading. Here are the steps of the lower
induction.

- At an unreserved group $F$, inclusion in $c(a)$ asks for $F\subseteq B_a$. A
  large unreserved group cannot equal a fixed reading. A finite reading is too
  small, an infinite subset of $W$ is reserved, and a reading with an entry
  outside $m$ cannot equal a sublist of $m$.
- Inclusion of $d_O$ in $c(a)$ asks for $W\setminus B_a\subseteq O$. Reverse
  inclusion asks for $c(a)\subseteq m$ and $B_a\cap O=\varnothing$. These tests
  are uniform by §5.1. The sublist check on $c(a)$ was settled by the large name
  argument or inspection of explicit entries.
- At a brace compare children in both directions for equality with an explicit
  entry. A large fixed value cannot equal a bounded brace. For a power
  contribution test each child against the shorter argument, using inclusion at
  a bare leaf. At a row compare the required leaves and the braces at the
  recovered input.
- Losing a deletion can leave a finite omission group, which is unreserved
  inside $r$, or just the minimum of a mixed deletion. Losing a finite group can
  leave several cuts, such as two selected members, a first omission or a
  fixed-size tuple. A mark input can itself be read as the cut following its
  initial segment. All these cuts are uniquely given by $L$ on the respective
  cases. Apply the ordinary $U$ test or its negation by §4.3.

All descents at power arguments shorten the fixed argument. These steps are the
[lower induction](reading_the_participant.md#41-lower-rows) with the last step
replacing the former unrestricted substitution. In particular we have both
answers on every unreserved sublist $Z$, including ordinary tuples at small
sizes, and on every reserved $d_O$.

### 5.3 Why one direction is enough for families

A membership proof that simply allowed arbitrary negation of the searches in
§4.3 would have a gap. We separate three uses of a family leaf.

**Failed inclusion.** For a family leaf and $c(a)$ we can search for failure of
inclusion in either direction. If required, first check that every member of
$c(a)$ is a sublist of $m$. The
[sublist proof](../unworkable/leaving_out_a_collection.md#53-tests-on-every-sublist)
uses a tuple search on ordinary rows, now in $U$, and unchanged shape checks on
the other rows and powers.

A sublist witnessing the failure is either a finite unreserved $Z$ or a
reservation $d_O$. In the first case membership in $u_F$ means disjointness from
$F$. In the second it means $F\subseteq O$. Reverse these tests for $v_F$. They
are in $L$. Use whichever answer is needed about $c(a)$ from §5.2. Existentially
bind the proposed witness. This has the form of §4.3 in either direction.

As in the
[earlier family proof](reading_the_participant.md#42-family-leaves-and-fixed-witnesses),
search over all finite $Z$ and all $O$ with infinite complement. A failure at
the cutoff supplies such an input. Conversely for fixed $n$ only finitely many
$F\subseteq n$ occur. Decide the searches for each of them, fit fixed successful
witnesses at $r$ and take $m$ sufficiently late to keep the finite witnesses
unreserved. This gives uniformity simultaneously for both inclusion tests.

**Equality to a fixed reading.** Here we need both answers with $F$ varying.
Compute the pattern

$$
B=\{i:\{i\}\in a\}
$$

by the ordinary test on the singleton template, with membership here understood
by that uniform test. Equality to $v_F$ forces $F=B\cap m$, and equality to
$u_F$ forces $F=m\setminus B$, by their singleton answers. Consider the
corresponding full pattern, $B$ or $W\setminus B$. If this pattern is infinite,
for each $n$ take $m$ beyond one of its members at or above $n$. Then equality
fails throughout. If it is finite, we have just one possible $F$ once $n$
contains it. For that fixed input decide both inclusion failures above,
rejecting an empty parameter. The resulting equality test is either always false
or equality to a fixed finite group. Its negation is available too.

At a bounded brace compare children with the entries of the fixed reading as in
§5.2. This proves both equality and inequality for entire family templates,
since all children with no family leaf use §5.2.

**Nonmembership in a fixed name.** Require failure against every explicit entry,
row and power argument. Explicit entries use inequality. A family row uses the
recovered common input and its $L$ condition and brace comparison. Other row
kinds are disjoint. For a power argument a brace needs some child failing
membership in the shorter argument. A bare family leaf needs failed inclusion in
that argument. These are only conjunctions and disjunctions of existential
searches. We have proved the required form for nonmembership, without asserting
it for membership at a free family input.

### 5.4 Reading every name together

We can now apply the
[induction on two fixed names](../unworkable/leaving_out_a_collection.md#6-reading-the-names-together).
For membership against a row, search for **equality** with the proposed fixed
entry. For failed inclusion on a row, search for **nonmembership** of its output
in the opposing name. These are precisely the two searches just established.
Include the input condition of the row and bind the input. A positive search
gives a fixed input eventually present. Each output at such an input has a fixed
name by the previous expansions of deletions and family leaves.

Against a power argument contributing all sublists of $B\cap m$, look for a
missing finite $Z\subseteq B$ or a missing $d_O$ with $W\setminus B\subseteq O$.
These are existential searches by §5.2. For a power argument with a fixed entry
outside $m$, first test inclusion in each opposing power argument. If all fail,
the earlier proof takes a bounded list containing the outside entry, one witness
against each competing power and enough further entries to exceed every opposing
brace size and plain list length. This list is no sublist of $m$ and is too
small to equal a large fixed reading or family leaf. It witnesses failure. These
cases exhaust the power contributions.

Consequently membership and inclusion settle for all fixed names. Every failed
inclusion has a fixed named witness. Identify names with eventually equal
readings and use eventual membership. This gives Extensionality and correctness
of the power contributions for all named subsets. It also proves the promised
ordinary membership test and the description of subsets of $W$ by §5.2.
Conversely each unary $U$ question gives an ordinary row. Fixed-length tuples
use nested ordered pairs, with each coordinate retained.

### 5.5 Union, Choice and the other fixed sentences

For [Union](reading_the_participant.md#52-union), an ordinary brace loses
coordinates by existential projection in $U$. A variable row with unbounded
outputs contributes $W$. For a group, deletion or family row all input
conditions are still $L$. For a bare group or deletion, ask in $L$ if any
qualifying input supplies the proposed cut. Lemma 2 gives its $U$ test. A union
of $N_F$ contributions asks if some qualifying finite $F$ avoids the proposed
subset. For $H_F$ ask if some such $F$ meets it. These are $L$ formulas. Every
$L$ test on a candidate subset still gives a family by using marks, finite
nonmarks and the two omission cases, with $W$ supplied separately. At a mark use
Lemma 2.

For a child retaining a group, deletion or family leaf use its corresponding
earlier row. If only cuts remain, project the $L$ condition and the definitions
of the retained cuts to a tuple, and apply Lemma 2. This is why we kept the
original group conditions. A selected member of a finite group and its first
omission, for instance, can occur together in the resulting ordinary row.
Explicit entries and power arguments contribute their members as before.

For [Choice](every_other_collection.md#73-choice-and-the-other-fixed-sentences)
a family of nonempty sets can have no power argument. Normalize the rows, keep
the first row giving each output and deal separately with explicit entries
missed by all rows. On ordinary rows the first matching tuple in dictionary
order can be specified in $U$. There are finitely many matching tuples because
every input occurs. On other rows overlap at a common recovered input uses $L$
alone by §5.2. The chosen outputs are therefore still specified by permitted
conditions.

For braces choose a written child. For a nonempty mark take $e$, for a bare
finite group or deletion its least member, for $N_F$ take $e$, and for $H_F$
take the singleton of the least member of $F$. Pairing each input set with this
chosen member retains all required leaves. Explicit entries use the fixed
membership searches or a member supplied directly by an entry or power. This
constructs a choice function.

Plain lists give Empty Set and Pairing. Power Set for plain inputs uses all
explicit sublists. $W$ contains $e$ and is closed under successor, giving
Infinity. The
[Foundation proof](../unworkable/leaving_out_a_collection.md#73-foundation) uses
the same ordinary lists, subsets of $W$, families of subsets, finite braces and
induction on names. It depends only on the output forms and the membership
result of §5.4.

### 5.6 Finite transfer

For any finite list of specified names we again obtain a translation of ordinary
finite lists into names, preserving and reflecting equality and membership, and
recovering each specified name at its reading.

In the
[reservation proof](../unworkable/leaving_out_a_collection.md#81-why-the-reservations-agree)
close the specified names under entries and arguments and include $W$. Fit all
specified family parameters at $n$ by the singleton test of §5.3. Fit all
specified infinite subsets of $W$ by their omission patterns at $r$. Reserve the
specified large readings, all $d_O$ in range and all $u_F,v_F$ in range for
their respective names. Comparisons with specified names are uniform by
§§5.2–5.3, including both inclusion directions at the family leaves. Among the
additional reservations only finitely many comparisons remain at fixed $n,r$.
Their literal readings depend only on $m$ once the parameters fit, so §5.4
applies at enlarged auxiliary bounds as before.

Translate unreserved lists by translating their children. Reserved values are
infinite and the others finite. Equality agreement on reservations gives
injectivity by induction. Only earlier marks occur as marks in the image. At
sublists of $m$ only the $d_O$ are reserved and every earlier mark retains its
membership answer. Thus the tests at $u_F,v_F$ are preserved.

In the
[row argument](../unworkable/leaving_out_a_collection.md#83-the-row-test-under-translation),
all ordinary input cuts must have preimages because they occur in the output.
Consequently all lie below $m$. On exactly those same cuts the $U$ condition is
evaluated in full on both sides. No truncation is applied to an internal
selection or a quantified witness. Other rows have their old conditions, and
their required leaves force the corresponding inputs into range. This gives the
same induction through membership and inclusion, completing the proof of
Theorem 3. $\square$

## 6. The graph we were missing

Take the ordinary pair template $\langle i,j\rangle=\{\{i\},\{i,j\}\}$ and
require

$$
\sigma A_i=A_j .
$$

By Theorem 2 this supplies exactly

$$
G=\{\langle i,D(i)\rangle:i\in W\}
$$

as **one set** in Theorem 3. The case $i=e$ gives the empty match. Every other
case agrees with the bounded question about finite bijections in the
[earlier obstruction](matching_two_collections.md#62-what-would-separation-or-replacement-require).
All required finite graphs still have plain names. Thus both of those instances
of Separation and Replacement now have the requested output.

The same argument on triples gives the graph of addition by §3.3. For instance,
translating two intervals to a common start is expressible by asking for a
single cut length that added to each starting cut gives the corresponding ending
cut.

More generally all relations obtained from these questions by logical operations
and quantification over cuts have sets of their tuples. If a $U$ condition gives
a unique output cut for each input in a $U$ domain, its graph and range exist by
the tuple row and existential projection. This also works for tuples of inputs
and outputs.

The earlier failure arose when two cuts were supplied only as single yes answers
among the trials. Our construction can now compare the finite selections
representing both cuts. An entire input survives the move, including arbitrarily
many of its constituents.

## 7. A question about an entire family

We can now ask the following question of any particular finite group of cuts.

> Does it contain some positive cut together with its double?

List the members, make the moves and compare. There is a bounded set formula
too. Ask for $i,j$ in the group with $i\ne e$ and their ordered pair in $G$. The
pair can be tested by inspecting the members of a proposed entry of $G$.

Can we collect all the finite groups that answer yes?

**Theorem 4.** This family has no name in the interpretation of Theorem 3.

_Proof._ First fix **any** name $a$. On sufficiently large finite nonmarks $F$,
membership of the bare $F$ in $a$ has an $L$ formula. To see this, take the
brace and size bound of §5.2.

- At an explicit entry a finite value is too small, and an infinite one cannot
  equal $F$.
- An ordinary brace is too small and an ordinary variable gives a mark. A
  matching group row must supply the bare group at that same input, with its $L$
  condition. Other kinds cannot match.
- A power argument $g$ tests $F\subseteq B_g$, an $L$ condition.

These cases suffice on the actual finite inputs, each of which is eventually
unreserved. In particular, the ordinary parts on several selected cuts that
appeared in §5.2 are absent when the proposed output is the bare large group
itself.

Suppose $a$ collects exactly the requested groups. Fix a padding group $K$ of
more than the stated bound of positive cuts of the form $s(D(t))$. They cannot
include a cut together with its double, since none of them is a double. Take
$i<j$ above all of $K$ and all their doubles. Then

$$
K\cup\{i,j\}\in a\quad\Longleftrightarrow\quad j=D(i).
$$

This input is a nonmark because it omits $e$. It is specified in $L$ by a fixed
finite pattern and two variable cuts. The membership formula would therefore
test doubling in $L$ for all sufficiently late pairs.

The
[two-block argument](matching_two_collections.md#61-is-there-a-single-set-of-all-the-matches)
rules this out. Choose a whole block of equal address width beyond the padding,
larger than the finite product table for that $L$ formula. With the second cut
absent in the block, two distinct first cuts $i,i'$ give the same product. Put
$j=D(i)$ in the next block. All block products now agree for the pairs $(i,j)$
and $(i',j)$, yet just one pair is a double. This is the required contradiction.
$\square$

The family $\operatorname{Fin}(W)$ of all finite groups exists by its $L$ test.
Separation on it with parameter $G$ would give the missing family. Replacement
would give it too, by retaining successful groups and sending every failure to
the fixed successful group consisting of the first positive cut and its double.

### 7.1 Which restriction matters now?

The basic comparison in §2 processes all the supplied participations together.
The question in §7 instead opens a group of cuts and uses the internal selection
of a member as another whole participant. We can do this on any supplied finite
group. The limitation is the range of questions we collect on **variable
groups** in §5.1.

Allowing that substitution everywhere would change the proof. For example,
taking the union of families that avoid some qualifying finite group would now
require quantifying over groups whose members were themselves subject to the
inner comparisons. Neither Lemma 2 nor the existential search in §4.3 justifies
this step in general.

The two levels of questions are a feature of this interpretation. We have
derived no such separation of levels from Selection or from the axioms of
Collections. A general proof for questions crossing the levels remains open.
