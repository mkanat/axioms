import Knowing.Volume
import Knowing.Numbering

/-!
# A forbidden answer determined by the feature table

Set aside the first d positions of the Walsh table for identity rows.
A discarded real row need never be consulted. The argument is uniform
in all other entries, including constant or repeated features.
-/

noncomputable section
namespace Knowing.Table
open Matrix Finset Batch
open scoped Classical

abbrev Position (d : ℕ) := Masks (arity d)
abbrev Features (d : ℕ) := Position d → Fin d → Bool

variable {d : ℕ}

def slot (j : Fin d) : Position d :=
  Fast.orderAll _ ⟨j.val,j.isLt.trans (space d)⟩

theorem slot_inj : Function.Injective (slot (d:=d)) := by
  intro i j h
  exact Fin.ext (congrArg (@Fin.val (Fintype.card (Position d))) ((Fast.orderAll _).injective h))

def reserved (d : ℕ) : Finset (Position d) := univ.image slot

theorem reserved_size (d : ℕ) : (reserved d).card = d := by
  rw [reserved,card_image_of_injective _ slot_inj,card_univ,Fintype.card_fin]

def rows (U : Features d) (i : Position d) (j : Fin d) : ℤ :=
  if i ∈ reserved d then (if i = slot j then 1 else 0) else (if U i j then 1 else 0)

theorem entries (U : Features d) (i : Position d) (j : Fin d) :
    (rows U i j).natAbs ≤ 1 := by
  unfold rows
  split <;> split <;> decide

theorem marked (U : Features d) (j k : Fin d) :
    lift (rows U) (slot j) k = if j = k then 1 else 0 := by
  have r : slot j ∈ reserved d := mem_image_of_mem _ (mem_univ _)
  simp [lift,rows,r,slot_inj.eq_iff]

theorem identity (U : Features d) :
    moment (lift (rows U)) (reserved d) = 1 := by
  ext j k
  rw [moment_apply,reserved,sum_image slot_inj.injOn]
  simp [marked,Matrix.one_apply,eq_comm]

theorem positive {I J : Type} [Fintype J] {V : I → J → ℤ} {s : Finset I}
    (p : (moment (lift V) s).PosDef) : 0 < volume V s := by
  rw [← Int.cast_lt (R:=ℝ),cast_volume,Int.cast_zero]
  exact p.det_pos

theorem start (U : Features d) : 0 < volume (rows U) univ := by
  have e : moment (lift (rows U)) univ = 1 +
      moment (lift (rows U)) (univ \ reserved d) := by
    rw [← identity U,moment,moment,moment,← sum_union (disjoint_left.mpr (fun i hi h => (mem_sdiff.mp h).2 hi))]
    simp
  apply positive
  rw [e]
  exact Matrix.PosDef.one.add_posSemidef (moment_psd ..)

def retained (U : Features d) := rest (rows U) (reserved d)

theorem ends (U : Features d) :
    0 < volume (rows U) (retained U) ∧
    Fintype.card (Fin d) < (retained U).card ∧
    deletable (rows U) (reserved d) (retained U) = ∅ :=
  finish _ _ (start U) (by rw [Fintype.card_fin]; exact budget (entries U) _ (reserved_size d))

def missing (U : Features d) : Position d :=
  Fast.first _ (has_rejection (ends U).1)

def realBit (b : Bool) : ℝ := if b then 1 else 0

theorem cannot_fit (U : Features d) (w : Fin d → ℝ)
    (ok : ∀ i, 0 < walsh (missing U) i * ((fun j => realBit (U i j)) ⬝ᵥ w)) : False := by
  obtain ⟨h,size,stop⟩ := ends U
  have yes : Reject (rows U) (retained U) (missing U) :=
    (mem_filter.mp (Fast.picked _ (has_rejection h))).2
  apply rejected h size stop yes w
  intro i _ real
  have eq : lift (rows U) i = fun j => realBit (U i j) := by
    ext
    simp [lift,rows,real,realBit]
  rw [eq]
  exact ok i

end Knowing.Table
