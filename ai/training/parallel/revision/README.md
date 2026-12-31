# Changing an ending when the evidence changes

Suppose we are partway through `Build Rosa's stool from`. We have read that Rosa
chose ash, asked for white cedar and wants green legs. The rest of the prompt
shows orders for two other people. If we replace `The shop made the switch.`
with `The shop refused to switch.`, can we produce the two different endings?

> white cedar with green legs.
>
> ash with green legs.

There is no answer menu and no desired length supplied to the writer. It can get
two competing endings by aligning earlier orders to the requested one. That
leaves a question of **which earlier order to follow**. This study builds on
[Similarity from Symbols](../../../symbols.md), especially changing the origin,
aligning Collections and using a correspondence to discover another one. It
starts from a failure to update conclusions in
[combining facts](../composition.md).

## What worked

- **Repeated wording.** Matching complete observations inside larger examples
  produced both exact continuations in 14 of 16 cases after changing the
  analysis unit. On [32 new cases](later/README.md) designed to test that rule,
  it succeeded on all 32. Counting shared words in the same blocks solved 20.
  Changing who gets what and keeping a second detail intact was possible even
  when the entire ending occurred nowhere earlier in the prompt.
- **Different wording.** The same rule got **zero** of those 32 pairs when one
  decision word changed to each of two new wordings. Comparing the words'
  positions around other words in PG-19 recovered 16 pairs. On a
  [separate test of 96 contrasts](contrast/README.md), keeping the signs of
  those positions solved 39 pairs and pooling both signs solved 44. Observed
  Mobility alone can confuse opposites.
- **Distinctive positions.** Take two earlier words and find the positions
  observed only for one of them. What fraction can the new word also occupy? On
  [120 fresh contrasts](confirm/README.md) that question gave both exact reports
  in **81 pairs** against 63 from pooled immediate neighbors. It still gave the
  same answer twice in 39 pairs. On the 32 reworded decisions it solved only 13.
- **Same word in different contexts.** Keep the word fixed, as in `river bank`
  and `savings bank`. Given
  [two descriptions in earlier reports](context/README.md), group the book
  observations of `bank` by nearby descriptive words. Look for `river` or
  `savings` within these groups. With the changing clue marked, this solved 66
  of 96 fresh pairs, or 76 after using direct evidence from the clue to break
  ties. Without marking which other word mattered, it solved 45.
- **Another way to supply Meaning.** Give two versions of a short exchange in
  which one has to work out who corresponds to whom. With that additional
  evidence the writer got 30 of the 32 reworded pairs right. Throwing away which
  side the names appeared on gave zero. Supplying the same facts as one
  [unmarked stream of text](later/README.md) gave 28 pairs. This is a controlled
  way to _supply_ an equivalence. It includes the needed clues deliberately.
- **Actual books.** In [editorial notices](errata/README.md), an entire phrase
  such as `changed from` could transfer a decision about which spelling appears
  elsewhere in a book. The second spelling was often the one in use. Some
  phrases went the other way. Blind checks found both false detections and
  differences between the correction intended and the spelling found. A
  [separate open test](errata/open/README.md) recovered the next token on 6,773
  of 9,776 openings with strong directional evidence and 61 of 8,225 entire
  endings containing at least two distinct words.

The strongest limitation appears in less parallel stories. Neither version of
the procedure could even offer both requested endings for **any** of the 16
narrative pairs in the first panel. The original correction problem also remains
open. These methods transfer a demonstrated distinction to a new case with
similar structure. They have no general rule that establishes whether a later
assertion is true, or what a word such as `instead` does.

## What a pair measures

An agent writes two versions with an identical unfinished reporting sentence.
Earlier cases demonstrate opposite outcomes. The last case contains both the
initial and proposed alternatives. An approval makes one correct, a refusal or
apparent change makes the other correct. A decision to always select either
alternative can get half the individual cases in an ideal test of selection. It
can never pass the pair.

The program receives **one version at a time**. An answer must match every word
and punctuation mark to the end of the requested record, with case preserved.
Spaces are ignored by [tokenization](../align.py). In an individual score, a tie
of `n` distinct endings earns `1/n` when the answer is among them, zero
otherwise. A pair passes only when **both** outputs are singletons and both
match. "Available" counts correct endings among the generated alternatives
before choosing. The paired availability ceiling assumes perfect selection.
These are exact reproduction tests with one author-specified target per prompt.
There are other reasonable ways to finish some of the stories.

We prepared [a plan](plan.md) and [writer instructions](authors.md) and saved
[digests](before.sha256) before looking at the fresh material. The authors and
later reviewers were agents of the same model family operating in separate
sessions. They did no inference or training inside these programs. These are
small, clustered tests. Reversing a demonstration or changing one word does not
make a new independent story.

## Controlled records

In [designed.py](designed.py), two people have complete reports, a third needs a
report and a fourth has an unrelated case. Switch the decisions for the latter
two. The entire inventory of words is unchanged. There are 64 configurations,
varying report order, which report shows a change, order of choices, unequal
phrase lengths, use of an alias and whether a decision requires distinguishing
`The proposal for Elm defeated the objection.` from
`The objection for Elm defeated the proposal.` These are 64 arrangements of one
design.

For the original `twice` comparison, [compose.py](../compose.py) takes the best
earlier visible matches. It finds changes between aligned words, uses those as
origins in other records, and transfers newly discovered changes, twice. Each
result is a proposal. In [choose.py](choose.py) we leave all those proposals
intact and try to select among them. For the transfer `Iris` to `Sela` we can
ask what appears at the same signed offsets from each name elsewhere. Matching
observations count up to the smaller number of occurrences. On a tie, do this
again for inferred changes such as `Birch` to `Elm`. All equally preferred
proposals vote. The first new rule was this signed count.

| Selection among the same proposals                   | Pairs out of 64 |
| ---------------------------------------------------- | --------------: |
| All equal (`twice`), or first                        |               0 |
| Signed positions from the initial origins            |              16 |
| Also use the next set of origins on ties             |              32 |
| Also use the next origins, ignoring order            |              16 |
| Keep side alone                                      |              40 |
| Match whole ordered records from the initial origins |              32 |
| Whole records through the next origins               |              64 |
| Whole records through the next origins, order erased |              32 |

We added whole-record comparisons after seeing failures on the controlled cases.
For `whole`, both sides of an origin must match together as a single Collection.
In the second round exclude records mentioning the first set of origins.
Otherwise a disagreement that suggested a change may be counted as independent
support for it.

Reversing the relationship between decisions and answers in the completed
reports left these paired scores unchanged. [Checks](test_choose.py) also
preserve the solution under arbitrary one-to-one renaming and verify that
deleting the rulings leaves the method tied. The program can learn the opposite
convention from the same words. These successes depend on how the records are
drawn.

## First independent requests

Each of six fresh authors supplied eight pairs. In each file, half the first
demonstrations show an actual change. All 96 prompts were retained. Half the
pairs put the outcome and final report in a single `|`-delimited record, so only
the unfinished sentence was fixed in those pairs. No complete target appears as
an earlier answer. Each condition has two sets of prompts, repeated wording
([A](exact_a.tsv), [B](exact_b.tsv)), new wording ([A](wording_a.tsv),
[B](wording_b.tsv)) and freer stories ([A](story_a.tsv), [B](story_b.tsv)).

| Rule                                 | Individual credit out of 96 | Pairs out of 48 |
| ------------------------------------ | --------------------------: | --------------: |
| Available from `twice`               |                          49 |              18 |
| All equal (`twice`)                  |                       30.17 |               0 |
| First / last among aligned reports   |                     31 / 29 |           0 / 0 |
| Direct signed                        |                       33.67 |               3 |
| Signed, then inferred changes        |                       28.67 |               3 |
| Least signed support first           |                       31.67 |               5 |
| Side alone / ignore order            |               41.67 / 41.67 |         11 / 11 |
| Whole ordered records, also inferred |                       30.17 |               0 |

One earlier round of transfer (`links`) also gave zero pairs. Breaking signed
ties with letter overlap or two-occupant Tatoeba frames, or breaking whole-row
ties with signed counts, gave the same scores as the primary signed rule. Every
successful pair came from the 16 cases with repeated wording. The number of
pairs offering both answers was 13 for repeated, 5 for new wording and 0 for
narrative.

Rosa's order illustrates the problem. The earlier order for Nora has `her` and
`She` in agreement with Rosa's. Eli's has `his` and `He`. The signed count on
Rosa's **refusal** is 16 for Nora's successful switch and 14 for Eli's refusal.
It confidently issues the wrong instruction. Matching a whole record also fails.
Each record leading up to the order here contains three different sentences
about the person, wood, paint, request and response.

## Changing the unit after that test

[blocks.py](blocks.py) splits further at the four common terminal marks already
used in the Brown experiments. Each well-aligned earlier report becomes a
boundary. The intervening observations form a block. Compare each earlier block
with the one ending at the prompt. Align a block plus the visible part of its
report to transfer changes to its ending. For selection, count matching
**complete sentences** in the two blocks. `The shop refused to switch.` can now
match Eli's sentence independently of incidental agreements with Nora's.

| Family    | Available endings / pairs | Exact whole sentence matches, endings / pairs | Shared words, endings / pairs |
| --------- | ------------------------: | --------------------------------------------: | ----------------------------: |
| Repeated  |                   29 / 14 |                                       29 / 14 |                     28.5 / 13 |
| Reworded  |                   32 / 16 |                                        16 / 0 |                        16 / 0 |
| Narrative |                     3 / 0 |                                       1.5 / 0 |                         3 / 0 |

The reworded cases now have all the necessary constructions. They lack a way to
choose between them. On these same requests we explored locating the changing
word by aligning three sentences. Letter order alone gave 23/32 individual
credit and six pairs, compared with 17.5/32 using
[immediate signed neighbors](signals.py) in the books. We then fixed the
[procedure for a new test](later/plan.md) and gave it new reports.

On the original [A](../novel_a.tsv) and [C](../novel_c.tsv) exceptions, the
primary signed rule gave 25/36 on the unchanged requests, 1/36 on exceptions and
one pair. That pair was already solved by `twice`. Only one pair offered both
answers. Regrouping reduced availability to 11/72 and no pairs. The older
prompts seldom show how to handle the exception in parallel examples.

## Reproduce

Run from the repository root with Python 3.12 or later. The digest check,
`--frames` and `signals` comparisons below need the
[Tatoeba frames](../../bridges/README.md) and the latter also needs the
[PG-19 index](../../completion/README.md). The remaining panels have their own
instructions in the linked directories.

```bash
sha256sum --quiet -c ai/training/parallel/revision/before.sha256
python3 -m ai.training.parallel.revision.designed
python3 -m ai.training.parallel.revision.panel --frames
python3 -m ai.training.parallel.revision.regroup
python3 -m ai.training.parallel.revision.signals --corpus pg19
python3 -m unittest ai.training.parallel.revision.test_choose
```

Use `--examples` with `panel` or `regroup` to inspect proposals. In the first
table printed by `panel` the individual columns distinguish keeping the old
choice from adopting the change. In `regroup` the result columns are individual
credit, paired successes, identical answer sets on the two versions and number
of singleton outputs.
