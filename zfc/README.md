# ZFC and the Space Axioms

Can we derive all the axioms of Zermelo–Fraenkel set theory with Choice (ZFC)
from [Space From Reason Alone](../space/space_from_reason_alone.md)? These
papers construct interpretations, test which axioms they satisfy and explain
where they fail. A complete derivation remains open.

The [mathematics papers](../math/) develop the underlying constructions. The
[Lean guide](lean/README.md) links the formal results to their proofs.

## Sets from Possible Answers

[Read the paper](sets_from_possible_answers.md) ·
[PDF](sets_from_possible_answers.pdf) · [TeX](sets_from_possible_answers.tex) ·
[Lean proofs](lean/README.md#sets-from-possible-answers)

One possible system can describe the set of natural numbers. For every proposed
set containing all its subsets we find a subset it misses. We give an exact test
for which power sets exist, construct choice functions and show how a restricted
interpretation recovers every other axiom of ZFC.

![Two names with the same members.](figures/two_diagrams.svg)

## Can We Choose All the Presentations?

[Read the paper](choosing_presentations.md) · [PDF](choosing_presentations.pdf)
· [TeX](choosing_presentations.tex)

Each input has an output. Can we describe all the outputs in one table? We order
predicates by their first definitions. Keeping just the rows needed for a
particular formula lets us collect witnesses for that formula. This gives
Replacement in the restricted interpretation.

## Does the Flexibility of Collections Give Us Power Sets?

[Read the paper](power_sets_from_possible_answers.md) ·
[PDF](power_sets_from_possible_answers.pdf) ·
[TeX](power_sets_from_possible_answers.tex) ·
[Lean proofs](lean/README.md#does-the-flexibility-of-collections-give-us-power-sets)

A rule can take a whole proposed subset as its input. This gives every set a
power set. The construction works for all finite iterations starting from the
natural numbers, even without excluded middle. We find exactly where two
attempts at collecting the answers fail.

## Can We Keep Power Set and Separation Together?

[Read the paper](combining_power_set_and_separation.md) ·
[PDF](combining_power_set_and_separation.pdf) ·
[TeX](combining_power_set_and_separation.tex) ·
[Lean proofs](lean/README.md#can-we-keep-power-set-and-separation-together)

Even if a set can have many names, what happens if each name is a whole
predicate on numerals? For any such definable extension preserving the old sets,
the power set of the natural numbers precludes even bounded Separation.

## Can Reasoning About All Answers Prove ZFC?

[Read the paper](limits_of_proofs_about_possible_answers.md) ·
[PDF](limits_of_proofs_about_possible_answers.pdf) ·
[TeX](limits_of_proofs_about_possible_answers.tex) ·
[Lean proofs](lean/README.md#can-reasoning-about-all-answers-prove-zfc)

Changing the numbers and membership still leaves a question about proof. We give
a calculus even full comprehension for predicates on writings. A specific
sentence can have no proof in that calculus. We show why a provable
interpretation of a finite part of set theory would supply one.

## Writing the Space Axioms as Formulas

[Read the paper](writing_the_space_axioms.md) ·
[PDF](writing_the_space_axioms.pdf) · [TeX](writing_the_space_axioms.tex) ·
[Lean proofs](lean/README.md#writing-the-space-axioms-as-formulas)

What is the difference between having a description, forming a Collection and
asking a permissible question? We write the tests and the comparison laws as
formulas, then check a proof about repeated references in a smaller calculus.

## A Finite Proof of Infinity

[Read the paper](a_finite_proof_of_infinity.md) ·
[PDF](a_finite_proof_of_infinity.pdf) · [TeX](a_finite_proof_of_infinity.tex) ·
[Lean proofs](lean/README.md#a-finite-proof-of-infinity)

Three individuals give a question outside every finite record, even under
regrouping. We exhibit a membership formula and a finite proof of the translated
axiom of Infinity. The same first-order checker verifies five other axioms and
four failures, with no assumed choice of replies.

## A Model for the Proof Rules

[Read the paper](a_model_for_the_proof_rules.md) ·
[PDF](a_model_for_the_proof_rules.pdf) · [TeX](a_model_for_the_proof_rules.tex)
· [Lean proofs](lean/README.md#a-model-for-the-proof-rules)

A model of the stronger calculus satisfies induction and comprehension, yet a
specific sentence true of finished writings is false in it. We check what an
interpretation of new writings can transfer back to the model when it has no way
to choose canonical names.

## Recursion in a Proposed Interpretation

[Read the paper](recursion_in_a_proposed_interpretation.md) ·
[PDF](recursion_in_a_proposed_interpretation.pdf) ·
[TeX](recursion_in_a_proposed_interpretation.tex) ·
[Lean proofs](lean/README.md#recursion-in-a-proposed-interpretation)

If an interpretation of set theory works, can it read our proof rules even if it
has different natural numbers? We build its alphabet and a unique table for each
definable recursion on signs. Every use of Separation requires a formula in the
membership language.

## Inspecting the Proof Rules from Within

[Read the paper](inspecting_the_proof_rules_from_within.md) ·
[PDF](inspecting_the_proof_rules_from_within.pdf) ·
[TeX](inspecting_the_proof_rules_from_within.tex) ·
[Lean proofs](lean/README.md#inspecting-the-proof-rules-from-within)

A single formula of Separation supplies all the predicates needed to inspect the
comprehension rule. We check every rule and prove that the model of the proof
calculus has no interpretation by predicate names of even a fragment of ZFC.

## Translating the Set Axioms

[Read the paper](translating_set_axioms.md) · [PDF](translating_set_axioms.pdf)
· [TeX](translating_set_axioms.tex) ·
[Lean proofs](lean/README.md#translating-the-set-axioms)

What if a set is described by a finite tuple of writings and predicates? Lean
checks the translation of every formula and proves that the two-sorted calculus
cannot prove all of ZFC by any such fixed interpretation. Even a common
condition supplying parameters is allowed.

## A Finite Obstruction to Interpreting ZFC

[Read the paper](a_finite_obstruction_to_interpreting_zfc.md) ·
[PDF](a_finite_obstruction_to_interpreting_zfc.pdf) ·
[TeX](a_finite_obstruction_to_interpreting_zfc.tex) ·
[Lean proofs](lean/README.md#a-finite-obstruction-to-interpreting-zfc)

One finite list of axioms defeats every translation of the specified kind. Even
if we can start over for every list, changing the size of the descriptions, the
formulas and the parameters, we cannot prove every finite part of ZFC in the
calculus for writings and predicates.

## The Observer and the Empty Set

[Read the paper](the_observer_and_the_empty_set.md) ·
[PDF](the_observer_and_the_empty_set.pdf) ·
[TeX](the_observer_and_the_empty_set.tex) ·
[Lean proofs](lean/README.md#the-observer-and-the-empty-set)

Can the first individual stand for the set containing just the Observer? We
check how far Difference carries this proposal and how regrouping affects
membership. In the interpretation by ordinal writings every numeral has a power
set, although only the empty set has a singleton.

## Does Change Help Us Derive Set Theory?

[Read the paper](change_and_the_proof_rules.md) ·
[PDF](change_and_the_proof_rules.pdf) · [TeX](change_and_the_proof_rules.tex) ·
[Lean proofs](lean/README.md#does-change-help-us-derive-set-theory)

A hand can display a schedule of answers. Suppose we go further and allow one
table of the results of every finite instruction list for any determinate rule.
We test this permission against the finite obstruction.

## Comparing Two Patterns with Collections

[Read the paper](comparing_two_patterns.md) · [PDF](comparing_two_patterns.pdf)
· [TeX](comparing_two_patterns.tex) ·
[Lean proofs](lean/README.md#comparing-two-patterns-with-collections)

Three individuals suffice to compare arbitrary finite words by a single
Similarity question after three initial decisions. A second construction forces
a tie precisely for matching patterns. Every finite record leaves whole
intervals of unused Collections on both sides. We also check arrangements with
four and five individuals.

## Comparing Families of Rules

[Read the paper](comparing_families_of_rules.md) ·
[PDF](comparing_families_of_rules.pdf) · [TeX](comparing_families_of_rules.tex)
· [Lean proofs](lean/README.md#comparing-families-of-rules)

Two families of finite rules agree on overlap with every test by finite
observation. A single test on the whole rule separates them. We classify which
families of subsets have names using finite exceptions, then allow arbitrary
written tests. We can extend every finite list of comparison methods by a family
the whole list misses.

## Checking a Set Theory Proof with Collections

[Read the paper](checking_a_set_theory_proof.md) ·
[PDF](checking_a_set_theory_proof.pdf) · [TeX](checking_a_set_theory_proof.tex)
· [Lean proofs](lean/README.md#checking-a-set-theory-proof-with-collections)

Compare the formulas of a proof with three individuals. Check arbitrary
citations of Separation and Replacement. Which premises must a proof of the
first singleton use? Could we turn every accepted certificate into a proof from
the rules for writings and possible answers?

## One Interpretation on Finite Writings

[Read the paper](one_interpretation_on_finite_writings.md) ·
[PDF](one_interpretation_on_finite_writings.pdf) ·
[TeX](one_interpretation_on_finite_writings.tex) ·
[Lean proofs](lean/README.md#one-interpretation-on-finite-writings)

The same equality and membership on writings work for all of ZFC under one
explicit condition about finite proofs. Derive the equivalence with and without
classical case analysis, and locate the condition that remains unproved.

## Choosing from Two Sets

[Read the paper](choosing_from_two_sets.md) · [PDF](choosing_from_two_sets.pdf)
· [TeX](choosing_from_two_sets.tex) ·
[Lean proofs](lean/README.md#choosing-from-two-sets)

Given a member of each of two sets, can we select members that agree whenever
the two sets are equal? Under four background requirements, this is equivalent
to a case split for every set formula. Eliminate classical citations while
keeping any use of Choice visible.

## Reading Membership from Finite Names

[Read the paper](reading_membership_from_finite_names.md) ·
[PDF](reading_membership_from_finite_names.pdf) ·
[TeX](reading_membership_from_finite_names.tex) ·
[Lean proofs](lean/README.md#reading-membership-from-finite-names)

Suppose every set has a finite name. No formula inside the proposed set universe
can answer membership correctly on every pair of name codes. This holds even if
the universe has extra objects it regards as finite writings.

## What Finite Collections Can Generate

[Read the paper](what_finite_collections_can_generate.md) ·
[PDF](what_finite_collections_can_generate.pdf) ·
[TeX](what_finite_collections_can_generate.tex) ·
[Lean proofs](lean/README.md#what-finite-collections-can-generate)

Give each point a value. Let comparisons decide which rule to use at each legal
grouping. For any fixed finite list of rules expressible in the proposed set
theory we give a family that no grouping produces. We can supply any set of
additional starting objects and obtain another omission.

## A System of Answers for Every Pattern

[Read the paper](a_system_of_answers_for_every_pattern.md) ·
[PDF](a_system_of_answers_for_every_pattern.pdf) ·
[TeX](a_system_of_answers_for_every_pattern.tex) ·
[Lean proofs](lean/README.md#a-system-of-answers-for-every-pattern)

Three individuals can carry every pattern with a yes or no at each position. We
give two readers and construct one lawful system using finite ratios alone.
Every finite record is reproducible with a finite part of the pattern. Apply the
construction to the truth of set formulas and to the existence of proofs.

![Two comparisons determine an interval for the next position.](figures/two_questions_per_position.svg)

## Foundation and a Finite Record

[Read the paper](foundation_and_a_finite_record.md) ·
[PDF](foundation_and_a_finite_record.pdf) ·
[TeX](foundation_and_a_finite_record.tex) ·
[Lean proofs](lean/README.md#foundation-and-a-finite-record)

Assume a system on three individuals encodes ZFC. After any finite record
another lawful system can agree with every recorded comparison, keep all the
other axioms and still give one set that belongs to itself. It can even preserve
the entire membership lists of sets named in advance. What if we recorded a
direct yes to the question about Foundation?

## Positive Evidence for Membership

[Read the paper](positive_evidence_for_membership.md) ·
[PDF](positive_evidence_for_membership.pdf) ·
[TeX](positive_evidence_for_membership.tex) ·
[Lean proofs](lean/README.md#positive-evidence-for-membership)

Give every set one or more finite names. Can a finite machine eventually confirm
all true membership claims if we let it run forever on false ones? We prove it
cannot. We allow even a verifier using arbitrary formulas of the proposed model
and compare the evidence for two sets on a single writing.

## Answers That Eventually Settle

[Read the paper](answers_that_eventually_settle.md) ·
[PDF](answers_that_eventually_settle.pdf) ·
[TeX](answers_that_eventually_settle.tex) ·
[Lean proofs](lean/README.md#answers-that-eventually-settle)

Three individuals suffice. We compute one lawful placement at each finite stage
of a proof search. For this particular sequence the eventual answers give a ZFC
model exactly when every legal comparison has an eventual weak direction and one
specified comparison goes the right way. Either direction of that comparison is
lawful in isolation.

## Keeping All the Old Answers

[Read the paper](keeping_all_the_old_answers.md) ·
[PDF](keeping_all_the_old_answers.pdf) · [TeX](keeping_all_the_old_answers.tex)
· [Lean proofs](lean/README.md#keeping-all-the-old-answers)

Even if the same table supplies lawful answers at every stock, keeps every
earlier answer and can be chosen to give any initial answer on a triple, the
finite obstruction to interpreting ZFC persists. We verify these claims inside
the model that tests the proof rules.

## One Scheme for Separation and Replacement

[Read the paper](one_scheme_for_separation_and_replacement.md) ·
[PDF](one_scheme_for_separation_and_replacement.pdf) ·
[TeX](one_scheme_for_separation_and_replacement.tex) ·
[Lean proofs](lean/README.md#one-scheme-for-separation-and-replacement)

One partial rule can express a test or a total function. We translate whole
proofs between three presentations of the schemes. The programs preserve
acceptance and rejection, including on malformed inputs.

## One Comparison of Three Infinite Patterns

[Read the paper](one_comparison_of_three_infinite_patterns.md) ·
[PDF](one_comparison_of_three_infinite_patterns.pdf) ·
[TeX](one_comparison_of_three_infinite_patterns.tex)

One joint system on nine individuals compares three entire patterns. Can a
finite stock supply all the answers about which rows of a table are empty? We
prove a limit for static drawings and show what changes when we can add
individuals on request.

## What a Finite Rule Can Settle

[Read the paper](what_a_finite_rule_can_settle.md) ·
[PDF](what_a_finite_rule_can_settle.pdf) ·
[TeX](what_a_finite_rule_can_settle.tex)

A symbolic comparison settles agreement for all future steps of three finite
tables. For a Rule that searches for a set theory proof we find exactly what
would justify replacing its growing file with a table.

## One Representative of Each Answer Pattern

[Read the paper](one_representative_of_each_answer_pattern.md) ·
[PDF](one_representative_of_each_answer_pattern.pdf) ·
[TeX](one_representative_of_each_answer_pattern.tex)

When can we form a set of all the objects that a common supply of questions can
tell apart? With Extensionality, Infinity and Foundation this request gives
exactly ZF. Requiring one representative of each pattern, even when several
objects give it, gives ZFC.

## Proofs with Families at Every Finite Level

[Read the paper](proofs_with_families_at_every_finite_level.md) ·
[PDF](proofs_with_families_at_every_finite_level.pdf) ·
[TeX](proofs_with_families_at_every_finite_level.tex)

Give a proof permission to reason about families of families to any finite
depth. Each fixed depth admits a check from higher up. We exhibit a finite part
of set theory whose provable interpretation would give a contradiction in this
calculus.

## Repeating Collections Without Arithmetic

[Read the paper](repeating_collections_without_arithmetic.md) ·
[PDF](repeating_collections_without_arithmetic.pdf) ·
[TeX](repeating_collections_without_arithmetic.tex)

Which repeating descriptions already name finished Collections? We solve
simultaneous grouping equations by regrouping. A fixed finite menu of these
recipes cannot implement set Pairing. With unbounded rewriting we get Pairing
and Infinity together and identify exactly where Power Set fails.

## Which Substitutions Could Give a Contradiction?

[Read the paper](which_substitutions_could_give_a_contradiction.md) ·
[PDF](which_substitutions_could_give_a_contradiction.pdf) ·
[TeX](which_substitutions_could_give_a_contradiction.tex)

When can one example settle a quantified claim? We reduce the consistency
condition for the common interpretation to finite substitution tests. We solve
the tests unless witnesses pass from Infinity to certain other axioms and back.
We also test whether the calculus of writings and predicates can prove
consistency directly.

## What Remains When We Erase the Names?

[Read the paper](what_remains_when_we_erase_the_names.md) ·
[PDF](what_remains_when_we_erase_the_names.pdf) ·
[TeX](what_remains_when_we_erase_the_names.tex)

Can we dispense with permanent names for examples in a proof? We give an
equivalent consistency test using only membership diagrams. Preserving
relationships while changing the objects lets us feed arbitrary results back to
the witness of Infinity under a condition on their use.

## One Power Set for All the Trials

[Read the paper](one_power_set_for_all_the_trials.md) ·
[PDF](one_power_set_for_all_the_trials.pdf) ·
[TeX](one_power_set_for_all_the_trials.tex)

Can the power set of an infinite set accommodate every successor singleton, even
when the proof uses the power set to find the next input? One rule on finite
writings answers all those questions. We characterize the families it can
collect and test the stronger demand of simultaneous agreement across every set
axiom.

## Which Parts of a Power Set Can We Recover?

[Read the paper](which_parts_of_a_power_set_can_we_recover.md) ·
[PDF](which_parts_of_a_power_set_can_we_recover.pdf) ·
[TeX](which_parts_of_a_power_set_can_we_recover.tex)

Use a Collection again inside a larger one. This lets us describe all singletons
of marks in one family and build its infinite choice graph. We identify exactly
which families of subsets of the marks have names in this interpretation.

## Every Group Containing the Chair

[Read the paper](every_group_containing_the_chair.md) ·
[PDF](every_group_containing_the_chair.pdf) ·
[TeX](every_group_containing_the_chair.tex)

Fix a chair and vary everything else in the comparison. Which groups can occur?
We give one interpretation with a set of all subsets containing any specified
mark. We prove quantifier-free Separation on the first power set and show what
fails when the chair varies.

## Leaving Out One Object

[Read the paper](leaving_out_one_object.md) · [PDF](leaving_out_one_object.pdf)
· [TeX](leaving_out_one_object.tex)

Compare the desk and lamp to everything except the chair. What changes when the
omitted object varies? Two finite ranges let us collect all single deletions and
the families of groups containing each fixed object. We prove where the argument
stops for two omissions.

## Leaving Out a Collection

[Read the paper](leaving_out_a_collection.md) ·
[PDF](leaving_out_a_collection.pdf) · [TeX](leaving_out_a_collection.tex)

The desk and lamp together are one Collection. Can we leave out both, then any
finite group? We collect all finite subsets of the marks, their complements and
the families meeting or avoiding each selection. We can forbid consecutive marks
anywhere in a group. Why is it harder to forbid them just at the end?

## The Greatest Member Under Selection

[Read the paper](the_greatest_member_under_selection.md) ·
[PDF](the_greatest_member_under_selection.pdf) ·
[TeX](the_greatest_member_under_selection.tex)

The Observer considers the members simultaneously. Can one still be greatest?
From three individuals we build a fixed subject whose Similarity answers rank
the marks without ties. We collect the greatest-member function and settle the
preceding paper’s question about consecutive marks. Keeping every other mark
leads to a different obstruction.

## Every Other Collection

[Read the paper](every_other_collection.md) · [PDF](every_other_collection.pdf)
· [TeX](every_other_collection.tex)

One subject strictly prefers each new alternative. Asked a single question, the
alternatives themselves favor opposite sides in turn. On three individuals this
gives us a way to distinguish every other Collection. We collect both sides and
all their finite initial portions in the same interpretation.

## Reading the Participant

[Read the paper](reading_the_participant.md) ·
[PDF](reading_the_participant.pdf) · [TeX](reading_the_participant.tex)

Given a participant without its writing, can we tell whether it belongs to every
third position? Opposite answers make every trial legal, including the one that
identifies the position. A single interpretation now contains all eventually
periodic subsets of the positions. We show what fails when a question asks about
graphs of pairs.

## Matching Two Collections

[Read the paper](matching_two_collections.md) ·
[PDF](matching_two_collections.pdf) · [TeX](matching_two_collections.tex)

Can two whole Collections tell us whether their members can be paired off? For
two consecutive groups ranked by Similarity, a grouping rule gives a test and a
correspondence. We can even recover individual members from a group with gaps.
We collect every chain of repeated doubles from a fixed start. What prevents us
from collecting all input and output pairs in one set?

## Questions About Whole Collections

[Read the paper](questions_about_whole_collections.md) ·
[PDF](questions_about_whole_collections.pdf) ·
[TeX](questions_about_whole_collections.tex)

One Similarity question on four whole participants tests disjoint union and
accounts for overlapping selections. Moving every selected trial one step gives
the graph of doubling. We collect that graph and the graph of addition in a
single interpretation. Can we also collect all the finite groups that contain a
positive cut and its double?

## Finite Witnesses for Groups

[Read the paper](finite_witnesses_for_groups.md) ·
[PDF](finite_witnesses_for_groups.pdf) · [TeX](finite_witnesses_for_groups.tex)

Let one witness open a group and compare two of its members. We collect every
finite group containing a positive cut and its double, along with all the
successful matches. The construction uses classical reasoning about finite
writings and gives up the general decision procedure. Which complement is still
missing?

## What Does the Representation Add to the Space Axioms?

[Read the audit](what_the_representation_adds.md) ·
[PDF](what_the_representation_adds.pdf) ·
[TeX](what_the_representation_adds.tex)

One Collection is the second respondent in a series and also represents the
selection of the first. Which part of either reading did we supply? We trace the
assumptions behind the current interpretation, from structural identity to the
logic of finite writings. Three choices together rule out bounded Separation
even if we drop the requirement of positive certificates.

## Membership Before Writings

[Read the paper](membership_before_writings.md) ·
[PDF](membership_before_writings.pdf) · [TeX](membership_before_writings.tex)

What if we look for the chair inside the group by opening every possible
grouping? We show exactly what this can detect. A different question on the
whole lets us identify the singletons and construct a membership relation on
Collections. It satisfies every axiom of ZFC except Infinity. We isolate the
role of repeated pairing in asking about membership.

## Can One Formula Recognize Membership?

[Read the paper](one_formula_for_membership.md) ·
[PDF](one_formula_for_membership.pdf) · [TeX](one_formula_for_membership.tex)

Could a different membership relation avoid the need to recognize repeated
pairings? At any fixed finite stock of at least three individuals we give lawful
answers for which even Pairing with two different sets defeats every first-order
interpretation using the ordinary participant questions. We allow tuples and
multiple representatives of a set.

## The Questions About a Collection

[Read the paper](the_questions_about_a_collection.md) ·
[PDF](the_questions_about_a_collection.pdf) ·
[TeX](the_questions_about_a_collection.tex)

We can recover a participant from the questions it can answer. What happens to
those questions when we group two participants? Common questions recover
membership exactly. Three questions legal throughout a line give at most seven
answer patterns, though three objects have eight subsets.

## When a Family Answers

[Read the paper](when_a_family_answers.md) · [PDF](when_a_family_answers.pdf) ·
[TeX](when_a_family_answers.tex)

Give the family of questions about a chair a representative and ask about that
representative. The same construction gives an inductive set, power sets and all
eight fixed sentences. Which family of common questions still has no
representative?

## All Questions on the Base

[Read the paper](all_questions_on_the_base.md) ·
[PDF](all_questions_on_the_base.pdf) · [TeX](all_questions_on_the_base.tex)

Can a family have a representative even when membership has no finite witness?
We allow every first-order question over the finite objects and recover a
missing complement. A question about the whole power set of the base still has
no representative.

## Removing Members at Every Level

[Read the paper](removing_members_at_every_level.md) ·
[PDF](removing_members_at_every_level.pdf) ·
[TeX](removing_members_at_every_level.tex)

Remove the empty set from the power set of the finite ordinals. Can we choose a
member of every remaining set? One interpretation gives all eight fixed set
sentences and Separation for Boolean combinations of membership, equality and
inclusion. We find a problem with collecting pairs.

## When the Whole Domain Becomes the Base

[Read the paper](when_the_whole_domain_becomes_the_base.md) ·
[PDF](when_the_whole_domain_becomes_the_base.pdf) ·
[TeX](when_the_whole_domain_becomes_the_base.tex)

Let every question range over the entire earlier interpretation, then repeat.
Keeping all the earlier sets intact gives bounded Separation and loses Power Set
in the union. What if we let the earlier sets gain members?

## Can Any System of Answers Work?

[Read the paper](can_any_system_of_answers_work.md) ·
[PDF](can_any_system_of_answers_work.pdf) ·
[TeX](can_any_system_of_answers_work.tex)

Ask for all membership answers simultaneously. Could every solution of
conditions on the finite objects give a well-founded interpretation of ZFC, even
if the solutions disagree? We prove a limit on this approach and examine what
remains when we drop the demand for external induction.

## All Pairs from a Family

[Read the paper](all_pairs_from_a_family.md) ·
[PDF](all_pairs_from_a_family.pdf) · [TeX](all_pairs_from_a_family.tex)

We can now collect all the pairs containing the chair, all pairs from any set
and even all its finite subsets together. We keep the eight fixed set sentences.
How many more questions can we admit while keeping the earlier levels and the
way we choose members?

## What a Choice on Pairs Reveals

[Read the paper](what_a_choice_on_pairs_reveals.md) ·
[PDF](what_a_choice_on_pairs_reveals.pdf) ·
[TeX](what_a_choice_on_pairs_reveals.tex)

A choice function on all pairs can let us identify an infinite subset by a
finite list of membership questions. We show why that defeats bounded Separation
when it works for every new subset and identify what has to change in the
construction.

## Choosing Without Ranking Representatives

[Read the paper](choosing_without_ranking_representatives.md) ·
[PDF](choosing_without_ranking_representatives.pdf) ·
[TeX](choosing_without_ranking_representatives.tex)

Can we choose the chair over the desk, the desk over the lamp and the lamp over
the chair? We give a construction allowing such cycles and supplying choice
functions on arbitrary families of nonempty sets. It retains the other seven
fixed sentences and the families of finite subsets.

## Answers That Survive Finite Changes

[Read the paper](answers_that_survive_finite_changes.md) ·
[PDF](answers_that_survive_finite_changes.pdf) ·
[TeX](answers_that_survive_finite_changes.tex)

Record each answer in so many places that changing any finite group of entries
leaves it recoverable. A single such family defeats bounded Separation in our
interpretation even without using Choice. We follow the obstruction as the
domain of our questions expands.

## Questions About Subsets

[Read the paper](questions_about_subsets.md) ·
[PDF](questions_about_subsets.pdf) · [TeX](questions_about_subsets.tex)

A question can ask about every finite object and about whole subsets of those
objects. We collect the answers through any fixed depth of nested subset
searches. This gives the subset missing in the previous construction. A higher
family can still expose a different diagonal.

## Collecting Ordered Pairs

[Read the paper](collecting_ordered_pairs.md) ·
[PDF](collecting_ordered_pairs.pdf) · [TeX](collecting_ordered_pairs.tex)

We could collect unordered pairs, yet even pairing each finite object with one
fixed infinite set failed for ordered pairs. One more comparison between the
members of a pair gives all Cartesian products.

## Reading Both Coordinates

[Read the paper](reading_both_coordinates.md) ·
[PDF](reading_both_coordinates.pdf) · [TeX](reading_both_coordinates.tex)

We collect both projections of a relation, their graphs and the converse
relation. Every function from a set to its power set now has a diagonal subset
it misses. This holds in the same interpretation as the earlier answers to
questions about subsets.

## Questions with Any Family as a Parameter

[Read the paper](questions_with_any_family_as_a_parameter.md) ·
[PDF](questions_with_any_family_as_a_parameter.pdf) ·
[TeX](questions_with_any_family_as_a_parameter.tex)

We can keep every earlier set with exactly its old members. Questions on the
enlarged base may use arbitrary families as parameters. One interpretation
collects all the finite iterations of taking the singleton of each earlier set.

## Families Without Individual Definitions

[Read the paper](families_without_individual_definitions.md) ·
[PDF](families_without_individual_definitions.pdf) ·
[TeX](families_without_individual_definitions.tex)

Even after we name any finite group of the new families, none of the others can
be defined from them and individual subsets. We can quantify over all families
when collecting answers on the base through a given depth.

## Leaving Out a Column

[Read the paper](leaving_out_a_column.md) · [PDF](leaving_out_a_column.pdf) ·
[TeX](leaving_out_a_column.tex)

Ignore some membership questions and keep all subsets agreeing with a member of
a given family on every remaining answer. In this interpretation that works for
every family exactly when the omitted questions or the remaining questions are
finite.
