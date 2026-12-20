import ReasonSpace.Consequences.Constructions.Creation
import ReasonAlgorithm.Actions
import ReasonSpace.Consequences.Decisions.Ratios

/-! Change is an additional permission. We prove feasibility of a write
and preservation of every comparison omitting the selected individual. -/
noncomputable section
namespace ReasonAlgorithm
open ReasonSpace ReasonSpace.Paper

variable {I : Type} [Fintype I]

/-- Both stages are legal systems of answers on the very same individuals. -/
def FixedExcept (x : I) (s t : Laws I) : Prop :=
  ∀ u v w : W I, u x = 0 → v x = 0 → w x = 0 → (s.r u v w ↔ t.r u v w)

def Prefers (s : Laws I) (x a b : I) : Prop :=
  s.r (atom x) (atom a) (atom b) ∧ ¬s.r (atom x) (atom b) (atom a)

theorem FixedExcept.other {x y a b : I} {s t : Laws I} (h : FixedExcept x s t)
    (hy : x ≠ y) (ha : x ≠ a) (hb : x ≠ b) :
    Prefers s y a b ↔ Prefers t y a b := by
  classical
  have e (i : I) (ne : x ≠ i) : atom i x = 0 := by simp [Ne.symm ne]
  rw [Prefers,Prefers,h _ _ _ (e _ hy) (e _ ha) (e _ hb),h _ _ _ (e _ hy) (e _ hb) (e _ ha)]

private theorem vacant {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (p : I → V) {a b : V} (ne : a ≠ b) :
    ∃ z ∉ Set.range p, dist z a < dist z b := by
  let ray (k : ℕ) := a + (k : ℝ) • (a-b)
  have h (k : ℕ) : dist (ray k) a = k * ‖a-b‖ := by
    simp [ray,dist_eq_norm,norm_smul]
  have pos := norm_pos_iff.mpr (sub_ne_zero.mpr ne)
  have inj : Function.Injective ray := by
    intro i j eq
    have d := congrArg (fun z => dist z a) eq
    simp only [h] at d
    exact_mod_cast mul_right_cancel₀ pos.ne' d
  obtain ⟨_,⟨k,rfl⟩,out⟩ := (Set.infinite_range_of_injective inj).exists_notMem_finite
    (Set.finite_range p)
  refine ⟨_,out,?_⟩
  have step : ray k - b = ((k:ℝ)+1) • (a-b) := by
    rw [add_smul,one_smul]
    unfold ray
    abel
  rw [h,dist_eq_norm,step,norm_smul,Real.norm_eq_abs,abs_of_pos (by positivity)]
  linarith

/-- Either strict preference can be specified, by swapping the anchors. -/
theorem writable (s : Laws I) {x a b : I} (xa : x ≠ a) (xb : x ≠ b) (ab : a ≠ b) :
    ∃ t : Laws I, FixedExcept x s t ∧ Prefers t x a b := by
  classical
  obtain ⟨V,g,r,_,_,p,pi,rep⟩ := s.rules.representation
  have hp : RepresentsAll p s := by
    refine ⟨pi,?_⟩
    rw [← s.toLaws_rules,← (converse p pi).2,← (ofDrawing p pi).toLaws_rules]
    exact congrArg encode (rep.trans (converse p pi).answers.symm)
  obtain ⟨z,out,closer⟩ := vacant p (pi.ne ab)
  let q (i : I) := if i = x then z else p i
  have inj : Function.Injective q := by
    intro i j eq
    unfold q at eq
    split_ifs at eq with hi hj hj
    · exact hi.trans hj.symm
    · exact (out ⟨j,eq.symm⟩).elim
    · exact (out ⟨i,eq⟩).elim
    · exact hp.1 eq
  have hq := converse q inj
  refine ⟨ofDrawing q inj,?_,?_⟩
  · intro u v w hu hv hw
    have same (t : W I) (ht : t x = 0) : mark p t = mark q t := by
      apply Finset.sum_congr rfl
      intro i _
      by_cases e : i = x
      · simp [e,ht]
      · simp [q,e]
    rw [hp.2,hq.2,Paper.read,Paper.read,Predict,Predict,same u hu,same v hv,same w hw]
  · have legal := ask_atoms xa xb ab
    rw [Prefers,hq.weak legal,hq.weak legal.rev,not_le]
    simpa [q,Ne.symm xa,Ne.symm xb] using And.intro closer.le closer

/-- The same update stated on descriptions. The old answers are required
only for descriptions in which the selected label does not occur. -/
theorem writable_answers {r : Answers I} (rules : Rules r) {x a b : I}
    (xa : x ≠ a) (xb : x ≠ b) (ab : a ≠ b) :
    ∃ t : Answers I, Rules t ∧
      (∀ u v w, ¬occurs x u → ¬occurs x v → ¬occurs x w → (r u v w ↔ t u v w)) ∧
      t (.point x) (.point a) (.point b) ∧ ¬t (.point x) (.point b) (.point a) := by
  obtain ⟨s,eq,ok⟩ := writable rules.toLaws xa xb ab
  refine ⟨s.answers,s.rules,?_,ok⟩
  intro u v w hu hv hw
  have zero (z : Term I) (h : ¬occurs x z) : weights z x = 0 :=
    le_antisymm (le_of_not_gt (mt (occurs_iff x z).mpr h)) ((valid_weights z).nn x)
  exact (encode_weights rules u v w).symm.trans (eq _ _ _ (zero u hu) (zero v hv) (zero w hw))

open scoped Classical in
def witnesses (s : Laws I) (a b : I) :=
  ∑ x : I, if Prefers s x a b then 1 else (0 : ℕ)

theorem gain_update {x a b : I} {s t : Laws I} (h : FixedExcept x s t)
    (xa : x ≠ a) (xb : x ≠ b) : witnesses t a b ≤ witnesses s a b + 1 := by
  classical
  unfold witnesses
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ x),
      ← Finset.add_sum_erase _ (fun y => if Prefers s y a b then 1 else (0:ℕ)) (Finset.mem_univ x)]
  have same : (∑ y ∈ Finset.univ.erase x, if Prefers t y a b then 1 else (0:ℕ)) =
      ∑ y ∈ Finset.univ.erase x, if Prefers s y a b then 1 else (0:ℕ) := by
    refine Finset.sum_congr rfl fun y hy => ?_
    rw [h.other (Finset.mem_erase.mp hy).1.symm xa xb]
  rw [same]
  split_ifs <;> omega

theorem gain_creation {s : Laws I} {t : Laws (Option I)} (h : Extends s t) (a b : I) :
    witnesses t (some a) (some b) ≤ witnesses s a b + 1 := by
  classical
  have k (i : I) : atom (some i) = keep (atom i) := by
    funext y
    cases y <;> simp [keep]
  have old (y : I) : Prefers t (some y) (some a) (some b) ↔ Prefers s y a b := by
    rw [Prefers,Prefers,k,k,k,h,h]
  simp only [witnesses,Fintype.sum_option,old]
  split_ifs <;> omega

/-- Project a history to the number of witnesses after each creation or update.
Even allowing unrelated boards with the same count to be spliced is harmless. -/
inductive Gains : ℕ → ℕ → ℕ → Prop where
  | start : Gains 0 0 0
  | create {J : Type} [Fintype J] {s : Laws J} {t : Laws (Option J)} {a b : J} {c u : ℕ} :
      Gains (witnesses s a b) c u → Extends s t →
      Gains (witnesses t (some a) (some b)) (c+1) u
  | update {J : Type} [Fintype J] {s t : Laws J} {x a b : J} {c u : ℕ} :
      Gains (witnesses s a b) c u → FixedExcept x s t → x ≠ a → x ≠ b →
      Gains (witnesses t a b) c (u+1)

theorem Gains.bound {n w c u : ℕ} (h : Gains w c u) (goal : n ≤ w) : n ≤ c + u := by
  suffices w ≤ c + u by omega
  clear goal
  induction h with
  | start => exact le_rfl
  | @create _ _ _ _ a b _ _ _ h ih => have := gain_creation h a b; omega
  | update _ h xa xb ih => have := gain_update h xa xb; omega

/-- Each Change consumes one or more imposed decisions, giving a work
lower bound without counting the same event twice. -/
theorem Gains.work {n w c u : ℕ} (h : Gains w c u) (goal : n ≤ w)
    (reads : ℕ) (spec : Fin u → ℕ) (nonempty : ∀ i, 1 ≤ spec i) :
    n ≤ reads + (∑ i, spec i) + c := by
  have le := Finset.sum_le_sum (s := Finset.univ) (fun i _ => nonempty i)
  simp at le
  have := h.bound goal
  omega

namespace Run

/-- One read per request. A disagreement requires one imposed preference. -/
def writes : List Bool → Run
  | [] => done
  | flip :: rest => seq (act .read)
      (seq (if flip then act .impose else done) (writes rest))

theorem writes_cost (xs : List Bool) (price : Action → Nat) :
    cost price (writes xs) = xs.length * price .read +
      xs.count true * price .impose := by
  induction xs with
  | nil => simp [writes,cost]
  | cons b bs ih => cases b <;> simp [writes,cost,ih,Nat.add_mul] <;> omega

theorem writes_bound (xs : List Bool) (n : Nat) :
    work (writes xs) = xs.length + xs.count true ∧ peak n (writes xs) = n := by
  simp [work,peak,count,writes_cost]

end Run
end ReasonAlgorithm
