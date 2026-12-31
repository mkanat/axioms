# Fixed checks for the unseen articles

We set this scope after [development](development.md). The
[primary writer](../plan.md), [live choices](../selection.md), and shared corpus
rules have their own decisions. This supplement adds **two separate
confirmations**. It changes none of those decisions. Every rule here uses the
opening and recorded training placements alone to issue replies. Comparisons
using the author's continuation or the overlap screen are made after writing.

1. For **cells**, keep a primary change only if the ballot using the set of
   distinct agreeing positions offers the same next Mass.
2. For **nearest**, keep it only if the ballot using all placements with the
   maximal uninterrupted ending offers that Mass.
3. Otherwise each check keeps One's column. Preserve the original six stored
   positions through any earlier End for each accepted change. No corroborating
   address is substituted. Score the exact first position including End.

Both rules were among ten [corroboration controls](confirm.md) specified before
the broader development run. Cells emerged from the sample and nearest was 16
correct choices ahead of cells on all development openings. Report **both**
regardless of the held-out ordering. Keep each rule's compact ledger distinct
from the original policies. Count raw, paired and article results on all cuts
and on the primary changes. Use the same first-change and other-sample checks.
No development article appears in the test sample. Excluding articles selected
**within** test is a repeat of the sampling diagnostic.

## Absence and overlap

Repeat the [support checks](confirm.md#which-alignments-are-unsupported),
including the explicit unresolved category. Repeat
[the two independent screens](distinct.md) with both confirmations. The first
question is whether the whole W ending has ever been seen with X at −d or with
the proposed real Y at zero. The second asks whether the supplied paragraph
repeats a training paragraph or a run of 32 consecutive positions. End must
appear explicitly at the opening to count. The lexical subset retains the same
eight-position condition. Report the overlap of the two confirmations, including
cases where only one or neither accepts. Treat requiring both as a descriptive
intersection. The [illustrative cases](examples.md) remain development examples.

## Existing comparisons

Repeat the [independent replay](sample.py) and the [paired recount](count.py).
Repeat the [reflection](design.md), [withholding and permutation](follow.md),
[comparable order](comparable.md), [article removal](deletion.md),
[visible constraints](constraint.md), [stability](stability.md) and
[other ballots](agreement.md) comparisons on the same scopes. All these
development follow-ups are secondary. For the stability comparison on the
sample, include the selected stronger literal and combined next choices after
those have been issued.

## Reproduction

Use the [common files](../../files.md). The test run needs the earlier-origin
writer's recorded rows, primary replies, and `joint.review` results, including
the page table. For the final stronger comparison it also needs the selected
literal and combined reply files. The pilot is development only.

Run the commands in the [README](README.md#reproduce) for the chosen split.
Replace `dev` by `test` for the full audit as well as the dependent checks. The
independent scan is the only sequential full read of the training text here. The
corroboration check then reads sparse first-word sites. On a shared Linux host
the available resource readings for these stages can be recorded with

```bash
cat /proc/pressure/memory /proc/pressure/io
```

On the development host we waited for the `full avg10` readings to be below 4%
for memory and 15% for I/O before the corroboration read and count. They were
2.85% and 4.72% at the read, then 2.94% and 4.93% at the count. We used a single
low-priority CPU and throttled I/O. These host measurements and timings are
separate from the experimental choices. The earlier scan and permutation checks
can require more than 600 MiB of private memory. Read-only mappings of the
shared text and ledgers also contribute to resident memory.

The split reports under `results/` contain counts. Checkpoint hashes cover the
decisions, procedures and supporting code. Rebuild the published reports from
the same local measurements and compare counts exactly.
