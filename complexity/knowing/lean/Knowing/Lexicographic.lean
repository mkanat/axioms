import Knowing.ArrayLogic

/-! # Comparing the binary codes that order a finite list -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

private theorem step (x y : Word) (j : ℕ) :
    x.drop j < y.drop j ↔ j < y.length ∧
      (x.length ≤ j ∨ x.getD j false ≠ true ∧ y.getD j false = true ∨
        x.getD j false = y.getD j false ∧ x.drop (j+1) < y.drop (j+1)) := by
  by_cases hy : j < y.length
  · rw [List.drop_eq_getElem_cons hy]
    by_cases hx : j < x.length
    · rw [List.drop_eq_getElem_cons hx,List.cons_lt_cons_iff]
      simp only [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hx,
        List.getElem?_eq_getElem hy,Option.getD_some,hy,true_and,
        Nat.not_le.mpr hx,false_or]
      cases x[j] <;> cases y[j] <;> simp
    have a := Nat.le_of_not_gt hx
    simp only [List.drop_eq_nil_of_le a,List.nil_lt_cons,a,hy,true_or,and_self]
  simp [List.drop_eq_nil_of_le (Nat.le_of_not_gt hy),hy]

variable {I : Type} {e : I → Word} {u v : I → Word}

theorem E.lex (h : E e u) (g : E e v) : Test e (fun i => u i < v i) := by
  let n := fun i => (v i).length
  let z := fun i t => decide ((u i).drop (n i - t) < (v i).drop (n i - t))
  have start : E e (fun i => z i 0) := by
    exact (fixed false).congr (fun i => by simp [z,n])
  have next : E (given (indexed e n) (fun x => z x.1 x.2.val))
      (fun x => z x.1 (x.2.val+1)) := by
    let s := indexed e n
    let st := fun x : Σ i, Fin (n i) => z x.1 x.2.val
    have a := (h.ix n).more st
    have b := (g.ix n).more st
    have j := b.length.sub ((atIndex e n).val.more st).succ
    have x := a.bit j
    have y := b.bit j
    have eq := (x.eq y).and (state s st).test
    have out := (j.lt b.length).and ((a.length.le j).or ((x.test.not.and y.test).or eq))
    refine (out.iff (q:=fun t => (u t.1).drop (n t.1 - (t.2.val+1)) <
      (v t.1).drop (n t.1 - (t.2.val+1))) ?_).decide
    intro t
    have hj := t.2.isLt
    have hv : n t.1 - t.2.val = n t.1 - (t.2.val+1) + 1 := by omega
    rw [step]
    simp only [st,z,decide_eq_true_eq,hv,n]
  have H := run z g.length start next (fixed (e:=e) (1:ℕ)).bound (by intros; exact le_rfl)
  exact H.test.iff (fun i => by simp [z,n])

end Knowing.Fast
