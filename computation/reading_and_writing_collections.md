# Computing with Three Individuals

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can we remove the first mark from a writing without keeping the previous
writings or reading the whole thing? Keep three references, two ends and the
writing. Put the Collection of the ends in place of one end. The same writing
now says exactly what remains after the first mark.

We prove that one Similarity question suffices to read the mark and choose the
end to replace. We implement the literal rules from _Computation on a Line_. The
same fixed table works on any three distinct current individuals for every
partial recursive function, with the program and input supplied as data. No
further individual, Change or record of prior creations occurs in the
construction. The Collection descriptions have no fixed size bound.

A construction uses only a finite run. The proof covers arbitrarily long
writings and all lawful systems of Similarity answers. In Section 4 we compare
the terminating runs with ordinary partial recursive computations. Where the
function is undefined, the table supplies no completed construction.

## 1. What does it mean to erase a mark?

Use [Space From Reason Alone](../space/space_from_reason_alone.md), particularly
Collection, No Imaginary Points, Participation and Uniqueness of Collections.
Let A, B and C be three distinct individuals already present. We assign no
positions or distances to them.

With A and B we can make the following
[writing](../math/arithmetic_proofs.md#7-can-the-proof-itself-be-a-collection).
The empty writing is $(A,B)$. To put A at the front of any writing, pair it with
A. To put B at the front, pair it with B. Both individuals always contribute.
Every requested pairing therefore has distinct members.

There is a
[direct proof for all writings](../math/lean/ReasonProblem/Formation/Inscription.lean)
using only finite rearrangements. Evaluate each proposed instruction on the
[spellings of ratios](../math/mathematics_from_creation.md#411-can-we-check-this-without-already-having-numbers),
starting with zero for A and one for B. The empty writing gives a half. A mark
at the front puts the value strictly below or strictly above a half, according
to the mark. Thus equal values require identical first marks or two empty
writings. Cancel matching marks and repeat on shorter writings. Theorems
`written` and `same_writing` prove legality and exact agreement. The
contribution calculation below also applies when we move the references for the
ends.

Suppose someone hands us the Collection for the writing AB. It is

$$
 U=(A,(B,(A,B))).
$$

They give us a reference to U. They do not show us those parentheses. How do we
return the writing B?

We could
[read the entire writing](../math/arithmetic_proofs.md#73-reading-by-similarity)
and write the second part again. Instead let $M=(A,B)$. Read the same U with A
and M as its two ends. The mark formerly called B now means “pair with the
second end,” which is M. This would give

$$
 (M,(A,M))=((A,B),(A,(A,B))).
$$

The two displayed expressions give the same participant. In each, B contributes
three eighths, and A supplies the rest. We have removed a mark by changing which
participant fills one role. We have made no change to any Similarity decision.

This is a statement about what can be done with current participants. We will
need a rule telling us which end to replace, and a proof that this continues to
work however many times we do it.

## 2. Which end?

Keep the references $L,R,U$, initially A, B and their Collection. Call pairing
with L the left mark and pairing with R the right mark. The meanings “left” and
“right” follow the roles. There is no spatial direction supplied to the
Observer.

For the proof let $l,r,u$ denote B's total contributions to these three
participants. Let $b(w)$ be B's contribution to the ordinary writing of $w$ with
the original ends A and B.

**Theorem 1.** We can maintain the following conditions.

1. All three descriptions are legal and mention only A and B.
2. $l<r$.
3. The current word $w$ satisfies $u=l+(r-l)b(w)$.

These conditions specify at most one word. They hold at the empty start, and the
instructions below preserve them.

_Proof._ Every $b(w)$ is strictly between zero and one. The affine rule in the
third condition therefore gives $l<u<r$. It also cancels, so
[uniqueness of the original writing](../math/lean/ReasonProblem/Storage/Inscription.lean)
gives uniqueness here. At the start B contributes zero, one and one half,
respectively. The conditions hold for the empty writing.

### 2.1 Put a mark at the front

For the left mark take $(L,U)$ as the new writing. Its contribution is

$$
 (l+u)/2=l+(r-l)b(w)/2.
$$

This is the required value because $b(Aw)=b(w)/2$. Taking $(R,U)$ gives the
right mark by $b(Bw)=(1+b(w))/2$. The strict inequalities just proved authorize
both pairings.

### 2.2 Read and remove a mark

Form $M=(L,R)$. Use the
[Similarity question](../math/arithmetic_proofs.md#73-reading-by-similarity) on
U and M, with the **original** A, B and C in the question. In the proof this
compares $u$ with $m=(l+r)/2$. The question is always permissible. Both U and M
have shares strictly between $l$ and $r$, so both A and B contribute and no one
else does. This is exactly the domain of that comparison.

| Answer             | Meaning    | Ends to keep |
| ------------------ | ---------- | ------------ |
| Tie                | Empty      | L and R      |
| First alternative  | Left mark  | L and M      |
| Second alternative | Right mark | M and R      |

Keep U in all three cases. If the original word was $Aw$, then

$$
 u=l+(r-l)b(w)/2=l+(m-l)b(w).
$$

If it was $Bw$, then

$$
 u=l+(r-l)(1+b(w))/2=m+(r-m)b(w).
$$

These equations give precisely the old condition for the remaining word $w$ with
the new ends. Both new intervals have distinct ends. $\square$

There is no question about the inner construction of U, no reserved participant
at a guessed position and no search for an earlier state. The same rule works
after any mix of insertions and removals.

[Lean proof](../math/lean/ReasonProblem/Storage/Stack.lean) · `initial`, `put`,
`pop_correct`, `top` and `read_pop`. The instruction uses the two ends, the
writing and the answer to the question. The shares occur in `Holds`, the
condition used to prove it correct.

### 2.3 Can we recognize a numeral without its description?

Here is a use of the reader where the first question matters. Someone gives us a
reference U made from A and B. They can give us either individual as well. Was U
made by starting with B and repeatedly pairing with A, up to regrouping? If so,
we want that numeral. We cannot begin by forming $(A,U)$. U might be A.

**Theorem 2.** We can answer the question on this whole domain, including
rejection of every participant outside the numeral notation.

_Proof._ First ask which of X and Y is more similar to D, where

$$
 D=((C,A),(A,B)),\qquad X=((C,U),B),\qquad Y=((C,A),A).
$$

C contributes nothing to U. Each inner pairing therefore has distinct members.
In each outer pairing only the first member uses C. If B contributes $u$ to U,
then B contributes $1/4$, $(2+u)/4$ and $0$ to D, X and Y. They are distinct. C,
B and A respectively give the three witnesses for Participation.

In a drawing from the space paper, the two distances from D are $(1+u)AB/4$ and
$AB/4$. To see this, expand the pairings as midpoints. The contribution of C is
the same in all three. The differences of the contributions of B therefore give
the displacements along AB. Since A and B are distinct, the answer is a tie
exactly when $u=0$. On our domain this means U is A. Reject it.

Otherwise form $(A,U)$. It is a writing on both individuals. Read it. Accept
exactly when every mark is A, counting one attachment to B for each mark. In
particular the empty writing gives B. Indeed, the extra pairing turns B into the
empty writing and turns each further attachment into one more A mark.
Conversely, cancel that extra pairing from any match. The original U is the
numeral thus obtained. The read finishes on every input reaching this step.
$\square$

The [first question](../math/lean/ReasonProblem/Foundations/Endpoint.lean) is
`allowed` and `atStart_iff`. The
[decoding proof](../math/lean/ReasonProblem/Formation/Tally.lean) is `extra` and
`tally_iff`. For the
[complete procedure](../math/lean/ReasonProblem/Foundations/Open.lean) see
`total_number`, `opened` and `rejected`. Only the proof uses contributions. The
domain is part of the problem. We have given no test here for whether an
arbitrary reference was formed from A and B.

## 3. Can one fixed rule use this memory?

Consider the
[pages in Computation on a Line](computation_on_a_line.md#6-a-page-with-two-words-on-it).
A page lists a beginning and a replacement for each of finitely many columns.
Try the pages in the order written. The first page whose beginnings all match
tells us which replacements to make. If none matches, stop.

Each column can hold a word as in Section 2. The table consists of finite
literal writings. There is no function on arbitrary data hidden inside a page.
The columns are places in the rule. They may refer to the same participants.

### 3.1 Testing a page

Use the current references as the start of a trial. For each required mark, read
one mark as in Section 2.2. If the word has ended or the answer differs, report
failure. Otherwise keep the references for the rest. At the end of the pattern
report success with the current three references. An empty pattern succeeds
immediately.

If any column fails, try the next page starting with the original references.
The trial has performed no Change or Creation. If all succeed, put the
replacement in front of the remaining word in each column, working from the last
replacement mark to the first.

**Theorem 3.** For every finite table of pages and every represented input, one
application of the rule finishes. It stops exactly when no page matches.
Otherwise it gives the same result as the first matching page. The finite runs
ending in a stop agree in both directions.

_Proof._ Read the trial pattern. The empty case leaves the word unchanged. At a
required mark, Theorem 1 gives a unique answer and the correct remaining word if
it matches. This proves the trial result, including failure. There are finitely
many columns. Assemble the results one named column at a time. For a failed page
the same argument applies to the remaining pages. For a successful page the
insertion part of Theorem 1 gives each replacement.

Thus a concrete application and a literal application agree on whether to stop
and on every resulting word. Repeating this argument along a supplied finite run
gives a run in the other description. The representation of a word need not be
unique. Uniqueness of the word read from a given representation suffices.
$\square$

[Scanning](../math/lean/ReasonProblem/Storage/Prefix.lean) · `end_scan`,
`unique_scan` and `scan_ok`.
[Controller](../math/lean/ReasonProblem/Storage/Controller.lean) · `Move`,
`moved`, `unique_move`, `halted`, `equivalent` and `cannot_lose`.

The table may direct us to try another page forever. The theorem applies to each
application and to every finite terminating run. It gives no permission to use
an infinite run as a completed construction.

## 4. How much can it compute?

The
[compilation theorem of Computation on a Line](lean/ReasonComputation/Universal.lean)
gives one finite table using six columns. It uses four letters. Encode them by
the two-mark writings AA, AB, BA and BB. A complete pair of marks matches
another complete pair exactly when the letters agree. By reading a pattern one
letter at a time we get the same prefix test. Replacing a prefix leaves the
remaining letters aligned, since every replacement is also a sequence of
complete pairs.

**Theorem 4.** There is one fixed table with the following property. For every
partial recursive function $f$ of one natural number there is a program $p$ such
that, on **every** choice of three distinct current individuals in **every**
system satisfying the space axioms, the table started with the encoded $p,n$ has
a finite terminating run giving the encoded $m$ exactly when $f(n)$ is defined
with value $m$. Every terminating run gives such an output.

_Proof._ The cited theorem supplies the literal table, input and output
conventions, and the program for $f$. Apply the two-mark translation to each
literal. The preceding prefix argument proves agreement at every application.
For a terminating run on the literal words, Theorem 3 supplies a terminating run
on Collections. Conversely any terminating run on Collections supplies a
terminating run on the encoded words. Starting at the encoded input, every
application preserves alignment. We recover a run of the original table ending
in the corresponding output. The original output convention distinguishes
different numbers. $\square$

This is a comparison with conventional computation. The program is selected
before the numerical input and before the triple of individuals. No instruction
needs to know whether $f(n)$ will be defined. When it is undefined there is no
completed output.

[Lean comparison](../math/lean/ReasonProblem/Storage/LineComparison.lean) ·
`cut_correct`, `next_ok`, `exact_run`, `final_row`, `universal` and `on_three`.
The last result instantiates the theorem in a verified system of exactly three
individuals. The [audit](../math/lean/ProblemAudit.lean) checks that the
comparison uses the literal universality theorem and the new Similarity test. It
rejects a dependency on the former board's history, stored cells, push or pop.

### 4.1 Where is the memory?

For this implementation six columns need eighteen references between
applications. Only three individual Entities are used throughout the whole
construction. These counts describe different things. In particular, the
referenced Collections can have arbitrarily long descriptions. Each specific
description must finish.

Putting a mark at the front uses one pairing. Reading and removing it uses one
three-way Similarity question and the fixed number of pairings in that test.
These counts describe the outer instructions. A cost model that also charges for
reasoning about the participants inside a question must still charge that work.
Nothing here gives a constant bound on the total cost of representing a column,
writing a program or carrying out a computation.

This result concerns the Observer following a fixed instruction. It does not
require the old implementation storing a cell in an individual. The
[computer paper](../computer/) asks an additional question about leaving the
program and the place of execution in the arrangement for someone to resume. We
make no such persistence claim for a reference held by the Observer.

## 5. Do we need the third individual?

We now reason about every proposed rule for reading in the stated circumstances.
To exclude a rule we may compare what it would do on two different inputs. The
Observer receiving one of them has access only to that input.

For reading a supplied participant by Similarity, yes. With just A and B, even a
complicated nesting of Collections cannot supply three different individual
representatives. Participation prohibits every first question. An arbitrary
deterministic strategy, starting in the same state and learning about its input
only from such answers, cannot distinguish the empty writing from the one-mark
writing A. If it returns an answer without asking, it returns that answer on
both.

Could we at least exchange the writings A and B by forming an expression in the
given participant, with no question? For any fixed such expression, increasing
B's contribution to the supplied participant can only increase or preserve B's
contribution to the result. This holds for references and is preserved by
averaging at each pair. It even holds in the larger class of formal expressions
allowing repeated slots. Exchanging the two writings would reverse the strict
order of their contributions. It cannot be done.

[Lean lower bounds](../math/lean/ReasonProblem/Storage/Minimum.lean) ·
`no_reader`, `monotone` and `cannot_interchange`. Giving the written description
to the procedure changes the question. With that input the arithmetic programs
already work on two individuals. A strategy allowed to create another individual
also leaves the scope of this lower bound.

## 6. What came from the axioms?

The three current individuals, the permitted pairings and the legal Similarity
decisions supply the operations. We chose what to call a mark and what task a
page should perform. The invariant and exact simulation are consequences. The
representation of the space paper justifies the answers to the questions. The
construction has no coordinate input.

The order of the steps in a proof of a finite run is a way of checking the
argument. It supplies no operation for looking up an old universe. Every read or
write in the next application is justified by the current references.

[Lean verification and dependency audit](../math/lean/README.md#computing-with-three-individuals)
