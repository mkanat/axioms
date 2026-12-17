import Knowing.WholeCircuit

/-! # Extending the tested edge to a clique using one copy of each ticket -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}
variable [Fintype I]

def words (c : X → I → S) (x y : X) (i : I) := (c x i,c y i)

def covered (a : Rooms X T) (E : X → X → Prop) (x y : X) (b : Bool) :=
  a.role x ≠ some b ∧ a.role y ≠ some b ∧ ∀ t, ∃ w,
    a.role w = some b ∧ a.tag w = t ∧ E x w ∧ E w x ∧ E y w ∧ E w y

def neighbor (a : Rooms X T) (E : X → X → Prop) (x y : X) (b : Bool) (t : T) :=
  ∃ w, a.role w = some b ∧ a.tag w = t ∧ E x w ∧ E w x ∧ E y w ∧ E w y

/-- It suffices to cover the tickets in one verifying clique. -/
theorem extend_some {x y : X} {b : Bool} (law : Local a E U)
    (ne : x ≠ y) (xy : E x y) (yx : E y x)
    (offx : a.role x ≠ some b) (offy : a.role y ≠ some b)
    {W : Finset T} (cl : compatible U W) (full : W.card = r)
    (verify : ∀ t ∈ W, ∀ i, P t i (words c x y i))
    (room : ∀ t ∈ W, neighbor a E x y b t) : reaches a E c P r := by
  let _ : Nonempty X := ⟨x⟩
  unfold neighbor at room
  choose! pick good using room
  let g : I → Key I S := fun i => (b,i,words c x y i)
  let V := W.image pick
  have info (w : X) (hw : w ∈ V) :
      a.role w = some b ∧ a.tag w ∈ W ∧ E x w ∧ E w x ∧ E y w ∧ E w y := by
    obtain ⟨t,ht,rfl⟩ := mem_image.mp hw
    exact ⟨(good t ht).1,by rwa [(good t ht).2.1],(good t ht).2.2⟩
  have inj : Set.InjOn pick ↑W := fun t ht u hu eq =>
    (good t ht).2.1.symm.trans ((congrArg a.tag eq).trans (good u hu).2.1)
  have inside : compatible E V := by
    intro z hz w hw diff
    obtain ⟨t,ht,rfl⟩ := mem_image.mp hz
    obtain ⟨u,hu,rfl⟩ := mem_image.mp hw
    have nt : t ≠ u := diff ∘ congrArg pick
    apply (law b _ _ (good t ht).1 (good u hu).1).mpr
    rw [(good t ht).2.1,(good u hu).2.1]
    exact ⟨nt,cl _ ht _ hu nt⟩
  have det : x ∉ V := fun h => offx (info _ h).1
  have det' : y ∉ V := fun h => offy (info _ h).1
  have injg : Function.Injective g := fun _ _ e => congrArg (fun z => z.2.1) e
  apply (parts _).mpr
  refine ⟨insert x (insert y V),univ.image g,?_,?_,?_,?_⟩
  · intro z hz w hw diff
    simp only [mem_insert] at hz hw
    rcases hz with rfl|rfl|hz <;> rcases hw with rfl|rfl|hw <;>
      first | contradiction | exact xy | exact yx | exact (info _ hw).2.2.1 |
        exact (info _ hw).2.2.2.2.1 | exact (info _ hz).2.2.2.1 |
        exact (info _ hz).2.2.2.2.2 | exact inside _ hz _ hw diff
  · exact compatible.image (fun _ _ _ _ diff => ⟨rfl,diff⟩)
  · intro w hw t ht
    obtain ⟨i,_,rfl⟩ := mem_image.mp ht
    rcases mem_insert.mp hw with rfl|hw
    · simp [sees,g,offx,allowed,words]
    rcases mem_insert.mp hw with rfl|hw
    · simp [sees,g,offy,allowed,words]
    simpa [sees,g,(info _ hw).1] using verify _ (info _ hw).2.1 i
  · rw [card_insert_of_notMem (by simp [ne,det]),card_insert_of_notMem det',
      card_image_of_injective _ injg,card_univ]
    have size : V.card = r := (card_image_of_injOn inj).trans full
    omega

/-- The pair can include a vertex from the other verification bank. -/
theorem extend {x y : X} {b : Bool} (law : Local a E U)
    (ne : x ≠ y) (xy : E x y) (yx : E y x)
    (cover : covered a E x y b)
    (yes : verifies U P r (words c x y)) : reaches a E c P r := by
  obtain ⟨W,cl,full,verify⟩ := yes
  exact extend_some law ne xy yx cover.1 cover.2.1 cl full verify (fun t _ => cover.2.2 t)

end Knowing.CircuitBanks
