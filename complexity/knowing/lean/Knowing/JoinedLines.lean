import Knowing.SharedProof
import Mathlib.Data.Fin.Tuple.Basic

/-! # Concatenating two derivations in the same line format used for the lower bound -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type} {S : X → Finset V} {b : X → Bool} {U : Finset X}
    {m n : ℕ} {A B C : Clause V}

def derived (S : X → Finset V) (b : X → Bool) (U : Finset X) (n : ℕ) (C : Clause V) :=
  ∃ lines : Fin n → Clause V, derivation S b U lines ∧ ∃ i, lines i = C

theorem stated {x : X} (m : x ∈ U) (support : ∀ z, solves S b {x} z → C.holds z) :
    derived S b U 1 C :=
  ⟨fun _ => C,fun _ => Or.inl ⟨x,m,support⟩,0,rfl⟩

theorem concatenate {f : Fin m → Clause V} {g : Fin n → Clause V}
    (left : derivation S b U f) (right : derivation S b U g) :
    derivation S b U (Fin.append f g) := by
  intro i
  refine Fin.addCases ?_ ?_ i
  · intro i
    rw [Fin.append_left]
    rcases left i with input|⟨j,hj,l,hl,ok⟩
    · exact Or.inl input
    refine Or.inr ⟨Fin.castAdd n j,by simpa,Fin.castAdd n l,by simpa,?_⟩
    rwa [Fin.append_left,Fin.append_left]
  · intro i
    rw [Fin.append_right]
    rcases right i with input|⟨j,hj,l,hl,ok⟩
    · exact Or.inl input
    refine Or.inr ⟨Fin.natAdd m j,by simpa,Fin.natAdd m l,by simpa,?_⟩
    rwa [Fin.append_right,Fin.append_right]

theorem join (left : derived S b U m A) (right : derived S b U n B)
    (implies : ∀ z, A.holds z → B.holds z → C.holds z) : derived S b U (m+n+1) C := by
  obtain ⟨f,p,j,rfl⟩ := left
  obtain ⟨g,r,l,rfl⟩ := right
  let lines := Fin.append f g
  refine ⟨Fin.snoc lines C,?_,Fin.last _,Fin.snoc_last ..⟩
  intro i
  cases i using Fin.lastCases with
  | last =>
    refine Or.inr ⟨(Fin.castAdd n j).castSucc,Fin.castSucc_lt_last _,
      (Fin.natAdd m l).castSucc,Fin.castSucc_lt_last _,?_⟩
    simpa only [Fin.snoc_castSucc,Fin.snoc_last,lines,Fin.append_left,Fin.append_right]
      using implies
  | cast i =>
    rw [Fin.snoc_castSucc]
    rcases concatenate p r i with input|⟨u,hu,v,hv,ok⟩
    · exact Or.inl input
    refine Or.inr ⟨u.castSucc,by simpa,v.castSucc,by simpa,?_⟩
    rw [Fin.snoc_castSucc,Fin.snoc_castSucc]
    exact ok

theorem deduced {f : Fin n → Clause V} (proof : derivation S b U f) {z : V → Bool}
    (models : solves S b U z) (i : Fin n) : (f i).holds z := by
  induction i using WellFoundedLT.induction with
  | ind i ih =>
    rcases proof i with ⟨x,hx,ok⟩|⟨j,hj,l,hl,ok⟩
    · exact ok z fun y m => models _ ((mem_singleton.mp m).symm ▸ hx)
    exact ok z (ih j hj) (ih l hl)

end Knowing.RowSearch
