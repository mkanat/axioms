import Knowing.Lexicographic
import Mathlib.Data.Finset.Sort

/-! # The canonical tape of a finite set

Insert one code at a time. A pair of filters puts it in place
and removes any earlier copy of it. The total space claim uses
the original number of entries and the original tape length.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

theorem pack_cons {A : Type} [Code A] (a : A) (l : List A) :
    (pack (a::l)).length = 2*(put a).length + 2 + (pack l).length :=
  length_encodeBitChunks_cons _ _

theorem pack_le {A : Type} [Code A] (l : List A) (m : ℕ)
    (h : ∀ x ∈ l, (put x).length ≤ m) :
    (pack l).length ≤ l.length * (2*m+2) := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have u := h a (List.mem_cons_self ..)
    have v := ih fun x hx => h x (List.mem_cons_of_mem _ hx)
    rw [pack_cons,List.length_cons,add_mul,one_mul]
    omega

theorem cell_le {A : Type} [Code A] (l : List A) {a : A} (mem : a ∈ l) :
    (put a).length ≤ (pack l).length := by
  induction l with
  | nil => contradiction
  | cons x l ih =>
    rw [pack_cons]
    rcases List.mem_cons.mp mem with rfl | h
    · omega
    have := ih h
    omega

private def place (x : Word) (l : List Word) : List Word :=
  l.filter (fun w => decide (w < x)) ++ (x::l.filter (fun w => decide (x < w)))

private theorem insert_sorted (x : Word) (s : Finset Word) :
    place x s.sort = (insert x s).sort := by
  have eq : (place x s.sort).toFinset = insert x s := by
    ext y
    simp only [List.mem_toFinset,place,List.mem_append,List.mem_filter,
      Finset.mem_sort,decide_eq_true_eq,List.mem_cons,Finset.mem_insert]
    rcases lt_trichotomy y x with h|h|h <;> grind
  have p := s.sortedLT_sort.pairwise
  have ordered : (place x s.sort).SortedLT := by
    rw [List.sortedLT_iff_pairwise,place,List.pairwise_append,List.pairwise_cons]
    refine ⟨p.filter _,⟨fun a ha => of_decide_eq_true (List.mem_filter.mp ha).2,p.filter _⟩,?_⟩
    intro a ha b hb
    have lo : a < x := of_decide_eq_true (List.mem_filter.mp ha).2
    rcases List.mem_cons.mp hb with rfl | hb
    · exact lo
    exact lo.trans (of_decide_eq_true (List.mem_filter.mp hb).2)
  rw [← eq]
  exact ((List.toFinset_sort _ ordered.nodup).mpr ordered.sortedLE.pairwise).symm

variable {I : Type} {e : I → Word} {x : I → Word} {l : I → List Word}

private theorem placeP (a : E e x) (b : Rows e l) :
    Rows e (fun i => place (x i) (l i)) := by
  have lo := b.filter (P:=fun i w => decide (w < x i))
    ((b.entry.lex (a.ix _)).iff fun _ => by simp)
  have hi := b.filter (P:=fun i w => decide (x i < w))
    (((a.ix _).lex b.entry).iff fun _ => by simp)
  exact lo.append (a.singleton.append hi)

theorem normalize (h : Rows e l) :
    Rows e (fun i => (l i).toFinset.sort) := by
  let z := fun i j => ((l i).take j).toFinset.sort
  let f := fun i j => pack (z i j)
  let n := fun i => (l i).length
  have cur : Rows (current e n f) (fun y => z y.1 y.2.val) :=
    state (indexed e n) (fun y => f y.1 y.2.val)
  have step : E (current e n f) (fun y => f y.1 (y.2.val+1)) := by
    have p := placeP (h.entry.more (fun y => f y.1 y.2.val)) cur
    refine p.write.congr ?_
    intro y
    have le : y.2.val < (l y.1).length := y.2.isLt
    dsimp only [f,z]
    rw [List.take_succ_eq_append_getElem le,insert_sorted,List.toFinset_append]
    simp
  let m := fun i => (pack (l i)).length
  have u : E e m := h.write.length
  have b : Sized e (fun i => n i * (2*m i+2)) :=
    (h.size.mul (((fixed 2).mul u).add (fixed 2))).bound
  obtain ⟨p,hp⟩ := b
  have bound (i : I) (j : ℕ) (hj : j ≤ n i) : (f i j).length ≤ p.eval (e i).length := by
    have le : (z i j).length ≤ n i := by
      rw [show z i j = _ from rfl,Finset.length_sort]
      exact (List.toFinset_card_le _).trans ((List.length_take_le _ _).trans hj)
    refine (pack_le (z i j) (m i) ?_).trans ((Nat.mul_le_mul_right _ le).trans (hp i))
    intro a ha
    exact cell_le _ (List.mem_of_mem_take (List.mem_toFinset.mp ((Finset.mem_sort _).mp ha)))
  have start : E e (fun i => f i 0) := (fixed ([] : Word)).congr (by simp [f,z])
  exact (loop (z:=f) h.size start step p bound).congr fun i => by simp [f,z]

end Knowing.Fast
