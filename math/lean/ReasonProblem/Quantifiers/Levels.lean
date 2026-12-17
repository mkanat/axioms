import ReasonProblem.Quantifiers.Recoding

/-! Count unrestricted system quantifiers with alternating signs.
The initial class already permits arbitrary countable constructions. -/
namespace ReasonProblem.Quantifiers
open Possibility

def Level : ℕ → (Replies → Prop) → Prop
  | 0, P => Built P
  | n+1, P => ∃ R, Level n R ∧ ∀ x, P x ↔ ∃ y, ¬R (Higher.join x y)

variable {n : ℕ} {P R : Replies → Prop} {f : Replies → Replies}

theorem Level.change (a : Level n P) (e : ∀ x, P x ↔ R x) : Level n R :=
  (show P = R from funext fun x => propext (e x)) ▸ a

theorem Level.pull (h : Level n P) (e : Map f) : Level n (fun x => P (f x)) := by
  induction n generalizing P f with
  | zero => exact e.pull h
  | succ n ih =>
    obtain ⟨R,r,a⟩ := h
    exact ⟨_,ih r ((e.comp fst.map).pair snd.map),fun x => by
      simp only [take_left,take_right,a]⟩

theorem Level.complement (h : Level n P) : Level (n+1) (fun x => ¬P x) := by
  refine ⟨_,h.pull fst.map,fun x => ?_⟩
  simp only [take_left]
  exact ⟨fun t => ⟨x,t⟩,fun ⟨_,t⟩ => t⟩

theorem Level.weaken (h : Level n P) : Level (n+1) P := by
  induction n generalizing P with
  | zero =>
    have e : Built P := h
    exact (Level.complement (n := 0) (P := fun x => ¬P x) e.deny).change
      fun _ => not_not
  | succ n ih =>
    obtain ⟨R,a,b⟩ := h
    exact ⟨R,ih a,b⟩

theorem Level.lift {m : ℕ} (h : Level n P) (k : n ≤ m) : Level m P := by
  induction m, k using Nat.le_induction with
  | base => exact h
  | succ _ _ ih => exact ih.weaken

theorem Level.combine (a : Level n P) (b : Built R) :
    Level n (fun x => P x ∨ R x) ∧ Level n (fun x => P x ∧ R x) := by
  induction n generalizing P R with
  | zero =>
    have g : Built P := a
    exact ⟨g.either b,g.both b⟩
  | succ n ih =>
    obtain ⟨S,g,k⟩ := a
    obtain ⟨u,v⟩ := ih g (fst.map.pull b.deny)
    constructor
    · refine ⟨_,v,fun x => ?_⟩
      simp only [take_left,k]
      constructor
      · rintro (⟨y,t⟩|t)
        · exact ⟨y,fun r => t r.1⟩
        exact ⟨x,fun r => r.2 t⟩
      rintro ⟨y,h⟩
      by_cases r : R x
      · exact Or.inr r
      exact Or.inl ⟨y,fun e => h ⟨e,r⟩⟩
    refine ⟨_,u,fun x => ?_⟩
    simp only [take_left,k]
    exact ⟨fun ⟨⟨y,h⟩,r⟩ => ⟨y,fun t => t.elim h (fun e => e r)⟩,
      fun ⟨y,h⟩ => ⟨⟨y,fun t => h (.inl t)⟩,not_not.mp (fun t => h (.inr t))⟩⟩

end ReasonProblem.Quantifiers
