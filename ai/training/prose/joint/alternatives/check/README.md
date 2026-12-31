# Independent check of alternative continuations

The [paper](../../../../../symbols.md#position-vs-mobility) treats the position
where a Mass occurred as evidence about where it can occur. In the
[alternative continuation study](../), the literal and joint writers sometimes
offer different continuations and both miss the one this author used. Do other
articles supply either answer? How many different contexts and articles account
for the observations?

The writers have already issued their decisions. This analysis cannot choose or
alter a reply. A witness establishes a use in prose. It does not establish that
the reply would express the intended Meaning here.

## Independent replay

In the [small rehearsal](../../../files.md) the literal control is One. The
[Python replay](replay.py) assigns spelling IDs from the training text, recovers
article numbers from the original paragraph records and counts literal
continuations directly. It reads the two submitted joint ledgers. It rebuilds
the paragraph overlap screen, both views of each position, the set of other
articles giving each answer and any nearby comparison. Only the subsequent
[comparison](pilot.py) opens the main checker's output.

- All 27,262 records matched in order across the four ledgers, including all
  572,502 fields.
- The [summary check](summary.py) matched all eight counts in each of 1,056
  published rehearsal comparisons, including article signs. Every eligible
  instance of each changed complete opening yielded the same two proposals.
- A separate [Python counter](reference.py) uses the actual sets of article
  numbers and set subtraction. All 768 [unit counts](results/pilot.tsv) matched
  the compiled counter. See the [rehearsal groups](results/pilot.groups.tsv).
- The synthetic tests include overlapping article sets, several answers on one
  article, earlier End, silence, insufficient text after an initial change,
  missing records and a deliberately omitted positive witness.

There were 6,057 distinct changed complete openings at one position and 7,732 at
six. Only two and three respectively appeared on multiple articles. These
small-sample counts check the procedure. They cannot settle how widely a
placement recurs in the larger partitions.

## Large comparisons

The [counting plan](distinct.md) and [validation sample](sampling.md) were fixed
before the full development comparison. The checks use the article boundaries,
author positions, overlap screen and issued decisions. They are independent of
the main checker's implementation and share its
[file layout](../../../files.md).

The [counter](distinct.cpp) sorts every eligible paragraph opening by exact ID
sequence and checks how many complete instances each changed opening has. An
instance missing from an otherwise represented group must fail. Each group's
local author agreements give independent counts and earliest witnesses for both
proposals. Every eligible last-five record must have its complete counterpart.

For the last five visible positions, the [verifier](validation.hpp) sorts all
eligible target positions by those exact IDs and reconstructs their article
sets. A recorded positive witness identifies the reply by its address. In the
sample the verifier also looks up the **actual** issued replies, including
literal replacements and the underlying One training addresses where needed.
This tests zero support directly. An entirely unrecorded context or an
unobserved, incorrectly omitted reply outside the sample may escape these
checks.

### Reading the counts

Each row starts with the horizon, view, clearance screen, eligible group,
minimum number of supporting articles and [counting unit](units.hpp). The
outcomes are paired, including requests with no support.

| Field                                          | Interpretation                                                                                                |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `five`                                         | The preceding five Masses occur together in the same order.                                                   |
| `whole`                                        | The full visible paragraph opening matches.                                                                   |
| `five_only`                                    | Keep the five-position requests. Remove each article that supplies that same reply after the entire opening.  |
| `cuts`                                         | Count every eligible disagreement where both replies missed this author.                                      |
| `first_pair`, `first_context`, `first_article` | Keep the earliest eligible cut per context and article together, per context or per article.                  |
| `any_pair`, `any_context`, `any_article`       | Give each writer at most one success in the corresponding unit. The two successes may come at different cuts. |
| `omit_three`                                   | Remove the three most frequent eligible contexts, breaking frequency ties by first occurrence.                |
| `n`, `before`, `after`                         | Eligible units, supported literal replies and supported joint replies.                                        |
| `gain`, `loss`                                 | Units with support only for the joint reply or only for the literal reply.                                    |

The `repeated_miss` group requires an eligible occurrence in another article.
The `new_miss` group requires a shorter literal training match than the
displayed context. The `letters_miss` group requires all three replies to be
alphabetic. Eligibility is decided separately within each screen and group. The
`five_only` subtraction preserves the five-position denominator even when it
removes every witness. The files retain zero denominators.

The groups files count all changed decisions, then distinct contexts, contexts
with multiple changed occurrences and contexts with changes on several articles.
The remaining columns describe the validation sample. `replaced` counts strong
literal overrides. `zero` means no external support in the unscreened view,
`early` means the reply includes End by the displayed horizon, `silent` means
explicit abstention and `author_end` counts End as the actual next position.

## Reproduction

From the repository root, first create the [main comparison](../#reproduction).
Each run uses its own partition. The quick check uses the separate rehearsal
files throughout.

```sh
D=ai/training/prose/joint/alternatives/check
M=ai.training.prose.joint.alternatives.check
sha256sum -c "$D/design.sha256" "$D/sampling.sha256" "$D/before.sha256"
python3 -m unittest "$M.test_replay" "$M.test_distinct"
python3 -m "$M.pilot" build
python3 -m "$M.pilot" compare
python3 -m "$M.summary"
python3 -m "$M.distinct" pilot
python3 -m "$M.distinct" dev
python3 -m "$M.distinct" test
```

The compiled counter requires a C++20 compiler. It reads the released decisions
and writes only its own aggregate results and temporary files under the matching
`check/` directories.
