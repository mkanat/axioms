import ReasonProblem.FiniteRecord.Box

/-! A finite grid certifies exactly the strict covers of a box.
Compactness is used only to prove existence of a finite certificate. -/
namespace ReasonProblem.FiniteRecord
noncomputable section
variable {I : Type} {K n : ℕ}

def size (K n : ℕ) := 2*K*(n+1)+1
def mesh (K n : ℕ) (u : I × I → ℕ) : Frame I :=
  fun i => (u i:ℝ) / (n+1:ℝ) - K

theorem in_box {u : I × I → ℕ} (h : ∀ i, u i < size K n) : mesh K n u ∈ box I K := by
  constructor <;> intro i
  · change -(K:ℝ) ≤ (u i:ℝ) / (n+1:ℝ) - K
    linarith [show 0 ≤ (u i:ℝ) / (n+1:ℝ) by positivity]
  have c : u i ≤ 2*K*(n+1) := Nat.le_of_lt_succ (h i)
  have d : (u i:ℝ) ≤ 2*K*(n+1:ℝ) := by exact_mod_cast c
  have t := (div_le_iff₀ (by positivity : (0:ℝ) < n+1)).mpr d
  change (u i:ℝ) / (n+1:ℝ) - K ≤ (K:ℝ)
  linarith

theorem covers (n : ℕ) {x : Frame I} (h : x ∈ box I K) :
    ∃ u, (∀ i, u i < size K n) ∧ ∀ i, |mesh K n u i - x i| ≤ 1 / (n+1:ℝ) := by
  have pos : (0:ℝ) < n+1 := by positivity
  let u := fun i => ⌊(x i + K)*(n+1:ℝ)⌋₊
  have lo (i) : 0 ≤ x i + (K:ℝ) := neg_le_iff_add_nonneg.mp (h.1 i)
  refine ⟨u,fun i => Nat.lt_succ_of_le (Nat.floor_le_of_le ?_),fun i => ?_⟩
  · have b : x i ≤ (K:ℝ) := h.2 i
    push_cast
    exact mul_le_mul_of_nonneg_right (by linarith) pos.le
  have a : (u i:ℝ) ≤ (x i + K)*(n+1:ℝ) := Nat.floor_le (mul_nonneg (lo _) pos.le)
  have b : (x i+K)*(n+1:ℝ) < (u i:ℝ) + 1 := Nat.lt_floor_add_one _
  have v : (u i:ℝ) / (n+1:ℝ) ≤ x i + K := (div_le_iff₀ pos).mpr a
  have w := (lt_div_iff₀ pos).mpr b
  rw [add_div] at w
  rw [mesh,abs_le]
  constructor <;> linarith [show 0 < 1/(n+1:ℝ) by positivity]

variable [Fintype I]

def enough (fs : List (Form I)) (K n : ℕ) (x : Frame I) :=
  ∃ f ∈ fs, f.bound K < f.val (mat x) * (n+1:ℝ)

def cert (fs : List (Form I)) (K n : ℕ) :=
  ∀ u, (∀ i, u i < size K n) → enough fs K n (mesh K n u)

theorem sound {fs : List (Form I)} (h : cert fs K n) :
    ∀ x ∈ box I K, ∃ f ∈ fs, 0 < f.val (mat x) := by
  intro x hx
  obtain ⟨u,g,d⟩ := covers n hx
  obtain ⟨f,a,r⟩ := h u g
  have p : (0:ℝ) < n+1 := by positivity
  have e := (le_abs_self _).trans (f.error (in_box g) hx d)
  have l := (div_lt_iff₀ p).mpr r
  rw [one_div,← div_eq_mul_inv] at e
  exact ⟨f,a,by linarith⟩

theorem complete {fs : List (Form I)}
    (h : ∀ x ∈ box I K, ∃ f ∈ fs, 0 < f.val (mat x)) : ∃ n, cert fs K n := by
  let U (n : ℕ) := {x | enough fs K n x}
  have mono : Monotone U := by
    intro i j le x m
    obtain ⟨f,a,t⟩ := m
    have pos := pos_of_mul_pos_left ((f.nonneg K).trans_lt t) (by positivity)
    exact ⟨f,a,t.trans_le (mul_le_mul_of_nonneg_left (by gcongr) pos.le)⟩
  have op (n : ℕ) : IsOpen (U n) := by
    change IsOpen {x | ∃ f ∈ fs, f.bound K < f.val (mat x) * (n+1:ℝ)}
    simp only [Set.ofPred_exists]
    apply isOpen_iUnion
    intro f
    by_cases e : f ∈ fs
    · simp only [e,true_and]
      exact isOpen_lt continuous_const (f.continuous.mul continuous_const)
    simp [e]
  have incl : box I K ⊆ ⋃ n, U n := by
    intro x hx
    obtain ⟨f,a,pos⟩ := h x hx
    obtain ⟨n,lt⟩ := exists_nat_gt (f.bound K / f.val (mat x))
    rw [div_lt_iff₀ pos] at lt
    exact Set.mem_iUnion.mpr ⟨n,f,a,by linarith⟩
  obtain ⟨n,t⟩ := isCompact_Icc.elim_directed_cover U op incl mono.directed_le
  exact ⟨n,fun _ g => t (in_box g)⟩

theorem grid_iff (fs : List (Form I)) (K : ℕ) :
    (∀ x ∈ box I K, ∃ f ∈ fs, 0 < f.val (mat x)) ↔ ∃ n, cert fs K n :=
  ⟨complete,fun ⟨_,h⟩ => sound h⟩

end
end ReasonProblem.FiniteRecord
