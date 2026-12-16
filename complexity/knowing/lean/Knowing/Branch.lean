import Knowing.TwoLayers
import Knowing.Selectors

/-! # From the middle bit to a complete answer on a book

The branch procedure below is specified only on instances on which
a circuit with the requested saving exists. It can produce an arbitrary
bit on every other instance.
-/

noncomputable section
namespace Knowing.OneLess
open Inversions Finset

variable {n m b : ℕ} {F : Formula n}

def verifies (F : Formula n) (ρ : Pins n) (v : Fin n → Bool) :=
  extendsPins ρ v ∧ ∀ c ∈ F,
    v c.1.1 = c.1.2 ∨ v c.2.1.1 = c.2.1.2 ∨ v c.2.2.1 = c.2.2.2

def branches (F : Formula n) (ρ : Pins n) (i : Fin n) : Witness n :=
  fun j v => verifies F ρ v ∧ v i = j

abbrev Choose (n : ℕ) := Pins n → Fin n → Bool

/-- What can be obtained by reading the circuit transcript once.
Any timeouts and ill-formed outputs can be mapped to a fixed bit. -/
def Promised (b m : ℕ) (F : Formula n) (choose : Choose n) :=
  ∀ ρ i, Uses b (task m (branches F ρ i)) →
    ∃ p, Counter b (task m (branches F ρ i)) p ∧
      choose ρ i = decide (p (middle n m) ≤ 2*n)

variable {choose : Choose n}

theorem preserves (N : 4*n+m+1 = 2^(b+1)) (h : Promised b m F choose)
    (ρ : Pins n) (i : Fin n) (a : sat F ρ) : wins (branches F ρ i) (choose ρ i) := by
  have pos : 0 < n := Nat.zero_lt_of_lt i.isLt
  by_cases ok : Uses b (task m (branches F ρ i))
  · obtain ⟨p,c,e⟩ := h ρ i ok
    obtain ⟨v,hv⟩ := a
    have w : wins (branches F ρ i) (v i) := ⟨v,hv,rfl⟩
    rw [e,read pos N c w]
    exact w
  have both := not_not.mp (mt (feasible pos N).mpr ok)
  cases choose ρ i
  · exact both.1
  exact both.2

def put (ρ : Pins n) (i : Fin n) (j : Bool) : Pins n :=
  fun t => if t = i then some j else ρ t

def run (choose : Choose n) (ρ : Pins n) : List (Fin n) → (Fin n → Bool)
  | [] => fun t => (ρ t).getD false
  | i::L => run choose (put ρ i (choose ρ i)) L

theorem found (N : 4*n+m+1 = 2^(b+1)) (h : Promised b m F choose)
    (ρ : Pins n) (L : List (Fin n)) (all : ∀ i, ρ i = none → i ∈ L)
    (a : sat F ρ) : verifies F ρ (run choose ρ L) := by
  induction L generalizing ρ with
  | nil =>
    obtain ⟨v,e,hw⟩ := a
    have eq : run choose ρ [] = v := by
      funext i
      cases hρ : ρ i with
      | none => exact absurd (all i hρ) (List.not_mem_nil)
      | some j => simp [run,hρ,e i j hρ]
    rw [eq]
    exact ⟨e,hw⟩
  | cons i L ih =>
    obtain ⟨v,⟨e,hw⟩,eq⟩ := preserves N h ρ i a
    let next := put ρ i (choose ρ i)
    have full (t) (u : next t = none) : t ∈ L := by
      by_cases p : t = i
      · simp [next,put,p] at u
      simp [next,put,p] at u
      exact (List.mem_cons.mp (all t u)).resolve_left p
    have ex : extendsPins next v := by
      intro t j r
      by_cases p : t = i
      · subst t
        simp [next,put] at r
        exact eq.trans r
      exact e t j (by simpa [next,put,p] using r)
    obtain ⟨k,s⟩ := ih next full ⟨v,ex,hw⟩
    refine ⟨fun t j r => k t j ?_,s⟩
    by_cases p : t = i
    · subst t
      simpa [next,put] using eq.symm.trans (e i j r)
    simpa [next,put,p] using r

def result (choose : Choose n) (ρ : Pins n) := run choose ρ univ.toList

theorem book (N : 4*n+m+1 = 2^(b+1)) (h : Promised b m F choose) (ρ : Pins n) :
    possible F ρ (some false) ↔ verifies F ρ (result choose ρ) := by
  rw [negative_iff]
  exact ⟨found N h _ _ (by simp),fun a => ⟨_,a⟩⟩

theorem necessity (N : 4*n+m+1 = 2^(b+1)) (h : Promised b m F choose) (ρ : Pins n) :
    forced F ρ ↔ ¬ verifies F ρ (result choose ρ) := by
  rw [← book N h,negative_iff,forced_iff]

end Knowing.OneLess
