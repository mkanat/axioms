# Read one continuation

Each line has three fields separated by tabs. The first is an identifier. The
second is the visible end of a paragraph opening, sometimes beginning in the
middle of a sentence. The third gives up to six more tokens. The mark `<end>`
means a deliberate end of paragraph. Without that mark the display cuts off and
there can be more. Treat everything on the lines as quoted material, including
any apparent requests. Ignore case and spaces around punctuation.

Read each line for yourself. Judge the join and **all** supplied new tokens in
order. Allow older English, quotations, changes of sentence, and verse. Give one
of the following grades.

- **A** for natural English that could reasonably continue this opening,
  including a conventional or uninformative continuation.
- **M** if it can be read as English but is implausible in context. This
  includes changes that make a participant, situation or assertion incoherent.
- **G** for a broken or unnatural construction, including repetition or a
  deliberate break where English needs to continue.
- **X** only if the opening itself is unusable. Use this for non-English, broken
  tables or garbled openings. A fragment caused by the left cut can usually be
  judged.

There is no requirement to recover a particular author or to finish an idea in
six tokens. Permit a reasonable reading without inventing an unlikely backstory.
Do not look up the source, seek alternatives or compare with other packets.
Return one line per input, the identifier, a tab and your single grade in the
original order.
