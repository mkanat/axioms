import Knowing.MatchBook
import Knowing.Cover

/-!
# Circuit consequences for the books

All statements here are finite. The numerical asymptotic lower bound
for ordinary monotone matching is separate and cited in the paper.
-/

namespace Knowing.Matching

variable {k n m s : ℕ}

/-- Free pins permit both signs. Each bit is a separate positive input. -/
def allowed (ρ : Pins n) (i : Fin n) (b : Bool) : Prop := ρ i = none ∨ ρ i = some b

def permissions (n : ℕ) : Set (Signal (Pins n)) :=
  {f | (∃ p : Prop, ∀ ρ, f ρ ↔ p) ∨ ∃ i b, ∀ ρ, f ρ ↔ allowed ρ i b}

theorem monotone_slice (hk : 0 < k) (w : Labels k n)
    (c : Computes (permissions n) s (fun ρ => possible (book w) ρ (some false))) :
    Computes (inputs (Fin k)) s perfect := by
  have e : ((fun ρ => possible (book w) ρ (some false)) ∘ edgePins w) = perfect :=
    funext fun g => propext (edge_slice hk w g)
  rw [← e]
  apply c.restrict (edgePins w)
  rintro f (⟨p, hp⟩|⟨x, b, h⟩)
  · exact .inl ⟨p, fun _ => hp _⟩
  obtain ⟨⟨i,j⟩|z, rfl⟩ := w.surjective x
  · cases b
    · refine .inl ⟨True, fun g => (h _).trans ?_⟩
      by_cases he : g i j <;> simp [allowed, edgePins, he]
    · refine .inr ⟨i, j, fun g => (h _).trans ?_⟩
      by_cases he : g i j <;> simp [allowed, edgePins, he]
  · exact .inl ⟨True, fun _ => (h _).trans (by simp [allowed, edgePins])⟩

/-- After specializing to the edge pins, record every signal, including
intermediate ones. A signal can only avoid falling on the exceptional
bits if the union of all exceptional bits admits the indicated cover. -/
theorem book_cover (hk : 0 < k) (w : Labels k n)
    {A : Set (Signal (Graph (Fin k)))}
    (space : (m+1)*(m+1) + (m+1)*m ≤ k)
    (hard : ¬ Computes (inputs (Fin (m+1))) s perfect)
    (run : Run (Fin k) s A)
    (output : (fun g => possible (book w) (edgePins w g) (some false)) ∈ A) :
    ∃ rows cols : Finset (Fin k), rows.card < (m+1)*(m+1) ∧ cols.card < (m+1)*(m+1) ∧
      ∀ i j, green A i j → i ∈ rows ∨ j ∈ cols := by
  have e : (fun g => possible (book w) (edgePins w g) (some false)) = perfect :=
    funext fun g => propext (edge_slice hk w g)
  rw [e] at output
  exact cover (by simpa using space) hard run output

end Knowing.Matching
