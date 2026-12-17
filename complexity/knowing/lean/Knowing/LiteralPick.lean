import Knowing.CliquePanel

/-! # A padded list of three choices in every row of a question -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev Name := ℕ × Bool

def literal (F : ThreeSATInstance) (i : ℕ) (p : Fin 3) : Name :=
  if p = 0 then (clauseLit1Var F i,clauseLit1Pol F i)
  else if p = 1 then (clauseLit2Var F i,clauseLit2Pol F i)
  else (clauseLit3Var F i,clauseLit3Pol F i)

def coherent (a b : Name) := a.1 = b.1 → a.2 = b.2
def trueAt (w : ℕ → Bool) (a : Name) := w a.1 = a.2

def agreeAt (F : ThreeSATInstance) (i j : ℕ) (p t : Fin 3) :=
  i < F.clauses.length → j < F.clauses.length → coherent (literal F i p) (literal F j t)

theorem choose_literals {n : ℕ} {F : ThreeSATInstance} (h : F.IsSatisfiable) :
    ∃ p : Fin (n+1) → Fin 3, ∀ i j, agreeAt F i.val j.val (p i) (p j) := by
  obtain ⟨w,ok⟩ := h
  let v : ℕ → Bool := fun t => if h : t < F.numVars then w ⟨t,h⟩ else false
  have one (i : ℕ) : ∃ p, i < F.clauses.length → trueAt v (literal F i p) := by
    by_cases hi : i < F.clauses.length
    · rcases ok _ (List.getElem_mem hi) with a|a|a
      · exact ⟨0,fun _ => by simpa [trueAt,literal,hi,v] using a⟩
      · exact ⟨1,fun _ => by simpa [trueAt,literal,hi,v] using a⟩
      exact ⟨2,fun _ => by simpa [trueAt,literal,hi,v] using a⟩
    exact ⟨0,fun h => False.elim (hi h)⟩
  choose p yes using one
  refine ⟨fun i => p i.val,fun i j hi hj eq => ?_⟩
  exact (yes _ hi).symm.trans ((congrArg v eq).trans (yes _ hj))

theorem use_literals {n : ℕ} {F : ThreeSATInstance} (len : F.clauses.length ≤ n)
    {p : Fin (n+1) → Fin 3} (ok : ∀ i j, agreeAt F i.val j.val (p i) (p j)) :
    F.IsSatisfiable := by
  let v : ℕ → Bool := fun b =>
    decide (∃ i, ∃ h : i < F.clauses.length,
      literal F i (p ⟨i,by omega⟩) = (b,true))
  have hit (i : ℕ) (hi : i < F.clauses.length) :
      trueAt v (literal F i (p ⟨i,by omega⟩)) := by
    let a : Fin (n+1) := ⟨i,by omega⟩
    let c := literal F i (p a)
    change v c.1 = c.2
    apply Bool.eq_iff_iff.mpr
    constructor
    · intro h
      obtain ⟨j,hj,eq⟩ := of_decide_eq_true h
      have first : c.1 = _ := (congrArg Prod.fst eq).symm
      exact (ok a ⟨j,by omega⟩ hi hj first).trans (congrArg Prod.snd eq)
    intro h
    exact decide_eq_true ⟨i,hi,Prod.ext rfl h⟩
  refine ⟨fun x => v x.val,?_⟩
  intro c hc
  obtain ⟨i,hi,rfl⟩ := List.mem_iff_getElem.mp hc
  have a := hit i hi
  unfold literal at a
  split_ifs at a
  · exact Or.inl (by simpa [trueAt,hi] using a)
  · exact Or.inr (Or.inl (by simpa [trueAt,hi] using a))
  exact Or.inr (Or.inr (by simpa [trueAt,hi] using a))

end Knowing.CliqueBits
