import Knowing.BinaryMul

/-!
# Sum signed entries of a printed table

The total length of the entries bounds the length of every partial
sum. The sign and the encoding overhead are included.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset

theorem sum_length (l : List ℤ) : (put l.sum).length ≤ (pack l).length + 7 := by
  induction l with
  | nil => rw [List.sum_nil,int_length]; exact Nat.le_refl 7
  | cons a l ih =>
    rw [List.sum_cons,int_length,pack_cons,int_length]
    rw [int_length] at ih
    have h := Binary.width_add a l.sum
    omega

variable {I : Type} {e : I → Word}

theorem Rows.sum {l : I → List ℤ} (h : Rows e l) : E e (fun i => (l i).sum) := by
  let n := fun i => (l i).length
  let z := fun i j => ((l i).drop j).sum
  let prev := fun x : Σ i, Fin (n i) => z x.1 (x.2.val+1)
  have start : E e (fun i => z i (n i)) :=
    (fixed (0:ℤ)).congr fun _ => by simp [z,n]
  have step : E (given (indexed e n) prev) (fun x => z x.1 x.2.val) := by
    apply ((h.entry.more prev).zadd (state _ prev)).congr
    intro x
    dsimp only [z,prev]
    rw [List.drop_eq_getElem_cons x.2.isLt,List.sum_cons]
    rfl
  apply backward z h.size start step (h.write.length.bound.add (constSized 7))
  intro i j _
  have le : (pack ((l i).drop j)).length ≤ (pack (l i)).length := by
    have eq := pack_append ((l i).take j) ((l i).drop j)
    rw [List.take_append_drop] at eq
    rw [eq,List.length_append]
    omega
  exact (sum_length _).trans (Nat.add_le_add_right le _)

theorem E.zsum {T : I → Type} [∀ i, Code (T i)] {s : ∀ i, Finset (T i)}
    (h : E e s) {f : ∀ i, T i → ℤ} (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => ∑ a ∈ s i, f i a) := by
  classical
  let u := fun (x : Σ i, Fin (Fast.ordered (s i)).length) =>
    (⟨x.1,⟨_,mem_ordered.mp (List.get_mem _ x.2)⟩⟩ : Σ i, ↥(s i))
  have b := h.ordered.map (f:=f) (k.pull u (((outer _ _).pair h.ordered.entry).write))
  apply b.sum.congr
  intro i
  have eq : (Fast.ordered (s i)).toFinset = s i := by ext; simp
  simpa only [eq] using (List.sum_toFinset (f i) (ordered_nodup (s i))).symm

end Knowing.Fast
