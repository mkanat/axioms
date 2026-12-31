# Can one operation expose the next operation?

In [the previous study](confirm.md), using a witnessed opening could return a
mover correctly, but the spelling-change cases still had a problem. The early
procedure had learned a reciprocal association of `does`, `still` and `will`,
and another of `did`, `really` and `should`. In the first alignment each word in
the second slot often looked replaceable. The subsequent discovery of
**insertions** offers a different explanation.

The following choices were made after that error analysis and observing training
alignments and sample counts. No new responses were available.

## Two applications of Mobility

- In the [earlier search](separate-plan.md) for insertable words, keep words
  observed with at least three distinct initial H. Exclude X, already identified
  separately as an expansion of a joined ending. This yields 32 candidates. For
  the primary rule require at least three witnesses for each of at least three
  H. This leaves 11.
- For a statement `A Z B .` or question `H A Z B ?`, try each opening A in order
  from short to long. Require one of the 42 learned openings and a permitted
  insertion Z with a nonempty following B. For questions limit this operation to
  the leading insertion and spelling heads. A need not be the longest possible
  opening.
- Temporarily remove Z after A. Repeat at the same site so long as another
  admitted word follows A. Leave at least one word after A and a total of at
  least three words. Apply the earlier procedure to the shortened row. If A
  survives at the corresponding position, put back the removed Collection in
  order after A. Otherwise use the original procedure. Apply the previous family
  decision to the result.
- Compare the ordinary procedure, skipping just one admitted word, permitting
  all 32 candidates, using only `really` and `still`, requiring the longest
  known opening, and skipping an arbitrary single Mass after an observed
  opening.

## New natural prompts and paired interventions

Keep the original eligibility and group ranking. Remove prior panels, including
the development requests, and the 800 IDs used by the separate
[movement letters study](../movement_letters/separate.tsv). Take the usual
hashed ranking with `insertion/` on the IDs.

1. Take all 423 remaining test questions with a leading addition or spelling
   word and one of the broad 32 possible insertions after a witnessed A. Take
   423 statements with such positions from the remaining development groups. Add
   57 with openings but no such place per direction.
2. For each of the two initial spelling heads, take the most frequent adjacent
   pair of admitted insertions following a known A in questions with that H.
   This yields `ever really` for `did` and `still really` for `does`. Both have
   only two training examples with that H. These are **targeted probes** and the
   phrases can give awkward sentences. The earlier instructions already ask
   writers to keep `ever` where possible.
3. From as yet unused test groups, require this H, a known opening followed by
   at least two words, space for both insertions and no broad insertion
   candidate in the source. Place the first word of the pair alone or both in
   sequence after the longest eligible opening. If either result occurs in
   Tatoeba, drop both. Take 80 pairs per H.
4. Mix natural and controlled inputs. Keep the two members in separate writing
   blocks under opaque IDs. Follow the [existing instructions](guidelines.txt),
   with two blind references per item.

Report natural and altered inputs separately, using all, agreement, complete
exact, writer exclusions and gains and losses against the earlier procedure.
Report the use of an extra pass on the natural inputs even when rare. On paired
cases count exact answers on **both** for the same underlying question,
restricting the denominator to agreement on both. A change of Meaning in a probe
is possible and a spelling contrast from training says nothing by itself about
whether a particular changed output is acceptable.
