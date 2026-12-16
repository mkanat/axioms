import Median

/-! Joint bounds on the history leading to an affine test.
Keep old coefficients too when bounding their spread. Midpoints
double the common denominator for all the positions. -/

namespace GCDAffine
open GCDDyadic

inductive Slopes : ℕ → Set ℤ → Prop where
  | initial : Slopes 0 {0,1}
  | reflect {n : ℕ} {S : Set ℤ} {a b : ℤ} :
      Slopes n S → a ∈ S → b ∈ S → Slopes (n+1) (insert (2*a-b) S)
  | half {n : ℕ} {S : Set ℤ} {a b : ℤ} :
      Slopes n S → a ∈ S → b ∈ S →
      Slopes (n+1) (insert (a+b) ((fun x => 2*x) '' S))

theorem spread {n : ℕ} {S : Set ℤ} (steps : Slopes n S) :
    ∀ a ∈ S, ∀ b ∈ S, a-b ≤ (2:ℤ)^n := by
  induction steps with
  | initial =>
    intro a ha b hb
    simp at ha hb
    omega
  | @reflect n S a b _ ha hb ih =>
    intro x hx y hy
    have h : 0 ≤ (2:ℤ)^n := by positivity
    rw [pow_succ]
    rcases Set.mem_insert_iff.mp hx with rfl|hx <;>
      rcases Set.mem_insert_iff.mp hy with rfl|hy
    · omega
    · linarith [ih a ha b hb, ih a ha y hy]
    · linarith [ih x hx a ha, ih b hb a ha]
    · linarith [ih x hx y hy]
  | @half n S a b _ ha hb ih =>
    intro x hx y hy
    rw [pow_succ]
    rcases Set.mem_insert_iff.mp hx with rfl|⟨x,ux,rfl⟩ <;>
      rcases Set.mem_insert_iff.mp hy with rfl|⟨y,uy,rfl⟩
    · simp
    · linarith [ih a ha y uy,ih b hb y uy]
    · linarith [ih x ux a ha,ih x ux b hb]
    · linarith [ih x ux y uy]

/-- Clearing the common scale, either sign of a comparison has
slope at most three times the spread. -/
theorem read_slope {n : ℕ} {S : Set ℤ} (steps : Slopes n S)
    {a b c k e : ℤ} (ha : a ∈ S) (hb : b ∈ S) (hc : c ∈ S)
    (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1) :
    (k*(a-b)+e*(a-c)).natAbs ≤ 3*2^n := by
  have u := spread steps a ha b hb
  have v := spread steps b hb a ha
  have x := spread steps a ha c hc
  have y := spread steps c hc a ha
  have h : ((2^n:ℕ):ℤ) = 2^n := by push_cast; rfl
  rcases scale with rfl|rfl <;> rcases side with rfl|rfl <;> omega

theorem denominator {p q : ℕ} (cop : p.Coprime q)
    {A B : ℤ} (nonzero : A ≠ 0) (tie : A*p+B*q=0) : q ≤ A.natAbs := by
  have eq : A*p= -B*q := by linarith
  have products := congrArg Int.natAbs eq
  simp only [Int.natAbs_mul,Int.natAbs_neg,Int.natAbs_natCast] at products
  have dvd : q ∣ A.natAbs*p := by rw [products];exact dvd_mul_left _ _
  exact Nat.le_of_dvd (Int.natAbs_pos.mpr nonzero) (cop.symm.dvd_of_dvd_mul_right dvd)

theorem tie_cost {p q n : ℕ} {S : Set ℤ} (steps : Slopes n S)
    {a b c k e B : ℤ} (ha : a ∈ S) (hb : b ∈ S) (hc : c ∈ S)
    (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1) (cop : p.Coprime q)
    (isolated : k*(a-b)+e*(a-c) ≠ 0)
    (tie : (k*(a-b)+e*(a-c))*p+B*q=0) :
    q ≤ 3*2^n :=
  (denominator cop isolated tie).trans (read_slope steps ha hb hc scale side)

theorem priced {n r m c T q : ℕ} (cover : Cuts r n) (large : T ≤ q)
    (slope : q ≤ 3*2^m) (stock : 6 < q → 2 ≤ c)
    {R M : ℕ} (many : 2^R ≤ n) (deep : 3*2^M < T) (size : 6 < T)
    (x y z : ℕ) :
    x*(R+1) + y*(2*(M+1)) + z*2 ≤ x*r + y*(2*m) + z*c := by
  have hr : R < r := by
    by_contra! h
    have := Nat.pow_le_pow_right (show 0 < 2 by decide) h
    have := capacity cover
    omega
  have hm : M < m := by
    by_contra! h
    have := Nat.pow_le_pow_right (show 0 < 2 by decide) h
    omega
  specialize stock (by omega)
  gcongr <;> omega

theorem cutoff16384 {r m c q : ℕ} (cover : Cuts r (81599337-45899037))
    (large : 12289 ≤ q) (slope : q ≤ 3*2^m) (stock : 6 < q → 2 ≤ c) :
    54 ≤ r+2*m+c := by
  have h := priced cover large slope stock (R:=25) (M:=12)
    (by decide) (by decide) (by decide) 1 1 1
  omega
end GCDAffine
