import Knowing.Halves

/-! # The equivalence between symbol choice and filling every role -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {v : ℕ} {I U X J : Type} (S : Finset (Fin v))
  (a : Net (Port I v) J) (ask : I → Color v → Signal X)

def test : Signal X :=
  fun x => ∃ y : I → Color v,
    a.accept (fun p => y p.1 p.2) ∧ ∀ i, ask i (y i) x

def fill (u w : U) (y : I → Color v) (z : J → Chip) : Parts I J → Cover S U I J
  | .inl i => .inl (i,u,piece S (y i))
  | .inr (.inl i) => .inr (.inl (i,w,piece Sᶜ (y i)))
  | .inr (.inr j) => .inr (.inr (j,z j))

theorem complete {x : U × U → X} (yes : copies (U × U) (test a ask) x) :
    full (partOf S) (graph S a ask x) := by
  obtain ⟨⟨u,w⟩,y,⟨z,h,o⟩,hits⟩ := yes
  have good (i j : Parts I J) (ne : i ≠ j) :
      agree S a (fill S u w y z i) (fill S u w y z j) := by
    rcases i with i|i|i <;> rcases j with j|j|j <;> simp [fill,agree,piece] at ne ⊢
    · exact fun b hb => o _ (j,b)
    · exact fun b hb => o _ (j,b)
    exact h _ _ ne
  have use (i j : Parts I J) : edgeRead S ask (fill S u w y z i) (fill S u w y z j) x := by
    rcases i with i|i|i <;> rcases j with j|j|j <;> simp [fill,edgeRead]
    · rintro rfl; rw [reunite]; exact hits _
    · rintro rfl; rw [reunite]; exact hits _
  have roles (i : Parts I J) : partOf S (fill S u w y z i) = i := by
    rcases i with i|i|i <;> rfl
  exact ⟨fill S u w y z,roles,fun i j ne => ⟨by rwa [roles,roles],
    good _ _ ne,good _ _ ne.symm,use ..⟩⟩

variable {S} {q : Parts I J → Cover S U I J}

structure Choice (q : Parts I J → Cover S U I J) where
  u : I → U
  w : I → U
  l : I → Fragment S
  r : I → Fragment Sᶜ
  z : J → Chip
  left : ∀ i, q (.inl i) = .inl (i,u i,l i)
  right : ∀ i, q (.inr (.inl i)) = .inr (.inl (i,w i,r i))
  aux : ∀ j, q (.inr (.inr j)) = .inr (.inr (j,z j))

theorem extract (col : ∀ i, partOf S (q i) = i) : Nonempty (Choice q) := by
  have l (i : I) : ∃ u x, q (.inl i) = .inl (i,u,x) := by
    have e := col (.inl i)
    generalize q (.inl i) = g at e ⊢
    rcases g with ⟨j,u,x⟩|g|g <;> simp [partOf] at e ⊢
    exact e
  have r (i : I) : ∃ w x, q (.inr (.inl i)) = .inr (.inl (i,w,x)) := by
    have e := col (.inr (.inl i))
    generalize q (.inr (.inl i)) = g at e ⊢
    rcases g with g|⟨j,w,x⟩|g <;> simp [partOf] at e ⊢
    exact e
  have a (j : J) : ∃ z, q (.inr (.inr j)) = .inr (.inr (j,z)) := by
    have e := col (.inr (.inr j))
    generalize q (.inr (.inr j)) = g at e ⊢
    rcases g with g|g|⟨i,z⟩ <;> simp [partOf] at e ⊢
    exact e
  choose u f hl using l
  choose w g hr using r
  choose z ha using a
  exact ⟨⟨u,w,f,g,z,hl,hr,ha⟩⟩


theorem recover [Nonempty I] (S : Finset (Fin v)) {x : U × U → X}
    (h : full (partOf S) (graph S a ask x)) : copies (U × U) (test a ask) x := by
  obtain ⟨q,col,adj⟩ := h
  obtain ⟨p⟩ := extract col
  let t : I := Classical.arbitrary I
  let y := fun i => letterOf S (p.l i) (p.r i)
  refine ⟨(p.u t,p.w t),y,⟨p.z,?_,?_⟩,?_⟩
  · intro j k diff
    have h := (adj (.inr (.inr j)) (.inr (.inr k)) (by simp [diff])).2.1
    rw [p.aux,p.aux] at h
    exact h
  · rintro j ⟨i,b⟩
    by_cases e : b ∈ S
    · have h := (adj (.inr (.inr j)) (.inl i) (by simp)).2.1
      rw [p.aux,p.left] at h
      simpa only [y,letterOf,dite_eq_left e] using h ⟨b,e⟩
    have h := (adj (.inr (.inr j)) (.inr (.inl i)) (by simp)).2.1
    rw [p.aux,p.right] at h
    simpa only [y,letterOf,dite_eq_right e] using h ⟨b,mem_compl.mpr e⟩
  intro i
  have g := (adj (.inl i) (.inr (.inl i)) (by simp)).2.2.2
  rw [p.left,p.right] at g
  have hit : ask i (y i) (x (p.u i,p.w i)) := g rfl
  by_cases eq : i = t
  · subst i; exact hit
  have l := (adj (.inl i) (.inl t) (by simp [eq])).2.1
  have r := (adj (.inr (.inl i)) (.inr (.inl t)) (by simp [eq])).2.1
  rw [p.left,p.left] at l
  rw [p.right,p.right] at r
  rwa [show p.u i = p.u t from l,show p.w i = p.w t from r] at hit

end Knowing.Packing.Split
