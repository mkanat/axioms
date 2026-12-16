import Knowing.ComparableClass

/-!
# The ceiling-logarithm convention and polynomial changes of encoding

We measure the individual questions by their maximum length. There is
no restriction on repetitions. The following definition demands the
guarantee on every batch above the threshold, even if the batch is
much longer than the minimum.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast
open scoped Classical

def logWidth (n : ℕ) := Nat.clog 2 (n+2)

def LogComparable (D : Word → Bool) : Prop :=
  ∃ c : ℕ, 0 < c ∧ ∃ f, ComputableInPolyTime raw raw f ∧
    ∀ q : List Word, q ≠ [] → (∀ w ∈ q, c * logWidth w.length ≤ q.length) →
      (f (encodeBitChunks q)).length = q.length ∧
      f (encodeBitChunks q) ≠ q.map D

theorem poly_exponent (p : Polynomial ℕ) : ∃ d : ℕ, 0 < d ∧ ∀ n, p.eval n ≤ (n+2)^d := by
  induction p using Polynomial.induction_on' with
  | add r s hr hs =>
    obtain ⟨a,_,u⟩ := hr
    obtain ⟨b,_,v⟩ := hs
    refine ⟨a+b+1,Nat.succ_pos _,fun n => ?_⟩
    have x := (u n).trans (Nat.pow_le_pow_right (by omega) (show a ≤ a+b by omega))
    have y := (v n).trans (Nat.pow_le_pow_right (by omega) (show b ≤ a+b by omega))
    rw [Polynomial.eval_add,pow_succ]
    exact (Nat.add_le_add x y).trans (by
      rw [← mul_two]; exact Nat.mul_le_mul_left _ (by omega))
  | monomial k c =>
    refine ⟨c+1+k,by omega,fun n => ?_⟩
    rw [Polynomial.eval_monomial,pow_add]
    have hc : c ≤ (n+2)^(c+1) :=
      (Nat.lt_pow_self (show 1 < n+2 by omega)).le.trans
        (Nat.pow_le_pow_right (by omega) (by omega))
    exact Nat.mul_le_mul hc (Nat.pow_le_pow_left (by omega) k)

theorem log_poly {m n d : ℕ} (h : m + 2 ≤ (n+2)^d) : logWidth m ≤ d * logWidth n := by
  apply Nat.clog_le_of_le_pow
  rw [mul_comm,pow_mul]
  exact h.trans (Nat.pow_le_pow_left (Nat.le_pow_clog (by decide) _) _)

theorem log_double (n : ℕ) : 2^logWidth n ≤ (n+2)^2 := by
  let x := n+2
  have large : 1 < x := by unfold x; omega
  have lt := Nat.pow_pred_clog_lt_self 2 large
  have pos : 0 < Nat.clog 2 x := (Nat.lt_clog_iff_pow_lt (by decide)).mpr large
  have eq := pow_succ (2:ℕ) (Nat.clog 2 x).pred
  have next : (Nat.clog 2 x).pred + 1 = Nat.clog 2 x := Nat.succ_pred_eq_of_pos pos
  rw [next] at eq
  change 2^Nat.clog 2 x ≤ x^2
  rw [eq,pow_two]
  exact Nat.mul_le_mul lt.le large

theorem log_threshold {c t n : ℕ} (h : (n+2)^(2*c) ≤ 2^t) :
    c * logWidth n ≤ t := by
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
  rw [mul_comm,pow_mul]
  exact (Nat.pow_le_pow_left (log_double n) c).trans (by rwa [← pow_mul])

theorem LogComparable.pull {D A : Word → Bool} (h : LogComparable D)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) : LogComparable A := by
  obtain ⟨c,pc,f,time,ok⟩ := h
  obtain ⟨g,hg,eq⟩ := red
  have same : D ∘ g = A := funext fun w => Bool.eq_iff_iff.mpr (eq w).symm
  have size := (show E raw g from ⟨g,hg,fun _ => rfl⟩).length.bound.add (constSized 2)
  obtain ⟨p,b⟩ := size
  obtain ⟨d,pd,u⟩ := poly_exponent p
  have q : Rows encodeBitChunks (fun x => x) := by
    simpa only [Rows,Fast.pack,show (put : Word → Word) = id from rfl,List.map_id] using input encodeBitChunks
  have mapped := q.map (f:=fun _ => g) (q.entry.raw.map hg).word
  have tapes : E encodeBitChunks (fun l => encodeBitChunks (l.map g)) := by
    simpa only [Fast.pack,show (put : Word → Word) = id from rfl,List.map_id] using mapped.write
  obtain ⟨a,ha,ea⟩ := tapes.raw.map time
  refine ⟨c*d,Nat.mul_pos pc pd,a,ha,fun l ne wide => ?_⟩
  have ready : ∀ x ∈ l.map g, c * logWidth x.length ≤ (l.map g).length := by
    intro x hx
    obtain ⟨w,hw,rfl⟩ := List.mem_map.mp hx
    rw [List.length_map]
    have bound := log_poly (m:=(g w).length) (n:=w.length) ((b w).trans (u _))
    exact (Nat.mul_le_mul_left c bound).trans (by rw [← mul_assoc]; exact wide w hw)
  have result := ok (l.map g) (by simpa) ready
  simpa only [List.length_map,List.map_map,same,ea] using result

theorem log_iff_comparable : LogComparable Book.counter ↔ ComparableSAT := by
  constructor
  · rintro ⟨c,pos,f,h,ok⟩
    exact ⟨2*c,Nat.mul_pos (by decide) pos,f,h,
      fun q enough ne => ok q ne (fun w hw => log_threshold (enough _ hw))⟩
  rintro ⟨c,pos,f,h,ok⟩
  refine ⟨c,pos,f,h,fun q ne enough => ok q (fun w hw => ?_) ne⟩
  refine le_trans ?_ (Nat.pow_le_pow_right (by decide) (enough w hw))
  rw [mul_comm c,pow_mul]
  exact Nat.pow_le_pow_left (Nat.le_pow_clog (by decide) _) _

theorem log_comparable_iff : LogComparable Book.counter ↔ P = NP :=
  log_iff_comparable.trans comparable_iff

theorem equal_of_comparable_hard {D : Word → Bool} (h : LogComparable D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := log_comparable_iff.mp (h.pull hard)

end Knowing
