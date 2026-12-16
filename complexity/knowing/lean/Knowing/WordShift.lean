import Knowing.WindowTables

/-! # Exact cyclic shifts from a sampled polynomial evaluator -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

def bitIsomorphism (m : ℕ) : Fin (2^m) ≃ (Fin m → Bool) :=
  Equiv.ofBijective (fun n => digitWord m n.val) ((Fintype.bijective_iff_injective_and_card _).mpr
    ⟨fun a b h => Fin.ext (number_unique a.isLt b.isLt h),by simp⟩)

variable {n m : ℕ} [NeZero n]

def shiftKey (m : ℕ) (s : Fin n) := residue (2^m) (2^s.val)

def duplicated (m : ℕ) (x : Fin n → Bool) :=
  (bitIsomorphism m).symm (repeatTo m x)

def center (n : ℕ) (z : Fin (2^m)) := digitWord n (window n n z.val)

theorem read_shift (pad : 2*n ≤ m) (s : Fin n) :
    center n ∘ (multBy (2^m) (shiftKey m s).val ∘ duplicated m) = move (rot s) := by
  funext x i
  have strict : 2^s.val < 2^m := Nat.pow_lt_pow_right (by decide) (by omega)
  have left : i.val+n < m := by omega
  have big : i.val+n ≥ s.val := by omega
  let a : Fin m := ⟨i.val+n-s.val,by omega⟩
  have right : rot s (residue n a.val) = i := by
    apply Fin.ext
    change ((i.val+n-s.val)%n+s.val)%n = i.val
    rw [Nat.mod_add_mod,Nat.sub_add_cancel big,Nat.add_mod_right,Nat.mod_eq_of_lt i.isLt]
  have eq : digitWord m (duplicated m x).val = repeatTo m x :=
    (bitIsomorphism m).apply_symm_apply _
  simp only [Function.comp_apply,center,multBy,residue,shiftKey,Nat.mod_eq_of_lt strict,
    word_of_window,Nat.testBit_mod_two_pow,Nat.testBit_two_pow_mul,decide_eq_true left,
    decide_eq_true big,Bool.true_and]
  change digitWord m (duplicated m x).val a = x ((rot s).symm i)
  rw [eq,repeatTo,← right,Equiv.symm_apply_apply]

abbrev Schedule (m : ℕ) := Fin (2^m * 2^m)

def shiftLists (s : Fin n) (rel : DigitTable (2^m)) (x : Fin n → Bool) (a : Schedule m) :=
  (maskedProduct (shiftKey m s) rel (duplicated m x) a).image (center n)

open Polynomial WindowOracle
variable {Y : WindowOracle (2^m)} {p : ℤ[X]} {T B k Q G : ℕ}

theorem sampled_shift (sample : Y.Sample p T B k Q G) (pad : 2*n ≤ m) (s : Fin n) :
    ∃ rel, Y.Constructed p T B k (shiftKey m s) rel ∧
      Performance (shiftLists s rel) (move (rot s)) G (mass (2^m) Q k * 3) := by
  obtain ⟨rel,h,perf⟩ := any_multiplier sample (shiftKey m s)
  have v := (perf.pre (duplicated m (n:=n))).map (center n)
  rw [read_shift pad] at v
  refine ⟨rel,h,?_⟩
  unfold shiftLists
  convert v using 1
  funext x a
  dsimp only [Function.comp_apply]
  congr 1
  apply Subsingleton.elim

end Knowing.Routing
