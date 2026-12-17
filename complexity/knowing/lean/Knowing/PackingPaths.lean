import Knowing.PackingGuard

/-! # Taking a transition and testing the table at the chosen support -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {n d : ℕ}

def falls (z : Chain d → Bool) (s : Addr d → Bool) :=
  (∀ g, z (g,0) = true) ∧ (∀ g, z (g,Fin.last d) = false) ∧
  ∀ a : Addr d, z (a.1,a.2.castSucc) = false ∨ z (a.1,a.2.succ) = true ∨ s a = true

def activates (s : Addr d → Bool) (y : Data d → Bool) :=
  ∀ g : Fin 3, ∀ i j, s ((g,false),i) = false ∨ s ((g,true),j) = false ∨ y (i,j) = true

def safe (x : Bits d) (y : Data d → Bool) :=
  ∀ p, x p = true → y p.1 = false ∨ y p.2.1 = false ∨ y p.2.2 = false

def runs (q : Questions d) (x : Bits d) (y : Data d → Bool) (z : Chain d → Bool)
    (s : Addr d → Bool) (v : Addr d → Values n) :=
  falls z s ∧ activates s y ∧ safe x y ∧ ∀ a, certified (s a) (v a) (q a)

theorem runs_iff (w : Wire d n → Bool) (q : Questions d) (x : Bits d) :
    models w (board n q x) ↔ runs q x (w ∘ data n) (w ∘ step n)
      (w ∘ sel n) (fun a t => w (atom a t)) := by
  have paths_iff : models w (paths d n) ↔ falls (w ∘ step n) (w ∘ sel n) := by
    simp only [paths,models,forall_mem_union,forall_mem_image,mem_univ,true_implies,it,or_self,
      transition,holds,and_assoc]
    rfl
  have links_iff : models w (links d n) ↔ activates (w ∘ sel n) (w ∘ data n) := by
    simp only [models,links,forall_mem_image,mem_univ,true_implies,Prod.forall,forcePair,holds]
    rfl
  have table_iff : models w (store n x) ↔ safe x (w ∘ data n) := by
    simp only [models,store,forall_mem_image,mem_filter,mem_univ,true_and,forbid,holds]
    rfl
  have local_iff : models w (univ.biUnion (fun a => localRows n a (q a))) ↔
      ∀ a, certified (w (sel n a)) (fun t => w (atom a t)) (q a) := by
    constructor
    · intro h a
      exact (guarded _ _ _).mp fun _ hc => h _ (mem_biUnion.mpr ⟨a,mem_univ _,hc⟩)
    intro h c hc
    obtain ⟨a,_,ha⟩ := mem_biUnion.mp hc
    exact (guarded _ _ _).mpr (h a) c ha
  have join (s t : CNF (Wire d n)) : models w (s ∪ t) ↔ models w s ∧ models w t :=
    forall_mem_union
  rw [board,join,join,join,paths_iff,links_iff,table_iff,local_iff,and_assoc,and_assoc]
  rfl

theorem falls.some {z : Chain d → Bool} {s : Addr d → Bool} (h : falls z s) (g : Digit) :
    ∃ i, s (g,i) = true := by
  by_contra! none
  have pos (k : Fin (d+1)) : z (g,k) = true := by
    induction k using Fin.induction with
    | zero => exact h.1 _
    | succ i ih =>
      rcases h.2.2 (g,i) with off|on'|selected
      · exact False.elim (Bool.noConfusion (ih.symm.trans off))
      · exact on'
      exact False.elim (none i selected)
  exact Bool.noConfusion ((pos _).symm.trans (h.2.1 g))

def exactBits (c : Choice d) (a : Addr d) := decide (c a.1 = a.2)
def beforeDigit (c : Choice d) (a : Chain d) := decide (a.2.val ≤ (c a.1).val)

theorem transition_ok (c : Choice d) : falls (beforeDigit c) (exactBits c) := by
  refine ⟨fun g => by simp [beforeDigit],fun g => by simp [beforeDigit],fun a => ?_⟩
  simp only [beforeDigit,exactBits,Fin.val_castSucc,Fin.val_succ,decide_eq_true_eq,decide_eq_false_iff_not]
  omega

end Knowing.SATBits
