import Knowing.CheckRounds
import Knowing.RefutePattern

/-! # Compute one label test without enumerating all labels -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {V : Type} {e : V → Word} {r t u : V → ℕ} {T : V → Type}
    [∀ i, Code (T i)] [∀ i, Fintype (T i)]

abbrev Data (A : Type) (r t u : ℕ) :=
  (A → Masks r) × Maps r t u × Seed r t u

theorem mask_reader (m : E e r) : Readable e (fun i => Masks (r i)) :=
  bitReader.table (T:=fun i => Fin (r i)) m.finset

theorem map_reader (m : E e r) (len : E e t) (k : E e u) :
    Readable e (fun i => Maps (r i) (t i) (u i)) :=
  ((mask_reader k).table (T:=fun i => Fin (r i)) m.finset).table
    (T:=fun i => Fin (r i*t i+1)) (m.mul len).succ.finset

theorem seed_reader (m : E e r) (len : E e t) (k : E e u)
    (size : Sized e (fun i => 2^u i)) :
    Readable e (fun i => Seed (r i) (t i) (u i)) := by
  have d : Small e (fun i => Fin (r i*t i+1)) := (m.mul len).succ.finset
  exact bitReader.table (d.pair (k.masks size))

theorem all_reader (keys : Small e T) (m : E e r) (len : E e t) (k : E e u)
    (size : Sized e (fun i => 2^u i)) :
    Readable e (fun i => Data (T i) (r i) (t i) (u i)) :=
  ((mask_reader m).table keys).pair ((map_reader m len k).pair (seed_reader m len k size))

theorem support_cost {y : ∀ i, Masks (r i)} (m : E e r) (label : E e y) :
    E e (fun i => support (y i)) := by
  let A := fun i => (univ : Finset (Fin (r i)))
  exact m.finset.filter (p:=fun i a => y i a = true) ((label.over A).apply (item e A)).test

theorem column_cost (m : E e r) (len : E e t) (k : E e u)
    {c : ∀ i, Maps (r i) (t i) (u i)} {x : ∀ i, Seed (r i) (t i) (u i)}
    {y : ∀ i, Masks (r i)} (maps : E e c) (word : E e x) (label : E e y) :
    E e (fun i => column (c i) (x i) (y i)) := by
  let A := fun i => (univ : Finset (Fin (r i*t i+1)))
  have j := item e A
  have hash := (k.over A).label ((maps.over A).apply j) ((support_cost m label).over A)
  exact (m.mul len).succ.finset.parity (f:=fun i j => x i (j,coordinate (c i j) (y i)))
    ((word.over A).apply (j.pair hash))

variable {U : V → Type} [∀ i, Code (U i)] [∀ i, Fintype (U i)]
    {v : ∀ i, Finset (U i) → Bool} {f : ∀ i, Finset (U i) → Finset (T i)}

theorem single_query (s : Small e U) (valid : Point e v) (read : Point e f)
    (m : E e r) (len : E e t) (k : E e u)
    {a : ∀ i, Data (T i) (r i) (t i) (u i)} (h : E e a) :
    NPTest e (fun i => ∃ w, v i w = true ∧
      column (a i).2.1 (a i).2.2 (Hash.value (a i).1 (f i w)) = true) := by
  let W := fun i => Finset (U i)
  have w := inner e W
  have good := (valid.up W).eval w
  have label := (m.up W).label (h.fst.up W) ((read.up W).eval w)
  have test := column_cost (m.up W) (len.up W) (k.up W) (h.snd.fst.up W) (h.snd.snd.up W) label
  exact s.guess (f:=fun i w => v i w = true ∧
    column (a i).2.1 (a i).2.2 (Hash.value (a i).1 (f i w)) = true) (good.test.and test.test)

end Knowing.RoundProof
