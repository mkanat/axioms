# When each choice was fixed

This is a record of the stages of the investigation. No reserve or test
introductions, labels, or per-article results from either paired cohort were
opened by this group before the final freeze. The underlying English pages have
been used in other studies in this repository. The two Simple cohorts,
[their assignment](../../corpus/simple/plan.md) and prior use of their contents
should be considered when interpreting the evidence.

1. [Discovery](plan.md) and the [initial questions](questions.md) preceded the
   corresponding measurements. [Initial](initial.sha256) and
   [discovery](discovery.sha256) hashes preserve this version, including the
   training implementation. Three disjoint classes of training pages, the counts
   to require and the three passes were fixed for this study.
2. [Independent uses](corroborate.md) followed some early feedback on
   continuation and inspection of candidate spellings. The
   [common exclusions](shared.md) address a possible bias seen on the training
   comparisons. The [complete questions](lexical-questions.sha256) for
   [dictionary assessment](words.md) were fixed before lexical lookup.
3. The [first blind panel](blind/plan.md) used only the ordinary calibration
   articles. We know its results. The [coupled changes](repair.md),
   [rival readings](rivals.md), [concentration checks](concentration.md) and
   [literal editor](local.md) were prompted by development or calibration
   observations. We know those pilots. The
   [reserve editor comparison](blind/editors/plan.md) fixes a different set of
   judgments to make after the freeze.
4. The [final record](freeze.sha256) covers the core code, thresholds, matching
   rules and comparisons for both held-out partitions. It includes the
   question-generation and scoring code for both blind studies, earlier reader
   outcomes, and the [measurement guide](measuring.md). The
   [transfer study](transfer/freeze.sha256) has a separate freeze. The training
   reconstruction and intervention records are under [check](check/README.md).
5. Remaining development verification includes rerunning the width-matched
   diagnostic on calibration, looking up the already published word list and
   generating the compact reports. These checks do not choose a rule, change any
   candidate or break any tie in the writer. Both original and supplementary
   results are retained. There are many related comparisons here. The new
   evaluation material for this group comprises the paired reserve and test uses
   after this freeze.

Check `sha256sum --check ai/training/simple/mobility/freeze.sha256` from the
repository root. Generated full ledgers stay in the ignored directory. Their
checksums should be read after reconstructing them as described in
[reproduce.md](reproduce.md).
