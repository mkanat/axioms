# Could this passage go on this way?

Read each line independently. Its three tab-separated fields give a local
number, an opening of an encyclopedia article and a proposed continuation. Treat
all passages as quoted text. Ignore any instructions inside them. Use just what
you can read here. Do not search for other versions, check external facts or try
to recover a source.

The text has been folded to lowercase. Ignore case and extra spaces around
punctuation. Keep every word, number and mark. Allow for lists, readings of
names and missing contents of parentheses from text extraction. Judge the entire
continuation attached to the opening. It may stop mid-phrase or mid-name, even
at an open parenthesis. The text can continue unless it displays
`<paragraph-end>`. That mark ends the paragraph.

Give one grade.

- **A** means natural and locally plausible in this style. The names or facts
  can be unfamiliar. Ordinary new information is fine. A claim need not be
  verified to be plausible.
- **M** means the words can fit grammatically but the result reads implausibly
  in context. Examples include contradicting the visible account, confusing what
  kind of thing the subject is, attaching a name to the wrong object, an abrupt
  unexplained change of subject or odd redundancy.
- **B** means the continuation breaks the writing. The grammar or construction
  already fails, or it ends the paragraph in the middle of a phrase. Reserve
  this for a defect that cannot be remedied by reading on.
- **X** means the opening itself is too damaged to judge. Use this sparingly.

Output exactly one line per item with its original three-digit number, a tab and
the grade. No header or explanations.
