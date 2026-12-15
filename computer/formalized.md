# A Computer on a Line — Mathematical formalization

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

This is the companion to [A Computer on a Line](computer_on_a_line.md). We use
the finite construction convention of the
[space formalization](../space/formalized.md) and the word and page
constructions of the [computation formalization](../computation/formalized.md).
The [Lean declarations](lean/README.md) below belong to `ReasonComputer` unless
qualified.

## Part I. What must survive a change of Observer?

### 1. Displays and rules

A board $d$ consists of a finite set of individual labels, a system of decisions
on them and a certificate that an injective drawing in the real line represents
those decisions. The board is a `ReasonComputation.Board`. A history extends the
stock by single individuals, preserving all old decisions. The seed has two
individuals. We normalize their places to 0 and 1.

The histories here exclude Change. A renaming transports every answer, including
those involving the renamed individual. A Change can revise such answers while
retaining the individual. In particular, the restart theorem allows a new
Observer and a renaming between pulses. It gives no guarantee after an arbitrary
change to the display.

The requests in one operation concern only existing individuals. The only
observations are ordinary individual Similarity questions until a single
creation followed by the two midpoint decisions of §12 of the space paper.
Section 6 gives the finite expansion. Sections 8 and 9 of the space paper
restrict the interpretation of any numerical notation used in the proof.

A pulse relates boards $d$ and $e$. A stop reports a row. The following
requirements specify the intended domain.

1. Renaming the individuals while preserving their comparison answers preserves
   the record being read. The roles of any individuals used for the next
   placement can be recovered from those answers.
2. If $e$ is reached from $d$ by any finite sequence of pulses, the sets of
   eventual reports from $e$ and $d$ agree.

The first concerns access to state. The second concerns the correctness of
resuming a run. We also prove existence of each required placement and agreement
with a universal interpreter. A system that could never make a move would
satisfy the second requirement vacuously.

### 2. A separation result

**Proposition 1.** For any book and any two rows, a single board reachable from
the seed supports either row as the designated input of the computation paper.

**Proof.** Prepare both rows and all page words on one board by the preparation
theorem of the computation paper. Old storage predicates survive every
extension. In Lean `two_starts` uses the two extra rows as a temporary extra
page in the preparation theorem and then retains only the required storage
claims. No computation is performed with that extra page.

In particular fix the book and program for the identity function and prepare
both input rows for 3 and 7. The reported outputs are distinct by
`ReasonComputation.output_injective`. A function of the bare board alone could
not return the required output in both cases. The choice of designated words in
a request carries information. We next use a layout that makes those choices
recoverable.

## Part II. The record on the line

### 3. Placement

Use the alphabet $\Sigma$ consisting of A, B, C, D, a field delimiter `|` and a
seal `!`. Let $\kappa$ send these symbols in that order to $0,1,2,3,4,5$. A tape
is a finite word over $\Sigma$. In formulas below we write words in
chronological order. Lean stores the newest symbol at the head of the list, so
appending a symbol in the paper is `List.cons` in the proofs.

The initial ordered list of places is $H=(0,1,2,3,4,5,10,20)$. Define $T$ and
$L$ by

$$
\begin{aligned}
T(\epsilon)&=20, & L(\epsilon)&=H,\\
T(wa)&=2T(w)-\kappa(a), & L(wa)&=L(w)\mathbin{+\!\!+}[T(wa)].
\end{aligned}
$$

Here $+\!\!+$ denotes list concatenation. The predicate `Prints d w` requires
the image of the normalized drawing of $d$ to be exactly the set of entries of
$L(w)$. This excludes extraneous individuals. Both the normalization and the
lists of real numbers belong to the proof.

**Lemma 2.** Every tape can be prepared by a finite history. On any board
printing $w$, writing $a$ requires exactly one fresh individual.

**Proof.** Construct $H$ by extending the ordered pairs $(0,1),(1,2),
(2,3),(3,4),(0,5),(0,10)$ in succession. For the inductive step, $T(w)\geq20$
and $\kappa(a)\leq5$, so $T(wa)>T(w)$. All old entries are at most $T(w)$.
Create one new individual Y and impose $M(K,T,Y)$, where K is the key and T the
tip. This means T ties K and Y, and K ties T and the Collection $(K,Y)$. The
midpoint test forces the new place to be $T(wa)$. The extension theorem of the
space paper supplies the preserving system of decisions at that place.

In Lean `Write` records the single adjunction, the two ties, and its
representing certificate. Theorems `append` and `one_pulse` prove existence and
correctness for every such write. The proof uses `RepresentsAll.create` to
justify a fresh placement. The Observer need only impose the two ties, with no
search over possible real coordinates.

### 4. Anonymous recovery

Write $Q(i,j,k)$ for the weak comparison at individual $i$ of $j$ with $k$. In a
representing drawing this means $d(i,j)\leq d(i,k)$, where $d$ in this formula
denotes distance. In the formula table, entries with $i=j$ or $j=k$ are true and
those with $i=k$ and $i\ne j$ are false. These are constants in the expansion of
`Display.comparePoints`. The only questions use three distinct individuals.

**Theorem 3.** Suppose two boards print $w$ and $v$ respectively. If a bijection
preserves $Q$ in both directions for every triple, then $w=v$.

**Proof.** The farthest individuals from any one individual are endpoints. Both
endpoints occur this way. Among the endpoints, 0 is characterized by having a
nearest distinct neighbor for which it is itself a nearest distinct neighbor.
Ties are allowed.

Indeed, 0 and 1 meet this condition. At the other end of $H$, 20 has sole
nearest neighbor 10 and $10-5<20-10$. After an extension through $t$, the new
endpoint has sole nearest neighbor $t$. Since $10<t$ and $t-10<t-\kappa(a)$, the
same exclusion applies. All parts of the test are expressible with $Q$ on
distinct triples and those constants.

With 0 fixed, comparison from 0 orders the individuals strictly. Thus the
bijection sends every position in the ordered list to the same position in the
other list. The first eight positions are prescribed. At each later position
compare the new point with the six keys from the preceding point. Reflection
gives exactly one tie because the keys are distinct and all lie on the same side
of the preceding point. Hence the recovered symbol agrees at every position.

The Lean argument transfers the bijection to the two normalized images.
`orientation` identifies the origin, `ordered` proves equality of the ordered
lists under the map, and `recover` strips the newest point and uses induction.
Theorem `positions` identifies all corresponding normalized places. Its
consequence `anonymous` uses only the comparison hypothesis between printed
boards. In particular `unique` gives at most one tape on any one board.

## Part III. From comparisons to the next placement

### 5. The information on the line

We use the row and page definitions of
[the computation formalization, §7](../computation/formalized.md#7-six-simultaneous-prefix-tests).
A row contains six words on the four data keys. Write $P(X)$ for the
concatenation of the six words, each followed by `|`. Empty words have their
delimiter. A page $(L,R)$ is written as $P(L)P(R)$ followed by `!`. Concatenate
the pages in their prescribed order, then write one additional `!`. This empty
entry ends the book, even when there are zero pages. It is also the opening
boundary of the first working row.

For a book $B$ and row $X$, the initial tape is the encoding of $B$ followed by
$P(X)$ and a seal. By Lemma 2 it has a finite preparation from the seed. We
begin operating the computer only after this preparation. Thereafter complete
working rows each have one payload and one seal. The unfinished part after the
last seal is the **draft**.

The delimiter and the seal differ from each other and from the data keys.
Induction proves that splitting at the first delimiter recovers the first word
and the rest. Applying this six times gives `decode`. Splitting a page at its
seal, decoding two rows, and repeating up to the first empty entry gives
`book_correct`. The reverse traversal from the tip locates the two most recent
seals. Theorem `view` recovers the written book, the last complete row and the
draft even partway through a copy. No information about previous working rows
enters the match.

### 6. Expanding the request into permitted questions

The following definitions specify finite combinations of tests on existing
individuals. The list and word notation records their answers.

1. For a candidate origin $o$, the endpoint test is
   $\exists r\,\forall z\,Q(r,z,o)$. For the neighbor test require some $j\ne o$
   with $Q(o,j,z)$ for every $z\ne o$, and $Q(j,o,z)$ for every $z\ne j$. All
   quantifiers here range over the current individuals. Theorem 3 proves
   uniqueness.
2. For distinct $i,j$, write $i<_{o}j$ when $Q(o,i,j)$ holds and $Q(o,j,i)$
   fails. To test adjacency require in addition that no current $k$ satisfies
   $i<_{o}k<_{o}j$. The finite line is strictly ordered. Its first six members
   give the keys. For each symbol place $x$ with predecessor $t$, test
   $Q(t,K,x)$ and $Q(t,x,K)$ for each key $K$. Exactly one succeeds in both
   directions.
3. The tie for the delimiter key recognizes a delimiter. The tie for the seal
   key recognizes a seal. Thus a field is the interval up to the next delimiter,
   and the last seal has no seal later in the order. These tests identify the
   parts of §5. To pair two intervals, pair their first members and advance to
   immediate successors until an end is reached. If either interval is empty,
   the pairing has no members. Each advance strictly shortens the remaining
   finite intervals.
4. In each column pair the left word of a page with the old field. The page fits
   exactly when all six left words are exhausted and every paired occurrence
   takes the same one of the six branches in step 2. Choose the fitting page
   with no earlier fitting page. Absence of any such page means stop. All the
   tests concern intervals already present.
5. For a fitting page the sources in each column, in order, are the right word
   of the page, the unpaired part of the old field, and that field's delimiter.
   Empty parts contribute no sources. Pass from the last source of one column to
   the first of the next. Pair the draft with this succession of sources. The
   first unpaired source selects the key to use now. If all are paired, use the
   seal key. The tip is the last individual in the order.

Each occurrence in step 5 refers to a particular old individual. The candidate
output in the definition of `tick` abbreviates this succession. The function
`rest` takes one tail on the second side per member of the first. By induction
on the first word it removes precisely the paired part. The test for a matched
left word uses the same prefix relation. No proposed point is queried. In
particular, one does not need to construct an entire new row to decide its first
mark.

These expansions use only finite decisions over the present stock, with an
explicit decreasing interval for each repeated comparison. A choice of order for
checking a finite conjunction cannot change its truth. Where order affects the
result, as with the first fitting page, the comparisons themselves determine it.
There is no ordering by the labels, a prescribed sequence of all creations, or
an outside collection of pages.

### 7. A comparison-only reader

**Theorem 4.** On a printed board the preceding tests select exactly one ordered
pair of old individuals or report a stop. The selection is independent of the
presentation of the finite stock. In the first case the two midpoint ties on
that pair and one fresh individual give a valid extension.

**Proof.** The relation `Reading` uses only $Q$ and the individual roles. Its
components `Origin`, `Order` and `Spell` test the origin, strict ordering of all
individuals, and key ties, respectively. Theorems `reading_exists` and
`reading_sound` identify its tape, keys and tip on every printed board. The
relation `Choose` applies the finite rule of §6 to this tape. Theorems
`choice_iff` and `unique_choice` identify both required old individuals.

The executable reader `move` takes an arbitrary presentation of the stock, each
individual once, and a table of weak comparisons. To try a candidate origin,
`picks` presents each member with the rest of the stock. To try a neighbor,
apply the same rule to that remainder. For example, after selecting O and then
J, the first remainder already contains everyone except O. Put O back with the
second remainder to get everyone except J. This is precisely the pair of ranges
needed for the neighbor test. Theorems `pick_mem`, `pick_nodup` and
`pick_exists` verify the enumeration. The reader requires no operation for
comparing labels.

Ordering by comparisons from the unique origin yields the same list for every
presentation. In Lean, `inspect_correct` proves this using permutation and the
uniqueness of a sorted list for a strict total order. `parse_correct` verifies
decoding by the two weak answers for each tie. Theorems `move_correct` and
`stop_correct` identify the resulting pair or absence with `Choose` and `Stop`.
These results quantify over every presentation. No preferred enumeration has to
be communicated to the next Observer.

Formally `Pulse d e` requires such a pair and `Place`. The latter admits one
fresh individual in a preserving extension and requires the two midpoint ties.
The new coordinate is left unspecified in this relation. `one_pulse` deduces it
from the ties. Conversely `lift_tick` realizes the required placement by
Lemma 2. This proves the assertion.

The executable checker uses lists to represent finite families of questions and
their answers. The construction is the expansion of §6. We make no claim of a
constant bound on the storage used by the Lean program. The order of its
evaluations is immaterial to the Selection axiom.

### 7.1 Expanding a choice into individual questions

For a fixed finite stock of $N$ labels there is a finite decision tree with
depth at most $N^3$ giving the same answer as the reader. Every internal node
has a subject and two alternatives with proofs of all three inequalities of
labels. Its two branches distinguish weak preference for the first alternative
from strict preference for the second. Every leaf contains just a pair of
existing labels or a stop.

To prove this, take all ordered triples of the stock in any order. Fill repeated
slots with the constants of §4. The Lean tree builder uses `DecidableEq` for
indexing this table and recognizing repeated slots in a fixed template. It can
use the positions of the once-each presentation as indices. Execution of the
completed tree has no such parameter. At each remaining triple form two subtrees
by recording the two answers in turn and proceeding to the remaining triples. At
an end use the complete finite record of individual answers to evaluate the
tests of §6. This supplies the literal leaf. Induction on the remaining triples
proves that following the actual answers gives precisely the reader's result.
Repeated roles are never queried. In Lean `Questions.run_congr` proves that
changing the answer table arbitrarily on all repeated triples leaves every
tree's result unchanged. Theorem `legal_choice_distinct` gives the correct pair
or stop assuming correct answers only on triples of distinct individuals. The
list of triples has length $N^3$, proving the bound.

The tree is a proof expansion of the same uniform construction. It is
unnecessary to create the tree, to consider a hypothetical point or to choose an
enumeration as part of the state. The direct reader evaluates the same tests on
actual answers. This bound concerns distinct ordered questions in the expansion.
It gives no such bound on the number of comparisons in a particular
implementation that repeats tests. See
[Questions](lean/ReasonComputer/Questions.lean), especially `tree_bound` and
`legal_choice`.

## Part IV. Execution

### 8. Simulation and restart

**Lemma 5.** For a prepared book and row, the terminal working rows of finite
tape runs are exactly the results of the page relation.

**Proof.** The book remains intact. The last complete row is $X$. Whenever the
book has a next row $Y$, the draft $p$ is a prefix of $P(Y)$. This invariant
holds initially. Write $P(Y)=pr$. Pairing leaves $r$. If $r$ is nonempty, the
next pulse writes its first letter, preserving the complete row. Otherwise the
pulse seals the draft. Now the complete row is $Y$ and the draft is empty. When
no page fits there is no pulse.

This proves that each pulse either preserves the represented row or performs one
page replacement. Induction projects any finite run onto a path of replacements.
Conversely induction on $r$ gives $|r|+1$ pulses completing the row. Thus every
finite path of replacements lifts to a finite tape run. Stopping agrees in both
descriptions. See `reflect_tick`, `finish_row` and `simulation`.

**Theorem 6 (restart).** If a printed board $d$ reaches $e$ by finitely many
pulses, the same final rows can be reported from either board.

**Proof.** Theorem 4 identifies the finite runs on a board with those on its
tape. A tape with a successor cannot already be stopped. Every terminating path
from it must begin with its uniquely specified step. Removing that step or
prepending it preserves the terminal row. Transfer this equivalence across the
board and tape correspondence and iterate. The Lean results are `runs`,
`after_tick` and `restart`. The argument includes the empty set of eventual
reports and paths ending partway through a row. Theorem 3 allows a
comparison-preserving change of names as well, as proved for the universal book
by `handoff`.

### 9. Universality and finite resources

**Theorem 7.** There exists a single finite book $B$ such that for every partial
recursive function $f$ some $p$ works for every $n$. A board with that book and
input row $I(p,n)$ exists by a finite history from the seed. For every such
board $d$ and row $Y$,

$$
 \operatorname{Returns}(d,Y)
 \quad\Longleftrightarrow\quad
 \exists m\in f(n),\quad O(m)=Y .
$$

**Proof.** Choose the book and input and output encodings of Theorem 3 of the
computation formalization. Apply the preparation theorem, Lemma 5 and Theorem 4.
In Lean `execution` works for every literal book and row. Only `Universal`
imports the comparison theorem to obtain `universal`. The book, the program and
its input are all absent from the arguments of `Pulse` and `Returns`.

If the value is undefined, no reachable board reports a stop. Every reachable
board prints a tape and each prescribed write is available. Induction gives a
path of each prescribed finite pulse count (`unbounded`). A path of $k$ pulses
starting with $N$ individuals has exactly $N+k$ individuals by `exact_size`. A
stock limit $F\geq N$ therefore permits at most $F-N$ pulses. An interruption at
such a limit does not certify a terminal row.

### 10. What follows from the axioms?

The result concerns a particular construction, chosen in the same sense as the
request to make a ruler. It derives the availability of its decisions, their
finite determination from the current Entities, and the consequences of making
them. No axiom specifies which construction an Observer will undertake or causes
a new Entity to appear spontaneously.

The proof of computing power is existential. It establishes the existence of a
finite universal book. It is unnecessary to search for that book during a pulse.
The [worked example](lean/ReasonComputer/Example.lean) supplies a different,
explicit four-page book and checks the successive choices on the complete
reversal of **BAD**. The example and the reader can be built without any of the
comparison machinery.
