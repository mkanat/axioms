import Knowing.PaddedBatch

/-!
# Superlogarithmic parallel budgets

It suffices to simulate one padded answer function. The exponent and
hence the specific logarithmic number of questions are chosen only
after obtaining a uniform list for this function.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Finset
open scoped Classical

variable {g : ℕ → ℕ} {D : Word → Bool}

namespace Padded

theorem room {m p d : ℕ} (bound : m+2 ≤ (p+2)^5) :
    (m+2)^d < 2^((5*d+1)*logWidth p) := by
  have lt : ((p+2)^5)^d < (p+2)^(5*d+1) := by
    rw [← pow_mul]
    exact (Nat.pow_lt_pow_iff_right (by omega)).mpr (by omega)
  apply lt_of_le_of_lt (Nat.pow_le_pow_left bound d)
  apply lt_of_lt_of_le lt
  rw [mul_comm (5*d+1),pow_mul]
  exact Nat.pow_le_pow_left (Nat.le_pow_clog (by decide) _) _

theorem narrow (large : SuperLog g) (h : Listed g D) : NarrowList D := by
  obtain ⟨L,cost,covered⟩ := h
  obtain ⟨P,size⟩ := cost.card.bound
  obtain ⟨d,_,major⟩ := poly_exponent P
  let c := 5*d+1
  obtain ⟨N,grant⟩ := large c
  let p := fun n => n+N+c
  let r := fun n => c * logWidth (p n)
  have id : E unary (fun n => n) := input unary
  have pad : E unary p := (id.add (fixed N)).add (fixed c)
  have clk := pad.add (fixed 2)
  have step : E unary r := (fixed c).mul clk.clog
  have b : Sized unary (fun n => 2^r n) :=
    (clk.round.pow_const c).bound.le fun n => by
      unfold r logWidth
      rw [mul_comm c,pow_mul]
  let T := fun n => Requests (r n)
  let w := fun n (q : T n) => tape (p n) (List.ofFn q)
  have u : Point unary w := time (pad.up T) (step.up T) (inner _ _)
  refine ⟨r,step,b,fun n q => L (w n q),cost.pull _ u,fun n q le => ?_⟩
  obtain ⟨low,high⟩ := length_le (p:=p n) (c:=c) (by unfold p; omega)
    (by unfold p; omega) (show r n ≤ c * logWidth (p n) from le_rfl) le
  refine ⟨((size _).trans (major _)).trans_lt (room high),covered _ _ ?_⟩
  rw [List.length_ofFn]
  have grow := Nat.clog_mono_right 2 (Nat.add_le_add_right low 2)
  exact (Nat.mul_le_mul_left c grow).trans (grant _ ((show N ≤ p n by unfold p; omega).trans low))

end Padded

theorem superlog_iff (fast : E unary g) (large : SuperLog g) :
    FPparallelUpTo g ⊆ FPlog ↔ P = NP := by
  refine ⟨fun h => equal_of_narrow (Padded.narrow large (Padded.listed fast h Book.verifier)),?_⟩
  intro same f h
  apply parallel_simulation_iff.mpr same
  obtain ⟨A,a,q,t,_,post,c,ok⟩ := h
  exact ⟨A,a,q,t,post,c,ok⟩

theorem padded_iff (fast : E unary g) (large : SuperLog g) :
    Padded.Listed g Book.counter ↔ P = NP :=
  ⟨fun h => equal_of_narrow (Padded.narrow large h),
    fun h => Padded.listed fast ((superlog_iff fast large).mpr h) Book.verifier⟩

end Knowing
