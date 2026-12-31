# Which word did the editor choose?

Read the tokenized English excerpts. Each has exactly two marked terms, shown as
`[[first]]` and `[[second]]` in their original places. For those two terms
alone, decide which spelling or word the editor reports using, or explicitly
directs the reader to substitute, **in a change between those terms**.

- F when the first marked word replaces the second.
- S when the second replaces the first.
- N when there is no such instruction or report. Examples include two names in a
  list, either spelling explicitly retained, no correction made or two entirely
  separate changes. Use N even if one spelling looks better.
- U when there might be a correction but you cannot tell, including a truncated
  or unintelligible snippet or uncertain direction.

A clear report of the before and after terms counts. An explicit erratum or
command to read one for the other counts even when it is unclear whether the
book complied. An unsupported guess about which spelling _should_ have been
printed earns U. Judge the excerpt, without looking up the book or the
experiment. Preserve the displayed order. Return one uppercase code per line of
input, ignoring the line numbers. Spaces and line breaks may separate the codes.
