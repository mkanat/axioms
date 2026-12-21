# Computation on a Line — Mathematical formalization

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

This is the mathematical companion to
[Computation on a Line](computation_on_a_line.md). We use the
[space formalization](../space/formalized.md) at its current finite stage,
including the distinction between construction and proof in §5. All references
to theorems in the [Lean development](lean/README.md) are in the namespace
`ReasonComputation` unless otherwise specified.

## Part I. Model

### 1. The Observer's resources

A **board** is a finite stage of individual Entities with a complete system of
answers as in the space paper. It comes with a certificate that an injective
drawing on the real line represents those answers. Only boards obtained by
finite histories from the specified initial pair are needed. An extension
preserves every old answer, including answers about Collections.

An extension is distinct from a
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
The latter keeps the individuals and can revise answers involving the chosen
individual. The histories quantified over here consist of extensions. Allowing
Change as an additional operation leaves every one of these histories available.
A procedure that changes a stored point would need a new proof that the required
marks still exist.

Names in a problem refer to existing individuals. Use ordinary Similarity
questions and the following pair of ties on distinct individuals.

$$
 M(X,Y,Z) \quad\Longleftrightarrow\quad
 X\sim_Y Z\quad\text{and}\quad Y\sim_X (X,Z).
$$

By §§33–35 of the space formalization, these decisions are equivalent to
$2y=x+z$ in the drawing. Lowercase letters denote positions in a proof. The
second test is the only form of Collection comparison required.

For distinct X and Z, search the current individuals other than X and Z for a Y
satisfying both ties. If none succeeds, introduce a fresh Y and impose the two
ties. To extend X through Y, search for Z instead. Both searches terminate after
at most $2N$ Similarity questions on the old stock of $N$ individuals.
Existence, uniqueness, and the preservation of old decisions follow from the
same sections.
[FiniteSearch](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/FiniteSearch.lean)
verifies the finite branching procedures. The list used there presents the
finite stock to a proof procedure. Selection gives the individuals no inherent
order. For a specified pair, success is a finite disjunction of tests on the
current stock. Two successful candidates must be identical by the midpoint
equations and Point Difference. The failure case is the conjunction of all
negative answers. Every presentation therefore gives the same result. The
`DecidableEq` used by `FiniteSearch.scan` excludes the operand slots when it
builds the tree. In `Tree.run` every question already carries proofs of three
distinct participants. Only the two Similarity answers are supplied at
execution.

### 2. Construction and proof

We use the space paper's notion of a finite construction. A construction
specifies decisions about individuals already present and can depend on the
answers previously obtained. A compound construction abbreviates its finite
expansion into those decisions. Its termination must be justified for every
compatible case. In particular the existence of an abstract finite function does
not authorize feeding that function to the Observer as an operation.

The present constructions use only ordinary comparisons, the two ties above and
fresh creation. A finite family of questions about the same stock can be
described by conjunction or disjunction, as in the search above. A stage
includes no uncreated individuals. A sequence of stages is a proof object. The
axioms do not compel an Observer to initiate a sequence or to keep going.

### 2.1 Which tests depend on the data?

For a midpoint search, take the two selected individuals and range over the
remaining individuals once each. Every candidate triple is distinct by
construction. A successful branch already designates the candidate to reuse. The
equalities in the proof of uniqueness justify this rule. They do not give the
Observer an extra branch. In particular, on a push we know the word point
differs from all four anchors by §4, and the intermediate point differs from A.
On a pop the first pair is A and the word point, and the second pair is the
letter anchor and the intermediate point. They too are distinct by §4.

The only data-dependent questions in matching and copying are the word readings
of §5 and the searches just described. Equality of letters in a literal page
describes which continuations agree. Equality of coordinates, lists and machine
states in the comparison proof certifies the simulation. Neither operation
inspects a hidden name.

### 3. Landmarks and statements

Start with two distinct labels A and B. Choose coordinates $0,1$ for their
drawing. Extend A through B to C and B through C to D. Bisect A and B at E. The
five labels now have positions $0,1,2,3,1/2$ respectively. The scale and
orientation are proof conventions fixed by the ordered pair A, B.

**Theorem 1 (stack).** A reference to one existing individual, together with the
retained board, suffices to store a finite word over four letters. Push takes at
most two new individuals. Reading the first letter of a nonempty word takes two
ordinary Similarity questions. Pop needs no new individuals. A word of length
$d$ requires at least $d+1$ distinct individuals in this representation.

## Part II. Memory

### 4. A reversible placement

Use the letters A through D as names for their corresponding anchors. Put
$W(\epsilon)=1/2$ for the empty word. The leftmost letter is the top. For a
letter with anchor coordinate $a$ and an existing word with coordinate $x=W(w)$,
make the two decisions

$$
 M(a,U,x),\qquad M(A,Y,U).
$$

Here the arguments of $M$ denote the individuals at those positions. In the
drawing these decisions give

$$
 u=(a+x)/2,\qquad W(aw)=y=u/2=(a+x)/4.
$$

Inductively $0<x<1$. Thus $x$ differs from every anchor, $u>0$, and both
midpoint tests are permissible on their respective triples. The output is
strictly inside $(a/4,(a+1)/4)$, hence again in $(0,1)$. A midpoint already
occupied by an individual is reused. In particular the formulas cannot introduce
a second individual at an old mark.

The **storage invariant** for the empty word requires E. For $aw$ it requires
the individuals at $W(aw)$ and $(a+W(w))/2$, and the storage invariant for $w$.
Histories preserve the invariant because they retain every old point. The two
placements therefore establish the invariant for each push. Starting at E and
pushing from right to left initializes any finite word. The list $w$ indexes the
storage invariant. To expose a letter we need only the actual word point and the
landmarks.

### 5. Reading and restoring

The first answer at the current point compares A with B. A tie detects the empty
word by the uniqueness of the midpoint on this line. A nonempty word never lands
at E or either of the other quarter boundaries. To compare a current point $x$
with distinct alternatives $l<r$, the weak preference for the left alternative
is equivalent to $2x\leq l+r$. This follows by subtracting the two squared
distances. Use the following table.

| First comparison at $x$ | Second pair | Left wins | Right wins |
| ----------------------- | ----------- | --------- | ---------- |
| A preferred to B        | A, E        | A         | B          |
| B preferred to A        | E, B        | C         | D          |

The interval calculation of §4 proves correctness and excludes ties and
coinciding roles. No point at either quarter division is needed.

Having read $a$, find U satisfying $M(A,Y,U)$ and then X satisfying $M(a,U,X)$.
The storage invariant supplies both witnesses. The equations force $u=2y$ and
$x=2u-a$. The resulting reference is exactly the previous one. The empty pop
leaves E unchanged and reports absence. Each nonempty pop takes at most $4N$
questions for the two scans in addition to the read.

In Lean, `top` uses the two weak directions of the first ternary answer.
`near_iff` and `right_iff` show that both hold exactly at the center.
`top_correct` covers all words. In particular the first question is legal even
on an empty word, and only a strict answer leads to a question involving E.
`Link` records the two tests and `Pop` uses the same relation in reverse. `Push`
allows any finite space history with a valid link at its end. This permits extra
placements. The two prescribed bisections give a particular implementation with
at most two new individuals. The subsequent simulation is correct even in the
presence of the extra placements.

### 6. Uniqueness and capacity

If two word positions coincide, the empty test and the quarter tests agree. In
the nonempty case the top letters therefore agree. Cancel their common anchor in
§4 to get equality of the two tail positions. Induction gives equality of the
words. Conversely $W$ is a function, so the use of a shared suffix by different
words is consistent.

The $d+1$ suffixes of a word of length $d$ have distinct lengths, so their
positions are distinct. All are occupied by the storage invariant. This proves
Theorem 1. The bound concerns this representation even if some intermediate
points also serve as stack positions.

## Part III. Computation by matching words

### 7. Six simultaneous prefix tests

A **row** is an ordered tuple of six words over A, B, C and D. Each word is
supplied by its designated individual under the storage invariant of §4.
Distinct slots may designate the same individual. Test each against the fixed
landmarks separately. A match of letters means the two readings took the same
branches. No question compares the two slot references. A **page** is a pair
$(L,R)$ of rows. A **book** is a finite ordered sequence of pages. These orders
are roles in the problem, like the roles in $M(X,Y,Z)$. They assign no intrinsic
order or attributes to the underlying individuals.

Say that a page fits $X$ if, for each slot $i$, there is a suffix $S_i$ with
$X_i=L_i S_i$. For the first fitting page put

$$
        Y_i=R_i S_i \qquad (1\leq i\leq 6).
$$

Write $X\to_B Y$ for this relation under book $B$. If no page fits, $X$ is
terminal. The test for first means that all earlier pages fail. A finite
conjunction of their failures suffices. When the book is empty every row is
terminal. Define $\operatorname{Result}(B,X,Y)$ to mean that $Y$ is reachable
from $X$ in zero or more finite steps and terminal.

**Lemma 2 (testing).** A prefix test uses only the two exposed individuals, the
landmarks and ordinary predecessor tests. When it succeeds it identifies the
individual representing the suffix.

**Proof.** If the first comparison for the pattern ties, the current individual
is the answer. Otherwise the other word must also be nonempty and the two
exposed letters must agree by §5. Use the two midpoint tests in reverse on each
side. Induct on the pattern chain. Every predecessor already exists, and the
chain strictly shortens. In Lean `Match` describes precisely these tests.
`match_iff` proves the equivalence to prefixhood and identifies the returned
point. Absence of a match is decided by the same finite test. `check_page`
applies it to all six columns.

**Lemma 3 (copying).** Given the individuals for words $R$ and $S$, a finite
history realizes $RS$. Every result of the specified copying relation has this
value.

**Proof.** If $R$ is empty, reuse $S$. Otherwise find its exposed letter and
predecessor. Copy the predecessor onto $S$ and then apply the two bisections for
the exposed letter. This is induction on a finite chain of individuals. The
outer letter can be read again at the original point because every extension
preserves its answers. The construction introduces no point representing a
hypothetical continuation. See `Put` and `put_word`.

**Theorem 2 (realization).** Every finite book and starting row admit a
preparation from the two seeds. Every finite path of the row relation can be
realized by a finite preserving history. For any fitting page the resulting row
is unique.

**Proof.** Prepare all designated words, using §4 from right to left for each.
Each old word survives the preparation of subsequent words. Lemma 2 decides all
the tests. Apply Lemma 3 to the six replacements in any fixed order, retaining
the old points for all remaining tests and copies. Induct on the path.
Uniqueness follows from cancellation of a fixed prefix and the copying lemma.
The Lean declarations are `prepare`, `next_none`, `next_some`, `copy_all` and
`realize`.

This proves a result about **specified constructions**. A request includes the
ordered pages and the designated input words. A continuation takes the resulting
individuals as its arguments. There is no control location or primitive for
executing a program. There is also no assertion that the set of occupied places
alone distinguishes the arguments to the request. The
[computer formalization](../computer/formalized.md) addresses that stronger
question.

## Part IV. Proof of computing power

### 8. A finite comparison machine

The constructions of §§1–7 are complete. We now compare the row relation with
the stack machine in mathlib's
[StackTuringMachine](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/StackTuringMachine.lean)
and its
[translation of partial recursive functions](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/ToPartrec.lean).
All machine terminology in the rest of this part belongs to the proof.

A source configuration $x$ has a location, possibly stopped, a local value of at
most one letter, and four words over a four-letter alphabet. For a fixed source
program $c$, `tr_supports` supplies a finite set of locations containing the
entry and closed under steps, with the stopped case added. Let $\delta$ be the
partial one-step function. A step from a live location evaluates one finite
statement. A jump ends the statement. At the stopped location $\delta$ has no
value.

**Lemma 4 (finite inspection).** There is a common bound $b$ such that
evaluating a statement on the first at most $b$ letters of each word and
reattaching the omitted suffixes gives its exact result on the full words.

**Proof.** Give a jump or halt cost zero. Give a local load the cost of its
continuation, a branch the maximum of its two costs, and a push, peek or pop one
plus the continuation cost. Take the maximum over the finite support, with zero
for the empty case.

Induct on the statement with the hypothesis that every nonempty omitted suffix
follows at least the statement cost in retained letters. A peek or pop sees the
same top in the restricted and full computations. An empty retained word at such
an operation implies an empty suffix. A pop removes at most one retained letter,
and the required bound decreases by one. A push increases the retained part. A
branch or load sees the same local value. No jump or halt examines a tail. Thus
the resulting configuration is exactly the restricted result with its suffixes
restored. The same induction bounds the growth of each retained part by the
cost. See `window`, `growth` and `bounded`.

### 9. Literal pages for the comparison

Fix a bijection from the source alphabet to A, B, C and D in the order list
separator, numeral separator, zero digit, one digit. For a word $u$, let $P(u)$
put A before each translated letter. Let $W_*(u)=P(u)\mathrm B$. These are words
written by the construction, distinct from the coordinate function $W$ of §4.
They satisfy

$$
 W_*(uv)=P(u)W_*(v).
$$

If $P(u)$ begins $W_*(v)$ then $u$ begins $v$. If $W_*(u)$ begins $W_*(v)$ then
$u=v$. Both follow by cancelling pairs of letters until the first word ends. At
a pair boundary B can agree only with B.

Enumerate the supported locations including stopped, once. Represent an index by
that many copies of the first source letter. Apply $W_*$ to that word, the
optional local letter as a word, and the four stacks in order. Denote this
six-word row by $E_c(x)$.

For each supported live configuration $s$ whose four stacks have length at most
$b$, form one page from $s$ and $t=\delta(s)$. The location and local value on
each side use their complete encodings. For stack $i$ put

$$
 (L_i,R_i)=
 \begin{cases}
 (W_*(s_i),W_*(t_i)) & |s_i|<b,\\
 (P(s_i),P(t_i)) & |s_i|=b .
 \end{cases}
$$

Use the length of the **old** stack on both sides. Even when $b=0$ the second
case is correct. It preserves the complete old stack after any new beginning.
There are finitely many choices of $s$. The Lean proof embeds them into the
product of the finite locations, finite local values and four bounded arrays of
optional letters. Each page consists of twelve literal words. Let $B_c$ be a
list of these pages in any one fixed order.

**Lemma 5 (one step).** For each supported $x$, the next row under $B_c$ is
$E_c(\delta(x))$ when defined, and absent otherwise.

**Proof.** For a live $x$, truncate its stacks at $b$. The resulting $s$
supplies a fitting page. Conversely a fitting page forces the same location and
local value. Its old stack beginnings have some omitted suffixes, which must be
empty wherever the page included an end. Lemma 4 applies. The displayed
concatenation identity shows that replacement in each column reattaches exactly
the required suffix. Thus every fitting page gives the same result. A stopped
location has no page. These are `complete`, `sound` and `compiled`. In
particular the proof-stage choice of enumeration of the pages has no
computational effect.

Induction on finite paths in both directions, using preservation of supported
locations, now identifies the terminal rows reachable from $E_c(x)$ with the
encodings of the terminal source configurations reachable from $x$. This is
`exact_result`.

### 10. A single book

**Theorem 3 (universality).** There is a finite book $B_c$ with an input
encoding $I_c$ and an injective output encoding $O_c$ such that for every
partial recursive $f$ of one natural number some $p$ satisfies, for every $n$
and row $Y$,

$$
 \operatorname{Result}(B_c,I_c(p,n),Y)
 \quad\Longleftrightarrow\quad
 \exists m\in f(n),\quad O_c(m)=Y .
$$

Membership means that the partial value is defined and equals $m$.

**Proof.** Use the denumeration of
[partial recursive codes](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/PartrecCode.lean)
in mathlib. Evaluation $U(p,n)$ of the code indexed by $p$ on $n$ is partial
recursive by `Nat.Partrec.Code.eval_part` and computable decoding. The
two-argument basis theorem and `ToPartrec.Code.exists_code` give a single $c$
whose value on the list $[p,n]$ is $[m]$ exactly when $U(p,n)=m$, with
undefinedness preserved.

Use $I_c(p,n)=E_c(\operatorname{init}(c,[p,n]))$ and
$O_c(m)=E_c(\operatorname{halt}([m]))$. The main stack initially contains
`trList [p,n]` and at a successful stop contains `trList [m]`. Its numerals are
least significant digit first, each followed by a numeral separator. The other
stacks and local word are empty at both ends. Removing the outer complete-word
encoding and reading back the digits proves `output_injective`. Combine
`PartrecToTM2.tr_eval` with Lemma 5 and the path result above. Finally
`Nat.Partrec.Code.exists_code` supplies an index $p$ for each $f$. This gives
`execute` and `universal`. Theorem 2 realizes every finite path as a history.

The theorem is existential. The proof gives a translation of any finite
supported source program into ordinary pages. It does not print the particular
universal book. The Observer need never find a source program, compute a bound
or run a source transition. One concrete book, independent of this existence
proof, is the four-page reversal in §7 of the main paper.

## Verification

The [Lean proof index](lean/README.md) separates construction from comparison.
The construction can be checked without importing the comparison machine. The
distinction mirrors the use of drawings in the space paper. Coordinates certify
the effect of permitted decisions. A source evaluation certifies the meaning of
a chain of matches.
