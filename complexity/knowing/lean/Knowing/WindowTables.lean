import Knowing.StepCube
import Knowing.WavePrice

/-! # Turning partial polynomial answers into sparse tables for any fixed multiplier -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Polynomial

variable {R Q G k T B F Z J : ℕ} [NeZero R]

/-- Correctness is only required jointly on a dense set of arguments.
The two projections may each have many different false entries. -/
structure WindowOracle (R : ℕ) where
  low : ℤ → Finset (Fin (R*R))
  high : ℤ → Finset (Fin R)

namespace WindowOracle

def good (Y : WindowOracle R) (p : ℤ[X]) (B : ℕ) (x : ℤ) :=
  signedWindow (R*R) B (p.eval x) ∈ Y.low x ∧ signedWindow R (B*R) (p.eval x) ∈ Y.high x

def few (Y : WindowOracle R) (Q : ℕ) :=
  (∀ z, (Y.low z).card ≤ Q) ∧ ∀ z, (Y.high z).card ≤ Q

def entries (Y : WindowOracle R) (p : ℤ[X]) (T B : ℕ)
    (v : Fin R) (l : List ℕ) (t c d : ℕ) :=
  univ.biUnion fun r : Fin (R*R) =>
    subtractOrigin p B Y.low l t c (T*r.val) ×ˢ
      subtractOrigin p (B*R) Y.high l ((R+v.val)*t) d (T*r.val)

def lookup (E : Finset (Fin (R*R) × Fin R)) : DigitTable R :=
  fun u => univ.filter fun v => (u,v) ∈ E

omit [NeZero R] in
theorem lookup_bound (E : Finset (Fin (R*R) × Fin R)) :
    ∑ u, (lookup E u).card ≤ E.card := by
  have eq : ∑ u, (lookup E u).card = (univ.filter fun x => x ∈ E).card := by
    simp only [lookup,card_filter,Fintype.sum_prod_type]
  rw [eq]
  exact card_le_card fun _ h => (mem_filter.mp h).2

def mass (R Q k : ℕ) := R*R*(2*differenceLimit Q (k+1))^2

variable {Y : WindowOracle R} {p : ℤ[X]} {l : List ℕ} {t c d : ℕ} {v : Fin R}

theorem small_table (few : Y.few Q) :
    ∑ u, (lookup (Y.entries p T B v l t c d) u).card ≤ mass R Q l.length := by
  refine (lookup_bound _).trans (card_biUnion_le.trans ?_)
  simp only [card_product]
  have bound := sum_le_sum (s:=univ) fun r _ =>
    Nat.mul_le_mul (origin_bound p B few.1 l t c (T*(r : Fin (R*R)).val))
      (origin_bound p (B*R) few.2 l ((R+v.val)*t) d (T*r.val))
  simpa only [sum_const,card_univ,Fintype.card_fin,smul_eq_mul,mass,sq] using bound

theorem right_entry (pos : 0 < B) (len : l.length + 2 = p.natDegree)
    {r : Fin (R*R)}
    (hit : acceptsCube (t::l) (Y.good p B) (c + (↑(T*r.val):ℤ)) ∧
      acceptsCube ((R+v.val)*t::l) (Y.good p B) (d + (↑(T*r.val):ℤ))) :
    residue R ((R+v.val)*(absoluteSlope p l t T*r.val)/(B*R)) ∈
      lookup (Y.entries p T B v l t c d) (residue (R*R) (absoluteSlope p l t T*r.val/B)) := by
  have first := origin_cover pos p (Y:=Y.low) (c:=(c:ℤ)) (T:=T) (r:=r.val) (t:=t)
    len (hit.1.mono fun _ h => h.1)
  have next := origin_cover (Nat.mul_pos pos (NeZero.pos R)) p (Y:=Y.high)
    (c:=(d:ℤ)) (T:=T) (r:=r.val) (t:=(R+v.val)*t) len (hit.2.mono fun _ h => h.2)
  rw [show (R+v.val)*(absoluteSlope p l t T*r.val) =
      absoluteSlope p l ((R+v.val)*t) T*r.val by unfold absoluteSlope; ring]
  exact mem_filter.mpr ⟨mem_univ _,mem_biUnion.mpr ⟨r,mem_univ _,mem_product.mpr ⟨first,next⟩⟩⟩

theorem prod_bounds (h : ∀ x ∈ l, F ≤ x ∧ x < T) :
    F^l.length ≤ l.prod ∧ l.prod ≤ T^l.length := by
  induction l with
  | nil => simp
  | cons x l ih =>
    obtain ⟨a,b⟩ := h x (by simp)
    obtain ⟨u,v⟩ := ih fun j hj => h j (List.mem_cons_of_mem _ hj)
    rw [List.length_cons,List.prod_cons,pow_succ',pow_succ']
    exact ⟨Nat.mul_le_mul a u,Nat.mul_le_mul b.le v⟩

def minimumScale (p : ℤ[X]) (F T k : ℕ) :=
  p.leadingCoeff.natAbs * p.natDegree.factorial * F^(k+1) * T

theorem slope_bounds (steps : ∀ h ∈ t::l, F ≤ h ∧ h < T) (p : ℤ[X]) :
    minimumScale p F T l.length ≤ absoluteSlope p l t T ∧
    absoluteSlope p l t T ≤ minimumScale p T T l.length := by
  obtain ⟨a,b⟩ := prod_bounds steps
  rw [List.length_cons,List.prod_cons,mul_comm t] at a b
  unfold absoluteSlope minimumScale
  rw [mul_assoc (_*_) l.prod t]
  exact ⟨Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ a),
    Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ b)⟩


def Constructed (Y : WindowOracle R) (p : ℤ[X]) (T B k : ℕ)
    (v : Fin R) (rel : DigitTable R) :=
  ∃ (l : List ℕ) (t c d : ℕ), l.length = k ∧ rel = lookup (Y.entries p T B v l t c d)

/-- A finite threshold for the number of initial good trials, with
all losses before and after taking differences accounted for separately. -/
structure Sample (Y : WindowOracle R) (p : ℤ[X]) (T B k Q G : ℕ) : Prop where
  spacing : 0 < T
  divisor : 0 < B
  degree : k+2 = p.natDegree
  maxSlope : minimumScale p T T k ≤ B
  listBound : Y.few Q
  trials : ∃ J F Z U : ℕ, J ≤ hitsIn (trialRows R T (Y.good p B)) ∧
    T = U*F ∧ B ≤ minimumScale p F T k*Z ∧
    ∀ v : Fin R, cubeRoom (R*R) R T (R+v.val) F (G*Z) k J

theorem table_exists (sample : Y.Sample p T B k Q G) (v : Fin R) :
    ∃ rel, Y.Constructed p T B k v rel ∧ CoversRows v rel G (mass R Q k) := by
  obtain ⟨J,F,Z,U,dense,div,step,room⟩ := sample.trials
  let A := trialRows R T (Y.good p B)
  have small : ∀ x, A x ⊆ range (R*T) := fun _ => filter_subset _ _
  have fits : cubeRoom (Fintype.card (Fin (R*R))) R T (R+v.val) F (G*Z) k J := by
    simpa using room v
  obtain ⟨l,t,c,d,S,len,steps,count,hits⟩ := find_cubes (fun r : Fin (R*R) => (↑(T*r.val):ℤ))
    (Y.good p B) (NeZero.pos R) sample.spacing (Nat.le_add_right R v.val) div
    small dense fits [] (fun _ _ hz => (mem_filter.mp hz).2) (by simp)
  change l.length = k+0 at len
  rw [add_zero] at len
  obtain ⟨lo,hi⟩ := slope_bounds steps p
  rw [len] at lo hi
  refine ⟨_,⟨l,t,c,d,len,rfl⟩,S,B,absoluteSlope p l t T,Z,sample.divisor,hi.trans sample.maxSlope,
    step.trans (Nat.mul_le_mul_right _ lo),count.le,?_,?_⟩
  · rw [← len]
    exact small_table sample.listBound
  · exact fun r hr => right_entry sample.divisor (len ▸ sample.degree) (hits r hr)

theorem any_multiplier (sample : Y.Sample p T B k Q G) (v : Fin R) :
    ∃ rel, Y.Constructed p T B k v rel ∧
      Performance (maskedProduct v rel) (multBy R v.val) G (mass R Q k * 3) := by
  obtain ⟨rel,built,rows⟩ := table_exists sample v
  exact ⟨rel,built,rows.perf⟩

end WindowOracle

end Knowing.Routing
