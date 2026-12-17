import Knowing.PrefixExtension

/-! # Small supports for sound two-premise inferences -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X L : Type} [DecidableEq X]

structure Layout (X L : Type) [DecidableEq X] where
  rows : Finset X
  g : X → Finset X
  go : X → Bool → L → L
  rank : X → ℕ
  D : ℕ
  w : ℕ
  pos : 1 ≤ D
  degree : ∀ x ∈ rows, (g x).card ≤ D
  later : ∀ x ∈ rows, ∀ y ∈ g x, rank x < rank y
  expand : ∀ C ⊆ rows, C.card ≤ 2 * (D*w) + w → 4 * C.card ≤ (C.biUnion g).card

variable {R : Layout X L} {P Q T : (X → Row X L) → Prop}

/-- The current line depends on at most w rows. A line already made true
by fixed constants has an empty set of dependencies. -/
def Local (R : Layout X L) (P : (X → Row X L) → Prop) :=
  ∃ S ⊆ R.rows, S.card ≤ R.w ∧ ∀ (s t : X → Row X L), (∀ x ∈ S, t x = s x) → P t → P s

/-- The clauses need only hold when the designated rows and their immediate
children obey the edge constraints. -/
def Supported (R : Layout X L) (P : (X → Row X L) → Prop) :=
  ∃ C ⊆ R.rows, C.card ≤ R.D * R.w ∧ ∀ s, Legal R.g R.go C s → P s

theorem supported_input {S : Finset X} (sub : S ⊆ R.rows) (small : S.card ≤ R.w)
    (valid : ∀ s, Legal R.g R.go S s → P s) : Supported R P :=
  ⟨S,sub,small.trans ((one_mul R.w).symm.le.trans
    (Nat.mul_le_mul_right R.w R.pos)),valid⟩

/-- The new support is found inside the union of the old supports and the
visible rows of the conclusion. No global optimization is required. -/
theorem combine (left : Supported R P) (right : Supported R Q)
    (small : Local R T) (sound : ∀ s, P s → Q s → T s) : Supported R T := by
  obtain ⟨A,ha,ca,pa⟩ := left
  obtain ⟨B,hb,cb,pb⟩ := right
  obtain ⟨S,hs,cs,pt⟩ := small
  let U := (A ∪ B) ∪ S
  have ok : U ⊆ R.rows := union_subset (union_subset ha hb) hs
  have room : U.card ≤ 2 * (R.D*R.w) + R.w := by
    have h := (card_union_le (A ∪ B) S).trans (Nat.add_le_add_right (card_union_le A B) _)
    unfold U
    omega
  have expansion (C) (inc : C ⊆ U) : 4 * C.card ≤ (C.biUnion R.g).card :=
    R.expand C (inc.trans ok) ((card_le_card inc).trans room)
  obtain ⟨C,sc,cu,cost,fresh⟩ := local_support (S:=S) (U:=U) subset_union_right
    (fun x hx => R.degree x (hs hx)) expansion
  refine ⟨C,cu.trans ok,cost.trans (Nat.mul_le_mul_left _ cs),?_⟩
  intro s h
  obtain ⟨t,legal,agree⟩ := h.extend fresh R.rank (fun x hx => R.later x (ok hx))
  apply pt s t (fun x hx => agree x (sc hx))
  exact sound t (pa t (legal.shrink (subset_union_left.trans subset_union_left)))
    (pb t (legal.shrink (subset_union_right.trans subset_union_left)))

theorem no_contradiction [Nonempty X] [Nonempty L] (R : Layout X L) :
    ¬ Supported R (fun _ => False) := by
  obtain ⟨x⟩ := ‹Nonempty X›
  obtain ⟨v⟩ := ‹Nonempty L›
  rintro ⟨C,sub,bound,bad⟩
  have exists_state : ∃ s : X → Row X L, Legal R.g R.go ∅ s :=
    ⟨fun _ => ⟨v,fun _ => x⟩,by simp [Legal]⟩
  obtain ⟨s,init⟩ := exists_state
  have ex (B) (bc : B ⊆ C) : 4 * B.card ≤ (B.biUnion R.g).card :=
    R.expand B (bc.trans sub) ((card_le_card bc).trans (by omega))
  obtain ⟨A,_,_,size,fresh⟩ := local_support (S:=∅) (U:=C) (D:=R.D) (empty_subset _)
    (by simp) ex
  have eq : A = ∅ := card_eq_zero.mp (by simpa using size)
  rw [eq] at fresh
  obtain ⟨t,h,_⟩ := init.extend fresh R.rank (fun z hz => R.later z (sub hz))
  exact bad t h

end Knowing.PrefixProof
