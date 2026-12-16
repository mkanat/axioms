import ReasonProblem.Collapse
import ReasonProblem.CountingSpace

/-! How a whole finite set diagram fits along one lawful history. -/
namespace ReasonProblem.HF
open Counting ReasonSpace.Paper
local infix:50 " ∈ₕ " => Mem

def mark {A : Type} (h : History A) := standard (count h)

theorem stage (n : ℕ) : ∃ (A : Type) (h : History A), mark h = n := by
  induction n with
  | zero => exact ⟨Empty, .start, rfl⟩
  | succ n ih =>
    obtain ⟨A,h,rfl⟩ := ih
    exact ⟨Option A, .add h (Equiv.refl _), standard_next (count h)⟩

/-- Each selected prefix inherits a full lawful stage from this very
realization. The next step retains all its old answers. -/
inductive Visited : {A : Type} → (h : History A) →
    {I : Type} → [Fintype I] → (s : Laws I) → (e : A ≃ I) → ℕ → Prop where
  | here {A I : Type} [Fintype I] {h : History A} {s : Laws I} {e : A ≃ I}
      (ok : Realized h s e) : Visited h s e (mark h)
  | before {A B I : Type} [Fintype I] {h : History A} (a : B ≃ Option A)
      {s : Laws I} {t : Laws (Option I)} {e : A ≃ I} {n : ℕ}
      (old : Visited h s e n) (preserves : Extends s t) :
      Visited (.add h a) t (a.trans (Equiv.optionCongr e)) n

theorem prefixes {A I : Type} [Fintype I] {h : History A} {s : Laws I} {e : A ≃ I}
    (ok : Realized h s e) (n : ℕ) : Visited h s e n ↔ n ≤ mark h := by
  constructor
  · intro seen
    clear ok
    induction seen with
    | here => exact le_rfl
    | before _ _ _ ih =>
      unfold mark at *
      rw [step, standard_next]
      exact Nat.le_succ_of_le ih
  intro le
  induction ok with
  | start s =>
    have eq : n = 0 := Nat.eq_zero_of_le_zero le
    subst n
    exact .here (.start s)
  | add a past preserves ih =>
    rcases Nat.eq_or_lt_of_le le with eq | lt
    · subst n
      exact .here (.add a past preserves)
    unfold mark at lt
    rw [step, standard_next] at lt
    exact .before a (ih (Nat.le_of_lt_succ lt)) preserves

theorem one_history (n : ℕ) :
    ∃ (A : Type) (h : History A) (I : Type) (_ : Fintype I) (s : Laws I) (e : A ≃ I),
      Realized h s e ∧ mark h = n ∧
      (∀ k, Visited h s e k ↔ k ≤ n) ∧
      (∀ a b, Visited h s e a → b ∈ₕ a → Visited h s e b) := by
  obtain ⟨A, h, rfl⟩ := stage n
  obtain ⟨I, inst, s, e, ok⟩ := realizable h
  exact ⟨A,h,I,inst,s,e,ok,rfl,prefixes ok, fun a b seen m =>
    (prefixes ok b).mpr ((smaller m).le.trans ((prefixes ok a).mp seen))⟩

/-- For a finite family, every vertex has a name on one and the same
path. Edges can only go to strictly earlier stages. -/
theorem finite_diagram {V : Type*} [Fintype V] (kids : V → Finset V)
    (wf : WellFounded (fun x y => x ∈ kids y)) (distinct : Function.Injective kids) :
    ∃ (A : Type) (h : History A) (I : Type) (_ : Fintype I) (s : Laws I) (e : A ≃ I)
      (f : V → ℕ), Realized h s e ∧ Function.Injective f ∧
      (∀ v, Visited h s e (f v)) ∧ (∀ x y, f x ∈ₕ f y ↔ x ∈ kids y) := by
  obtain ⟨f, spec, _⟩ := collapse kids wf
  have inj := (faithful kids wf spec).mpr distinct
  obtain ⟨A,h,I,inst,s,e,ok,_,visited,_⟩ := one_history (Finset.univ.sup f)
  exact ⟨A,h,I,inst,s,e,f,ok,inj,
    fun v => (visited _).mpr (Finset.le_sup (Finset.mem_univ v)), embeds kids spec inj⟩

end ReasonProblem.HF
