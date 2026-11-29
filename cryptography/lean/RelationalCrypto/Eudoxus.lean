import RelationalCrypto.Countermodel
import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-! A test of the proposed use of Euclid V.4–5. The rational line realizes every finite
concatenation of a positive rational length. Its ratios obey V.5, although its primitive
point pairs do not realize the equilateral seed required by §4.3. -/

namespace RelationalCrypto.Eudoxus

def length (p : ℚ × ℚ) : ℚ := |p.1 - p.2|

def line : Comparison ℚ :=
  Comparison.ofMeasure length (fun a b => abs_sub_comm a b)
    (by simp [length]) (by intro a b h; simpa [length] using abs_pos.mpr (sub_ne_zero.mpr h))

theorem congruent_iff {p q : ℚ × ℚ} : line.Congruent p q ↔ length p = length q := by
  change (¬ length p < length q) ∧ (¬ length q < length p) ↔ _
  simp only [not_lt, le_antisymm_iff, and_comm]

/-- The nth endpoint of copies laid out from o, in the increasing direction. -/
def endpoint (o u : ℚ) (n : ℕ) := o + n * u

theorem copy_length (o : ℚ) {u : ℚ} (hu : 0 < u) (n : ℕ) :
    length (endpoint o u (n+1), endpoint o u n) = u := by
  simp [length, endpoint, Nat.cast_add, add_mul, abs_of_pos hu]

/-- Euclid V.4. For any target endpoint, some finite repetition passes it. -/
theorem copies_exceed (o target : ℚ) {u : ℚ} (hu : 0 < u) :
    ∃ n : ℕ, target < endpoint o u n := by
  obtain ⟨n, hn⟩ := exists_nat_gt ((target - o) / u)
  exact ⟨n, by have := (div_lt_iff₀ hu).mp hn; unfold endpoint; linarith⟩

/-- Both weak inequalities record all three outcomes of comparing the two multiples. -/
def SameRatio {K : Type*} [Field K] [LinearOrder K] (a b c d : K) : Prop :=
  ∀ m n : ℕ, 0 < m → 0 < n →
    (m * a ≤ n * b ↔ m * c ≤ n * d) ∧ (n * b ≤ m * a ↔ n * d ≤ m * c)

private theorem compare_multiples {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    (a : K) {b : K} (hb : 0 < b) (m n : ℕ) :
    ((m : K) * a ≤ n * b ↔ m * (a / b) ≤ n) ∧
    ((n : K) * b ≤ m * a ↔ n ≤ m * (a / b)) := by
  rw [← mul_div_assoc, div_le_iff₀ hb, le_div_iff₀ hb]
  exact ⟨Iff.rfl, Iff.rfl⟩

private theorem clear_ratio (q : ℚ) (hq : 0 < q) :
    ∃ m n : ℕ, 0 < m ∧ 0 < n ∧ (m : ℚ) * q = n := by
  have hn := Rat.num_pos.mpr hq
  refine ⟨q.den, q.num.toNat, q.pos, by omega, ?_⟩
  have hd : (q.den : ℚ) ≠ 0 := Nat.cast_ne_zero.mpr q.den_nz
  have h := (div_eq_iff hd).mp q.num_div_den
  have hc : (q.num.toNat : ℚ) = q.num := by
    exact_mod_cast Int.toNat_of_nonneg hn.le
  rw [hc, mul_comm]
  exact h.symm

/-- Euclid V.5 recovers exactly equality of positive rational ratios. -/
theorem sameRatio_iff {a b c d : ℚ} (ha : 0 < a) (hb : 0 < b) (hd : 0 < d) :
    SameRatio a b c d ↔ a / b = c / d := by
  constructor
  · intro h
    obtain ⟨m,n,hm,hn,heq⟩ := clear_ratio (a / b) (div_pos ha hb)
    obtain ⟨forward, reverse⟩ := h m n hm hn
    have leftCmp := compare_multiples a hb m n
    have rightCmp := compare_multiples c hd m n
    have eq' : (m : ℚ) * (c / d) = n :=
      le_antisymm (rightCmp.1.mp (forward.mp (leftCmp.1.mpr heq.le)))
                  (rightCmp.2.mp (reverse.mp (leftCmp.2.mpr heq.ge)))
    exact mul_left_cancel₀ (Nat.cast_ne_zero.mpr hm.ne') (heq.trans eq'.symm)
  · intro h m n _ _
    obtain ⟨f, r⟩ := compare_multiples a hb m n
    obtain ⟨f', r'⟩ := compare_multiples c hd m n
    rw [h] at f r
    exact ⟨f.trans f'.symm, r.trans r'.symm⟩

/-- In every Archimedean ordered field, finite multiple comparisons distinguish
different ratios even if neither is a rational number. -/
theorem archimedean_sameRatio_iff {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]
    [Archimedean K] {a b c d : K} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) :
    SameRatio a b c d ↔ a / b = c / d := by
  constructor
  · intro h
    apply eq_of_forall_rat_lt_iff_lt
    intro q
    by_cases hq : 0 < q
    · obtain ⟨m,n,hm,hn,heq⟩ := clear_ratio q hq
      have eqK : (m : K) * (q : K) = n := by exact_mod_cast heq
      have pos : (0 : K) < m := Nat.cast_pos.mpr hm
      have cmp := ((compare_multiples a hb m n).1.symm.trans (h m n hm hn).1).trans
        (compare_multiples c hd m n).1
      rw [← eqK, mul_le_mul_iff_right₀ pos, mul_le_mul_iff_right₀ pos] at cmp
      exact lt_iff_lt_of_le_iff_le cmp
    · have nonpos : (q : K) ≤ 0 := by exact_mod_cast le_of_not_gt hq
      exact iff_of_true (nonpos.trans_lt (div_pos ha hb)) (nonpos.trans_lt (div_pos hc hd))
  · intro h m n _ _
    obtain ⟨f, r⟩ := compare_multiples a hb m n
    obtain ⟨f', r'⟩ := compare_multiples c hd m n
    rw [h] at f r
    exact ⟨f.trans f'.symm, r.trans r'.symm⟩

/-- V.5 on finite strings of one chosen mark. Multiplicity is supplied as a string.
Copy once per mark and compare by prefix. No arithmetic occurs in this predicate. -/
def copies {P : Type*} (times block : List P) := times.flatMap fun _ => block

def SameMarkRatio {P : Type*} (a b c d : List P) : Prop :=
  ∀ m n : List P, m ≠ [] → n ≠ [] →
    ((copies m a).IsPrefix (copies n b) ↔ (copies m c).IsPrefix (copies n d)) ∧
    ((copies n b).IsPrefix (copies m a) ↔ (copies n d).IsPrefix (copies m c))

theorem copied_marks {P : Type*} (m : List P) (a : ℕ) (u : P) :
    copies m (List.replicate a u) = List.replicate (m.length * a) u := by
  induction m with
  | nil => simp [copies]
  | cons x xs ih =>
    change List.replicate a u ++ copies xs (List.replicate a u) = _
    rw [ih, List.replicate_append_replicate]
    simp [Nat.add_mul, Nat.add_comm]

/-- Ratios computed by equimultiple prefix comparisons agree exactly with rational
ratios. The natural numbers in the statement index the lengths of the finite records. -/
theorem sameMarkRatio_iff {P : Type*} (u : P) {a b c d : ℕ}
    (ha : 0 < a) (hb : 0 < b) (hd : 0 < d) :
    SameMarkRatio (List.replicate a u) (List.replicate b u)
                  (List.replicate c u) (List.replicate d u) ↔ (a : ℚ) / b = (c : ℚ) / d := by
  rw [← sameRatio_iff (Nat.cast_pos.mpr ha) (Nat.cast_pos.mpr hb) (Nat.cast_pos.mpr hd)]
  have pref (m n : List P) (i j : ℕ) :
      (copies m (List.replicate i u)).IsPrefix (copies n (List.replicate j u)) ↔
      (m.length : ℚ) * i ≤ (n.length : ℚ) * j := by
    simp only [copied_marks, List.prefix_replicate_iff, List.length_replicate, and_true]
    norm_cast
  unfold SameMarkRatio
  simp only [pref]
  constructor
  · intro h m n hm hn
    have hm' : List.replicate m u ≠ [] := fun he => by simpa [hm.ne'] using congrArg List.length he
    have hn' : List.replicate n u ≠ [] := fun he => by simpa [hn.ne'] using congrArg List.length he
    simpa using h (List.replicate m u) (List.replicate n u) hm' hn'
  · intro h m n hm hn
    exact h m.length n.length (List.length_pos_iff.mpr hm) (List.length_pos_iff.mpr hn)

/-- For commensurable magnitudes the universal V.5 specification also has a finite
test: compare two strings obtained by copying blocks. -/
theorem sameMarkRatio_iff_copies_eq {P : Type*} (u : P) {a b c d : ℕ}
    (ha : 0 < a) (hb : 0 < b) (hd : 0 < d) :
    SameMarkRatio (List.replicate a u) (List.replicate b u)
                  (List.replicate c u) (List.replicate d u) ↔
    copies (List.replicate a u) (List.replicate d u) =
    copies (List.replicate c u) (List.replicate b u) := by
  rw [sameMarkRatio_iff u ha hb hd, div_eq_div_iff (Nat.cast_ne_zero.mpr hb.ne')
                                                   (Nat.cast_ne_zero.mpr hd.ne')]
  simp only [copied_marks, List.length_replicate, List.replicate_left_inj]
  norm_cast

theorem between_of_le {a b c : ℚ} (hab : a ≤ b) (hbc : b ≤ c) : line.Between a b c := by
  apply line.between_iff.mpr
  intro x hx₁ hx₂
  have h₁ := line.le_iff.mp hx₁
  have h₂ := line.le_iff.mp hx₂
  change ¬ |a-b| < |a-x| at h₁
  change ¬ |c-b| < |c-x| at h₂
  rw [not_lt, abs_of_nonpos (sub_nonpos.mpr hab), abs_le] at h₁
  rw [not_lt, abs_of_nonneg (sub_nonneg.mpr hbc), abs_le] at h₂
  linarith [h₁.1, h₂.2]

/-- Every pair of distinct line points fails the equilateral-seed test of §4.3. -/
theorem no_equilateral {a b : ℚ} (hab : a ≠ b) :
    ¬ ∃ x : ℚ, line.Congruent (a,x) (a,b) ∧ line.Congruent (b,x) (a,b) := by
  rintro ⟨x, hx, hx'⟩
  have h₁ : |a-x| = |a-b| := (congruent_iff (p := (a,x)) (q := (a,b))).mp hx
  have h₂ : |b-x| = |a-b| := (congruent_iff (p := (b,x)) (q := (a,b))).mp hx'
  apply hab
  rcases abs_eq_abs.mp h₁ with h | h <;> rcases abs_eq_abs.mp h₂ with h' | h' <;>
    linarith only [h, h']

end RelationalCrypto.Eudoxus
