# Reading the audit tables

Counts refer to openings ending in an actual Mass. Each starts with the complete
observed prefix. A page is one article and can contribute many overlapping
openings. End is the paragraph boundary. A Mass is an observed token, including
punctuation. Here “unknown” means absent from training. It can still be present
in the supplied article.

## Matched questions

- [Scores](results/dev/scores.tsv) describes the `next` and `six` ballots
  separately. `next` scores the first position including End. `ordinary` and
  `terminal` separate true continuations and true stops. `two`, `three` and
  `six` require at least that many real positions left and exact agreement
  through that position. `through` requires an exact six or agreement through a
  shorter paragraph's End. `short` selects just those shorter trials. A pass
  misses every task.
- [Offers](results/dev/offers.tsv) describes the number of passes, immediate
  stops, one to five real positions, and six real positions.
  `full_with_six_left` and `next_with_one_left` count the intersections of real
  offers with available author positions.
- In paired tables, `n` is the total in that group and `pages` the number of
  articles represented. `changed` uses differences on the positions scored.
  `before` is the exact count from the named comparison. `after` uses the chosen
  combined answer. Gains and losses count one-sided successes. `up` and `down`
  count **articles** with positive and negative net changes. `without_best` and
  `without_ten` subtract the largest one or ten positive article effects from
  `net`. Neither removes a negative article when there are too few positive
  ones.
- [Conflicts](results/dev/conflicts.tsv) compares the chosen answer with the
  first lower-priority intervention offering a different answer on the ballot in
  question. `earliest` pools the priority decisions. `protected` pools the
  vetoes by a leading End. The alternative can agree on the first position yet
  differ later for the whole ballot. These are paired observations on
  disagreements among eligible interventions, distinct from removing a rule.

One uses the literal column answer for the next ballot and whole answer for six.
Strong is the selected literal answer. History uses the direct article ballot
with One as fallback and no guards. The separate combined decisions use the
[stated order](../plan.md).

## Author exposure

[Exposure](results/dev/exposure.tsv) scores the next ballot on real next
positions and the whole ballot where six real positions remain.

- `source` identifies where the **actual answer** appeared in one passage. T is
  training, E the completed earlier paragraphs of this article, P the current
  supplied paragraph. `TE` means both training and an earlier paragraph but no
  occurrence in the visible part of this paragraph. Every nonempty combination
  uses the same convention. At +1, `pair` asks the same question including the
  final supplied Mass in the string.
- `positions_on_left` and `training_positions_on_left` give the most visible
  positions immediately preceding that answer also observed in the same passage.
  `alone` means the answer occurs but never with even the last visible Mass on
  the left. The training-only column can differ from the union of T, E and P.
- `text` separates the initial and later paragraphs, records whether any answer
  token is absent from training, and includes overlapping checks of purely
  alphabetic answers and clear paragraphs. A clear paragraph has neither a
  complete training match nor any matching run of 32 positions. `winner` is the
  active source of the reply and `eligible_count` includes agreeing
  interventions and those blocked by a leading End.
- `new` isolates **pairs** or **sixes** absent from all three sources and
  `new_source` divides those cases by active writer. At +1 `unknown_in_new_pair`
  identifies which side of the absent pair was unavailable in training.
  `left_unknown` distinguishes the first and subsequent uses of a
  training-absent left Mass in the article. The letter variants require two
  alphabetic Masses. A new pair with `unavailable` next Mass cannot be written
  by a procedure restricted to observed Masses.
- Within new sixes, `T_` examines training alone and `all_` uses the union.
  `largest_piece` measures the longest available piece wholly within the answer.
  `after_last` gives the greatest number of initial answer positions observed
  together with the final supplied Mass. `pieces_needed` allows a different
  source and location for each piece. A zero means that at least one Mass could
  not be supplied individually. `internal_new_pairs` counts the absent ordered
  adjacent pairs inside the six. `new_first_pair` asks whether the pair from the
  prompt into the answer was absent.

## What the writer issued

[Coverage](results/dev/coverage.tsv) includes **real changes from One in the
respective sparse ledger**. An omitted entry uses One, which copies the
following training positions and cannot supply a fresh pair or six. `eligible`
counts real next or six-position offers with at least that many real positions
available. `seen` and `new` divide all real offers in those ledgers, including
premature continuations. `new_hit` therefore counts all successful fresh
proposals.

[New answers](results/dev/new.tsv) describes all fresh proposals from the
combined writer. `written` and `eligible` preserve the same distinction. `exact`
requires complete agreement on the applicable positions. The units of `forms`
are ordered pairs including the last visible Mass or the six newly written
Masses. `first_hit` is a success on the first proposal of that group in its
article. `disjoint` takes the earliest success and skips openings whose answer
interval intersects it. `best_page` and `ten_pages` count successes in the one
and ten most productive articles.

Groups can overlap. In particular, `also_reversed` means that at least one new
adjacent pair was available in the opposite direction in a source,
`all_reversed` that every new pair was. `new_first` and `new_inside` treat the
outer and inner links separately. `crossed` and `pieces` are the proposal
versions of `all_after_last` and `all_pieces_needed`. `clear` and `overlap` use
the same paragraph screen as the exposure table. Rows with no proposals are
omitted.

## One exchange and later continuation

Under `flanks` in [new answers](results/dev/new.tsv), X is the supplied
Collection and Y the replaced one. `inside`, `reaches_end` and `partial_X`
concern the sixth position of a reply. They mean X ends before it, ends at it,
or continues beyond it. `both_prior` requires prior occurrences of X and Y
within their respective paragraphs before the matching last three. The
[flank search](flanks.md) reports a series of alternative witnesses.

| Group       | Required match                                                                                                      |
| ----------- | ------------------------------------------------------------------------------------------------------------------- |
| `any`       | Some substitution with at least one unchanged position at the right                                                 |
| `other`     | Such a witness outside the original training article                                                                |
| `trimmed`   | Another article with distinct Masses at both edges of the substituted spans                                         |
| `recurs`    | Another article with both substituted spans also present before the common final three in the respective paragraphs |
| `same`      | Another article using the recorded X at the recorded placement                                                      |
| `different` | The same X and placement with a different Y, in another article                                                     |
| `learned`   | A witness to `different` with both spans previously present in the respective paragraphs                            |

Each `no_` group gives the complement. Width suffixes refer to possible
witnesses, which can satisfy several width relations at different sites.
`X_wider`, `X_narrower` and `same_width` describe the actual exchange, one per
issued six.

[Further](results/dev/further.tsv) contrasts the unmodified donor, the actual
exchange with the correct position change, and the written six followed by the
donor from its unadjusted +7. `at_seven` checks one position even if an earlier
word was wrong. `seven` and `twelve` require every position to agree and enough
real author positions. Their `through_` variants accept exact shorter
continuations ending together.

[Reopenings](results/dev/chains.tsv) pairs each decision with choosing again
after six. `finish` keeps all of X, `following` keeps the first donor position
after it too, `fixed` keeps the same shifted passage to twelve. These use
exactly the [same openings](chains.md), including all proposals and the subset
that began with an exact six. `first` selects the first fresh six proposal per
article, before checking agreement or length. `exact_first` requires that first
proposal to be correct.
