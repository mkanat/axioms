# What is the least joint order a comparison needs?

Follow-up to the [three views](plan.md), after seeing the results at four
positions on each side. Keep the centers and eight visible positions unchanged.
Do all the one-position questions, all the two-position questions and so on,
including nonconsecutive positions and positions on opposite sides.

At order $t$ require that **every subset of $t$ exterior positions** be
witnessed at the center with the proposed outcome. Each subset can have its own
witness. The outcome sets must shrink with increasing $t$. At $t=0,1,8$ they
must agree exactly with the bare center, Pooled and Joint, respectively. Two
complete sides at depth four check only two of the seventy subsets of size four.

For each test case record the set sizes and the membership of the held-out
outcome at every order. Report all cases and the same ambiguous panels as the
initial study. Within the cases where Joint identifies the held-out outcome
alone, ask two additional questions.

- What is the smallest order that eliminates all alternatives?
- What is the minimum number of positions in **one** subset that eliminates them
  all? This can cost more when different alternatives fail on different subsets.
  Record the number of subsets attaining this minimum.

These are retrospective measurements of the provided text. In particular we use
the identity of the held-out answer to measure how it can be distinguished. We
supply no procedure to choose which clues to trust on a novel use. Check against
literal enumeration on invented observations, and against the original
per-article measurements on the prepared data.
