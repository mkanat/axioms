import Knowing.Single
import Knowing.Ballot
import Knowing.Stars

/-!
# A finite NOT-gate lower bound from the monotone matching problem with a gap

The external hypothesis refers only to the ordinary worst-case gate budget
for distinguishing graphs with a perfect matching from graphs that have
no matching of size q. No average-case lower bound is assumed.
-/

noncomputable section
namespace Knowing.Inversions
open Finset Matching Votes Layers
open scoped Classical

variable {V W : Type} [Fintype V] [DecidableEq V]

def Hard (V : Type) [Fintype V] (q M : ℕ) :=
  ¬∃ f, (∃ t ≤ M, Computes (inputs V) t f) ∧
    (∀ g, perfect g → f g) ∧ ∀ g, f g → hasSize q g

def digits (m : ℕ) := 4*(m*m)+1

theorem enough :
    Fintype.card (Moves V × Moves V) < 2^digits (Fintype.card V) := by
  let m := Fintype.card V
  have h : m.factorial ≤ 2^(m*m) := calc
    m.factorial ≤ m^m := Nat.factorial_le_pow m
    _ ≤ (2^m)^m := Nat.pow_le_pow_left (Nat.lt_two_pow_self : m < 2^m).le _
    _ = _ := by rw [pow_mul]
  simp only [Moves,Fintype.card_prod,Fintype.card_perm]
  have h₂ := Nat.mul_le_mul h h
  apply lt_of_le_of_lt (Nat.mul_le_mul h₂ h₂)
  rw [← pow_add,← pow_add]
  exact Nat.pow_lt_pow_right (by decide) (by unfold digits; change m*m + (m*m) + _ < 4*(m*m)+1; omega)

omit [Fintype V] [DecidableEq V] in
theorem moved (g : Graph V) (a b : Moves V) :
    permute b (permute a g) = permute (a*b) g := rfl

theorem uniform (f : Voter V) (g : Graph V) (a : Moves V) :
    score (fun b => f ∘ permute b) (permute a g) = count f (fun b => permute b g) := by
  exact Fintype.sum_equiv (Equiv.mulLeft a)
    (fun b => bit ((f ∘ permute b) (permute a g)))
    (fun b => bit (f (permute b g))) (fun _ => rfl)

variable {q K s b k : ℕ}

theorem average_gap (Q : Finset V) (positive : 0 < K)
    (hard : Hard V Q.card (budget s (steps K (digits (Fintype.card V))))) :
    Gap s K bright (dark Q) := by
  intro t small f run
  by_contra! advantage
  let tests := fun i => f ∘ permute i
  have size (i : Moves V) : ∃ u ≤ s, Computes (inputs V) u (tests i) :=
    ⟨t,small,run.restrict (permute i) (permute_inputs i)⟩
  have edge (i j : Moves V) :
      K * score tests (dark Q j) + Fintype.card (Moves V) < K * score tests (bright i) := by
    unfold tests bright dark
    rw [uniform,uniform]
    exact advantage
  obtain ⟨F,cheap,yes,no⟩ := separate bright (dark Q) enough positive tests size edge
  obtain ⟨u,limit,A,g,mem⟩ := cheap
  have increase (x y : Graph V) (h : ∀ i j, x i j → y i j) : F x → F y :=
    mono g x y h F mem
  apply hard
  refine ⟨F,⟨u,limit,A,g,mem⟩,?_,?_⟩
  · rintro graph ⟨σ,hσ⟩
    apply increase _ _ _ (yes (σ,Equiv.refl _))
    rintro i j (e : σ i = j)
    exact e ▸ hσ i
  intro graph hit
  by_contra small
  obtain ⟨a,inside⟩ := dark_covers Q graph small
  exact no a (increase _ _ inside hit)

def trials (k d : ℕ) := length k d * length k d + 1
def testBudget (s b k d m : ℕ) := budget ((b+1)*(s+1)) (steps (trials k d) (digits m))

/-- A single bipartite graph with sides of size at least m·space(k,d)
supports d·2^k changes that each cost a step of the transcript. -/
theorem lower [Fintype W] {d : ℕ} (p : 0 < k) (limit : d ≤ 2^k)
    (thin : 8*k*(2*q) < Fintype.card V)
    (hard : Hard V q (testBudget s b k d (Fintype.card V)))
    (size : space k d * Fintype.card V ≤ Fintype.card W)
    (run : All W s b) : d * 2^k < 2^b := by
  have room : q ≤ (univ : Finset V).card := by
    have e := Nat.le_mul_of_pos_left (2*q) (show 0 < 8*k by omega)
    rw [card_univ]
    omega
  obtain ⟨Q,_,rfl⟩ := exists_subset_card_eq room
  exact single p limit bright_yes (dark_thin Q) thin
    (average_gap Q (K:=trials k d) (by unfold trials; omega) hard) size run

end Knowing.Inversions
