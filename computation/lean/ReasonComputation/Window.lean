import ReasonComputation.Controller
import Mathlib.Computability.TuringMachine.ToPartrec

/-! Bounded work on stack prefixes. An entire statement can be evaluated
on finite windows, then the unread suffixes can be copied verbatim. -/
noncomputable section
namespace ReasonComputation
open Turing Turing.PartrecToTM2
open Function (update)

abbrev Program := ToPartrec.Code
abbrev Instr := TM2.Stmt (fun _ : K' => Γ') Λ' (Option Γ')
abbrev Source := TM2.Cfg (fun _ : K' => Γ') Λ' (Option Γ')
abbrev Words := K' → List Γ'
def table (c : Program) := codeSupp c Cont'.halt

def cost : Instr → ℕ
  | .push _ _ q | .pop _ _ q | .peek _ _ q => cost q + 1
  | .load _ q => cost q
  | .branch _ p q => max (cost p) (cost q)
  | .goto _ | .halt => 0

def join (a b : Words) : Words := fun k => a k ++ b k
def restore (x : Source) (b : Words) : Source := ⟨x.l,x.var,join x.stk b⟩

theorem join_update (a b : Words) (k : K') (u : List Γ') :
    update (join a b) k (u ++ b k) = join (update a k u) b := by
  funext j
  by_cases e : j = k <;> simp [join,e]

theorem window (q : Instr) (v : Option Γ') (a b : Words)
    (enough : ∀ k, b k ≠ [] → cost q ≤ (a k).length) :
    TM2.stepAux q v (join a b) = restore (TM2.stepAux q v a) b := by
  induction q generalizing a v with
  | halt | goto => rfl
  | load f q ih => exact ih _ _ enough
  | branch f p q ih jh =>
    simp only [cost] at enough
    cases eq : f v
    · simp only [TM2.stepAux,eq,Bool.cond_false]
      exact jh _ _ (fun k h => (max_le_iff.mp (enough k h)).2)
    · simp only [TM2.stepAux,eq,Bool.cond_true]
      exact ih _ _ (fun k h => (max_le_iff.mp (enough k h)).1)
  | push k f q ih =>
    simp only [cost] at enough
    rw [TM2.stepAux,TM2.stepAux,show f v :: join a b k = (f v :: a k) ++ b k from rfl,
      join_update]
    apply ih
    intro j h
    have r := enough j h
    by_cases e : j = k
    · subst j; simp; omega
    · simp only [update,e,↓reduceDIte]; omega
  | peek k f q ih =>
    simp only [cost] at enough
    have top : (join a b k).head? = (a k).head? := by
      by_cases h : b k = []
      · simp [join,h]
      have r := enough k h
      unfold join
      cases eq : a k with
      | nil => simp [eq] at r
      | cons => rfl
    rw [TM2.stepAux,TM2.stepAux,top]
    exact ih _ _ (fun j h => Nat.le_of_succ_le (enough j h))
  | pop k f q ih =>
    simp only [cost] at enough
    have pair : (join a b k).head? = (a k).head? ∧ (join a b k).tail = (a k).tail ++ b k := by
      by_cases h : b k = []
      · simp [join,h]
      have r := enough k h
      unfold join
      cases eq : a k with
      | nil => simp [eq] at r
      | cons => exact ⟨rfl,rfl⟩
    rw [TM2.stepAux,TM2.stepAux,pair.1,pair.2,join_update]
    apply ih
    intro j h
    have r := enough j h
    by_cases e : j = k
    · subst j; simp; omega
    · simp only [update,e,↓reduceDIte]; omega

theorem growth (q : Instr) (v : Option Γ') (a : Words) (k : K') :
    ((TM2.stepAux q v a).stk k).length ≤ (a k).length + cost q := by
  induction q generalizing a v with
  | halt | goto => exact le_rfl
  | load _ _ ih => exact ih _ _
  | branch f p q ih jh =>
    cases eq : f v <;> simp only [TM2.stepAux,eq,Bool.cond_false,Bool.cond_true,cost]
    · exact (jh _ _).trans (Nat.add_le_add_left (le_max_right ..) _)
    · exact (ih _ _).trans (Nat.add_le_add_left (le_max_left ..) _)
  | peek _ f q ih =>
    rw [TM2.stepAux,cost]
    exact (ih _ _).trans (by omega)
  | push j f q ih =>
    rw [TM2.stepAux,cost]
    apply (ih _ _).trans
    by_cases e : k = j
    · subst k; simp; omega
    · simp only [update,e,↓reduceDIte]; omega
  | pop j f q ih =>
    rw [TM2.stepAux,cost]
    apply (ih _ _).trans
    by_cases e : k = j
    · subst k; simp; omega
    · simp only [update,e,↓reduceDIte]; omega

/-- One number works for every stack, location and input of this table. -/
theorem bounded (c : Program) :
    ∃ n : ℕ, ∀ l ∈ table c, ∀ v : Option Γ', ∀ s : Words,
      let a : Words := fun k => (s k).take n
      let b : Words := fun k => (s k).drop n
      let y := TM2.stepAux (tr l) v a
      TM2.stepAux (tr l) v s = restore y b ∧ ∀ k, (y.stk k).length ≤ 2*n := by
  let n := (table c).sup fun l => cost (tr l)
  refine ⟨n,?_⟩
  intro l hl v s a b y
  have h : cost (tr l) ≤ n := Finset.le_sup (f := fun l => cost (tr l)) hl
  constructor
  · have eq : join a b = s := by funext k; simp [a,b,join]
    refine congrArg (TM2.stepAux (tr l) v) eq.symm |>.trans (window _ _ _ _ ?_)
    intro k m
    have len : n ≤ (s k).length := le_of_not_ge fun u => m (List.drop_eq_nil_of_le u)
    simp [a,min_eq_left len,h]
  · intro k
    apply (growth (tr l) v a k).trans
    simp only [a,List.length_take]
    omega

end ReasonComputation
