import Knowing.AdviceTables
import Knowing.AdviceSize

/-! # One fixed list of labels suffices for both answers on every input -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

open Patterns
variable {X : Type} {h k : ℕ}

/-- The two constructors give the two possible advice formats.
The verifier has no access to the hidden labeling or the panel words. -/
inductive Program (X : Type) : ℕ → Type where
  | vote {s} (A : Fin (rows (s+1)) → Label X) (use : Fin (rows (s+1)) → Bool) :
      Program X (s+1)
  | lower {s} (A : Label X) (tail : Program X s) : Program X (s+1)

def Program.Fits : {h : ℕ} → Program X h → Prop
  | _+1, .vote (s:=s) A _ => ∀ j, (A j).1.card = s ∧ (A j).2 ⊆ (A j).1
  | _+1, .lower (s:=s) A t => A.1.card ≤ budget (s+1) ∧ A.2 ⊆ A.1 ∧ t.Fits

variable [Fintype X]

def Program.run : {h : ℕ} → Program X h → Rules X → X → Prop → Prop
  | _+1, .vote (s:=s) A u, R => CertVotes R (s+1) (target s) A u
  | _+1, .lower (s:=s) A t, R => t.run (certify R (s+1) s (2*budget (s+1)) A)

def Program.check (p : Program X (12*k)) (R : Rules X) :=
  p.run (certify R k (12*k) 0 (∅,∅))

theorem advise (R : Rules X) (c : Finset X) (legal : Allowed R univ c)
    (size : Profile R h) (same : Uniform R h) :
    ∃ p : Program X h, p.Fits ∧ ∀ x b, p.run R x b ↔ (x ∈ c ↔ b) := by
  induction h generalizing R with
  | zero => exact False.elim (zero_impossible size legal)
  | succ s ih =>
    rcases descend_or_support R s (budget (s+1)) c with ⟨S,small,nextSize⟩|supply
    · obtain ⟨t,fit,ok⟩ := ih _ (sound_descend legal _ _ S) nextSize (uniform_descend _ _ _ _)
      refine ⟨.lower (label c S) t,?_,?_⟩
      · exact ⟨small,inter_subset_left,fit⟩
      simpa only [Program.run,certify_eq (size.covers same) same] using ok
    have covers := size.covers same
    have p := accuracy_pos (s+1)
    have learn := train p (target_pos s) (samples_pos (s+1)) le_rfl
      (room (s+1)) covers supply
    have : Nonempty (Test X (s+1)) := ⟨⟨∅,by simp⟩⟩
    obtain ⟨n,pos,pool,freq⟩ := minimax learn p
    have : Nonempty (Fin n) := ⟨⟨0,pos⟩⟩
    obtain ⟨d,u,g⟩ := panel_majority (m:=rows (s+1)) (K:=accuracy (s+1))
      (target_pos s) covers le_rfl le_rfl pool (by simpa using freq)
    refine ⟨.vote (fun j => label c (pool (d j)).sites) u,?_,fun _ _ =>
      (certVotes_iff covers same _ _ _ _ _).trans (exact_accept size.narrow g)⟩
    exact fun j => ⟨(pool (d j)).size,inter_subset_left⟩

/-- A finite set of forbidden k-words, covering every k-subset.
The same bounded advice works simultaneously on the entire domain. -/
theorem common_advice (R : Rules X) (c : Finset X) (pos : 0 < k)
    (ok : Covers R k) (same : Uniform R k) (legal : Allowed R univ c) :
    ∃ p : Program X (12*k), p.Fits ∧ ∀ x b, p.check R x b ↔ (x ∈ c ↔ b) := by
  have first := lift_profile (c:=c) pos ok
  obtain ⟨p,fit,g⟩ := advise _ c (sound_descend legal _ _ _) first (uniform_descend _ _ _ _)
  exact ⟨p,fit,by simpa [Program.check,certify_eq ok same,label] using g⟩

end Knowing.Advice
