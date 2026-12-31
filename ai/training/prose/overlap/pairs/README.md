# Which distinctions require signed positions?

A pair of Masses can occur at the right distance in the wrong order. It can also
have the right order somewhere else. The
[paper's set of signed positions](../../../../symbols.md) keeps both facts
together. The [plan](plan.md) asks how often that matters for constructing six
positions and for putting them after an opening.

See the [development results](development.md) for author choices, literal
writers and real examples.

## Reading the comparisons

Each of the fifteen pairs contributes one point under a criterion when it meets
that criterion. The **signed** count uses exactly the required signed offset.
**Adjacent** uses only the required +1 relations. **Distance** allows either
direction at the required separation. **Direction** allows the required order
anywhere within five positions. **Reverse** requires the opposite sign.
**Either** requires just one observation at any distance from one through five
in either direction. A spelling can occupy multiple positions. Each position
counts.

- **Order** keeps the first and last Mass of the answer fixed. Each row gives
  the number of requests, total distinct orders considered across those
  requests, actual orders with all fifteen signed cells, other orders with all
  fifteen, actual orders alone satisfying all fifteen, and actual orders ruled
  out even though an alternative satisfies all fifteen. The remaining columns
  give mean credit, with tied winners sharing one point. Uniformly sharing one
  point among all permitted arrangements gives the neutral value.
- **Exchange** keeps both actual replies fixed. It switches them between
  openings with the same last k visible Masses and different preceding Masses.
  Only position pairs crossing the cut are scored. The adjacent score must tie.
  All comparisons report wins/ties/losses in that order. The `original_only`,
  `both` and `other_only` columns apply the stricter requirement that all thirty
  crossing cells be present. In a comparison between the author and a writer at
  one opening, the author is first and there are only fifteen crossing cells.
- **New** always refers to the author's six, including in comparisons with
  writers. All six Masses occur in training, the six together do not, and the
  paragraph is [clear of long matches](../plan.md). For exchanges both authors
  must qualify. The additional `alpha` condition requires letters throughout
  those sixes. The `sparse` subset uses a given article at most once per panel.
  This does not remove all dependencies between articles.
- `adj_` keeps only complete orders with every adjacency witnessed and requires
  at least two options, including the original. `matched_` also ties both
  separate totals for distance and direction. For exchanges the `matched`
  condition ties those two totals and the number of pairs seen at any signed
  position in range. `nearby` means all thirty pairs are seen somewhere in range
  for each assignment. These are deliberately conditional comparisons.

## Reproduction

The [sampler](prepare.py) uses fixed seed 20261231 and keeps a cut when the next
seven random bits are zero. The pilot uses three bits. The opening must also
have at least five visible positions. It chooses partners before reading
answers. The [scanner](observe.cpp) searches the training text once, without any
link table. It retains every requested pair of exact IDs in sorted order and the
first left-hand position observed at each separation in each direction. Blocks
include five extra positions for reads across their boundary. Each start is
processed once. Encountering End terminates a search.

Use the [shared tables](../../files.md), including the completed
[overlap search](../README.md) and the sealed literal writers. The first three
development commands also accept `--pilot`. To run only the independent author
comparisons, append `--author-only` to each of those three commands.

```bash
sha256sum --quiet -c ai/training/prose/overlap/pairs/before.sha256
python3 -m unittest ai.training.prose.overlap.pairs.test_pairs
python3 -m ai.training.prose.overlap.pairs.run dev
python3 -m ai.training.prose.overlap.pairs.audit dev
python3 -m ai.training.prose.overlap.pairs.report dev
python3 -m ai.training.prose.overlap.pairs.examples dev
```

The [audit](audit.py) checks all signed sets used in those scores against the
saved earliest positions. For the pilot, a separate direct search reproduced all
presences and absences for the 227,506 requested pairs, including 413,511
individual first witnesses. Python 3.12, 3.13 and 3.14 produced identical pilot
results. The [examples](examples.py) show the first qualifying contrasts,
consulting the page title and URL for attribution only after selecting each
contrast.
