# Writing from two separate collections of text

Give the writer one complete rendering and an opening in a second edition. How
much of the continuation can it write from corresponding passages it has had to
discover for itself?

The [study](../) compares several ways of finding pairs of passages. Here we
turn the selected pairs into observations of where a word or longer Collection
could stand in another wording. One learned exchange can affect the next one,
both by consuming a different amount of the source and by changing the Masses
already in the target.

- The [plan](plan.md) distinguishes discovered and editorial associations.
  [The interval rules](../../write/procedure.md) specify exactly how to use
  them, including how to choose among competitors.
- The [interface](interface.md) specifies seven writers, their inputs and
  outputs, the scoring populations and the signs of the paired comparisons. The
  main study reports the book and direction comparisons.
- The [resumption experiment](resume/) changes only how the writer locates
  itself after a six-position opening of its own making. A later occurrence of
  one word can make it omit a whole clause.

## Checking the old editions

Both directions between the Bible in Basic English and Young's Literal use
22,875 training passages and 3,327 development passages per direction. With the
full editorial pairing we reproduced every shared field of the earlier writer's
output at **188,901 nonempty openings**, including all seven continuations. This
includes the 91,813 openings from Basic to Young's and 97,088 in reverse. Prompt
order and the order of the training rows changed.

Here is what the new pairings did on these same development books. The
[common comparison](../) contains the full results and separate fresh test.

| Training and writer                   | Next six of 148,978 | Hard six of 77,062 | Whole changed passage of 6,598 |
| ------------------------------------- | ------------------: | -----------------: | -----------------------------: |
| First discovery, Strong               |               5,377 |                261 |                              8 |
| Second discovery, Strong              |               5,522 |                306 |                              6 |
| Second, Limited to a first change     |               4,569 |                 51 |                              3 |
| Second, literal Seed alignments       |               5,288 |                231 |                              8 |
| Same two inventories shuffled, Strong |               2,459 |                  0 |                              1 |
| Full editorial pairs, Strong          |               5,546 |                306 |                              6 |

For hard sixes, training on the second discovery gained 63 and lost 18 against
the first. Allowing further exchanges gained 255 and lost none against Limited.
The equal totals of 306 for second and full editorial pairings hide 39 gains and
39 losses. A hard six was still rare, about 0.40% of eligible openings.

From the empty opening, second matched only 45 of 6,654 complete renderings.
Copying matched all 56 cases where the two editions were identical. Only six of
the 45 successes with second needed different wording. Local improvements can
coexist with very poor whole-passage writing.

## Reproduction

Run from the repository root with Python 3.12 or later and a C++20 compiler.
First prepare the common cohorts and their training conditions as described by
the [main study](../). The two development directions below use the old
editions. Supply all the test directions together for the test run. The main
inputs and forecasts stay under `tmp/symbols/editions/unpaired`.

```sh
d=ai/training/editions/unpaired/write
m=ai.training.editions.unpaired.write
x=tmp/symbols/editions/unpaired/write
sha256sum -c "$d/before.sha256"
sha256sum -c "$d/resume/before.sha256"
python3 -m unittest "$m.test_write" "$m.resume.test_resume" "$m.resume.test_judge"

set -- bbe-ylt ylt-bbe
for direction do
  python3 -m "$m.run" "$direction"
  python3 -m "$m.resume.run" "$direction"
done
for direction do
  sha256sum -c "$x/$direction/forecasts.sha256"
  sha256sum -c "$x/$direction/resume/forecasts.sha256"
done
for direction do
  python3 -m "$m.score" "$direction"
  python3 -m "$m.resume.score" "$direction"
done
python3 -m "$m.resume.report" "$@" --out "$x/pilot"
```

If the earlier [paired study](../../write/) development ledgers are present,
also run `python3 -m ai.training.editions.unpaired.write.legacy`. It checks
whether reassigned token numbers and reordered training rows or prompts changed
any of the shared fields on the two old directions.

A single training file is sufficient for interactive use after compilation.
Supply a complete source and a visible target prefix, separated by a tab, with
each punctuation mark on its own token. An empty target prefix asks for the
whole passage. For example, this uses only two deliberately provided exchanges.

```sh
printf 'we hurried home soon .\twe hurried to our house soon .\nwe walked home together .\twe walked to our house together .\n' > "$x/example.tsv"
printf 'we will walk slowly back home and talk to max before noon .\t\n' | "$x/program" "$x/example.tsv"
```
