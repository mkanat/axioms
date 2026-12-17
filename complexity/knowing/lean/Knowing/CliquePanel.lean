import Knowing.BinCap

/-! # Reaching the threshold requires exactly one data edge and all verification groups -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {X Y : Type} {L : X → X → Prop} {U : Y → Y → Prop} {K : X → Y → Prop}

theorem parts (t : ℕ) :
    (∃ S, compatible (joined L U K) S ∧ t ≤ S.card) ↔
    ∃ S T, compatible L S ∧ compatible U T ∧ (∀ x ∈ S, ∀ y ∈ T, K x y) ∧
      t ≤ S.card + T.card := by
  constructor
  · rintro ⟨S,ok,size⟩
    rw [← S.toLeft_disjSum_toRight,joined_iff] at ok
    exact ⟨S.toLeft,S.toRight,ok.1,ok.2.1,ok.2.2,by rwa [card_toLeft_add_card_toRight]⟩
  rintro ⟨S,T,l,r,k,size⟩
  exact ⟨S.disjSum T,joined_iff.mpr ⟨l,r,k⟩,by rwa [card_disjSum]⟩

abbrev Table (A : Type) := Cell A × Cell A → Bool
abbrev Vertex (A Y : Type) := Cell A ⊕ Guard A ⊕ Y

variable {A : Type} {B : Table A} {P : Cell A → Y → Prop}

def marked (B : Table A) (x y : Cell A) :=
  x.1 ≠ y.1 ∧ B (x,y) = true

def edge (B : Table A) (x y : Cell A) := marked B x y ∧ marked B y x

def panel (B : Table A) (U : Y → Y → Prop) (P : Cell A → Y → Prop) :
    Vertex A Y → Vertex A Y → Prop :=
  joined (marked B) (joined guarding U (fun _ _ => True))
    (fun x => Sum.elim (shares x) (P x))

theorem split (k : ℕ) :
    (∃ S, compatible (panel B U P) S ∧ k ≤ S.card) ↔
    ∃ T G W, compatible (marked B) T ∧ compatible guarding G ∧ compatible U W ∧
      (∀ x ∈ T, ∀ a ∈ G, shares x a) ∧ (∀ x ∈ T, ∀ v ∈ W, P x v) ∧
      k ≤ T.card + (G.card + W.card) := by
  rw [panel,parts]
  constructor
  · rintro ⟨T,S,l,h,both,size⟩
    rw [← S.toLeft_disjSum_toRight,joined_iff] at h
    exact ⟨T,S.toLeft,S.toRight,l,h.1,h.2.1,
      fun x hx _ ha => both x hx _ (mem_toLeft.mp ha),
      fun x hx _ ha => both x hx _ (mem_toRight.mp ha),
      by rwa [card_toLeft_add_card_toRight]⟩
  rintro ⟨T,G,W,l,g,w,a,b,size⟩
  refine ⟨T,G.disjSum W,l,joined_iff.mpr ⟨g,w,by simp⟩,?_,by rwa [card_disjSum]⟩
  rintro x hx (v|v) hv
  · exact a _ hx _ (inl_mem_disjSum.mp hv)
  exact b _ hx _ (inr_mem_disjSum.mp hv)

variable [Fintype A]

def threshold (A : Type) [Fintype A] (r : ℕ) := 2 + (Fintype.card A * 2 + r)

theorem threshold_iff {r : ℕ} (cap : ∀ W, compatible U W → W.card ≤ r) :
    (∃ S, compatible (panel B U P) S ∧ threshold A r ≤ S.card) ↔
      ∃ x y, edge B x y ∧ ∃ W, compatible U W ∧ W.card = r ∧
        ∀ v ∈ W, P x v ∧ P y v := by
  rw [split]
  constructor
  · rintro ⟨T,G,W,l,g,w,a,b,size⟩
    have bins : Set.InjOn Prod.fst (T : Set (Cell A)) :=
      fun _ hx _ hy eq => by_contra fun ne => (l _ hx _ hy ne).1 eq
    have guard := guard_cap g
    have cost := guards_pay bins g a
    have high := cap _ w
    unfold threshold at size
    have two : T.card = 2 := by omega
    obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp two
    have hx : x ∈ ({x,y} : Finset (Cell A)) := by simp
    have hy : y ∈ ({x,y} : Finset (Cell A)) := by simp
    exact ⟨x,y,⟨l _ hx _ hy ne,l _ hy _ hx ne.symm⟩,W,w,by omega,
      fun _ hv => ⟨b _ hx _ hv,b _ hy _ hv⟩⟩
  rintro ⟨x,y,e,W,w,size,good⟩
  obtain ⟨G,g,count,fits⟩ := guard_exists x y
  have ne : x ≠ y := fun h => e.1.1 (congrArg Prod.fst h)
  refine ⟨{x,y},G,W,?_,g,w,?_,?_,?_⟩
  · intro a ha b hb diff
    simp only [mem_insert,mem_singleton] at ha hb
    unfold edge at e
    grind
  · simp only [forall_mem_insert,mem_singleton,forall_eq]
    exact ⟨fun _ hv => (fits _ hv).1,fun _ hv => (fits _ hv).2⟩
  · simp only [forall_mem_insert,mem_singleton,forall_eq]
    exact ⟨fun _ hv => (good _ hv).1,fun _ hv => (good _ hv).2⟩
  simp [threshold,size,count,ne]

end Knowing.CliqueBits
