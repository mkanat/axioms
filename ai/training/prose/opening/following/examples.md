# What the second decision sees

These selected development examples show different outcomes among
[all scored events](README.md). The text is adapted from the linked revisions by
English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We separated
punctuation, folded case in generated text and marked the two decisions as
separate lines.

## Returning to the origin twice

Request 1,192,440 starts with
[Riachuelo Futebol Clube](https://en.wikipedia.org/w/index.php?oldid=1283708116).
Its first supporting witness comes from
[Belo Jardim Futebol Clube](https://en.wikipedia.org/w/index.php?oldid=1280873698).
Keep punctuation in the count.

| Position                   | What is in the paragraph being written   |
| -------------------------- | ---------------------------------------- |
| Visible at first           | Riachuelo Futebol Clube , commonly known |
| Writer supplies            | as riachuelo , is a brazilian            |
| Original rule called again | football club based in riachuelo ,       |

The first vote has 58 supporters when the returning Collection takes one
position, `riachuelo`. In the first supporter it takes two, `belo jardim`. From
the point after the first six generated positions, four choices illustrate what
has been learned.

| Decision                                                      | Second block                           |
| ------------------------------------------------------------- | -------------------------------------- |
| Read from the same six-position offset in the first supporter | brazilian football club based in belo  |
| Account for the shorter name before resuming                  | football club based in belo jardim     |
| Restart One on the actual generated prefix                    | professional footballer who plays as a |
| Reconsider the entire generated prefix                        | **football club based in riachuelo ,** |

The restarted writer can now use positions that it generated itself, including
the first return. It again chooses a vote in which the opening will return, with
19 supporters. The earliest supporter happens to be from the same training
article as before. The writer transfers another occurrence of that name, now at
offset four, and has room for the comma after the shorter name. Both
six-position blocks match. The [second vote audit](again.md) asks how often this
mechanism operates.

## Try a different name

With the Wikipedia training index and original opening tables in place, repeat
that continuation and change just the initial name. The
[live program](../../live/) accepts arbitrary text. This demonstration uses its
opening rule again after six positions. It does not require the held-out
articles.

```sh
python3 -m ai.training.prose.live --limit 12 --stride 6 --trace --rule opening \
  'Riachuelo Futebol Clube , commonly known' \
  'Orivessa Futebol Clube , commonly known' \
  'Orivessa Nairu Futebol Clube , commonly known' \
  'Orivessa Nairu Quavica Futebol Clube , commonly known'
```

The last three inputs are alterations for examining the writer. They offer no
information about the existence or location of any club. Training includes
`nairu` but neither `orivessa` nor `quavica`.

| Opening                | First six                      | Next six                                  |
| ---------------------- | ------------------------------ | ----------------------------------------- |
| Orivessa               | as orivessa , is a brazilian   | football club based in orivessa ,         |
| Orivessa Nairu         | as orivessa nairu , is a       | brazilian football club based in orivessa |
| Orivessa Nairu Quavica | as orivessa nairu quavica , is | **a species of flowering plant in**       |

The one-position change leaves both vote counts unchanged. In the two-position
version the second vote puts a return in the last position allowed by the limit.
At three positions the generated ending `quavica , is` makes another match
impossible. The minimum frame requires three positions at the cut and one of
them has never occurred in training. One keeps only `, is` and follows a vote
whose earliest supporter comes from
[Acacia atkinsiana](https://en.wikipedia.org/w/index.php?oldid=1267612482). The
change from a sports club to a plant shows what the shorter alignment lost.

## When the new name is longer

Request 4,373,685 in
[Solothurn West railway station](https://en.wikipedia.org/w/index.php?oldid=1333644597)
ends the prompt at `German :`. The first supporter comes from
[Buckten railway station](https://en.wikipedia.org/w/index.php?oldid=1254392222).

| Origin            | First six positions            | Next six at a fixed offset             |
| ----------------- | ------------------------------ | -------------------------------------- |
| Witness           | Bahnhof Buckten ) is a railway | station in the municipality of Buckten |
| Writer and author | bahnhof solothurn west ) is a  | railway station in the municipality of |

The word `railway` has moved into the second block. Both ways of reading from
the first supporter begin with the same generated six. Only one puts `railway`
in the next position. The new vote with alignment also gives the correct
continuation with support from 389 of 593 original voters.

## A spelling that the new literal lookup cannot use

Request 19,617,870 in
[Pullalacheruvu](https://en.wikipedia.org/w/index.php?oldid=1340606300) has a
prompt ending in `Andhra Pradesh . It`. The writer supplies
`is the mandal headquarters of pullalacheruvu`. Its last position has no
training occurrence, so starting the literal lookup over on that text produces
no reply. The original vote's nine supporters offer seven votes for
`mandal in markapur revenue division .`. That is correct. The first witness was
[Ardhaveedu](https://en.wikipedia.org/w/index.php?oldid=1340600722). Both names
occupy one position. Keeping the first witness alone also works here.

## The new vote can displace a correct continuation

In
[Tang dynasty in Inner Asia](https://en.wikipedia.org/w/index.php?oldid=1346024307)
request 17,267,218 the first vote supplies `the expansion of the tang dynasty`.
The earliest supporter,
[Qing dynasty in Inner Asia](https://en.wikipedia.org/w/index.php?oldid=1319699901),
would continue correctly with `' s realm in inner asia`. Two of the three
supporters supply `' s realm and influence in` instead, winning the new vote.
The generated prefix itself was right. The next vote still fails.

## Inspect these examples

Run after generating and scoring the [primary view](reproduce.md).
[The viewer](show.py) also takes `--view edge` to start the second decision
immediately after the generated X.

```sh
python3 -m ai.training.prose.opening.following.show dev 1192440 4373685 19617870 17267218
```
