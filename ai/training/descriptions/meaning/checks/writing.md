# Using the observations to check previously issued writing

This join was requested **after** sealing the comparison groups and the
inventory draw. At that time neither lexical evidence nor blind responses had
been inspected, and the reserved training articles were still closed. It adds a
separate descriptive use of the judgments. It changes no eligibility, selection,
reading instruction or primary score. Keep this output away from discovery and
generation. Issue the writing outputs first.

To reproduce the [join](readers.py) after the ordinary
[scoring commands](reproduce.md), use the same shell variables.

```bash
sha256sum --quiet -c "$src/export.sha256"
python3 -m unittest "$pkg.test_readers"
python3 -m "$pkg.readers" --ratings "$bare" --inventory "$draw" --context "$passages"
```

The output `$work/readers.tsv` has one row per combination of four keys and four
result fields.

| Field    | Interpretation                                                          |
| -------- | ----------------------------------------------------------------------- |
| `source` | Entire paragraph expression, case folded                                |
| `target` | Entire proposed description expression, case folded                     |
| `sample` | `inventory`, `rival`, `cross`, `passage_disputed` or `passage_repeated` |
| `arm`    | P for the discovered assignment, R for its comparison                   |
| `a`, `b` | Responses in the two anonymous reader streams                           |
| `close`  | Both readers assigned S, N or L                                         |
| `same`   | Both readers assigned S                                                 |

Use **inventory, P** for the broad descriptive comparison. It includes the
single reading of a pass 3 item drawn twice in the [type study](inventory.md).
Report results for **rival, P** and **cross, P** separately. These are selected
sets with different controls. A given pair may have separate readings in
different sets. Within the passage study a question eligible for both sets
appears with both set names and identical replies.

The first letter of a passage response evaluates the connection in the new
paragraph and the second concerns applicability to its subject. Only the first
letter contributes to `close` and `same`. These judgments involve a specific use
in the reserve. The isolated readings are for whole expressions with any
established use in English. Keep the two interpretations distinct. A connection
between a reader's judgment and later writing would leave open how much could be
due to training support, width or opportunities to make that change.
