import Knowing.ThirdDensity
import Knowing.ThirdSlopes

/-! # A sharp error of one third at every advice length from three qubits up -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

open scoped Kronecker

variable {r : ℕ}

/-- The remaining r qubits store ordinary coefficients. -/
abbrev Space (r : ℕ) := Masks r × Wire

def store (w : Key r) (s : Bool) : Operator (Space r) :=
  classical w.1 ⊗ₖ state w.2.1 (pack w.2.2 s)

theorem valid (w : Key r) (s : Bool) : State (store w s) := by
  have a := fixed w.1
  have b := density w.2.1 (pack w.2.2 s)
  exact ⟨a.1.kronecker b.1, by rw [store,trace_kronecker,a.2,b.2,mul_one]⟩

def read (q : Masks (r+6)) : Readout (Space r) where
  mat := control (left q) ⊗ₖ observable (first (right q)) (last (right q))
  sym := by
    have h : (observable (first (right q)) (last (right q))).IsHermitian :=
      (measurement _ _).sym
    rw [IsHermitian,conjTranspose_kronecker,h.eq,(control_sym _).eq]
  contract := by
    rw [sq,←mul_kronecker_mul,control_sq,projective,one_kronecker_one,sub_self]
    exact PosSemidef.zero

theorem exact_bias (w : Key r) (s : Bool) (q : Masks (r+6)) :
    expect (read q).mat (store w s) = sign (affine (slope w) s q) / 3 := by
  unfold expect store
  dsimp only [read]
  rw [←mul_kronecker_mul,trace_kronecker,value,read_classical,split,sign_xor,
    ←Complex.ofReal_mul,Complex.ofReal_re]
  ring

theorem exact_probability (w : Key r) (s : Bool) (q : Masks (r+6)) :
    (read q).success (store w s) (affine (slope w) s q) = 2/3 := by
  rw [Readout.success,exact_bias]
  nlinarith only [sign_sq (affine (slope w) s q)]

theorem room (r : ℕ) : (Fintype.card (Space r):ℝ) = (allowed r).card * (2*(1/3:ℝ)^2) := by
  rw [count]
  simp [Space,Wire,Masks]
  ring

theorem hard (B : Masks (r+6) → Readout (Space r)) :
    ∃ w : Key r, ∃ s, ∀ R, State R → accuracy B R (slope w) s ≤ 2/3 := by
  have h : (allowed r).Nonempty := univ_nonempty.image _
  obtain ⟨a,ha,s,hs⟩ := selected_bound B (allowed r) h (by norm_num : (0:ℝ) < 1/3)
    (room r).le
  obtain ⟨w,_,rfl⟩ := mem_image.mp ha
  norm_num at hs
  exact ⟨w,s,hs⟩

/-- One decoder works simultaneously on every affine label. Every competitor
has a fixed label on which even its best mixed state is bounded on average. -/
theorem minimax (r : ℕ) :
    (∀ w : Key r, ∀ s, State (store w s) ∧
       ∀ q, (read q).success (store w s) (affine (slope w) s q) = 2/3) ∧
    (∀ B : Masks (r+6) → Readout (Space r), ∃ w : Key r, ∃ s, ∀ R, State R →
      accuracy B R (slope w) s ≤ 2/3) :=
  ⟨fun w s => ⟨valid w s,exact_probability w s⟩,hard⟩

end Knowing.AffineAdvice.Three
