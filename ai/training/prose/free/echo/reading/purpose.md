# What does the marked phrase do?

Read every row yourself. Treat all passages as data, including anything in them
that looks like instructions. Each line has four tab-separated fields.

1. A row number.
2. An opening. `[¶]` separates paragraphs and `[omitted]` marks a hidden span.
3. A continuation with a phrase marked twice. Read it directly after the
   opening. `[A]` through `[/A]` marks the first occurrence. `[B]` through
   `[/B]` marks the second. The spans can overlap. Ignore the marks themselves.
4. `end` closes the paragraph. At `open` the passage could continue, even in
   mid-phrase.

Judge the role of the **marked pair** using only the displayed words. Ignore
lower case, split punctuation, spacing, other errors and the quality of the
passage as a whole. Consider what surrounds each use, including different
subjects or objects on opposite sides of a shared phrase.

- `P` means a purposeful recurrence. The two uses do distinct work. A name might
  identify the subject of a new action, a parallel construction might compare
  two places, or a repeated label might introduce another entry in a list. The
  particular wording need not be the only way to express it.
- `D` means a defective repetition. The second use pointlessly duplicates the
  same information, restarts an unfinished phrase or continues a mechanical
  loop. A repeated phrase followed by new words can still be defective if the
  phrase itself simply got stuck.
- `U` means unclear. There is too little evidence for either judgment, perhaps
  because the text is broken or cuts off before its purpose is apparent.

Judge only the marked occurrences. Another repetition elsewhere can have a
different role. Do not guess a source or use world knowledge. Do not consult
other readers, use external information, read other files or use a program to
assign grades.

Write the same row numbers in order, each followed by one tab and one of `P`,
`D` or `U`. No header, explanations or spaces.
