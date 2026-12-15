import PartitionRatios

/-! The fixed-width reader's literal table of binary verdicts. Only
comparisons of the measured path choose a row. -/
noncomputable section
namespace ReasonPartition.Listing
open Ratios
variable {n : ℕ}

/-- Minimum field width for a positive request, with no separators. -/
def width (a : ℕ) := a.log2+1

theorem fits_iff {a w : ℕ} (pos : 0 < a) : a < 2^w ↔ width a ≤ w :=
  (Nat.log2_lt pos.ne').symm

theorem minimal (a : Fin n → ℕ) (pos : ∀ i, 0 < a i) :
    (∀ i, a i < 2^width (a i)) ∧
    ∀ w : Fin n → ℕ, (∀ i, a i < 2^w i) → (∑ i, width (a i)) ≤ ∑ i, w i := by
  refine ⟨fun i => (fits_iff (pos i)).mpr le_rfl,fun w fit => ?_⟩
  exact Finset.sum_le_sum fun i _ => (fits_iff (pos i)).mp (fit i)

theorem equal_fields (n w : ℕ) : (∑ _ : Fin n, w) = n*w := by simp

/-- Each entry of the index is the answer history of one bisection search. -/
abbrev History (w : Fin n → ℕ) (j : Fin n) :=
  (i : Fin n) → Fin (2^(w i+2*w j))

theorem cells (z : ℝ) (k : ℕ) : cell z k < 2^k := by
  induction k with
  | zero => simp [cell]
  | succ k ih =>
    rw [cell,pow_succ]
    split <;> omega

def path (w : Fin n → ℕ) (j : Fin n) (x : Fin n → ℝ) : History w j :=
  fun i => ⟨code (w i) (w j) (x i/x j),cells _ _⟩

theorem entries (w : Fin n → ℕ) (j : Fin n) :
    Fintype.card (History w j) = 2^((∑ i, w i)+2*n*w j) := by
  unfold History
  rw [Fintype.card_pi]
  simp only [Fintype.card_fin,Finset.prod_pow_eq_pow_sum,Finset.sum_add_distrib,
    Finset.sum_const,Finset.card_univ,smul_eq_mul]
  ring_nf

theorem limits (w : Fin n → ℕ) (j : Fin n) (narrow : ∀ i, w j ≤ w i) :
    2^(∑ i, w i) ≤ Fintype.card (History w j) ∧
    Fintype.card (History w j) ≤ 2^(3*∑ i, w i) := by
  have h : n*w j ≤ ∑ i, w i := by
    rw [← equal_fields]
    exact Finset.sum_le_sum fun i _ => narrow i
  rw [entries,mul_assoc]
  constructor <;> apply Nat.pow_le_pow_right (by decide) <;> omega

variable {w : Fin n → ℕ} {j : Fin n}

/-- Entries for missing labels cannot be used on a successful path. -/
def atRow (h : History w j) (i : Fin n) : ℝ :=
  ((label (w i) (w j) (h i).val).map ratio).getD 0

/-- There is one bit per row, even when the path is impossible. -/
def verdict (h : History w j) : Bool := by
  classical
  exact decide (Balanced (atRow h))

def table (w : Fin n → ℕ) (j : Fin n) : Fin (Fintype.card (History w j)) → Bool :=
  fun i => verdict ((Fintype.equivFin (History w j)).symm i)

theorem stored (h : History w j) :
    table w j (Fintype.equivFin (History w j) h) = true ↔ Balanced (atRow h) := by
  simp [table,verdict]

theorem recovered {x r : Fin n → ℝ} (fast : Fast w j x r) :
    atRow (path w j x) = r := by
  funext i
  have ok := fast i
  simp only [readRatio,Option.bind_eq_some_iff] at ok
  obtain ⟨p,hp,h⟩ := ok
  split at h
  · simp [atRow,path,hp,Option.some.inj h]
  · contradiction

theorem accepted {x r : Fin n → ℝ} (hy : 0 < x j) (fast : Fast w j x r) :
    table w j (Fintype.equivFin (History w j) (path w j x)) = true ↔ Balanced x := by
  rw [stored,recovered fast,fast_correct hy fast]

/-- No success, cost, or reference field is assumed. Pick a narrowest
field, realize every ratio comparison and recover the actual decision bit. -/
theorem literal (w : Fin n → ℕ) (hn : 2 ≤ n) :
    ∃ j : Fin n, (∀ i, w j ≤ w i) ∧
      (2^(∑ i, w i) ≤ Fintype.card (History w j) ∧
        Fintype.card (History w j) ≤ 2^(3*∑ i, w i)) ∧
      ∀ a : Fin n → ℕ, (∀ i, 0 < a i) → (∀ i, a i < 2^w i) →
      ∀ u : ℝ, 0 < u →
      let x := fun i => (a i:ℝ)*u
      (∃ r, Fast w j x r ∧ ∀ i, Measured (w i) (w j) (x i) (x j) (r i)) ∧
      (table w j (Fintype.equivFin (History w j) (path w j x)) = true ↔ Balanced x) := by
  obtain ⟨j,_,least⟩ := Finset.exists_min_image Finset.univ w ⟨⟨0,by omega⟩,by simp⟩
  have narrow := fun i => least i (Finset.mem_univ _)
  refine ⟨j,narrow,limits w j narrow,?_⟩
  intro a pos fit u hu x
  obtain ⟨r,h,_,measured⟩ := solve_layout w a j narrow pos fit hu
  exact ⟨⟨r,h,measured⟩,accepted (mul_pos (by exact_mod_cast pos j) hu) h⟩

/-- Widths (1,v) and input (1,a), for every positive a fitting v. -/
def two (v : ℕ) : Fin 2 → ℕ := fun i => if i = 0 then 1 else v
def pair (v : ℕ) (a : Fin (2^v-1)) : Fin 2 → ℕ := two (a.val+1)
def pieces (v : ℕ) (a : Fin (2^v-1)) : Fin 2 → ℝ := fun i => pair v a i

theorem pair_fits (v : ℕ) (a : Fin (2^v-1)) :
    (∀ i, 0 < pair v a i) ∧ ∀ i, pair v a i < 2^(two v i) := by
  have := a.isLt
  constructor <;> intro i <;> unfold pair two <;> split <;> omega

theorem pair_path (v : ℕ) (a : Fin (2^v-1)) :
    Fast (two v) 0 (pieces v a) (pieces v a) := by
  obtain ⟨pos,fit⟩ := pair_fits v a
  obtain ⟨r,fast,_⟩ := all_inputs _ _ 0 pos fit (show (0:ℝ) < 1 by norm_num)
  simp only [mul_one] at fast
  have first : pieces v a 0 = 1 := by simp [pieces,pair,two]
  have eq : r = pieces v a := by
    funext i
    have h : r i = pieces v a i / pieces v a 0 :=
      sound (show 0 < pieces v a 0 by rw [first]; norm_num) (fast i)
    simpa [first] using h
  rw [eq] at fast
  exact fast

theorem reachable (v : ℕ) :
    Function.Injective (fun a => path (two v) 0 (pieces v a)) := by
  intro a b eq
  have same := congrArg (fun h : History (two v) 0 => atRow h 1) eq
  simp only [recovered (pair_path v a),recovered (pair_path v b)] at same
  apply Fin.ext
  simpa [pieces,pair,two] using same

/-- Despite the different reachable histories, a two-piece decision
requires only the tie at the single internal cut. -/
theorem two_answer (x : Fin 2 → ℝ) (pos : ∀ i, 0 < x i) :
    Balanced x ↔ x 0 = x 1 := by
  constructor
  · rintro ⟨s,h⟩
    have sum : ∑ i ∈ s, x i = ∑ i : Fin 2, if i ∈ s then x i else 0 := by
      rw [← Finset.sum_filter]
      simp
    rw [sum,Fin.sum_univ_two,Fin.sum_univ_two] at h
    split_ifs at h <;> linarith [pos 0,pos 1]
  · intro h
    refine ⟨{0},?_⟩
    rw [Finset.sum_singleton,Fin.sum_univ_two,h]
    ring

theorem pair_report (v : ℕ) (a : Fin (2^v-1)) :
    table (two v) 0 (Fintype.equivFin _ (path (two v) 0 (pieces v a))) = true ↔
      a.val = 0 := by
  have pos (i : Fin 2) : 0 < pieces v a i := by
    unfold pieces
    exact_mod_cast (pair_fits v a).1 i
  rw [accepted (pos 0) (pair_path v a),two_answer _ pos]
  simp [pieces,pair,two]

end ReasonPartition.Listing
