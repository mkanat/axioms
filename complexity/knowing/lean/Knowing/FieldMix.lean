import Knowing.BitMix
import Knowing.PairDomain

/-! # One layer of an additive Fourier evaluation circuit -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {I T J L F : Type} [Field F] [Algebra Bit F] {v : ℕ}
  (code : F ≃ₗ[Bit] Color v)

abbrev Port (I : Type) (v : ℕ) := I × Fin v
def encode (u : I → F) (p : Port I v) : Bit := code (u p.1) p.2

def decode (x : Port I v → Bit) (i : I) : F := code.symm (fun j => x (i,j))

@[simp] theorem encoded (x : Port I v → Bit) : encode code (decode code x) = x := by
  funext p
  simp [encode,decode]

def matrix (x : F) (j k : Fin v) : Bit :=
  code (x * code.symm (Pi.basisFun Bit (Fin v) k)) j

theorem by_bits (x y : F) (j : Fin v) :
    ∑ k, matrix code x j k * code y k = code (x*y) j := by
  let m : Color v →ₗ[Bit] Color v := {
    toFun := fun b => code (x * code.symm b)
    map_add' := by intros; simp [mul_add]
    map_smul' := by intros; simp }
  have r := congrArg m ((Pi.basisFun Bit (Fin v)).sum_repr (code y))
  rw [map_sum] at r
  have out := congrFun r j
  simpa [map_smul,Finset.sum_apply,Pi.smul_apply,m,matrix,mul_comm] using out

variable (point : I → F) (link : I → T)

def layer : Net ((Port T v ⊕ Port T v) ⊕ Port I v) (Port I v × Fin v) :=
  mix (fun p => (link p.1,p.2)) (fun p => link p.1)
    (fun p => matrix code (point p.1) p.2)

theorem layer_iff (pos : 0 < v) (a b : T → F) (y : I → F) :
    (layer code point link).accept
      (Sum.elim (Sum.elim (encode code a) (encode code b)) (encode code y)) ↔
      ∀ i, y i = a (link i) + point i * b (link i) := by
  rw [layer,mix_iff _ _ _ _ _ _ pos]
  simp only [encode,by_bits]
  constructor
  · intro h i
    apply code.injective
    funext j
    rw [map_add,Pi.add_apply]
    exact (h (i,j)).symm
  rintro h ⟨i,j⟩
  simp [h]


abbrev Joint (I T J L : Type) (v : ℕ) :=
  (J ⊕ L) ⊕ (Port I v × Fin v) ⊕ (Port T v ⊕ Port T v)

def joinNet (a : Net (Port T v) J) (b : Net (Port T v) L) :
    Net (Port I v) (Joint I T J L v) :=
  plug (together a b) (layer code point link)

theorem join_iff (pos : 0 < v) (a : Net (Port T v) J) (b : Net (Port T v) L)
    (y : I → F) :
    (joinNet code point link a b).accept (encode code y) ↔
      ∃ f g : T → F, a.accept (encode code f) ∧ b.accept (encode code g) ∧
        ∀ i, y i = f (link i) + point i * g (link i) := by
  rw [joinNet,plug_spec]
  constructor
  · rintro ⟨x,ha,hb⟩
    let f := decode code (fun i => x (.inl i))
    let g := decode code (fun i => x (.inr i))
    have e : x = Sum.elim (encode code f) (encode code g) := by
      unfold f g
      rw [encoded,encoded]
      funext i
      cases i <;> rfl
    rw [e,together_spec] at ha
    rw [e,layer_iff _ _ _ pos] at hb
    exact ⟨f,g,ha.1,ha.2,hb⟩
  rintro ⟨f,g,hf,hg,eq⟩
  exact ⟨_,(together_spec ..).mpr ⟨hf,hg⟩,(layer_iff code point link pos f g y).mpr eq⟩

end Knowing.Packing.Split
