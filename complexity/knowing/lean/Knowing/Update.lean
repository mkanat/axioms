import Knowing.Boost

/-!
# Integer updates with a prescribed margin

An example gets credit a and debit b for a prediction. The update
q+b-a lies above (q-1) times the exponential ((q+1)/q)^(b-a).
We avoid logarithms, real powers and division throughout.
-/

namespace Knowing.Inversions.Margin

variable {q a b h : ℕ}

private theorem pos_step (q a : ℕ) : (q+a)*q^a ≤ q*(q+1)^a := by
  induction a with
  | zero => simp
  | succ a ih =>
    have le := Nat.pow_le_pow_left (Nat.le_succ q) a
    rw [pow_succ,pow_succ,← add_assoc,add_mul,one_mul,← mul_assoc]
    calc
      _ ≤ q*(q+1)^a*q+(q+1)^a*q :=
        Nat.add_le_add (Nat.mul_le_mul_right q ih) (Nat.mul_le_mul_right q le)
      _ = _ := by ring

private theorem neg_step (q b : ℕ) : (q-b)*(q+1)^b ≤ q*q^b := by
  induction b with
  | zero => simp
  | succ b ih =>
    by_cases le : b < q
    · have eq : q - b = q - (b+1) + 1 := by omega
      have bound : (q-(b+1))*(q+1) ≤ (q-b)*q := by
        rw [eq,mul_add,add_mul,one_mul,mul_one]
        omega
      rw [pow_succ,pow_succ,← mul_assoc,mul_right_comm,← mul_assoc]
      exact (Nat.mul_le_mul_right _ bound).trans
        (by rw [mul_right_comm]; exact Nat.mul_le_mul_right _ ih)
    simp [Nat.sub_eq_zero_of_le (by omega : q ≤ b+1)]

private theorem line (q a b : ℕ) :
    (q+a-b)*(q^a*(q+1)^b) ≤ q*((q+1)^a*q^b) := by
  rcases le_total a b with h|h
  · obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
    rw [show q+a-(a+d) = q-d by omega,pow_add,pow_add]
    calc
      _ = (q-d)*(q+1)^d*(q^a*(q+1)^a) := by ring
      _ ≤ q*q^d*(q^a*(q+1)^a) := Nat.mul_le_mul_right _ (neg_step q d)
      _ = _ := by ring
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
  rw [show q+(b+d)-b = q+d by omega,pow_add,pow_add]
  calc
    _ = (q+d)*q^d*(q^b*(q+1)^b) := by ring
    _ ≤ q*(q+1)^d*(q^b*(q+1)^b) := Nat.mul_le_mul_right _ (pos_step q d)
    _ = _ := by ring


private theorem product (square : h*h ≤ q) (pa : a ≤ h) (pb : b ≤ h) :
    q*(q-1) ≤ (q+a-b)*(q+b-a) := by
  have diff (d : ℕ) (le : d ≤ h) : q*(q-1) ≤ (q-d)*(q+d) := by
    have := (Nat.mul_le_mul le le).trans square
    rw [Nat.mul_sub,mul_one,Nat.sub_mul,mul_add,mul_add,mul_comm d q]
    omega
  rcases le_total a b with le|le
  · convert diff (b-a) (by omega) using 2 <;> omega
  rw [mul_comm (q+a-b)]
  convert diff (a-b) (by omega) using 2 <;> omega

theorem single (pos : 0 < q) (square : h*h ≤ q) (pa : a ≤ h) (pb : b ≤ h) :
    (q-1)*(q^a*(q+1)^b) ≤ (q+b-a)*((q+1)^a*q^b) := by
  apply Nat.le_of_mul_le_mul_left _ pos
  rw [← mul_assoc]
  calc
    _ ≤ (q+a-b)*(q+b-a)*(q^a*(q+1)^b) :=
      Nat.mul_le_mul_right _ (product square pa pb)
    _ = (q+b-a)*((q+a-b)*(q^a*(q+1)^b)) := by ring
    _ ≤ (q+b-a)*(q*((q+1)^a*q^b)) := Nat.mul_le_mul_left _ (line q a b)
    _ = _ := by ring

/-- Certificates for different rounds multiply and their scores add. -/
def Balance (q n a b c : ℕ) :=
  (q-1)^n * (q^a*(q+1)^b) ≤ c * ((q+1)^a*q^b)

theorem Balance.update {n u v c : ℕ} (old : Balance q n u v c)
    (pos : 0 < q) (square : h*h ≤ q) (pa : a ≤ h) (pb : b ≤ h) :
    Balance q (n+1) (a+u) (b+v) ((q+b-a)*c) := by
  unfold Balance at *
  simp only [pow_add,pow_one]
  convert Nat.mul_le_mul (single pos square pa pb) old using 1 <;> ring

theorem win {n c : ℕ} (pos : 0 < q) (cost : c < (q-1)^n)
    (ok : Balance q n a b c) : b < a := by
  by_contra! le
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le le
  have cmp : (q+1)^a*q^(a+d) ≤ q^a*(q+1)^(a+d) := by
    rw [pow_add,pow_add,← mul_assoc,← mul_assoc,mul_comm ((q+1)^a)]
    exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by omega) d)
  exact (lt_of_le_of_lt (Nat.mul_le_mul_left c cmp)
    (Nat.mul_lt_mul_of_pos_right cost (Nat.mul_pos (Nat.pow_pos pos)
      (Nat.pow_pos (by omega))))).not_ge ok

end Knowing.Inversions.Margin
