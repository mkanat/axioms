import ReasonProblem.Diagrams.ReadingSlots

/-! Conditions for a graph to define a total bracket, closed on the pool.
Existence and uniqueness are required only up to equality as interpreted in the
space of objects. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {U : Universe} {V : Type}

def wellFormed (L : Places V) (q : Graph) : Formula V :=
  let d := L.more.more.more
  let x := some (some none)
  let y := some none
  Formula.and (.member L.blank L.pool)
    (.all (.all (.ex (.and (link q d.parameters x y none)
      (.and (.imp (.member x d.pool) (.imp (.member y d.pool) (.member none d.pool)))
        (.all (.imp (link q d.more.parameters (some x) (some y) none)
          (.equal none (some none)))))))))

def Brackets (q : Graph) (ρ : Sign → Obj U) (F o : Obj U) :=
  o ∈ᵛ F ∧ ∀ x y, ∃ z, entry q ρ x y z ∧
    (x ∈ᵛ F → y ∈ᵛ F → z ∈ᵛ F) ∧ ∀ w, entry q ρ x y w → w ≈ᵛ z

variable {K : Reading U} {ρ : Sign → Obj U} {L : Places V} {s : V → Obj U}
  {q : Graph} {F o : Obj U}

theorem wellAt (q : Graph) (t : ∀ i, s (L.parameters i) = ρ i) :
    Holds Equal Mem (wellFormed L q) s ↔ Brackets q ρ (s L.pool) (s L.blank) := by
  apply and_congr Iff.rfl
  apply forall_congr'
  intro x
  apply forall_congr'
  intro y
  apply exists_congr
  intro z
  have g : ∀ i, put3 s z y x (L.more.more.more.parameters i) = ρ i := t
  apply and_congr (linked q g _ _ _)
  apply and_congr Iff.rfl
  apply forall_congr'
  intro w
  have e : ∀ i, place (put3 s z y x) w (L.more.more.more.more.parameters i) = ρ i := t
  exact imp_congr (linked q e _ _ _) Iff.rfl

theorem Reading.brackets (a : K.graph q ρ) : Brackets q ρ K.pool K.blank :=
  ⟨K.first,fun x y => ⟨K.join x y,(a _ _ _).mpr (.refl _),
    fun l r => K.closed l r,fun w => (a x y w).mp⟩⟩

theorem Brackets.unique (h : Brackets q ρ F o) (x y : Obj U) : Unique (entry q ρ x y) := by
  obtain ⟨z,t,_,e⟩ := h.2 x y
  exact ⟨⟨z,t⟩,fun a b l r => (e a l).trans (e b r).symm⟩

def Brackets.join (h : Brackets q ρ F o) (x y : Obj U) :=
  describe (entry q ρ x y) (h.unique x y)

theorem Brackets.graph (h : Brackets q ρ F o) (x y z : Obj U) :
    entry q ρ x y z ↔ z ≈ᵛ h.join x y := by
  refine ⟨fun m => (described m).symm,?_⟩
  intro e
  obtain ⟨t,k⟩ := (h.unique x y).1
  exact (entryEq (.refl _) (.refl _) (e.trans (described (h := h.unique x y) k))).mpr k

def Brackets.read (h : Brackets q ρ F o) (w : Obj U) : Reading U where
  pool := F
  blank := o
  marks := w
  join := h.join
  first := h.1
  closed {x y} l r := by
    obtain ⟨z,k,t,_⟩ := h.2 x y
    exact (t l r).left ((h.graph x y z).mp k)
  respects {x y u v} l r :=
    (h.graph u v _).mp ((entryEq l r (.refl _)).mp ((h.graph x y _).mpr (.refl _)))

end Approximation

end ReasonProblem.Diagrams.Reflection
