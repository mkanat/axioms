import Knowing.Follow
import Knowing.TwoLayers

/-! # A one-bit task equivalent to P = NP on binary strings

The machine sees a row tape and a prefix of strict decisions. At a
feasible request it must give the side indicated by a valid counter
at the fixed middle vertex. The implication places no correctness
obligation on infeasible requests.
-/

open Computability ComplexityTheory
namespace Knowing.OneLess
open Blocks Inversions Extension

def budget (n : ℕ) := (4*n).log2
def pad (n : ℕ) := 2^(budget n+1) - (4*n+1)

theorem dimension (n : ℕ) : 4*n+pad n+1 = 2^(budget n+1) := by
  have : 4*n < 2^(budget n+1) := Nat.lt_log2_self
  unfold pad
  omega

theorem linear (n : ℕ) (pos : 0 < n) : 4*n+pad n < 8*n := by
  have h : 2^(budget n) ≤ 4*n := Nat.log2_self_le (by omega)
  have := dimension n
  rw [pow_succ] at this
  omega

def sides (F : ThreeSATInstance) (s : Word) : Witness F.numVars :=
  fun j => Works F (s++[j])

theorem wins_iff {F : ThreeSATInstance} {s : Word} (short : s.length < F.numVars)
    (j : Bool) : wins (sides F s) j ↔ can F (s++[j]) :=
  ⟨fun h => ⟨by simp; omega,h⟩,fun h => h.2⟩

def indicated {n : ℕ} (W : Witness n) (j : Bool) :=
  ∃ p, Counter (budget n) (task (pad n) W) p ∧
    j = decide (p (middle n (pad n)) ≤ 2*n)

theorem indicate {n : ℕ} {W : Witness n} (pos : 0 < n)
    (ok : Uses (budget n) (task (pad n) W)) (j : Bool)
    (test : j = true ↔ ¬wins W false) : indicated W j := by
  by_cases lo : wins W false
  · obtain ⟨p,c⟩ := counter_iff.mp ok
    refine ⟨p,c,?_⟩
    rw [read pos (dimension n) c lo]
    exact Bool.eq_false_iff.mpr (mt test.mp (not_not.mpr lo))
  have h : Cut (task (pad n) W) (barrier n) := by
    apply wall (by rw [places]; omega)
    intro t eq u
    rw [task,paint_good] at u
    obtain ⟨v,d,_⟩ := u.1 eq
    exact lo ⟨v,d⟩
  refine ⟨_,toCounter (by rw [places]; exact dimension n) h,?_⟩
  rw [test.mpr lo,eq_comm,decide_eq_true_eq]
  unfold label barrier
  rw [mid_card]
  split_ifs <;> omega

abbrev Decision := Word × Word → Bool

def Orients (a : Decision) :=
  ∀ (F : ThreeSATInstance) (s : Word), s.length < F.numVars →
    Uses (budget F.numVars) (task (pad F.numVars) (sides F s)) →
    indicated (sides F s) (a (Book.write F,s))

theorem chooses {a : Decision} (h : Orients a) :
    Correct (fun q => a (Book.write q.1,q.2)) := by
  intro F s short j yes no
  have pos : 0 < F.numVars := Nat.zero_lt_of_lt short
  have ok : Uses (budget F.numVars) (task (pad F.numVars) (sides F s)) := by
    apply (feasible pos (dimension _)).mpr
    intro both
    apply no
    apply (wins_iff short _).mp
    cases j
    · exact both.2
    exact both.1
  obtain ⟨_,c,e⟩ := h F s short ok
  exact e.trans (read pos (dimension _) c ((wins_iff short j).mpr yes))

/-- The cost on the right is the Formal Conjectures machine predicate.
The machine is total, including on bad tapes and outside the promise. -/
theorem orientation_iff : P = NP ↔ ∃ a : Decision, IsPolyTime a ∧ Orients a := by
  constructor
  · intro e
    obtain ⟨f,time,test⟩ := Extension.select e
    let a : Decision := fun q => f (Book.codec.read q.1,q.2)
    refine ⟨a,(verify_iff a).mpr (((fstP.comp Book.codec.readP).prodMk sndP).comp time),?_⟩
    intro F s short ok
    apply indicate (Nat.zero_lt_of_lt short) ok
    have eq : Book.codec.read (Book.write F) = F := Book.codec.roundtrip F
    simp only [a,eq,test,wins_iff short]
  rintro ⟨a,time,h⟩
  have input : ComputableInPolyTime enc pair (fun q => (Book.write q.1,q.2)) :=
    (fstP.comp Book.writeP).prodMk sndP
  exact collapse (input.comp ((verify_iff a).mp time)) (chooses h)

end Knowing.OneLess
