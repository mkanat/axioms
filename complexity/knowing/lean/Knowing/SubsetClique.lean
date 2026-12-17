import Knowing.ProfileRead
import Knowing.ScreenBanks

/-! # Testing an arbitrary subset profile with the PaperLib CLIQUE language -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits CircuitBanks

variable {X A I Z : Type} [Fintype I] {n p k h : ℕ}
    {a : Rooms X (Slip (Position I) n ⊕ A)} {E : X → X → Prop}
    {N : X → Finset (Position I)} {q : Position I → Word}
    {V : Bool → View Z I} {g : Bool → Z → X} {H : A → A → Prop}

structure Built (a : Rooms X (Slip (Position I) n ⊕ A)) (E : X → X → Prop)
    (N : X → Finset (Position I)) (q : Position I → Word)
    (H : A → A → Prop) (p k h : ℕ) (V : Bool → View Z I) (g : Bool → Z → X) : Prop where
  law : Local a E (filled q n H)
  link : ∀ b, Outside a E N b (V b) (g b)
  len : ∀ j, (q j).length ≤ n
  limit : Capped H p
  budget : Capped E (slots (Position I) n p+h)
  room : ∀ b x y, a.role x ≠ some b → a.role y ≠ some b → x ≠ y → Fits a E H p b x y
  triples : ∀ b (S : Finset Z), S.card = 3 → ((V b).label S).card+h < k+2
  pairs : ∀ b, ∀ e ∈ (V b).edges, e.card = 2
  small : h < k+2
  pos : 0 < k

variable [Fintype X] [Code (X ⊕ Position I)]

def request (a : Rooms X (Slip (Position I) n ⊕ A)) (E : X → X → Prop)
    (N : X → Finset (Position I)) (q : Position I → Word) (p k : ℕ) :=
  instanceOf (board a E N (watch q n)) (slots (Position I) n p+k+2)

theorem decision (ok : Built a E N q H p k h V g)
    (sparse : (truths q).card ≤ k) :
    request a E N q p k ∈ cliqueLanguage ↔
      (truths q).card = k ∧ reports a E N (truths q) := by
  rw [request,accepts_iff]
  exact ⟨recover_guards ok.law (filled_cost ok.len ok.limit) ok.budget
      ok.small (three_guard_bound ok.link ok.triples) sparse,
    fun yes => from_report ok.law yes.1
      (fun _ _ _ l r ne => supply q (ok.room _ _ _ l r ne)) yes.2⟩

theorem empty_case (ok : Built a E N q H p k h V g)
    (neg : ∀ j, FormulaSAT.sat (q j) = false) :
    request a E N q p k ∉ cliqueLanguage := by
  have no : truths q = ∅ := by simp [truths,neg]
  have eq := decision ok (by simp [no])
  exact fun yes => ok.pos.ne (by simpa [no] using (eq.mp yes).1)

theorem subset_case (ok : Built a E N q H p k h V g)
    {b : Bool} {L : Finset I} (len : L.card = k) (one : truths q = marked b L) :
    request a E N q p k ∈ cliqueLanguage ↔ (V b).profile k L := by
  have sz : (truths q).card = k := by rw [one,marked_card,len]
  rw [decision ok sz.le,and_iff_right sz,one]
  exact (ok.link b).matches_profile (ok.pairs b) ok.pos len

end Knowing.GuardProfile
