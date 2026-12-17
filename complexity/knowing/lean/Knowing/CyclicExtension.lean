import Knowing.PrefixExtension

/-! # Propagation along a matching, including cycles -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {X L I : Type}

/-- Either an inactive parent has an inactive child, or the child receives
a fixed label. The second option can start play at the root. -/
def Accepts (idle : L) (op : L → L) :=
  op idle = idle ∨ ∀ a, op a = op idle

private def wave (src dst : I → X) (op : I → L → L) (old : X → L)
    (idle : L) : ℕ → X → L
  | 0, _ => idle
  | n+1, x => if h : ∃ i, dst i = x then op h.choose (wave src dst op old idle n (src h.choose))
              else old x

/-- Once a non-idle label arrives it never changes. -/
private theorem stable (src dst : I → X) (op : I → L → L) (old : X → L) (idle : L)
    (fixed : ∀ i, Accepts idle (op i)) (n : ℕ) (x : X)
    (h : wave src dst op old idle n x ≠ idle) :
    ∀ m ≥ n, wave src dst op old idle m x = wave src dst op old idle n x := by
  induction n generalizing x with
  | zero => exact (h rfl).elim
  | succ n ih =>
    rintro (_ | m) le
    · omega
    simp only [wave] at h ⊢
    by_cases edge : ∃ i, dst i = x
    · rw [dite_eq_left edge,dite_eq_left edge]
      rw [dite_eq_left edge] at h
      rcases fixed edge.choose with z|all
      · apply congrArg
        apply ih _ _ _ (Nat.succ_le_succ_iff.mp le)
        intro e
        exact h ((congrArg _ e).trans z)
      · exact (all _).trans (all _).symm
    · rw [dite_eq_right edge,dite_eq_right edge]

/-- No finiteness or rank on the graph is needed. Each vertex stabilizes
individually. A component never reached by a signal stays idle. -/
theorem fill_cycles (src dst : I → X) (op : I → L → L) (old : X → L) (idle : L)
    (fixed : ∀ i, Accepts idle (op i)) (inj : Function.Injective dst) :
    ∃ a : X → L, (∀ x, (∀ i, dst i ≠ x) → a x = old x) ∧
      ∀ i, a (dst i) = op i (a (src i)) := by
  let v := wave src dst op old idle
  have stops (x : X) : ∃ n, ∀ m ≥ n, v m x = v n x := by
    by_cases signal : ∃ n, v n x ≠ idle
    · obtain ⟨n,hn⟩ := signal
      exact ⟨n,stable src dst op old idle fixed n x hn⟩
    push Not at signal
    exact ⟨0,fun m _ => signal m⟩
  choose t st using stops
  refine ⟨fun x => v (t x) x,?_,?_⟩
  · intro x miss
    change v (t x) x = old x
    rw [← st x (t x+1) (by omega)]
    unfold v
    rw [wave,dite_eq_right (not_exists.mpr miss)]
  · intro i
    let n := max (t (src i)) (t (dst i))
    have hit : ∃ j, dst j = dst i := ⟨i,rfl⟩
    change v (t (dst i)) (dst i) = op i (v (t (src i)) (src i))
    rw [← st (dst i) (n+1) ((le_max_right _ _).trans (Nat.le_succ n)),
        ← st (src i) n (le_max_left _ _)]
    unfold v
    rw [wave,dite_eq_left hit,inj hit.choose_spec]

theorem extend_cycles [DecidableEq X] {g : X → Finset X} {go : X → Bool → L → L}
    {C U : Finset X} {s : X → Row X L} (idle : L)
    (fixed : ∀ x b, Accepts idle (go x b))
    (h : Legal g go C s) (fresh : Fresh g C U) :
    ∃ t, Legal g go U t ∧ ∀ x ∈ C, t x = s x := by
  apply h.extend_with fresh
  intro f inj _
  exact fill_cycles (fun i : ↥(U \ C) × Bool => i.1.val) f
    (fun i => go i.1.val i.2) (fun x => (s x).label) idle (fun i => fixed _ _) inj

end Knowing.WidthGame
