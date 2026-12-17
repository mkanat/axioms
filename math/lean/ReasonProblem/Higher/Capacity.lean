import ReasonProblem.Higher.Diagonal
import ReasonProblem.Higher.Bundle

/-! Bounds on the range of any proposed naming scheme, without an
effectiveness condition or a restriction on how the name is interpreted. -/
namespace ReasonProblem.Higher
open ReasonSpace.Paper Possibility Current StabilitySearch
noncomputable section

def Fits (T : Type) := ∃ f : T → Replies, Function.Injective f

theorem fits_iff (T : Type) :
    Fits T ↔ ∃ f : T → World, (∀ t, premise (f t)) ∧ Function.Injective f := by
  constructor
  · rintro ⟨n,e⟩
    exact ⟨system ∘ n,fun _ => initial_preference _,injective.comp e⟩
  rintro ⟨f,_,h⟩
  exact ⟨all ∘ f,distinct.comp h⟩

theorem countable (T : Type) [Countable T] : Fits T := by
  obtain ⟨f,h⟩ := Countable.exists_injective_nat T
  refine ⟨fun x i => decide (f x = i),fun x y e => ?_⟩
  have g := congrFun e (f y)
  exact h (by simpa using g)

theorem choice_of_stock (T : ℕ → Type) (a : ∀ n, Fits (T n)) :
    Fits ((n : ℕ) × T n) := by
  unfold Fits at a
  choose f h using a
  obtain ⟨g,k⟩ := countable ℕ
  refine ⟨fun x => join (g x.1) (f x.1 x.2),?_⟩
  rintro ⟨n,x⟩ ⟨m,y⟩ t
  obtain ⟨i,b⟩ := paired.mp t
  have u : n = m := k i
  cases u
  exact congrArg (Sigma.mk n) (h n b)

def flatten (a : ℕ → Replies) : Replies :=
  fun i => a (Nat.unpair i).1 (Nat.unpair i).2

theorem unpack (a : ℕ → Replies) (n i : ℕ) : flatten a (Nat.pair n i) = a n i := by
  simp [flatten]

theorem sequence (T : ℕ → Type) (h : ∀ n, Fits (T n)) :
    Fits ((n : ℕ) → T n) := by
  unfold Fits at h
  choose f t using h
  refine ⟨fun x => flatten (fun n => f n (x n)),fun x y e => ?_⟩
  funext n
  apply t
  funext i
  simpa only [unpack] using congrFun e (Nat.pair n i)

theorem stock (J : Type) [Fintype J] : Fits (Laws J) := ⟨_,distinct⟩

abbrev VariableStock := (n : ℕ) × Laws (Fin n)
abbrev Library := ℕ → VariableStock

theorem library : Fits Library := sequence (fun _ => VariableStock)
  (fun _ => choice_of_stock (fun n => Laws (Fin n)) (fun _ => stock _))

theorem all_countable (T : Type) [Countable T] :
    ∃ ask : World → T → Prop, ∀ P : T → Prop,
      ∃ s, premise s ∧ ∀ x, ask s x ↔ P x := by
  obtain ⟨f,h⟩ := Countable.exists_injective_nat T
  refine ⟨fun s x => look s (standard.symm (f x)) = true,fun P => ?_⟩
  obtain ⟨s,a,_,k⟩ := realizes_all (fun n => ∃ x, standard.symm (f x) = n ∧ P x)
  exact ⟨s,a,fun x => (k _).trans (by simp [h.eq_iff])⟩

theorem missing {S T : Type} (small : Fits S) {g : Replies → T}
    (many : Function.Injective g) (holds : S → T → Prop) :
    ∃ P : T → Prop, ∀ s, ¬∀ x, holds s x ↔ P x := by
  obtain ⟨f,h⟩ := small
  exact Diagonal.omitted (g ∘ f) (many.comp h) holds

theorem prescribed {J S : Type} [Fintype J] {C : Laws J → Prop}
    (closed : Freedom.Prescribed C) (choices : Freedom.Multiple C)
    (small : Fits S) (holds : S → {s // C s} → Prop) :
    ∃ P : {s // C s} → Prop, ∀ a, ¬∀ x, holds a x ↔ P x := by
  obtain ⟨e⟩ := Freedom.sequence_size closed choices
  exact missing small e.symm.injective holds

theorem no_list (holds : Library → World → Prop) :
    ∃ P : World → Prop, ∀ a, ¬∀ x, holds a x ↔ P x := missing library injective holds

end
end ReasonProblem.Higher
