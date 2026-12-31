# Additional pairs

The user asked for independent agents. Work alone, reading only this file, the
Choice instructions in the adjacent authors.md and the file you are writing. Do
not look at other texts, data, papers, tools that produce writing or previous
answers. Use no external sources or other agents. No git operations.

Write one assigned file under ai/training/prose/prompts/material/more/ in the
Choice format, 12 fresh pairs. These are additional to a previously frozen set.
Please use these constraints throughout.

- The two passages must have identical length in tokens, counting each piece of
  punctuation as a position. Each of their final three positions must match
  between the two passages. At least one earlier word must change. Keep each
  pair to one line. Avoid abbreviations and contractions.
- The intended next words have different spellings. Both must be ordinary single
  words spelled entirely with letters. Neither can occur in either prompt. A
  different continuation beyond the first word is fine.
- Write for ordinary readers. The better of those two next words should be clear
  in isolation, without seeing the other prompt. Vary which of two likely next
  words comes first in the list of columns. Do not rely on encyclopedic trivia.
  Use enough information to make the choice fair.
- In a swap, change just two different words of the prompt by exchanging their
  places. Nothing else can change. In a one-word edit, change just one word.
- Vary the length of text between the edited words and where the prompt stops.
  Include a mix of short and longer stretches of identical wording.
- Keep all 12 answer pairs distinct within your file. Avoid canned phrases or
  stereotyped settings. Your specific assignment is conveyed separately.
- Use plain UTF-8 with literal tabs between fields and one newline per line. No
  trailing whitespace. No colons, semicolons or instructional contrast
  constructions in the text.

Verify the formatting and constraints with your own code or by eye. Only your
assigned TSV may be written. Send a short completion note.
