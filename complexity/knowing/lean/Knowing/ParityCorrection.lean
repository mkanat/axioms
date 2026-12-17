import Knowing.ProfileChoice
import Knowing.FullCycle

/-! # Changing one profile edge without changing a parity color -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity

abbrev F := ZMod 2

variable {V I : Type} [Fintype V] {U : V → I → F} {b : V → Fin 5}

def flow (b : V → Fin 5) (x y : V) := b y = b x + 1

def reaches (i j : Fin 5) := j = i + 1

theorem separate : ∀ i j : Fin 5, reaches i j →
    ∃ c, ¬reaches c c ∧ ¬reaches i c ∧ ¬reaches c i ∧
      ¬reaches c j ∧ ¬reaches j c ∧ ¬reaches j i ∧ i ≠ c ∧ j ≠ c := by
  unfold reaches
  decide

def evaluate (U : V → I → F) (r : V → F) (i : I) := ∑ x, r x * U x i

def Rich (b : V → Fin 5) (U : V → I → F) :=
  ∀ c, ∀ u : I → F, ∃ r : V → F, (∀ x, b x ≠ c → r x = 0) ∧ ∀ i, evaluate U r i = u i

theorem twice (a : F) : a + a = 0 :=
  (show ∀ x : F, x+x=0 by decide) a

theorem padded (h : Rich b U) (x : V) (c : Fin 5) :
    ∃ r : V → F, (∀ i, evaluate U r i = 0) ∧
      ∀ y, b y ≠ c → r y = if y=x then 1 else 0 := by
  obtain ⟨a,support,value⟩ := h c (U x)
  refine ⟨fun y => (if y=x then 1 else 0)+a y,?_,?_⟩
  · intro i
    unfold evaluate at *
    simp only [add_mul,sum_add_distrib,ite_mul,one_mul,zero_mul,sum_ite_eq',mem_univ,
      ite_true,value,twice]
  intro y hy
  simp [support _ hy]

def switch (r s : V → F) (x y : V) := r x*s y + s x*r y

omit [Fintype V] in
theorem switch_symm (r s : V → F) (x y : V) : switch r s x y = switch r s y x := by
  unfold switch
  ring

omit [Fintype V] in
theorem switch_diag (r s : V → F) (x : V) : switch r s x x = 0 := by
  rw [switch,mul_comm (s x),twice]

theorem switch_null {r s : V → F} (a : ∀ i, evaluate U r i = 0)
    (d : ∀ i, evaluate U s i = 0) (x : V) (i : I) :
    evaluate U (switch r s x) i = 0 := by
  unfold evaluate at *
  simp only [switch,add_mul,mul_assoc,sum_add_distrib,← mul_sum,a,d,mul_zero,add_zero]

structure Simple (A : V → V → F) : Prop where
  symm : ∀ x y, A x y = A y x
  diag : ∀ x, A x x = 0

theorem correction (h : Rich b U) {x y : V} (xy : flow b x y) :
    ∃ D : V → V → F, Simple D ∧ (∀ a i, evaluate U (D a) i = 0) ∧
      ∀ a d, flow b a d → D a d = if a=x ∧ d=y then 1 else 0 := by
  obtain ⟨c,cc,xc,cx,cy,yc,yx,xne,yne⟩ := separate (b x) (b y) xy
  obtain ⟨r,r0,sr⟩ := padded h x c
  obtain ⟨s,s0,ss⟩ := padded h y c
  refine ⟨switch r s,⟨switch_symm _ _,switch_diag _ _⟩,switch_null r0 s0,?_⟩
  intro a d ad
  change reaches (b a) (b d) at ad
  by_cases ac : b a = c
  · rw [ac] at ad
    have dc : b d ≠ c := fun e => cc (e ▸ ad)
    have ax : a ≠ x := fun e => xne (e ▸ ac)
    have dx : d ≠ x := fun e => cx (e ▸ ad)
    have dy : d ≠ y := fun e => cy (e ▸ ad)
    simp [switch,sr d dc,ss d dc,ax,dx,dy]
  by_cases dc : b d = c
  · rw [dc] at ad
    have ax : a ≠ x := fun e => xc (e ▸ ad)
    have ay : a ≠ y := fun e => yc (e ▸ ad)
    simp [switch,sr a ac,ss a ac,ax,ay]
  have no : ¬ (a=y ∧ d=x) := by
    rintro ⟨rfl,rfl⟩
    exact yx ad
  simp [switch,sr a ac,ss a ac,sr d dc,ss d dc,mul_ite]
  split_ifs <;> grind

end Parity

end Knowing.GraphCode
