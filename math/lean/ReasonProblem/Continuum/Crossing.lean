import ReasonProblem.Continuum.Suprema

/-! An intermediate value follows from the order just proved complete.
There is no effectiveness condition on the function or its continuity. -/
namespace ReasonProblem.Continuum
open Continuum.Order

def ContinuousBetween (f : Number → Number) (a b : Number) :=
  ∀ x ∈ Set.Icc a b, ∀ e : Number, 0 < e →
    ∃ d : Number, 0 < d ∧ ∀ y ∈ Set.Icc a b, |y-x| < d → |f y - f x| < e

theorem crossing {f : Number → Number} {a b v : Number}
    (ab : a ≤ b) (cont : ContinuousBetween f a b) (left : f a ≤ v) (right : v ≤ f b) :
    ∃ x ∈ Set.Icc a b, f x = v := by
  let s := {x ∈ Set.Icc a b | f x ≤ v}
  have first : a ∈ s := ⟨⟨le_rfl,ab⟩,left⟩
  have bound : b ∈ upperBounds s := fun _ h => h.1.2
  let c := sSup s
  have l : a ≤ c := le_csSup ⟨_,bound⟩ first
  have r : c ≤ b := csSup_le ⟨_,first⟩ bound
  refine ⟨c,⟨l,r⟩,le_antisymm (le_of_not_gt ?_) (le_of_not_gt ?_)⟩
  · intro t
    obtain ⟨d,hd,p⟩ := cont c ⟨l,r⟩ _ (sub_pos.mpr t)
    obtain ⟨x,m,z⟩ := exists_lt_of_lt_csSup (s := s) ⟨_,first⟩ (sub_lt_self _ hd)
    have xc : x ≤ c := le_csSup ⟨_,bound⟩ m
    have g := (abs_lt.mp (p x m.1 (abs_lt.mpr (by dsimp [c] at *; constructor <;> linarith)))).1
    linarith [m.2]
  intro t
  have lt : c < b := lt_of_le_of_ne r (fun h => t.not_ge (h.symm ▸ right))
  obtain ⟨d,hd,p⟩ := cont c ⟨l,r⟩ _ (sub_pos.mpr t)
  obtain ⟨y,yc,u⟩ := exists_between (lt_min lt (lt_add_of_pos_right c hd))
  have yb := (lt_min_iff.mp u).1.le
  have ys : y ∈ s := by
    have e : |y-c| < d := abs_lt.mpr (by constructor <;> linarith [(lt_min_iff.mp u).2])
    have g := (abs_lt.mp (p y ⟨l.trans yc.le,yb⟩ e)).2
    exact ⟨⟨l.trans yc.le,yb⟩,by linarith⟩
  exact yc.not_ge (le_csSup ⟨_,bound⟩ ys)

theorem root_system {f : Number → Number} {a b v : Number}
    (ab : a ≤ b) (cont : ContinuousBetween f a b) (left : f a ≤ v) (right : v ≤ f b) :
    ∃ s : Line, number s ∈ Set.Icc a b ∧ f (number s) = v := by
  obtain ⟨x,h,t⟩ := crossing ab cont left right
  exact ⟨give x,by rwa [recovers],by rwa [recovers]⟩

end ReasonProblem.Continuum
