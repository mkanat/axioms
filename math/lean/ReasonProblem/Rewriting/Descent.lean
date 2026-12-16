import ReasonProblem.Rewriting.Evidence
import ReasonProblem.Rewriting.Questions

/-! Each removal that omits a particular name doubles the guaranteed
contribution. The result applies across all possible decompositions,
including decompositions of a different spelling of the participant. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

open Ratio CollectionRatioSyntax

theorem split_help {p : Ratio} (h : Shows i (joint u v) p) (k : ¬ Occurs i u) :
    ∃ r, Shows i v r ∧ p ≤ᵣ Formation.lower r := by
  obtain ⟨s,r,a,b,d⟩ := h
  have low := Ratio.Le.of_not_lt (fun f => k (a.present f))
  exact ⟨_,b,d.chain (Shows.monotone low (Ratio.refl _))⟩

theorem cannot (h : Shows i (joint u v) one) (k : ¬ Occurs i u) : False := by
  obtain ⟨_,b,e⟩ := split_help h k
  exact (Formation.decreases zero).not_le
    (e.chain (Shows.monotone (Ratio.refl _) b.upper))

theorem down (h : Shows i (joint u v) (Formation.value (next n))) (k : ¬ Occurs i u) :
    Shows i v (Formation.value n) := by
  obtain ⟨_,b,e⟩ := split_help h k
  exact b.relax (Formation.sum_iff.mp e).remove_left

def Local (i : I) (P : Term I → Prop) :=
  ∀ x, Legal x → Occurs i x →
    (∀ u y, Legal u → Legal y → ¬Regroup u y → ¬Occurs i u →
      Regroup x (joint u y) → P y) → P x

theorem removal (i : I) (P : Term I → Prop) (step : Local i P)
    (hx : Legal x) (pos : Occurs i x) : P x := by
  suffices ∀ k, ∀ x, Legal x → Shows i x (Formation.value k) → P x by
    obtain ⟨k,t,e,h⟩ := expand x
    exact this k x hx ((Shows.respects e).mpr (Shows.contributes h ((path e i).mp pos)))
  apply Attach.every
  · intro t h g
    apply step t h (g.present (Formation.bounds zero).1)
    exact fun _ _ _ _ _ k e => (cannot ((Shows.respects e).mp g) k).elim
  intro n ih t h g
  apply step t h (g.present (Formation.bounds _).1)
  exact fun _ _ _ l _ k e => ih _ l (down ((Shows.respects e).mp g) k)

theorem single (t : Term I) (h : ∀ i, Occurs i t → a = i) : Regroup t (point a) := by
  induction t with
  | point i =>
    have k := h i rfl
    rw [k]
    exact .refl _
  | joint l r u v =>
    exact (Regroup.inside (u fun i g => h i (.inl g))
      (v fun i g => h i (.inr g))).trans (.keep _)

theorem cannot_start (h : Shows i (joint (point a) v) one) : a = i := by
  obtain ⟨p,_,k,l,e⟩ := h
  rcases k with d|d
  · exact d.1
  exact ((Formation.decreases zero).not_le (e.chain (Shows.monotone d l.upper))).elim

theorem next_or_same (h : Shows i (joint (point a) v) (Formation.value (next n))) :
    a = i ∨ Shows i v (Formation.value n) := by
  obtain ⟨p,_,k,l,e⟩ := h
  rcases k with d|d
  · exact .inl d.1
  exact .inr (l.relax (Formation.sum_iff.mp
    (e.chain (Shows.monotone d (Ratio.refl _)))).remove_left)

def prefixing (a : I) (v : Term I) := Attach.iterate v (joint (point a))

theorem forced (i a : I) (v : Term I) :
    ∀ k, Shows i (prefixing a v (next k)) (Formation.value k) → a = i := by
  apply Attach.every
  · exact cannot_start
  intro k ih h
  exact Or.elim (next_or_same (n := k) h) id ih

def Stops (a : I) (x : Term I) (n : Count) :=
  ∀ v, Regroup x (prefixing a v n) → Regroup x (point a)

theorem bounded (a : I) (h : Level t n) : Stops a t (next n) := by
  intro v e
  exact single _ fun i g => forced i a v n ((Shows.respects e).mp (Shows.contributes h g))

theorem stops (a : I) (x : Term I) : ∃ n, Stops a x n := by
  obtain ⟨k,t,e,h⟩ := expand x
  exact ⟨_,fun v g => e.trans (bounded a h _ (e.symm.trans g))⟩

end ReasonProblem.Rewriting
