import Knowing.ProbeKernel
import Knowing.FormulaSAT
import Mathlib.Data.Nat.Choose.Bounds

/-! # A binomial criterion for eliminating adaptive sparse oracles -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Computability ComplexityTheory

/-- One hidden set shared by all inputs of a given length. With no
restriction on the oracle's complexity it is harmless to tag the keys
by the input length. Distinct probes are required on every history. -/
def Via (D : Word → Bool) (q k : ℕ → ℕ) : Prop :=
  ∃ ask : Processor, Point raw ask ∧ ∃ post : Output, Point raw post ∧
  ∃ a : ℕ → Addresses, (∀ n, (a n).card ≤ k n) ∧
    (∀ (x : Word) y, Set.InjOn (address ask x y) ↑(range (q x.length))) ∧
    ∀ x : Word, D x = post x (transcript (lookup (a x.length)) ask x (q x.length))

def LogTables (D : Word → Bool) : Prop :=
  ∃ q k, E unary q ∧ E unary k ∧ (∃ c, ∀ n, q n + k n ≤ c * logWidth n) ∧ Via D q k

variable {q k : ℕ → ℕ} {D : Word → Bool}

theorem Via.kernel (h : Via D q k) (hq : E unary q) (hk : E unary k)
    (small : Sized unary (binomial q k)) : KernelTest D := by
  obtain ⟨ask,queries,post,out,a,size,distinct,answers⟩ := h
  exact probe_kernel hq hk small queries out size distinct answers

theorem collapse (h : Via D q k) (hq : E unary q) (hk : E unary k)
    (small : Sized unary (binomial q k))
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP :=
  equal_of_walsh_hard (h.kernel hq hk small).pairs.walsh hard

theorem dummy (h : D ∈ P) (q k : ℕ → ℕ) : Via D q k := by
  refine ⟨fun _ t => t,inner _ _,fun x _ => D x,((input raw).runBool h).up _,
    fun _ => ∅,fun _ => by simp,fun x y i _ j _ eq => ?_,fun _ => rfl⟩
  simpa [address,flags] using congrArg List.length eq

theorem complete_iff (c : IsNPComplete raw (language D))
    (hq : E unary q) (hk : E unary k) (small : Sized unary (binomial q k)) :
    Via D q k ↔ P = NP :=
  ⟨fun h => collapse h hq hk small (c.2 _ Book.complete.1),
   fun e => dummy (e.symm ▸ (np_iff D).mpr c.1) _ _⟩

theorem log_bound {c : ℕ} (h : ∀ n, q n + k n ≤ c * logWidth n) :
    Sized unary (binomial q k) := by
  apply ((((sized_input unary).add (constSized 2)).pow 2).pow c).le
  intro n
  apply (Nat.choose_le_two_pow _ _).trans
  apply (Nat.pow_le_pow_right (by decide : 0 < 2) (h n)).trans
  rw [mul_comm c,pow_mul,length_unary]
  exact Nat.pow_le_pow_left (log_double _) _

theorem log_iff (c : IsNPComplete raw (language D)) :
    LogTables D ↔ P = NP := by
  constructor
  · rintro ⟨q,k,hq,hk,⟨d,h⟩,r⟩
    exact (complete_iff c hq hk (log_bound h)).mp r
  intro e
  exact ⟨_,_,fixed 0,fixed 0,⟨0,by simp⟩,dummy (e.symm ▸ (np_iff D).mpr c.1) _ _⟩

theorem sat_iff (hq : E unary q) (hk : E unary k)
    (small : Sized unary (binomial q k)) : Via FormulaSAT.sat q k ↔ P = NP :=
  complete_iff Tape.formula.complete hq hk small

theorem sat_log_iff : LogTables FormulaSAT.sat ↔ P = NP :=
  log_iff Tape.formula.complete

end Knowing.Probes
