# Can a short description give us a sentence?

The [paper](../../../symbols.md) suggests lining up observations on common
Masses and Collections. Here an observation contains two rows, a short English
description and the first paragraph of the corresponding article. These came
from the [same Wikipedia snapshot](../../corpus/links/). We assume their
pairing, order and boundaries. We strip the titles, links, other paragraphs and
all labels. We can ask what occupies the positions around a recurring phrase in
the longer row. Some occupations can be fixed, others mobile. If a short row
changes, where might we see the change again in the long one?

This plan precedes development outcomes on the paired rows. Development may lead
to specific choices. We will record those and freeze decisions before opening
the test. The paper supplies the system of observations. Choice of aperture,
agreement tests, cutoffs and ways to settle conflicting observations are
experimental.

## Reproduce what the author wrote

Use every page in the existing splits with both rows present. At each of three
cuts give the entire short description and exactly **0**, **2** or **8** real
positions of the long paragraph, from Start. Skip paragraphs shorter than the
cut. Include those ending exactly there. Report the zero cut separately. Without
an opening the description may identify thousands of different subjects equally
well. A name can be unfinished after two words or still unfinished after eight.
The writer gets neither a name boundary nor a count of remaining positions.

Train on every eligible pair in the training partition. Fold case and treat
punctuation as Masses as in the common corpus. Compute all proposals from the
visible observations. Keep unshared spellings distinct. Only afterwards may a
separate program compare with the withheld text.

1. Try the prose alone. Align at the end of the visible prefix on the same
   written Collection in training. Keep the longest exact alignments and choose
   a witnessed continuation. Compare simple literal use of the short row to
   steer selection of an earlier paragraph.
2. Align descriptions at Start and End. A common beginning and a common ending
   can enclose an interval with different Masses, spelling widths, or both.
   Choose between earlier prose rows with evidence from the visible prefix.
   Compare keeping the rest of the chosen paragraph as written with moving the
   changed interval of the short row at a recurrence in the longer one.
3. Try the exchange in both directions. A previously made change in the visible
   part of the longer row might make the alignments agree when their spellings
   originally differed. Also check what happens if two distinct descriptions
   support moving different fillings at the same place. Hold fixed what can be
   held fixed, including which donor supplies the literal control.
4. Supply a **different description** compatible with some of the same
   positions, keeping the visible prose unchanged. Use only the available
   descriptions to construct the swap. Test both directions on the same
   articles. Measure differences even if neither writer got the passage right.
5. Give several of the preceding rules their own output as input. Look for
   changes of origin, words unique to the new description, repeated passages,
   loops and End. Contrast with following a single training paragraph.

The main numerical question is recovery of **six actual positions** at cut
eight. Compare the same cuts with the prefix-only and literal paired controls.
Also count +1, +2, +3, through an earlier End, and longer extensions including
stopping at the right place. For comparisons at a fixed cut, each article
contributes at most one opportunity. Report paired gains and losses, common
descriptions vs distinctive ones, and the first opportunity per distinct
description. Check for reused rows, phrases absent from all training prose,
history supplied in the prompt, and the contribution of any dominant templates.
If moving a new word simply copies a fact from the description, call that out.

## Say something supported

A paragraph can be well formed and have nothing to do with the subject. As a
separate task, give an explicit name and description and ask for a whole
statement. In the short-to-long alignment compare the positions between the end
of the name and the beginning of the description. We do not know the name
boundary in training, so it must also be inferred. Inspect agreement near the
paragraph End. Test whether moving the origin down to **letters** of the
description can settle which Masses go between these two Collections. The writer
should discover those Masses without an English article list, dictionary,
part-of-speech classes or other mechanisms.

Two independent authors supplied [fresh prompts](prompts/authored.tsv) and
[contrasts](prompts/contrasts.tsv) without access to corpus observations or the
implementation. Each supplies one imaginary name followed by two different
descriptions. Keep them as a separate challenge. Freeze the writing decisions
before inspecting responses. Check where the name and the changed words land.
Can an output be read as a complete sentence? Does it still make the intended
assertion? Does it add unsupported details? Use readers blind to the writing
rule. Report reader disagreements, distinguish lack of support from explicit
contradiction and keep missing or failed replies in the counts. Readers are
agents and may share biases.

A second, independent check is to give each real article its first two tokens as
a proposed name. The writer cannot check the true name boundary or use the
published title. Count performance across **all** eligible articles and
separately where those two tokens do happen to form the entire name. Inspect
examples where a prediction based on name length misfires. Treat the latter
restriction as an evaluation screen. Successes on invented names and brief
descriptions give no evidence by themselves that the method can write arbitrary
factual prose.
