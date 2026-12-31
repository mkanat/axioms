# Checking the blind reading packets

The [replay](replay.py) uses only the Python standard library and the files in
this directory. It starts from the
[paired introductions](../../../corpus/simple/plan.md), the alignment
nominations and the writer's free continuations. It does not import the program
that selected the panels or assigned the tickets.

After producing the writer ledgers and reading packets, run from the repository
root.

```bash
python3 -m unittest ai.training.simple.reading.audit.test_replay
python3 -m ai.training.simple.reading.audit.replay dev
python3 -m ai.training.simple.reading.audit.replay calibrate
python3 -m ai.training.simple.reading.audit.replay dev --pilot
python3 -m ai.training.simple.reading.audit.replay calibrate --pilot
```

Use `--original` to check the archived 24-reader grounding packets and, with
`--pilot`, the first Flow packets as well, if available. The replay writes a
private assignment table under `tmp/symbols/simple/reading/audit/` for each
split. The table links tickets to articles and writers and contains a digest of
each display. Keep it away from readers.

The [input checks](inputs.py) compare complete openings against all preceding
ordinary introductions and Simple paragraphs, adding each page after checking
both of its introductions. They also check writer coverage, stops and
abstentions. The [article draws](selection.py) and
[number exchanges](numbers.py) rebuild the samples, including the local
observations in Simple training. The [assignment checks](assignments.py) then
reproduce every anonymous JSON line, its order, each packet digest and the
complete private assignment table. Each answered option must have two distinct
readers. A reader seeing a shared Flow display cannot receive another option
from any article it covers. A grounding reader cannot see the same opening,
continuation and stop twice, even in combination with different source passages.

## Development check

All six views matched byte for byte in both the pilot and the final development
runs. Each figure below counts a reader's assignment to a display. An article
can contribute several displays. These checks used no judgments.

| Writer | Split     | Visible | Hidden | Flow | Grounding | Number | Balanced | Total |
| ------ | --------- | ------: | -----: | ---: | --------: | -----: | -------: | ----: |
| Pilot  | dev       |     576 |    576 |  866 |       992 |    576 |       48 | 3,634 |
| Pilot  | calibrate |     576 |    576 |  864 |       990 |    576 |      576 | 4,158 |
| Final  | dev       |     576 |    576 |  794 |       920 |    576 |       48 | 3,490 |
| Final  | calibrate |     576 |    576 |  814 |       940 |    576 |      576 | 4,058 |

The [revised Flow assignment](../checks.md) saved 126 tickets per split. A
single Start display occurred on 64 articles. The original packets repeated it
as many as 11 times for one pilot reader on development and nine times on
calibration. No revised packet repeated a complete display. A reader pair's
opinion on that one display still contributes to 64 article results.

The [grounding revision](../allocation.md) redistributed the same tickets. Every
archived 24-reader grounding packet repeated a reply. For the final writer the
largest counts of one reply in one packet were eight on development and eleven
on calibration. Each of the 128 new packets per split contained seven or eight
assignments, all with different replies. The 460 distinct development displays
represented 397 different replies, and the 470 calibration displays
represented 407.

After **both** held-out splits have been released, `--released` enables
verification of the public packet and assignment manifests. Add `--ratings` to
check task identifiers, request contents, response files, their digests, ticket
order and rubric codes. The files can establish the allocation and consistency
of the answers. They cannot establish what a reader remembered.
