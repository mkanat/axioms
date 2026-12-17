import ReasonProblem.Quantifiers.Interpreter

/-! A hierarchy at every finite level, and the obstruction to a
single bounded-level interpretation for the whole hierarchy. -/
namespace ReasonProblem.Quantifiers
open Possibility
variable {S : Type} {d : S → Replies}

def Increases (d : S → Replies) (n : ℕ) :=
  (∀ P, At d n d P → At d (n+1) d P) ∧
  ∃ P, At d (n+1) d P ∧ ¬At d n d P ∧ ¬At d (n+1) d (fun x => ¬P x)

theorem increases (a : Valid d) (n : ℕ) : Increases d n := by
  obtain ⟨r,b,surj⟩ := a.2
  exact ⟨fun _ h => h.weaken a,_,diagonal_at a b surj n,diagonal_lower a surj n,
    diagonal_denial a surj n⟩

theorem misses (a : Valid d) {n : ℕ} {R : S × S → Prop} (h : At d n (stack d d) R) :
    ∃ P, At d (n+1) d P ∧ ∀ t, ¬∀ x, P x ↔ R (t,x) := by
  obtain ⟨V,k,e⟩ := (across a _ _ _).mp h
  have g : At d n d (fun x => R (x,x)) :=
    (across a _ _ _).mpr ⟨_,k.pull (unchanged.pair unchanged).map,fun x => e (x,x)⟩
  refine ⟨_,g.complement a,fun t f => ?_⟩
  have u : ¬R (t,t) ↔ R (t,t) := f t
  have no := fun y => u.mpr y y
  exact no (u.mp no)

theorem no_fixed_level (a : Valid d) :
    ¬∃ (n : ℕ) (R : S × S → Prop), At d n (stack d d) R ∧
      ∀ m P, At d m d P → ∃ t, ∀ x, P x ↔ R (t,x) := by
  rintro ⟨_,_,h,e⟩
  obtain ⟨P,k,g⟩ := misses a h
  obtain ⟨t,u⟩ := e _ P k
  exact g t u

theorem trivial_domain [Subsingleton S] (d : S → Replies) (n : ℕ) (P : S → Prop) :
    At d n d P := by
  suffices ∀ (X : Type) [Subsingleton X] (c : X → Replies) (R : X → Prop),
      (X → S) → At d n c R from this S d P id
  induction n with
  | zero =>
    intro X _ _ R _
    exact .evidence _ fun x h => ⟨0,fun y _ => Subsingleton.elim x y ▸ h⟩
  | succ n ih =>
    intro X _ c R f
    refine ⟨_,ih (X × S) (stack c d) (fun z => ¬R z.1) Prod.snd,fun x => ?_⟩
    exact ⟨fun h => ⟨f x,not_not.mpr h⟩,fun ⟨_,h⟩ => not_not.mp h⟩

theorem no_increase [Subsingleton S] (d : S → Replies) (n : ℕ) : ¬Increases d n :=
  fun ⟨_,P,_,h,_⟩ => h (trivial_domain d n P)

end ReasonProblem.Quantifiers
