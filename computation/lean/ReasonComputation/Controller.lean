import ReasonComputation.Stack

/-! Statements are finite. Only a jump starts another statement.
The Observer's four references identify existing individuals. The machine
never receives a list of the letters stored on a stack. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace.Paper.Display Turing Turing.PartrecToTM2
open Function (update)

abbrev Instr := TM2.Stmt (fun _ : K' => Letter) Λ' (Option Letter)
abbrev Source := TM2.Cfg (fun _ : K' => Letter) Λ' (Option Letter)
abbrev Words := K' → List Letter
abbrev Pointers := K' → ℝ

structure State where
  pc : Option Λ'
  localStore : Option Letter
  ptr : Pointers

def refs (w : Words) : Pointers := fun k => code (w k)
def encode (c : Source) : State := ⟨c.l,c.var,refs c.stk⟩
def Fits (d : Board) (w : Words) := Ready d ∧ ∀ k, Stored d (w k)

def Block : Instr → Board → Option Letter → Pointers → Board → State → Prop
  | .push k f q, d, v, s, e, z =>
    ∃ g y, Push d (s k) (f v) g y ∧ Block q g v (update s k y) e z
  | .peek k f q, d, v, s, e, z => Block q d (f v (top d (s k))) s e z
  | .pop k f q, d, v, s, e, z =>
    ∃ y, Pop d (s k) y ∧ Block q d (f v (top d (s k))) (update s k y) e z
  | .load f q, d, v, s, e, z => Block q d (f v) s e z
  | .branch f p q, d, v, s, e, z => if f v then Block p d v s e z else Block q d v s e z
  | .goto f, d, v, s, e, z => e = d ∧ z = ⟨some (f v),v,s⟩
  | .halt, d, v, s, e, z => e = d ∧ z = ⟨none,v,s⟩

variable {d e : Board} {w : Words}

theorem update_refs (w : Words) (k : K') (x : List Letter) :
    refs (update w k x) = update (refs w) k (code x) := by
  funext j
  by_cases h : j = k <;> simp [refs,h]

theorem replace (s : Fits d w) (h : History d e) (k : K') {x : List Letter} (t : Stored e x) :
    Fits e (update w k x) := by
  refine ⟨retain h s.1,fun j => ?_⟩
  by_cases eq : j = k
  · simpa [eq] using t
  · simpa [eq] using (s.2 j).keep h

/-- Progress and correctness for *all* choices of placements. -/
theorem block (q : Instr) (v : Option Letter) (s : Fits d w) :
    (∃ e z, Block q d v (refs w) e z) ∧
    ∀ e z, Block q d v (refs w) e z →
      History d e ∧ Fits e (TM2.stepAux q v w).stk ∧ z = encode (TM2.stepAux q v w) := by
  induction q generalizing d w v with
  | halt | goto =>
    simp only [Block,TM2.stepAux]
    exact ⟨⟨_,_,rfl,rfl⟩,by rintro _ _ ⟨rfl,rfl⟩; exact ⟨.start,s,rfl⟩⟩
  | load f q ih => exact ih (f v) s
  | branch f p q hp hq =>
    cases hv : f v
    · simpa only [Block,TM2.stepAux,hv,Bool.false_eq_true,ite_false,Bool.cond_false] using hq v s
    · simpa only [Block,TM2.stepAux,hv,ite_true,Bool.cond_true] using hp v s
  | peek k f q ih =>
    simp only [Block,TM2.stepAux,show refs w k = code (w k) from rfl,top_correct s.1 (s.2 k)]
    exact ih _ s
  | pop k f q ih =>
    have t := replace s History.start k (s.2 k).tail
    simp only [Block,TM2.stepAux,show refs w k = code (w k) from rfl,top_correct s.1 (s.2 k),
      pop_correct s.1 (s.2 k),exists_eq_left,← update_refs]
    exact ih _ t
  | push k f q ih =>
    simp only [Block,TM2.stepAux]
    constructor
    · obtain ⟨g,h⟩ := push_exists s.1 (s.2 k) (f v)
      obtain ⟨e,z,b⟩ := (ih v (replace s h.1 k (push_correct (s.2 k) h).2)).1
      exact ⟨e,z,g,_,h,by rw [← update_refs]; exact b⟩
    · rintro e z ⟨g,y,h,b⟩
      obtain ⟨eq,t⟩ := push_correct (s.2 k) h
      rw [eq,← update_refs] at b
      obtain ⟨l,u,m⟩ := (ih v (replace s h.1 k t)).2 e z b
      exact ⟨h.1.thenDo l,u,m⟩

end ReasonComputation
