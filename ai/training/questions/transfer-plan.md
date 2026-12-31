# Try the complete procedure on other English

The original Tatoeba panels informed the combination in
[construct.py](construct.py). To test it on new writing we now fix that
combination unchanged. We have inspected the source format, eligibility counts
and sample inputs. There are no reference answers yet.

Use the [Brown and Books](../corpus/README.md) test rows, eliminating duplicates
in order across both sources and any row present as an entire normalized
sequence anywhere in Tatoeba. Treat repeated terminal question marks as a single
question mark, which is important for Brown. Use the same 3–20 word eligibility
rules. Include all remaining questions and fill each 160-row sample with
statements ordered by a fixed hash of the source and row index. This
overrepresents questions.

Compare the combined writer with the earlier `again`, the first pass `joint`,
and the first two words exchanged. Require the same dual blind agreement and
exact scoring as before. Use no Brown, Books or PG-19 training counts or
observations. The small Books texts occur in PG-19 so this last restriction
matters. No answers from this comparison will be used to alter the procedures.
