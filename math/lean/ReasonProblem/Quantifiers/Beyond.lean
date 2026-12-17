import ReasonProblem.Quantifiers.Strict

/-! One countable disjunction, with no common finite bound on the
levels of its alternatives, goes beyond every finite level. -/
namespace ReasonProblem.Quantifiers
open Possibility
noncomputable section
variable {S : Type} {d r : S → Replies}

def alternative (d r : S → Replies) (i : ℕ) (s : S) :=
  Mark i (left (r s)) ∧ ¬U i (right (r s)) (d s)

def beyond (d r : S → Replies) (s : S) := ∃ i, alternative d r i s

theorem part_at (a : Valid d) (b : Reads d r) (i : ℕ) :
    At d (i+2) d (alternative d r i) := by
  obtain ⟨f,m,k⟩ := b.extend
  have tag_ok := (fst.map.comp m).pull (seen (check_mark i))
  have u := ((joint i).pull ((snd.map.comp m).pair unchanged.map)).complement
  refine (across a _ _ _).mpr ⟨_,(u.combine tag_ok).2,fun s => ?_⟩
  simp only [alternative,take_left,take_right,k,and_comm]

theorem beyond_all (a : Valid d) (surj : Function.Surjective r) (n : ℕ) :
    ¬At d n d (beyond d r) := by
  intro h
  obtain ⟨Q,u,g⟩ := (across a _ _ _).mp (h.weaken a)
  obtain ⟨t,e⟩ := (universal n Q).mp u
  obtain ⟨s,k⟩ := surj (Higher.join (tag n) t)
  have m : Mark n (left (r s)) := by
    rw [k,take_left]
    exact fun _ _ => rfl
  have v := (g s).trans (e (d s))
  have no : ¬U n t (d s) := by
    intro p
    obtain ⟨i,j,w⟩ := v.mpr p
    cases exclusive m j
    rw [k,take_right] at w
    exact w p
  exact no (v.mp ⟨n,m,by rw [k,take_right]; exact no⟩)

theorem unbounded_union (a : Valid d) :
    ∃ F : ℕ → S → Prop, (∀ n, At d (n+2) d (F n)) ∧
      ∀ n, ¬At d n d (fun s => ∃ i, F i s) := by
  obtain ⟨r,b,k⟩ := a.2
  exact ⟨alternative d r,part_at a b,beyond_all a k⟩

end
end ReasonProblem.Quantifiers
