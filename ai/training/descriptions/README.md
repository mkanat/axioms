# Saying the same thing in more or fewer words

A [paragraph and a short description](../corpus/descriptions/) can each serve as
a sentence in the sense of [Similarity from Symbols](../../symbols.md). Both
have a Start and an End. They can use the same Masses in a different order,
express related Meanings with different Masses or say different things. The
English Wikipedia release supplies the two rows from the same article and
revision. It gives us no correspondence between individual positions.

For instance, an article about a
[cavalry regiment](https://en.wikipedia.org/w/index.php?oldid=1272103204)
mentions the regiment before the army. Its short description puts the army
first. Moving two Collections would suffice. How often would it work to delete
words, move Collections and nothing more? In development, the first paragraph
alone could supply at most **49.54%** of the exact descriptions, even allowing
any number of moves and repeated positions. The
[copying check](../corpus/descriptions/bounds.md) uses the actual answers to
establish this limit.

## What the different writers see

Each receives fewer clues than a reader who can inspect both rows. The questions
differ, so an exact answer rate for one need not apply to another.

| Question                                               | Supplied information about the new article                                                  | Writer's task                                                   |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| [Which order?](order/plan.md)                          | All short words in alphabetical order and their first and last occurrences in the paragraph | Restore the complete short order                                |
| [What is missing?](order/delete/plan.md)               | All but one short word in alphabetical order and the paragraph                              | Find the missing word and restore the complete order            |
| [What should come next?](write/plan.md)                | The paragraph and an opening of the description                                             | Write the rest, including deciding when to stop                 |
| [How would you describe this?](write/decisions.md)     | Only the paragraph                                                                          | Write a complete description from Start through End             |
| [Can a change of wording help?](meaning/write/plan.md) | A paragraph, with some tasks supplying a description prefix                                 | Use earlier inferred correspondences to write in a new position |
| [Can a short answer expand?](expand/plan.md)           | A description, with zero, two or eight words of the paragraph                               | Write positions of the longer row, or stop sooner               |

The source has 6,263,048 complete training pairs after protecting shared entity
identifiers and removing embedded styles. The writers can observe paired
examples, word order and punctuation. They have no article identities, titles as
separate fields, dictionaries or labelled grammatical roles. We fold case. Each
study says which observations it uses and what it holds aside. The
[preparation and attribution guide](../corpus/descriptions/) also gives the
original sources and the number of articles with only one row present.

## Follow a change

- [Find correspondences](meaning/discovery.md) by changing origins across
  observations. Ask
  [which discoveries required a new origin](meaning/lineage/plan.md) and whether
  [the words retain a Meaning](meaning/checks/).
- [Move a Mass](checks/move/plan.md) on one side and check which other positions
  change.
  [Match two articles with the very same words](order/plan.md#same-words-two-sources)
  to isolate order. [Vary the origins](order/delete/changes.md) when a word has
  to be supplied.
- [Let a move expose another move](write/again/plan.md),
  [change the writing direction](write/direction/plan.md),
  [consult additional examples](write/breadth/plan.md) or
  [use the writer's own opening](checks/resume/plan.md).
- [Exchange the short rows while holding a prose opening fixed](expand/methods.md).
  Also [supply invented names](expand/panel.md) and ask whether a new sentence
  says something supported by the description.

## Check the answers

A frequent description can accurately describe many subjects. Conversely a good
answer can miss a recorded wording. [Exact checks](checks/plan.md) separate
repeated and unfamiliar text, and [blind readings](checks/reading/plan.md) ask
about accuracy of alternatives. The [candidate check](write/support/plan.md)
asks whether a writer ever saw the right possibility. The
[direct verification](write/verify/) and [expansion replay](expand/replay/)
reconstruct decisions independently. Consult the individual plans for
development choices, controls and narrower questions. The paper motivates the
observations. The rules for using them in these experiments are choices to test.
