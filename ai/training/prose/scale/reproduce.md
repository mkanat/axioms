# Reproducing the prose scale study

Run the modules below from the repository root with Python 3.12 or later and a
C++20 compiler. The [plan](plan.md) specifies the training draws, common
openings and all comparisons. Prepare the
[shared paragraphs and index](../literal/reproduce.md) first. For a rehearsal,
use the [shared pilot](../pilot.py) and append `--pilot` to the scale commands
using `dev` as the evaluation split. Pilot files already present and pending
full stages are listed in the [checkpoint](CHECKPOINT.md).

## Training subsets and openings

```sh
m=ai.training.prose.scale
part=dev
python3 -m "$m.draw" train
python3 -m "$m.build" project
python3 -m "$m.build" prepare
python3 -m "$m.build" check
python3 -m "$m.draw" "$part"
```

[Draw](draw.py) records the group and opening hashes. [Build](build.py) projects
both ladders and prepares each subset's index and writer inputs. The shared
index supplies the full endpoint. [Build](build.py) also exposes `warm` to
install the compiled live readers and `--tag` for selected prepared subsets.

## Writing and verification

Run issuance before reporting. Use the same stages on each full split.

```sh
python3 -m "$m.write.run" "$part"
python3 -m "$m.write.report" "$part"
python3 -m "$m.compact" train
python3 -m "$m.compact" "$part"
```

- The [writing plan](write/plan.md) describes the main, dense and free
  questions. [Support lookup](write/support/run.py) uses existing issuance. The
  separate [reading study](write/reading/plan.md) has
  [packaging, collection and scoring commands](write/reading/run.py).
- The [halves and pool checks](checks/plan.md) use `checks.scan rows`,
  `checks.scan index`, `checks.compare "$part"` and `checks.census "$part"`
  under the same module prefix. The scripts describe the
  [independent scan](checks/scan.py), [paired recount](checks/compare.py) and
  [decisive contests](checks/census.py).
- The [reach protocol](reach/plan.md) runs `reach.run "$part"` after issuance
  and then `reach.audit "$part"`. [Run](reach/run.py) can perform the prepare,
  pairs, segments and score steps separately.
- The [copies control](copies/plan.md) runs `copies.prepare` once,
  `copies.run "$part"` to issue and `copies.report "$part"` to compare. See the
  [invariant checker](copies/invariants.py) for the repeated-article
  representation.
