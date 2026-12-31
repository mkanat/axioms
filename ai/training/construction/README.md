# Building sentences from one or two words

Give the constructor `deep water`. It gets two Masses in no particular order,
with no frame, length or missing position. It can produce all three of these
from the same [training rows](../corpus/).

| How the interval was chosen              | Output                                                     |
| ---------------------------------------- | ---------------------------------------------------------- |
| Match the Masses inside it               | he had to dive deep enough into the water.                 |
| Match their Mobility                     | a pond may provide adequate water was deep and garden.     |
| Match additional Masses outside it first | he was deep in water and gripped the sink with both hands. |

The first result aligns `to … the` in Brown row 41391 and Books row 19872. It
keeps both endpoints and replaces `go into` with `dive deep enough into`. Six
consecutive words of the result occur together in training. No seven do. Both
blind judges accepted the first and third sentences and rejected the second as
malformed.

A different failure is easy to miss. For `snow fell` the single-origin rule
gives “fisher instantly fell on his hands and knees in the melting snow.” Both
judges accepted the sentence. **Getting the requested Masses into a coherent
sentence leaves open which thing fell.** The input never specified a relation.
These experiments test construction and give no guarantee of an intended
Meaning, truth or factual consistency.

The [unseen pairs study](pairs/) takes this problem further. It checks the
relationship in a held-out use separately from the coherence of the output. For
two words never observed together, counting distinct neighbors recovered the
order in 204 of 278 further cases. Placing the pair as a Collection in the
position of a single Mass produced some coherent sentences. In the last 118
requests, even the two strongest rules only produced 13 each.

## Try it

Run from the repository root after preparing Brown and Books. The output
includes the source row numbers (zero-based in each `train.txt`) and aligned
positions. The texts contain dated and sometimes offensive language that a
construction may reproduce.

```bash
python3 -m ai.training.corpus.prepare
python3 -m ai.training.construction.run snow fell
python3 -m ai.training.construction.run --interval deep water
```

## One origin

[Similarity from Symbols](../../symbols.md) suggests aligning on a common Mass,
accumulating signed positions relative to other Masses, then aligning by
Mobility. Here is one way to turn those suggestions into whole sentences.

Take rows `A h B` and `C h D` sharing a Mass `h` and a terminal mark. Propose
`A h D`. In a one-word request, `h` is the request. In a two-word request, one
word must be in `A` and the other in `D`. Search both orders. Compare `A` with
`C` and `B` with `D`, counting outwards from `h`. Each side's score is the sum
of aligned word agreements divided by the longer side length. Unmatched
positions count zero.

For **Mass** agreement, identical words score one and all others zero. For
**Mobility** agreement, let $P(x)$ contain the pairs $(b,d)$ for which $d$
belongs to the paper's $M(x,b)$ and is $+1$ or $-1$. Include Start and End.
Compare $x$ and $y$ by the fraction of their combined positions shared by both,
$2|P(x) \cap P(y)|/(|P(x)|+|P(y)|)$. All 91,584 Brown and Books training rows
contribute. Case is folded throughout.

The four rules below use identical proposals. The first two maximize the weaker
of the two side scores, breaking ties with the stronger side. The third
maximizes just the stronger side. The fourth takes an arbitrary eligible join at
the length selected by the second rule. All residual ties, including this last
choice, take the largest SHA-256 value of the output text.

| Rule                            | Complete | Coherent | One word | Two words | Mean longest run |
| ------------------------------- | -------: | -------: | -------: | --------: | ---------------: |
| Mass (`mass`)                   |       38 |       29 |       12 |        17 |            65.8% |
| Mobility on both sides (`both`) |       31 |       16 |       10 |         6 |            66.1% |
| Mobility on one side (`one`)    |       37 |       26 |       12 |        14 |            65.5% |
| Length-matched join (`plain`)   |       33 |       15 |        7 |         8 |            64.7% |

All four answered 61 of [64 requests](requests.txt), 29 singles and 32 pairs.
They abstained on `factory`, `hungry` and `queen`. Complete and coherent count
the 61 answered requests. Single and pair columns break down coherent outputs.
The Mass rule succeeded where the two-sided Mobility rule failed 19 times, with
6 reversals. In fact, for the 61 Mass choices only 14 had an extra exact
alignment on **both** sides. The judges accepted 8 of these, 18 of 38 with a
match on one side, and 3 of 9 with none. Those subgroups differ in available
evidence. Their success rates are descriptive.

The rankings leave real ambiguity. There was more than one distinct top sentence
on 27 Mass requests, 8 two-sided Mobility requests, 10 one-sided Mobility
requests and 51 length-matched requests. The reported grades apply to one
deterministic choice per request.

## Two origins and a movable interval

After that result we tried [64 new requests](requests2.txt). Find a whole row
`A h B k C` and any row containing `h D k`. Propose `A h D k C`. One requested
word enters in `D` and must be absent from the original frame. A second word
must survive somewhere outside the changed interval, possibly as an endpoint.
Try both assignments. Require at least two distinct words in `D` absent from
`B`. This prevents a single word substitution.

Compare `B` and `D` twice, once from each endpoint. Average the two scores using
the same agreement rules as above. Independently count exact Mass matches at
distances 1, 2 and 3 outside each endpoint, including Start. `inside` and
`transfer` maximize the inner score first and break ties with the outer count.
`outside` reverses the priority of `transfer`.

| Rule                         | Complete | Coherent | One word | Two words | Mean longest run |
| ---------------------------- | -------: | -------: | -------: | --------: | ---------------: |
| Single-origin Mass (`mass`)  |       39 |       27 |       14 |        13 |            66.6% |
| Inner Mass (`inside`)        |       50 |       32 |       14 |        18 |            60.9% |
| Inner Mobility (`transfer`)  |       50 |       32 |       16 |        16 |            58.9% |
| Outer Mass first (`outside`) |       45 |       28 |       15 |        13 |            62.0% |

Here the matched comparison has 62 requests, 31 singles and 31 pairs. Every
method abstained on `cat mouse`. Only the interval methods produced anything for
`king`, and both judges rated those outputs incoherent. Inner Mass gained 19
coherent outputs and lost 14 against single-origin Mass. The difference in
complete sentences was larger. The interval search changes the available
fragments as well as the number of origins, so we cannot attribute the
difference solely to that number. Before breaking ties by hash, 12 single-origin
results, 31 Inner Mass results, 2 Inner Mobility results and no Outer Mass
results had multiple top sentences.

Among all 63 interval results per method, Inner Mass changed the width 12 times
and succeeded on 3 of those. Inner Mobility changed it 6 times and succeeded
on 2. Outer Mass first changed it 42 times and succeeded on 15. Matching from
both endpoints inside naturally favors preserving length. The `deep water`
example shows a useful exception.

### Is the new combination already in the matrix?

The constructor can place the requested words at a signed distance absent from
the training matrix. For example, `water` occurs at +4 relative to `deep` in the
first output above. This position was never observed in training. In the second
survey, out of 31 paired requests per rule, the judges accepted these counts
among placements absent from $M$.

| Rule               | Coherent / absent placements |
| ------------------ | ---------------------------: |
| Single-origin Mass |                         8/23 |
| Inner Mass         |                        11/17 |
| Inner Mobility     |                        13/18 |
| Outer Mass first   |                         6/17 |

**Every one of these 31 pairs had already occurred together** somewhere in a
training row. Only the signed displacement was new for the placements in the
table. In the first survey only two of 32 requested pairs, `table food` and
`child laughed`, had never shared a training row. Neither produced an output
accepted by both judges under any of the four rules.

This is evidence for proposing new positions from observed Collections. Even the
coherent results can owe the placement to a different use of a word. For
`quiet room`, for instance, the Inner Mass result has “quiet puffs” and “hotel
room” in the same sentence. The word `quiet` describes the puffs.

## Scope and verification

- The search rules, overlap fraction, rankings and novelty checks are
  experimental choices. The paper supplies the alignment and position concepts.
  The constructor gets no dictionary, tags, grammar or ratings. A separate
  24-request pilot informed the rules. Prompts were written by an agent before
  running each survey and deliberately include familiar combinations.
- A whole source row for construction has alphabetic words followed by a period,
  question mark or exclamation point. For one origin, try up to 192 such rows
  per requested word, ordered by ascending hash of source ID. The origin must be
  internal, each retained side 2–10 words. For two origins use outer rows of
  5–16 words, with 1–6 words displaced and 2–6 inserted from an alphabetic
  stretch of any row. Every output has at most 15 words, all different. These
  restrictions bound the search and limit the kinds of language tested.
- Reject any output sharing more than three quarters of its words in one
  contiguous run with any training row. The last column averages that maximum
  fraction over all generated answers, excluding final punctuation. Every output
  recombines observed stretches. Novelty here is relative to the two training
  files.
- Each survey used two separate agent judges, with fresh judges for the second.
  They saw distinct outputs once each in shuffled order with no request, rule or
  provenance. They ignored case and allowed names, ordinary pronoun references
  and literary English. Labels were 0 for malformed or incomplete, 1 for
  complete without a coherent ordinary reading, 2 for complete and coherent.
  Complete requires both ratings at least 1 and coherent requires both 2. Exact
  label agreement was 166/177 and 202/209. These are judgments from similar
  agents and may share biases. No human ratings were collected.

```bash
python3 -m unittest ai.training.construction.test_construction
python3 -m ai.training.construction.run
python3 -m ai.training.construction.run --interval
python3 -m ai.training.construction.score
```

The survey commands regenerate `blind*.tsv` and `key*.tsv` under
`tmp/symbols/construction/`. The keys record request, rule, blind ID, origins,
word count, longest run, source IDs and either the number of sides with another
exact match or the signed width change. The last field checks whether the
requested pair appeared at the generated signed distance. The scorer verifies
the blind files' checksums before joining their IDs with [first](ratings.tsv)
and [second](ratings2.tsv) ratings. The last groups in its output show coherent
counts by number of matched sides, or for interval rules by unchanged (0) and
changed (1) width.
