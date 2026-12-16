import Knowing.ChunkReader

/-! # Polynomial time with variable-width rows -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

def pack {A : Type} [Code A] (l : List A) := encodeBitChunks (l.map put)

theorem packed_inj {A : Type} [Code A] : Function.Injective (pack (A:=A)) := by
  intro x y eq
  exact List.map_injective_iff.mpr Code.inj (encodeBitChunks_injective eq)

@[simp] theorem pack_nil {A : Type} [Code A] : pack ([] : List A) = [] := rfl

@[simp] theorem pack_append {A : Type} [Code A] (u v : List A) :
    pack (u ++ v) = pack u ++ pack v := by simp [pack]

theorem pack_flat {A : Type} [Code A] (l : List (List A)) :
    (l.map pack).flatten = pack l.flatten := by
  induction l with
  | nil => rfl
  | cons _ _ ih => simp [ih]

variable {I J : Type} {e : I → Word} {d : J → Word} {A : I → Type} [∀ i, Code (A i)]
  {B : I → Type} [∀ i, Code (B i)] {n : I → ℕ}

def Rows (e : I → Word) {T : I → Type} [∀ i, Code (T i)] (l : ∀ i, List (T i)) :=
  E e (fun i => pack (l i))

variable {l u : ∀ i, List (A i)}

theorem Rows.write (h : Rows e l) : E e (fun i => pack (l i)) := h

theorem Rows.pull (h : Rows e l) (f : J → I) (g : E d (fun x => e (f x))) :
    Rows d (fun x => l (f x)) := h.write.pull f g

theorem Rows.size (h : Rows e l) : E e (fun i => (l i).length) :=
  (array_size (w:=fun i => (l i).map put) h).congr (fun _ => List.length_map _)

theorem Rows.get (h : Rows e l) (j : E e n) (le : ∀ i, n i < (l i).length) :
    E e (fun i => (l i)[n i]'(le i)) := by
  have r := read_array (w:=fun i => (l i).map put) h j (by simpa)
  apply r.transport
  intro i
  change ((l i).map put).getD (n i) [] = _
  simp [List.getD_eq_getElem?_getD,le i]

theorem Rows.entry (h : Rows e l) :
    E (indexed e (fun i => (l i).length)) (fun x => (l x.1).get x.2) :=
  (h.pull _ (outer _ _)).get (atIndex _ _).val (fun j => j.2.isLt)

theorem Rows.append (h : Rows e l) (g : Rows e u) : Rows e (fun i => l i ++ u i) :=
  (h.write.concat g.write).congr (fun _ => (pack_append _ _).symm)

theorem nil : Rows e (fun i => ([] : List (A i))) := fixed ([] : Word)

theorem E.singleton {a : ∀ i, A i} (h : E e a) : Rows e (fun i => [a i]) := by
  obtain ⟨v,hf,ef⟩ := h
  obtain ⟨M⟩ := ((hf.prodMk (constP ([] : List Word))).comp
    computableInPolyTime_bitChunks_cons)
  refine ⟨fun w => encodeBitChunks [v w],⟨{ M with outputsFun := fun i => M.outputsFun i }⟩,?_⟩
  intro i
  change encodeBitChunks [v (e i)] = _
  rw [ef]
  rfl

theorem tab {f : ∀ i, Fin (n i) → A i} (h : E e n)
    (g : E (indexed e n) (fun x => f x.1 x.2)) : Rows e (fun i => List.ofFn (f i)) := by
  apply (chunks (f:=fun i j => put (f i j)) h g.write).congr
  intro i
  simp [pack,List.map_ofFn,Function.comp_def]

theorem of_entries (len : E e (fun i => (l i).length))
    (cells : E (indexed e (fun i => (l i).length)) (fun x => (l x.1).get x.2)) :
    Rows e l := by
  have h := tab (f:=fun i => (l i).get) len cells
  simpa only [List.ofFn_get] using h

theorem Rows.map (h : Rows e l) {f : ∀ i, A i → B i}
    (g : E (indexed e (fun i => (l i).length)) (fun x => f x.1 ((l x.1).get x.2))) :
    Rows e (fun i => (l i).map (f i)) := by
  have t := tab (f:=fun i j => f i ((l i).get j)) h.size g
  have eq (i : I) : List.ofFn (fun j => f i ((l i).get j)) = (l i).map (f i) := by
    simpa only [List.map_ofFn,Function.comp_def] using
      congrArg (List.map (f i)) (List.ofFn_get (l i))
  simpa only [eq] using t

theorem tabFlat {f : ∀ i, Fin (n i) → List (A i)} (h : E e n)
    (g : Rows (indexed e n) (fun x => f x.1 x.2)) :
    Rows e (fun i => (List.ofFn (f i)).flatten) := by
  apply (flat (f:=fun i j => pack (f i j)) h g.write).congr
  intro i
  simpa only [List.map_ofFn,Function.comp_def] using pack_flat (List.ofFn (f i))

theorem Rows.flatMap (h : Rows e l) {f : ∀ i, A i → List (B i)}
    (g : Rows (indexed e (fun i => (l i).length)) (fun x => f x.1 ((l x.1).get x.2))) :
    Rows e (fun i => (l i).flatMap (f i)) := by
  have t := tabFlat (f:=fun i j => f i ((l i).get j)) h.size g
  have eq (i : I) : List.ofFn (fun j => f i ((l i).get j)) = (l i).map (f i) := by
    simpa only [List.map_ofFn,Function.comp_def] using
      congrArg (List.map (f i)) (List.ofFn_get (l i))
  simpa only [eq,List.flatMap_def] using t

end Knowing.Fast
