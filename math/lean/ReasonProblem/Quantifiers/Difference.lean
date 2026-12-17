import ReasonProblem.Quantifiers.Systems

/-! A reader can supply every sequence while omitting distinctions
made by the full catalogue, even under the initial strict preference. -/
namespace ReasonProblem.Quantifiers
open ReasonSpace ReasonSpace.Paper Possibility Possibility.Reader StabilitySearch
noncomputable section
variable {K : Type} {w : PairOf I} {u : Band} {r : Parameter}

theorem below (h : Describes w u) (e : r.val ≤ (u.left:ℝ)) (n : Term K) :
    (walk (turn (world r)) n w).1 = false := by
  induction n generalizing w u with
  | point =>
    have m : ReasonSpace.Paper.mark (draw r) (weights (middle w)) = (↑(u.middle Possibility.half) : ℝ) := by
      simp [ReasonSpace.Paper.mark,Fin.sum_univ_succ,draw,h.mid.atB,h.mid.atX]
    have x : (world r).r A X (weights (middle w)) := by
      apply ((represents r).weak h.question).mpr
      have p : 0 < (↑(u.middle Possibility.half) : ℝ) := by exact_mod_cast h.positive
      rw [m]
      simpa [A,X,mark_atom,draw,Real.dist_eq,abs_of_pos r.property.1,abs_of_pos p] using
        e.trans (show (u.left : ℝ) ≤ (↑(u.middle Possibility.half) : ℝ) by exact_mod_cast (center h.lt).1)
    exact ite_eq_left x
  | joint _ n _ ih =>
    let b := turn (world r) (middle w)
    let c := turn (world r) (middle (side w b))
    have k : (u.left : ℝ) ≤ ((u.step Possibility.half b c).left : ℝ) := by
      exact_mod_cast (step_ok h.lt b c).2.2.2.1
    exact ih (h.block b c) (e.trans k)

theorem blank (a : r.val ≤ 1/4) : decode (world r) = fun _ => false := by
  have k : r.val ≤ ((Window.start Possibility.half (0:ℚ) 1).left : ℝ) := by
    norm_num [Window.start,Window.inner,Window.middle,Possibility.half]
    exact a
  exact funext fun i => below start_ok k (Current.useAt (0:I) 1 (Current.standard.symm i))

theorem same_replies :
    ∃ s t : World, premise s ∧ premise t ∧ decode s = decode t ∧ Higher.all s ≠ Higher.all t := by
  let a : Parameter := ⟨1/8,by constructor <;> norm_num⟩
  let b : Parameter := ⟨1/4,by constructor <;> norm_num⟩
  have ne : a ≠ b := fun h => by
    have e := congrArg Subtype.val h
    norm_num [a,b] at e
  exact ⟨_,_,starts a,starts b,(blank (r := a) (by norm_num [a])).trans
    (blank (r := b) (by norm_num [b])).symm,fun h => ne (different (Higher.distinct h))⟩

end
end ReasonProblem.Quantifiers
