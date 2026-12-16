import ReasonProblem.Coding.Row
import ReasonProblem.Classical.Negative

/-! What the negative translation says of a description. Double
negations can be combined for every finite number of obligations.
There is no analogous unrestricted shift rule in this construction. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Double
variable {A B P Q : Prop}

theorem refute (h : P) : ¬¬P := fun k => k h

theorem map (e : P ↔ Q) : (¬¬P) ↔ ¬¬Q :=
  not_congr (not_congr e)

theorem both (e : A ↔ ¬¬P) (t : B ↔ ¬¬Q) :
    (¬¬(A ∧ B)) ↔ ¬¬(P ∧ Q) :=
  ⟨fun h k => h fun a => e.mp a.1 fun p => t.mp a.2 fun q => k ⟨p,q⟩,
   fun h k => h fun a => k ⟨e.mpr (refute a.1),t.mpr (refute a.2)⟩⟩

theorem either (e : A ↔ ¬¬P) (t : B ↔ ¬¬Q) :
    (¬¬(A ∨ B)) ↔ ¬¬(P ∨ Q) :=
  ⟨fun h k => h fun a => a.elim (fun x => e.mp x fun p => k (.inl p))
    (fun y => t.mp y fun q => k (.inr q)),
   fun h k => h fun a => k (a.imp (fun p => e.mpr (refute p)) (fun q => t.mpr (refute q)))⟩

theorem gives (e : A ↔ ¬¬P) (t : B ↔ ¬¬Q) : (A → B) ↔ ¬¬(P → Q) := by
  constructor
  · intro f k
    have a : ¬¬P := fun n => k fun p => (n p).elim
    exact t.mp (f (e.mpr a)) fun q => k fun _ => q
  intro h a
  exact t.mpr fun n => h fun g => e.mp a fun p => n (g p)

theorem someValue {P A : Count → Prop} (e : ∀ i, A i ↔ ¬¬P i) :
    (¬¬∃ i, A i) ↔ ¬¬∃ i, P i :=
  ⟨fun h k => h fun ⟨i,a⟩ => (e i).mp a fun p => k ⟨i,p⟩,
   fun h k => h fun ⟨i,p⟩ => k ⟨i,(e i).mpr (refute p)⟩⟩

theorem every {P A : Count → Prop} (e : ∀ i, A i ↔ ¬¬P i)
    (enough : (∀ i, ¬¬P i) → ¬¬∀ i, P i) :
    (∀ i, A i) ↔ ¬¬∀ i, P i :=
  ⟨fun h => enough fun i => (e i).mp (h i),
   fun h i => (e i).mpr fun k => h fun t => k (t i)⟩

theorem bounded (P : Count → Prop) : ∀ n, (∀ i, ¬¬(i <ₙ n → P i)) → ¬¬∀ i, i <ₙ n → P i := by
  refine Attach.every (fun n => (∀ i, ¬¬(i <ₙ n → P i)) → ¬¬∀ i, i <ₙ n → P i)
    (fun _ => refute fun i e => (not_lt_zero _ e).elim) ?_
  intro n h t fail
  apply h (fun i k => t i fun p => k fun g => p (g.then_le (le_next n)))
  intro earlier
  apply t n
  intro last
  apply fail
  intro i w
  rcases (lt_next.mp w).cases with rfl|v
  · exact last (before _)
  exact earlier i v

theorem fixed (P : Count → Prop) (d : ∀ i, Decidable (P i)) :
    (∀ i, ¬¬P i) → ¬¬∀ i, P i :=
  fun h => refute fun i => (d i).byCases id (fun k => (h i k).elim)

end Double
end ReasonProblem.Describe
