# Can a mover survive in a shorter spelling?

This follow-up starts after seeing [the earlier results](../writing.md),
including the poor performance on the joined-word challenge. Given just the
letters, can we learn that a Mass might disappear in part, tell which longer
Mass it stands for and then put it in a different position? We used training
observations and development cases including the held-out development links, the
earlier writing results and the supply of test inputs for each new condition. We
fixed the following choices before scoring any new test answers or creating new
references.

## Observations

Keep all training and evaluation sources and letter divisions from
[the preceding study](../methods.md). Use the 42 openings A and 38 movers H from
**raw** exchanges. Look in the training letters for

```text
A X T .     opposite     A H T .    or    H A T ?
```

X can be any nonempty proper ending of H. As before T has at least two letters,
each training text at least five. Keep H,X with at least 100 such contrasts,
pooling over A and both marks. This cutoff separates nine common changes from a
group with fewer than 60 observations each. Try each resulting X again in the
same statement alignment with a new H. Require H to occur separately as an
inferred unit at least three times, to have at most twelve letters and to have
the same 100 witnesses. Also require H at Start followed by at least two
different A in questions. This last check admits `had` and drops `looks` and
`seems`.

Keep AX with at least three witnesses pooled across these qualifying H. At the
start of a new statement take the longest AX with at least two letters left.
Accept AX if it occupies one or two initial inferred units exactly. If it ends
inside either of the first two units, require the leftover letters of that unit
to occur as the first remaining unit U in a training contrast for X. For two
units also require the original first cut to fall strictly inside A. This last
condition protects against taking the first letter of the next word as a shorter
mover.

## Choosing a reading

Use the strongest H for X by number of witnesses, breaking ties alphabetically.
Compare with a second rule, `matrix`, which allows another H if most
**distinct** U in its contrasts with X are absent from those with the strongest
H. Among the surviving options prefer H observed between an A at Start and U,
then use strength as before. Read these positions in the inferred
[Nested](../methods.md) training divisions. Place the chosen H before A in the
question, after A to expand the statement, and keep the rest of the input.

For writing, add one more condition, `guard`. AX might also survive intact.
Count AX as the unit just after a mover, with another unit still after AX. If at
least as frequent as its short-form contrasts, check U. Count U immediately
before and immediately after movers in the same training divisions. If before is
at least as common, leave this change to the [old writer](../methods.md). In all
writing comparisons also keep that writer on statements with no accepted short
form.

These are experimental extensions of
[alignment by Mass, Mobility and multiple origins](../../../symbols.md). They
introduce a search for suffixes, frequency cutoffs and rules for conflicting
evidence. No vocabulary, spelling changes, part-of-speech labels or word
divisions are supplied in the primary procedures.

## Tests

1. **Mass.** Count all recognized AX and matches to exact initial A'X tokens in
   period-ending test rows, with no judgment about sense. Record right and wrong
   word boundaries if AX is now used as the first unit. Compare raw prefix,
   first unit, first or first two, and the added interior cuts. On development
   the raw prefix got 17,591 of 34,571 recognized occurrences, the full check
   17,243 of 17,797.
2. **Expansions.** For every held-out direct or shared translation link between
   `A'X T .` and `A H T .`, require identical remaining tokens after folding
   case. Here A'X is a single word with letters on both sides of the apostrophe.
   H can be any alphabetic word. Merge duplicate input letter sequences, allow
   any of their linked responses, and require the entire expansion with and
   without spaces. Keep even unreachable responses. Compare `matrix` with the
   strongest H for X, and look at the specific H when there is just one linked
   response. Check direct links or at least two shared languages separately.
   Also disallow any input and linked output occurring as literal letter
   stretches in training. The link partners supply only scores. These links are
   part of the original component split and can preserve a translation while
   changing a distinction in English.
3. **Writing.** Compare `guard` with Nested on every existing statement in the
   five [earlier panels](../methods.md). In the original development set it got
   66 of 76 correct letter strings against 59, with seven gains. The most common
   H alone gave 65. For the new panel, use the comparisons below. As before
   record offers, agreements, answers offered on declined requests, and matches
   with all letters, then with all spaces too. Compare separately with the same
   letter procedure given the original prompt divisions and original divisions
   for the fallback writer.

On development, of 1,023 linked inputs, `matrix` got 928 correct letter
sequences against 892 with the most frequent choice. Looking at an additional
position gave 931. Compare the latter too. Other [controls](matrix.py) use
counts, adjacency without Start, the previous unit, the same A or witnesses
sharing U, or omit the newly proposed H at selection. For retention, also try
each condition alone and reverse the direction. Finally, try changing just the
cuts, or retain the new cuts when leaving the form to the old writer.

## Independent writing sample

From the component representatives in [the earlier plan](../plan.md) exclude all
earlier groups including the additional 800. Consider only statements. Classify
inputs in this order, using just the letters and inferred divisions. Within each
condition, take the lowest hashes of the ID with a new prefix.

| First applicable condition                            | Available | Selected | Comparison                                |
| ----------------------------------------------------- | --------: | -------: | ----------------------------------------- |
| No candidate spelling                                 |   105,317 |      320 | Guard and Nested should agree             |
| Raw prefix only                                       |    11,166 |      160 | Guard versus raw                          |
| Guard retains the form                                |       789 |      160 | Guard versus Matrix                       |
| Matrix switches to `had`                              |       113 |      113 | Matrix versus most frequent               |
| Matrix switches to `has`                              |       170 |      170 | Matrix versus most frequent               |
| U without the distinct-position requirement changes H |        74 |       74 | Matrix versus no such requirement         |
| Ends inside a unit                                    |       712 |      160 | Most frequent versus using existing edges |
| Occupies two units                                    |       481 |      123 | Existing edges versus first unit          |
| Other first units                                     |     9,631 |      320 | Guard versus Nested                       |

[Mix the 1,600 inputs](draw.py) before giving two new writers per batch the
[original instructions](../../questions/guidelines.txt). Keep each comparison
separate. Also estimate the overall effect by weighting each group's counts by
available divided by selected before summing. The 128,453 eligible groups refer
to the unused period-ending component sample only.
