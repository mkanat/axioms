import Knowing.TagCircuit
import Knowing.Switching

/-!
# Change one description and keep all the tested full witnesses fixed

One independent index per slot. If a cost bound applies to every single
replacement with arbitrary other descriptions hardwired, sum that bound
along a path forcing the desired prefix.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions
open scoped Classical

variable {d m k K : ℕ} {B X W R I : Type}

def seen (L : Layout d m B) (F : Output d m B X W R) (u : Tag d) (k : ℕ) (r : R)
    (y n : I → X) (w : I → W) (h : ℕ) (a : Table m I) :=
  bit (trial L F (w ∘ a) u k (switched L u k h (y ∘ a) (n ∘ a)) r)

private theorem resampled (L : Layout d m B) (F : Output d m B X W R) (u : Tag d) (r : R)
    (y n : I → X) (w : I → W) (a : Table m I) (i : Fin m) (off : ¬Live L.addr u k i)
    (b : I) (h : ℕ) :
    seen L F u k r y n w h (Function.update a i b) =
      bit (trial L F (w ∘ a) u k (Function.update (switched L u k h (y ∘ a) (n ∘ a)) i
        (if i.val < h then n b else y b)) r) := by
  have table : switched L u k h (y ∘ Function.update a i b) (n ∘ Function.update a i b) =
      Function.update (switched L u k h (y ∘ a) (n ∘ a)) i
        (if i.val < h then n b else y b) := by
    funext j
    by_cases hj : j = i
    · subst j
      simp [switched,off]
    simp [switched,hj]
  unfold seen
  rw [table]
  apply congrArg bit
  apply propext
  unfold trial singletonAt
  apply existsUnique_congr
  intro t
  refine and_congr_right fun ht => ?_
  have comp : w ∘ Function.update a i b = Function.update (w ∘ a) i (w b) := by
    funext j
    by_cases hj : j = i <;> simp [hj]
  simp only [comp,hidden L ht off]

variable [Fintype I] [Nonempty I]

def Weak (L : Layout d m B) (F : Output d m B X W R) (K : ℕ) (y n : I → X) :=
  ∀ f, Probe L F f →
    K * (∑ b, bit (f (n b))) ≤ K * (∑ b, bit (f (y b))) + Fintype.card I

theorem advance {L : Layout d m B} {F : Output d m B X W R} {y n : I → X}
    (weak : Weak L F K y n) (u : Tag d) (r : R) (w : I → W)
    (lo : 1 ≤ k) (small : k ≤ d) (i : Fin m) :
    K * (∑ a, seen L F u k r y n w (i.val+1) a) ≤
      K * (∑ a, seen L F u k r y n w i.val a) + Fintype.card (Table m I) := by
  by_cases off : Live L.addr u k i
  · have same (a : Table m I) :
        switched L u k (i.val+1) (y ∘ a) (n ∘ a) =
          switched L u k i.val (y ∘ a) (n ∘ a) := by
      rw [switch_next,ite_eq_left off]
      have eq : (y ∘ a) i = switched L u k i.val (y ∘ a) (n ∘ a) i := by simp [switched]
      rw [eq,Function.update_eq_self]
    simp only [seen,same]
    exact Nat.le_add_right _ _
  let val := seen L F u k r y n w
  have each (a : Table m I) :
      K * (∑ b, val (i.val+1) (Function.update a i b)) ≤
        K * (∑ b, val i.val (Function.update a i b)) + Fintype.card I := by
    let E := switched L u k i.val (y ∘ a) (n ∘ a)
    let f := fun x => trial L F (w ∘ a) u k (Function.update E i x) r
    have test : Probe L F f := ⟨w ∘ a,u,k,E,r,i,lo,small,off,rfl⟩
    have same (x : X) :
        Function.update (switched L u k (i.val+1) (y ∘ a) (n ∘ a)) i x =
          Function.update E i x := by
      rw [switch_next,Function.update_idem]
    simpa only [val,resampled L F u r y n w a i off,Nat.lt_succ_self,↓reduceIte,
      lt_self_iff_false,same,f] using weak f test
  have total := sum_le_sum (s:=univ) (fun a _ => each a)
  rw [sum_add_distrib,← mul_sum,← mul_sum,recount i (val (i.val+1)),recount i (val i.val),
    sum_const,card_univ,nsmul_eq_mul,Nat.cast_id,mul_left_comm K,mul_left_comm K,
    mul_comm (Fintype.card (Table m I)),← mul_add] at total
  exact Nat.le_of_mul_le_mul_left total Fintype.card_pos

theorem through {L : Layout d m B} {F : Output d m B X W R} {y n : I → X}
    (weak : Weak L F K y n) (u : Tag d) (r : R) (w : I → W)
    (lo : 1 ≤ k) (small : k ≤ d) :
    K * (∑ a, seen L F u k r y n w m a) ≤
      K * (∑ a, seen L F u k r y n w 0 a) + m * Fintype.card (Table m I) := by
  have path (h : ℕ) (lh : h ≤ m) :
      K * (∑ a, seen L F u k r y n w h a) ≤
        K * (∑ a, seen L F u k r y n w 0 a) + h * Fintype.card (Table m I) := by
    induction h with
    | zero => simp
    | succ h ih =>
      have step := advance weak u r w lo small ⟨h,lh⟩
      specialize ih (by omega)
      rw [Nat.succ_mul]
      exact step.trans (by simpa only [add_assoc] using Nat.add_le_add_right ih (Fintype.card (Table m I)))
  exact path m le_rfl

end Knowing.Isolation
