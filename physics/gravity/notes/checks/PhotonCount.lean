import Mathlib.Data.Nat.GCD.Basic
import Mathlib.Tactic.Ring

/-! A conserved whole count depending only on photon energy in the
center-of-momentum frame. The allowed lists of photon energies, the
common cost K, and additivity are assumptions. -/

set_option autoImplicit false
namespace PhotonCount

theorem constantCost (K c : ℕ) (two : 2*c = K) (three : 3*c = K) :
    K = 0 ∧ c = 0 := by omega

/-- The grid goes from a quarter to a third of the incoming energy.
At step j the same third energy closes both triples. -/
def Allowed (n K : ℕ) : Prop :=
  ∃ (f z : ℕ → ℕ), 4*f 0 = K ∧ 3*f n = K ∧
    ∀ j, j < n → f j + f n + z j = K ∧ f (j+1) + f (n-1) + z j = K

/-- c is the count at the energy one step below a third. Subtract
the two triples at each j without using truncated subtraction. -/
theorem grid (n K : ℕ) (h : Allowed n K) : 12*n ∣ K := by
  obtain ⟨f,z,quarter,third,triples⟩ := h
  let c := f (n-1)
  have step (i : ℕ) (hi : i ≤ n) : f i + i*c = f 0 + i*f n := by
    induction i with
    | zero => simp
    | succ j ih =>
      have h := triples j hi
      have e := ih (by omega)
      change f j + f n + z j = K ∧ f (j+1) + c + z j = K at h
      rw [Nat.succ_mul, Nat.succ_mul]
      omega
  have fin := step n le_rfl
  have ge : n*c ≤ n*f n := by omega
  refine ⟨f n - c, ?_⟩
  rw [mul_assoc, Nat.mul_sub]
  omega

def common : ℕ → ℕ
  | 0 => 1
  | m+1 => Nat.lcm (common m) (m+1)

theorem allGrids (m K : ℕ) (h : ∀ n, 1 ≤ n → n ≤ m → Allowed n K)
    (hm : 1 ≤ m) : 12*common m ∣ K := by
  have one : 12 ∣ K := by simpa using grid 1 K (h 1 (by decide) hm)
  obtain ⟨b,rfl⟩ := one
  have hdiv (n : ℕ) (hn : 1 ≤ n) (nm : n ≤ m) : n ∣ b := by
    obtain ⟨d,hd⟩ := grid n (12*b) (h n hn nm)
    rw [mul_assoc] at hd
    exact ⟨d, by omega⟩
  suffices common m ∣ b from Nat.mul_dvd_mul_left 12 this
  clear h hm
  induction m with
  | zero => exact one_dvd _
  | succ m ih =>
    exact Nat.lcm_dvd (ih (fun n a e => hdiv n a (by omega)))
      (hdiv _ (by omega) le_rfl)

set_option maxRecDepth 4000 in
set_option maxHeartbeats 400000 in
theorem minimum : 15473*10^75 < 12*common 179 ∧ 12*common 179 < 15474*10^75 := by
  decide +kernel

theorem budget (K : ℕ) (small : K ≤ 6*10^78)
    (h : ∀ n, 1 ≤ n → n ≤ 179 → Allowed n K) : K = 0 := by
  have d := allGrids _ _ h (by decide)
  by_contra! pos
  have low := Nat.le_of_dvd (Nat.pos_of_ne_zero pos) d
  have := minimum
  omega

/-- The lower bound is sharp on each individual grid. An energy
fraction i/(12*n) carries exactly i*s counts. -/
theorem attainable (n s : ℕ) (hn : 0 < n) : Allowed n (12*n*s) := by
  refine ⟨fun j => (3*n+j)*s, fun j => (5*n-j)*s, ?_, ?_, ?_⟩
  · simp only [Nat.add_zero]
    ring
  · ring
  · intro j hj
    simp only [← Nat.add_mul]
    constructor <;> congr 1 <;> omega

end PhotonCount
