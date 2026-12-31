# Plan for discovering origins in a visible prefix

Use the prepared Brown corpus, casefolded with punctuation. Previous experiments
have used these splits. Verify the files against the corpus manifest. Use dev
for timing and checks. Freeze code and this plan before test. Score each row at
visible lengths 8, 16, 24, … where at least two real tokens remain. Each
question shows the last eight tokens. No supplied Start, End, grammar or
semantic labels. Keep repeats.

Enumerate every nonempty subset of these eight signed origins. Require each to
align jointly in the same training sentence at the same offsets from some
observed next token. Require a proposed continuation to occur in at least two
distinct training documents under that subset, then maximize occurrence count
and break ties by earliest training occurrence. Back off to the unconditional
mode when needed.

Compare last position, longest consecutive suffix, any subset of the nearest
three, any subset of eight, and any subset of eight after reversing just the
older five visible tokens. For subsets prefer the lexicographically largest
membership vector read from nearest to farthest. Also maximize subset size
before that same tie break and try a literal suffix allowing a single witness.
Primary contrast is any of eight (nearest first) vs corroborated suffix. The
same rows and vocabulary are available to all. Count additional reachable
targets as well as wins, losses and changed predictions. Check how often the
control changes the answer and whether it gains as much.

For a second decision append the proposal of the nearest-first eight rule
without correcting it. Compare literal suffix, rediscovering any subset of nine
and carrying the selected alignment forward by requiring all its members plus
the proposal when a second word is corroborated there (otherwise use literal
suffix). Include a control carrying forward the old suffix instead. Report
second hits and both hits, and isolate decisions with genuinely nonconsecutive
first alignments. Report paired changes, wins and losses, document directions,
alphabetic recovery and computation limits. Exact hits measure replication of
the author's choice. They cannot establish quality of other choices or
unrestricted composition.

During development the nearest-three rule beat nearest-eight and many gains over
suffix came when suffix fell back to the global mode. Keep the original methods
and include direct paired comparisons against nearest-three and reversal, a
split by whether corroborated suffix was available, and a split excluding
visible windows ever seen with a follower. Count a gap whenever the
nearest-eight mask differs from the corroborated suffix, including when only
farther positions have support.
