# What does an all-to-all matrix determine?

[Similarity from Symbols](../../symbols.md) gives us signed positions, origins,
Collections and the idea of using a discovered relationship to ask another
question. We tested several mathematical forms of that idea on
[English text](../corpus/README.md).

**Keep an occurrence of a Mass distinct from the Mass itself.** Put the actual
aligned observations inside a matrix cell. A cell can then open into another
matrix for as many questions as we have. The same stored occurrences can supply
sets of positions, counts, internal distances and joint observations as needed.

| What we want to determine | What the constructions give us                                                                                                                                                                                                       | Where the evidence ends                                                                                                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Mass**                  | The diagonal of the distance matrix identifies the observed alphabet. Counts add frequencies. Joint observations can even determine every sequence of Masses with its repetitions.                                                   | The choice of unit matters. An index built on case-folded words has already been given word boundaries and has lost case.                                                            |
| **Mobility**              | Signed distances give observed placements. Keeping a common occurrence distinguishes placements that are possible together from placements seen on separate occasions. Opening a Collection reveals movement hidden by its midpoint. | A missing entry can mean that we have yet to see a perfectly good use. Sharing one position with something else is a weak criterion, especially after repeated transfer.             |
| **Meaning**               | Different uses can be isolated, and the same pair can be compared for following, exchanging places, or changing in parallel with another pair. These comparisons can favor opposite answers.                                         | Even complete recovery of the text leaves the interpretation and the intended comparison unspecified. We found no general way to assign all uses their Meanings from position alone. |

[Try an editable matrix](explorer/README.md) ·
[Remove a letter from a real example](distinctions/letters.html) ·
[Three direct comparisons](distinctions/README.md) ·
[Minimum information on five corpora](recover/README.md) ·
[What happens if we try every origin](saturation/README.md) ·
[All training studies](../README.md)

## What belongs in one cell?

Suppose we observe `dog ran` and `dog quickly ran`. With `ran` at zero,
$M(\mathrm{dog},\mathrm{ran})=\{-1,-2\}$. Asking about `quickly` inside the
second observation is different from asking whether those three words ever
appear anywhere near one another.

For row $r$ with Masses $s_{ri}$, store or be able to retrieve

$$
W(A,B)=\{(r,i,j):s_{ri}=A,\ s_{rj}=B\}.
$$

The paper's $M(A,B)$ is the set of $i-j$ over this cell. A row could be a word
made of letters, an utterance, a paragraph or a whole document. That choice sets
which occurrences may witness a relationship together.

| Representation                          | Information preserved                                                                  | What changes on opening it                                                                                                              |
| --------------------------------------- | -------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Set of signed distances                 | Whether A has been seen at a particular offset from B                                  | Direction is reversible by negation. Multiplicity and co-occurrence with additional clues are generally lost.                           |
| Counts at each distance                 | How often each placement was seen                                                      | Equivalent to layers indexed by distance with a count at A,B. Reindexing alone gives no new distinctions.                               |
| Matrix of aligned observations          | Every occurrence of A and B and its source row                                         | A third, fourth or later question can require the same placement. A row ID alone can still join two different instances of B.           |
| Matrix of third-position counts         | All three-position counts when the offsets identify the whole placement                | A fourth requirement can distinguish bags with identical tables. More levels help only if built from the joint observations.            |
| Recursive matrix of conditions          | Which origins still meet every requested position together                             | Different paths can share a child exactly when they retain the same origins.                                                            |
| Matrix of distances between Collections | The relation between their midpoints at the top and the placement of their parts below | At full detail the positions of the selected leaves are determined up to translation. Intervening material must be observed separately. |

[Proofs and counterexamples](equivalence/README.md) ·
[Recursive geometry](recursive/README.md) ·
[Conditional matrices](condition/README.md)

A practical implementation stores each row once and an index of its occurrences.
In PG-19, [19.40 GB of tables](storage/README.md) can supply **801 billion**
ordered pairs in 37.3 million paragraphs. Copying a four-byte Mass number for
every third position of every pair would take 245.72 PB. That is the cost of
that particular layout, heavily affected by one very long paragraph. A matrix of
matrices can be a rule for reading the index.

## Which distinctions survive on actual text?

We [checked three views](distinctions/README.md) of the same 3.39 billion
Wikipedia training tokens. Give each test occurrence four clues on each side.
Can we tell which outcome belongs there? Use only cases where the center itself
has multiple observed outcomes. Count the times the held-out answer is the
**only** one previously seen under the indicated conditions.

| What is hidden                      |  Cases | Each column separately | Each side together | One occurrence for all eight |
| ----------------------------------- | -----: | ---------------------: | -----------------: | ---------------------------: |
| A boundary between two letters      | 71,387 |                      0 |             19,112 |                       61,681 |
| The distance between two words      | 63,034 |                 20,420 |             13,183 |                       10,026 |
| The destination of a one-token link | 53,335 |                 14,738 |             10,452 |                        8,897 |

The first row asks about the extent of a written Mass. The next asks which of
two placements actually occurred. The third uses an editorial choice as an
external check on reference. Matching all eight together can remove either a
rival or the actual answer. On letters, 5,104 full matches were missing. On
distances, 52,135 were missing. The same mathematical inclusion has very
different consequences in the two settings.

- **How deep?** In [five real examples](distinctions/joint.md) every possible
  seven-clue subset left both answers. All eight together resolved the boundary.
  In 634 of 8,897 resolved link cases, smaller subsets of clues could eliminate
  different rivals. One subset that ruled out every rival at once had to be
  larger.
- **How wide?** [An identical paragraph](distinctions/scope/README.md) about a
  route in Louisville, Jefferson County, points to Kentucky in one article and
  Georgia in another. Anything computed solely from the marked paragraph must
  agree. In 586 recurring destination groups with enough examples on each side,
  138 groups each matched the article set of a single Mass elsewhere in the
  body. Intersections of any number described 219. Adding absence as a condition
  raised this to 572, but could also describe about 530 after rearranging the
  destinations. A representation can distinguish almost arbitrary groups.

## Exactly how much can counts recover?

There are two different questions. Can we read a particular group of clues
directly from a cell? Can we deduce it indirectly from **all** the counts?

For the second question, take all ordered placements of up to $k$ positions in
one row at a time, with all signed offsets, and pool the counts across rows. At
order $k\ge2$, the [first possible ambiguity](equivalence/README.md) requires at
least $2^{k-1}$ nonempty rows on each side and maximum length at least $k+1$.
Both bounds are attained together. For example, the two bags
`aaab abbb baba bbaa` and `aabb abab baaa bbba` agree on every triple yet give
opposite answers for `a_ab`.

In [real training text](trades/README.md), preserving every triple count can
still change the only observed answer to `___ we are .` from `here` to `there`.
On the other hand, a rare Mass can identify a whole row. Subtract that row from
the counts and another becomes identifiable. This lets us prove surprisingly
small **exact minima** for the original unordered rows including multiplicities.

| Prepared text                   |       Rows | Positions counted relative to one of them | Positions indexed from the start |
| ------------------------------- | ---------: | ----------------------------------------: | -------------------------------: |
| Brown                           |     45,583 |                                         3 |                                3 |
| Books                           |     46,001 |                                         3 |                                3 |
| WikiText-103                    |    860,942 |                                         3 |                                3 |
| Tatoeba English                 |  1,635,630 |                                         5 |                                4 |
| [PG-19](recover/pg19/README.md) | 37,304,246 |                                         4 |                                4 |

In PG-19, even **all** three-position counts leave at least 14,155,776 possible
collections. Four determine every paragraph. A search restricted to the easiest
identifying positions still left 1,290,881 paragraphs at order four. Asking
other questions of the same counts settled all of them.

In Tatoeba, relative counts through four admit **3,381** different bags. Only
one has the actual number of distinct rows. Even a single additional quantity
can matter. These are properties of these particular bags. The
[recovery proof](recover/README.md) uses the original rows to find a sequence of
questions cheaply, verifies each implication and inverts the remaining small
count tables. It does not claim an economical way to store or solve the complete
tables. Source identities are outside the calculation.

## What happens when we use every result as another origin?

The effect depends on the operation. Three that sound quite similar have
different stopping conditions.

1. **Realign the same two occurrences.** A shift by $u$ followed by a shift by
   $v$ is a shift by $u+v$. Trying all shifts once already supplies the result.
   **Reopen their Masses at all uses** and the opposite problem arises. Under
   [the shared-column rule](closure/README.md), two words seen at an equal
   offset in different rows become a proposed pair. Reuse every proposal. In
   [complete Brown training](saturation/README.md), 63.69% of distinct Mass
   pairs are reached on the first pass and 99.97% by the third. With Start and
   End every eligible ordinary pair is reached within two. The final yes loses
   almost all power to distinguish. Counting paths can change
   [6,947 decisions](evidence/README.md) even when two more passes add zero
   relationships.
2. **Require more conditions at the same occurrence.** Let $I_a$ be the set of
   origins satisfying a label $a$ such as `way` at +1. At a set $E$ of remaining
   origins the recursive entry is $F(E)_{ab}=F(E\cap I_a\cap I_b)$. Repetition
   and order cannot change the final intersection. This gives a finite search on
   finite observations. In the worst case every subset differs and any chosen
   depth can be necessary. In [4,908 Brown requests](condition/README.md) 55.68
   trillion possible subsets produced just 1,493,838 distinct nonempty sets
   summed over requests. A unanimous nonempty cell cannot reverse itself by
   narrowing. A conflicting answer must come through a different branch.
3. **Open the internal positions of Collections.** If $D$ is the signed distance
   between their midpoints and $u_i,v_j$ the two child offsets, then
   $D_{ij}=D+u_i-v_j$. One row and one column determine this whole rectangle. A
   stable layer can conceal a later split. Of 1,872 groups of eight named
   anchors recurring in at least 20
   [WikiText articles](geometry_scale/README.md), 16 first split at the leaf
   matrix after agreeing at the previous two levels.

There is also a distinction between varying the target and varying the origins.
For fixed origins, moving a target along a line changes all signed coordinates
by the same amount. Across rows their differences record the **spacing between
origins**. In [83.26 million placements](dimensions/README.md) at +3, adding the
period and Start distinguished 32 times as many placement keys. Among uses whose
final key recurred across articles, only 0.97% were in keys with just one
observed target Mass.

## Which Similarity are we measuring?

For a single origin and two alternatives one can ask which follows the origin
and which shares its neighbors. On [634 triples](questions/README.md) where both
comparisons decided in two samples, the two test answers disagreed 363 times. A
single answer per triple could get at most **905 of 1,268** right, even with the
test answers. Keeping the two comparisons separate got **1,181**. An all-to-all
inventory can preserve both. It still needs some indication of which comparison
is wanted.

- [Examples of answers as a new origin](purpose/README.md) identified 388 of 512
  simulated requests from a fixed menu of 16. A control matching the
  availability of evidence identified 387. This is a test of supplied examples.
- In [cat → kitten and dog → puppy](analogy/README.md), `young` led in every
  book fold **even when all demonstration partners were exchanged**. Any score
  of the form $S(y)-S(x)$ sums to the same value after exchanging two partners.
  An attribute can distinguish sides without distinguishing pairings. A direct
  comparison of the paired words recovered 16 of 16 assignments in this small
  selected set. Open retrieval still put only one of 32 intended forms first.
- [Different uses of one spelling](uses/README.md) sometimes separated when
  surrounding words had to share a particular occurrence. The advantage over
  global pair counts [did not replicate](use_replication/README.md) across 4,594
  other spellings and a different source of examples. Separation by position can
  also reflect topic, routine phrasing or a narrower use.

## Tests of consequences

These compare proposed rules built from the matrices. A score belongs to the
rule and its sample. A loss can coexist with the matrix retaining more
information.

| Question                                                 | Result                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Can a relation between two positions serve as an origin? | [Disjoint pairs of frames](relations/README.md) sharing a middle word supported 1,959 unseen confirmations against 1,996 using adjacent evidence. [Changing the distance](displacement/README.md) as in `dog ran` and `dog quickly ran` gave 1,200 against 1,334.                                                                                                                        |
| What makes a group of Masses useful?                     | [Spelling changes across Collections](expansions/README.md) transferred to 8 of 62 unseen direct exchanges. [Longer spans](collections/README.md) helped when both outer words were held constant. In [400,687 screened assignments](span_replication/README.md) all spans got 76.90% credit and requiring a particular nested derivation got 75.90%.                                    |
| How far does a change propagate?                         | In [55,612 controlled rewrites](construction/README.md) two changes observed together recovered 1,156 targets against 1,128 by pooling them. The examiner had supplied a close source row. Using the latest change first made 132 more targets reachable but lost 56 correct answers.                                                                                                    |
| Can a whole row be the unit?                             | [Sentences and paragraphs](levels/README.md) supported comparisons across rows. At [roughly 100 million tokens per source](row_replication/README.md), direct overlap scored 73.11% on WikiText and 58.95% on books. Promoting the overlap to a more detailed relation scored 72.16% and 58.88%.                                                                                         |
| How often does deeper evidence decide?                   | In [1,500 article gaps](condition_scale/README.md), 1,156 had conflicting unanimous branches. A branch contained the author's word in 640 cases. Full search with fallback chose it in 521 against 573 for adjacent evidence. [Revising an existing answer](condition/revision.md) was more useful than filling every abstention.                                                        |
| Can earlier positions guide writing?                     | [Eight-position search](origins/README.md) and [all 32 positions in books](continuing/README.md) lost first answers against three. In [58,214 separate Wikipedia articles](continuing/articles/README.md), the direction reversed. All recovered 21,770 against 19,207, close to 21,727 for consecutive positions. Only three of its 3,116 exact six-token answers were new to training. |

A useful criterion for further work is to identify **two observations that the
current representation treats alike**, specify the Mass, Meaning or Mobility
decision on which they should differ, then test which additional relationship
actually separates them. This lets us distinguish the cost of losing evidence
from the cost of choosing poorly among the evidence we kept.
