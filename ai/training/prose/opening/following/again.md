# What does the restarted opening rule use?

After seeing the [continuation results](README.md) on development and the
[case of Riachuelo](examples.md), we want to distinguish two ways a second
application of the same rule could help. The writer could find longer separated
matches and choose a literal continuation. Or it could actually propose X a
second time in the output. We count this without changing a decision. The only
new step is to read the recorded votes behind `again`.

Use the primary view, where all initial six positions have been supplied, and X
has been completed if it continued past six. Keep nonterminal cases and report
whole chains with room for at least six more ordinary positions, just as before.
Divide the decisions into no switch, switch without a return, and switch using
the opening Collection again. A second return can use a narrower, identical or
wider opening. Count each of these. Count the exact chain from each of the
original restart and continuing alternatives. The reference never supplies the
prefix of a restarted writer.

Where both returns use exactly the same opening X, ask how often the second one
fits in the second six positions. For those complete placements compare

- X present in the author's later six at the proposed offset, regardless of the
  accuracy of the generated prefix,
- that result **and** a correct generated first block,
- X instead placed immediately, advanced one position modulo the available
  starts, or taken from one position later in the original opening, each
  requiring the correct first block,
- X placed at the same offset as the first return, on cases where the original
  offset is a possible start for the entire X in six positions.

Also require that the prefix actually shown to the restarted writer contain X
exactly twice, so an additional occurrence must be at least the third.
Overlapping occurrences count. This is a subset of complete same-width
proposals. Show actual chain gains and losses against a restarted literal vote
both overall and when the additional six have been generated with the same-width
return. This analysis is descriptive. The Riachuelo example was selected because
that restart worked.
