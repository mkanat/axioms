# Does a proposed End deserve special treatment?

The [opening vote](../README.md) gained 4,554 exact sixes on the development
articles. Include earlier End in the target and the gain shrinks to 2,954. What
happens if End is itself a proposed position to check before writing? We used
the [paper's idea of End as an origin](../../../../symbols.md#direction). All
decisions here use the observed prompt and the two proposed replies. The author
has supplied no information about how much text remains.

We began this comparison **after** seeing the original development outcomes. The
[plan](plan.md) fixes the additional writers before breaking the errors down by
stopping point. All share the same One fallback outside the original 618,438
development switches.

## Which disagreement matters?

Call the original opening choice A. An End proposed within the six positions
gives the number of ordinary tokens before that End. If neither reply proposes
an End, both counts are six. The primary additional rule accepts A whenever
these counts agree or when the opening vote proposes a return of X. Otherwise
keep One.

The numbers below are gains over One. Next position includes End. Exact six
requires six ordinary reference positions. Through End requires exact agreement
up to and including an earlier End or all six ordinary positions.

| Development choice on a disagreement |       Next |  Exact six | Through End |
| ------------------------------------ | ---------: | ---------: | ----------: |
| Keep A, the original                 |    +10,357 |     +4,554 |      +2,954 |
| **Keep A only on a return**          | **+9,355** | **+4,028** |  **+3,941** |
| Always keep One                      |     +9,274 |     +3,825 |      +4,188 |
| Use One if it proposes End           |    +11,089 |     +3,596 |      +7,122 |
| Use One if A proposes End            |     +8,324 |     +4,783 |         −72 |

The primary check changed 103,809 replies. Through End it gained 5,087 and lost
4,100 against A. It also gave back 526 exact sixes and 1,002 next positions.
Among the **later paragraphs** its through-End change against One was −162,
compared with −1,362 for A. Within first paragraphs the corresponding gains were
4,103 and 4,316.

A shorter reply can win exact matches and introduce many premature stops. On the
67,317 requests where only One proposed an End, 56,934 actually had six or more
real positions remaining. Even so, One matched **5,218** whole replies against
A's **958**. Where only A proposed an End, A matched **3,163** whole replies
against **229** for One. In this second group 30,315 of 37,124 references had at
least six real positions. The score gives full credit to a correct immediate
stop and no partial credit to a five-position match followed by one error. A
good through-End comparison alone is poor evidence for the ability to continue
prose.

## Is it enough to copy X into One?

The opening may give the writer a Mass it can reuse. That alone says little
about where it belongs or how to place other words. Use exactly the same 50,676
original return decisions. The controls are told whether to attempt a return.
Two are also told the chosen offset h. Words after the sixth position or an
earlier End are discarded.

| Development reply on return decisions  | Next, of 50,676 | Exact six, of 46,948 |
| -------------------------------------- | --------------: | -------------------: |
| Unedited One                           |          18,216 |                1,186 |
| Prepend X to One                       |           4,013 |                    1 |
| Insert X at h in One                   |          19,865 |                  812 |
| Overwrite positions of One at h with X |          19,982 |                2,615 |
| Use the whole opening vote             |          21,114 |                4,291 |

An insertion cannot go beyond End. Overwriting cannot remove End. If an edit is
impossible the control keeps One. Recovering some of the sixes by overwriting
shows the importance of the supplied Mass. The remaining gain also depends on
the choice of witness and its other positions. See
[the worked examples](../examples.md) and the
[separate test beyond the voted positions](../following/).

## Reproduction

After [running the opening transfer](../reproduce.md), run

```sh
python3 -m unittest ai.training.prose.opening.endings.test_endings
for s in dev test
do
    python3 -m ai.training.prose.opening.endings.proposals "$s"
    python3 -m ai.training.prose.opening.endings.score "$s"
done
```

[The proposal writer](proposals.py) emits ordinary seven-integer overrides with
One as fallback in `tmp/symbols/prose/opening/endings/`. `guard` is the primary
check. `agree`, `respect` and `question` are the other three checks in table
order. `start`, `insert` and `overwrite` are the three direct edits. The local
`one` records the unedited literal reply at each original switch. `requests`
gives four unsigned 32-bit values per switch, its request number, paragraph, cut
and h (six for no return).

[The scorer](score.py) checks changes in the common first, six and full counts
for the original and primary additional policies. In
[the local development table](results/dev.counts), `first`, `six` and `through`
are absolute scores in the named group. Paired changes, wins, losses and article
gains or losses compare **through End** against A. Each `remaining_` group uses
the author's number of ordinary positions still available, capped at six.
[The common table](results/dev.total) compares `guard` to One on every
development opening.
