import Knowing.PrintedTests

/-!
# One unknown real threshold at each length

The polynomial-time reduction returns a binary word of length depending
only on the input length. Each length has its own real weights and real
threshold. A tie is a no answer. Neither an arithmetic procedure for the
weights nor a numerical margin is assumed.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Finset Table
open scoped Classical

def score (v : Word) (w : ℕ → ℝ) :=
  ∑ j ∈ range v.length, realBit (v.getD j false) * w j

def LT1 (D : Word → Bool) :=
  ∃ f : Word → Word, ComputableInPolyTime raw raw f ∧
    ∀ n : ℕ, ∃ m : ℕ, ∃ θ : ℝ, ∃ w : ℕ → ℝ, ∀ x : Word, x.length = n →
      (f x).length = m ∧ (D x = true ↔ θ < score (f x) w)

namespace Threshold

def wordsAt (n : ℕ) := univ.image (fun a : Fin n → Bool => List.ofFn a)

theorem at_iff {n : ℕ} {x : Word} : x ∈ wordsAt n ↔ x.length = n := by
  constructor
  · intro h
    obtain ⟨a,_,rfl⟩ := mem_image.mp h
    exact List.length_ofFn
  rintro rfl
  exact mem_image.mpr ⟨x.get,mem_univ _,List.ofFn_get _⟩

theorem shift {D : Word → Bool} {n : ℕ} {s : Word → ℝ} (θ : ℝ)
    (ok : ∀ x : Word, x.length = n → (D x = true ↔ θ < s x)) :
    ∃ t : ℝ, ∀ x : Word, x.length = n → 0 < polarity (D x) * (t - s x) := by
  let yes := (wordsAt n).filter (fun x => D x)
  have all (x : Word) (len : x.length = n) (pos : D x = true) :
      x ∈ yes := mem_filter.mpr ⟨at_iff.mpr len,pos⟩
  by_cases p : yes.Nonempty
  · obtain ⟨a,inA,min⟩ := yes.exists_min_image s p
    obtain ⟨mem,good⟩ := mem_filter.mp inA
    have gt := (ok a (at_iff.mp mem)).mp good
    refine ⟨(θ + s a)/2,fun x len => ?_⟩
    by_cases b : D x = true
    · have := min x (all x len b)
      simp [polarity,b]; linarith
    have := not_lt.mp (mt (ok x len).mpr b)
    simp [polarity,b]; linarith
  refine ⟨θ+1,fun x len => ?_⟩
  have b : D x ≠ true := fun h => p ⟨x,all x len h⟩
  have := not_lt.mp (mt (ok x len).mpr b)
  simp [polarity,b]; linarith

def entry (v : Word) (i : ℕ) := if i = 0 then true else v.getD (i-1) false
def weights (t : ℝ) (w : ℕ → ℝ) (i : ℕ) := if i = 0 then t else -w (i-1)

theorem extended (v : Word) (t : ℝ) (w : ℕ → ℝ) (m : ℕ) (p : v.length ≤ m) :
    ∑ j : Fin (m+1), realBit (entry v j.val) * weights t w j.val = t - score v w := by
  let F := fun j => realBit (v.getD j false) * w j
  have eq : ∑ j ∈ range m, F j = score v w := by
    symm
    refine sum_subset (range_mono p) ?_
    intro j _ no
    have ge : v.length ≤ j := Nat.le_of_not_gt (mt mem_range.mpr no)
    simp [List.getD_eq_getElem?_getD,List.getElem?_eq_none ge,realBit]
  rw [Fin.sum_univ_eq_sum_range (fun j => realBit (entry v j) * weights t w j),
    sum_range_succ']
  simp only [entry,weights,Nat.succ_ne_zero,ite_false,Nat.add_sub_cancel,ite_true]
  simp only [mul_neg,sum_neg_distrib,realBit,ite_true,one_mul]
  unfold F at eq
  simp only [realBit] at eq
  rw [eq]
  ring

abbrev Coordinates (n m : ℕ) := Fin (n+1) × Fin (m+1)

def block (f : Word → Word) (n m : ℕ) (x : Word) (p : Coordinates n m) :=
  if p.1.val = x.length then entry (f x) p.2.val else false

theorem block_sum {f : Word → Word} {n m : ℕ} {x : Word}
    (len : x.length ≤ n) (le : (f x).length ≤ m) (t : ℕ → ℝ) (w : ℕ → ℕ → ℝ) :
    (fun j => realBit (block f n m x j)) ⬝ᵥ
      (fun j => weights (t j.1.val) (w j.1.val) j.2.val) =
      t x.length - score (f x) (w x.length) := by
  rw [dotProduct,Fintype.sum_prod_type]
  let i : Fin (n+1) := ⟨x.length,Nat.lt_succ_of_le len⟩
  rw [sum_eq_single_of_mem i (mem_univ _)]
  · simpa only [i,block,ite_true] using extended (f x) (t x.length) (w x.length) m le
  intro j _ ne
  have neq : j.val ≠ x.length := fun eq => ne (Fin.ext eq)
  simp [block,neq,realBit]


theorem coordinate_cost {I : Type} {e : I → Word} {v : I → Word} {k : I → ℕ}
    (h : E e v) (a : E e k) : E e (fun i => entry (v i) (k i)) :=
  (a.eq (fixed 0)).choose (fixed true) (h.bit (a.sub (fixed 1)))

theorem domain {m : ℕ → ℕ} (h : E unary m) :
    Small unary (fun n => Coordinates n (m n)) := by
  have id : E unary (fun n => n) := input unary
  exact Small.pair (T:=fun n => Fin (n+1)) (U:=fun n => Fin (m n+1))
    id.succ.finset h.succ.finset

theorem block_cost {f : Word → Word} {m : ℕ → ℕ} (cost : E raw f) (h : E unary m) :
    Point unary (fun n => block f n (m n)) := by
  let W := fun _ : ℕ => Word
  let t := fun x : Sigma W => Coordinates x.1 (m x.1)
  let d := extra unary W
  have table : Small d t := (domain h).sets.up W
  apply table.tabulate
  have j := inner d t
  have x := (inner unary W).up t
  exact (j.fst.val.eq x.length).choose (coordinate_cost (cost.pull _ x) j.snd.val)
    (fixed false)

end Threshold
open Threshold

variable {D : Word → Bool}

theorem LT1.printed (lt : LT1 D) : PrintedTests D := by
  obtain ⟨f,poly,cert⟩ := lt
  have cost : E raw f := ⟨f,poly,fun _ => rfl⟩
  obtain ⟨m,hm,le⟩ := cost.maxLength
  have strict (n : ℕ) : ∃ w : ℕ → ℝ, ∃ t : ℝ, ∀ x : Word, x.length = n →
      0 < polarity (D x) * (t - score (f x) w) := by
    obtain ⟨_,θ,w,ok⟩ := cert n
    exact ⟨w,shift θ (fun x h => (ok x h).2)⟩
  choose w t good using strict
  apply PrintedTests.of_family (domain hm) _ (block_cost cost hm)
  intro n
  refine ⟨fun j => weights (t j.1.val) (w j.1.val) j.2.val,fun x len => ?_⟩
  rw [block_sum len (le n x len) t w]
  exact good _ _ rfl

theorem lt1_of_p (h : D ∈ P) : LT1 D := by
  have binary : E raw (fun w => [D w]) := (input raw).runBool h
  obtain ⟨f,cost,ok⟩ := binary
  refine ⟨f,cost,fun _ => ⟨1,0,fun _ => 1,fun x _ => ?_⟩⟩
  have eq : f x = [D x] := ok x
  rw [eq,score,show List.length [D x] = 1 from rfl,sum_range_one]
  cases D x <;> simp [realBit]

end Knowing
