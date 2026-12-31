# Read one wording against another

Judge each line independently. Each has five tab-separated fields.

1. A code for the response.
2. The requested register. `current` means present-day English prose. `earlier`
   means older formal English, such as a nineteenth-century rendering retaining
   traditional forms of address.
3. A source passage.
4. A given opening in the requested register. A lone dash means no opening.
5. A proposed continuation. A lone dash means an empty continuation.

Join 4 and 5 to obtain the whole proposed text. Compare this with 3. All texts
are lowercased and have spaces around punctuation. Ignore those mechanical
differences. A passage may be one numbered unit in a longer book. It can begin
or end mid-sentence or use pronouns whose antecedents are outside this unit.
Some passages are modern inventions. Judge the text as given. Do not consult a
known passage, book, file or external source.

Give three independent bits, each 1 for yes and 0 for no.

- **Flow**. Could the result stand as fluent English in some register, as a
  fragment if the source is also a fragment? Allow older grammar and diction.
  Reject broken constructions, repetitions due to a bad join, dropped necessary
  material, bad agreement and incompatible grammar across a join. Unusual
  factual content need not disrupt the grammar.
- **Same assertion**. Does the whole result preserve the essential meaning of
  the source, including who does what to whom, the same named people, quantity,
  timing, question or instruction, conditions, obligation and negation? Allow
  close paraphrase, traditional versus modern spellings and conventional
  equivalent references. Reject added claims, dropped assertions, changed
  participants, or connections that need a guess to recover. Awkward wording can
  still convey the same statement unambiguously.
- **Register**. Does the continuation use wording compatible with the requested
  register and the supplied opening? Neutral wording may work in both. Reject
  conspicuous mismatches such as traditional inflections in a contemporary
  passage. A contemporary item in an older rendering is allowed. Judge how it is
  expressed. Ignore grammar and accuracy on this bit unless they leave no
  wording to judge.

When genuinely in doubt use 0. Output only the response code, one tab and three
adjacent digits in that order, one line for each response. Use the original
order. Do not add a header, comments or punctuation.
