# Reproducing the reference check with the published parser

**Use [current.sha256](current.sha256) in place of
[before.sha256](before.sha256) in the [original commands](reproduce.md)**. The
first thirteen rows are identical. The latter manifest is a historical record.
Its final line refers to an unavailable earlier revision of a shared header.

We froze the [plan](plan.md) at 12:19 UTC and the first implementation at 12:25
UTC on 2026-12-31. While the large reads were paused, the
[shorter-return study](../../../returns/shorter/links.md) added the
`declined_group` reporting category to its
[shared header](../../../returns/shorter/labels.hpp). Before either development
or test ran for the reference study we recorded that dependency again.

| Shared file               | SHA-256                                                            |
| ------------------------- | ------------------------------------------------------------------ |
| Earlier revision          | `990cf266f7596d4bf3a66d9cb8d1fdc2981a9695676c67cad232bb5712ed19a5` |
| Revision used for scoring | `58553607290407c349ca9eaf709fac81b07ef58bcfcb9a54b712de595c556bf2` |

Both original synthetic tests passed with each revision. The exact earlier file
could not be recovered, so a byte comparison of the two revisions was
unavailable. As a narrower check, we compared today's scorer binary with a
rebuild omitting every declaration after `Titles` in the shared header,
including all reporting groups. They were byte-identical on this host. These
commands reproduce that check.

```bash
set -e
a=ai/training/prose/opening/interior/meaning
t=tmp/symbols/prose/opening/interior/meaning
r=ai/training/prose/returns/shorter
mkdir -p "$t"
sed '/^struct Hash/,$d' "$r/labels.hpp" > "$t/parser.hpp"
echo '} // namespace references' >> "$t/parser.hpp"
sed 's@#include "[^"]*labels.hpp"@#include "parser.hpp"@' "$a/labels.cpp" > "$t/labels.cpp"
g++ -std=c++20 -O3 -Wall -Wextra -Werror -pthread "$a/labels.cpp" -o "$t/full"
g++ -std=c++20 -O3 -Wall -Wextra -Werror -pthread -I"$a" -I"$r" "$t/labels.cpp" -o "$t/parser"
sha256sum "$t/full" "$t/parser"
cmp "$t/full" "$t/parser"
```

## Independent check of the actual labels

The new [manifest](current.sha256) also records a
[second parser](independent.hpp) and its [test](test_parity.py). Run these
checks in addition to those in the [original guide](reproduce.md).

```bash
p=ai.training.prose.opening.interior.meaning
a=ai/training/prose/opening/interior/meaning
t=tmp/symbols/prose/opening/interior/meaning
sha256sum -c "$a/current.sha256"
python3 -m unittest "$p.test_parity"

# After the labels stage for each split s
python3 -m "$p.parity" "$s" > "$t/$s-parity.txt"
cmp "$t/$s-parity.txt" "$a/$s-parity.txt"
```

The [check](parity.py) rebuilds the entire label ledger with that parser,
requiring identical bytes. It divides each row into lines and tab-separated
fields, reads decimal digits directly, locates matching starts by binary search
and verifies the page status field as well as the presence of a numeric page ID.
It uses the same attachment code as the published parser. The separate
[Python replay](audit.py) checks placement, selection and attachment from first
principles on a sample. No reader can affect the earlier text-only rankings.
