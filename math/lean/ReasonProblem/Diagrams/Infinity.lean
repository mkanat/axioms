import ReasonProblem.Diagrams.Assembly

/-! Finite set names embed unchanged. The new root over the ordinals
contains each of them. Its subfamilies need not be finite. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

theorem faithful {E : Edges} (wf : Founded E)
    (ext : ∀ i j, (∀ k, E k i ↔ E k j) → i = j) (i j : Count)
    (h : (⟨E,wf,i⟩ : Name) ≈ᵈ ⟨E,wf,j⟩) : i = j := by
  obtain ⟨R,m,r⟩ := h
  suffices ∀ a b, R a b → a = b from this _ _ r
  apply wf (fun a => ∀ b, R a b → a = b)
  intro a ih b t
  apply ext
  intro k
  constructor
  · intro e
    obtain ⟨u,g,q⟩ := (m _ _ t).1 k e
    exact (ih k e u q).symm ▸ g
  intro g
  obtain ⟨u,e,q⟩ := (m _ _ t).2 k g
  exact ih u e k q ▸ e

def finite (n : Count) : Name :=
  ⟨fun i j => Selection.member i j = true,
    fun P step => descend P fun i ih => step i fun j e => ih j (Selection.smaller e),n⟩

theorem finite_unique {i j : Count} (e : finite i ≈ᵈ finite j) : i = j :=
  faithful (finite i).induction
    (fun _ _ h => Selection.exact_answers fun k => same_answer (h k)) i j e

theorem old_membership (i j : Count) :
    finite i ∈ᵈ finite j ↔ Selection.member i j = true := by
  constructor
  · rintro ⟨u,p,t⟩
    have h : i = u := finite_unique t
    exact h.symm ▸ p
  exact fun h => ⟨i,h,.refl _⟩

def ordinal (i : Count) : Name := ⟨Lt,descend,i⟩

theorem ordinal_unique {i j : Count} (e : ordinal i ≈ᵈ ordinal j) : i = j := by
  apply faithful (E := Lt) descend _ i j e
  intro x y t
  rcases split_order x y with h|h
  · exact (no_loop x ((t x).mpr h)).elim
  rcases split_order y x with g|g
  · exact (no_loop y ((t y).mp g)).elim
  exact g.same h

theorem below (x : Name) (j : Count) :
    x ∈ᵈ ordinal j ↔ ∃ i, i <ₙ j ∧ x ≈ᵈ ordinal i := Iff.rfl

theorem order (i j : Count) : ordinal i ∈ᵈ ordinal j ↔ i <ₙ j := by
  constructor
  · rintro ⟨u,p,t⟩
    have h : i = u := ordinal_unique t
    exact h.symm ▸ p
  exact fun h => ⟨i,h,.refl _⟩

theorem ordinal_zero : ordinal zero ≈ᵈ empty :=
  extensionality.mpr fun x => ⟨fun ⟨i,h,_⟩ => (not_lt_zero i h).elim,
    fun e => (empty_set x e).elim⟩

def Successor (a b : Name) := ∀ x, x ∈ᵈ b ↔ x ∈ᵈ a ∨ x ≈ᵈ a

theorem ordinal_next (n : Count) : Successor (ordinal n) (ordinal (next n)) := by
  intro x
  apply (below _ _).trans
  constructor
  · rintro ⟨i,h,t⟩
    rcases (lt_next.mp h).cases with rfl|g
    · exact .inr t
    exact .inl ⟨i,g,t⟩
  rintro (⟨i,h,t⟩|t)
  · exact ⟨i,lt_next.mpr (Lt.le h),t⟩
  exact ⟨n,before _,t⟩

def segment (P : Count → Prop) := assemble P ordinal
def omega := segment (fun _ => True)

theorem in_segment (P : Count → Prop) (n : Count) :
    ordinal n ∈ᵈ segment P ↔ P n := by
  apply (assembled _ _ _).trans
  exact ⟨fun ⟨i,h,t⟩ => (ordinal_unique t).symm ▸ h,fun h => ⟨n,h,.refl _⟩⟩

theorem in_omega (x : Name) : x ∈ᵈ omega ↔ ∃ n, x ≈ᵈ ordinal n :=
  (assembled _ _ _).trans ⟨fun ⟨n,_,e⟩ => ⟨n,e⟩,fun ⟨n,e⟩ => ⟨n,trivial,e⟩⟩

theorem ordinal_mem (n : Count) : ordinal n ∈ᵈ omega := (in_omega _).mpr ⟨n,.refl _⟩

def Inductive (a : Name) := empty ∈ᵈ a ∧ ∀ x, x ∈ᵈ a → ∃ y, y ∈ᵈ a ∧ Successor x y

theorem infinity : Inductive omega := by
  refine ⟨ordinal_zero.left (ordinal_mem zero),?_⟩
  intro x h
  obtain ⟨i,t⟩ := (in_omega _).mp h
  refine ⟨_,ordinal_mem (next i),fun y => (ordinal_next i y).trans ?_⟩
  exact or_congr (member_congr (.refl _) t.symm)
    ⟨fun k => k.trans t.symm,fun k => k.trans t⟩

theorem least_inductive {a : Name} (h : Inductive a) : Includes omega a := by
  have all : ∀ n, ordinal n ∈ᵈ a := by
    apply Attach.every (fun n => ordinal n ∈ᵈ a) (ordinal_zero.symm.left h.1)
    intro n ih
    obtain ⟨y,m,t⟩ := h.2 _ ih
    have same : y ≈ᵈ ordinal (next n) :=
      extensionality.mpr fun x => (t x).trans (ordinal_next n x).symm
    exact same.left m
  intro x hx
  obtain ⟨i,e⟩ := (in_omega _).mp hx
  exact e.symm.left (all i)

theorem every_subset (a : Name) (h : Includes a omega) :
    a ≈ᵈ segment (fun n => ordinal n ∈ᵈ a) := by
  apply extensionality.mpr
  intro x
  apply Iff.trans _ (assembled _ _ _).symm
  constructor
  · intro m
    obtain ⟨n,t⟩ := (in_omega _).mp (h x m)
    exact ⟨n,t.left m,t⟩
  exact fun ⟨_,m,t⟩ => t.symm.left m

end ReasonProblem.Diagrams
