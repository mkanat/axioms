import ReasonProblem.Quantifiers.Names

/-! The definition on systems quantifies over systems at every step.
The sequence characterization is a theorem in both directions. -/
namespace ReasonProblem.Quantifiers
open Possibility

variable {S : Type} {d : S → Replies}

def At (d : S → Replies) : ℕ → {X : Type} → (X → Replies) → (X → Prop) → Prop
  | 0, _, c, P => Generated c P
  | n+1, _, c, P => ∃ R, At d n (stack c d) R ∧ ∀ x, P x ↔ ∃ s, ¬R (x,s)

variable {X : Type} {n : ℕ} {c : X → Replies} {P : X → Prop}

theorem across (a : Valid d) (n : ℕ) (c : X → Replies) (P : X → Prop) :
    At d n c P ↔ ∃ Q, Level n Q ∧ ∀ x, P x ↔ Q (c x) := by
  induction n generalizing X with
  | zero => exact extension c P
  | succ n ih =>
    constructor
    · rintro ⟨R,k,e⟩
      obtain ⟨V,h,g⟩ := (ih _ R).mp k
      let W := fun z => V z ∨ ¬∃ s, d s = right z
      have w : Level n W := (h.combine (snd.map.pull a.1.deny)).1
      refine ⟨_,⟨W,w,fun _ => Iff.rfl⟩,fun x => ?_⟩
      simp only [W,e,g,take_right,stack]
      constructor
      · rintro ⟨s,u⟩
        exact ⟨d s,fun t => t.elim u (fun v => v ⟨s,rfl⟩)⟩
      rintro ⟨y,k⟩
      obtain ⟨s,rfl⟩ := not_not.mp fun t => k (Or.inr t)
      exact ⟨s,fun h => k (Or.inl h)⟩
    rintro ⟨Q,⟨V,h,g⟩,e⟩
    obtain ⟨r,b,surj⟩ := a.2
    obtain ⟨f,m,k⟩ := b.extend
    let R := fun z : X × S => V (stack c r z)
    have j : At d n (stack c d) R := by
      apply (ih _ R).mpr
      exact ⟨_,h.pull (fst.map.pair (m.comp snd.map)),fun z => by
        simp only [stack,R,take_left,take_right,k]⟩
    refine ⟨R,j,fun x => ?_⟩
    simp only [e,g,R,stack]
    constructor
    · rintro ⟨y,u⟩
      obtain ⟨s,rfl⟩ := surj y
      exact ⟨s,u⟩
    exact fun ⟨s,u⟩ => ⟨r s,u⟩

theorem At.weaken (h : At d n c P) (a : Valid d) : At d (n+1) c P := by
  obtain ⟨Q,v,t⟩ := (across a n c P).mp h
  exact (across a _ _ _).mpr ⟨Q,v.weaken,t⟩

theorem At.complement (h : At d n c P) (a : Valid d) :
    At d (n+1) c (fun x => ¬P x) := by
  obtain ⟨_,v,t⟩ := (across a n c P).mp h
  exact (across a _ _ _).mpr ⟨_,v.complement,fun x => not_congr (t x)⟩

end ReasonProblem.Quantifiers
