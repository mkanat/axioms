# Do the gains persist through six choices?

Use all fixed open cuts and the full training source from
[the one-step plan](../plan.md). The WikiText one-step results are known. Keep
up to six positions hidden in each earlier paragraph, starting at the cut.
Include a paragraph end among the six if it falls in range. No guessed Mass
enters those histories.

Move the origin through each **constructed** continuation. Compare training
alone, Document and Document with shuffled earlier paragraphs. At each move
choose the most frequent Mass at the strongest observed set of left origins. The
document wins equal alignment strength. Prefer the earliest observed witness
when counts tie. Emit up to six Masses, stopping at a paragraph end or when no
witness is available. Feed a guess back as a visible origin only within that
continuation. Record repeated decision states, which imply a cycle because both
the evidence and the tie rule stay fixed.

At each horizon of 1, 2, 3 and 6 positions, report exact prefix recovery among
prompts with that many reference positions available, including the end. Also
give credit averaged over all ways to break ties uniformly at each move. For
this second score only branches still matching every reference position can earn
credit. Multiply their surviving shares exactly. Report paired document gains
and losses. Evaluate literal recovery and cycling separately. A mismatch may
still be a plausible continuation.
