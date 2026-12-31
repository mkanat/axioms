# What moved?

These are selected development cases from [the primary comparison](decisions.md)
and its extensions. They illustrate distinct outcomes. Use
[the counts](development.md) to judge frequency. Positions in a row start at
zero and punctuation occupies positions. For readability some displays restore
capitalization or omit surrounding text. The computations use case-folded Masses
and include a decision to stop.

## Two separated pieces

| Row                                                                        | Text around the changed positions                                                         |
| -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| [Earlier paragraph](https://en.wikipedia.org/w/index.php?oldid=1281305535) | is a **studio** album by Welsh singer **Tom Jones** , released in 1974                    |
| [New paragraph](https://en.wikipedia.org/w/index.php?oldid=1345244794)     | is a **compilation** album by British singer **Engelbert Humperdinck** , released in 1974 |
| Earlier short row                                                          | 1974 **studio** album by **Tom Jones**                                                    |
| Written short row                                                          | 1974 **compilation** album by **Engelbert Humperdinck**                                   |

Holding `is a` and `album by` fixed gives two matching positions on either side
of the album type. The donor also used `studio` at position 1 of its short row.
Put `compilation` there. The change at `singer` has one matching position on the
left and twenty on the right, extending past the extract. Put the new two-word
Collection at positions 4 and 5. The year remains first and the writer stops
after the artist.

This proposal matches the published answer. The
[independent inventory](../checks/inventory.py) finds the whole wording absent
from the new paragraph and from all training prose and training short rows. It
takes at least two observed contiguous pieces to spell it. The source positions
are training article 823842 and development article 28118.

In another case the two exchanges are `fifth` to `fourth` and `second` to
`first`, moving both the tournament ordinal and its order within the year. These
[earlier](https://en.wikipedia.org/w/index.php?oldid=1351470234) and
[new](https://en.wikipedia.org/w/index.php?oldid=1307522341) articles have
ordinals 6241482 and 12554 in the respective files. The exact short answer
requires at least three previously observed pieces. The procedure has no rule
for calculating ordinals.

## An interval changes width

In training article
[89828](https://en.wikipedia.org/w/index.php?oldid=1253118594), the interval
after `railway station located in` and before `Subdistrict ,` is `Chuap`. The
same Mass occurs at position 3 in the short row. In development article
[22819](https://en.wikipedia.org/w/index.php?oldid=1171636404) that interval is
`Maruebo Tok`. The flanks agree at six positions on the left and two on the
right. Inserting the longer interval puts the comma one position farther from
Start in the proposed short row.

`railway station in maruebo tok , thailand <end>`

This is exactly right against the reference, including length. At least one
incoming Mass is absent from the writer's paired training vocabulary. The full
description requires three prior pieces when counting the prompt among the
sources of observed intervals.

## Similar position, different result

In training article
[1089161](https://en.wikipedia.org/w/index.php?oldid=1294153621) we have a
`moth of the family Sphingidae`. In development article
[6283](https://en.wikipedia.org/w/index.php?oldid=1216963839) we have a
`member of the family Sphingidae`. This change has four supporting positions on
the left and eighteen on the right. The training description `species of moth`
was also the correct new description. Transferring the word gives
`species of member`. The shared positions do not license every use of the two
words interchangeably. Longer agreement alone cannot settle the intended
Meaning.

Another change illustrates a different problem with evaluation. The
[earlier article](https://en.wikipedia.org/w/index.php?oldid=1151810184) says
`peer-reviewed academic journal`. The
[new one](https://en.wikipedia.org/w/index.php?oldid=1151769116) says
`peer-reviewed medical journal`. The candidate changes `academic journal` to
`medical journal`. This is a loss against the supplied description even though
the paragraph directly supports the new wording. These are ordinals 2829681
and 2610.

## An earlier move makes a later one possible

Take the only page retained at the longest match for
[development article 43202](https://en.wikipedia.org/w/index.php?oldid=1337958477).
Its [earlier paragraph](https://en.wikipedia.org/w/index.php?oldid=1353124720)
at training ordinal 6890570 ends a clause with
`a New Zealand comedian and digital satirist`. The new one ends the
corresponding clause with `a Scottish writer , director and comedian`.

| Stage           | Proposed short row                                            |
| --------------- | ------------------------------------------------------------- |
| Original        | New Zealand comedian and digital satirist ( born 1996 )       |
| First exchange  | Scottish writer , director and digital satirist ( born 1996 ) |
| Second exchange | Scottish writer , director and comedian ( born 1996 )         |

Why was the second exchange unavailable at first? The [rule](decisions.md)
requires the incoming Collection to be absent from the earlier paragraph. That
paragraph already contains `comedian`. Replacing three positions by four in
**both** earlier rows removes that occurrence and shifts the position of
`digital satirist`. Now the agreement reaches nine positions on either side. The
second exchange produces the correct description through End. Simply relaxing
the required number of matches leaves the first obstacle in place.

## An intermediate step changes nothing in the output

In
[development article 50046](https://en.wikipedia.org/w/index.php?oldid=1317749182),
one of seven retained pages,
[training article 3591250](https://en.wikipedia.org/w/index.php?oldid=1317750466),
supplies `American football player and coach ( 1916 – 1983 )`. Track its vote
through the [realignment trial](again/plan.md).

1. Replacing `1983` with `1987` in both earlier rows leaves the first year
   unchanged.
2. Replacing `August 29` with `December 6` in the earlier paragraph extends
   agreement. Neither date occurs in the short row. The proposed answer stays
   the same.
3. Now one position before `1916` and fourteen after it agree. Transfer `1919`.
   The winning proposal becomes the exact published short row, ending
   `( 1919 – 1987 )`. Without the intermediate step the winner across pages was
   `American football guard and coach`.

The procedure has no concept of a date. An unused position in the longer
paragraph helps determine a position in the shorter description.

## More detail can cost an exact match

For
[development article 51761](https://en.wikipedia.org/w/index.php?oldid=1336640297),
the first election is already correct with `Australian harpist`. Another of the
51 retained pages,
[training article 1071876](https://en.wikipedia.org/w/index.php?oldid=1292820366),
supplies `Australian film producer , director and editor`. Replacing
`film producer` with `harpist` opens up a second exchange, replacing `director`
with `teacher , conductor`. The third replaces `editor` with
`musical administrator`. This proposal now wins. The paragraph supplies all
these roles in that order. The reference omits them after `harpist`.

## When more supplied words move the origin

The only retained page for
[development article 32856](https://en.wikipedia.org/w/index.php?oldid=1286733813)
is
[training article 4390466](https://en.wikipedia.org/w/index.php?oldid=1340280944).
The paragraphs agree on `star system in the northern constellation of`. The next
Mass changes from `Pegasus` to `Boötes`, then they agree again for three
positions. This yields the candidate `star in the constellation boötes`. The
supplied opening begins `triple`, so there is no complete agreement from Start.
Here is what the [selected continuation rule](breadth/plan.md) writes at every
cut. Every answer ends with End.

| Supplied opening                               | End of that opening matched in the candidate | Predicted remainder                          |
| ---------------------------------------------- | -------------------------------------------- | -------------------------------------------- |
| triple                                         | none                                         | star system in the constellation sagittarius |
| triple star                                    | star                                         | in the constellation boötes                  |
| triple star system                             | none                                         | in the constellation sagittarius             |
| triple star system in                          | in                                           | **the constellation boötes**                 |
| triple star system in the                      | in the                                       | **constellation boötes**                     |
| triple star system in the constellation        | in the constellation                         | **boötes**                                   |
| triple star system in the constellation boötes | in the constellation boötes                  | **End immediately**                          |

The bold continuations are exact. At the second cut the writer gets the
constellation right but omits `system`. At the third the candidate cannot match
`system` so the literal fallback supplies a different constellation. At the
fourth, matching just `in` has enough information to recover the correct three
remaining Masses and End. Without the paragraph exchange the same alignment ends
in `Pegasus`. Requiring agreement from Start returns `Sagittarius`. These are
independent requests with the correct opening supplied at each step.

The linked English Wikipedia article revisions and their short descriptions are
by Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Extracts here
are tokenized, shortened or recombined as described above. See
[the source and extraction record](../../corpus/descriptions/).
