import ReasonProblem.Consequence
import ReasonProblem.Foundations.Choice
import ReasonProblem.Logic.Arithmetic

/-! The unrestricted tests are compared with their exact logical
requirements. The finite checks below need none of those principles. -/
namespace ReasonProblem.Answers
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open Consequence Current

variable {W V : Type}

def Determined (r : W → Prop) (d : W → V → Prop) :=
  (∀ w, r w → ∃ v, d w v) ∧ (∀ w, r w → ∀ v y, d w v → d w y → v = y)

theorem definition (r : W → Prop) (d : W → V → Prop) :
    Determined r d ↔ ∀ w, r w → ∃! v, d w v := by
  constructor
  · rintro ⟨h,k⟩ w e
    obtain ⟨y,g⟩ := h w e
    exact ⟨y,g,fun v t => k w e _ _ t g⟩
  intro h
  exact ⟨fun w e => (h w e).exists,fun w e _ _ => (h w e).unique⟩

/-- A consistent record and decisions about the identity of written
possibilities suffice for the branch test. -/
theorem split [DecidableEq W] (r : W → Prop) (existsHere : ∃ w, r w) :
    (∀ p q : W → Prop, Forces r (fun w => p w ∨ q w) → Forces r p ∨ Forces r q) ↔
      ∀ a b, r a → r b → a = b := by
  constructor
  · intro h a b ha hb
    rcases h (· = b) (· ≠ b) (fun w _ => Decidable.em (w = b)) with ok|empty
    · exact ok a ha
    exact (empty b hb rfl).elim
  intro unique p q all
  obtain ⟨z,h⟩ := existsHere
  rcases all z h with a|b
  · exact .inl fun w hw => unique z w h hw ▸ a
  exact .inr fun w hw => unique z w h hw ▸ b

/-- In the space application, a given answer differs between two
lawful systems. There is no need to decide equality of systems. -/
theorem difference (r : W → Prop) (p : W → Prop) (cases : ∀ w, r w → p w ∨ ¬p w)
    (here : ∃ w, r w ∧ p w) (there : ∃ w, r w ∧ ¬p w) :
    Forces r (fun w => p w ∨ ¬p w) ∧ ¬Forces r p ∧ ¬Forces r (fun w => ¬p w) := by
  obtain ⟨u,a,h⟩ := here
  obtain ⟨v,b,k⟩ := there
  exact ⟨cases,fun f => k (f _ b),fun g => g _ a h⟩

theorem letters (p : Formula Count) (b : Bool) :
    Proof [] p b ↔ ∀ v, eval v p = b :=
  @readable Count Arithmetic.decideEqual p b

theorem follows (p q : Formula Count) :
    Proof [] (.neg (.both p (.neg q))) true ↔
      Forces (fun v => eval v p = true) (fun v => eval v q = true) := by
  apply (letters _ _).trans
  apply forall_congr'
  intro v
  change (!(eval v p && !(eval v q))) = true ↔ (eval v p = true → eval v q = true)
  cases eval v p <;> cases eval v q <;> decide

def Stable (p : Prop) := ¬¬p → p

theorem exclude (p f : W → Prop) (s : ∀ x, p x → Stable (f x)) :
    (∀ x, p x → f x) ↔ ¬∃ x, p x ∧ ¬f x :=
  ⟨fun h ⟨x,a,b⟩ => b (h x a),fun h x a => s _ a fun b => h ⟨x,a,b⟩⟩

def Exclusion := ∀ {X : Type} (p f : X → Prop),
  (∀ x, p x → f x) ↔ ¬∃ x, p x ∧ ¬f x

theorem unrestricted : Exclusion ↔ ∀ p, Stable p := by
  constructor
  · intro h p k
    exact (h (fun _ : Unit => True) (fun _ => p)).mpr (fun ⟨_,_,g⟩ => k g) () trivial
  exact fun h _ p f => exclude p f fun x _ => h (f x)

theorem for_tests {p : W → Prop} (test : W → Bool) :
    (∀ x, p x → test x = true) ↔ ¬∃ x, p x ∧ ¬test x = true :=
  exclude _ _ fun _ _ => Decidable.byContradiction

end ReasonProblem.Answers
