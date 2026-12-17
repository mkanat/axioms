import Knowing.ExactCompression

/-! # Testing one of six address digits by inclusion of two masks -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Batch

abbrev Digit := Fin 3 × Bool
abbrev Addr (d : ℕ) := Digit × Fin d
abbrev Choice (d : ℕ) := Digit → Fin d
abbrev Alphabet (u : ℕ) := Fintype.card (Masks u)
abbrev Place (u : ℕ) := Digit × Fin u × Bool
abbrev Width (u : ℕ) := Fintype.card (Place u)

theorem alphabet (u : ℕ) : Alphabet u = 2^u := by simp [Alphabet,Masks]
theorem width (u : ℕ) : Width u = 12*u := by
  simp [Width,Place,Digit]
  ring

/-- Test every bit requested by the first mask. -/
def includes : Patterns := fun _ p => decide (∀ j, p.1 j = true → p.2 j = true)

theorem includes_time : Point unary includes := by
  have n : E unary (fun i => i) := input unary
  let B := fun i => Masks i × Masks i
  let len := fun x : Sigma B => x.1
  have p := (inner unary B).ix len
  have a := atIndex (extra unary B) len
  apply Test.decide
  exact forall_ix (n.up B) (((p.fst.apply a).test).imp (p.snd.apply a).test)

variable {u : ℕ}

def digitAt (a : Fin (Alphabet u)) (p : Fin u × Bool) :=
  decide (orderAll (Masks u) a p.1 = p.2)

/-- Each bit and its complement have their own coordinate. -/
def target (c : Choice (Alphabet u)) : Masks (Width u) := fun j =>
  let p := orderAll (Place u) j
  digitAt (c p.1) p.2

def query (a : Addr (Alphabet u)) : Masks (Width u) := fun j =>
  let p := orderAll (Place u) j
  decide (p.1 = a.1) && digitAt a.2 p.2

theorem query_spec (a : Addr (Alphabet u)) (c : Choice (Alphabet u)) :
    includes (Width u) (query a,target c) = true ↔ c a.1 = a.2 := by
  rw [includes,decide_eq_true_eq]
  constructor
  · intro all
    apply (orderAll (Masks u)).injective
    funext i
    let p : Place u := (a.1,i,orderAll (Masks u) a.2 i)
    have h := all ((orderAll (Place u)).symm p)
    simpa [query,target,digitAt,p] using h
  intro h j yes
  obtain ⟨eq,bit⟩ := Bool.and_eq_true_iff.mp yes
  unfold target
  simp only [of_decide_eq_true eq,h]
  exact bit

end Knowing.SATBits
