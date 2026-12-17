import ReasonProblem.Quantifiers.Transfer

/-! A countable family whose members have a common level stays at
that level under disjunction and conjunction. -/
namespace ReasonProblem.Quantifiers
open Possibility
variable {X S : Type} {n : ℕ} {d : S → Replies} {c : X → Replies}

theorem countable {P : ℕ → Replies → Prop} (h : ∀ i, Level n (P i)) :
    Level n (fun x => ∃ i, P i x) ∧ Level n (fun x => ∀ i, P i x) := by
  induction n generalizing P with
  | zero => exact ⟨.any P h,Generated.every P h⟩
  | succ n ih =>
    simp only [Level] at h
    choose Q a e using h
    let D i z := Q i (Higher.join (left z) (right (right z))) ∨ ¬Mark i (left (right z))
    have u : ∀ i, Level n (D i) := fun i =>
      (((a i).pull (fst.pair (snd.comp snd)).map).combine
        (seen ((check_mark i).pull (fst.comp snd))).deny).1
    let E i z := Q i (Higher.join (left z) (row i (right z)))
    have v : ∀ i, Level n (E i) :=
      fun i => (a i).pull (fst.pair ((rows i).comp snd)).map
    constructor
    · refine ⟨_,(ih u).2,fun x => ?_⟩
      simp only [e,D,take_left,take_right]
      constructor
      · rintro ⟨i,y,k⟩
        refine ⟨Higher.join (tag i) y,fun t => ?_⟩
        have g := t i
        simp only [take_left,take_right] at g
        exact g.elim k (fun no => no (fun _ _ => rfl))
      rintro ⟨z,k⟩
      obtain ⟨i,t⟩ := not_forall.mp k
      exact ⟨i,right z,fun j => t (Or.inl j)⟩
    refine ⟨_,(ih v).1,fun x => ?_⟩
    simp only [e,E,take_left,take_right]
    constructor
    · intro k
      choose y b using k
      refine ⟨Higher.flatten y,?_⟩
      rintro ⟨i,t⟩
      rw [unrow] at t
      exact b i t
    exact fun ⟨z,k⟩ i => ⟨row i z,fun t => k ⟨i,t⟩⟩

theorem common_level (a : Valid d) {P : ℕ → X → Prop} (h : ∀ i, At d n c (P i)) :
    At d n c (fun x => ∃ i, P i x) ∧ At d n c (fun x => ∀ i, P i x) := by
  choose Q k e using fun i => (across a _ _ _).mp (h i)
  obtain ⟨u,v⟩ := countable k
  exact ⟨(across a _ _ _).mpr ⟨_,u,fun x => exists_congr fun i => e i x⟩,
    (across a _ _ _).mpr ⟨_,v,fun x => forall_congr' fun i => e i x⟩⟩

end ReasonProblem.Quantifiers
