import ReasonProblem.FiniteRecord.Ties
import ReasonProblem.FiniteRecord.Determination

/-! Searching for either strict sign after testing for a tie. -/
namespace ReasonProblem.FiniteRecord
open Classical
variable {I : Type} [Fintype I] {fs : List (Form I)} {G : Sq I} {x : Frame I} {K : ℕ}

theorem Fixes.sign (a : Fixes fs G) (hx : x ∈ box I K) (e : mat x = G) (f : Form I) :
    0 < f.val G ↔ ∃ n, cert (f :: fs.map Form.neg) K n := by
  rw [← grid_iff]
  simp
  constructor
  · intro h y _
    by_cases m : ∀ g ∈ fs, 0 ≤ g.val (mat y)
    · exact Or.inl ((a.2 _ ⟨positive _,m⟩).symm ▸ h)
    push Not at m
    exact Or.inr m
  intro h
  rcases h x hx with c | ⟨g,u,v⟩
  · rwa [e] at c
  rw [e] at v
  exact False.elim ((a.1.2 g u).not_gt v)

/-- Sign tests for all computably supplied rational affine forms.
A single matrix is fixed throughout. -/
def Effective (G : Sq I) :=
  ∀ {X : Type} [Primcodable X] (f : X → Form I), Presented f →
    ComputablePred fun y => 0 < (f y).val G

theorem Fixes.effective (a : Fixes fs G) : Effective G := by
  obtain ⟨x,e⟩ := drawn a.1.1
  obtain ⟨K,hx⟩ := large x
  have s := a.sign hx e
  intro X _ f c
  let l := fs.map Form.neg
  let stop (y : X) (n : ℕ) := (f y).val G = 0 ∨
    cert (f y :: l) K n ∨ cert ((f y).neg :: l) K n
  have total (y : X) : ∃ n, stop y n := by
    rcases lt_trichotomy 0 ((f y).val G) with h|h|h
    · obtain ⟨n,d⟩ := (s _).mp h
      exact ⟨n,.inr (.inl d)⟩
    · exact ⟨0,.inl h.symm⟩
    obtain ⟨n,d⟩ := (s (f y).neg).mp (by simpa)
    exact ⟨n,.inr (.inr d)⟩
  have test : ComputablePred fun p : X × ℕ => stop p.1 p.2 :=
    either (pull (c.ties G) Computable.fst)
      (either (c.check l K) (c.neg.check l K))
  have search := Computable.find (P := stop) test total
  apply (pull (c.check l K) (Computable.id.pair search)).of_eq
  intro y
  constructor
  · exact fun d => (s _).mpr ⟨_,d⟩
  intro h
  rcases Nat.find_spec (total y) with eq|d|d
  · exact False.elim (h.ne' eq)
  · exact d
  have v := (s (f y).neg).mpr ⟨_,d⟩
  rw [Form.val_neg] at v
  exact False.elim (by linarith)

theorem exists_effective (a : Allowed fs G) : ∃ H, Allowed fs H ∧ Effective H := by
  obtain ⟨_,H,e,b⟩ := isolate a
  exact ⟨H,e,b.effective⟩

end ReasonProblem.FiniteRecord
