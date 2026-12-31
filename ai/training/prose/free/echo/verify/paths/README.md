# How early must a writer reconsider a repetition?

A change at the moment the phrase would repeat often comes too late. In 84
development drafts from the random panel with repeated sixes, the signed writer
avoided repetition at the original length or longer in **32**. Considering
**every** eligible choice at that step and later, only **35** could do so.
Allowing a change in just one preceding block raises the ceiling to **51**.

## Count possible completions

Apply the [plan](plan.md) to the [same original drafts](../../../plan.md). Each
decision commits up to six real positions. An earlier End or abstention stops
the draft. Whenever a prefix admits several eligible offers, continue once with
**each distinct reply**. The next ballot always sees the choice on that
particular path. The permitted words come from
[the same proposals](../offers.py). Only the ordering among them has been
released.

Stop extending a path when any six real positions would recur. If the only
possible continuations all repeat, record the last acceptable prefix as blocked.
Count as complete a path that reaches a proposed End or the 36-position cap
without a repeat. Keep abstentions separate.

For an original draft, suppose the second occurrence of its first repetition
finishes with the 21st word. It falls in the block spanning words 19–24. An
alternative to the current decision must preserve all 18 previous words. A
change one step earlier preserves the first 12 words. For each successful path,
count its initial full sixes identical to the original. The largest such count
among all successes tells how late a change could have worked.

This procedure is exhaustive. Words alone determine future offers for this
comparison. Equal replies share the same successors, regardless of which ballot
offered them. Every extension of a repeated six still contains that repetition,
and a continued path gains six positions at every step. Thus dropping repeated
branches, merging identical replies and enumerating at most six decisions covers
all successful outputs under these restrictions. The observed rules using past
training origins are outside this argument.

## Development

Each denominator counts original Combined drafts with a repeat. These are 84 of
9,011 on the random draw, 166 on the separate dispute draw and 384 on the move
draw. The second and third panels select for disagreement with a literal
continuation. A repeated six can be intentional in the author's prose. The
criterion here only measures the ability to avoid one.

| Panel   | Drafts | Signed | Never | At repetition | One step earlier | After the first six | From the start |
| ------- | -----: | -----: | ----: | ------------: | ---------------: | ------------------: | -------------: |
| Random  |     84 |     32 |    33 |            35 |               51 |                  53 |             54 |
| Dispute |    166 |     84 |    85 |            87 |              136 |                 144 |            150 |
| Move    |    384 |    234 |   234 |           238 |              310 |                 332 |            349 |

The first two results are actual drafts. The four rightmost columns count
possible decisions. All require a complete path with at least the original
number of real positions. One step earlier still protects the first six. Even
matching the exact length and stopping decision, one earlier step raises the
count in the move sample from 225 to 297.

| What the writer can do at the moment of repetition | Random | Dispute | Move |
| -------------------------------------------------- | -----: | ------: | ---: |
| Every available offer repeats immediately          |     34 |      16 |   24 |
| Can avoid it now but every route repeats later     |      0 |       1 |    4 |
| Can finish only by ending earlier                  |     15 |      62 |  118 |
| Can finish without shortening                      |     35 |      87 |  238 |

There were no abstention leaves at that decision or later in these development
cases. Allowing an early End gives a substantially different answer. In the move
panel 356 drafts can reach some clean ending or the cap, of which 118 need a
shorter ending. A ceiling on repetition avoidance says nothing about whether a
path makes sense or keeps the subject.

## Reproduce

After [the independent audit](../) and issuance, run from the repository root.
Substitute `pilot` to check the procedure against the small rehearsal.

```bash
d=ai/training/prose/free/echo/verify/paths
sha256sum -c "$d/before.sha256"
python3 -m unittest ai.training.prose.free.echo.verify.paths.test_paths
python3 -m ai.training.prose.free.echo.verify.paths.run dev > "$d/dev.tsv"
```

[The complete development table](dev.tsv) gives the number of real positions
already written before the first repeat step in `h`. Within each such group
`stage` sets the earliest change allowed. `blocked_now` always refers to the
original repeat step, while `blocked_only` means that at the chosen stage all
routes eventually block. `end` and `cap` can both be possible for the same
draft. `finish` is their union, `long` requires at least the original word count
and `same` preserves the length and stopping reason exactly. The counts for
signed and never are the same across stages because those are actual outcomes.

[The enumerator](run.py) also checks every observed clean signed or never draft
against the enumerated leaves. Whenever never does repeat, it checks that every
eligible offer at that point repeats. The development run visited 1,032, 2,426
and 6,067 ballot states respectively in the three panels. In total no single
opening needed more than 49 distinct ballots.
