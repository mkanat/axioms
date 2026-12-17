import ReasonProblem.Diagrams.RegroupCheck

/-! An austere book for individual certificates. It omits comprehension,
induction, double-negation elimination and the final output rule. All
statements are signs and every proof is a finite use of patterns. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

open Build

def basic : Book :=
  (forTwo fun p q => .mark (proved (arrow p (arrow q p)))) +ᵇ
  (forThree fun p q r => .mark (proved (arrow (arrow p (arrow q r))
    (arrow (arrow p q) (arrow p r))))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow p (arrow q (both p q))))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow (both p q) p))) +ᵇ
  (forTwo fun p q => .mark (proved (arrow (both p q) q))) +ᵇ
  (forTwo fun p q => proved (arrow p q) ⟹ᵇ proved p ⟹ᵇ .mark (proved q))

def bare := rewriteBook +ᵇ basic +ᵇ quantifiers +ᵇ equations

theorem restrict {U : Sign → Prop} (h : Closed signs calculus U) : Closed signs bare U := by
  have b : Closed signs logic U := h.2.1
  exact ⟨h.1,⟨b.1,b.2.1,b.2.2.1,b.2.2.2.1,b.2.2.2.2.1,b.2.2.2.2.2.2⟩,
    h.2.2.1,h.2.2.2.1⟩

theorem expand {p} (h : Written bare p) : Written calculus p :=
  (actual _).mp h _ trivial (restrict (written_closed _))

def Proof (p : Sign) := Written bare (proved p)

theorem Proof.upper {p} (h : Proof p) : Written calculus (proved p) := expand h

theorem no_false : ¬Proof tip := fun k => consistent k.upper
theorem no_diagonal : ¬Proof (assertion diagonalInput diagonalInput) :=
  fun k => unavailable k.upper

def closedText (f : Sentence Empty Empty) := f.write Empty.elim Empty.elim

def Certificate (f : Sentence Empty Empty) := Proof (closedText f)

theorem certificate_correct {f : Sentence Empty Empty} (d : Certificate f) :
    f.eval signs answers Empty.elim Empty.elim := by
  let ρ := fun _ : Sign => tip
  let δ := fun _ : Sign => noneAt
  have u : Proof (closedText f) := d
  exact (formulaAt f Empty.elim Empty.elim ρ δ Empty.elim Empty.elim
    (fun i => i.elim) (fun i => i.elim)).mp (correct u.upper ρ δ)

theorem bareRules : Closed signs bare (Written bare) := written_closed _

namespace Proof
private theorem b : Closed signs basic (Written bare) := bareRules.2.1

variable {p q r : Sign}

theorem introConst (p q : Sign) : Proof (arrow p (arrow q p)) := b.1 p q
theorem distribute (p q r : Sign) :
    Proof (arrow (arrow p (arrow q r)) (arrow (arrow p q) (arrow p r))) :=
  b.2.1 p q r
theorem pair (p q : Sign) : Proof (arrow p (arrow q (both p q))) := b.2.2.1 p q
theorem first (p q : Sign) : Proof (arrow (both p q) p) := b.2.2.2.1 p q
theorem last (p q : Sign) : Proof (arrow (both p q) q) := b.2.2.2.2.1 p q
theorem apply (h : Proof (arrow p q)) (k : Proof p) : Proof q := b.2.2.2.2.2 p q h k

theorem under (h : Proof q) (p : Sign) : Proof (arrow p q) := (introConst q p).apply h

theorem identity (p : Sign) : Proof (arrow p p) :=
  ((distribute p (arrow p p) p).apply (introConst p (arrow p p))).apply (introConst p p)

theorem generalN (h : Proof p) : Proof (allN p) := bareRules.2.2.1.1 p h
theorem generalP (h : Proof p) : Proof (allP p) := bareRules.2.2.1.2.1 p h
theorem same (t : Sign) : Proof (eqn t t) := bareRules.2.2.2.1 t
theorem separate (x y : Sign) : Proof (no (eqn (combine x y) (quote tip))) :=
  bareRules.2.2.2.2.2.2.1 x y
theorem compare (x y u v : Sign) :
    Proof (arrow (eqn (combine x y) (combine u v)) (both (eqn x u) (eqn y v))) :=
  bareRules.2.2.2.2.2.2.2 x y u v

end Proof

end Raw

end ReasonProblem.Diagrams.Reflection
