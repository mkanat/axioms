# What do all token judgments determine?

Take $n\ge3$ distinct tokens as the Entities in
[Inference from Similarity](../../../../inference.md). For every three tokens we
know all three individual judgments, including ties. For example, is token $A$
more similar to $B$, more similar to $C$, or equally similar to both? Call this
complete set of answers a _sheet_.

Suppose a network stores one **symmetric numerical affinity** $s_{AB}=s_{BA}$
per unordered token pair. Higher means more similar. There are $\binom n2$
parameters and no known reference value. Given the sheet, how many parameters
must we still reveal to recover every score?

- With real scores, one number survives per connected group of tied pairs. With
  no ties, every parameter survives.
- With a known finite alphabet, strict comparisons can force exact values too.
  In some cases every score follows from the sheet.

These results apply directly to a network that looks up a token pair's score.
They also apply to a table of pair scores computed by another network.
Recovering such a table gives no corresponding guarantee about recovering or
removing the weights that produced it.

## From Similarity to order

Make a vertex for each pair. A question at $A$ compares $AB$ with $AC$. Contract
ties transitively and draw an arrow from lower to higher affinity for each
strict answer. A realizable sheet gives an acyclic graph.

**The compatible scores are exactly the strictly increasing assignments on this
graph.** Every answer is a tie or an arrow, so the conditions are necessary and
sufficient. For the geometric check, put the scores into a symmetric matrix $S$
with diagonal zero. For small enough $\epsilon>0$, $I+\epsilon S$ is positive
definite by strict diagonal dominance. Its Gram vectors have squared distances
$2-2\epsilon s_{AB}$ between distinct tokens. Thus a small perturbation of a
regular simplex realizes every judgment.

A path forces a strict relationship in the
[common Ordering](../../../../../space/space_from_reason_alone.md#41-ordering)
of differences. For two incomparable classes, either direction can be added
without a cycle. They can also be merged without a cycle. Numbering the
resulting classes in topological order gives witnesses for all three
possibilities. This is the paper's
[distinction between Similarity and Ordering](../../../../inference.md#orderings-vs-similarity).

For four tokens, an unresolved comparison must be between disjoint pairs such as
$AB$ and $CD$. Each of the other four pairs meets both. Its score must be
strictly above both or strictly below both, since a tie with one or a position
between them would settle their relationship. Each unresolved comparison can
therefore be decided independently in three ways.

| Unresolved comparisons | Possible weak orders per sheet | Sheets |
| ---------------------: | -----------------------------: | -----: |
|                      0 |                              1 |  2,559 |
|                      1 |                              3 |    546 |
|                      2 |                              9 |     36 |
|                      3 |                             27 |      6 |

The [exhaustive check](verify.py) finds the paper's **3,147 sheets and 4,683
weak orders**. Even a unique order leaves the numerical scale open over the
reals.

## Which values are forced?

A _pin_ reveals a pair's identity and its score. It fixes the whole tie class. A
score is forced when all assignments consistent with the sheet and the pins
agree on it.

**Real numbers.** Choose a positive perturbation bound smaller than half the
smallest strict gap, or any positive bound if there are no strict comparisons.
Moving each unpinned class independently by less than this bound preserves every
answer and pin. Hence one pin per class is necessary and sufficient. Two
disjoint pairs can happen to have identical scores without a chain of ties
forcing equality.

**Finite alphabet.** Give the distinct numerical levels ranks $0$ through $K-1$.
Every arrow requires a rank increase of at least one. For example, with six
levels and four tokens the chain

$$
AB < AC < AD < BD < BC < CD
$$

uses only comparisons at shared tokens. Every rank is forced without any pins.
With real affinities the same judgments leave six free numbers.

Given any consistent pins, initialize each pinned vertex at its known rank.

1. In topological order, set each unpinned vertex's earliest rank $L$ to the
   maximum of $0$ and each predecessor's $L+1$.
2. In reverse order, set its latest rank $U$ to the minimum of $K-1$ and each
   successor's $U-1$.

Induction bounds every assignment between $L$ and $U$. Each of the two passes
gives a feasible assignment, since it respects every arrow and pin. Every
intermediate rank for a vertex is attainable too. Start at $L$, raise the vertex
to the desired rank and propagate required increases to its descendants. No rank
can exceed $U$, so pins stay fixed. **A value is forced exactly when $L=U$.**

With no pins, let $p$ and $q$ be the numbers of arrows in the longest paths
ending and starting at the class. Then $L=p$ and $U=K-1-q$. **A class is forced
by the sheet alone exactly when it lies on a chain of $K$ classes.** If the
alphabet has more levels than the longest chain, no numerical score is forced.
In particular this holds for $K>\binom{n}{2}$.

The number of assignments compatible with a sheet is also determined by its
possible weak orders. An order with $b$ distinct groups can use any $b$ of the
$K$ ranks in increasing order. Summing $\binom{K}{b}$ over the possible orders
counts each assignment once.

## Minimum pins for one known assignment

Keep just the arrows along which the actual ranks increase by exactly one. Call
these arrows tight. The unique smallest set of classes to pin consists of the
following two groups, counting any overlap once.

- Every class with no incoming tight arrow and rank above $0$.
- Every class with no outgoing tight arrow and rank below $K-1$.

For necessity, a class in the first group can decrease by one rank with all
others fixed. A class in the second can increase by one. Omitting either admits
another assignment.

For sufficiency, every class lies on a tight path from a source to a sink,
possibly of length zero. The source is pinned or at the floor. The sink is
pinned or at the ceiling. In any other feasible assignment the source cannot
decrease and the sink cannot increase. Their original rank gap equals the number
of arrows. Each arrow still needs an increase of at least one, so every rank
along the path is forced. The decoder needs only the sheet, the alphabet and the
pins. It can use the two passes above.

## Choosing pairs before seeing scores

If one fixed set of pins must work for **every** assignment with this sheet,
choose one pair from every initially flexible class ($L<U$). Sufficiency is
immediate. To prove necessity for a flexible vertex $v$, assign $U$ to its
strict descendants and $L$ everywhere else. This respects all arrows because the
descendants are closed under successors. Raising just $v$ by one rank also
works. These assignments agree on every other class, so any fixed set must
include $v$.

For example, use $\{0,1,2,3\}$ and the following four-token scores.

| Token pairs      | Score |
| ---------------- | ----: |
| $AB$             |     0 |
| $AC$, $BD$       |     1 |
| $AD$, $BC$, $CD$ |     2 |

The top three form one tie class. The sheet puts both $AC$ and $BD$ strictly
between $AB$ and that class. They are disjoint and their mutual order is
unresolved. There are six numerical assignments, and all four classes vary. A
fixed set requires four pins. For the displayed assignment **revealing $AD=2$
alone forces the other five scores.**

## Cost and scope

These are minimum observation counts conditional on the sheet. Pair identities
carry information. Given $k$, a subset of $k$ among $m$ classes can be indexed
in $\lceil\log_2\binom{m}{k}\rceil$ bits by using a canonical representative per
class. A storage claim must also count the sheet or a certificate with question
identities, pin values, alphabet and any other model-specific data. A decoder
using information about _why_ certain pairs were selected has extra premises.

If only the answers matter, the sheet already determines that behavior.
Preserving exact pair scores is stronger. The finite result assumes ordered
numerical levels. For exact machine bits one must additionally distinguish
representations tied by comparison, including signed zeros. NaNs fall outside
the three-way comparison rule.

## Exhaustive verification

The [oracle](verify.py) enumerates weak orders on all six pairs of four tokens.
For each sheet it checks the allowed relationships of every pair of scores
against graph reachability and perturbs each free real class in one
representative.

For finite levels, it enumerates all score assignments and groups them by the
answers to every anchored question. For every subset of token pairs it groups
the assignments again by the observed scores. It checks every predicted interval
and both minimum-set criteria against the resulting completions.

| Tokens | Levels | Assignments | Sheets | Sheets fixing every score | Assignment/subset checks |
| -----: | -----: | ----------: | -----: | ------------------------: | -----------------------: |
|      3 |      3 |          27 |     13 |                         6 |                      216 |
|      4 |      4 |       4,096 |  1,899 |                     1,308 |                  262,144 |
|      4 |      6 |      46,656 |  3,147 |                       240 |                2,985,984 |

Run with Python 3.12 or later from the repository root.

```sh
python3 -m ai.inference.experiments.compression.identification.verify
python3 -m unittest ai.inference.experiments.compression.identification.test_identification
```
