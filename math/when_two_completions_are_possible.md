# When Two Completions Are Possible

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose we prescribe some Similarity answers on finitely many individuals. Can
we leave exactly two possibilities for how to answer all the other questions?

No. If even two distinct completions remain, there are as many as there are real
numbers. We can choose three of the existing individuals and a single finite
rule so that **every infinite sequence of yes-or-no answers** occurs under that
rule. This holds even if the prescribed answers are themselves infinite in
number.

The rule reads answer $n$, starting at zero, in $n+1$ comparisons. Any
deterministic comparison strategy for that same answer needs at least $n+1$ in
the worst case. If all questions must be chosen before any replies are received,
the exact number is $2^{n+1}-1$.

_Proof and construction._ Sections 1–2 reason over complete systems using the
Euclidean Representation Theorem. Section 3 gives the finite reader and checks
its legality. Section 4 uses a real supremum in the proof of which answers are
possible. Sections 5–6 separate the finite instructions from lower bounds over
all strategies. Section 7 returns to infinite reasoning about termination and
the limits of finite records.

## 1. What is prescribed?

Fix a finite stock of individuals. A prescription gives the answers to some
permitted questions on that stock. Each answer specifies a strict preference in
one direction or a tie. A **completion** answers every permitted question,
satisfies all the laws of
[Space From Reason Alone](../space/space_from_reason_alone.md) and gives the
prescribed answers. Two completions are different if they disagree on at least
one question.

The prescription may be one finite record, as in
[What Can a Finite Record Force?](finite_records.md), or a family of such
records, even an infinite family considered in a proof. It cannot be an
arbitrary condition such as “give exactly the answers of either this system or
that one.” We prescribe **individual answers**. This distinction will matter
when we combine two drawings.

For the simplest example, require only that $A$ strictly favor $X$ over $B$.
There are many ways to complete that record. We will show that the freedom used
in [What Can Three Individuals Say About Infinity?](possible_answers.md) arises
whenever any two distinct completions remain, however much else has been
prescribed.

**Theorem 1.** A prescription has no completions, exactly one, or exactly as
many as the real numbers. In the third case, three existing individuals, two
fixed finite expressions on them and the reader of §3 suffice to read any binary
pattern in the following sense.

For every pattern there is one completion on which the reader returns the
prescribed bit at **every** input numeral. The individuals, expressions and
instructions are the same for every pattern.

[General statement](lean/ReasonProblem/Freedom/Examples.lean), `arbitrary` ·
[The single-answer example](lean/ReasonProblem/Freedom/Examples.lean),
`example_many` and `example_sharp`

## 2. A whole interval of possibilities

### 2.1 Finding three individuals in the proof

Take two distinct completions. By the Euclidean Representation Theorem we can
draw each of them, measuring distance between the marks of $A$ and $X$ in a
drawing $s$ by $D_s(A,X)$. Consider ratios

$$
                  r_s=\frac{D_s(A,X)}{D_s(A,B)}
$$

for three distinct individuals $A,B,X$. The space paper proves that each ratio
is independent of the choice of drawing.

Some such ratio must differ between our two completions. To see this, suppose
all agree. Fix an origin $O$ and a unit distance $D(O,U)$. There is a permitted
question on which the systems differ, so Participation guarantees at least three
individuals to choose from. All normalized distances from $O$ agree by
hypothesis. For $i\ne O$ we have

$$
  \frac{D(i,j)}{D(O,U)}
  =\frac{D(i,j)}{D(i,O)}\frac{D(O,i)}{D(O,U)}.
$$

Thus all normalized distances agree. Ratios with coincident labels in the
numerator or with identical numerator and denominator agree automatically. After
translating and scaling, the squared distances determine every inner product by

$$
              2\langle x,y\rangle=\|x\|^2+\|y\|^2-\|x-y\|^2.
$$

The inner products determine every Collection comparison by the
[squared distance formula](finite_records.md#21-a-finite-list-of-inequalities).
This contradicts the disagreement.

Interchange the drawings or exchange $B$ and $X$ if necessary. We can arrange

$$
                      0<r_s<\min(1,r_t).
$$

[Independence of drawing](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean),
`Laws.shape` · [Lean proof](lean/ReasonProblem/Freedom/Ratio.lean), `fixed` and
`three`

### 2.2 Preserving every recorded answer

Give $AB$ length one in both drawings. Write $G_s,G_t$ for their matrices of
inner products. Given any

$$
                 r_s<r<\min(1,r_t),
$$

take

$$
     v=\frac{r^2-r_s^2}{r_t^2-r_s^2},
     \qquad G=(1-v)G_s+vG_t.
$$

Both coefficients are positive and sum to one. The new matrix is positive
semidefinite, so it too has a drawing. Every squared distance is the weighted
average of the corresponding squared distances. Different individuals therefore
remain distinct. The squared length of $AB$ is still one and that of $AX$ is
exactly $r^2$.

Every strict comparison shared by the two systems stays strict. Every shared tie
stays a tie. Applying this argument separately to each prescribed question
proves that the new drawing gives a completion, denoted by $s_r$. We use no
enumeration of the prescription.

There is a second consequence. For **any** permitted question $q$, subtract the
two squared distances being compared, placing the distance to the first
alternative second in the subtraction. On this family the result is

$$
                             a_q+b_qr^2.
$$

The sign gives the entire answer, including a tie at zero. The coefficients
depend on the question. The formula applies just as well when any of the three
participants is a deeply nested Collection, or uses individuals other than
$A,B,X$.

[Interpolation](lean/ReasonProblem/Freedom/Mix.lean), `lawful` and `same` ·
[The interval and the sign formula](lean/ReasonProblem/Freedom/Path.lean),
`exact_ratio`, `readings` and `path`

### 2.3 The upper bound on the number of completions

There are only countably many finite expressions on a finite stock, hence at
most countably many permitted questions. Record the two directions of weak
preference at separate positions in a binary sequence. Equal sequences give
equal answers to every question. Therefore there are at most as many systems as
binary sequences. Section 4 gives the reverse bound whenever two possibilities
remain.

This is a comparison of sizes in the proof. We have no operation for making an
infinite list of answers.

[Lean proof](lean/ReasonProblem/Freedom/Size.lean), `coded`, `sequence_size` and
`size`

## 3. One comparison per answer

### 3.1 Choosing the fixed expressions in the proof

Take two distinct dyadic fractions strictly inside the interval of §2.2, in
increasing order. A fraction is dyadic when its denominator can be a power of
two. Such fractions can be found inside any open interval.

For a fraction $u$ between zero and one there is a legal finite expression using
only $A,B$ in which the contributions are $1-u,u$, provided $u$ is dyadic. This
follows from the
[finite description theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean).
No other individual can occur since every occurrence contributes positively.
Take such expressions $L,R$ for our two fractions.

The choice of the three individuals and of $L,R$ used reasoning about possible
answers. It is made once in proving the existence of a reader. We have no
general instruction for extracting those choices from an arbitrary prescription.

### 3.2 The finite instructions

Use a Collection numeral with $B$ for zero and a wrapper with $A$ for each
successor. Start with the chosen $L,R$. At each position do the following.

1. Form their middle $M=(L,R)$. Ask whether $A$ strictly favors $M$ over $X$.
2. If there are no wrappers left, return this answer.
3. On yes keep $M,R$. On no, including a tie, keep $L,M$.
4. Trim the retained pair. That is, for retained endpoints $P,Q$, form $N=(P,Q)$
   and use $(P,N),(N,Q)$ as the next endpoints.
5. Continue on the remaining numeral after one wrapper.

These are all the instructions. The trimming uses only Collection. Coordinates,
ratios and real numbers never occur in the instructions. We are using the finite
expression of the numeral. Reading an opaque participant as a numeral is a
[separate task](../computation/reading_and_writing_collections.md).

[Finite instructions](lean/ReasonProblem/Freedom/Read.lean), `keep` and `walk`

### 3.3 Permission and meaning

Return to the proof. Regard the contribution of $B$ in an endpoint as its label.
Pairing takes the average. The two endpoints have different labels, so we can
group them. Their middle has a strictly intermediate label, which also justifies
the pairings used to trim either half.

The question meets Participation. The three participants have distinct
descriptions up to regrouping, and we can use $A,X,B$ as their distinct
representatives in the order subject, fixed alternative, middle. For a middle
with label $m>0$, its distance to $A$ is $m$ times that of $B$ to $A$. On $s_r$
the answer is therefore yes exactly when $m<r$.

This verifies the formation and question rules along **all** branches, including
runs outside the family of drawings of §2.2. Each input wrapper accounts for one
question, and there is one last question at zero.

[Legality and meaning](lean/ReasonProblem/Freedom/Threshold.lean), `threshold`
and `At.weak` · [Preservation](lean/ReasonProblem/Freedom/Windows.lean),
`Represents.keep` and `Represents.legal` ·
[Question count](lean/ReasonProblem/Freedom/Patterns.lean), `ready`

## 4. Why every pattern is possible

This step uses infinite reasoning. Take any sequence of yes-or-no answers.
Starting with the two labels in §3.1, at each step choose the half indicated by
the next answer and keep its middle half. This specifies a nested sequence of
closed intervals. Each new interval lies strictly inside the chosen open half of
the previous one.

Take the supremum of the left endpoints. Every right endpoint is an upper bound
for every left endpoint, so the supremum lies in every closed interval. Applying
the inclusion for the next interval shows that it lies strictly inside each
chosen half. In particular it lies in the open interval of §2.2.

Use this number for $r$. At each step in $s_r$, the rule of §3.2 takes precisely
the required branch. Induction on a finite numeral proves that the answer
returned is the requested one at that position. The same $s_r$ works for every
numeral.

Two different patterns require different completions. Together with §2.3 and the
ordinary equality of the cardinalities of the binary sequences and the real
line, this proves Theorem 1. $\square$

The [earlier construction on three individuals](possible_answers.md) used two
questions per wrapper. Its proof also arranged for every possible comparison on
a sequence of rational drawings to settle, without taking a real limit to obtain
the system. Here the Euclidean representation and a supremum in the proof
already give the system. That allows a simpler reader.

[Nested intervals](lean/ReasonProblem/Freedom/Nested.lean), `realize` ·
[The same reader for all patterns](lean/ReasonProblem/Freedom/Patterns.lean),
`all_digits` and `dichotomy`

## 5. Can a better question skip a step?

Fix the individuals and initial expressions from §3. The task at position $n$ is
to give the answer the reader would return on the supplied completion. Even if
we ask for only that one answer, we can give exact bounds.

| Requested position | Adaptive questions | Questions in one batch |
| ------------------ | ------------------ | ---------------------- |
| First              | 1                  | 1                      |
| Second             | 2                  | 3                      |
| Third              | 3                  | 7                      |
| Fourth             | 4                  | 15                     |
| $n$ from zero      | $n+1$              | $2^{n+1}-1$            |

These are worst-case counts of permitted Similarity questions. We allow all
three possible replies. As in [query complexity](../complexity/query/README.md),
we count questions separately from the work of forming the expressions,
processing answers and running a program.

**Theorem 2.** The adaptive column is optimal over all deterministic comparison
strategies.

_Proof._ Section 3 gives the upper bound by finite instructions. For the lower
bound we reason over all strategies, allowing even arbitrary specifications of
the next question.

Consider a current interval and the ratios strictly inside it. Every remaining
pattern is still possible there by §4. A strategy that immediately returns an
answer must be wrong for some such ratio.

Suppose its first question is $q$. On our interval $r>0$, so $a_q+b_qr^2$ is
constant or strictly monotone. At least one open half of the interval has the
same answer to $q$ throughout. Even a tie precisely at the middle leaves both
open halves constant. Restrict the inputs to the trimmed interval inside one
constant half.

The strategy has already used a question, and it has to follow the same branch
for every remaining input. The reader of §3 takes the side containing that
trimmed interval. Hence, for position $n+1$, the strategy must now solve the
task at position $n$ on the smaller interval. Induction gives the bound.
$\square$

The lower bound permits the strategy to use every original individual and every
permitted Collection question. Its conclusion concerns this particular task of
reading a position. A different way to associate a sequence with a system may
give a different task.

[One constant half](lean/ReasonProblem/Freedom/Half.lean), `constant_side` ·
[Lower bound](lean/ReasonProblem/Freedom/Lower.lean), `lower` ·
[Matching execution](lean/ReasonProblem/Freedom/Upper.lean), `counts_exactly`

## 6. Choosing all questions in advance

### 6.1 The finite instructions

Ask the first question and include the questions for **both** possible
continuations of the reader. Stop expanding at the requested position. Order the
list by putting the first question first, then the no list, then the yes list.
Once all answers are available, use the same order to read the two lists and
select the answer belonging to the side actually taken. The list may include
questions the adaptive reader never reaches.

This uses one question at zero and twice the previous number plus one at each
successor. The resulting number is $2^{n+1}-1$.

[Finite list and selection](lean/ReasonProblem/Freedom/Read.lean), `batch`,
`select` and `reconstruct` ·
[Legality and size](lean/ReasonProblem/Freedom/Together.lean), `batch_upper`

### 6.2 Why the middle costs a question of its own

**Theorem 3.** Every batch whose replies determine the requested answer has at
least $2^{n+1}-1$ questions. This allows arbitrary use of the replies.

_Proof._ Return to the whole interval of possible ratios. The picture labels
positions as fractions of the current interval.

![Trimming retains the middle half on each side. The two marked inputs between the retained intervals have opposite first replies and opposite second replies.](figures/retained_intervals.svg)

Take $x$ between the left retained interval and the middle, and $y$ between the
middle and the right retained interval. At $x$ the first choice is left. The
ratio is then above the whole retained interval, so every subsequent choice is
right. At $y$ it is the other way around. **These inputs require different
answers at every position.**

A sufficient batch must contain a question distinguishing $x$ and $y$. Its sign
expression from §2.2 can change only once. The change, possibly a tie at $x$ or
$y$, must occur between them, inclusive. This question is therefore constant on
both retained intervals.

Every other question can be nonconstant on at most one of the two retained
intervals. On either one, discard the questions constant there. The remaining
replies still suffice for that smaller task. Thus, for position $n+1$, the batch
needs one question to distinguish $x$ and $y$, a batch for position $n$ on the
left, and a disjoint batch for position $n$ on the right. The same pair of
inputs already forces one question at position zero. Induction gives the claimed
bound. $\square$

[The two inputs](lean/ReasonProblem/Freedom/Across.lean), `unlike` and `outer` ·
[The counting argument](lean/ReasonProblem/Freedom/Batch.lean), `central`,
`shares` and `batch_lower` ·
[Both optima for one reader](lean/ReasonProblem/Freedom/Together.lean),
`together`

## 7. What can the record settle?

### 7.1 Termination on every completion

**Theorem 4.** Every comparison strategy that finishes on every completion has a
uniform finite bound on its question count, depending on the strategy, if and
only if there is at most one completion.

_Proof._ With at most one completion there is at most one run to bound. In the
other direction, take the first middle $M$ of §3 with label $m$.

Use the [finite Stability search](when_is_search_bounded.md). Check whether $A$
strictly favors $X$ over $M$. If so, start with $A$ and repeatedly pair the
current expression with $M$ until $A$ strictly favors $X$ over the result.
Stability guarantees termination. Here the contribution of $B$ at each positive
trial is strictly between zero and $m$, so all the pairings and questions are
permitted.

Now reason over the completions of §2.2. At trial $k\geq 1$ the contribution is
$(1-2^{-k})m$. For any proposed bound $N$, choose $r$ in the interval of §2.2 so
close to $m$ from below that

$$
                         (1-2^{-N})m<r<m.
$$

The premise holds and every trial through $N$ fails. This disproves a uniform
bound. $\square$

This last assertion is about one search. The lower bounds of §§5–6 are instead
statements about every strategy for a specified task.

[Lean proof](lean/ReasonProblem/Freedom/Bounded.lean), `trial_eq`,
`legal_trials`, `late` and `bounded`

### 7.2 A finite record and any further finite observations

Return to a **finite** record with two distinct completions. For the reader we
obtained from it, every pattern is possible. Suppose we make any number of
additional observations, stopping after finitely many, and they are consistent
with the record.

By [What Can a Finite Record Force?](finite_records.md), some completion of the
extended record gives computable answers to every permitted question. The
original reader can be simulated on it by keeping the rational contributions of
the current endpoints and averaging them for each pairing. The resulting
sequence of reader replies is computable.

Thus every pattern is possible at the outset, but **no finite extension can
force an uncomputable pattern** for this reader. The finiteness of the extension
matters. In a proof we can prescribe all the actual answers of any selected
system. That prescription has precisely one completion.

[The same reader before and after the extension](lean/ReasonProblem/Freedom/Forced.lean),
`Simulation.computed_digits`, `cannot_force` and `possible` ·
[Fixing every reply](lean/ReasonProblem/Freedom/Examples.lean), `examples_fixed`
·
[Project and dependency checks](lean/README.md#when-two-completions-are-possible)
