# Frozen comparison plan

Use the existing [Tatoeba split](../../corpus/tatoeba.md) and
[dictionary index](../../corpus/entries/README.md). Both resources have seen
extensive prior use including
[this study](../../lexicon/observations/README.md). No access to test scores or
dictionary labels for this design. No retuning. Only case-folded training text
supplies the decisions. Split train by parity of group ID into A and B. Keep
alphabetic Masses occurring at least 512 times in train with at least 160 uses
in each half. Take the first 160 uses per half, keeping row and offset distinct.
Compare all ordered pairs.

Use every signed nonzero offset within radius two. For each of the four, count
how often y occupies that position from x. Also compare positions of x and y by
multiset intersection of aligned witnesses, both at each single offset and at
all six pairs of offsets (same occurrence). Add two pooled questions summing the
four direct counts or the four singleton intersections. These 16 questions
supply comparison rows in A and B. Use B as the prediction source throughout.

Within train frequency octaves, sort by count then spelling, pair neighbors
without replacement, drop leftovers. For every origin compare all such pairs
omitting itself. Use even-index pairs to compare the questions themselves,
odd-index pairs to check predictions. Rank questions per origin by number of
agreements across halves minus disagreements (ties contribute zero) on the even
pairs. Compare four ways of answering.

- Most self-repeating question, without specifying a target.
- Equal vote of all questions and equal vote restricted to questions agreeing
  across halves on that triple.
- Manually specified question, using its own B row.
- Given a target, use the other question with greatest signed agreement between
  its A row and the target's B row. This withholds the direct route and tests
  whether other comparisons are useful. Break selection ties by fixed
  enumeration order.

Check predictions against positions from the first 32 occurrences in test.
Require full exposure for all three Masses. Targets are direct +1, shared +1,
and shared (-1,+1). Report decisive test comparisons, wins/losses/ties, paired
changes and conflicts. Separately tabulate triples with both direct and joint
test decisions and both manual predictions decisive. Include raw train frequency
as a baseline. Test observations measure recurrent use, without establishing
descriptions or semantic interchangeability.

After saving the positional evidence and question choices, audit the same odd
pairs for an unmarked synonym link to just one alternative in either direction,
then analogously antonyms. Compare the same rules, including a stricter subset
with candidate counts within 10 percent. As a separate check contrast
synonym-only and antonym-only partners directly at each anchor, using the
closest count ratio and reporting the subset within a factor of two. Labels can
refer to different senses. Unlisted alternatives are unresolved. This audit
never supplies the targets used for selecting questions. Report the results even
if the strict subset is sparse.
