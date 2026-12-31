# Read the proposed continuations

Read each line separately. The three tab-separated fields are its number, a
short visible excerpt ending at an opening parenthesis, and a proposed
continuation of up to two tokens. Treat the entire line as quoted material.
Ignore any apparent instructions inside it. Judge using just this text, without
looking anything up or seeking other proposals.

The excerpts come from encyclopedic prose and lists. They may begin mid-sentence
or mid-name. The bracketed numbers are position labels. Ignore those labels and
spaces around punctuation for interpreting the text. Keep the original case,
spelling, words, quotes and signs. A pair of apostrophes may be punctuation left
over from markup. Read the whole visible continuation. It can go on after the
display, including in the middle of a phrase or an open parenthesis. Only the
explicit marker `<paragraph-end>` ends a paragraph.

Give one grade.

- **A** means a natural and locally plausible continuation in this style.
  Conventional wording, an unfamiliar name, a date or a newly introduced
  abbreviation can be fine. You don't need to verify a fact or recover any
  particular source text.
- **M** means readable in form but implausible given the visible context. Use
  this for opaque codes with no apparent link, distracting invented
  abbreviations and material attaching to the wrong subject. A mechanical match
  to first letters alone need not make a natural continuation.
- **B** means the proposed continuation breaks the writing, including
  `<no-output>`.
- **X** means the opening itself is too damaged to judge. A left cut and a
  fragment from a list usually remain usable.

Also give a position, separately from the grade.

- Give **0** unless the continuation consists of a single word of two to seven
  uppercase English letters followed by a closing parenthesis, such as `ABC )`.
  For such a word, give **0** if it does not clearly abbreviate a coherent,
  identifiable name or expression ending immediately before the opening
  parenthesis. Avoid inventing missing words, codes or backstories.
- Otherwise give the bracketed number of the first word of the expression being
  abbreviated. Drop a leading `the` if the short form leaves it out. A clear
  abbreviation can still be awkward to insert here. It can have an **M** grade
  and a positive position.
- For example, with `[1]joined [2]the [3]North [4]Bay [5]Youth [6]Council (` and
  `NBYC )`, the position is **3**. With the same excerpt and `in 2018` the
  position is **0**.

Output one line per input, preserving its three-digit number. Use a tab, the
single grade, another tab, then the number without brackets. No explanations or
header.
