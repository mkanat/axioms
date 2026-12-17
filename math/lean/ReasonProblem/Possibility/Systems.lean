import ReasonProblem.Possibility.Answers
import ReasonProblem.Possibility.Separation

/-! The prescribed answers give an actual lawful system. We apply
the two tests and a Stability witness to the rational drawings. There
is no passage to a real limit or appeal to forward representation. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper StabilitySearch Filter
noncomputable section
variable (p : Replies) {a x y : W I}

theorem unit (n : ℕ) (u : Valid a) : |place p n a| ≤ 1 := by
  have e : place p n a = a 1 - a 2 * (pointAt p n).val := by
    simp [place,mark,Fin.sum_univ_succ,draw,sub_eq_add_neg]
  have m := u.mass
  simp only [I,Fin.sum_univ_succ,Finset.univ_eq_empty,Finset.sum_empty] at m
  change a 0 + (a 1 + (a 2 + 0)) = 1 at m
  have low := mul_nonneg (u.nn 2) (pointAt p n).property.1.le
  have high := mul_le_of_le_one_right (u.nn 2) (pointAt p n).property.2.le
  rw [e,abs_le]
  constructor <;> linarith [u.nn 0,u.nn 1,u.nn 2]

theorem small (n : ℕ) (u : Valid a) (v : Valid y) : gap p n a y ≤ 2 := by
  rw [gap,Real.dist_eq]
  exact (abs_sub _ _).trans (by linarith [unit p n u,unit p n v])

theorem still_strict (ok : Ask a x y) (h : ¬reply p a y x) :
    ∃ k, 0 < k ∧ ∀ᶠ n in atTop, gap p n a x < gap p n a (mix a y k) := by
  obtain ⟨d,pos,e⟩ := strict p ok h
  obtain ⟨j,g⟩ := exists_pow_lt_of_lt_one pos (by norm_num : (2:ℝ)⁻¹ < 1)
  refine ⟨j+1,Nat.zero_lt_succ _,?_⟩
  filter_upwards [e] with n f
  have m := mul_le_mul_of_nonneg_left (small p n ok.subject ok.second)
    (by unfold share; positivity : 0 ≤ share (j+1))
  have v : share (j+1) * 2 < d := by rw [share,pow_succ]; linarith
  have E : gap p n a (mix a y (j+1)) = (1-share (j+1))*gap p n a y :=
    distance_mix _ _ _ (Nat.zero_lt_succ j)
  rw [E]
  linarith

theorem stable : Stable (reply p) := by
  intro a x y ok h
  obtain ⟨k,pos,e⟩ := still_strict p ok h
  obtain ⟨n,g⟩ := e.exists
  have ne : a ≠ mix a y k := by
    intro m
    have u := (dist_nonneg.trans_lt g).ne
    exact u (dist_eq_zero.mpr (congrArg _ m)).symm
  have xy : x ≠ mix a y k := fun m => g.ne (congrArg (gap p n a) m)
  obtain ⟨i,j,t,u,v,w,o,r,s⟩ := ok.reps
  have present : 0 < mix a y k t := by
    cases k with
    | zero => omega
    | succ l =>
      rw [mix_succ,pair_apply]
      exact half_pos (add_pos_of_nonneg_of_pos ((ok.subject.mixed ok.second l).nn _) w)
  have ask : Ask a x (mix a y k) :=
    ⟨ok.subject,ok.first,ok.subject.mixed ok.second k,ok.px,ne,xy,i,j,t,u,v,present,o,r,s⟩
  refine ⟨k,pos,ask,fun b => ?_⟩
  obtain ⟨m,l,c⟩ := (e.and b).exists
  exact l.not_ge ((reads p m ask.rev).mp c)

theorem all_questions : Settles (sample p) (reply p) := settled p

theorem separation : Separates (reply p) :=
  (all_questions p).separation_of_tests
    (fun n => ⟨ℝ,inferInstance,inferInstance,_,represents (pointAt p n)⟩) (stable p)

def system : World := (all_questions p).law (separation p) (stable p)

theorem initial_preference : premise (system p) := by
  refine ⟨(all_questions p).eventual.mpr ?_,(all_questions p).missing.mpr ?_⟩
  · exact Eventually.of_forall fun n => (starts (pointAt p n)).1
  exact Eventually.of_forall fun n => (starts (pointAt p n)).2

end
end ReasonProblem.Possibility
