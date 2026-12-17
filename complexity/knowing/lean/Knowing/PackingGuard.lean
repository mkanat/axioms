import Knowing.PackingBoard

/-! # What can be certified by one selected copy -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {n d : ℕ} {a : Addr d} {q : Word}

abbrev Values (n : ℕ) := Value n → Bool

def litVal (v : Values n) {k : ℕ} (l : ThreeSATLiteral k) :=
  v (cap n l.1.val,l.2) = true

def certified (s : Bool) (v : Values n) (q : Word) : Prop :=
  (s = true → Tape.formula.valid q = true) ∧
  (∀ i, s = false ∨ v (i,false) = false ∨ v (i,true) = false) ∧
  ∀ c ∈ (read q).clauses, litVal v c.1 ∨ litVal v c.2.1 ∨ litVal v c.2.2

theorem guarded (w : Wire d n → Bool) (a : Addr d) (q : Word) :
    models w (localRows n a q) ↔
      certified (w (sel n a)) (fun t => w (atom a t)) q := by
  have fact : models w (guard n a q) ↔
      (w (sel n a) = true → Tape.formula.valid q = true) := by
    cases h : Tape.formula.valid q <;> simp [guard,h,models,unit]
  unfold models at fact
  simp only [models,localRows,forall_mem_union,forall_mem_image,mem_univ,true_implies,
    List.mem_toFinset,List.forall_mem_map,fact,and_assoc]
  rfl

theorem certified.yes {v : Values n} (h : certified true v q) : FormulaSAT.sat q = true := by
  obtain ⟨valid,consistent,all⟩ := h
  let assign := fun i : Fin (read q).numVars => v (cap n i.val,true)
  have force (l : ThreeSATLiteral (read q).numVars) (ok : litVal v l) : assign l.1 = l.2 := by
    rcases l with ⟨j,_|_⟩
    · have xor := consistent (cap n j.val)
      change v (cap n j.val,false) = true at ok
      simpa [ok] using xor
    exact ok
  refine (yes_iff _).mpr ⟨⟨assign,fun c hc => ?_⟩,valid rfl⟩
  rcases all c hc with one|two|three
  · exact Or.inl (force _ one)
  · exact Or.inr (Or.inl (force _ two))
  exact Or.inr (Or.inr (force _ three))

theorem supply_values {s : Bool} (le : q.length ≤ n)
    (h : s = true → FormulaSAT.sat q = true) :
    ∃ v : Values n, certified s v q := by
  cases s with
  | false => exact ⟨fun _ => true,by simp [certified,litVal]⟩
  | true =>
    obtain ⟨⟨w,good⟩,ok⟩ := (yes_iff _).mp (h rfl)
    let A := Fin (read q).numVars
    let slot := fun i : A => cap n i.val
    have ident (i : A) : (slot i).val = i.val :=
      min_eq_left (i.isLt.le.trans (fits le ok))
    have unique : Function.Injective slot := by
      intro i j e
      exact Fin.ext ((ident i).symm.trans ((congrArg Fin.val e).trans (ident j)))
    let g : Fin (n+1) → Bool := Function.extend slot w (fun _ => false)
    let v : Values n := fun t => decide (g t.1 = t.2)
    have value (l : ThreeSATLiteral (read q).numVars) (h : w l.1 = l.2) :
        litVal v l := by
      change decide (g (slot l.1) = l.2) = true
      exact decide_eq_true ((unique.extend_apply w _ _).trans h)
    refine ⟨v,fun _ => ok,fun i => ?_,fun c hc => ?_⟩
    · cases eq : g i <;> simp [v,eq]
    rcases good c hc with left|mid|right
    · exact Or.inl (value _ left)
    · exact Or.inr (Or.inl (value _ mid))
    exact Or.inr (Or.inr (value _ right))

end Knowing.SATBits
