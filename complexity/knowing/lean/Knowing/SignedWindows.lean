import Knowing.MixedSteps
import Knowing.UpperDigit

/-! # Borrow bits for windows of signed polynomial differences -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {R B Q : ℕ} [NeZero R]

def signedWindow (R B : ℕ) [NeZero R] (x : ℤ) : Fin R :=
  (x/B) • (residue R 1)

theorem signed_natural (R B x : ℕ) [NeZero R] :
    signedWindow R B (x:ℤ) = residue R (x/B) := by
  unfold signedWindow
  rw [← Int.natCast_ediv, natCast_zsmul]
  generalize x/B = n
  induction n with
  | zero => rw [zero_smul]; rfl
  | succ n ih =>
    rw [succ_nsmul,ih]
    apply Fin.ext
    exact (Nat.add_mod n 1 R).symm

theorem signed_borrow (pos : 0 < B) (x y : ℤ) :
    (x-y)/B = x/B - y/B ∨ (x-y)/B = x/B - y/B - 1 := by
  have p : (0:ℤ) < B := by omega
  have hx := Int.emod_add_mul_ediv x B
  have hy := Int.emod_add_mul_ediv y B
  have xx := Int.emod_nonneg x p.ne'
  have yy := Int.emod_nonneg y p.ne'
  have xl := Int.emod_lt_of_pos x p
  have yl := Int.emod_lt_of_pos y p
  have low : x/B - y/B - 1 ≤ (x-y)/B := by
    rw [Int.le_ediv_iff_mul_le p]
    linarith
  have above : (x-y)/B < x/B - y/B + 1 := by
    rw [Int.ediv_lt_iff_lt_mul p]
    linarith
  omega

def subWindows (a b : Finset (Fin R)) :=
  let exacts := (a ×ˢ b).image fun p => p.1 - p.2
  exacts ∪ exacts.image (· - residue R 1)

theorem sub_covers (pos : 0 < B) {x y : ℤ} {a b : Finset (Fin R)}
    (hx : signedWindow R B x ∈ a) (hy : signedWindow R B y ∈ b) :
    signedWindow R B (x-y) ∈ subWindows a b := by
  let base := (a ×ˢ b).image fun p => p.1-p.2
  have good : signedWindow R B x - signedWindow R B y ∈ base :=
    mem_image.mpr ⟨(_, _),mem_product.mpr ⟨hx,hy⟩,rfl⟩
  unfold signedWindow at *
  rcases signed_borrow pos x y with w | w
  · rw [w,sub_zsmul,← sub_eq_add_neg]
    exact mem_union_left _ good
  · rw [w,sub_zsmul,sub_zsmul,one_zsmul,← sub_eq_add_neg,← sub_eq_add_neg]
    exact mem_union_right _ (mem_image_of_mem (· - residue R 1) good)

theorem sub_bound {a b : Finset (Fin R)} :
    (subWindows a b).card ≤ 2 * (a.card * b.card) := by
  unfold subWindows
  dsimp only
  rw [two_mul,← card_product]
  exact (card_union_le ..).trans (Nat.add_le_add card_image_le (card_image_le.trans card_image_le))

def differences (l : List ℕ) (Y : ℤ → Finset (Fin R)) (z : ℤ) :=
  match l with
  | [] => Y z
  | h :: t => subWindows (differences t Y (z+h)) (differences t Y z)

def acceptsCube (l : List ℕ) (Good : ℤ → Prop) (z : ℤ) : Prop :=
  match l with
  | [] => Good z
  | h :: t => acceptsCube t Good (z+h) ∧ acceptsCube t Good z

def differenceLimit (Q : ℕ) : ℕ → ℕ
  | 0 => Q
  | k+1 => 2*(differenceLimit Q k*differenceLimit Q k)

variable {Y : ℤ → Finset (Fin R)}

theorem differences_cover (pos : 0 < B) {f : ℤ → ℤ} {l : List ℕ} {z : ℤ}
    (hits : acceptsCube l (fun x => signedWindow R B (f x) ∈ Y x) z) :
    signedWindow R B (mixed l f z) ∈ differences l Y z := by
  induction l generalizing z with
  | nil => exact hits
  | cons h t ih =>
    exact sub_covers pos (ih hits.1) (ih hits.2)

theorem differences_bound (few : ∀ z, (Y z).card ≤ Q) (l : List ℕ) (z : ℤ) :
    (differences l Y z).card ≤ differenceLimit Q l.length := by
  induction l generalizing z with
  | nil => exact few z
  | cons h t ih =>
    exact sub_bound.trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul (ih _) (ih _)))


open Polynomial

def absoluteSlope (p : ℤ[X]) (l : List ℕ) (t T : ℕ) :=
  p.leadingCoeff.natAbs * p.natDegree.factorial * l.prod * t * T

def subtractOrigin (p : ℤ[X]) (B : ℕ) (Y : ℤ → Finset (Fin R))
    (l : List ℕ) (t : ℕ) (c : ℤ) (x : ℕ) :=
  let origin := {signedWindow R B (mixed (t::l) p.eval c)}
  let current := differences (t::l) Y (c+x)
  if 0 ≤ p.leadingCoeff then subWindows current origin else subWindows origin current

theorem origin_bound (p : ℤ[X]) (B : ℕ) (few : ∀ z, (Y z).card ≤ Q)
    (l : List ℕ) (t : ℕ) (c : ℤ) (x : ℕ) :
    (subtractOrigin p B Y l t c x).card ≤ 2 * differenceLimit Q (l.length+1) := by
  have lo := differences_bound few (t::l) (c+x)
  unfold subtractOrigin
  dsimp only
  split
  · exact sub_bound.trans (Nat.mul_le_mul_left _ (by rwa [card_singleton,mul_one]))
  · exact sub_bound.trans (Nat.mul_le_mul_left _ (by rwa [card_singleton,one_mul]))

theorem origin_cover (pos : 0 < B) (p : ℤ[X]) {l : List ℕ}
    (len : l.length+2 = p.natDegree) {t T r : ℕ} {c : ℤ}
    (hits : acceptsCube (t::l) (fun x => signedWindow R B (p.eval x) ∈ Y x) (c+↑(T*r))) :
    residue R (absoluteSlope p l t T*r/B) ∈ subtractOrigin p B Y l t c (T*r) := by
  rw [← signed_natural]
  have hit := differences_cover pos hits
  have eq := mixed_affine p len t (T*r) c
  unfold subtractOrigin
  dsimp only
  split
  · rename_i nonneg
    have h : (↑(absoluteSlope p l t T*r):ℤ) = mixed (t::l) p.eval (c+↑(T*r)) -
        mixed (t::l) p.eval c := by
      rw [eq,absoluteSlope]
      push_cast
      rw [abs_of_nonneg nonneg]
      ring
    rw [h]
    exact sub_covers pos hit (mem_singleton_self _)
  · rename_i neg
    have h : (↑(absoluteSlope p l t T*r):ℤ) = mixed (t::l) p.eval c -
        mixed (t::l) p.eval (c+↑(T*r)) := by
      rw [← neg_sub,eq,absoluteSlope]
      push_cast
      rw [abs_of_neg (lt_of_not_ge neg)]
      ring
    rw [h]
    exact sub_covers pos (mem_singleton_self _) hit

end Knowing.Routing
