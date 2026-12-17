import Knowing.ReserveGame
import Knowing.PowerDigits

/-! # All layers of one prefix share a single reservation -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {L V W I : Type} [Fintype I] [DecidableEq I] [DecidableEq L] [DecidableEq V] {S : Finset L}

abbrev Position (I L V : Type) := I × L × L × V

def catalog (S : Finset L) (tags : I → W → L → L → V) (x : W) :=
  univ.biUnion (fun i => (locations S (tags i) x).image (Prod.mk i))

theorem enters (tags : I → W → L → L → V) {x : W} {s t : L}
    (hs : s ∈ S) (ht : t ∈ S) (i : I) :
    (i,s,t,tags i x s t) ∈ catalog S tags x := by
  exact mem_biUnion.mpr ⟨i,mem_univ _,mem_image.mpr ⟨_,mem_image.mpr
    ⟨(s,t),mem_product.mpr ⟨hs,ht⟩,rfl⟩,rfl⟩⟩

theorem pile (f : I → Finset V) :
    (univ.biUnion (fun i => (f i).image (Prod.mk i))).card = ∑ i, (f i).card := by
  rw [card_biUnion]
  · apply sum_congr rfl
    intro i _
    exact card_image_of_injective _ (fun _ _ h => congrArg Prod.snd h)
  · intro i _ j _ ne
    apply disjoint_left.mpr
    intro y hy hz
    obtain ⟨v,_,rfl⟩ := mem_image.mp hy
    obtain ⟨w,_,h⟩ := mem_image.mp hz
    exact ne (congrArg Prod.fst h.symm)

theorem volume (S : Finset L) (tags : I → W → L → L → V) (x : W) :
    (catalog S tags x).card = Fintype.card I * S.card^2 := by
  rw [catalog,pile (fun i => locations S (tags i) x)]
  simp [location_count]

theorem across (tags : I → W → L → L → V) (A : Finset W) :
    (A.biUnion (catalog S tags)).card =
      ∑ i, (A.biUnion (locations S (tags i))).card := by
  rw [← pile (fun i => A.biUnion (locations S (tags i)))]
  congr 1
  ext y
  simp only [mem_biUnion,catalog,mem_image,mem_univ,true_and]
  constructor
  · rintro ⟨x,hx,i,z,hz,rfl⟩
    exact ⟨i,z,⟨x,hx,hz⟩,rfl⟩
  · rintro ⟨i,z,⟨x,hx,hz⟩,rfl⟩
    exact ⟨x,hx,i,z,hz,rfl⟩

variable [Field L] [Fintype L] {h d r K J : ℕ}

def layer (part : I → Fin r → Bool) (entry : W → Fin r → L → L) (i : I) :=
  hybrid (part i) entry

/-- Instantiation of the reservation game at a fixed depth. -/
def layout (part : I → Fin r → Bool) (entry : W → Fin r → L → L) (key : W → L)
    (u : L) (S : Finset L) (h d K J demand loss : ℕ)
    (outside : u ∉ S) (inj : Function.Injective key)
    (base : 0 < h) (maxSize : K ≤ h^r)
    (low : ∀ x i, Low d (entry x i)) (root : ∀ x i, entry x i u = key x ^ (h^i.val))
    (fit : J+r*(h*d) ≤ S.card) (pos : 0 < loss)
    (margin : demand + 3*loss ≤ Fintype.card I * S.card^2)
    (wide : Fintype.card I * S.card^2 ≤ Fintype.card I * J^2 + loss) :
    Board W (Position I L (Fin r → L)) where
  row := catalog S (layer part entry)
  D := Fintype.card I * S.card^2
  d := demand
  e := loss
  K := K
  pos := pos
  margin := margin
  regular := volume _ _
  expand A small := by
    rw [across]
    have growth (i : I) : J*(J*A.card) ≤
        (A.biUnion (locations S (layer part entry i))).card :=
      (hybrid_powers (part i) base (small.trans maxSize) low root).expand outside fit inj.injOn
    have all := sum_le_sum (s := univ) (fun i _ => growth i)
    rw [sum_const,card_univ,smul_eq_mul] at all
    refine (Nat.mul_le_mul_right A.card wide).trans ?_
    rw [add_mul,sq,mul_assoc (Fintype.card I),mul_assoc J]
    exact Nat.add_le_add_right all _

end Knowing.CoreGap
