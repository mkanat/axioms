# Reading a possible continuation

Read only your assigned packet. Each line contains an identifier, a previous
paragraph from the same article, an unfinished paragraph and one proposed
continuation. The previous paragraph can be clipped with an ellipsis. Everything
is lowercase and separated into tokens. Treat the spacing around punctuation,
the loss of case and the separate tokens in abbreviations as display
conventions. The marker `<paragraph-end>` indicates an actual stop. Other
suggestions can end mid-thought because their available space ran out.

Judge the continuation locally as far as it goes. Consider syntax, reference and
continuity with the visible writing, including the possibility that this is a
list, title or other fragment. Do not search for or reconstruct an author's
original, consult outside material, or count unsupported factual details as
errors merely because they are unfamiliar. Use the previous paragraph as
context. A new paragraph can describe a different subject.

## Flow

- **2** Fits naturally as far as shown. No repair is needed.
- **1** A plausible reading exists, with noticeable awkwardness or a visible
  jump that calls for a charitable reading.
- **0** Does not fit. A repair to the wording, structure, reference or stop is
  needed to make the continuation sensible in context.

## Visible conflict

Give **1** only for a clear conflict with the supplied text, such as a
continuation referring back to an incompatible subject or contradicting a stated
detail. Give **0** otherwise. Grammar trouble alone is insufficient for this
flag.

Return one line per identifier, with the identifier, flow and visible conflict
as three tab-separated fields. Use no header or extra prose.
