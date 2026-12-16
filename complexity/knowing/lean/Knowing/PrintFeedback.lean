import Knowing.FullCycle
import Knowing.Bias
import Knowing.Numbering

/-!
# Selecting all the sample sheets deterministically

Print one feedback word for every field element in the order given by
the first working cycle. To find the word, list the first k powers of
that element as binary vectors, then try all linear combinations.
-/

noncomputable section
namespace Knowing.Feedback
open Batch Hash Fast Finset Matrix
open scoped Classical

variable {k m : ℕ}

def indicator (p : Prop) : ℕ := if p then 0 else 1

def base (k : ℕ) := argmin univ univ_nonempty (fun p : Masks k => indicator (Cycle p))

theorem cycle_base (hk : 0 < k) : Cycle (base k) := by
  obtain ⟨p,h⟩ := has_cycle hk
  have u : indicator (Cycle (base k)) ≤ indicator (Cycle p) :=
    least _ univ_nonempty (fun p : Masks k => indicator (Cycle p)) _ (mem_univ p)
  by_contra bad
  simp [indicator,h,bad] at u

def entry (p : Masks k) (d : Fin (2^k)) (j : ℕ) :=
  if d.val = 0 ∧ 0 < j then (0 : Masks k) else row p ((d.val-1)*j)

def rows (p : Masks k) (d : Fin (2^k)) : Square k :=
  Matrix.of fun i => entry p d i.val

def cost (p : Masks k) (d : Fin (2^k)) (w : Masks k) :=
  indicator (w ᵥ* rows p d = entry p d k)

def selected (d : Fin (2^k)) := argmin univ univ_nonempty (cost (base k) d)

variable {F : Type} [Field F] [Algebra (ZMod 2) F] {a : F} {p : Masks k}

theorem entry_eval (hk : 0 < k) (good : evaluate a p = a^k) (d : Fin (2^k)) (j : ℕ) :
    evaluate a (entry p d j) = powers a d ^ j := by
  by_cases z : d.val = 0
  · by_cases t : 0 < j
    · simp [entry,z,t,powers,zero_pow t.ne']
    have e : j = 0 := by omega
    simp [entry,z,e,evaluate_row a p good hk]
  simp [entry,z,powers,evaluate_row a p good hk,pow_mul]

theorem rows_eval (hk : 0 < k) (good : evaluate a p = a^k) (d : Fin (2^k)) (w : Masks k) :
    evaluate a (w ᵥ* rows p d) = evaluate (powers a d) w := by
  change ∑ j, liftBit F (∑ i, w i * entry p d i.val j) * a^j.val =
    ∑ i, liftBit F (w i) * powers a d ^ i.val
  simp only [map_sum,map_mul,sum_mul]
  rw [sum_comm]
  apply sum_congr rfl
  intro i _
  simpa only [evaluate,AddMonoidHom.coe_mk,ZeroHom.coe_mk,mul_sum,mul_assoc] using
    congrArg (liftBit F (w i) * ·) (entry_eval hk good d i.val)

theorem selected_eval [FiniteDimensional (ZMod 2) F] (small : Module.finrank (ZMod 2) F ≤ k)
    (hk : 0 < k) (good : evaluate a (base k) = a^k)
    (inj : Function.Injective (evaluate (k:=k) a)) (d : Fin (2^k)) :
    evaluate (powers a d) (selected d) = powers a d ^ k := by
  obtain ⟨w,eq⟩ := exists_feedback (powers a d) small
  have feasible : w ᵥ* rows (base k) d = entry (base k) d k :=
    inj (by rw [rows_eval hk good,entry_eval hk good,eq])
  have u : cost (base k) d (selected d) ≤ cost (base k) d w :=
    least _ univ_nonempty (cost (base k) d) _ (mem_univ w)
  have ok : selected d ᵥ* rows (base k) d = entry (base k) d k := by
    by_contra bad
    simp [cost,indicator,bad,feasible] at u
  rw [← rows_eval hk good,ok,entry_eval hk good]

abbrev Seeds (k : ℕ) := Fin (2^k) × Masks k

def sheet (m : ℕ) (s : Seeds k) : Masks m := sequence (selected s.1) s.2

def samples (m k : ℕ) (i : Fin (Fintype.card (Seeds k))) := sheet m (orderAll (Seeds k) i)

theorem seeds_card (k : ℕ) : Fintype.card (Seeds k) = (2^k)^2 := by
  simp [Seeds,Masks,pow_two]

theorem samples_bias (m k b : ℕ) (hk : 0 < k) (room : b*m ≤ 2^k) :
    BiasedAtMost b (samples m k) := by
  let K := GaloisField 2 k
  let _ : Fintype K := Fintype.ofFinite K
  have size : Fintype.card K = 2^k := by
    rw [← Nat.card_eq_fintype_card,GaloisField.card 2 k hk.ne']
  obtain ⟨a,good,bij⟩ := (cycle_base hk).realize hk size
  have enum : Function.Bijective (powers (k:=k) a) := by
    rw [← orbit_eval hk _ _ good]
    exact bij.comp ((covers _).mp (cycle_base hk).2)
  let e := Equiv.ofBijective _ enum
  let g := fun x : K => selected (e.symm x)
  have ok (x : K) : evaluate x (g x) = x^k := by
    obtain ⟨i,rfl⟩ := e.surjective x
    rw [show g (e i) = selected i by simp [g]]
    exact selected_eval (GaloisField.finrank 2 hk.ne').le hk good bij.1 i
  have bound := bias_of_family (m:=m) b hk (room.trans_eq size.symm) g ok
  let f := (orderAll (Seeds k)).trans (Equiv.prodCongr e (Equiv.refl (Masks k)))
  intro s ne
  have h := bound s ne
  have u := f.sum_comp (fun j => Pairs.sign (parity s (sequence (g j.1) j.2)))
  have eq (i) : sequence (m:=m) (g (f i).1) (f i).2 = samples m k i := by
    simp [g,f,samples,sheet]
  simp only [eq] at u
  rw [u,Fintype.card_congr f]
  exact h

end Knowing.Feedback
