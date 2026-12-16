import ReasonProblem.Formation.Mean

/-! Evaluate only the two designated leaves. The rule for a third
individual is deliberately absent. Even the intermediate terms of a
regrouping need no equality decision on arbitrary individuals. -/
namespace ReasonProblem.Formation
open ReasonSpace ReasonSpace.Paper Term Current Ratio CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I : Type} {a b : I} {w x y z : Term I} {p q r : Ratio}

def Rate (a b : I) : Term I → Ratio → Prop
  | .point i,u => (i = a ∧ u ≃ᵣ Ratio.none) ∨ (i = b ∧ u ≃ᵣ one)
  | .joint l s,u => ∃ m n, Rate a b l m ∧ Rate a b s n ∧ u ≃ᵣ mean m n

theorem left (a b : I) : Rate a b (.point a) Ratio.none := .inl ⟨rfl,same _⟩
theorem right (a b : I) : Rate a b (.point b) one := .inr ⟨rfl,same _⟩

theorem Rate.pair (h : Rate a b x p) (k : Rate a b y q) :
    Rate a b (.joint x y) (mean p q) := ⟨_,_,h,k,same _⟩

theorem Rate.adjust (h : Rate a b x p) (e : q ≃ᵣ p) : Rate a b x q := by
  cases x with
  | point i =>
    rcases h with ⟨u,t⟩|⟨u,t⟩
    · exact .inl ⟨u,e.link t⟩
    exact .inr ⟨u,e.link t⟩
  | joint x y =>
    obtain ⟨_,_,u,v,t⟩ := h
    exact ⟨_,_,u,v,e.link t⟩

theorem Rate.unique (ab : a ≠ b) (u : Rate a b x p) (v : Rate a b x q) : p ≃ᵣ q := by
  induction x generalizing p q with
  | point i =>
    rcases u with ⟨rfl,k⟩|⟨rfl,k⟩ <;> rcases v with ⟨e,j⟩|⟨e,j⟩
    · exact k.link j.flip
    · exact (ab e).elim
    · exact (ab e.symm).elim
    exact k.link j.flip
  | joint x y l s =>
    obtain ⟨_,_,i,j,h⟩ := u
    obtain ⟨_,_,k,m,g⟩ := v
    exact h.link ((combine (l i k) (s j m)).link g.flip)

theorem transpose (h : Rate a b (.joint (.joint x y) (.joint w z)) p) :
    Rate a b (.joint (.joint x w) (.joint y z)) p := by
  obtain ⟨_,_,⟨_,_,r,s,l⟩,⟨_,_,u,v,m⟩,n⟩ := h
  exact ((r.pair u).pair (s.pair v)).adjust (n.link ((combine l m).link (exchange _ _ _ _)))

theorem reverse (h : Rate a b (.joint x y) p) : Rate a b (.joint y x) p := by
  obtain ⟨_,_,u,v,e⟩ := h
  exact (v.pair u).adjust (e.link (swap _ _))

theorem preserves (ab : a ≠ b) (e : Regroup x y) : Rate a b x p ↔ Rate a b y p := by
  induction e generalizing p with
  | refl => exact Iff.rfl
  | symm _ h => exact (h).symm
  | trans _ _ h k => exact h.trans k
  | inside _ _ h k =>
    exact exists_congr fun _ => exists_congr fun _ =>
      and_congr h (and_congr k Iff.rfl)
  | keep t =>
    constructor
    · rintro ⟨_,_,u,v,j⟩
      exact u.adjust (j.link ((combine (same _) (Rate.unique ab v u)).link (unchanged _)))
    exact fun h => (h.pair h).adjust (unchanged _).flip
  | swap => exact ⟨reverse,reverse⟩
  | exchange => exact ⟨transpose,transpose⟩

theorem test (ab : a ≠ b) (u : Rate a b x p) (v : Rate a b y q) (e : Regroup x y) :
    p ≃ᵣ q :=
  Rate.unique ab ((preserves ab e).mp u) v

end ReasonProblem.Formation
