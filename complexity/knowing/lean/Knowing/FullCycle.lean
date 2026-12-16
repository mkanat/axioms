import Knowing.ShiftRows

/-!
# Reading the field elements off a binary cycle

We will print a specific list, with no finite-field data supplied to the
machine. Try all feedback words. Look for one whose first nonzero orbit
covers the whole vector space except zero and closes up at the next step.
Only the proof uses finite-field theory.
-/

noncomputable section
namespace Knowing.Feedback
open Batch Finset Polynomial Matrix
open scoped Classical

variable {k : ℕ}

def orbit (p : Masks k) (i : Fin (2^k)) : Masks k :=
  if i.val = 0 then 0 else row p (i.val-1)

def Cycle (p : Masks k) :=
  row p (2^k-1) = initial k ∧ univ.image (orbit p) = univ

def powers {F : Type} [Field F] (a : F) (i : Fin (2^k)) : F :=
  if i.val = 0 then 0 else a^(i.val-1)

theorem covers (p : Masks k) :
    univ.image (orbit p) = univ ↔ Function.Bijective (orbit p) := by
  rw [Fintype.bijective_iff_surjective_and_card]
  have count : Fintype.card (Fin (2^k)) = Fintype.card (Masks k) := by simp [Masks]
  simp [eq_univ_iff_forall,Function.Surjective,count]

variable {F : Type} [Field F] [Fintype F] [Algebra (ZMod 2) F]

omit [Algebra (ZMod 2) F] in
theorem generator (size : Fintype.card F = 2^k) :
    ∃ a : F, a^(2^k-1) = 1 ∧ Function.Bijective (powers (k:=k) a) := by
  obtain ⟨g,ord⟩ := (isCyclic_iff_exists_orderOf_eq_natCard (α:=Fˣ)).mp inferInstance
  have o : orderOf (g : F) = 2^k - 1 := by
    rw [orderOf_units,ord,Nat.card_eq_fintype_card,Fintype.card_units,size]
  refine ⟨g,by rw [← o,pow_orderOf_eq_one],?_⟩
  refine (Fintype.bijective_iff_injective_and_card _).mpr ⟨?_,by rw [Fintype.card_fin,size]⟩
  intro i j h
  simp only [powers] at h
  have ne : ∀ n : ℕ, (g:F)^n ≠ 0 := fun n => pow_ne_zero _ g.ne_zero
  split_ifs at h with x y z
  · exact Fin.ext (by omega)
  · exact False.elim (ne _ h.symm)
  · exact False.elim (ne _ h)
  · have u := pow_injOn_Iio_orderOf (x:=(g:F)) (x₁:=i.val-1) (x₂:=j.val-1)
      (by rw [Set.mem_Iio,o]; omega) (by rw [Set.mem_Iio,o]; omega) h
    exact Fin.ext (by omega)

omit [Fintype F] in
theorem orbit_eval (hk : 0 < k) (a : F) (p : Masks k) (eq : evaluate a p = a^k) :
    evaluate (k:=k) a ∘ orbit p = powers a := by
  funext j
  simp [orbit,powers,apply_ite (evaluate a),evaluate_row a p eq hk]

theorem has_cycle (hk : 0 < k) : ∃ p : Masks k, Cycle p := by
  let K := GaloisField 2 k
  let _ : Fintype K := Fintype.ofFinite K
  have size : Fintype.card K = 2^k := by
    rw [← Nat.card_eq_fintype_card,GaloisField.card 2 k hk.ne']
  obtain ⟨a,one,all⟩ := generator size
  obtain ⟨p,good⟩ := exists_feedback a (GaloisField.finrank 2 hk.ne').le
  rw [← orbit_eval hk a p good] at all
  have bij : Function.Bijective (evaluate (k:=k) a) :=
    (Fintype.bijective_iff_surjective_and_card _).mpr
      ⟨Function.Surjective.of_comp all.2,by simp [Masks,size]⟩
  refine ⟨p,bij.1 ?_,(covers p).mpr ?_⟩
  · rw [evaluate_row a p good hk,evaluate_initial a hk,one]
  exact (Fintype.bijective_iff_injective_and_card _).mpr
    ⟨Function.Injective.of_comp all.1,by simp [Masks]⟩

def modulus (p : Masks k) : (ZMod 2)[X] :=
  X^k - ∑ i, C (Cslib.BitString.bitEquiv.symm (p i))*X^i.val

theorem degree_modulus (p : Masks k) (hk : 0 < k) : (modulus p).natDegree = k := by
  unfold modulus
  rw [natDegree_sub_eq_left_of_natDegree_lt,natDegree_X_pow]
  rw [natDegree_X_pow]
  suffices (∑ i, C (Cslib.BitString.bitEquiv.symm (p i))*X^i.val).natDegree ≤ k-1 by omega
  apply natDegree_sum_le_of_forall_le
  exact fun i _ => (natDegree_C_mul_le ..).trans (by rw [natDegree_X_pow]; omega)

theorem satisfies {K : Type} [CommRing K] [Algebra (ZMod 2) K] (p : Masks k) (a : K) :
    aeval a (modulus p) = 0 ↔ evaluate a p = a^k := by
  simp [modulus,evaluate,liftBit,sub_eq_zero]
  exact eq_comm

theorem Cycle.divides {p : Masks k} (ok : Cycle p) (hk : 0 < k) :
    modulus p ∣ X^(2^k)-X := by
  let a := AdjoinRoot.root (modulus p)
  have eq : evaluate a p = a^k := (satisfies p a).mp (by simp [a])
  have same := evaluate_row a p eq hk (2^k-1)
  rw [ok.1,evaluate_initial a hk] at same
  apply AdjoinRoot.mk_eq_zero.mp
  rw [map_sub,map_pow,AdjoinRoot.mk_X,sub_eq_zero]
  change a^(2^k) = a
  rw [← Nat.sub_add_cancel (show 1 ≤ 2^k from show 0 < 2^k by positivity),pow_succ,← same,one_mul]

theorem Cycle.realize {p : Masks k} (ok : Cycle p) (hk : 0 < k)
    (size : Fintype.card F = 2^k) :
    ∃ a : F, evaluate a p = a^k ∧ Function.Bijective (evaluate (k:=k) a) := by
  have spl : Splits (X^(2^k)-X : F[X]) := by
    rw [← size,← Nat.card_eq_fintype_card]
    exact splits_X_pow_nat_card_sub_X
  have ne : (X^(2^k)-X : F[X]) ≠ 0 :=
    X_pow_sub_X_ne_zero (by exact one_lt_pow₀ (by decide) hk.ne')
  have dvd := Polynomial.map_dvd (algebraMap (ZMod 2) F) (ok.divides hk)
  rw [Polynomial.map_sub,Polynomial.map_pow,map_X] at dvd
  obtain ⟨a,h⟩ := (spl.of_dvd ne dvd).exists_eval_eq_zero (by
    apply degree_ne_of_natDegree_ne
    rw [natDegree_map,degree_modulus p hk]
    exact hk.ne')
  have eq := (satisfies p a).mp (by rw [aeval_def,← eval_map]; exact h)
  have o := evaluate_row a p eq hk (2^k-1)
  rw [ok.1,evaluate_initial a hk] at o
  have nz : a ≠ 0 := by
    intro e
    rw [e,zero_pow (by have : 1 < 2^k := one_lt_pow₀ (by decide) hk.ne'; omega)] at o
    exact one_ne_zero o
  refine ⟨a,eq,(Fintype.bijective_iff_injective_and_card _).mpr ⟨?_,by simp [Masks,size]⟩⟩
  intro x y e
  obtain ⟨j,u⟩ := ((covers p).mp ok.2).2 (x-y)
  have z : evaluate a (orbit p j) = 0 := by rw [u,map_sub,e,sub_self]
  unfold orbit at u z
  split at u
  · exact sub_eq_zero.mp u.symm
  · rename_i bad
    rw [ite_eq_right bad,evaluate_row a p eq hk] at z
    exact False.elim (pow_ne_zero _ nz z)

end Knowing.Feedback
