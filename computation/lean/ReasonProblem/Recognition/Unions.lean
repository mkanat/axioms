import ReasonProblem.Recognition.Cylinders
import ReasonProblem.Recognition.Exact

/-! Combining any fixed finite family of finite records. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions FiniteRecord Evidence
noncomputable section
open Classical
variable {J : Type} [Fintype J] {C : Laws J → Prop} {P T : ℕ → Laws J → Prop}

theorem Listed.change (h : Listed C P) (k : ∀ n s, C s → (T n s ↔ P n s)) :
    Listed C T := by
  obtain ⟨p,w,a⟩ := h
  exact ⟨p,w,fun n s x => (k n s x).trans (a n s x)⟩

theorem Listed.disj (a : Listed C P) (b : Listed C T) :
    Listed C (fun n s => P n s ∨ T n s) := by
  obtain ⟨p,w,f⟩ := a
  obtain ⟨q,v,g⟩ := b
  refine ⟨_,w.merge_ok v,fun n s h => ?_⟩
  dsimp only
  rw [f n s h,g n s h]
  constructor
  · rintro (⟨j,jh⟩|⟨j,jh⟩)
    · exact one_row (j := j) p q true jh
    exact one_row (j := j) p q false jh
  rintro ⟨i,m⟩
  rw [merged] at m
  split at m
  · exact Or.inl ⟨_,m⟩
  exact Or.inr ⟨_,m⟩

variable (q : Question J)

def empty : Book J where
  enabled _ := False
  width _ := 0
  query _ := q
  keep _ _ := False

include q

theorem nothing : Listed C (fun _ _ => False) := by
  have no (X : Type) [Primcodable X] : ComputablePred (fun _ : X => False) :=
    decide_via (Computable.const false) (by simp)
  exact ⟨empty q,⟨no _,Computable.const 0,fixed_question q,no _⟩,
    fun _ _ _ => by simp [empty,Pass]⟩

theorem record (l : List (Question J)) (s : Laws J) :
    Listed C (fun _ t => Agree answer l s t) := by
  refine ⟨_,test_ok q l s,fun _ _ _ => ?_⟩
  simp only [test_correct,exists_const]

theorem finite_or {I : Type} (A : I → Laws J → Prop)
    (a : ∀ i, Listed C (fun _ s => A i s)) (l : List I) :
    Listed C (fun _ s => ∃ i ∈ l, A i s) := by
  induction l with
  | nil => exact (nothing (C := C) q).change (by simp)
  | cons i l ih => exact ((a i).disj ih).change (by simp)

end
end ReasonProblem.Recognition
