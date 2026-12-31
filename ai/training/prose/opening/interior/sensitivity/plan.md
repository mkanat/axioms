# Does one earlier occurrence really change what comes next?

This is a diagnostic added **after inspecting development** in the
[paragraph transfer](../plan.md). It fixes the measurement before test. The
[initial study](../../../../recurrence/interior/README.md) found a successful
reply where the apparent clue `women's` did no work. A real dependence on one
occurrence is a different claim from a gain in matching an author's words. Here
we measure both.

## Intervene on one position

Start with each active tie in the paragraph transfer, including requests near
End. Number the visible positions from zero. In turn replace **one** occurrence
in the trimmed interior J, excluding the first five positions of the paragraph,
by a fresh symbol absent from training and the original prompt. Keep its
position. Each trial starts over with the unaltered prompt.

The opening X, matching ends B and C, and continuous suffix of length W are
protected. The [earlier choice](../../plan.md) therefore remains fixed.

1. All candidate opening widths from one to five still qualify or fail exactly
   as before. Their spelling, alphabetic status and training frequencies are
   unchanged. A competing width can lose a match in its required anchors or
   their extensions. It cannot gain a match to a spelling absent from training.
   The chosen B and C keep all their supporting sites. A stronger rival cannot
   appear.
2. For the chosen opening, let u and v be the two matching extents of P and P′,
   each extended independently up to the opposite required anchor. The total
   available without overlap is `min(u + v, |P|, |P′|)`. Each extent can only
   stay fixed or shrink. Every retained site keeps both extents, by construction
   of J. A rival cannot improve, and the new spelling prevents a new exact
   match. Hence the full retained set and both trims remain fixed.
3. The literal writer keeps all occurrences of its final W positions. No longer
   match is created. The precedence between this writer and the alignment
   therefore also stays fixed. The proposals, positions of any return and the
   votes before interior comparison do not change. Only J can now change the
   choice among tied leading proposals.

## Hold other evidence fixed

For each site supporting a leading proposal let `M` count the intersection of
the two multisets of spellings in J and J′. Let `F` and `R` count matches from
their left and right ends. Let `S` be the largest count at **any** signed
displacement, as in the paper's
[change of origin](../../../../../symbols.md#3-changing-the-origin). Count the
latter three again with J′ reversed, keeping its continuation in the same order.
Record the results of the four original choices Tie, Mass, reversal and Mass
followed by closest length, before and after the intervention.

A fresh spelling can reduce M by at most one, and only for a word whose
multiplicity in J was no greater than in J′. If M stays the same, **every
spelling in this site's intersection keeps its multiplicity**. Counts F and R
change exactly when the removed occurrence participated in the corresponding
match. Since one occurrence contributes at most once per displacement, S falls
by one precisely when the occurrence participated in **every** displacement
achieving the old positive maximum. This includes ties between displacements. We
check the calculation by replacing the spelling and recounting directly.

The main comparison (`active_shift`) requires unchanged M, F and R at **every**
site supporting a tied leading proposal and a decrease in S at one or more of
these sites. The word must be repeated in J. A matching translation that loses S
in this comparison must have done better than both ends. Also require all three
reversed counts fixed for a stricter comparison (`isolated`). On that subset
only Tie can change among the four choices. This is a test of the mechanism of
the decision. The altered paragraph has a different spelling in one place, and
we do not infer that any person would understand it as before.

## Measures

Count actual changes to the written reply including any End, to its first
position and to exact agreement with the **original** next six real positions.
Keep gains and losses separate. There is no reference for how the author might
have continued after the edit. We never use the correct edit or outcome to
choose any response. This procedure measures sensitivity and supplies no
additional rule for writing.

Report both total positions and distinct openings affected. These are dependent
observations. Give every opening one unit of weight by also summing the exact
fraction of its eligible edits causing each change. Consider the first eligible
opening per article before requiring six remaining, overlap and answer-exposure
screens, letters, distance from the cut, the two paragraph locations, old return
status and changes to the particular site that supplied the old winning vote.
Check that editing an absent word changes no response, and fixed M leaves both
Mass decisions alone.

For context count which six-word answers are even available, both anywhere among
retained sites and among co-leaders. Check concentration by article and frame.
Identify choices where the earlier winner used the opening X and whether the
selected site still does so. A separate comparison asks if it would be better to
keep the literal writer when the earlier vote was tied.
