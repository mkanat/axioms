import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Algebra.Prime.Defs
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Motion of finitely many bodies on one rational ruler, in units in
which the clock gap and the original unit agree. The prime is used only to
describe a family of starting positions. It does not occur in the force. -/
set_option autoImplicit false
namespace RulerLine

variable {p m : ℤ} {x y : ℚ}

/-- A rational number admitting a denominator indivisible by p. -/
def Good (p : ℤ) (x : ℚ) : Prop := ∃ a d : ℤ, ¬ p ∣ d ∧ (d:ℚ)*x = a

lemma Good.zero (hp : Prime p) : Good p 0 := ⟨0,1,hp.not_dvd_one,by simp⟩

lemma Good.add (hp : Prime p) (hx : Good p x) (hy : Good p y) : Good p (x+y) := by
  obtain ⟨a,d,hd,e⟩ := hx
  obtain ⟨b,c,hc,f⟩ := hy
  refine ⟨a*c+b*d,d*c,hp.not_dvd_mul hd hc,?_⟩
  push_cast
  rw [← e, ← f]
  ring

lemma Good.neg (hx : Good p x) : Good p (-x) := by
  obtain ⟨a,d,hd,e⟩ := hx
  exact ⟨-a,d,hd,by rw [mul_neg, e, Int.cast_neg]⟩

lemma Good.sub (hp : Prime p) (hx : Good p x) (hy : Good p y) : Good p (x-y) := by
  rw [sub_eq_add_neg]
  exact Good.add hp hx hy.neg

lemma Good.sq (hp : Prime p) (hx : Good p x) : Good p (x^2) := by
  obtain ⟨a,d,hd,e⟩ := hx
  refine ⟨a*a,d*d,hp.not_dvd_mul hd hd,?_⟩
  push_cast
  rw [← e]
  ring

/-- An initial gap with a surviving factor p in its denominator stays
nonzero after any good correction. Its reciprocal is good. -/
theorem reciprocal (hp : Prime p) (hm : m ≠ 0) (pm : p ∣ m) {a : ℤ} (ha : ¬ p ∣ a)
    (hx : Good p (x - (a:ℚ)/m)) : x ≠ 0 ∧ Good p x⁻¹ := by
  obtain ⟨b,d,hd,e⟩ := hx
  have mn : (m:ℚ) ≠ 0 := Int.cast_ne_zero.mpr hm
  have hk : ¬ p ∣ d*a + b*m := fun h =>
    hp.not_dvd_mul hd ha ((dvd_add_left (dvd_mul_of_dvd_right pm b)).mp h)
  have nk : d*a+b*m ≠ 0 := fun h => hk (h ▸ dvd_zero p)
  have eq : ((d*a+b*m : ℤ):ℚ) = (d:ℚ)*m*x := by
    push_cast
    field_simp at e
    linarith
  have nx : x ≠ 0 := by
    intro h
    rw [h,mul_zero] at eq
    exact (Int.cast_ne_zero.mpr nk) eq
  exact ⟨nx, d*m, d*a+b*m, hk, by rw [eq, mul_inv_cancel_right₀ nx, Int.cast_mul]⟩

def pull (x : ℚ) : ℚ := if x < 0 then -(x⁻¹^2) else x⁻¹^2

variable {I : Type*} [Fintype I] [DecidableEq I]

/-- Continue the last step. Every other body contributes once. -/
def advance (old now : I → ℚ) (i : I) : ℚ :=
  now i + (now i - old i) + ∑ j ∈ Finset.univ.erase i, pull (now j - now i)

/-- Two copies of the initial positions specify release from rest. -/
def motion (start : I → ℚ) : ℕ → I → ℚ
  | 0 => start
  | 1 => start
  | k+2 => advance (motion start k) (motion start (k+1))

/-- The initial common denominator m can be any nonzero multiple of p. -/
def start (m : ℤ) (a : I → ℤ) (i : I) : ℚ := (a i : ℚ) / m

variable {a : I → ℤ}

def Separate (p : ℤ) (a : I → ℤ) : Prop := ∀ i j, i ≠ j → ¬ p ∣ a i - a j

omit [Fintype I] [DecidableEq I] in
theorem gap (hp : Prime p) (hm : m ≠ 0) (pm : p ∣ m) (diff : Separate p a)
    {u : I → ℚ} (hu : ∀ i, Good p (u i - start m a i))
    {i j : I} (ne : i ≠ j) : u i ≠ u j ∧ Good p (u i-u j)⁻¹ := by
  have g := Good.sub hp (hu i) (hu j)
  unfold start at g
  rw [sub_sub_sub_comm, ← sub_div, ← Int.cast_sub] at g
  obtain ⟨n, h⟩ := reciprocal hp hm pm (diff i j ne) g
  exact ⟨sub_ne_zero.mp n,h⟩

theorem correction (hp : Prime p) (hm : m ≠ 0) (pm : p ∣ m) (diff : Separate p a) (k : ℕ) :
    ∀ i, Good p (motion (start m a) k i - start m a i) := by
  induction k using Nat.twoStepInduction with
  | zero => intro i; simpa [motion] using Good.zero hp
  | one => intro i; simpa [motion] using Good.zero hp
  | more k old now =>
    intro i
    rw [motion, advance, add_sub_right_comm, add_sub_right_comm]
    apply Good.add hp
    · apply Good.add hp (now i)
      simpa only [sub_sub_sub_cancel_right] using Good.sub hp (now i) (old i)
    · apply Finset.sum_induction _ (Good p) (fun _ _ => Good.add hp) (Good.zero hp)
      intro j hj
      have sq := Good.sq hp (gap hp hm pm diff now (Finset.mem_erase.mp hj).1).2
      unfold pull
      split
      · exact sq.neg
      · exact sq

theorem distinct (hp : Prime p) (hm : m ≠ 0) (pm : p ∣ m) (diff : Separate p a) (k : ℕ) :
    Function.Injective (motion (start m a) k) := by
  intro i j eq
  by_contra ne
  exact (gap hp hm pm diff (correction hp hm pm diff k) ne).1 eq

def pair (i : Bool) : ℚ := if i then 1 else 0
def exchanged (i : Bool) : ℚ := pair (!i)

lemma other (i : Bool) : Finset.univ.erase i = {(!i)} := by
  ext j
  cases i <;> cases j <;> simp

/-- Readings zero and one put the pair at rest. The next two readings
show the exchanged positions. Reading four restores the original pair. -/
theorem exchange_cycle :
    motion pair 2 = exchanged ∧ motion pair 3 = exchanged ∧
    motion pair 4 = pair ∧ motion pair 5 = pair := by
  have e₂ : motion pair 2 = exchanged := by
    funext i
    cases i <;> norm_num [motion, advance, other, exchanged, pair, pull]
  have e₃ : motion pair 3 = exchanged := by
    rw [motion, e₂, motion]
    funext i
    cases i <;> norm_num [motion, advance, other, exchanged, pair, pull]
  have e₄ : motion pair 4 = pair := by
    rw [motion, e₃, e₂]
    funext i
    cases i <;> norm_num [motion, advance, other, exchanged, pair, pull]
  have e₅ : motion pair 5 = pair := by
    rw [motion, e₄, e₃]
    funext i
    cases i <;> norm_num [motion, advance, other, exchanged, pair, pull]
  exact ⟨e₂,e₃,e₄,e₅⟩

theorem repeats (k : ℕ) : motion pair (k+4) = motion pair k := by
  induction k using Nat.twoStepInduction with
  | zero => exact exchange_cycle.2.2.1
  | one => exact exchange_cycle.2.2.2
  | more k old now =>
    rw [Nat.add_right_comm k 2 4, motion, old,
      Nat.add_right_comm k 4 1, now, ← motion]
end RulerLine
