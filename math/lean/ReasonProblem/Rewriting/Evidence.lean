import ReasonProblem.Rewriting.Fractions
import ReasonProblem.Formation.Numeral

/-! A lower bound with evidence. One can cite an occurrence of i, or
ignore it. This lets the general descent proof use arbitrary names
without a decision procedure for their equality. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

open Ratio CollectionRatioSyntax
variable {p q r s : Ratio}

def Shows (i : I) : Term I → Ratio → Prop
  | .point j,p => (j = i ∧ p ≤ᵣ one) ∨ p ≤ᵣ Ratio.none
  | .joint x y,p =>
      ∃ q r, Shows i x q ∧ Shows i y r ∧ p ≤ᵣ Formation.mean q r

namespace Shows

theorem zero_bound (i : I) (x : Term I) : Shows i x Ratio.none := by
  induction x with
  | point => exact .inr (Ratio.refl _)
  | joint _ _ l r => exact ⟨_,_,l,r,bottom _⟩

theorem relax (h : Shows i t p) (e : q ≤ᵣ p) : Shows i t q := by
  cases t with
  | point =>
    rcases h with ⟨j,g⟩|g
    · exact .inl ⟨j,e.chain g⟩
    exact .inr (e.chain g)
  | joint =>
    obtain ⟨_,_,l,r,g⟩ := h
    exact ⟨_,_,l,r,e.chain g⟩

theorem monotone (h : p ≤ᵣ q) (g : r ≤ᵣ s) :
    Formation.mean p r ≤ᵣ Formation.mean q s :=
  Formation.sum_iff.mpr (h.add g)

theorem upper (h : Shows i t p) : p ≤ᵣ one := by
  induction t generalizing p with
  | point =>
    rcases h with a|b
    · exact a.2
    exact b.chain (bottom _)
  | joint _ _ l r =>
    obtain ⟨_,_,a,b,e⟩ := h
    exact e.chain ((monotone (l a) (r b)).chain (Formation.unchanged _).1)

theorem present (h : Shows i t p) (pos : Ratio.none <ᵣ p) : Occurs i t := by
  induction t generalizing p with
  | point => exact (h.resolve_right pos.not_le).1
  | joint _ _ l r =>
    obtain ⟨x,y,a,b,e⟩ := h
    rcases trichotomy Ratio.none x with s|s
    · exact .inl (l a s)
    rcases trichotomy Ratio.none y with u|u
    · exact .inr (r b u)
    exact (pos.not_le (e.chain ((monotone s u).chain (Formation.unchanged _).1))).elim

theorem join (h : Shows i t p) (g : Shows i u q) :
    Shows i (joint t u) (Formation.mean p q) :=
  ⟨_,_,h,g,Ratio.refl _⟩

theorem repeated (i : I) (t : Term I) (p : Ratio) :
    Shows i (joint t t) p ↔ Shows i t p := by
  constructor
  · rintro ⟨q,r,l,u,h⟩
    rcases trichotomy q r with a|a
    · exact u.relax (h.chain ((monotone a.le (Ratio.refl _)).chain (Formation.unchanged _).1))
    exact l.relax (h.chain ((monotone (Ratio.refl _) a).chain (Formation.unchanged _).1))
  exact fun h => (h.join h).relax (Formation.unchanged _).2

theorem reverse (h : Shows i (joint t u) p) : Shows i (joint u t) p := by
  obtain ⟨_,_,l,r,g⟩ := h
  exact (r.join l).relax (g.chain (Formation.swap _ _).1)

theorem regroup (h : Shows i (joint (joint t u) (joint x y)) p) :
    Shows i (joint (joint t x) (joint u y)) p := by
  obtain ⟨_,_,⟨_,_,a,b,f⟩,⟨_,_,c,d,g⟩,k⟩ := h
  exact ((a.join c).join (b.join d)).relax (k.chain
    ((monotone f g).chain (Formation.exchange _ _ _ _).1))

theorem respects (e : Regroup t u) : Shows i t p ↔ Shows i u p := by
  induction e generalizing p with
  | refl => exact Iff.rfl
  | symm _ h => exact h.symm
  | trans _ _ h k => exact h.trans k
  | inside _ _ h k =>
    exact exists_congr fun _ => exists_congr fun _ => and_congr h (and_congr k Iff.rfl)
  | keep => exact repeated _ _ _
  | swap => exact ⟨reverse,reverse⟩
  | exchange => exact ⟨regroup,regroup⟩

theorem contributes (g : Level t n) (h : Occurs i t) : Shows i t (Formation.value n) := by
  induction t generalizing n with
  | point j =>
    have d : n = zero := g
    subst n
    exact .inl ⟨h,Ratio.refl _⟩
  | joint l r a b =>
    obtain ⟨_,rfl,u,v⟩ := g
    rcases h with e|e
    · exact ((a u e).join (zero_bound i r)).relax (Formation.swap _ _).1
    exact (zero_bound i l).join (b v e)

end Shows
end ReasonProblem.Rewriting
