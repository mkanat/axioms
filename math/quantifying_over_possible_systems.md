# Quantifying over Possible Systems

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A table has a row for each numeral. Each row can mark finite beginnings of a
sequence of Similarity answers. Can **one** possible system of answers have a
marked beginning on **every** row?

A proof that can combine observations by negation and arbitrary countable
alternatives still cannot express this property of the table. One quantifier
over possible systems suffices. In fact, every property at this first level
reduces to that one question about rows, with each finite part of the new input
depending on only a finite observation of the old one.

We prove an exact converse. A property can be expressed by the countable
operations alone if and only if both the property and its denial can be
expressed at the first level. Further alternations of quantifiers give a strict
increase at every finite level. All these distinctions occur on three
individuals. They persist under any prescription of individual answers leaving
at least two different completions.

_Proof and construction._ This paper uses infinite reasoning throughout, except
for the finite instructions in §2.2. The instructions check one row of a
supplied input, terminating on success. Choosing a table, ranging over possible
witnesses and requiring success on every row all belong to the proof. The
distinction is the one in
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).

## 1. One system for all the rows

### 1.1 The question

Keep three distinct individuals $A,B,X$. A **system** answers every permissible
Similarity question about them and their finite Collections, subject to the laws
of [Space From Reason Alone](../space/space_from_reason_alone.md). We use the
[same reader](possible_answers.md) on each system. At any requested numeral it
asks finitely many permissible questions and reports yes or no. Write $r(s)$ for
the sequence of replies on system $s$.

Every binary sequence occurs as $r(s)$ for some lawful $s$. That existence
theorem is important even for a question about finite beginnings. It tells us
which choices of beginnings can belong to a single system.

Use one system $s$ as a table. Give a different address to each pair consisting
of a row number and a finite string of replies. A yes at that address marks the
string on that row. Allow the empty string and allow rows with no marks. A mark
here is just an answer at an address.

A proposed witness $t$ passes row $i$ if some finite beginning of $r(t)$ is
marked on that row of $s$. The question about $s$ is

$$
             \exists t\ \forall i\ \exists k\quad
             \text{row }i\text{ marks the first }k\text{ replies of }r(t).
$$

The same $t$ occurs throughout. The length $k$ can vary with the row.

[The question on systems](lean/ReasonProblem/Quantifiers/Marked.lean), `Works`
and `concrete`

### 1.2 What goes wrong with finite tests?

Consider this table.

| Row   | Mark these beginnings                           |
| ----- | ----------------------------------------------- |
| $0$   | Those containing a yes                          |
| $i+1$ | Those reaching position $i$ and giving no there |

Positions start at zero. For any finite selection of rows, put the only yes
beyond all positions mentioned by the selected rows of the second kind. Some
lawful system gives just those replies. Yet passing every row of the second kind
would leave no yes for row zero.

In [When Is Search Bounded?](when_is_search_bounded.md) we studied prescriptions
of particular answers. Here the first row leaves open **where** the required yes
occurs. We can witness its success by finitely many answers. Failure on that row
requires reasoning over all positions. The example explains why a single finite
trial is inadequate. Proving that even all the countable operations below are
inadequate for the general question takes more work.

[Every finite beginning of the list of demands can pass](lean/ReasonProblem/Quantifiers/Example.lean),
`finite_only`

## 2. What does it take to pass a check?

### 2.1 Evidence

A property has **finite evidence** if, whenever it holds, some finite list of
questions with their actual answers ensures it holds on every allowed input
agreeing on that list. Ask about several systems by taking finitely many
questions on each. On a sequence, use a sufficiently long initial part in place
of the list. Call such properties **open**.

We make no requirement that we can find the list or decide which lists suffice.
This definition already permits a proof to consider all allowed inputs. For an
example, a witness passing a particular row has finite evidence. Take its
successful beginning and the one table entry that marks it.

For the following instructions, the proof specifies one three-individual input
containing both table and proposed sequence. Use the
[interleaving of two sequences](what_one_system_can_describe.md) with the table
at odd addresses and the sequence at even addresses. The existence theorem
supplies a lawful input giving just those replies. Preparing it from two
unspecified systems is a separate request.

### 2.2 Finite instructions for a supplied input

Start with the requested row, position zero and an empty record.

1. Read the table entry for this row, position and record. If it says yes,
   report success and stop.
2. Read the sequence at the current position. Attach that answer to the record,
   take the next position and repeat step 1.

The address pairs the row with the pair of position and record. The record keeps
the most recent answer at the front. All three are Collection numerals. The
[address operations](lean/ReasonProblem/Higher/Loop.lean) and the
[control rule](lean/ReasonProblem/Quantifiers/Row.lean) use finite instructions.
The reader replaces each access by permissible Similarity questions. On an input
promised to pass the row these instructions always finish. A run with no success
supplies no completed construction.

### 2.3 Returning to the proof

Let $M(t,i,z)$ mean that the instructions succeed with table sequence $t$, row
$i$ and data sequence $z$. We now use infinite reasoning for the rest of the
paper. The [execution theorem](lean/ReasonProblem/Quantifiers/Run.lean),
`execution`, proves that the comparison program returns precisely on success and
then returns yes. The condition $M$ is open even when both sequences vary.

For **any** list $O_0,O_1,\ldots$ of open properties of a sequence we can fix
one table $t$ such that

$$
                      M(t,i,z)\quad\Longleftrightarrow\quad O_i(z).
$$

Mark a beginning if every sequence with that beginning satisfies $O_i$. A mark
is sufficient by definition. Whenever $O_i$ holds some beginning is sufficient
by openness. The same table works for every input and every row. The proof uses
the meaning of $O_i$ on all extensions to specify the marks.

[Addresses, finite dependence and the common table](lean/ReasonProblem/Quantifiers/Evidence.lean),
`meets_iff`, `joint_meet` and `listable`

## 3. Which operations are we counting?

The question is what a property **can be expressed by**. We do not count the
steps taken to evaluate a formula.

**Level zero** is the least class containing the properties with finite evidence
and closed under denial and countable alternatives. For any list of properties
already in the class we may say that at least one holds. Taking denials lets us
say that every one holds. We allow arbitrary lists in the proof, regardless of
whether one program writes down their members. These are the Borel properties
for the observations just specified.

Fix the domain $S$ of systems over which to quantify. At first take all systems
on the triple. For a property of an input $x$, possibly several systems
together, define the next level by

$$
 P\text{ is at level }n+1\quad\Longleftrightarrow\quad
 P(x)\ \text{can be expressed as}\ \exists s\in S\ \neg Q(x,s)
$$

for a property $Q$ at level $n$. This one definition allows a property at
several levels. At level one we can equivalently ask for a system satisfying a
level-zero condition since level zero is closed under denial. At level two the
successive system quantifiers are “some” and “every.” At level three they are
“some,” “every” and “some.”

No bound on the number of countable operations has been imposed at level zero.
In particular, each length and row quantifier in §1 is already available there.
We count quantification over **whole systems**, keeping the outermost sign
existential at positive levels.

[Countable operations](lean/ReasonProblem/Quantifiers/Base.lean), `Seen` and
`Generated` ·
[Levels on the given domain](lean/ReasonProblem/Quantifiers/Transfer.lean), `At`

## 4. Can we use sequences in the proof?

We need to keep two readings of a system separate.

| Reading of $s$ | What it supplies                                                   |
| -------------- | ------------------------------------------------------------------ |
| $c(s)$         | All permissible questions, with both directions of each comparison |
| $r(s)$         | The replies at the addresses of the fixed reader                   |

For $c$ choose a catalogue covering all questions on the finite stock. Allow
repeated entries and blanks. The two directions record ties. Every finite
beginning of $c(s)$ is settled by finitely many questions, and some beginning
settles any given finite list of questions. In particular $c$ distinguishes the
systems. We write $[p,q]$ for the interleaving of two sequences, and use it for
the catalogues of pairs.

The reader $r$ can lose distinctions. In a drawing put $A$ at zero, $B$ at one
and $X$ at either $-1/8$ or $-1/4$. Both systems satisfy the strict preference
of $A$ for $X$ over $B$. Every threshold used by this reader lies at or above
$1/4$, so it returns no at every address in both systems. The full catalogues
[differ](lean/ReasonProblem/Quantifiers/Difference.lean), `same_replies`.

What we require of $r$ is that every binary sequence occur and that every finite
beginning of $r(s)$ be settled by some finite beginning of $c(s)$. This follows
on the triple from
[the reader and its finite traces](lean/ReasonProblem/Possibility/Dependence.lean),
`evidence`, and [recovery](lean/ReasonProblem/Possibility/Decode.lean),
`recovered`.

### 4.1 Which sequences are catalogues of systems?

For each permissible question $q$ the
[Stability search](when_is_search_bounded.md) has a bound on any particular
system. It either finds the initial strict preference absent or finds a
successful trial within that bound. Its success within a given bound has finite
evidence.

**Lemma.** A sequence $p$ is $c(s)$ for some system $s$ exactly when

1. each finite beginning of $p$ agrees with some lawful system, and
2. for each $q$ there are a finite beginning of $p$ and a bound for $q$ that
   works on **all** systems agreeing with that beginning.

**Proof.** For a system $s$, take a sufficient bound and then the finite
evidence that it suffices. Include that evidence in a beginning of $c(s)$.

Conversely, choose the beginning and bound for each $q$. Require every beginning
of $p$ and every chosen bound to hold. Take any finite selection of these
requirements. The longest of the mentioned beginnings, including those used to
fix the bounds, fits some system by condition 1. This system meets the whole
selection. The
[consistency theorem](lean/ReasonProblem/Possibility/Consistency.lean),
`consistent_iff`, now gives a single system meeting all the requirements.
$\square$

For any fixed length, fitting that beginning is open as a property of $p$. For
any fixed $q$, the existence of such a beginning and bound is also open. Both
conditions together therefore belong to level zero, since there are only
countably many finite questions. This conclusion concerns expressibility.
Neither test calls for a procedure to find a system from $p$.

[The catalogue criterion](lean/ReasonProblem/Quantifiers/Range.lean), `admitted`
· [Its level](lean/ReasonProblem/Quantifiers/Recoding.lean), `range_test`

### 4.2 Prescribing some answers

More generally, fix any finite stock and prescribe answers to any family of
individual questions, even an infinite family. Let $S$ consist of the
completions. A violation of the prescription has finite evidence, namely the
offending answer. Restricting the catalogue condition to $S$ therefore keeps it
at level zero.

If $S$ has two different members, the theorem of
[When Two Completions Are Possible](when_two_completions_are_possible.md) gives
one fixed reader using three of the existing individuals. Every sequence occurs
among the members of $S$. The finite comparisons for any one reply settle that
reply on all systems agreeing there. Thus we have both required properties of
$r$ in this case too.

This step uses the Euclidean Representation Theorem through the earlier proof.
We prescribe individual answers, a restriction which matters. An arbitrary
condition allowing just two designated systems would not supply all sequences.

[Discharging the conditions on the full and restricted domains](lean/ReasonProblem/Quantifiers/Systems.lean),
`full`, `free` and `given`

### 4.3 The transfer theorem

Define the same levels on sequences, letting every quantified variable range
over all binary sequences. For any allowed inputs with catalogue $c$,

$$
 P\text{ is at level }n\quad\Longleftrightarrow\quad
 P(x)\ \text{is equivalent to}\ Q(c(x))
$$

for some property $Q$ at sequence level $n$. The domain of the quantified
systems may be any $S$ just established with at least two members.

**Proof.** At level zero a property with finite evidence extends to an open
property of sequences. Require some beginning such that all represented inputs
with that beginning have the property. In the other direction restrict an open
property to the represented inputs. Both operations on properties, denial and
countable alternatives, preserve the correspondence by induction.

Here are two useful closure facts for sequence levels.

- Substitute a sequence whose individual answers are specified by level-zero
  conditions. An open condition is a countable alternative of sufficient
  beginnings, each a finite list of required answers. Substitution therefore
  preserves level zero. At the next level leave the quantified sequence as it is
  and substitute for the other argument.
- Conjoining or disjoining a level-zero condition preserves each level. Carry
  the condition through the existential quantifier and reverse its sign and the
  connective on passing through denial. There is always at least one sequence to
  quantify over.

Now suppose the correspondence holds at level $n$. To translate a system
quantifier into a sequence quantifier, require that the new sequence be a
catalogue of a member of $S$. By §§4.1–4.2 this restriction has level zero, so
it does not raise the level of the inner condition.

In the other direction replace a sequence variable by $r(s)$ for a quantified
system $s$. Every sequence occurs. Each bit of $r(s)$ has finite evidence for
either answer on the represented inputs. Extend the condition for yes to
sequences as in the base case and use that condition for the bit, with arbitrary
behavior permitted outside the range. The substitution just proved applies. This
gives the converse at level $n+1$. $\square$

[Level zero](lean/ReasonProblem/Quantifiers/Base.lean), `extension` ·
[Substitution and combinations](lean/ReasonProblem/Quantifiers/Levels.lean),
`pull` and `combine` ·
[The transfer theorem](lean/ReasonProblem/Quantifiers/Transfer.lean), `across`

## 5. What can one witness establish?

**Theorem 1.** A property is at level one if and only if it says that some one
system passes every check on a countable list of checks, each with finite
evidence on the input and witness together.

**Proof.** Such a list is sufficient since “every” on the rows is available at
level zero. For necessity work first on sequences. Write $W(P)$ when there are
open conditions $O_i$ such that

$$
                P(x)\quad\Longleftrightarrow\quad
                \exists y\ \forall i\ O_i([x,y]).
$$

We prove simultaneously $W(P)$ and $W(\neg P)$ for each property at level zero.

1. For an open property, repeat that check and ignore the witness. For its
   denial, require for every length that the beginning at that length fails to
   guarantee the property. For a fixed length this depends only on that
   beginning.
2. Denial interchanges the two representations.
3. To witness an alternative, use one part of the witness to indicate the chosen
   index by the position of its first yes. Use the rest for that alternative's
   witness. In each check require the indicated index and the corresponding
   check for it. Seeing a first yes requires finite evidence, and different
   checks cannot find different first yeses.
4. For “every alternative fails” supply all the negative witnesses. Put position
   $k$ of witness $j$ at the address of $(j,k)$. Use one row for each pair of a
   witness and one of its checks. Selecting all the witnesses from their
   separate existences uses countable choice in the proof.

A level-one property asks for a sequence satisfying a level-zero condition. The
latter already has the form $W$. Interleave its witness with the outer sequence
and use this one sequence for both. Each check remains open since only finitely
many positions are needed. Use §4.3 and read that one sequence from a quantified
system. $\square$

[Witnesses for alternatives and conjunctions](lean/ReasonProblem/Quantifiers/Witness.lean)
·
[Both signs and pairing of witnesses](lean/ReasonProblem/Quantifiers/Both.lean)
· [One system for all checks](lean/ReasonProblem/Quantifiers/First.lean),
`first`

By §2.3 all the checks can use the same program, with a single table chosen
independently of the input and the witness. For each check give the program the
specified joint input containing that table, the catalogue of the input and the
replies of the witness. This is an assertion about the existence of completed
runs, one for each requested row.

[The equivalence using actual comparison runs](lean/ReasonProblem/Quantifiers/Verification.lean),
`verification`

## 6. What if either answer can be witnessed?

**Theorem 2.** A property of systems in $S$ is at level zero if and only if both
it and its denial are at level one.

Theorem 1 gives the forward direction. To prove the converse we first prove a
separation result for sequences.

### 6.1 Separating two claims

Let $P$ and $Q$ be disjoint properties expressible using one witness each as in
§5. We claim there is a level-zero property holding on every input with $P$ and
on no input with $Q$. Call such a property a separator.

Suppose there is no separator. We will obtain a single input with witnesses for
both claims.

If we cover the inputs with $P$ by countably many smaller classes, at least one
of the smaller classes still cannot be separated from $Q$. Otherwise choose one
separator per class and take the countable alternative of all those separators.
This would separate $P$ from $Q$. The same argument works with the roles
reversed since we can deny a separator.

Write each input together with its witness as one interleaved sequence. Start
with no restriction on either sequence. In round $i$ do the following in the
proof.

1. On the $P$ side, consider all strictly longer beginnings extending the
   current beginning which guarantee check $i$. For each beginning retain the
   inputs with some successful witness realizing it. These classes cover the
   remaining inputs with $P$, by openness of check $i$. There are only countably
   many finite beginnings. Choose one retaining the failure of separation from
   the current $Q$ side.
2. On the $Q$ side make the corresponding choice, preserving failure of
   separation from the newly restricted $P$ side.

The proof selects according to the **nonexistence of a separator**. This step
alone puts the argument outside finite construction.

On each side the nested beginnings determine a sequence since the lengths
increase strictly. Each sequence satisfies every check on its side, since the
beginning chosen at round $i$ guaranteed check $i$. The input parts of the two
sequences must agree at every position. Otherwise take a round late enough to
fix a position where they differ on both sides. That one bit separates the
remaining inputs, contrary to the choices. Thus we have an input with both $P$
and $Q$, contradicting disjointness. $\square$

[Preserving failure of separation](lean/ReasonProblem/Quantifiers/Separate.lean),
`refine_part` and `next` ·
[The two sequences and their common input](lean/ReasonProblem/Quantifiers/Consistent.lean),
`limit`, `agree` and `simultaneous`

### 6.2 Returning to lawful inputs

Extend the representations of a claim and its denial to sequence properties as
in §4.3. On actual catalogues they cannot both hold. Require the first property
to hold on an actual catalogue by adjoining the level-zero condition of §4.1 and
any prescribed answers. Now the two sequence properties are disjoint everywhere.
The separator just proved agrees with the original claim on every represented
input. Restrict it back to the systems. This proves Theorem 2.

No finite certificate of the **whole** claim follows from this theorem. Even
after a witness is specified, it must pass all the checks.

[Separation and the equivalence](lean/ReasonProblem/Quantifiers/Converse.lean),
`separation`, `exactly` and `two_sides` ·
[With the same program for either side](lean/ReasonProblem/Quantifiers/Verification.lean),
`ordinary`

## 7. Does each alternation add anything?

### 7.1 One interpretation per level

For a sequence $x$ and a table $t$ put

$$
\begin{aligned}
 U_0(t,x)&\ \Longleftrightarrow\ \exists y\ \forall i\ M(t,i,[x,y]),\\
 U_{n+1}(t,x)&\ \Longleftrightarrow\ \exists y\ \neg U_n(t,[x,y]).
\end{aligned}
$$

The subscript starts at zero, so $U_n$ describes level $n+1$.

At each positive level a property of sequences belongs to that level exactly
when some fixed table describes it by this interpretation, on every input. For
$U_0$ this is Theorem 1 and the common table for the open checks. At the next
level choose the table for the inner property and keep it fixed while
quantifying over the witness. Conversely $U_0$ itself is at level one even when
$t$ varies, since $M$ is jointly open. The recursive clause adds one level.
Rearranging interleaved sequences preserves each level by §4.3.

For actual systems take $t=r(a)$ and $x=c(s)$. At every quantifier replace $y$
by $r(b)$ for some $b$ in the same domain of systems. This covers exactly the
same possibilities. Write the resulting interpretation as $V_n(a,s)$. It belongs
to level $n+1$ as a property of the **pair** $(a,s)$. By §4.3 every property at
that level is $V_n(a,s)$ for some single $a$, fixed for all $s$.

[Universality on sequences](lean/ReasonProblem/Quantifiers/Universal.lean),
`joint` and `universal` ·
[Quantifying over systems throughout](lean/ReasonProblem/Quantifiers/Interpreter.lean),
`test`, `meaning`, `describes` and `jointly`

### 7.2 Applying the interpretation to its own parameter

**Theorem 3.** For any prescription of individual answers, the levels on its
completions increase strictly at every finite step if at least two different
completions remain. If at most one remains, every property of these inputs
already has finite evidence.

**Proof.** Each level is included in the next. At level zero use denial twice
and an unused system variable. Inductively use inclusion for the inner property
in the definition of the next level. Also, the denial of a property at any level
belongs to the next level by using an unused variable.

Take the property

$$
                         D_n(s)=V_n(s,s).
$$

It belongs to level $n+1$, by giving the same catalogue twice. If its denial
belonged to the same level, some fixed $a$ would satisfy

$$
             \neg V_n(s,s)\quad\Longleftrightarrow\quad V_n(a,s)
             \qquad\text{for every }s.
$$

Take $s=a$. This is impossible. In particular $D_n$ cannot belong to level $n$,
since then its denial would belong to level $n+1$.

For the other case, when there is at most one completion, any true property at
an input holds on every input with the same empty record. If there is no input
at all the evidence condition holds vacuously. $\square$

[The diagonal argument](lean/ReasonProblem/Quantifiers/Interpreter.lean),
`diagonal_at`, `diagonal_denial` and `diagonal_lower` ·
[Criterion and example](lean/ReasonProblem/Quantifiers/Systems.lean),
`characterization` and `example_all_levels`

### 7.3 Is there one fixed level for the whole interpretation?

No. Take any proposed interpretation $R(a,s)$ at level $n$. The property
$\neg R(s,s)$ at level $n+1$ escapes all its parameters by the same argument.

There is a further difference between lists with and without a common bound on
their levels. If all properties in a countable list belong to level $n$, so do
their disjunction and conjunction. For zero this holds by definition. At the
next level pack the chosen index and a witness together for the disjunction, or
pack all the witnesses together for the conjunction. In the inner, denied
condition use the opposite connective at the preceding level. Index tags are
level-zero tests. The conjunction again uses countable choice.

Without a common bound even a single countable alternative can escape every
finite level. Split $r(s)$ in two. Use the first half to indicate an index $i$
by its first yes, and call the second half $t$. Alternative $i$ says

$$
              \text{the indicated index is }i
              \quad\text{and}\quad \neg U_i(t,c(s)).
$$

This belongs to level $i+2$. If the disjunction of these alternatives were at
some finite level $n$, it would also be at level $n+1$. Some table $u$ would
describe it by $U_n(u,c(s))$. Choose $s$ whose reader gives index $n$ and table
$u$. The only possible alternative at that input denies exactly what
$U_n(u,c(s))$ says.

[No fixed level](lean/ReasonProblem/Quantifiers/Strict.lean), `misses` ·
[One common level](lean/ReasonProblem/Quantifiers/Countable.lean),
`common_level` · [No common bound](lean/ReasonProblem/Quantifiers/Beyond.lean),
`unbounded_union`

## 8. How hard is the question about rows?

Return to the question in §1. For a table sequence $p$ put

$$
                    F(p)\quad\Longleftrightarrow\quad
                    \exists y\ \forall i\ M(p,i,y).
$$

Then the question on a system $s$ is exactly $F(r(s))$.

### 8.1 A table for each input

**Theorem 4.** A property $P$ on the permitted inputs is at level one if and
only if we can assign to each input $x$ a system $f(x)$ on the fixed triple such
that

1. any finite observation of $f(x)$ is settled by a finite observation of $x$,
   and
2. $P(x)$ holds if and only if the answer to the question in §1 on $f(x)$ is
   yes.

**Proof.** First work with sequences. Write $P(x)$ as
$\exists y\ \forall i\ O_i([x,y])$ by Theorem 1. We will turn $x$ into a table.
On row $i$ mark a string $v$ of length $k$ exactly when

$$
 \forall u,w\quad
 \big(u\text{ agrees with }x\text{ through }k\text{ replies}
 \ \land\ w\text{ starts with }v\big)\ \Longrightarrow\ O_i([u,w]).
$$

The mark depends on just the first $k$ replies of $x$. If a beginning of $y$ is
marked, then $O_i([x,y])$ holds. Conversely, if that condition holds, openness
gives a sufficient beginning of $[x,y]$. Taking sufficiently many replies of
both $x$ and $y$ fixes it. The corresponding beginning of $y$ is therefore
marked.

For actual inputs take $x$ in this argument to be their full catalogue. Use the
particular [three-individual system](possible_answers.md) realizing the
resulting table. In this realization every finite list of permissible questions,
even questions outside the reader, is settled by a finite beginning of the
table. Thus the dependence required in 1 holds for the whole new input.

Conversely the question about rows has level one. A transformation satisfying 1
preserves this level under substitution by §4.3. $\square$

[Reduction for sequences](lean/ReasonProblem/Quantifiers/Rows.lean), `entry`,
`corresponds` and `reduces` ·
[Reduction for actual systems](lean/ReasonProblem/Quantifiers/Example.lean),
`transformation`

There are two different tables in this argument. The marks just specified
**are** the new input to the question of §1. The rule interpreting that input is
fixed. Condition 1 is continuity. It permits us to specify marks by reasoning
about every extension. It gives no algorithm to prepare the new input.

### 8.2 Why level zero cannot suffice

If the denial of $F$ were at level one, the denial of **every** level-one
sequence property would be at level one by the reduction. The diagonal in §7.2
at $n=0$ rules this out already for sequences. In particular $F$ is outside
level zero.

Might the extra observations available on systems make the denial easier?
Suppose $\neg F(r(s))$ were at level one on a domain from §4.2. For a proposed
table sequence $p$, ask for a system $s$ such that $r(s)=p$ and $\neg F(r(s))$.
This expresses exactly $\neg F(p)$ since every table occurs. Requiring a lawful
catalogue and equality at all positions costs only level-zero conditions. Asking
for $s$ and a witnessing sequence together still uses only one witness by
interleaving. This would put $\neg F$ at level one, a contradiction.

Consequently the question about rows is at level one, its denial is outside
level one, and the question itself is outside level zero. The argument works
whenever two distinct completions remain, using that domain's reader for both
the table and witness.

[Lower bound](lean/ReasonProblem/Quantifiers/Marked.lean), `read_at_first`,
`concrete` and `under_prescription`

## 9. What has been recovered?

The same three individuals and the same instructions suffice for each successful
check. Requiring **one possible system** to satisfy every row takes us beyond
countable combinations of observations. Asking whether some system works for
every choice of a second system takes us further still.

In the usual terminology of descriptive set theory the sequence argument in §6
proves analytic separation and the characterization of Borel properties as those
which are both analytic and coanalytic. The positive levels in §7 are the
existential side of the projective hierarchy. These classical results are
discussed in Anush Tserunyan's _Introduction to Descriptive Set Theory_,
[Theorem 12.6 and Corollary 12.7](https://sites.math.rutgers.edu/~ds2005/Anush%20DST%20lecture%20notes.pdf#page=45)
and
[§15](https://sites.math.rutgers.edu/~ds2005/Anush%20DST%20lecture%20notes.pdf#page=58).
We give the arguments directly and establish the transfer to the completions of
Similarity records, including the constraint imposed by Stability.

The levels classify **properties** in the surrounding proof. We have allowed
arbitrary families there, classical logic and choice, including successive
choices of longer beginnings in §6. We have neither assumed a new operation on
Collections nor derived those rules of the surrounding logic as actions of the
Observer. A finite writing, a finished run on a given input and a statement
about all possible answers remain different things.
