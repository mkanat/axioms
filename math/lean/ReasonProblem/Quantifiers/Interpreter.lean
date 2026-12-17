import ReasonProblem.Quantifiers.First

/-! The same parameter is used at every input. All bound variables
of the interpretation below range over the specified domain S. -/
namespace ReasonProblem.Quantifiers
open Possibility

variable {S X : Type} {d r : S → Replies} {c : X → Replies}
noncomputable section

def test (r : S → Replies) : ℕ → S → Replies → Prop
  | 0,t,x => ∃ s, ∀ i, Meets (r t) i (Higher.join x (r s))
  | n+1,t,x => ∃ s, ¬test r n t (Higher.join x (r s))

theorem meaning (surj : Function.Surjective r) (n : ℕ) (t : S) (x : Replies) :
    test r n t x ↔ U n (r t) x := by
  induction n generalizing x with
  | zero =>
    rw [test,U]
    exact ⟨fun ⟨s,g⟩ => ⟨r s,g⟩,by
      rintro ⟨y,g⟩
      obtain ⟨s,rfl⟩ := surj y
      exact ⟨s,g⟩⟩
  | succ n ih =>
    simp only [test,U,ih]
    exact ⟨fun ⟨s,g⟩ => ⟨r s,g⟩,by
      rintro ⟨y,g⟩
      obtain ⟨s,rfl⟩ := surj y
      exact ⟨s,g⟩⟩

theorem describes (a : Valid d) (surj : Function.Surjective r) (n : ℕ)
    (c : X → Replies) (P : X → Prop) :
    At d (n+1) c P ↔ ∃ t, ∀ x, P x ↔ test r n t (c x) := by
  rw [across a]
  constructor
  · rintro ⟨Q,k,e⟩
    obtain ⟨p,g⟩ := (universal n _).mp k
    obtain ⟨t,rfl⟩ := surj p
    exact ⟨t,fun x => (e x).trans ((g _).trans (meaning surj _ _ _).symm)⟩
  rintro ⟨t,k⟩
  exact ⟨_,section_of n (r t),fun x => (k x).trans (meaning surj _ _ _)⟩

theorem jointly (a : Valid d) (b : Reads d r) (surj : Function.Surjective r)
    (n : ℕ) (c : X → Replies) :
    At d (n+1) (stack d c) (fun z => test r n z.1 (c z.2)) := by
  obtain ⟨f,m,e⟩ := b.extend
  refine (across a _ _ _).mpr ⟨_,(joint n).pull ((m.comp fst.map).pair snd.map),fun z => ?_⟩
  simp only [stack,take_left,take_right,e,meaning surj]

def diagonal (d r : S → Replies) (n : ℕ) (s : S) := test r n s (d s)

theorem diagonal_at (a : Valid d) (b : Reads d r) (surj : Function.Surjective r) (n : ℕ) :
    At d (n+1) d (diagonal d r n) := by
  obtain ⟨V,k,e⟩ := (across a _ _ _).mp (jointly a b surj n d)
  exact (across a _ _ _).mpr ⟨_,k.pull (unchanged.pair unchanged).map,fun s => e (s,s)⟩

theorem diagonal_denial (a : Valid d) (surj : Function.Surjective r) (n : ℕ) :
    ¬At d (n+1) d (fun s => ¬diagonal d r n s) := by
  intro h
  obtain ⟨t,g⟩ := (describes a surj n d _).mp h
  have e : ¬diagonal d r n t ↔ diagonal d r n t := g t
  have k := fun y => e.mpr y y
  exact k (e.mp k)

theorem diagonal_lower (a : Valid d) (surj : Function.Surjective r) (n : ℕ) :
    ¬At d n d (diagonal d r n) := fun k => diagonal_denial a surj n (k.complement a)

end
end ReasonProblem.Quantifiers
