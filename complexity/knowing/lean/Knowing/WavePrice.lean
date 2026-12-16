import Knowing.WaveGrid
import Knowing.RowPrice

/-! # From two sparse product tables to a lower bound for block transposition -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {q b R G F : ℕ} [NeZero R]

abbrev DigitTable (R : ℕ) := Fin (R*R) → Finset (Fin R)

/-- A table may contain arbitrary false pairs. Its true entries
include the indicated windows on a dense set of good rows. -/
def CoversRows (v : Fin R) (rel : DigitTable R) (G F : ℕ) :=
  ∃ (A : Finset (Fin (R*R))) (B N Z : ℕ),
    0 < B ∧ N ≤ B ∧ B ≤ N*Z ∧ G*Z ≤ A.card ∧ ∑ u, (rel u).card ≤ F ∧
    ∀ r ∈ A, residue R ((R+v.val)*(N*r.val)/(B*R)) ∈ rel (residue (R*R) (N*r.val/B))

theorem CoversRows.perf {v : Fin R} {rel : DigitTable R} (h : CoversRows v rel G F) :
    Performance (maskedProduct v rel) (multBy R v.val) G (F*3) := by
  obtain ⟨A,_,_,_,p,near,step,meets,small,rows⟩ := h
  exact products_from_rows A p near step meets small rows

namespace FieldPacking
variable {K : Type} [Field K] {P : FieldPacking K R} {τ : K}
    {write : (Fin b → Bool) → K} {read : K → Fin b → Bool}
    {a c : DigitTable R}

def fromGrid (P : FieldPacking K R) (τ : K) (write : (Fin b → Bool) → K)
    (x : Grid q b → Bool) :=
  P.firstWord τ fun i j => write fun k => x (i,j,k)

def toGrid (P : FieldPacking K R) (τ : K) (read : K → Fin b → Bool) (z : Fin R)
    (i : Grid q b) := read (P.finalRow τ z i.1 i.2.1) i.2.2

def waveLists (P : FieldPacking K R) (τ : K) (q : ℕ)
    (write : (Fin b → Bool) → K) (read : K → Fin b → Bool)
    (a c : DigitTable R) (x : Grid q b → Bool) (m : Fin (R*R) × Fin (R*R)) :
    Finset (Grid q b → Bool) :=
  (chain (maskedProduct (P.firstKey τ q) a) (maskedProduct (P.lastKey τ q) c ∘
    P.repack τ q) (P.fromGrid τ write x) m).image (P.toGrid τ read)

variable [NeZero q]

theorem good_transposes (ok : P.Fits q q) (big : P.Fits 1 (q*q))
    (nz : τ ≠ 0) (root : IsPrimitiveRoot ((τ^2)^q) q) (pq : (q:K) ≠ 0)
    (inv : Function.LeftInverse read write)
    (first : CoversRows (P.firstKey τ q) a G F)
    (last : CoversRows (P.lastKey τ q) c G F) :
    Performance (P.waveLists τ q write read a c)
      (move (transpose q b)) (G*G) (F*3*(F*3)) := by
  have copies := ((first.perf.chain (last.perf.pre (P.repack τ q))).pre
    (P.fromGrid τ write (q:=q))).map (P.toGrid τ read (q:=q))
  have identity : (P.toGrid τ read (q:=q)) ∘
      (((multBy R (P.lastKey τ q).val ∘ P.repack τ q) ∘ multBy R (P.firstKey τ q).val) ∘
      P.fromGrid τ write (q:=q)) = move (transpose q b) := by
    funext x i
    simp only [Function.comp_apply,toGrid,fromGrid,transpose_products ok big nz root pq,
      Function.swap,inv _]
    rfl
  rw [identity] at copies
  unfold waveLists
  convert copies using 1
  funext x m
  dsimp only [Function.comp_apply]
  congr 1
  apply Subsingleton.elim

open Real

theorem two_product_price [NeZero b] {D W : ℝ} {B m d L : ℕ}
    {C : Finset (Grid q b → Bool)}
    (radix : 2*q^4*P.p^2 < P.radix) (digits : P.radix^(3*(q*q)) ∣ R)
    (nz : τ ≠ 0) (root : IsPrimitiveRoot ((τ^2)^q) q) (pq : (q:K) ≠ 0)
    (inv : Function.LeftInverse read write)
    (first : CoversRows (P.firstKey τ q) a G F)
    (last : CoversRows (P.lastKey τ q) c G F)
    (stable : Preserves C (transpose q b))
    (apart : ∀ x ∈ C, ∀ y ∈ C, x ≠ y → d ≤ mismatch x y)
    (room : list_room (q*(q*b)) d m L (R*R*(R*R)) C.card (G*G) (F*3*(F*3)))
    (hl : 0 < L) (hp : 0 < D)
    (supply : RowSupply C (P.waveLists τ q write read a c) D W B) :
    D * (log L - (q*B*b : ℕ)*log 2) ≤ W := by
  obtain ⟨ok,big⟩ := two_fit radix digits
  exact row_bound (good_transposes ok big nz root pq inv first last) stable apart
    (by simpa only [Fintype.card_prod,Fintype.card_fin] using room) hl hp supply

end FieldPacking

end Knowing.Routing
