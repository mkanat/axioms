import ReasonProblem.Recognition.Examples

/-! Each individual numerical request can even have a constant
answer on the whole promise, without one program for all requests. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility FiniteRecord
noncomputable section
open Classical
variable {J : Type} [Fintype J] {C : Laws J → Prop} {T : ℕ → Laws J → Prop}

theorem positive (a : Recognized C T) (n : ℕ) : Positive C (T n) := by
  obtain ⟨S,_,r,x,_,_,e⟩ := a
  intro s c h
  obtain ⟨l,t⟩ := Decision.replay ((e n s c).mp h)
  exact ⟨l,fun u d g => (e n u d).mpr (t u g)⟩

theorem constant_request (p : Prop) : Decided C (fun _ _ => p) := by
  have c : ComputablePred (fun _ : ℕ => p) :=
    decide_via (Computable.const (decide p)) (by simp)
  refine ⟨ℕ,inferInstance,finish J (fun _ => p),id,simple c,Computable.id,
    fun _ _ _ => ⟨⟨_,.done rfl⟩,?_⟩⟩
  intro b a
  cases a with
  | done e => rw [← Sum.inl.inj e,decide_eq_true_eq]
  | query e => simp [finish] at e

theorem separately (q : Question J) (h : ∃ s, C s) :
    ∃ P : ℕ → Prop, (∀ n, Decided C (fun _ _ => P n)) ∧
      ¬Recognized C (fun n _ => P n) ∧ ¬Recognized C (fun n _ => ¬P n) := by
  obtain ⟨s,c⟩ := h
  let B := {p : Book J // Written p}
  let _ : Countable B := books
  obtain ⟨p,w,_⟩ := nothing (C := C) q
  let _ : Nonempty B := ⟨⟨p,w⟩⟩
  obtain ⟨f,onto⟩ := exists_surjective_nat (B × Bool)
  let P (i : ℕ) := (∃ k, Pass (f i).1.val s (i,k)) ↔ (f i).2 = true
  refine ⟨P,fun n => constant_request _,?_,?_⟩
  · intro yes
    obtain ⟨a,u,l⟩ := (recognition q).mp yes
    obtain ⟨i,e⟩ := onto (⟨a,u⟩,false)
    have k := l i s c
    simp only [P,e,Bool.false_eq_true,iff_false] at k
    tauto
  intro no
  obtain ⟨a,u,l⟩ := (recognition q).mp no
  obtain ⟨i,e⟩ := onto (⟨a,u⟩,true)
  have k := l i s c
  simp only [P,e,iff_true] at k
  tauto

end
end ReasonProblem.Recognition
