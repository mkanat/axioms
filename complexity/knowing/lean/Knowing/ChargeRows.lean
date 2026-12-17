import Knowing.ClauseTicket
import Knowing.CircuitBanks

/-! # Each false guard that is used costs at least one separate row -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits CircuitBanks
abbrev Slip (J : Type) (n : ℕ) := Row J n × Bool × Fin 3
variable {J : Type} {n : ℕ} {q : J → Word} {W : Finset (Slip J n)}

def consistent (q : J → Word) (a b : Slip J n) :=
  a.1 ≠ b.1 ∧ (a.1.1 = b.1.1 → a.2.1 = true → b.2.1 = true →
    agreeAt (SATBits.read (q a.1.1)) a.1.2.val b.1.2.val a.2.2 b.2.2)

def admits (q : J → Word) (t : Slip J n) (j : J) :=
  t.1.1 = j → t.2.1 = true ∧ Tape.formula.valid (q j) = true

theorem separate (ok : compatible (consistent q) W) :
    Set.InjOn Prod.fst (W : Set (Slip J n)) :=
  fun _ hx _ hy h => by_contra fun ne => (ok _ hx _ hy ne).1 h

theorem full_yes (len : ∀ j, (q j).length ≤ n) (ok : compatible (consistent q) W)
    {j : J} (see : ∀ t ∈ W, admits q t j)
    (full : ∀ i : Fin (n+1), (j,i) ∈ W.image Prod.fst) :
    FormulaSAT.sat (q j) = true := by
  have there (i : Fin (n+1)) : ∃ v, ((j,i),v) ∈ W := by
    obtain ⟨⟨a,v⟩,h,eq⟩ := mem_image.mp (full i)
    exact ⟨v,(show a = (j,i) from eq) ▸ h⟩
  choose v hv using there
  have all (i) := see _ (hv i) rfl
  have valid := (all 0).2
  have fits : (SATBits.read (q j)).clauses.length ≤ n := by
    have le := one_add_six_mul_clauses_le_length_encodeThreeSAT (SATBits.read (q j))
    rw [show encodeThreeSAT (SATBits.read (q j)) = q j from of_decide_eq_true valid] at le
    exact (show (SATBits.read (q j)).clauses.length ≤ (q j).length by omega).trans (len _)
  refine (SATBits.yes_iff _).mpr ⟨use_literals (p:=fun i => (v i).2) fits ?_,valid⟩
  intro i k
  by_cases eq : i = k
  · subst k
    exact fun _ _ _ => rfl
  exact (ok _ (hv i) _ (hv k) (by simp [eq])).2 rfl (all i).1 (all k).1

variable [Fintype J]

def truths (q : J → Word) := univ.filter fun j => FormulaSAT.sat (q j) = true

theorem losses (len : ∀ j, (q j).length ≤ n) (ok : compatible (consistent q) W)
    (G : Finset J) (see : ∀ t ∈ W, ∀ j ∈ G, admits q t j) :
    W.card + (G \ truths q).card ≤ Fintype.card (Row J n) := by
  let D := (W.image Prod.fst)ᶜ
  have sub : G \ truths q ⊆ D.image Prod.fst := by
    intro j hj
    obtain ⟨hg,no⟩ := mem_sdiff.mp hj
    have miss : ∃ i, (j,i) ∉ W.image Prod.fst := by
      by_contra! full
      exact no (mem_filter.mpr ⟨mem_univ _,full_yes len ok (fun _ h => see _ h _ hg) full⟩)
    obtain ⟨i,hi⟩ := miss
    exact mem_image.mpr ⟨(j,i),mem_compl.mpr hi,rfl⟩
  have le : (G \ truths q).card ≤ D.card := (card_le_card sub).trans card_image_le
  have cap := card_le_univ (W.image Prod.fst)
  unfold D at le
  rw [card_compl,card_image_of_injOn (separate ok)] at le
  rw [card_image_of_injOn (separate ok)] at cap
  omega


theorem all_truths (q : J → Word) (n : ℕ) :
    ∃ W : Finset (Slip J n), compatible (consistent q) W ∧
      W.card = Fintype.card (Row J n) ∧ ∀ t ∈ W, ∀ i ∈ truths q, admits q t i := by
  have options (j : J) : ∃ p : Fin (n+1) → Fin 3,
      FormulaSAT.sat (q j) = true → ∀ i l,
        agreeAt (SATBits.read (q j)) i.val l.val (p i) (p l) := by
    by_cases h : FormulaSAT.sat (q j) = true
    · obtain ⟨p,hp⟩ := choose_literals (n:=n) ((SATBits.yes_iff _).mp h).1
      exact ⟨p,fun _ => hp⟩
    exact ⟨fun _ => 0,fun yes => False.elim (h yes)⟩
  choose p hp using options
  let pick : Row J n → Slip J n := fun a => (a,FormulaSAT.sat (q a.1),p a.1 a.2)
  have inj : Function.Injective pick := fun _ _ eq => congrArg Prod.fst eq
  refine ⟨univ.image pick,compatible.image ?_,(card_image_of_injective _ inj).trans card_univ,?_⟩
  · rintro ⟨j,i⟩ _ ⟨z,l⟩ _ ne
    refine ⟨ne,?_⟩
    intro eq yes _
    change j = z at eq
    subst z
    exact hp j yes i l
  intro t ht j hj h
  obtain ⟨a,_,rfl⟩ := mem_image.mp ht
  change a.1 = j at h
  have y := (mem_filter.mp hj).2
  exact ⟨by simpa [pick,h] using y,((SATBits.yes_iff _).mp y).2⟩

end Knowing.GuardProfile
