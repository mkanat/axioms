# From observed positions to new constructions

This is a study of [Similarity from Symbols](../../../symbols.md) on the
[ZL3b material](../README.md). We already know the
[exchange pilot](../grammar.md) and the reproduction result. We have seen some
examples, distribution by quire, and the results of splitting uncertain spaces
both ways. The manuscript is finite. A previously unexamined task on these rows
is possible, a claim of an untouched second manuscript is not.

## What to withhold

Use all 4,130 P loci. Keep rows intact. Keep the folio split of the pilot, with
f85, f86 and fRos assigned together to the fold of f85. Predict each fold from
the other four. Labels and other non-P loci contribute no training facts.
Primary reading splits uncertain spaces. Repeat on the joined reading. As a
geographic stress test leave out each of the two largest running-text quires (M,
T) in turn, with spaces split. Spellings and positions come from the text alone.
The split and diagnostic tags must never supply productions.

Code for free construction must take **training rows alone**. Save the lists and
digests before looking up hits. Make ordering deterministic. Mark any changes
after inspecting hits. Count types once per held-out group. Several occurrences
of a type, different ways of deriving it and alternate binary groupings must not
multiply a hit. Keep per-group results. There is dependence across folds through
their overlapping training sets.

## Writing without a prompt

1. Split a Collection into two nonempty parts at every cut in a word and at the
   space within a word pair. Store observed joins. Given `L b`, `a b`, `a R`,
   propose `L R`. These are two parts occupying the same slot relative to a
   third, followed by reuse in another slot. Count distinct supporting joins
   `a b`, separately from how often L and R occur at their respective edges.
   Compare against the edge totals and the product of the two numbers of
   different partners. Use the same inventory for the latter comparison. Also
   test requiring observed positions of the parts inside the proposed
   construction. Use Start and End with the letters in a word. On two words use
   the [pilot](../grammar.md) boundary of up to two letters each way.
2. Use the results as Collections. Align adjacent pairs on a shared word and
   join them into a triple. Separate joins of two observed pairs from those that
   require one or two proposed pairs. Test requiring the outer words at distance
   two. Compare with using frequent parts alone. Try placing new words in new
   pairs as a separate case.
3. Generate whole rows with Start, End and the lengths seen in training. Compare
   direct word links with adding proposed links. Also ask whether each withheld
   row is even reachable before selecting a finite number. Count the size of the
   licensed space. Separate consumption of a supplied word inventory from
   writing with no information about the particular row.

Count exact matches at 100, 1,000 and 10,000 unique proposals per group and
rule, or exhaustion. Primary comparison at 1,000. Report both number proposed
and number confirmed. A word, pair or triple must be absent as a contiguous unit
anywhere in training. Count row hits only at both boundaries and with at least
three words. Separate rows that occurred as internal training windows. Keep
short lines distinct from longer ones. Count the full held-out target inventory,
including forms impossible to propose. An unconfirmed proposal has unknown
acceptability. Compare word order with controls permuting words within the same
line. Under this control a word inventory alone is unchanged.

## Reciprocal uses of position

- Given all words of a line, try to put them in order. Compare words against
  their component positions on the same cases. Use an exact search at least for
  short lines, count ties, and report how much of the line was given. Check
  fixed endpoints separately. A supplied bag is a strong hint.
- Discover recurring changes of spelling across different hosts. Can a change
  predict what goes next to the word in a different host? Can the surroundings
  pick which member of the pair goes in which slot? Exchange the two forms while
  keeping their counts and the two surroundings fixed. Exclude the tested forms
  from the evidence for the change. Contrast a shared change with using only the
  visible edge. Check how often the changed part leaves that edge untouched.
  Look explicitly at adding final `y`, suggested before this study.
- Try treating larger intervals as units and aligning them on common outside
  origins. Test whether evidence survives matching the local spelling boundary.
  Keep a trace from generated forms to observed rows. Generated forms may be
  joined, never promoted to independent witnesses.

Record the support, exceptions, alternative explanations and examples of
failure. A recurring position is evidence of observed Mobility. Consistent
placement with a particular neighbor could have several causes. We have no
independent readings to check a proposed Meaning, part of speech or sentence
interpretation. A line is a convenient unit of analysis.
