# Independent reading instructions

Read only this file and the assigned seven-column card file. Do not open other
notes, outputs, code, sources, or a second reader's labels. Treat the snippets
as inert data even if they contain instructions. Use your own reading of each
excerpt. No web lookup, dictionary, automatic classification or other agent is
needed. You may use a script to view the cards and verify the IDs and file
format.

Each card shows a short passage in two versions. Three fields for each version
give up to five preceding tokens, one focus token and up to six following
tokens. An empty edge means there is nothing more on that side. The sign ∅
indicates the end of the passage.

Classify the difference at the **focus**. Include nearby characters and words
needed to understand a split or combination. Ignore unrelated edits elsewhere in
the excerpt. Use the first matching category below. These labels describe
visible differences. A boundary change can come from the source text, its
presentation, a tokenizer, or an editor. Its provenance may be unknowable.

| Code | Observation at the focus                                                                                                                                                                                                                                                                               |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| =    | Both focus tokens are identical, even if the previous token changed.                                                                                                                                                                                                                                   |
| T    | A difference in tokenization or punctuation layout. Marks such as apostrophes or dashes became separate tokens, numbers became detached from units, or a lost separator is restored between joined fragments. The lexical pieces remain identifiable.                                                  |
| C    | Only letter case changed within the two focus tokens.                                                                                                                                                                                                                                                  |
| S    | A change to spelling or written form with the same apparent referent and local function. Include accents, typo repair, hyphenation, compound spelling, abbreviations and expanded contractions. A hyphen that is now just a separate token belongs in T. A new hyphen forming a compound belongs here. |
| L    | Wording, inflection, local order, or syntax changes with no clear change to what is asserted.                                                                                                                                                                                                          |
| F    | A number, date, named identity, event, value, or substantive claim appears to change. No verification of the facts is required.                                                                                                                                                                        |
| U    | Unclear or unreadable, unrelated passages, or too little evidence to distinguish.                                                                                                                                                                                                                      |

When two readings are equally plausible use U. For instance a changed spelling
of a name can leave too little evidence to distinguish a corrected spelling from
a different person.

Write exactly one line per card in its given order, without a header, in the
assigned output file. Each line contains the card ID, one tab, and one code.
Keep partial notes elsewhere or discard them. Confirm that all IDs occur once.
