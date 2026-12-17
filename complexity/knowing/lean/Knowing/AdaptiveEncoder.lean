import Knowing.ReadCertificates

/-! # Randomized adaptive readers -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

inductive Reader where
  | answer (b : Bool)
  | probe (a : Word) (next : Bool → Reader)

namespace Reader

def run (m : Word → Bool) : Reader → Bool
  | .answer b => b
  | .probe a next => run m (next (m a))

def path (m : Word → Bool) : Reader → Finset Word
  | .answer _ => ∅
  | .probe a next => insert a (path m (next (m a)))

/-- At the first different reply both runs are looking in the same cell. -/
theorem first (x y : Word → Bool) (r : Reader) (ne : run x r ≠ run y r) :
    ∃ a ∈ path x r ∩ path y r, x a ≠ y a := by
  induction r with
  | answer b => exact (ne rfl).elim
  | probe a next ih =>
    rw [path,path]
    by_cases ha : x a = y a
    · rw [run,run,ha] at ne
      obtain ⟨c,h,ne⟩ := ih (y a) ne
      rw [ha]
      exact ⟨c,mem_inter.mpr ⟨mem_insert_of_mem (mem_inter.mp h).1,
        mem_insert_of_mem (mem_inter.mp h).2⟩,ne⟩
    exact ⟨a,mem_inter.mpr ⟨mem_insert_self ..,mem_insert_self ..⟩,ha⟩

end Reader

variable {n b r : ℕ} {J H : Type} {M : Bits n → Word → Bool} {v : Board n}
  {Y : Bits n → J → Bool} {ρ q K : ℝ}

def output (M : Bits n → Word → Bool) (t : J → Reader) (x : Bits n) (j : J) :=
  Reader.run (M x) (t j)

def observed (M : Bits n → Word → Bool) (t : J → Reader) (x : Bits n) (j : J) :=
  Reader.path (M x) (t j)

def target (H : Type) (Y : Bits n → J → Bool) (x : Bits n) (u : J × H) := Y x u.1

variable [Fintype J] [Fintype H]

theorem target_distance (dist : Distance Y ρ) : Distance (target H Y) ρ := by
  intro x y ne
  have eq : differences (target H Y) x y = differences Y x y ×ˢ univ := by
    ext a
    constructor
    · intro ha
      exact mem_product.mpr ⟨mem_filter.mpr ⟨mem_univ _,(mem_filter.mp ha).2⟩,mem_univ _⟩
    intro ha
    exact mem_filter.mpr ⟨mem_univ _,(mem_filter.mp (mem_product.mp ha).1).2⟩
  rw [eq,card_product,card_univ,Fintype.card_prod,Nat.cast_mul,Nat.cast_mul,← mul_assoc]
  exact mul_le_mul_of_nonneg_right (dist x y ne) (by positivity)

/-- Randomness is a uniform draw from H. Each reader may branch arbitrarily and
halt at a different depth. Only distinct locations on the actual run count. -/
theorem adaptive_lower [Nonempty J] [Nonempty H]
    (t : J × H → Reader)
    (localBit : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a)
    (hρ : 0 < ρ) (dist : Distance Y ρ)
    (smallErr : ρ*avg (loss (target H Y) (output M t)) ≤ 1/64)
    (hb : 0 < b) (hr : 0 < r) (size : 2^(8*(b*r)) ≤ n)
    (pq : 0 < q) (pk : 0 < K) (ins : wires v ≤ q*n)
    (outs : avg (reads (observed M t)) ≤ K)
    (prod : 2^20*q*(ρ*K) ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 512*(ρ*K) := by
  have c : Certificates v M (observed M t) (output M t) :=
    ⟨localBit,fun x y j => Reader.first (M x) (M y) (t j)⟩
  exact certificate_lower c hρ (target_distance dist) smallErr hb hr size pq pk ins outs prod

end Knowing.Encoder
