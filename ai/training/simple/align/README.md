# Finding the same subject in two independent piles of English

Can an opening in Simple English point to the ordinary English article on the
same subject? The two writers might say different things, choose different names
and use different words.

One of the strongest clues the program discovered was the relationship between
`population` and `states`. In one edition a state name might be followed by “.
The population”, in the other by “, United States”. Relative to the state name
those last words both sit at +3. The program found 129 article pairs supporting
this relation, and **128 were about the right subject**. Treating the two words
as interchangeable would give a very different answer.

The [worked examples](worked.md) follow that observation back to the actual
pages and show a new origin, `racing` ↔ `race`, supplying the evidence that
admitted `motor` ↔ `auto`. These are concrete tests of the
[paper's](../../../symbols.md) proposal that earlier alignments can reveal new
ones.

## What the program receives

Use the two
[November 2023 English Wikipedia editions](../../corpus/simple/README.md).
Retain up to 96 original positions in each opening, punctuation included.
Shuffle the two editions independently. The first search sees only the two piles
of positions. The page titles, authors' links, page identifiers and item
evidence used to construct the corpus are absent from its input. The paragraphs
themselves often repeat the title. The main inventory has a counterpart for
every page. We also [add over five million alternatives](open/README.md) and
deliberately remove some answers.

Both editions discuss the same subject in each reference pair according to a
unique shared Wikidata item. The [pairing evidence](../../corpus/simple/plan.md)
is later than the texts. It can reflect intervening page moves or mergers. We
report separately on subjects where the two original titles match exactly and
subjects where they differ. Both groups always competed in the same search.

Each exact word or adjacent pair of words occurring in one through 64 openings
of **each** edition can supply an origin. Consider every candidate sharing one.
Prefer the greatest number of such agreements, then the rarest shared origin. At
a tie compare how many distinct words can line up at one displacement, using
their first occurrences, then how many different words the two openings share.
Repeat the entire search in reverse. Does each of two openings pick the other
uniquely?

The **visible** experiment uses every spelling with a letter or digit, folding
case. The **hidden** experiment keeps only lowercase alphabetic words. It
additionally removes the first four positions and all occurrences of their
spellings. Omission preserves distances. This cuts out many names and numbers.
It can still leave a place name in lowercase and it can remove ordinary words
that would have helped.

## What counts as learning?

| Question                                             | Evidence                                                                                                                                      |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Can exact Masses find a second account?              | [The original plan](plan.md), [fourteen direct votes](direct.md), [allowing all common words](unrestricted.md)                                |
| Can position help when the very same words match?    | [Controlled comparisons](positions.md) with the same intersections of distinct spellings                                                      |
| Can the right subject win against an exact namesake? | [Two-way rivals](rivals.md), [placement controls](cases.md), [equal lengths](rival_length.md)                                                 |
| Can an automatic pairing teach a new pairing?        | [Global substitutions](exchange.md), [additional agreements](addition.md), [another origin](worked.md)                                        |
| What remains without a single shared spelling?       | [Disjoint vocabularies](disjoint.md), [comparing actual and unrelated pairs](coincidence.md), [the particular contributions](contributors.md) |
| Can repeated two-way choices help?                   | [Free endpoints](reciprocal.md), [several perspectives](sequence.md), [removing accepted rows](remainder.md)                                  |
| What can we write with recovered pairings?           | The [interval experiment](../mobility/plan.md) and [continuation experiment](../write/design.md) use the exported training pairs.             |

Agreement of editorial item identifiers checks the subject of a page. An
identified subject may admit several opinions, multiple descriptions, outdated
facts and even conflicting numerical claims. Neither the identity of a page nor
the existence of matching positions establishes that an individual word has the
same Meaning in two places.

## Reproduction and development

The [training and development observations](pilot.md) explain why we added the
controls. The [guide](guide.md) includes small offline tests and all corpus
commands. The [independent replay](checks/README.md) reconstructs the original
projections, counts and choices. The [mask checks](checks/suffix/README.md)
separate the removal of opening positions from the effects of removing their
later spellings. The [table index](results/README.md) links the full counts.
