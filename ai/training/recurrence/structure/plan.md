# Was the entire passage already there?

This is a follow-up to the [opening Collection experiment](../README.md).
Development informed these questions and thresholds. The test split has been
used by other studies. This study will read it only after freezing this plan and
its counting code. We keep every prefix and every original decision of the
parent study. We use the same case-folded spellings, paragraph boundaries and
zero-based positions.

## Which claims to test

1. On a new article, a six-token answer can be new even when the **only** change
   from an entire training passage was the name being repeated. Count how much
   of the exact recovery involves that exchange.
2. Ask whether the ability to move X survives when the **whole opening after X**
   was absent, without looking at the predicted answer to select these cases.
   Compare every eligible opening with six real tokens left. Give the subset
   where X itself is absent too. These can include new combinations of familiar
   words.
3. Test the
   [paper's alignment of Collections](../../../symbols.md#alignment-of-collections)
   more closely. Among the same training rows, prefer ones where the interval
   that would need replacing is smallest. On development this improved exact
   six-token results. Compare both the literal and moving versions with the
   original proposals and a long literal suffix. Separate the effects of
   matching the length and matching the ends of the interval.

## Identify complete passages

Write the opening as `X P`. The writer inserts X at position h of its six-token
continuation, counting from zero. The result is `X P D X E`, where D contains
the h emitted tokens preceding that insertion. We know this offset from its
training site. Intervening literal copies of the same word elsewhere remain
fixed. D and E may each be empty. Score each predicted occurrence separately.
Report successes and failures with Move, Step and the Move choices used by
Prefer (a return with at least two votes). This last group is the main
proposal-specific comparison. Include controls on exactly the same openings.

Search all training paragraphs for **Y P D Y E** with the same nonempty Y twice.
Require both copies of Y to be complete. Allow any length, spelling or
characters, including the original X. Keep witnesses at the start of training
introductions separately. Repeat with fixed width and widths up to five. Check
literal occurrences of the visible result too. Count `P D` and `Y P D Y` even
when the full passage is absent.

Use the original six-token horizon throughout. If X ends on the sixth token,
there is no E. If X would run beyond the sixth token, score the actual six
tokens, count as partial, keep the complete-Y test and omit these cases from
claims about moving the entire Collection. An emitted End requires the training
row to end there. The primary denominator requires six tokens of reference text
after the cut. An early End proposal counts as a miss in this comparison.

Recover **every** training vote for a chosen proposal. Require the correct
frame, offset, both parts of the reply outside X and the same source Collection
on both sides. Check the first site and the number of votes against the writer.
For each supporting site measure the smallest change to P defined below. An
exact fit must always have a complete passage at the beginning of a training
introduction. A passage can also occur elsewhere without contributing a vote.

Ask a more demanding question on a subset called `new`. Require a complete
return with at least one more emitted token, a lead passing the parent's passage
screen, no whole Y passage anywhere, a change of width at least four in every
supporting row, and a six-token proposal absent both in the visible prompt and
in all training paragraphs. Report how many of these have X itself absent, a
small and weak subset on development. Give total successes, pages with successes
and first qualifying cut per page. These are diagnostics selected using the
writer's proposal. In particular, the controls can suggest previously known
answers and the writer that determined the subgroup can be wrong.

## Compare closer alignments

Use P (the part after X) and the corresponding P' of **each** training
observation that met the same two extended origins. Keep negative observations
that had no repeat. Require each of two common flanks to cover the chosen
anchors. Do not let left and right flanks overlap. If the longest common flanks
have total usable length L, the smallest width needed for one interval change is

$$
g(P,P')=\max(|P|,|P'|)-L.
$$

This is the greater of the two residual lengths. Trim any overlap between the
two flanks. Each anchor already matches, so the overlap can always be allocated
without shortening either flank below its anchor. The distance is zero exactly
when the two sequences agree.

Keep all observations with minimum g and run the original whole-reply vote.
Compare transfer with counting literal continuations alone and with taking the
first minimizer and applying the same transfer. Two alternative sets keep
observations with the minimum absolute difference of the two lengths or with
maximum L. For each set apply the same moving vote. Ties resolve to the first
site as before. Also report the two selective combinations. One takes a closest
answer only for a return with at least two votes, falling back to the ordinary
suffix. One uses the original two-vote rule, falling back to the closest moving
answer.

Compare exact six-token replies on all eligible prompts and with the entire P
absent from every training paragraph. Check beforehand that `P` is absent using
only the original X width and visible positions. Give gains, losses and net page
changes relative to the unconditional closest moving answer. Include one-, two-
and three-position counts, the parent's early End score and first eligible cut
per page. Also report the overall scores for all article cuts, retaining the
parent's ordinary suffix wherever no frame qualified. Score answers absent from
the training paragraphs separately as a diagnostic selected on the reference.

The parent writer chooses the pool here, including its minimum of three
different returning phrases. The result therefore describes this family of
openings. Exactness is agreement with the author's words. Even an unseen
sequence could be a simple change to a common formula.
