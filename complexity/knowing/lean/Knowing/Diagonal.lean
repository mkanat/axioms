import Knowing.Inversions

/-!
# Two diagonal blocks in one matching matrix

The conjunction version of the disjunction argument of Cruz, TR26-361,
Lemma 1, applies inside a single perfect matching problem.
-/

namespace Knowing.Inversions
open Matching
variable {V W : Type} {s b : ℕ}

def diagonal (g : Graph V) (h : Graph W) : Graph (V ⊕ W)
  | .inl i, .inl j => g i j
  | .inr i, .inr j => h i j
  | _, _ => False

theorem same [Finite V] [Finite W] (g : Graph V) (h : Graph W) :
    perfect (diagonal g h) ↔ perfect g ∧ perfect h := by
  constructor
  · rintro ⟨π,e⟩
    have left (i : V) : ∃ j, π (.inl i) = .inl j ∧ g i j := by
      have edge := e (.inl i)
      cases eq : π (.inl i) with
      | inl j => rw [eq] at edge; exact ⟨j,rfl,edge⟩
      | inr j => rw [eq] at edge; exact False.elim edge
    have right (i : W) : ∃ j, π (.inr i) = .inr j ∧ h i j := by
      have edge := e (.inr i)
      cases eq : π (.inr i) with
      | inr j => rw [eq] at edge; exact ⟨j,rfl,edge⟩
      | inl j => rw [eq] at edge; exact False.elim edge
    choose f hf a using left
    choose k hk c using right
    have inj : Function.Injective f := fun i j hij =>
      Sum.inl.inj (π.injective ((hf i).trans (by rw [hij, ← hf j])))
    have ink : Function.Injective k := fun i j hij =>
      Sum.inr.inj (π.injective ((hk i).trans (by rw [hij, ← hk j])))
    exact ⟨⟨Equiv.ofBijective f ⟨inj,Finite.surjective_of_injective inj⟩,a⟩,
      ⟨Equiv.ofBijective k ⟨ink,Finite.surjective_of_injective ink⟩,c⟩⟩
  rintro ⟨⟨π,e⟩,⟨τ,t⟩⟩
  exact ⟨Equiv.sumCongr π τ,by rintro (i|i); exact e i; exact t i⟩

def Projection (f : Graph V → Graph W) :=
  ∀ a ∈ inputs W, (a ∘ f) ∈ inputs V

private theorem fixed (V : Type) (p : Prop) : (fun _ => p) ∈ inputs V :=
  .inl ⟨p,fun _ => Iff.rfl⟩

theorem diagonal_proj {a : Graph V → Graph V} {b : Graph V → Graph W}
    (ha : Projection a) (hb : Projection b) :
    Projection (fun g => diagonal (a g) (b g)) := by
  rintro f (⟨p,h⟩|⟨i,j,h⟩)
  · exact .inl ⟨p,fun _ => h _⟩
  have eq : f = fun g => g i j := funext fun g => propext (h g)
  rw [eq]
  rcases i with i|i <;> rcases j with j|j
  · exact ha _ (.inr ⟨i,j,fun _ => Iff.rfl⟩)
  · exact fixed _ False
  · exact fixed _ False
  · exact hb _ (.inr ⟨i,j,fun _ => Iff.rfl⟩)

private theorem const_proj (h : Graph W) : Projection (V:=V) (fun _ => h) :=
  fun a _ => fixed _ (a h)

def All (V : Type) (s b : ℕ) :=
  ∃ A, Code (inputs V) s b A ∧ perfect ∈ A

theorem smaller [Fintype V] [Fintype W] (size : Fintype.card V ≤ Fintype.card W)
    (h : All W s b) : All V s b := by
  let U := Fin (Fintype.card W - Fintype.card V)
  let e : (V ⊕ U) ≃ W := Fintype.equivOfCardEq
    (by simp [U, Nat.add_sub_of_le size])
  let r := fun g : Graph V => relabel e e (padded U g)
  have proj : Projection r := by
    rintro f (⟨p,hf⟩|⟨i,j,hf⟩)
    · exact .inl ⟨p,fun _ => hf _⟩
    obtain ⟨i,rfl⟩ := e.surjective i
    obtain ⟨j,rfl⟩ := e.surjective j
    have eq : f ∘ r = fun g => padded U g i j := by
      funext g
      exact propext ((hf _).trans (by simp [r,relabel]))
    rw [eq]
    rcases i with i|i <;> rcases j with j|j
    · exact .inr ⟨i,j,fun _ => Iff.rfl⟩
    · exact fixed _ False
    · exact fixed _ False
    · exact fixed _ (i = j)
  obtain ⟨A,c,out⟩ := h
  obtain ⟨B,d,_,ok⟩ := restrict c r proj
  have obs := ok _ out
  rw [show perfect ∘ r = perfect from
    funext fun g => propext ((relabel_iff ..).trans (padded_iff ..))] at obs
  exact ⟨_,d,obs⟩

theorem mono {A : Set (Signal (Graph V))} (h : Gates (inputs V) s A)
    (x y : Graph V) (le : ∀ i j, x i j → y i j) : ∀ a ∈ A, a x → a y := by
  induction h with
  | start =>
    rintro a (⟨p,hp⟩|⟨i,j,he⟩)
    · exact (hp y).mpr ∘ (hp x).mp
    · exact (he y).mpr ∘ le i j ∘ (he x).mp
  | join op _ ha hb ih =>
    intro a hin
    rcases Set.mem_insert_iff.mp hin with rfl | old
    · cases op
      · exact Or.imp (ih _ ha) (ih _ hb)
      · exact And.imp (ih _ ha) (ih _ hb)
    exact ih _ old

theorem halve [Finite V] (h : All (V ⊕ V) s (b+1)) : All V s b := by
  obtain ⟨A,c,out⟩ := h
  obtain ⟨t,u,B,g,size,pre,hg,post⟩ := first c
  let full : Graph V := fun _ _ => True
  have top : perfect full := ⟨Equiv.refl V, fun _ => trivial⟩
  have idproj : Projection (fun x : Graph V => x) := fun _ h => h
  rw [← size]
  by_cases force : ∃ y, perfect y ∧ ¬g (diagonal full y)
  · obtain ⟨y,yes,no⟩ := force
    let r := fun x : Graph V => diagonal x y
    have proj : Projection r := diagonal_proj idproj (const_proj y)
    have off (x : Graph V) : ¬g (r x) := by
      apply mt _ no
      apply mono (zero pre) (r x) (diagonal full y) _ g hg
      rintro (i|i) (j|j) <;> simp [r,diagonal,full]
    have eq : perfect ∘ r = perfect := by funext x; simp [r,same,yes]
    have result := bypass pre hg post out r proj (fixed V)
      (fun _ => True) (.inl (fixed _ _)) True (fun i _ => iff_true_intro (off i))
      (fun _ _ => trivial)
    rwa [eq] at result
  push Not at force
  let r := fun x : Graph V => diagonal full x
  have proj : Projection r := diagonal_proj (const_proj _) idproj
  have eq : perfect ∘ r = perfect := by funext x; simp [r,same,top]
  have result := bypass pre hg post out r proj (fixed V)
    (g ∘ r) (.inr rfl) False (fun _ hi => iff_false_intro (not_not.mpr hi))
    (fun x hx => force x ((same ..).mp hx).2)
  rwa [eq] at result

/-- No loss in total gates. The conclusion uses only monotone gates. -/
theorem remove [Fintype V] [Fintype W] (h : All W s b)
    (room : 2^b * Fintype.card V ≤ Fintype.card W) : Computes (inputs V) s perfect := by
  induction b generalizing W with
  | zero =>
    obtain ⟨A,c,out⟩ := smaller (V:=V) (by simpa using room) h
    exact ⟨A,zero c,out⟩
  | succ b ih =>
    let U := Fin (2^b * Fintype.card V)
    have le : Fintype.card (U ⊕ U) ≤ Fintype.card W := by
      rw [Fintype.card_sum,Fintype.card_fin]
      rw [pow_succ,mul_comm _ 2,mul_assoc,Nat.two_mul] at room
      exact room
    exact ih (halve (smaller le h)) (by simp [U])

end Knowing.Inversions
