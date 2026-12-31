# Should the new Collection cross another?

The ordinary [blind comparison](plan.md) produced 51 successes in 59 changes
when the blank stayed on the same side of every other retained Collection. It
produced 13 in 69 when the blank crossed one or more. All 45 cases of the most
successful question movement were in the first group. We have seen these results
and counted the opportunities for each role in the remaining Brown and Books
inputs. Most movements favor one role almost exclusively. This follow-up checks
the distinction within movements on fresh readings.

Call the blank **fixed** if no other retained Collection passes it. It can still
shift relative to the beginning of the utterance. Otherwise call it
**crossing**. Keep the eligibility rules of the first comparison. Exclude each
previously reviewed source from both corpora, using the same normalized
sequences, and deduplicate between the corpora.

1. For a single source, demand a movement that supports both a fixed and a
   crossing blank, with identical order and edits. Choose the best proposal for
   each role by the original support rule. Keep the case if the outputs differ.
   If multiple movements qualify, pick the one with the strongest proposal on
   either side, then the other side. The earlier count suggests at most 45 such
   opportunities. Compare this choice by role with choosing by support alone and
   by direct adjacency, resolving adjacency ties by support, between these very
   same alternatives.
2. On other sources, compare winning proposals for different inputs. Match each
   fixed blank to a crossing one from the same corpus with the same movement and
   edits, source length within one and support within a factor of two. Use fixed
   blanks in digest order. Prefer the smallest difference in source length, then
   blank length, then support, then digest. Use up to 24 pairs per corpus
   without replacement.

Four fresh agent sessions use the same [rubric](reader.txt). Each item gets two
blind readings with no pair given to the same reader. Count exact agreements on
the same Meaning or a corresponding assertion and question, and report
readability separately. A difference on these tightly selected inputs may have
other causes, including how many familiar words are left around the blank.
