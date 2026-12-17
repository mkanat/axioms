import Knowing.LiteralPick

/-! # Choosing one consistent answer per bit comparison -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev Reply := Bool × Bool
abbrev Row (I : Type) (n : ℕ) := I × Fin (n+1)
abbrev Ticket (I : Type) (n : ℕ) := Row I n × Reply × Fin 3
abbrev Jobs (I : Type) := I × Reply → Word

variable {I : Type} {n : ℕ} {q : Jobs I}

def checks (q : Jobs I) (a b : Ticket I n) :=
  a.1 ≠ b.1 ∧ (a.1.1 = b.1.1 → a.2.1 = b.2.1 ∧
    agreeAt (SATBits.read (q (a.1.1,a.2.1))) a.1.2.val b.1.2.val a.2.2 b.2.2)

def valid (q : Jobs I) (v : Ticket I n) :=
  Tape.formula.valid (q (v.1.1,v.2.1)) = true

theorem unique_row {W : Finset (Ticket I n)} (h : compatible (checks q) W) :
    Set.InjOn Prod.fst (W : Set (Ticket I n)) :=
  fun _ ha _ hb eq => by_contra fun ne => (h _ ha _ hb ne).1 eq

theorem row_agree {W : Finset (Ticket I n)} (h : compatible (checks q) W)
    {a b : Ticket I n} (ha : a ∈ W) (hb : b ∈ W) (same : a.1.1 = b.1.1) :
    a.2.1 = b.2.1 ∧
      agreeAt (SATBits.read (q (a.1.1,a.2.1))) a.1.2.val b.1.2.val a.2.2 b.2.2 := by
  by_cases eq : a = b
  · subst b
    exact ⟨rfl,fun _ _ _ => rfl⟩
  exact (h a ha b hb eq).2 same

variable [Fintype I]

theorem ticket_cap (q : Jobs I) (W : Finset (Ticket I n)) (h : compatible (checks q) W) :
    W.card ≤ Fintype.card (Row I n) := by
  have bound := card_le_univ (W.image Prod.fst)
  rwa [card_image_of_injOn (unique_row h)] at bound

theorem all_rows {W : Finset (Ticket I n)} (h : compatible (checks q) W)
    (size : W.card = Fintype.card (Row I n)) (a : Row I n) :
    ∃ t, (a,t) ∈ W := by
  have cover : W.image Prod.fst = univ :=
    eq_univ_of_card _ ((card_image_of_injOn (unique_row h)).trans size)
  obtain ⟨⟨j,t⟩,mem,rfl⟩ := mem_image.mp (show a ∈ W.image Prod.fst by rw [cover]; simp)
  exact ⟨t,mem⟩

def supplies (n : ℕ) (q : Jobs I) (P : I → Reply → Prop) :=
  ∃ W : Finset (Ticket I n), compatible (checks q) W ∧ W.card = Fintype.card (Row I n) ∧
    ∀ v ∈ W, valid q v ∧ P v.1.1 v.2.1

theorem supplies_iff (len : ∀ a, (q a).length ≤ n) (P : I → Reply → Prop) :
    supplies n q P ↔ ∀ i, ∃ b, FormulaSAT.sat (q (i,b)) = true ∧ P i b := by
  constructor
  · rintro ⟨W,h,size,read⟩ i
    choose v hv using all_rows h size
    let b := (v (i,0)).1
    obtain ⟨ok,other⟩ := read _ (hv (i,0))
    change Tape.formula.valid (q (i,b)) = true at ok
    refine ⟨b,(SATBits.yes_iff _).mpr ⟨?_,ok⟩,other⟩
    have fits : (SATBits.read (q (i,b))).clauses.length ≤ n := by
      have le := one_add_six_mul_clauses_le_length_encodeThreeSAT (SATBits.read (q (i,b)))
      rw [show encodeThreeSAT (SATBits.read (q (i,b))) = q (i,b) from of_decide_eq_true ok] at le
      exact (show (SATBits.read (q (i,b))).clauses.length ≤ (q (i,b)).length by omega).trans (len _)
    apply use_literals (p:=fun j => (v (i,j)).2) fits
    intro j k
    have eq : b = (v (i,j)).1 := (row_agree h (hv (i,0)) (hv (i,j)) rfl).1
    rw [eq]
    exact (row_agree h (hv (i,j)) (hv (i,k)) rfl).2
  intro all
  choose b hb using all
  have chooseRow (i) := choose_literals (n:=n) ((SATBits.yes_iff _).mp (hb i).1).1
  choose l hl using chooseRow
  let tag : Row I n → Ticket I n := fun a => (a,b a.1,l a.1 a.2)
  have inj : Function.Injective tag := fun _ _ eq => congrArg Prod.fst eq
  refine ⟨univ.image tag,compatible.image ?_,?_,?_⟩
  · rintro ⟨i,j⟩ _ ⟨s,k⟩ _ ne
    refine ⟨ne,?_⟩
    intro eq
    change i = s at eq
    subst s
    exact ⟨rfl,hl i j k⟩
  · rw [card_image_of_injective _ inj,card_univ]
  intro a ha
  obtain ⟨x,_,rfl⟩ := mem_image.mp ha
  exact ⟨((SATBits.yes_iff _).mp (hb x.1).1).2,(hb _).2⟩

end Knowing.CliqueBits
