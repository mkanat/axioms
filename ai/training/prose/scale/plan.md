# How much more can a larger collection of English tell us?

In [Alignment by Mass](../../../symbols.md#alignment-by-mass), the paper
suggests that we may need an enormous number of examples to discover the
relative positions of every word. We can vary the number of examples and ask two
different questions of each fixed opening.

- **What placements have we seen?** Suppose the first two words are `the brook`
  and we want `froze`. At what size have we witnessed +1 from `brook`? At what
  size do we also have +2 from `the`? When did we see all three words together?
- **What do we actually write?** A new example can support `froze` and still
  change the choice to `flows`. Fix the procedure for voting on continuations,
  then compare it with itself after an increase. Count gains and losses
  separately on the **same** articles.

These are new samples drawn from the
[2026 English paragraphs](../../corpus/links/) used throughout
[the prose experiments](../files.md). Other studies have informed the writers,
and the partitions are shared. Draw and freeze the scale procedures before
measuring their behavior on the full development and test partitions. The
[small reproduction](reproduce.md) checks the programs, including agreement with
a separate encoding of the text. It does not contribute observations.

## Training

Start with the **7,024,915 training articles** and preserve the original article
and paragraph order. Take two disjoint groups A and B. Independently of content,
begin with about one article in 4,096 on each side and expand to one in 512, 64,
8 and 2, respectively. Retain every observation from the preceding step. The two
halves together give the complete corpus of 3,391,170,214 real positions. Use
that endpoint **once**. Record actual article, paragraph, spelling and token
totals because article lengths vary and these proportions are expectations.

[The rule](shared.py) hashes the ASCII string `scale.prose.train.` followed by
the article's decimal page ID with SHA-256, interpreted as a big-endian unsigned
integer. Of its low twelve bits, the high one chooses A (zero) or B (one) and
the other eleven give a rank between 0 and 2,047. Include an article at
denominator d when its rank is strictly less than 4,096 divided by d. Empty
articles retain their places but cannot give evidence about a position. Two
articles with the same subject or even identical words can occur on different
sides. They remain separate observations. A and B are **disjoint samples**, and
they share the same evaluation questions. They do not give independent repeated
measures of success.

## Openings

Choose one opening uniformly among all visible positions of each nonempty
evaluation article. Earlier paragraphs are supplied in order. Only the words
through the chosen position in the current paragraph are supplied, even if this
leaves just End. Paragraphs are the units for relative positions, and an entire
article supplies additional opportunities for a placement. No answer at one
opening enters another question.

[The selector](draw.py) consults lengths and IDs only. Use the same digest
construction with `cut` in place of `train`, taking the remainder modulo the
number N of real positions in that article. The result r is zero-based when
reading through the article, skipping End markers. Two further draws use the
same procedure with distinct fixed names.

- **Free writing** uses the main opening when the `free` remainder modulo 8
  equals zero. Continue up to 36 positions by realigning on the writer's own
  words, with no access to further author words.
- **More openings per article** use the `dense` remainder modulo 16. When it
  equals zero, take offsets $(r+\lfloor jN/12\rfloor)\bmod N$ for j from 1
  through 11. Omit duplicates and r. This gives up to eleven extra questions,
  evenly spaced across the article. They help inspect uncommon changes. Count
  them separately and keep gains and losses within an article together.

The main sample gives each article one opportunity. On the six-real-position
question we must also require six real positions ahead. This can exclude short
articles disproportionately. Report the next position and the entire reply
through any earlier End on **all** openings. Count an abstention as a miss. The
`clear` check uses paragraphs with neither an exact paragraph match nor any
shared 32-position run anywhere in **full** training. This criterion stays fixed
across all training sizes and is applied after writing.

## Four tests of what the new observations did

1. [Issue the same writers](write/plan.md) on every sample. The primary choices
   are `text_col` for the next position and `text` for six. They use only the
   training text and the supplied preceding text. For the literal One ballot
   also constrain a larger sample to the old matching width. This separates the
   effect of additional votes on the old Collection from the effect of choosing
   a longer Collection.
2. [Count the exact signed displacements](reach/plan.md) for the author and
   writer. Distinguish evidence available only by combining A and B from
   evidence that required just one example. Test the original assignments
   against exchanged continuations at matched openings. New evidence can admit
   both assignments.
3. [Verify the two halves](checks/plan.md) and their pool. With One, the greater
   of two unequal matching widths fixes the full answer. Equal widths expose a
   different question about when the larger corpus can elect a proposal that
   neither half elected. Pay particular attention to the difference between
   electing one whole Collection and electing by column.
4. [Repeat identical training articles](copies/plan.md) as a control for adding
   new observations. This leaves the paragraph-level matrix M unchanged. Ask
   whether the writers still change their answers and whether it matters if each
   copy receives its own identity.

Keep both split reports and the two training sides separate. No amount of
agreement at a placement establishes that its occupants have the same Meaning.
An author's actual next words are one observable target. Many other
continuations can fit. Improvements at the largest size do not supply an
extrapolation to any particular amount of unseen English.
