# Matching Two Collections

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 18, 2026_

## Abstract

Fix a subject and two alternatives $A,B$, with $B$ favored. Can we match the
alternatives below $A$ one-to-one with those from $A$ up to but excluding $B$?

In a family constructed from three individual Entities, we give a grouping rule
under which one final Similarity question on two whole groups settles the match.
A tie recovers a particular correspondence. Even when the group has gaps, we can
recover every selected member from the whole. The rule matters. We exhibit a
Collection of four respondents that is also a Collection of five, even using
successive respondents from the same family.

The matching operation gives a way to read binary addresses from participants.
We use it to collect all repeated doublings from any fixed starting point, in a
single interpretation that keeps all the earlier repeating patterns. The eight
fixed set sentences and finite transfer continue to hold. We prove a distinction
between collecting each doubling chain and collecting the graph of doubling on
all inputs.

## 1. Which two groups?

Use three existing individuals and the
[references of Reading the Participant](reading_the_participant.md#1-what-can-i-find-out-without-the-writing).
The following facts were derived there and in
[Every Other Collection](every_other_collection.md#12-two-opposite-answers) by
the structural identities, Agreement, Balance, Affinity and Transitivity.

- $X$ ties the alternatives $M,Q$. Write $J(T)=(X,T)$.
- Start two branches at $R$ and $S$, applying the same operation $J$ to each.
  Write $R_i,S_i$ for the two respondents at any common trial. The first trial
  is $e$, and $s(i)$ means one further application.
- $R_i$ favors $M$ over $Q$. $S_i$ favors $Q$ over $M$. Together they form $X$.
- $X$ ties $R_i$ and $S_i$, and strictly favors either respondent at a later
  trial over either at an earlier one.

Take the $R$ branch as our family of alternatives. The $S$ branch supplies
distinct respondents at the same comparisons with $X$. Throughout the paper,
$i<j$ means $X$ favors $R_j$ over $R_i$ for distinct trials. We also write
$0,1,2,\ldots$ for the trials starting at $e$. We use only this particular
family. Two successive trials could have other participants between them in the
larger universe.

Let $A=R_a$ and $B=R_b$, with $a<b$. The two groups are

$$
\begin{aligned}
L&=\{R_i:i<a\},\\
U&=\{R_i:a\le i<b\}.
\end{aligned}
$$

Thus $A$ belongs to the second group and $B$ to neither. The groups are finite.
To find their boundaries without inspecting any symbols, ask $X$ to compare $A$
with the successive $S$ respondents, and likewise for $B$. The unique ties
identify the cuts by the
[opposite-branch test](reading_the_participant.md#12-a-comparison-that-stays-legal-at-the-answer).
We can generate the corresponding $R$ respondents alongside these trials. There
is no free test of identity and no assumption that we know the number of trials
in advance.

We ask whether there is a one-to-one correspondence exhausting both groups. When
there is, call $B$ the **double** of $A$ in this family. We first assume $e<a$,
so both groups are nonempty. The empty cases will be immediate.

### 1.1 What arbitrary grouping loses

We cannot just group each interval any way we like and read its size from the
resulting participant.

In identities use square brackets for descriptions and $[T,T]=T$ for a repeated
reference. Write $0,1,2,\ldots$ temporarily for
$R_e,R_{s(e)},R_{s(s(e))},\ldots$. Thus $1=[X,0]$, $2=[X,1]$, and so on.
Exchange gives

$$
[[0,1],2]=[[0,1],[X,1]]=[[0,X],[1,1]]=1.
$$

Here a grouping of three distinct respondents gives exactly the middle
respondent.

Even two initial groups of different sizes can coincide. For the first four,
consider

$$
[[[0,2],3],1]=[[1,2],1],
$$

since $[[0,2],[X,2]]=[[0,X],[2,2]]$. For the first five,

$$
\begin{aligned}
[[0,1],[[2,3],4]]
 &= [[0,1],3]\\
 &= [[0,1],[X,2]]\\
 &= [1,[1,2]] .
\end{aligned}
$$

The first step uses the three-respondent identity beginning at $2$. The two
final expressions are identical. All the original pairings have distinct
members, as is checked by the strict structural comparisons below. The repeated
references occur only within proofs of identity.

By
[Uniqueness of Collections](../../space/space_from_reason_alone.md#31-uniqueness-of-collections)
and substitution no question about the resulting participant can recover which
of those two constructions was used.

### 1.2 The grouping rule

In an interval of either branch put the alternative least favored by $X$
together with the Collection of the remaining alternatives, continuing by the
same rule. A singleton gives just its member. For example, the first three on
the $R$ branch give

$$
(R_e,(R_{s(e)},R_{s(s(e))})).
$$

Denote the results on the trials from $i$ inclusive to $j$ exclusive by
$C_R(i,j)$ and $C_S(i,j)$. Every member of the interval is used exactly once.
The member singled out at each step is determined by a relationship to $X$. By
[Selection](../../space/space_from_reason_alone.md#25-selection), permuting the
list supplied to the procedure leaves the result unchanged.

We check all questions and pairings. In the
[structural test](the_greatest_member_under_selection.md#11-the-structural-test-we-use)
of the earlier paper the bounds are

$$
Q\prec S_i\prec S_{s(i)}\prec X
\prec R_{s(i)}\prec R_i\prec M.
$$

These are comparisons of padded descriptions, used only to verify distinctness.
Pairing preserves weak bounds and is strictly between strictly ordered inputs.
Consequently the first member in the rule differs from every possible grouping
of the later members. These same inequalities verify the intermediate pairings
of §1.1, using $[[0,2],3]=[1,2]$ before the last pairing with $1$.

Every grouping here of the respondents and $X$ lies strictly between $Q$ and $M$
in this test and has all three individuals in its support. So it can answer the
question about $M,Q$. Choose $Q$ itself and two other distinct individuals from
the other participants. Agreement shows that each pure branch grouping retains
its branch's strict answer. Thus the two opposite groupings can always be
paired.

## 2. A question about the whole

**Lemma 1.** Take two nonempty intervals with the same starting trial $i$. Ask
the respondent

$$
(C_R(i,j),C_S(i,k))
$$

about $M,Q$. If the intervals end together the respondent is $X$ and ties. If
they end differently it strictly favors the alternative favored by the
**shorter** interval.

_Proof._ First fix $i$. For $h>i$, the pair $[R_i,S_h]$ favors $M$. Indeed begin
with $[R_i,S_i]=X$, which ties. The identity

$$
[R_i,S_{s(h)}]=[[R_i,X],[R_i,S_h]]
$$

follows by expanding a repeated reference to $R_i$ and exchanging. The first
branch on the right is $R_{s(i)}$, which favors $M$. Agreement proves the claim
by induction. Interchanging the roles gives $Q$ for $[R_h,S_i]$ when $h>i$.

If the first interval is a singleton and the other is longer, distribute $R_i$
through the other grouping by

$$
[R_i,[V,W]]=[[R_i,V],[R_i,W]] .
$$

There is one tie and every other answer favors $M$, so the whole favors $M$. In
the reverse case it favors $Q$. Two singletons give $X$.

When both intervals have further entries, exchange gives

$$
[[R_i,V],[S_i,W]]=[X,[V,W]] .
$$

The alternative question about $M,Q$ has the same answer at this result as at
$[V,W]$ by Agreement, since $X$ ties. If $[V,W]=X$, repeated reference gives $X$
directly. The same convention applies to any other coinciding descriptions in
the calculation. Induction on the two remaining groupings proves the assertion.
$\square$

### 2.1 Moving a comparison to the same start

Suppose we have the **two whole participants**

$$
F=C_R(e,a),\qquad G=C_R(a,b)
$$

under the promise of §1.2. We need no separate record of the members, $A$ or
$B$.

Try successive nonempty initial groupings of the $S$ branch. Pair each with $F$
and ask the result about $M,Q$. Lemma 1 gives a unique tie, reached after finite
work. Keep the successful grouping $C_S(e,a)$ and the finite instruction that
produced its list.

For each respondent in that list apply $J$ once to the **whole** successful
grouping, taking the new result as the input to the next application. This moves
every constituent one step per application because

$$
[X,[V,W]]=[[X,V],[X,W]] .
$$

All the actual pairings with $X$ are legal since the grouping on the $S$ side
strictly favors $Q$. Write $T$ for the final grouping. Its first respondent is
$S_a$ since we advanced once per member of the initial interval. Its other
respondents follow in immediate succession. In particular $T$ and $G$ now start
at the same trial on opposite branches.

**Theorem 1.** For these two supplied participants the final question at $(G,T)$
about $M,Q$ decides whether the original groups match.

| Answer     | Conclusion                       |
| ---------- | -------------------------------- |
| Favors $M$ | The second group runs out first. |
| Tie        | There is a bijection.            |
| Favors $Q$ | The first group runs out first.  |

_Proof._ Apply Lemma 1. At a tie take each original $R_i$ in the first group and
apply the very same instruction of repeated $J$ used to shift the comparison.
Its image is in the second group. The first image is $R_a$. Each further image
immediately follows the previous one in the family, and the tie says that the
second group ends exactly when the images do. This gives the claimed
correspondence, including its inverse by pairing successive members of the two
intervals.

In the strict cases this matching leaves a nonempty remainder on one side. No
different matching could exhaust both sides. Otherwise composing it with the
partial matching in the appropriate direction would inject a finite list into
itself while missing an entry. Starting at a missed entry and following the
injection could neither revisit an entry nor finish. $\square$

The final question uses the two aligned Collections. There can be other
comparisons in preparing them. Given the two boundaries we can generate the
lists directly and skip the search for the first group's extent. If only one
group is empty there is no match. Two empty groups match by the empty
correspondence. We need no physical empty Collection.

### 2.2 An example without counting the members first

Let the two supplied groups be

$$
F=(R_0,R_1),\qquad G=(R_2,R_3).
$$

The first opposite trial $S_0$ runs out first. The next $(S_0,S_1)$ ties when
paired with $F$. Shifting the successful grouping gives $(S_2,S_3)$. For the
final respondent we have

$$
[[R_2,R_3],[S_2,S_3]]=[[R_2,S_2],[R_3,S_3]]=X.
$$

The correspondence takes $R_0$ to $R_2$ and $R_1$ to $R_3$. If we had instead
been given $G=(R_2,(R_3,R_4))$, the final answer would favor $Q$.

None of these subscripts are inputs to the questions. They let us check in
writing what the questions did.

### 2.3 Can we read a group with gaps?

There is a stronger conclusion about the participants themselves. Use §1.2 on
**any nonempty finite selection** from one branch, always pairing the least
favored member with the group of the remaining members. The distinctness check
used only strict ordering, so gaps cause no difficulty.

**Proposition.** Given the resulting participant and the references, we can
recover every selected member by Similarity, without its construction history or
a bound on the last trial.

_Proof._ Compare an $R$ grouping with an $S$ grouping by pairing the two and
asking the result about $M,Q$. Write the selected trials in increasing order.
The answer follows these rules.

1. At the first different trial in the two lists the side with the earlier trial
   wins.
2. If one list is a proper initial part of the other, the shorter side wins.
3. Identical lists tie.

Here a win means the strict answer of the indicated branch. For the first rule
suppose the $R$ list begins at $i$ and the $S$ list begins later. First compare
the entire $R$ group with a single $S_h$ for any $h>i$. A singleton on the $R$
side wins by the first calculation of Lemma 1. Otherwise write $h=s(g)$, so
$g\ge i$. For the remaining $R$ grouping $V$ we have

$$
[[R_i,V],S_h]=[[R_i,V],[S_g,X]]
             =[[R_i,S_g],[V,X]] .
$$

The left child on the right ties or favors $M$ and the right child favors $M$.
Thus the $R$ grouping wins against each $S_h$ in the proposed group. Distribute
it through that group as in Lemma 1. Agreement gives the same strict answer. The
opposite case is symmetric.

At equal first trials with further members on both sides, exchange cancels the
common trial exactly as in Lemma 1. When either list ends, the singleton
calculation there uses only that all remaining trials are later. This proves all
three rules.

Now suppose the supplied grouping is on the $R$ branch. Begin with no members
recovered. On the $S$ branch use the already recovered trials followed by one
proposed next trial. Try candidates in succession, beginning at the earliest
possible one.

- A tie finishes the whole recovery.
- While the $S$ side wins, advance the candidate.
- At the first $R$ win, record the **preceding** candidate and begin again after
  that recorded trial.

Indeed for a true next trial $i$, every earlier candidate wins for $S$. At $i$
there is a tie if it ends the list. Otherwise $S$ still wins there by the proper
initial part rule, and at $s(i)$ the $R$ side wins for the first time. Thus each
search finishes, and each restart has recovered one more member with at least
one still to come. Reverse the branches for an $S$ input. $\square$

For example, suppose the hidden selection is $R_0,R_2,R_5$. The single trial
$S_0$ wins, then $S_1$ loses. This recovers $R_0$. Keep $S_0$ and try a second
trial. It wins at $1$ and $2$ and loses at $3$, recovering $R_2$. Keeping
$S_0,S_2$, we obtain the final tie at $5$.

In particular we can match two such groups even with different gaps, by reading
them separately and pairing successive recovered members. A tie in a direct
comparison of the two lists would demand agreement of the trials themselves.
That is stronger than agreement in size. The alignment in Theorem 1 makes the
two demands coincide for the specified intervals.

## 3. A new way to read the trials

Write $W$ for the trials. As in
[Reading the Participant](reading_the_participant.md#2-one-language-for-all-repeating-patterns),
we can record a cut by the list of its predecessors, beginning with the empty
list $e$. Call such a record a mark. A mark is a way to write down an answer.
The participant used to obtain it need not contain any such list.

For each $a$ we can produce its double $D(a)$ by starting at $R_a$ and applying
$J$ once for each earlier trial. This makes the two groups match. Theorem 1
gives uniqueness for a positive cut. Set $D(e)=e$ by the empty match.

Moving the starting cut one trial forward advances the result once by changing
the start and once more by giving one additional earlier trial. Thus

$$
D(s(a))=s(s(D(a))).
$$

In particular each trial is uniquely either $D(a)$ or $s(D(a))$. This follows by
starting with $e,s(e)$ and taking successive pairs with no intervening trial.
When the result is later than $s(e)$ the source $a$ is strictly earlier, since a
nonempty initial group advances its start.

### 3.1 Addresses

Give $e$ the address $0$ and $s(e)$ the address $1$. For each positive cut
append a zero to its address to obtain the address of its double. Append a one
for the successor of its double. The preceding argument gives existence and
uniqueness by descending to earlier trials. Conversely each word beginning with
one gives a trial by the indicated operations. At any one length these words
occur in the order with zero before one, comparing at the first difference. Each
length follows the preceding one. Both facts follow inductively because each
successive parent supplies exactly two successive children.

We can read an address from a promised respondent. After recovering its cut by
the opposite trials, try successive parents and compare their doubles and the
successors of those doubles with the cut. All comparisons can again be made
against opposite respondents. Continue with the successful parent until reaching
a starting address.

These are binary numerals derived for this family. We have used neither a
numbering of individual Entities nor a temporal order in which the Observer
considers them.

### 3.2 Which groups shall we admit?

Take a finite table with a starting state, one transition for each bit from each
state, and a yes or no answer at each state. Read the address from the
beginning, returning the final state's answer. Call the resulting test a
**binary automatic pattern**.

Every eventually periodic test is such a pattern. Keep the current trial exactly
while it is before the repeating part. Thereafter keep just the place in the
repeating block. This is sufficient because advancing the parent by one period
advances each child by two periods. Handle the first digit separately.

A new example is the chain starting at a fixed positive $a$ and repeatedly
taking doubles. Recognize its address and thereafter allow only zeros. For the
first positive cut this gives

$$
1,\quad 10,\quad 100,\quad 1000,\quad\ldots
$$

in binary. Thus an answer about one participant can test the whole chain without
knowing how far the chain has already been followed.

Use two kinds of variables in the formulas that specify rows of our
interpretation.

- A cut variable ranges over $W$. Ask about equality and the comparison order.
- A pattern variable ranges over all finite tables just described. Ask for a
  pattern's answer at a cut.

Allow fixed parameters of both kinds, logical operations and quantification of
both kinds. Patterns agree if they give the same answers everywhere. Finite
groups are exactly the patterns with no yes beyond some cut. Every finite group
has a table by the eventually periodic case.

A supplied table operates on **one** address. No new two-input predicate has
been added to the formulas. In particular Theorem 1 gives a procedure whose
availability as a row condition we will have to examine.

## 4. Can we ask about all these tables?

A row can ask a question about every pattern, including ones using more states
than anything written in the row. We need to settle such questions and to
recover a table for each resulting test on one cut. We give the finite argument
because using an unrestricted range of infinite sequences here would change the
problem.

### 4.1 Products of blocks

Write one column of yes or no answers for each variable and fixed parameter. A
cut has a single yes. A fixed cut can also be supplied as a fixed singleton
pattern with a variable required to pick its member. A row of bits here gives
the answers of all columns at one trial.

After $e$, divide the trials into blocks $B_k$ according to the length of their
addresses. The addresses in $B_k$ are one followed by exactly $k$ more bits. In
particular $B_0$ contains just $s(e)$. All the supplied columns can be generated
together by taking tuples of their states. Write $q_*$ for the joint state after
the leading one, $q_0,q_1$ for the transitions from $q$, and $\lambda(q)$ for
the row of answers there.

Use a finite multiplication table with an associative product and an identity.
Assign a table value to each row. Write $h(w)$ for the product in order on a
finite word $w$ of rows. The empty word gives the identity. For example, a
finite scanning procedure can assign to a row the transformation it makes on all
possible states. Multiplication then performs one transformation and then the
next.

**Lemma 2.** The products $h(B_k)$ are effectively eventually periodic in $k$.

_Proof._ Form a vector indexed by joint states, with each entry the product on
all continuations of a given length from that state. We have

$$
V_0(q)=h(\lambda(q)),\qquad
V_{k+1}(q)=V_k(q_0)V_k(q_1).
$$

The two factors give the two halves in order. The vectors iterate a fixed
operation on a finite list of possibilities. Stop at a repetition. The entry at
$q_*$ gives the claimed sequence. $\square$

We can therefore divide the entire reading into a beginning $u$ containing $e$
and finitely many initial whole blocks, then groups of a fixed positive number
of whole blocks per group, each group having the same product $b$. The groups
can have different numbers of trials.

### 4.2 Erasing one column

**Lemma 3.** For each formula we can compute a table $h$ and a list of accepting
pairs. For **every** division as above the answer is yes precisely when
$(h(u),b)$ is an accepting pair.

_Proof._ For a cut column count yes answers up to two. Exactly one yes in the
whole reading requires one in $u$ and none in a repeating group. Include this
check whenever binding a cut. On valid cut columns all the designated trials
therefore occur in $u$. A finite scan records their order, coincidences and the
pattern answers there. This gives the atomic calculations. Keep the cut checks
in the table even if a logical operation ignores their answers. For logical
operations use tuples of tables and combine the answers.

Suppose we have the table $h$ and want to know whether there is some assignment
to one column making the formula true. For a cut first conjoin validity of the
column. On each finite word $w$ of visible rows take $H(w)$ to be the list
without duplicates of all $h$ values obtained by filling the erased bits in the
word. These lists multiply by taking all products in order, with duplicates
removed. The identity is the singleton of the old identity. This gives another
finite table. Its entries can all be written by the finite procedure of
retaining or skipping each old value.

For any division giving the new pair $A,B$, accept if there is an old accepting
pair $x,y$ with

$$
x\in AB^a,\qquad y\in B^b,\qquad a\ge 0,\quad b\ge 1 .
$$

This is a finite test by repetition of powers. An actual witness supplies such a
pair. Indeed with that column restored, the lifted whole-block products are
eventually periodic by Lemma 2. Absorb $a$ groups into the beginning until
beyond the transient part, then combine $b$ groups at a time to cover a multiple
of the period.

For the converse we must produce **one finite table** for the erased column.
Separate successful fillings of finite words would leave this step open.

### 4.3 Recovering a single table for the witness

Fill the enlarged beginning to give $x$ by finite search. For each following
batch of $b$ groups choose the first tuple of available whole-block products
whose product is $y$, using any fixed listing of the finite table values. Such a
tuple exists because $y\in B^b$. The batch width in blocks is fixed and the
lists $H(B_k)$ are eventually periodic by Lemma 2. Thus the prescribed product
$t_k$ for each block is eventually periodic. Include the finitely many blocks of
the chosen beginning in this prescription and record the bit at $e$ separately.

Compute the vectors of Lemma 2 for $H$, writing them as $S_d$. At a node in a
block with $d$ bits remaining, visible state $q$ and prescribed value
$t\in S_d(q)$, use the following rule.

- For $d>0$ take the first pair of values in $S_{d-1}(q_0),S_{d-1}(q_1)$ whose
  product is $t$. Give the two children these respective values.
- At a leaf take the first bit that gives the prescribed value at this row.

Starting at $q_*,t_k$ for block $B_k$, this rule gives a consistent filling by
induction down the tree. Induction back up gives exactly the prescribed
products.

How can a table reading one address know how many bits remain? Use a finite
state $p_d$ containing $S_d$ and the place of $d$ in the prescription for $t_d$,
keeping the finite beginning separately from the cycle. There is a fixed forward
transition from $p_d$ to $p_{d+1}$.

At the leading one try all possibilities for $p_k$. At each further digit try
all predecessor states whose forward transition gives the current state. Use the
predecessor vector in the child rule and follow the child indicated by the
digit. Keep the visible state and the prescribed value along this path. At the
end require the known state $p_0$. Exactly one depth sequence survives, since
from that end the forward transition determines every state. Addresses with a
shared beginning in one block therefore use identical decisions at their shared
nodes.

All trials can be performed together by keeping the finite list of possible
current states, updating it on each bit and removing duplicates. This is a
deterministic table reading the address from the beginning. The bit at $e$ is a
separate case. The resulting assignment gives the old accepting pair on the
enlarged division. For a cut, validity ensures that the witness has exactly one
yes. This proves the existential step and hence Lemma 3. $\square$

### 4.4 What can be collected by a test on one cut?

**Lemma 4.** A formula with one free cut and fixed parameters gives a binary
automatic pattern. We can also decide finiteness of a range given by a formula
on patterns and list all its distinct members when finite.

_Proof._ Use the table $h$ of Lemma 3. First compute products with the free cut
column everywhere no. This uses the multiplication table alone. We make no truth
claim for the invalid cut. Alongside $V_k$ keep the product $A_k$ preceding
$B_k$, starting with the product at $e$ and updating by $A_{k+1}=A_k V_k(q_*)$.
This joint state is eventually periodic.

Now put the single yes at an address in $B_k$. After the finite beginning of the
joint cycle we can take the prefix through $B_k$ and the product of one period
beginning at $B_{k+1}$ for the second part of the pair. That second product is
known from the phase at $k$. We must compute the changed first product.

Descend the address as in §4.3 with verified depth states, this time keeping the
joint state and its cycle phase. Keep two products $L,R$, initially identities.

- On going right, append the unmarked left child product $V_{d-1}(q_0)$ to $L$.
- On going left, prepend the unmarked right child product $V_{d-1}(q_1)$ to $R$.

These are exactly the skipped trials on either side in the correct order. At the
leaf with changed row $w$ the first product is

$$
A_k L h(w) R .
$$

Keep the starting data for $A_k$ and the second product throughout. Test the
resulting pair for acceptance. Handle $e$ and the finitely many early blocks by
direct decision using Lemma 3. Thus one address table suffices.

For finiteness of a range ask whether there exists a cut such that any two
qualifying patterns agreeing before that cut agree everywhere. A finite range
has a bound on all first differences. Conversely there are only finitely many
possible beginnings before a bound. Decide this formula by Lemma 3. In the
positive case search successive cuts for a bound, test every beginning for an
extension and enumerate finite tables until finding a witness for each
successful one. The same argument works for finite tuples and for cuts
represented by singleton patterns. $\square$

## 5. One interpretation

**Theorem 2.** There is a single interpretation with the following properties.

1. The subsets of $W$ are exactly the binary automatic patterns. The families of
   these subsets are exactly the tests of §3.2 on a pattern.
2. For any fixed name, membership of an ordinary brace template on cuts in that
   name has a formula of §3.2, uniformly in the cuts.
3. The eight
   [fixed set sentences](../unworkable/one_power_set_for_all_the_trials.md#3-the-eight-fixed-axioms)
   and
   [finite transfer](../unworkable/leaving_out_a_collection.md#8-can-we-still-transfer-finite-tests)
   hold together.

_Proof._ We change the tests and the finite representations in
[Reading the Participant](reading_the_participant.md#3-the-interpretation). We
check the hypotheses of its proofs with the enlarged range of patterns. An old
fixed periodic pattern still gives the very same answers. Formulas quantifying
over patterns are interpreted afresh on the new range.

### 5.1 Names and readings

Keep the
[five kinds of rows](reading_the_participant.md#31-what-a-name-can-request). A
name gives explicit entries, rows and power arguments, finitely many of each.
Entries and arguments are shorter names. A plain name has just explicit entries.
A power argument must be large, meaning other than plain.

For clarity write $D_O$ with a subscript for the earlier deletion
$W\setminus O$, distinct from the double $D(a)$. Let $N_F,H_F$ be the families
of subsets of $W$ avoiding or meeting $F$, respectively. Use any formula of §3.2
on row inputs. An ordinary row retains all its input cuts in its output
template. A finite group row retains its finite nonmark input $F$. An omission
row retains $D_O$ for a nonempty finite or mixed omission $O$. Mixed means both
answers occur infinitely often. A family row retains $N_F$ or $H_F$ for a
nonempty finite $F$.

Keep the same auxiliary leaves as in the cited table, using §3.2 for the
definitions of selectors. The first missing cut of a finite group, the least cut
of a deletion and uniqueness of a proposed selector are all expressible there.
Normalize finite ranges by Lemma 4. For a fixed input, $D_O$ has an ordinary row
with a fixed pattern, $N_F$ has the power argument $D_F$, and $H_F$ uses the
lower rows testing for a meeting with $F$. Raising thresholds by handling each
removed size on its increasing tuple therefore works as before.

Take the three successive finite bounds $n,r,m$ of the
[earlier reading](reading_the_participant.md#32-representing-all-the-continuations).
As before each bound is chosen sufficiently late after fixing the preceding
ones. At $r$ take the following finite list of omissions.

- Include every sublist of $r$, including the empty one.
- Include every mixed pattern given by a table with at most $r$ states. List the
  possible transition and answer tables on standard finite lists of states.
  Check mixedness and remove duplicates by Lemma 3.

Every permitted fixed omission eventually appears. Reserve

$$
d_O=\{i<m:i\notin O\}
$$

for $D_O$. The earlier bound based on lengths of repeating blocks no longer
applies. Instead include in a comparison list all the omissions, all fixed
patterns needed at the step in question and their complements. Decide equality,
inclusion and disjointness for every pair by Lemma 3. For each failure, search
for one trial witnessing it. There are finitely many such searches at fixed $r$.
Take $m$ beyond all the witnesses.

Also require every reservation to exceed the common size bound of the templates
and contain a cut at or beyond $r$. For each mixed omission require a retained
cut above a missing one. Search terminates since every retained pattern is
infinite. All these checks persist on increasing $m$. Every cofinite reservation
contains the final cut before $m$. Thus the reservations determine their full
patterns, none is an earlier mark and every sublist of $r$ is unreserved. An
unreserved sublist must omit some cut in the interval from $r$ to $m$ exclusive
of $m$. Otherwise its complement in $m$ would be a sublist of $r$.

Read ordinary rows below $m$, finite nonmark groups on unreserved sublists, and
deletions at their reservations. Use $e\ne F\subseteq n$ for the family rows.
Read $N_F,H_F$ as the lists $u_F,v_F$ of all sublists of $m$ avoiding or meeting
$F$. Evaluate row conditions on the **full** inputs. Explicit entries are read
recursively. At each power argument take every sublist of its reading. Write
$c(a)$ for the resulting finite reading of a name $a$.

### 5.2 Uniformity and witnesses

The
[output test](reading_the_participant.md#33-what-the-truncation-can-distinguish)
uses only the size bounds, recoverability of the reservations and tests on the
inputs. The first large nonmark leaves distinguish unreserved groups from
deletions. Family leaves lie outside the sublists of $m$ and are distinguished
by testing $e$ and the singletons. Ordinary outputs have none of these large
nonmark leaves. Equality at a common input reduces to comparisons of braces,
marks and selector values, all available in §3.2.

Here are the checks for the
[membership induction](reading_the_participant.md#4-membership-across-all-names).

1. Each infinite row supplies arbitrarily many distinct fixed outputs eventually
   present together, by recovery of inputs or occurrence of every ordinary input
   in the output. A power argument supplies singletons. A large name either has
   a fixed entry outside $m$ or gives $B\cap m$ for an infinite pattern $B$. In
   the latter case all contributions are marks, so only ordinary variable rows
   and explicit marks remain. Lemma 4 gives $B$, and its complement eventually
   occurs at $r$.
2. Membership of an ordinary template in $c(a)$ for inputs below $m$ uses
   ordinary row matching and explicit entries. All inputs of a matching tuple
   occur in the output, so a successful match already fits. For power arguments
   test the children, or all earlier cuts for a bare mark, against the shorter
   argument. This is the
   [ordinary induction](../unworkable/leaving_out_a_collection.md#52-the-three-lower-kinds-of-rows)
   with §3.2 formulas. In particular the cuts belonging to $c(a)$ are given
   uniformly below $m$ by a fixed pattern $B_a$ by Lemma 4.
3. Include these finitely many $B_a$ in §5.1's comparison list. Inclusion of an
   unreserved group asks for its inclusion in $B_a$. For reservations the tests
   are

$$
\begin{aligned}
d_O\subseteq c(a)
&\iff W\setminus B_a\subseteq O,\\
c(a)\subseteq d_O
&\iff c(a)\subseteq m\ \land\ B_a\cap O=\varnothing .
\end{aligned}
$$

These equivalences hold simultaneously throughout the chosen range, by the
finite witnesses in §5.1. Losing a deletion in a child template leaves only a
finite input inside $r$ and its associated cuts, or the least retained cut in
the mixed case. The former input is unreserved. Thus all leaf tests for the
lower rows are available. Bounded braces use matching of children and power
arguments use inclusion, as in the
[lower row proof](reading_the_participant.md#41-lower-rows).

At a family leaf, a finite sublist is tested directly for meeting $F$. A
reservation avoids $F$ just when $F\subseteq O$. In comparing a fixed reading
with a family leaf, first check that the proposed members are sublists where
required, by the
[earlier sublist test](../unworkable/leaving_out_a_collection.md#53-tests-on-every-sublist).
Then search for failures over finite patterns $Z$ and omissions $O$ with
infinite complement. A failure in a reading supplies such an input by the
uniform tests. Conversely at fixed $n$ there are only finitely many
$F\subseteq n$. Decide all the searches by Lemma 3 and take a fixed witness for
each success by enumeration. Increase $r$ to contain all finite witnesses and to
admit all required omission tables. Take $m$ as in §5.1. This recovers every
failure at once.

This proves the uniform hypotheses of the
[fixed witness argument](reading_the_participant.md#42-family-leaves-and-fixed-witnesses).
A failed inclusion on a row has a fixed successful input. For a power argument
reading $B\cap m$ the candidates are finite $Z\subseteq B$ or deletions with
$W\setminus B\subseteq O$. For a power argument with a fixed member outside $m$,
the same finite witness as in that argument works. Combine this member with
witnesses against competing powers and enough fixed members to exceed the
opposing brace sizes. The list cannot be a sublist of $m$ and is too small to be
a family leaf.

Hence fixed membership and inclusion settle, with a fixed named counterexample
to each failed inclusion. Use eventual membership and identify eventually equal
names. The ordinary test in step 2 now applies to all fixed tuples with the same
formula. A subset of $W$ is finite or given by the pattern in step 1. Conversely
every pattern gives an ordinary row. Membership of a subset in a fixed name is a
formula on its pattern, splitting into finite, cofinite and mixed cases as
above.

### 5.3 The fixed sentences and finite transfer

Conversely put any proposed test on a pattern on the four rows for marks, finite
nonmarks, cofinite and mixed subsets, handling $W$ separately. Substitute the
initial segment at a mark and the complement at an omission. These are formulas
of §3.2. This proves the claim about families, including existence of
$\operatorname{Fin}(W)$.

For [Union](reading_the_participant.md#52-union) the projection of a test on
inputs is still a formula. For a bare group or deletion ask if some qualifying
input supplies the proposed cut. Lemma 4 gives its pattern. A union of family
leaves asks if some qualifying finite group is avoided or met by the candidate.
This gives a family by the previous paragraph. At a brace retain the row kind
required by each child or project to the remaining cuts. All the substitutions,
including projection away from a mixed omission, are allowed. Explicit entries
and power arguments use their earlier union rules.

The fixed witnesses give Extensionality and the full internal Power Set, using
explicit sublists for plain names. Explicit lists give Empty Set and Pairing.
$W$ gives Infinity. The
[Foundation and Choice proofs](reading_the_participant.md#53-the-other-fixed-sentences)
use the unchanged output shapes and the uniform comparisons just verified. In
particular a family of nonempty sets can have no power argument. For Choice
retain the first qualifying row and the first matching ordinary tuple in case of
overlap. Other row inputs are recoverable. Choose a written child at a brace,
the least cut in a bare group or deletion, $e$ in $N_F$, and the singleton of
the least cut of $F$ in $H_F$. These choices give allowed pair templates.
Remaining explicit entries use finite searches by Lemma 3. No choice principle
is needed to supply these instructions.

Finally [finite transfer](reading_the_participant.md#54-finite-transfer) asks
for an injection from ordinary lists to names preserving and reflecting
membership and recovering finitely many specified names at their readings. Close
the list under entries and arguments, and include $W$. Fit the specified family
parameters at $n$ and the specified infinite subsets of $W$ at $r$ using their
omission tables. Reserve the specified large readings, $u_F,v_F$ for the family
leaves and $d_O$ for the deletions. Comparisons with specified names are uniform
by §5.2. At fixed $n,r$ the additional reservations are finite in number. Their
literal readings depend only on $m$ once their parameters fit. Thus the
[comparison at enlarged auxiliary bounds](../unworkable/leaving_out_a_collection.md#81-why-the-reservations-agree)
applies to them too.

Off the reservations translate children recursively. Reserved values are
infinite, other outputs finite. Only the $d_O$ are reserved among sublists of
$m$ and each preserves membership of every earlier cut. This preserves the tests
at $u_F,v_F$. A required deletion or family leaf forces its parameter into the
chosen range. Unreserved finite inputs are unchanged. The row conditions on
these same inputs still use the full formulas of §3.2. These are the hypotheses
of the
[translation induction](../unworkable/leaving_out_a_collection.md#83-the-row-test-under-translation),
giving the required transfer. $\square$

## 6. What can we now double?

For every fixed starting cut we have the whole chain of its repeated doubles, by
§3.2 and Theorem 2. We also have the family of its finite initial parts. Ask
whether a finite pattern is contained in the chain and includes every earlier
chain member whenever it includes a member. For a positive start even the graph
of the successive doublings **on that chain** exists. Use an ordinary row of
ordered pairs of chain members with the first earlier and no chain member
strictly between. For the empty cut use its single pair with itself.

In particular the
[previous failed instances](reading_the_participant.md#61-where-does-the-interpretation-still-fail)
of Separation and Replacement asking for the powers of two now have their
requested set. The finite graphs used in those formulas are present, and Theorem
1 identifies their answers.

### 6.1 Is there a single set of all the matches?

**Theorem 3.** In the interpretation of Theorem 2 there is no set of all pairs
$\langle i,D(i)\rangle$.

_Proof._ Suppose it had a name $a$. The ordinary template

$$
\langle i,j\rangle=\{\{i\},\{i,j\}\}
$$

would have a membership formula in $a$ by Theorem 2. Apply Lemma 3 with both
cuts as single-yes columns and all fixed parameters supplied. Take a block $B_k$
with more trials than there are products in the finite table. Such blocks exist
since each new block has two children for every member of the last one.

Place the first yes somewhere in that block, with the second column absent
throughout the block. Two different locations $i,i'$ must give the same product.
Now place the second yes at $j=D(i)$, which lies in the **next** block because
its address appends a zero.

Moving the first yes from $i$ to $i'$ changes no whole-block product. Use a
division with both marked blocks in its prefix. The two readings therefore have
the same answer. Yet $j=D(i)$ and $j\ne D(i')$ by uniqueness of the parent. This
contradicts the proposed membership formula. $\square$

### 6.2 What would Separation or Replacement require?

An ordinary row gives all ordered pairs of marks. On such a pair require either
$i=j=e$ or $i<j$ with a bijection from the members of $i$ to those of $j$
outside $i$. This is a bounded set formula. Take the two coordinates in $W$ and
check the braces by their members. Ask for a graph in $\mathcal P^3(W)$, since
each ordered pair belongs to $\mathcal P^2(W)$. Require only pairs from the two
indicated intervals and exactly one mate in each direction. Every quantifier
here can be bounded by the indicated sets or by entries already under
consideration. Every required finite matching has an explicit name.

Separation would therefore give the missing graph. Replacement applied to $W$
with the unique output $\langle i,D(i)\rangle$ would give the same graph. Both
instances fail in this interpretation.

The missing information can be described precisely. Theorem 1 can carry the
entire successful grouping forward to the second interval. A formula of §3.2 can
pass only one of finitely many products from the first marked block to the next.
As the block grows, that product loses which trial the first question picked.
The restriction comes from the interpretation. Nothing in Selection requires the
Observer to discard the grouping. Whether a representation retaining it across
arbitrary row tests can support the other proofs remains open.
