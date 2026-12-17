import ReasonProblem.Diagrams.WriteDeduction

/-! Verification of the serialization for the propositional rules. Input proofs
can be supplied by any successful subtrees. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

variable {V : Type} {s : Block V} {h p q t : Formula V} {a b c : Sign}

def Checked (s : Block V) (h p : Formula V) (t : Sign) := accepts s h p t = true

theorem given (s : Block V) (p : Formula V) : Checked s p p (node .given tip tip tip tip) := by
  unfold Checked accepts
  rw [atNode]
  change (fit s p p (some (Deduction.given (p := p)))).isSome = true
  rw [fits]
  rfl

theorem pass (l : Checked s h p a) (r : Checked s p q b) :
    Checked s h q (node .pass (text s p) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

theorem absurd (p : Formula V) (l : Checked s h .bot a) :
    Checked s h p (node .absurd tip a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem both (l : Checked s h p a) (r : Checked s h q b) :
    Checked s h (.and p q) (node .both tip a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d,e]
  rfl

theorem left (l : Checked s h (.and p q) a) :
    Checked s h p (node .left (text s q) a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [d]
  rfl

theorem right (l : Checked s h (.and p q) a) :
    Checked s h q (node .right (text s p) a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [d]
  rfl

theorem introL (q : Formula V) (l : Checked s h p a) :
    Checked s h (.or p q) (node .introL tip a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem introR (p : Formula V) (r : Checked s h q a) :
    Checked s h (.or p q) (node .introR tip a tip tip) := by
  obtain ⟨_,d⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem casesOf (l : Checked s h (.or p q) a) (u : Checked s (.and h p) t b)
    (v : Checked s (.and h q) t c) :
    Checked s h t (node .casesOf (fork (text s p) (text s q)) a b c) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns u
  obtain ⟨_,f⟩ := returns v
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed,parsed]
  dsimp only [Option.bind]
  rw [d,e,f]
  rfl

theorem assumeThat (l : Checked s (.and h p) q a) :
    Checked s h (.imp p q) (node .assumeThat tip a tip tip) := by
  obtain ⟨_,d⟩ := returns l
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [d]
  rfl

theorem applyTo (l : Checked s h (.imp p q) a) (r : Checked s h p b) :
    Checked s h q (node .applyTo (text s p) a b tip) := by
  obtain ⟨_,d⟩ := returns l
  obtain ⟨_,e⟩ := returns r
  unfold Checked accepts
  rw [atNode]
  dsimp only [step]
  rw [parsed]
  dsimp only [Option.bind]
  rw [d,e]
  rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
