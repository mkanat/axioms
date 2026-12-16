# Complexity

We count Similarity reads, imposed Similarity decisions and creations
separately. If we limit two, how few of the third can we get away with? Adding
them counts work at unit prices. It can hide a choice that matters when a
particular resource is scarce.

## The Cost of an Algorithm

[Read the paper](algorithm/the_cost_of_an_algorithm.md) ·
[PDF](algorithm/the_cost_of_an_algorithm.pdf) ·
[TeX](algorithm/the_cost_of_an_algorithm.tex) ·
[Lean proofs](algorithm/lean/README.md)

Start with two Entities A and B and a group of others. Create one new Entity for
each member of the group that favors A over B. Keep the original group and both
anchors fixed.

![Four questions in parallel. The answers at C and E lead to two creations.](algorithm/figures/actions.svg)

What did this algorithm do? Four reads and two creations. That's six actions on
one thread, or two layers of independent work. The stock grew from six
individuals to eight.

What does the **goal** require of every algorithm? On this input, exactly two
creations. Across all configurations with four members, at least four reads in
the worst case. That holds even if a single question may involve arbitrarily
nested Collections.

The paper starts with configurations, goals and families of tasks. It separates
the cost of one procedure from what we can prove necessary for all of them.

What if we can
[change an existing Entity](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)?
Suppose all four members favor B and we want four individuals who favor A. With
fixed anchors and no Change, we need four new individuals. With Change we can
reuse the same four. The paper compares the two procedures and shows how to
write to the same memory repeatedly.

[What does it cost to supply the input?](algorithm/the_cost_of_an_algorithm.md#35-what-does-it-cost-to-supply-the-input)
We measure construction, execution and
[verification](algorithm/the_cost_of_an_algorithm.md#37-what-does-it-cost-to-verify-the-goal)
separately. A construction can already supply the answer. Someone given only the
result may still have work to do. For example, independently checking a proposed
midpoint takes exactly two elementary questions in the worst case. They can be
asked together.

[How much can a fixed prescription contain?](algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain)
With a fixed description budget we can test whether one procedure meets a
proposed bound at all sizes by asking for a procedure through each finite
cutoff. It has to meet each smaller size's own budget too.
[Two alternating costs](bounds/how_to_find_bounds.md#23-bounding-the-description)
show why testing only the last budget can mislead us.

## How Much Work Can a Longer Prescription Save?

[Read the paper](description/how_much_can_a_prescription_save.md) ·
[PDF](description/how_much_can_a_prescription_save.pdf) ·
[TeX](description/how_much_can_a_prescription_save.tex) ·
[Lean proofs](description/lean/README.md)

Eight individuals each favor A or B. First report whether an odd number favor A.
Then eight independent readers must each report one individual's preference.
Starting afresh takes sixteen reads in all. To finish in twelve, the first
Observer needs a choice of at least sixteen different continuations.

[What can any continuation accomplish?](description/how_much_can_a_prescription_save.md#3-what-can-any-continuation-accomplish)
The paper bounds how many reports a procedure can distinguish after a handoff,
gives an
[exact test for any list of later questions](description/how_much_can_a_prescription_save.md#4-a-test-for-every-list-of-later-questions)
about the preferences and finds the
[shortest complete table](description/how_much_can_a_prescription_save.md#6-how-long-is-the-prescription-itself)
for each work budget in the example.

[When can we finish without a single reread?](description/how_much_can_a_prescription_save.md#55-when-can-we-finish-without-a-single-reread)
For oddness we need 256 continuations to finish both jobs in eight reads. Change
the first question to whether anyone favors A, and nine suffice.

## The Costs of Construction, Execution, and Verification

[Read the paper](relationships/the_costs_of_construction_execution_and_verification.md)
· [PDF](relationships/the_costs_of_construction_execution_and_verification.pdf)
· [TeX](relationships/the_costs_of_construction_execution_and_verification.tex)
· [Lean checks](relationships/lean/README.md)

Four groups have three members each. In one group everyone favors A. In each
other group exactly one member favors B. Which group is it?

It takes 24 actions to construct a specified pattern, nine questions in the
worst case to find the group and three to check a proposed group. If we start
each task afresh, can we do all three jobs in fewer than 36 actions in the worst
case?
[We prove the combined minimum](relationships/the_costs_of_construction_execution_and_verification.md#54-does-doing-all-three-jobs-require-all-that-work).

For a yes or no question,
[when does decision alone determine the order of all three jobs?](relationships/the_costs_of_construction_execution_and_verification.md#33-what-does-a-binary-decision-cost-across-all-three-stages)
With independent stages and a proposed binary report, this happens exactly when
construction costs at most a constant multiple of decision work.

The paper also asks how hard it can be to
[find or verify a GCD](relationships/the_costs_of_construction_execution_and_verification.md#7-measuring-gcd-by-the-cost-of-constructing-the-input)
if constructing the input took at most $b$ actions. With sufficiently large
fixed stock limits, both worst-case costs grow linearly in $b$.

## The Cost of Representation

[Read the paper](representation/the_cost_of_representation.md) ·
[PDF](representation/the_cost_of_representation.pdf) ·
[TeX](representation/the_cost_of_representation.tex) ·
[Lean checks](representation/lean/README.md)

Eight individuals each favor A or B. Is the number favoring A odd? We can
represent the same cases using the same eight individuals so the answer takes
one read instead of eight. We can even recover every original preference. Why
can't we do the same for the question "Does everyone favor A?"

The paper gives an
[exact test for which costs survive a change of representation](representation/the_cost_of_representation.md#4-exactly-when-do-two-representations-preserve-work).
It also asks
[when conversion pays](representation/the_cost_of_representation.md#7-when-does-conversion-pay).
With eight individuals, preparing the new representation and reading it once
takes ten actions. Preparing it once for two independent readers takes eleven
actions in total, saving five.

[What if we change how we write the prescription?](representation/the_cost_of_representation.md#10-what-if-we-change-how-we-write-the-prescription)
The same procedure can take
[six binary positions or 2,821](description/how_much_can_a_prescription_save.md#63-what-if-we-write-the-rule-once).
The paper gives a test for when length and execution bounds carry over together.

[What survives every change of notation?](representation/the_cost_of_representation.md#11-what-survives-every-change-of-notation)
If a finite set of procedures can retain all attainable execution budgets, we
need exactly one procedure for each distinct Pareto-optimal cost profile. For
[finding out if anyone favors A](description/how_much_can_a_prescription_save.md#57-how-many-search-orders-do-we-need),
one order suffices to minimize worst-case reads. Keeping every optimal choice of
read limits on the different inputs requires all 40,320 orders for eight
individuals.

## The Cost of a Question

[Read the paper](query/) about the Similarity decisions a strategy needs.

Eight points lie to the right of O on a line. Which one is nearest O? Without
creating any new points, we can find it in seven questions if we use earlier
answers to choose later questions. Choosing every question up front takes 28.

## The Cost of Running a Program on a Computer

[Read the paper](computer/the_cost_of_running_a_program_on_a_computer.md) ·
[PDF](computer/the_cost_of_running_a_program_on_a_computer.pdf) ·
[TeX](computer/the_cost_of_running_a_program_on_a_computer.tex) ·
[Lean proofs](computer/lean/README.md)

What if the Observer is given a program written on a line? A computer must find
the next instruction and identify the individuals it refers to. This paper
counts that work for a particular computer and investigates which costs another
computer could avoid.

[One task](computer/the_cost_of_running_a_program_on_a_computer.md#74-what-changes-if-we-can-reuse-a-point)
starts with four points. With fresh placements it requires a number of points
that grows linearly with the length of the input. With Change, the original four
suffice. If the four inputs must also remain fixed, two extra points suffice.
The work and parallel depth remain linear in both cases.

## What Is Minimal About Computation on a Line?

[Read the paper](minimality/what_is_minimal_about_computation.md) ·
[PDF](minimality/what_is_minimal_about_computation.pdf) ·
[TeX](minimality/what_is_minimal_about_computation.tex) ·
[Lean proofs](minimality/lean/README.md)

A command creates eight individuals. If another computer counts it as one step,
what factor do we need to translate its work into the Observer's work? Exactly
eight. If we count every creation, we can preserve the entire cost vector.

[When do individual instructions settle the question for every task?](minimality/what_is_minimal_about_computation.md#3-how-much-of-the-translator-is-necessary)
For finite instruction sets with the same visible state, the best work
multiplier across all tasks is the largest of the best multipliers for their
individual instructions. The tasks must be able to require the reply and state
that an instruction leaves behind.

[Does universality guarantee an efficient translation?](minimality/what_is_minimal_about_computation.md#5-how-much-does-universality-buy-us)
We prove a computable bound for each effective model we translate to the book on
the line. If models can give an arbitrary computable operation a price of one,
no polynomial guarantee survives, even when we can rewrite the algorithm.

## How to Find Bounds

[Read the paper](bounds/how_to_find_bounds.md) ·
[PDF](bounds/how_to_find_bounds.pdf) · [TeX](bounds/how_to_find_bounds.tex) ·
[Lean checks](bounds/lean/README.md)

Suppose ten triples each contain one point closer to A than B is. We know the
other two in each triple lie equally far from A and farther away than B.
Designate ten qualifying points. If we can create three of them, how many
questions must we ask? Exactly seven in the worst case.

[How to Find Bounds](bounds/how_to_find_bounds.md) develops upper and lower
bounds on work, depth and stock. It shows how to prove a trade-off between costs
and how to count the input positions a geometric construction can handle.

What if we can also change existing points? In a
[three-way trade-off](bounds/how_to_find_bounds.md#45-what-if-all-three-costs-can-vary),
ten places can be filled by five reads, two imposed decisions and three
creations. With only two reusable spares, a third imposed decision saves
nothing. Another creation saves a read.

[Which combinations can be optimal?](bounds/how_to_find_bounds.md#47-which-lists-of-optimal-choices-are-possible)
Every finite list of incomparable triples can be the complete list of optimal
choices for some problem. Even trying all positive prices can miss one.

[When do stage bounds add?](bounds/how_to_find_bounds.md#34-when-do-stage-bounds-add)
If each stage can require a creation, the combined minimum can still be one. The
paper also bounds the work of
[placing a point at a specified fraction of a segment](bounds/how_to_find_bounds.md#75-what-does-it-cost-to-construct-the-input)
and shows why
[ordinary comparisons alone cannot force straightness](bounds/how_to_find_bounds.md#76-can-ordinary-comparisons-alone-force-straightness).

## The Computational Complexity of GCD

[Read the synthesis](gcd/the_computational_complexity_of_gcd.md) ·
[PDF](gcd/the_computational_complexity_of_gcd.pdf) ·
[TeX](gcd/the_computational_complexity_of_gcd.tex) ·
[All GCD papers and experiments](gcd/README.md)

Suppose we have determined that X is exactly three eighths of the way from A to
B. Do we have two points an eighth of the segment apart? What will it cost to
get them if we don't? The answer helps explain why two helpers suffice for
logarithmic work through any chosen cutoff, yet more helpers can save an
unbounded amount of work.

## GCD by Linear Comparisons

[Read the paper](gcd/gcd_by_linear_comparisons.md) ·
[PDF](gcd/gcd_by_linear_comparisons.pdf) ·
[TeX](gcd/gcd_by_linear_comparisons.tex) ·
[Lean proofs](gcd/lean/README.md#gcd-by-linear-comparisons)

Binary search can identify two positive integers of up to 16 bits each in 32 yes
or no comparisons. How many can we save if we only want their GCD? At most two,
if each comparison asks whether $ax+cy\leq t$ for constants chosen using earlier
answers.

For inputs of at most $b$ bits each, the minimum worst-case count is between
$2b-2$ and $2b$ for $b\geq4$. This counts linear comparisons. It doesn't count
the remainder operations in Euclid's algorithm. How large a
[decision tree](gcd/gcd_by_linear_comparisons.md#6-what-does-it-cost-to-construct-the-tree)
do we have to prepare?

[What if the inputs arrive one at a time?](gcd/gcd_by_linear_comparisons.md#21-what-must-a-computation-remember)
If we lose access to the first number before the second arrives, even unlimited
computation cannot save a single bit of fixed-width storage for the first.

## The Cost of Finding the Greatest Common Divisor

[Read the paper](gcd/the_cost_of_finding_the_gcd.md) ·
[PDF](gcd/the_cost_of_finding_the_gcd.pdf) ·
[TeX](gcd/the_cost_of_finding_the_gcd.tex) · [Lean checks](gcd/lean/README.md) ·
[Check the construction](gcd/check_construction.py) ·
[More GCD papers](gcd/papers/README.md)

![Moving X from one half to forty-nine hundredths reduces the greatest common measure from half the line to one hundredth.](gcd/figures/measure.svg)

Three points give us two adjacent lengths. How much work does it take to produce
their greatest common measure? Let $N$ bound the number of copies of that
measure spanning the segment. With Change, seven individuals suffice to solve
the problem in $O(\log N)$ work. Under any fixed stock cap of at least seven
that order is optimal. Without a cap the paper proves a lower bound of
$\Omega((\log N)^{2/3})$.

The Observer gets no ruler or axes. The algorithm forces every working point to
be straight with the given endpoints. With ordinary and half-distance questions,
each such run of any correct algorithm needs at least $\lceil\log_3 n\rceil-1$
creations and Changes together on an input of size $n$.
[Four helpers suffice](gcd/the_cost_of_finding_the_gcd.md#66-can-we-do-it-with-four-helpers)
and
[one cannot suffice](gcd/the_cost_of_finding_the_gcd.md#75-can-a-single-helper-suffice-if-we-allow-unlimited-changes)
with elementary questions.
[Which procedure should we use?](gcd/the_cost_of_finding_the_gcd.md#68-which-procedure-should-we-use)
[How much memory can we save by changing points?](gcd/the_cost_of_finding_the_gcd.md#7-can-fewer-points-force-more-work)
The paper also derives
[bounds on each elementary cost given limits on the other two](gcd/the_cost_of_finding_the_gcd.md#74-what-if-we-budget-just-the-three-elementary-actions).

[How many GCD algorithms must we keep?](gcd/the_cost_of_finding_the_gcd.md#104-can-a-finite-list-of-algorithms-preserve-every-execution-budget)
Pick any input. A solver can finish there with just one read and still solve
every other input. Each solver can do that on only finitely many inputs. Keeping
a separate triple of costs on each input through size $N$ gives a finite
frontier whose size grows without bound.

[How do the three costs vary together?](gcd/the_cost_of_finding_the_gcd.md#108-how-must-the-three-costs-vary-together)
A solver that guarantees one read at a large target must pay for setup on every
input. With straight placements the least number of imposed decisions for that
setup grows logarithmically in the target size. Four helpers suffice to perform
the test.

[When can one solver meet all the budgets?](gcd/the_cost_of_finding_the_gcd.md#1010-can-a-budget-pass-the-inequality-and-still-be-impossible)
One read without placements suffices at either 1:1 or 1:2. No solver can do that
at both. At 1:4 exactly one read, one imposed decision and one creation suffice
together. The paper gives an
[exact test for any finite set of budgets](gcd/the_cost_of_finding_the_gcd.md#1012-what-is-the-exact-test-when-we-allow-all-three-actions).

[How much work goes into finding a solver?](gcd/the_cost_of_finding_the_gcd.md#1014-what-does-it-cost-to-evaluate-the-recurrence)
The paper bounds the number of histories examined by an exhaustive search and
shows which results we can reuse when several histories leave the same problem.
We can
[decide feasibility and print a solver](gcd/the_cost_of_finding_the_gcd.md#1016-how-much-work-buys-a-decision-and-a-solver).
With bounded placement budgets and sufficient fixed stock, both tasks take
linear worst-case work in the length of the request. Even two feasible requests
can force different first questions.

[What does it cost to determine the complexity of GCD?](gcd/the_cost_of_finding_the_gcd.md#1018-what-if-we-are-given-only-the-cutoff)
Given only $N$ in binary, one fixed procedure finds the minimum worst-case work
through size $N$ in $2^{O((\log N)^{3/2})}$ work. With a
[prescription prepared for requests through M](gcd/the_cost_of_finding_the_gcd.md#1021-can-we-prepare-a-faster-investigator),
the optimal execution cost through $M$ is $\Theta(\log M)$ at sufficient fixed
stock. Every prescription still answers larger requests.

[Where did the middle point come from?](gcd/the_cost_of_finding_the_gcd.md#8-constructing-the-input)
To put it at three eighths by bisection, we first make a half and a quarter.
Each step takes a creation and two imposed ties. Just making a point equally far
from the two endpoints would also allow a triangle. The quarter and the new
point are one eighth apart. That's the greatest common measure, and we can
report it without another action.

[Is verifying the GCD cheaper than finding it?](gcd/the_cost_of_finding_the_gcd.md#9-verifying-the-gcd)
With Change and a sufficiently large fixed stock cap, both require
$\Theta(\log N)$ work in the worst case. Checking only whether the proposal is
**a** common measure can take arbitrarily much work even for two equal arms. The
[verification check](gcd/check_verification.py) exercises both correct and
incorrect GCD proposals.

## The Cost of Dividing a Line

[Read the paper](partition/the_cost_of_dividing_a_line.md) ·
[PDF](partition/the_cost_of_dividing_a_line.pdf) ·
[TeX](partition/the_cost_of_dividing_a_line.tex) ·
[Lean checks](partition/lean/README.md)

Four successive pieces of a line have lengths 2, 3, 4 and 5. Can Alice and Bob
divide the pieces equally? Give Alice the two outside pieces. Bob's share is the
single segment between them. All we have to check is whether that segment
measures half the whole line.

[How much work does checking a division take?](partition/the_cost_of_dividing_a_line.md#4-how-little-can-verification-cost)
Count the cuts where the recipient changes. For a specified division the least
worst-case work grows linearly with that count. We can use one Similarity read
and three extra individuals.
[How much does another helper buy?](partition/the_cost_of_dividing_a_line.md#43-how-much-does-another-helper-buy)
With $t$ switches, $c\geq3$ reusable helpers and placements by midpoint and
reflection, the optimal worst-case depth is $\Theta(\log(t+1)+t/c)$.

[What if we have to find out whether any division works?](partition/the_cost_of_dividing_a_line.md#6-how-many-different-ways-can-the-answer-be-no)
With $n$ pieces,
[even allowing helpers anywhere](partition/the_cost_of_dividing_a_line.md#65-what-if-the-solver-can-place-individuals-anywhere),
deciding requires $\Omega(n^{4/3})$ elementary Similarity decisions in the worst
case, counting reads and imposed decisions. With midpoint and reflection
placements, a no answer can require $\Omega(n^2)$ reads alone. The paper also
shows
[how to use six helpers](partition/the_cost_of_dividing_a_line.md#7-how-do-we-find-a-division-at-a-fixed-size)
to follow a decision tree for each fixed $n$, and explains what this leaves open
for the classical PARTITION problem.

[What tells the Observer which piece to try next?](partition/the_cost_of_dividing_a_line.md#9-one-algorithm-for-every-number-of-pieces)
One finite procedure uses 23 extra individuals for every input size. When a
piece changes hands, it adds or subtracts just that length. The procedure's
worst-case work is $\Theta(n^2 2^n)$ including the reads that find the cuts.
[How much of that work can proceed at once?](partition/the_cost_of_dividing_a_line.md#103-how-much-work-can-proceed-at-once)
The reads in each scan can run together. The updates to the total have to follow
one another. On a no input this leaves $\Theta(2^n)$ layers with $\Theta(n^2)$
actions per layer on average.

[How can the minimum through $k$ pieces be polynomial?](partition/the_cost_of_dividing_a_line.md#12-what-have-we-proved-about-the-task)
For any fixed cutoff we can put short trees for the smaller sizes into the
instructions and use the counter on larger inputs. This proves an $O(k^3\log k)$
upper bound on the minimum through that cutoff. Whether **one** algorithm has
polynomial work at **every** size remains open here.

[How much work can a cheap input leave?](partition/the_cost_of_dividing_a_line.md#13-how-much-work-can-a-cheap-input-leave)
Among lines constructible in $b$ actions, checking a specified division takes
$\Theta(b)$ worst-case work. A solver that places helpers by midpoints and
reflections can need $\Omega(b\log b)$ reads to decide whether any division
works.
[Even with unrestricted placements](partition/the_cost_of_dividing_a_line.md#135-how-can-an-unrestricted-solver-avoid-all-those-reads),
avoiding that many reads requires at least linear work in imposed decisions.
[How much precision does construction force?](partition/the_cost_of_dividing_a_line.md#136-how-much-precision-does-construction-force)
With the specified midpoint and reflection builder, the solver can decide in
$O(b^2)$ work through the budget without receiving the builder's unit.

[What does it cost to do all three jobs?](partition/the_cost_of_dividing_a_line.md#145-all-three-bills-on-the-example)
On the four-piece example, one procedure takes 18 actions to make the line, 437
to find a division, six to restore the workspace and 85 to check the proposed
division independently. The paper also gives
[exact combined minima for two possible requests](partition/the_cost_of_dividing_a_line.md#153-exact-minima-for-a-request-given-as-data)
and shows how much is saved by keeping earlier answers.

[What is one retained answer worth to many readers?](partition/the_cost_of_dividing_a_line.md#154-what-is-one-retained-answer-worth-to-many-readers)
For
[general PARTITION](partition/the_cost_of_dividing_a_line.md#155-does-the-saving-hold-for-general-partition)
with fixed binary fields, the worst work over layouts through $S$ positions is
$\Theta(S+kS)$ for construction and $k$ independent decisions. Keep one trusted
mark and the total falls to $\Theta(S+k)$. Both totals include reading the
request.
[Without the layout](partition/the_cost_of_dividing_a_line.md#156-what-if-we-know-nothing-about-the-request-format),
the paper bounds the saving in terms of the least work to construct the cuts.

[How much did we write down?](partition/the_cost_of_dividing_a_line.md#165-how-much-did-we-write-down)
The ratio reader can have exponentially many reachable histories even with two
pieces. One tie question solves the same two-piece problem.

[Can we see the difference on one line?](partition/the_cost_of_dividing_a_line.md#162-can-we-see-the-difference-on-one-line)
For every solver restricted to midpoints and reflections, there are lines where
deciding costs at least a logarithmic factor more than making the line and
checking any one specified division together. Every division on those lines
fails.
