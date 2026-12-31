# Does the writer need to recognize the candidate?

Of 54,082 development requests with distinct short spellings, only 200 required
a word that never appeared in any teaching short row. Only 115 of these even
contained that word in the paragraph. The [spelling check](../words.md) has few
chances to distinguish different uses of Mobility on an unfamiliar spelling.

This is a separate **development-only** control, chosen after seeing those
counts and the [matched comparison](../reserve.md). Keep the 5,010,254 original
teaching pairs and all [omission questions](../plan.md). Keep every writer
decision rule unchanged. This control has no role in choosing the shared test
questions or writers.

## Replace every other Mass

The visible words in the short multiset can serve as origins. Leave every one of
their occurrences in the paragraph untouched. Replace every **other** paragraph
spelling with a different symbol absent from teaching. Give repeated spellings
the same symbol in each paragraph. Include punctuation. Use names of the form
§000000 by ascending alphabetical rank within the paragraph. Run a second
comparison reversing that rank. The symbols are local to each question. We reuse
their names across questions. They cannot match any teaching Mass and the
proposer never uses other questions as observations. Rank can affect the
alphabetical resolution of ties. This naming does not preserve rank relative to
retained words. The second comparison reverses rank among aliases only.

Do this without looking at the omitted word or its position. Send only the
original supplied words, the changed paragraph and the same training projection
to the [first writer](../propose.cpp). A selected alias is a request to copy
that position. Only **after** the selection translate the answer back into its
original spelling. A selected literal teaching word stays unchanged even if it
would have been an alias in the paragraph. The [second writer](../../write.cpp)
receives the restored multiset and the ordinary paragraph endpoints, so it can
still recognize all the words. We test recognition of proposed **fillings** only
at the first step.

## Counts and checks

Compare each rule with its unchanged original on exactly the same questions.
Count passes as misses. The main comparison is over all pages with distinct
short Masses. Give both correct spellings and complete rows. Separate correct
choices of aliases from ordinary spelling choices. Contrast the broader signed
displacements with reflected, unsigned and pooled evidence, as well as signed
displacements requiring the same remaining multiset and the literal controls.
Keep the additional earlier rules and their failures. Include counts for novel
complete multisets, for presence and absence of the actual missing word and for
repeated short spellings separately.

Two checks distinguish preservation of evidence from predictive success.

- The first two priorities of the broader displacement decision depend on
  positions and origins. Their best values must therefore stay fixed, including
  ties broken later by lexical evidence. The allowed signed positions must also
  stay fixed. The purely literal rule uses the supplied multiset alone and must
  give identical decisions.
- On pages with no training row leaving the supplied multiset, the broader
  displacement decision has no literal spelling evidence even in its original
  form. It must recover the same candidate after translation in every untied
  case. A high agreement rate on these pages is expected from the design. Report
  correctness separately, including the cases where it is wrong both times.

The experiment can show what survives losing access to names. The writer still
has the complete list of supplied Masses, all their placements and the number of
positions to fill. It can count repetitions. This does not simulate reading an
unknown language or choosing which parts of an article to describe.
