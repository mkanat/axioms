import ReasonProblem.Quantifiers.First

/-! A separator is a property made by countable reasoning which
holds throughout the first class and nowhere in the second. -/
namespace ReasonProblem.Quantifiers
open Possibility

def Apart (P Q : Replies → Prop) :=
  ∃ B, Built B ∧ (∀ x, P x → B x) ∧ (∀ x, Q x → ¬B x)

namespace Separation
variable {P Q : Replies → Prop}

theorem flip (h : ¬Apart P Q) : ¬Apart Q P := by
  rintro ⟨B,g,u,v⟩
  exact h ⟨_,g.deny,v,fun x t no => no (u x t)⟩

theorem refine_part (h : ¬Apart P Q) {I : Type} [Countable I] (D : I → Replies → Prop)
    (cover : ∀ x, P x → ∃ i, D i x) : ∃ i, ¬Apart (D i) Q := by
  by_contra! e
  unfold Apart at e
  choose B g u v using e
  apply h
  refine ⟨_,Generated.choices B g,fun x k => ?_,fun x k t => ?_⟩
  · obtain ⟨i,r⟩ := cover x k
    exact ⟨i,u i x r⟩
  obtain ⟨i,r⟩ := t
  exact v i x k r

abbrev Part := Σ n : ℕ, Fin n → Bool

def take (x : Replies) (n : ℕ) : Part := ⟨n,fun i => x i.val⟩
def fits (a : Part) (x : Replies) := ∀ i, a.2 i = x i.val

theorem initial (x : Replies) (n : ℕ) : fits (take x n) x := fun _ => rfl

theorem common {a : Part} {x y : Replies} (p : fits a x) (q : fits a y) :
    Prefix x y a.1 :=
  fun i e => (p ⟨i,e⟩).symm.trans (q ⟨i,e⟩)

def Longer (a b : Part) := a.1 < b.1 ∧ ∀ x, fits b x → fits a x

def Forces (a : Part) (P : Replies → Prop) := ∀ x, fits a x → P x

def From (O : ℕ → Replies → Prop) (a : Part) (x : Replies) :=
  ∃ z, fits a z ∧ left z = x ∧ ∀ i, O i z

theorem next {O : ℕ → Replies → Prop} (o : ∀ i, Open (O i)) (i : ℕ) (a : Part)
    (u : ¬Apart (From O a) Q) :
    ∃ b, Longer a b ∧ Forces b (O i) ∧ ¬Apart (From O b) Q := by
  let I := {b : Part // Longer a b ∧ Forces b (O i)}
  have cover : ∀ x, From O a x → ∃ b : I, From O b.val x := by
    rintro x ⟨z,h,rfl,k⟩
    obtain ⟨n,e⟩ := o i z (k i)
    let m := n+a.1+1
    have l : Longer a (take z m) := by
      refine ⟨show a.1 < m by unfold m; omega,fun y r j => ?_⟩
      exact (h j).trans (r ⟨j.val,by change j.val < n+a.1+1; omega⟩)
    have f : Forces (take z m) (O i) :=
      fun y r => e y (cut (common (initial z m) r) (by change n ≤ n+a.1+1; omega))
    exact ⟨⟨_,l,f⟩,z,initial z m,rfl,k⟩
  obtain ⟨b,v⟩ := refine_part u (fun b : I => From O b.val) cover
  exact ⟨_,b.property.1,b.property.2,v⟩

end Separation
end ReasonProblem.Quantifiers
