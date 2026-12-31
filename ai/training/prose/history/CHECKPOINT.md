# History handoff

Development is [frozen](frozen.sha256). No test inputs have been opened. Wait
for explicit shared test release. Use the repository root, Python 3.12+, g++
with C++20, little-endian, about 12 GiB additional scratch and the
[shared prose files](../files.md).

With the training index, training pages and prepared test paragraphs available,
run the local stage. It needs no literal or overlap results.

```sh
set -e
f=ai/training/prose/history
d=tmp/symbols/prose/history
(cd "$f" && sha256sum --check frozen.sha256)
python3 -m ai.training.prose.history.run local test
```

Once both literal files and both witness streams are sealed, produce replies.

```sh
for stage in write slots revisit restrict extract tie elect roles clues
do
    python3 -m ai.training.prose.history.run "$stage" test
done
```

In `$d`, `test.change` is the primary column decision relative to One column.
`test.sixchange` is the primary whole decision relative to One whole. `extract`
publishes J-rest, E-rest, E-rare, E-top and J-phrase. `elect` publishes eight
more including J-full, all relative to One column. `roles` publishes J-elected
**relative to J-full**.

With overlap `test.rows` and `test.six` sealed, finish scoring and verification.

```sh
for stage in score focus replay probe repeat ballots placed layers signals
do
    python3 -m ai.training.prose.history.run "$stage" test
done
python3 -m ai.training.prose.history.audit test
python3 -m ai.training.prose.history.publish test --independent
python3 -m ai.training.prose.history.publish test
cp -r "$d/report/test" "$f/results/"
(cd "$d" && sha256sum --check "$OLDPWD/$f/results/test/outputs.sha256")
```

Stop on any failure. Update README with `focus all next`, `sixfocus all six`,
through-End, controls and newly constructed sixes. See
[score definitions](reproduce.md).
