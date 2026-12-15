# Complexity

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
