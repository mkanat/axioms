import ReasonProblem.Diagrams.InstanceFormula

/-! The code of a formula contains each of its free letters as a subtree. A
larger writing can therefore serve as a genuinely fresh name for a witness. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Space FiniteProof
variable {N V M W : Type}

theorem writeTerm {a : N → Sign} {b : M → Sign} {σ : N → Pattern M}
    (h : ∀ i, (σ i).write b = Raw.letter (a i)) (t : Pattern N) :
    (replace σ t).write b = t.write a := by
  induction t with
  | var i => exact h i
  | lit => exact rfl
  | pair _ _ l r => exact congrArg₂ Raw.combine l r

theorem renamedTerm {a : N → Sign} {b : M → Sign} {f : N → M} (h : ∀ i, b (f i) = a i)
    (x : Pattern N) : (replace (fun i => atom (f i)) x).write b = x.write a :=
  writeTerm (σ := fun i => atom (f i)) (fun i => congrArg Raw.letter (h i)) x

theorem writeRename {a : N → Sign} {b : M → Sign} {v : V → Sign} {w : W → Sign}
    {f : N → M} {g : V → W} (h : ∀ i, b (f i) = a i) (k : ∀ i, w (g i) = v i)
    (p : Sentence N V) :
    (subF (fun i => atom (f i)) g p).write b w = p.write a v := by
  induction p generalizing M W with
  | eq x y => exact congrArg₂ Raw.eqn (renamedTerm h x) (renamedTerm h y)
  | bit i x => exact congrArg₂ Raw.bit (k i) (renamedTerm h x)
  | absurd => rfl
  | and _ _ l r => exact congrArg₂ Raw.both (l h k) (r h k)
  | imp _ _ l r => exact congrArg₂ Raw.arrow (l h k) (r h k)
  | allN _ l =>
    apply congrArg Raw.allN
    have e (i) : under (fun j => atom (f j)) i = atom (inc f i) := by cases i <;> rfl
    change (subF (under _) g _).write _ _ = _
    rw [subF_eq e (fun _ => rfl)]
    apply l _ k
    rintro (_|i)
    · exact rfl
    exact congrArg Ink.more (h i)
  | allP _ l =>
    apply congrArg Raw.allP
    apply l h
    rintro (_|i)
    · exact rfl
    exact congrArg Ink.more (k i)

variable {a n m : N → Sign} {v u w : V → Sign}

theorem onTerm (t : Pattern N)
    (e : ∀ i, Inside (a i) (t.write a) → n i = m i) : t.write n = t.write m := by
  induction t with
  | var i => exact congrArg Raw.letter (e i (.right _ (.here _)))
  | lit => exact rfl
  | pair _ _ l r =>
    exact congrArg₂ Raw.combine (l fun i k => e i (.right _ (.left _ k)))
      (r fun i k => e i (.right _ (.right _ k)))

theorem onFormula (p : Sentence N V)
    (e : ∀ i, Inside (a i) (p.write a v) → n i = m i)
    (d : ∀ i, Inside (v i) (p.write a v) → u i = w i) :
    p.write n u = p.write m w := by
  induction p with
  | eq x y =>
    exact congrArg₂ Raw.eqn (onTerm x fun i k => e i (.right _ (.left _ k)))
      (onTerm y fun i k => e i (.right _ (.right _ k)))
  | bit i t =>
    exact congrArg₂ Raw.bit (d i (.right _ (.left _ (.here _))))
      (onTerm t fun j k => e j (.right _ (.right _ k)))
  | absurd => rfl
  | and _ _ l r =>
    exact congrArg₂ Raw.both
      (l (fun i k => e i (.right _ (.left _ k))) (fun i k => d i (.right _ (.left _ k))))
      (r (fun i k => e i (.right _ (.right _ k))) (fun i k => d i (.right _ (.right _ k))))
  | imp _ _ l r =>
    exact congrArg₂ Raw.arrow
      (l (fun i k => e i (.right _ (.left _ k))) (fun i k => d i (.right _ (.left _ k))))
      (r (fun i k => e i (.right _ (.right _ k))) (fun i k => d i (.right _ (.right _ k))))
  | allN p l =>
    apply congrArg Raw.allN
    apply l (a := Ink.push a) _ (fun i k => d i (.right _ k))
    rintro (_|i) k
    · exact rfl
    exact congrArg Ink.more (e i (.right _ ((Inside.right _ (.here _)).trans k)))
  | allP p l =>
    apply congrArg Raw.allP
    apply l (v := Ink.push v) (fun i k => e i (.right _ k))
    rintro (_|i) k
    · exact rfl
    exact congrArg Ink.more (d i (.right _ ((Inside.right _ (.here _)).trans k)))

end Henkin

end ReasonProblem.Diagrams.Reflection
