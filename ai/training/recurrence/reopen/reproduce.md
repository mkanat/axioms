# Reproduce the repeated decisions

Run from the repository root. We used Python 3.14 on Linux, the standard library
and g++ with C++20. For prompt mode, start with
[the English Wikipedia introductions](../../corpus/README.md). Build these two
training tables once.

```sh
python3 -m ai.training.completion.build_large encyclopedia
python3 -m ai.training.recurrence.align
```

With those tables available, try any nonempty prompt. Several prompts can share
one loading of the training positions.

```sh
python3 -m ai.training.recurrence.reopen.draw \
    --prompt 'Meadbrooke Harbor is a village in' \
    --prompt 'The first elected mayor of'
```

The [writer](roll.cpp) uses the same observations as the
[parent study](../README.md). It makes each decision on the prefix it has just
written. The reported limit is 36 new positions. An abstention means fewer than
three training pages support the last Mass. A cycle message identifies a
[repeated state](plan.md#when-does-repetition-prove-an-endless-cycle). None of
these outputs verifies facts.

## Evaluation

Start with the parent tables,
[complete article indices and overlap checks](../../corpus/articles/positions.md),
[all literal openings](../suffix/README.md#reproduce) and
[the closest comparisons](../structure/reproduce.md) through the two `.nearest`
files. The first seven entries of [development.sha256](development.sha256)
identify the development inputs. The additional raw files here live in
`tmp/symbols/recurrence/reopen/`. Allow about 6 GiB of available memory and 500
MiB of extra disk. Sequential execution keeps the large lookups separate. The
article scans map files larger than their working sets.

```sh
set -e
r=ai/training/recurrence
d=$r/reopen
for f in "$r" "$r/suffix" "$r/structure" "$d"
do
    sha256sum -c "$f/before.sha256"
done
sha256sum -c "$d/audit.sha256"
python3 -m unittest ai.training.recurrence.reopen.test_reopen
for split in dev test
do
    python3 -m ai.training.recurrence.reopen.draw "$split"
    python3 -m ai.training.recurrence.reopen.draw "$split" --write
    if [ "$split" = test ]
    then
        sha256sum -c "$d/issued.sha256"
    fi
    python3 -m ai.training.recurrence.reopen.verify "$split"
    python3 -m ai.training.recurrence.reopen.chain "$split"
    python3 -m ai.training.recurrence.reopen.report "$split"
    python3 -m ai.training.recurrence.reopen.assess "$split"
    python3 -m ai.training.recurrence.reopen.prior "$split"
    python3 -m ai.training.recurrence.reopen.exchange "$split"
    python3 -m ai.training.recurrence.reopen.audit "$split"
done
sha256sum -c "$d/development.sha256"
sha256sum -c "$d/results.sha256"
```

The [plan](plan.md) and implementation were recorded in
[before.sha256](before.sha256) after development. The test draw and direct
writing were recorded in [issued.sha256](issued.sha256) before scoring the
repeated test decisions. Previous experiments had used the same test pages. The
digests identify files for replay.

In development a repeated draw briefly exposed a partial file during replay. The
completed prompts were byte-identical. We changed the draw to stage files before
replacing them and verified all 215,991 development decisions again before
running test.

The [additional audit](audit.py) was written after the plan and registered
separately in [audit.sha256](audit.sha256). It reruns the literal searches
against the sequential training text with the
[independent scanner](../structure/check.cpp). The two checks share
tokenization, encoding and the set of inspected replies. Only the main search
reads occurrence lists. Require agreement on every new reply, the training match
counts and the six-token piece counts.

## What the tables count

- [Hits on development](dev.hits.tsv) and [test](test.hits.tsv) give exact
  continuations and numbers of pages with a hit. Each opening counts once in
  `all`. The `gate` panel restricts to initial invocations of Move by Prefer.
  The `clear` and `clear_gate` panels apply the training overlap screen to each.
  A numeral requires that many real tokens left. The target `next` includes the
  final End. The target `end12`, for example, requires at least twelve real
  tokens left and scores the entire remainder including End.
- [Contrasts on development](dev.pairs.tsv) and [test](test.pairs.tsv) compare B
  with A. A gain means only B is correct, a loss only A. `after_gain` and
  `after_loss` require a correct shared first call, using six tokens when
  comparing one and six. `plus` and `minus` count pages by net sign. `best` and
  `worst` are the largest and smallest net change on a page, including zero. For
  the three movement comparisons, `copied` counts runs reaching their first
  copied position at or before the first wrong answer within the target. `exact`
  counts hits among those and `later` counts such hits first copying X on a
  later call. `at_x_gain` and `at_x_loss` require the writers to diverge at the
  first copied position in the deciding call. NA indicates an inapplicable
  check.
- [Direct writing on development](dev.roll.tsv) and [test](test.roll.tsv) uses
  one opening per sampled page. `after_error` counts calls after at least one
  incorrect output. Other outcome counts refer to runs. `copied_later` means a
  second or subsequent call copied X. `copied_twice` means two or more calls
  copied X. End can be early, on time or late. `can_end` means there is room for
  the correct End within 36 positions. `exact_6` and `can_end_6` additionally
  require six or more real tokens left. `later_abstain` means an unanswered
  position after at least one actual addition. `unseen` counts those immediately
  after a spelling absent from training leads. The `limit` counts runs producing
  36 real tokens. A periodic `tail` and a certified `loop` are different tests.
- [Reuse on development](dev.prior.tsv) and [test](test.prior.tsv) counts exact
  runs of k real tokens in `exact` and its `clear` subset. Here `broad` and
  `gate` instead refer to direct writing and include every sampled reply
  reaching twelve real tokens. The `paragraph` count includes the leads. The
  `new` count excludes any training paragraph match and any match in the
  original prompt. Its subsets include exact answers, replies with a copied X,
  and replies whose six-token pieces were all individually seen in training.
- [Single exchanges on development](dev.exchange.tsv) and
  [test](test.exchange.tsv) examine the new exact runs with X. Omit multiple
  transfers, partial transfers and those extending beyond the initial opening
  from the exchange check. Among `complete`, `donor` requires the entire
  continuation around the recorded return in its supporting row. `whole`
  requires the entire opening and continuation anywhere after exchanging both
  Xs. `lead` requires this at the start of a training introduction. `both`
  intersects donor and whole. The `events` column counts distinct page, position
  and width triples in `complete`.

## How to check an individual answer

[Draw](draw.py) saves visible prefixes and independently numbered new spellings.
The resulting `.trace` is ordered by zero-based page row, writer in the order of
the [plan](plan.md), then call. Each line gives row, current cut, writer number,
supported suffix width, return offset in the proposal (6 for none) and the
issued token IDs. A blank reply is an abstention. Zero is End.
[Replay](verify.py) submits these same extended prompts to the original compiled
writers. It includes calls after mistakes. [Scoring](assess.py) checks each
still-correct history against [the exact-run count](chain.py).

The `.chain` file gives one line per nonempty opening with row, cut, number of
real positions left, three return offsets in order Prefer, Step, Near and six
correct-run lengths including any correct End. It uses the original parent
proposals. To find new correct runs, see the `exact` entries in `.new_replies`.
These give panel, row, cut, length, correctness and writer numbers. The separate
prompt vocabulary is local to the direct sample.
