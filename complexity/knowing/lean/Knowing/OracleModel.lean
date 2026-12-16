import Knowing.OracleRoot

/-! # Ordinary CLIQUE calls and arbitrary monotone connectives as special cases -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Matching
variable {Ω : Type} {n s m : ℕ} {base A : Set (Signal Ω)}

theorem Network.pad (net : Network n base s A) (c : (fun _ => True) ∈ A)
    (size : m ≤ n) (F : Choice m) (f : Edge m → Signal Ω) (old : ∀ i, f i ∈ A) :
    Network n base (s+1) (insert (gate F f) A) := by
  let p : Fin m ↪ Fin n := ⟨Fin.castLE size,fun i j h => Fin.ext (congrArg (fun z : Fin n => z.val) h)⟩
  let J : Edge m ↪ Edge n := p.prodMap p
  let ext := Function.extend J (fun e => (⟨f e,old e⟩ : A)) (fun _ => (⟨_,c⟩ : A))
  let g : Edge n → Signal Ω := fun e => (ext e).val
  let H : Choice n := fun S => ∃ U, F U ∧ S = U.image p
  have same (i j : Fin m) : g (p i,p j) = f (i,j) :=
    congrArg Subtype.val (J.injective.extend_apply _ _ (i,j))
  have eq : gate F f = gate H g := by
    funext x
    apply propext
    constructor
    · rintro ⟨U,hu,ok⟩
      refine ⟨U.image p,⟨U,hu,rfl⟩,?_⟩
      rintro ⟨i,j⟩ h
      obtain ⟨hi,hj⟩ := mem_product.mp h
      obtain ⟨a,ha,rfl⟩ := mem_image.mp hi
      obtain ⟨b,hb,rfl⟩ := mem_image.mp hj
      rw [same]
      exact ok (a,b) (mem_product.mpr ⟨ha,hb⟩)
    rintro ⟨_,⟨U,hu,rfl⟩,ok⟩
    refine ⟨U,hu,?_⟩
    rintro ⟨i,j⟩ hij
    obtain ⟨hi,hj⟩ := mem_product.mp hij
    rw [← same]
    exact ok _ (mem_product.mpr ⟨mem_image_of_mem p hi,mem_image_of_mem p hj⟩)
  rw [eq]
  exact .step H g net (fun e => (ext e).property)

theorem Network.connect (net : Network n base s A) (c : (fun _ => True) ∈ A)
    (size : m ≤ n) (F : Choice m) (mono : Monotone F)
    (f : Fin m → Signal Ω) (old : ∀ i, f i ∈ A) :
    Network n base (s+1) (insert (fun x => F (univ.filter fun i => f i x)) A) := by
  have eq : (fun x => F (univ.filter fun i => f i x)) = gate F (fun e => f e.1) := by
    funext x
    apply propext
    constructor
    · exact fun h => ⟨_,h,fun _ m => (mem_filter.mp (mem_product.mp m).1).2⟩
    rintro ⟨U,hu,h⟩
    exact mono (fun i hi => mem_filter.mpr ⟨mem_univ _,h (i,i) (mem_product.mpr ⟨hi,hi⟩)⟩) hu
  rw [eq]
  exact net.pad c size _ _ fun e => old e.1

def loopless (f : Edge m → Signal Ω) (x : Ω) : Graph (Fin m) :=
  fun i j => i ≠ j ∧ f (i,j) x

theorem Network.call (net : Network n base s A) (c : (fun _ => True) ∈ A)
    (size : m ≤ n) (k : ℕ) (f : Edge m → Signal Ω) (old : ∀ i, f i ∈ A) :
    Network n base (s+1) (insert (fun x => clique k (loopless f x)) A) := by
  let F : Choice m := fun S => ∃ p : Fin k ↪ Fin m, S = univ.image p
  let g : Edge m → Signal Ω := fun e => if e.1 = e.2 then (fun _ => True) else f e
  have more (e) : g e ∈ A := by unfold g; split <;> [exact c; exact old _]
  have eq : (fun x => clique k (loopless f x)) = gate F g := by
    funext x
    apply propext
    constructor
    · rintro ⟨p,h⟩
      have inj : Function.Injective p := fun i j he => by
        by_contra ne
        exact (h i j ne).1 he
      let a : Fin k ↪ Fin m := ⟨p,inj⟩
      refine ⟨_,⟨a,rfl⟩,?_⟩
      rintro ⟨i,j⟩ hij
      obtain ⟨hi,hj⟩ := mem_product.mp hij
      obtain ⟨u,_,rfl⟩ := mem_image.mp hi
      obtain ⟨v,_,rfl⟩ := mem_image.mp hj
      change (if a u = a v then (fun _ => True) else f (a u,a v)) x
      split
      · trivial
      exact (h u v (fun eq => ‹a u ≠ a v› (congrArg a eq))).2
    rintro ⟨_,⟨p,rfl⟩,h⟩
    refine ⟨p,fun i j ne => ⟨p.injective.ne ne,?_⟩⟩
    have t := h (p i,p j) (mem_product.mpr ⟨mem_image_of_mem _ (mem_univ _),
      mem_image_of_mem _ (mem_univ _)⟩)
    simpa [g,p.injective.ne ne,ne] using t
  rw [eq]
  exact net.pad c size _ _ more

end Knowing.Packing.Smaller
