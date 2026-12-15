# Complexity

## The Cost of an Algorithm

[Read the paper](algorithm/the_cost_of_an_algorithm.md) ·
[PDF](algorithm/the_cost_of_an_algorithm.pdf) ·
[TeX](algorithm/the_cost_of_an_algorithm.tex) ·
[Lean proofs](algorithm/lean/README.md)

Start with two Entities A and B and a group of others. Create one new Entity for
each member of the group that favors A over B.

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

## The Cost of a Question

[Read the paper](query/) about the Similarity decisions a strategy needs.

Eight points lie to the right of O on a line. Which one is nearest O? Without
creating any new points, we can find it in seven questions if we use earlier
answers to choose later questions. Choosing every question up front takes 28.
