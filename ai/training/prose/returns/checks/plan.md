# Does it matter which copy of a Mass supplied a vote?

[The paper](../../../../symbols.md#multiple-meanings) distinguishes two
occurrences of the same Mass using positions. Its
[columns](../../../../symbols.md#1-similarity-by-column) and
[changes of origin](../../../../symbols.md#3-changing-the-origin) suggest
several ways for observations to agree. If two earlier places each read
`Oak Street`, which distinction matters when a later position might repeat one
of them?

The [parent writer](../plan.md) has already identified the eligible alternatives
in each training row. Use the same training sites, the same one candidate per
site and the same earliest contributor for ties. Restrict this added comparison
to the **One** source of literal witnesses. Hold the following tests fixed
before issuing any new ballots on full development or test. We have seen the
small pilot comparison and the parent's calibration on earlier introduction
data.

## Compare the same observations

Keep the six-position horizon. If the training site would substitute X for a
repeated Y, the later positions already move to accommodate the length of X.
Vary only how to count that proposed answer. For the last example the source
text reads `Elm Avenue` and the proposed X is `Oak Street` at positions 5 and 6
in the supplied paragraph.

| Name       | Voting cells for the two positions | What can agree                                              |
| ---------- | ---------------------------------- | ----------------------------------------------------------- |
| `literal`  | `Elm Avenue`                       | The actual training words before substitution               |
| `position` | `from 5`, `from 6`                 | Transfers from exactly these positions in the supplied text |
| `mass`     | `copied Oak`, `copied Street`      | Transfers from any occurrence of these spellings            |
| `written`  | `Oak Street`                       | Any occurrence including literal votes with no transfer     |
| `offset`   | `first of X`, `second of X`        | Transfers from the same positions within any X              |
| `identity` | `from 5`, `from 6`                 | As `position`, also marking transfers with X equal to Y     |

Only `identity` marks an exact X = Y match. The other four alternatives to
`literal` keep such a vote literal. Spelling comparisons fold case. No rule sees
an answer later in the paragraph while deciding how to vote.

Each vote first chooses the most frequent **whole** answer. For a separate
comparison, let each column choose in turn, retaining observations agreeing so
far. Take all six words through the earlier of the cutoff or End from the first
surviving contributor. This matters for `offset`, whose supporters can disagree
about the actual spelling of X.

## Writing rules and measurements

Use the parent rule's fallback. If the first winning contributor called for a
transfer, write its proposal. Otherwise keep the original literal winner. In
`written`, an unmarked winning contributor can coexist with a transfer spelling
the same thing. The `any` check allows this switch if **any** supporter of the
final answer contributed a transfer. The `late` check uses the original literal
winner's proposal regardless of what won the other votes.

A competing rule can also change an answer indirectly. An earlier training site
might lose support when it votes for a transfer, leaving a different **literal**
answer first. The parent fallback would discard this answer. Preserve this
alternative in the `raw_` rows, which write the actual winner regardless of
transfer. Compare both with and without this fallback to avoid attributing its
effect to grouping alone.

The principal question is whether the parent **position** whole vote recovers
more consecutive exact sixes than the **written** whole vote on all
opportunities with six real tokens ahead. Compare `raw_position` with
`raw_written` on the same cuts too. Secondary comparisons separate the
consequences of combining equal Masses from combining any transfers or marking
identity. Check the next position, including End, and by-column decisions
separately. Omitted cuts keep the same literal answer. Record the paired gains,
losses and page signs. As safeguards, check the first different reply per
article before requiring enough space, the
[common overlap exclusions](../../files.md) and the sixes absent from all
training paragraphs. These cuts can be highly dependent.

The earlier 2023 introduction files supply only a development replication. Their
novelty check considers introductions alone and their overlap flags also include
article bodies.

## Independent replay

Check every previous-occurrence link directly from the unencoded training text.
Separately enumerate all earlier phrase placements at all compact pilot sites
for One and Three, even those with no recorded return. Check the complete parent
replies by direct splicing. Compare the new One ballots too. On larger splits
sample request numbers i before reading the choices. Keep a request if
`(2654435761 × i) mod 2³²` is less than `floor(2³² / divisor)`. Use divisor 29
for the 2023 introductions and 257 for the larger paragraphs. At each selected
compact request check every site, independent of whether a transfer was found.
Check the ordering and counts of all parent decision records, and compare both
full parent ballots again at every One request with an eligible pair.
