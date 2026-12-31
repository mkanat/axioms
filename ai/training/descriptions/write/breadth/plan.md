# Broader agreement and changes of origin

This study responds to the first development results. Keeping the two shorter
run lengths improved both unaltered and transferred answers. Dropping the
requirement of two extra flank positions helped transfers from the maximum
length. Reopening with just the last column helped on visible prefixes. The
[original decisions](../decisions.md) stand. All of the following are choices
made **after** those results and before seeing test performance.

## Which pages support a whole answer?

Keep the same retained pages, now including the two shorter run lengths. Test
the two flank positions alone (`broad`), three (`three`), or four (`wider`).
`unaltered` always uses the original whole short row. `shared` and `repeated`
repeat the original maximum run decisions as checks. For a supplied prefix, try
exact agreement from Start before admitting any page. Use the original literal
decision if no page qualifies, except in the explicit fallback studies below.

Try two limitations on support. In both, prefer the smallest number of broken
positions, then hold the usual vote. Apply them to both `broad` and `unaltered`.

- `linked` takes a position in the proposed short row to imply the presence of
  that Mass somewhere in the prompt, **if** the same Mass is in the
  corresponding training paragraph. Breaking the implication costs one.
- `common` takes a position to imply this presence if more than half the
  training short rows containing that Mass have it in their partner paragraph.

Try two direct counts in place of counting one page once. In both, break ties by
the first supporting page in the ordinary order.

- `positions` counts all agreeing columns from the original paragraph alignment.
  This is the run length plus the extra count from that alignment.
- `origins` gives each page one vote plus one vote for each Mass of the proposed
  short row that is in the prompt. A repeated word in two different columns
  counts twice.

Apply both to `broad` and `unaltered`. Apply `positions` also to `linked` and
`common` on the same paired basis. Compare the displaced transfer from
[the earlier study](../decisions.md) at this breadth (`displaced`). `original`
keeps the unmodified short row of the `broad` winner on blank prompts.

## Can two position systems write a new whole?

Take the exact prefix supporters in `broad` and `unaltered`. Infer End's
distance from Start by the most frequent length among the supporters of that
prefix, breaking ties in favor of the first contributor. Take only pages at that
length and elect each remaining Mass in its column (`parallel`). Every elected
Mass has both the right distance from Start and from the proposed End. The
finished text can be absent from every supporter. Keep controls that write by
sequential column elimination (`serial`), or reopen by agreement at the previous
column alone (`reopen`). Use the same tie rule for columns as for entire rows.
Reopening uses all proposals and takes account of just the last prefix Mass at
the same distance from Start. In the absence of a witness, use the literal
decision.

## Can a prefix change the origin?

In addition to `broad` and `unaltered`, test the following responses where no
whole candidate starts with the supplied words.

- `tail` aligns on the longest ending of the supplied prefix occurring anywhere
  in a proposed row. Prefer agreement at the same position from Start when
  available among these longest hits. Keep the first tied site per page. Vote on
  what remains through End.
- `edge` allows the last one to five known Masses X to take the place of one
  through five adjacent Masses Y in the proposed row. Require X to occur in P
  and be absent from L, and Y to occur in L and be absent from P. Require the
  same short-row positions from Start through the Mass before X. Require the
  first and last Masses of each interval to differ. Prefer the longest exact
  agreement from Start, then the shortest Y, then vote on what follows. This
  tests inferring a mobile interval where the prefix supplies one occupant and
  its left edge, without giving the hidden right edge.
- `both` tries `edge` before `tail`. `close` additionally writes End when
  neither can supply anything. For all other rules use the literal fallback if
  needed. Include always writing End on a nonempty prefix as `stop`.

Check all controls byte for byte where a prior implementation exists. Select the
writer with the most complete correct descriptions on paired development pages
and, separately, the one with the most complete correct remainders through End
over **all** paired nonempty development prefixes. Resolve ties by most exact
next positions, then alphabetically. The two choices will appear as `selected`
in separate blank and prefix ledgers. Document any extensions separately. Keep
the raw comparison paired with the selected writer. The evaluation also retains
immediately correct End and premature End counts, and nonfinal prefixes
separately. Do not use a hidden length for any decision.
