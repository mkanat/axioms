# Reading the records and tables

Use the [common file conventions](../../files.md). The visible positions are
numbered from zero in a paragraph. A transfer places the complete X at
displacement h from the cut, meaning the first new Mass has h = 0 and is at +1
relative to the last visible Mass. W is the One ending width, T the Three width.
D contains the h intervening positions. E is the part after X in the reply. See
[how the searches work](method.md) and [which choices were frozen](freeze.md).

## Binary observations

Each binary file in the working directory is named `<split>.<suffix>`. Sizes
below count four-byte unsigned words per record, with no header.

| Suffix        | Size | Record                                                                                                                                                                                        |
| ------------- | ---: | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `facts`       |  255 | Request and observations at the visible and shifted origins, one record per unrestricted One transfer. Each origin has its site count and fourteen groups of [article evidence](shorter.hpp). |
| `reverse`     |   23 | Request and eleven [article counts](reverse.hpp) at each origin. Zeroed when that search was skipped.                                                                                         |
| `reopened`    |   58 | The [two orders of selection](reopen.hpp), 27 words each, then site, article, placement and reply counts. Only openings with a nomination are present.                                        |
| `carried`     |   33 | Development only. Request, then two [longer-origin checks](carry.hpp) with a placement on the literal donor, one across other sites, interval width and number of matching widths.            |
| `additions`   |   15 | One [transfer](proposal.hpp), the proposed six, origin 0 for confirmation or 1 for a shorter proposal, and [flags](decide.hpp). Bit 7 records an overlap of the two new decisions.            |
| `independent` |   15 | The shorter proposals, before giving confirmations priority.                                                                                                                                  |
| `replies`     |    7 | Request and reply for the union of prior support and additions. Absent requests keep literal One.                                                                                             |
| `exposure`    |    2 | Request from additions and first training occurrence of the six actually issued. Zero means absent. The largest unsigned value means an early End.                                            |
| `trace`       |   60 | Request, common length on the donor continuation, common length after also changing further Y returns, number of those returns, two witness locations and the two 24-position continuations.  |

A seven-word [transfer](../shared.hpp) records request, donor origin p, prompt
position x, donor position y, left and right agreement lengths and four bytes
giving X width, Y width, h and flags. x is paragraph-relative. p and y are
absolute training positions. A witness location records p, the earlier training
start of Z, its width and h. An empty witness is four zeros. Each article
evidence group contains a count and two such locations. The second is present
only where different articles supplied different Zs. In the reopened file each
selection has a transfer, article evidence on placement, article evidence on the
complete marked reply, then their respective numbers of votes from individual
sites.

## Six-position comparisons

The tables in the report directory use the same suffixes as the generated files
after removing the split prefix. The [measurement guide](method.md) defines the
columns. Most tables compare transfers with literal One on questions left
unchanged by support. `gain6` and `loss6` are paired counts. Both alternatives
can miss. `X`, `Y` and `nearX` count complete Collections over **all** openings
in that row, even when the reply displays only part of a Collection.

- `score.txt` compares the entire result to literal One with the shared
  [scorer](../../score.cpp). All other displayed tables are tab-separated.
- `bench.tsv` records fixed comparisons before granting the extra movements. The
  One rows starting at `remaining` in [the program](bench.cpp) exclude previous
  support. `lead` requires agreement up to the return, `frame` through the six
  after substitution, and `fit` on the next Mass after the complete phrase and
  either distance or a fourth Mass. `shift` moves the origin through D.
  `only_suggested` means the entire shifted origin came from the donor and only
  the shifted search succeeded. The Three rows concern the independent search.
  `place_first` requires variation on the winning placement before choosing a
  reply. `different_Z` chooses by the whole reply first and requires variation
  on its placement. `complete` additionally requires variation on the reply
  itself.
- `measure.tsv` describes the actual additions. `longer` and `shorter` separate
  confirmations from new proposals after resolving conflicts. `independent`
  includes all new proposals, even those losing to a confirmation. `vs_` changes
  the comparison on the same questions. `new_output` and `new_truth` ask
  different questions. The former is selected on the issued answer and the
  latter on the author's answer. In `room_inside`, `nearX` counts full X one
  position earlier. The `n` of `inside_also_right` counts full X one position
  later on the same questions. In `first_six_per_article` keep the first change
  with six real positions left. `first_per_article` instead takes the first
  change on any cut and can include shorter endings.
- `clusters.tsv` counts related movements together by article, physical return
  position, masked frame, origin, donor article and original donor phrase.
  `match.tsv` uses a different recipient article in each arm and the same
  observed characteristics. The `origin` comparisons add equality of the final
  three visible Masses to those used for `shape`.
- Development additionally retains the broader comparisons on
  [original and shortened](explore.cpp) placements in `marked.tsv` and
  `opened.tsv`, [width changes](distance.cpp) in `distance.tsv`,
  [reusing the longer donor](retained.cpp) in `retained.tsv` and the
  [opportunity counts](screen.cpp) in `screen.tsv`. In `marked.tsv` the suffix
  `.clear` concerns absence of the fixed-Y condition. The separate published
  `measure.tsv` uses `.clear` for the paragraph overlap screen.

## Continuing from the placement

`survive.tsv` compares fresh requests every one or six positions.
[Exact scoring](method.md) can stop after the first mismatch, including a wrong
End. `follow.tsv` uses the [continuation comparisons](continue.md). Before the
first changed decision all these writers move in steps of six. Once the first
change occurs they may write intervals of other lengths. `all.real` requires
real positions through the requested length. `all.end` includes all cuts and
accepts the correct earlier End. The `clear` group excludes paragraphs with a
whole match or a shared run of 32 positions. `changed` starts at a changed
initial six, `article` at the first such change on the article and `additional`
when a further Y is found. `used` and `first_use` make the corresponding
restrictions on actual applications of each alternative. Their memberships can
differ by rule.

- `reopen` asks again after six. `stay` and `recur` stay with the donor, with
  the latter also changing later repetitions. `agree` and `agree_again` stay for
  multiples of six supported by agreement, at least six.
- `resume_X` finishes X. `resume_3` and `resume_origin` additionally take three
  positions or the width of the alignment after X. `resume_cut` counts that
  width from the cut instead. Each commits at least six.
- `verify_` requires agreement through the corresponding commitment. `require_`
  has the same requirement but reopens after six. Numeric 12 and 24 in these
  names count from the cut. `protect_` retains the previous writer on original
  One matches at least as long as indicated. `near` requires W ≤ T + 1.
- `starts` counts initial decisions accepting the alternative. `denominator`
  includes every eligible opening and `checked` counts those visited. Raw hits
  `prior`, `reopen` and `correct` are restricted to visited openings.
  Differences include all changes. `gain` and `loss` compare with prior support,
  `better` and `worse` with reopening every six on the unrestricted additions.
  The two `wait_` columns compare each `verify_` rule with its own `require_`
  control and are zero elsewhere.

## Editorial references

[Only this comparison](links.md) uses annotation files. `unrestricted` includes
every marked One transfer. `declined` excludes retained or confirmed ones.
`support` covers only the retained subset. `added` consists of `confirmation`
and `proposal` after resolving conflicts. `combined` is the union of `support`
and `added`.

- `positions.tsv` counts eligible linked author displays in D, E through six or
  E through 24. `match` and `control` count identical destination keys. The two
  positions compared are donor locations after and before adjusting for the
  width change in E. In D the correct adjustment is zero so the order is
  reversed. `linked` counts a link starting at the proposed position, `mass` an
  equal display, `both` an equal display and destination, and `other_mass` a
  shared destination with a different display. `literal` uses the unshifted
  winning One source. `wider` and `narrower` describe X relative to Y. `first`
  keeps one decision at an author link and `confirmed` requires an exact page ID
  for that link.
- `references.tsv` requires both displays linked and of equal Mass. `match`
  includes uses for which no other training article gives a comparison.
  `other_n` requires another article. `aligned` and `first` give the two hit
  counts there. `majority_n` restricts to a strict majority among those other
  articles. `aligned_majority` and `majority` give the hit counts under this
  restriction. `varied` requires at least two destinations among the other
  articles. The group suffix `first` de-duplicates author positions.
- `aliases.tsv` compares earlier X and any directly linked subject at the
  proposed position. `X` checks the actual complete recurrence. `linked_X`
  additionally requires an exact span there. `same` and `alias` require
  destination agreement with the earlier label, with `alias` additionally
  requiring a different display. `inside` permits a check one position earlier
  and one later within the hidden text. These rows have an especially strong
  selection effect because of repeated displays.
