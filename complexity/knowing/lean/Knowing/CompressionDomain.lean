import Knowing.LogCompression

/-! # Completing a partial promise on a recognizable family of lists -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

abbrev Domain := List Word → Prop

def tag (P : Domain) (f : Encoder) (l : List Word) :=
  if P l then true :: f l else false :: encodeBitChunks l

def Restricted (D : Word → Bool) (b : Bool) (R : Related) (f : Encoder)
    (B : Set Word) (P : Domain) :=
  ∀ (t : ℕ) (u : Fin t → Word), 0 < t → P (List.ofFn u) → (∀ i j, R (u i,u j) = true) →
    (∀ i j, D (u i) = b → D (u j) = b → i=j) →
    (f (List.ofFn u) ∈ B ↔ ∃ i, D (u i) = b)

variable {D : Word → Bool} {R : Related} {f : Encoder} {b : Bool}
    {B : Set Word} {P : Domain}

theorem tag_time (test : Test encodeBitChunks P) (fast : E encodeBitChunks f) :
    E encodeBitChunks (tag P f) :=
  test.choose ((fixed [true]).concat fast) ((fixed [false]).concat (input _))

theorem nodup_time : Test encodeBitChunks (fun l : List Word => l.Nodup) := by
  apply (rowsInput.set.card.eq rowsInput.size).iff
  intro l
  exact Multiset.toFinset_card_eq_card_iff_nodup (m:=⟦l⟧)

theorem tag_same {l a : List Word} (eq : tag P f l = tag P f a) :
    l = a ∨ P l ∧ P a ∧ f l = f a := by
  by_cases p : P l <;> by_cases q : P a <;> simp [tag,p,q] at eq
  · exact Or.inr ⟨p,q,eq⟩
  exact Or.inl (encodeBitChunks_injective eq)

theorem Restricted.separates (ok : Restricted D b R f B P)
    (cl : Classes R) : Separates D b R (tag P f) := by
  intro k j u v links yes others eq
  rcases tag_same eq with same | ⟨p,q,h⟩
  · have e := List.ofFn_injective same
    exact (others j).2 (e ▸ yes)
  have unique (i) (h : D (u i) = b) : i = j := by
    by_contra ne
    exact (others i).1 ne h
  have left := ok k u (Fin.pos j) p (fun i z => cl.link (links i).1 (links z).1)
    (fun i z hi hz => (unique i hi).trans (unique z hz).symm)
  have right := ok k v (Fin.pos j) q (fun i z => cl.link (links i).2 (links z).2)
    (fun i _ hi => False.elim ((others i).2 hi))
  have mem := left.mpr ⟨j,yes⟩
  rw [h] at mem
  obtain ⟨i,wrong⟩ := right.mp mem
  exact (others i).2 wrong

theorem set_compression (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (ok : Restricted D b R f B (fun l => l.Nodup))
    {a : ℕ → ℕ} (poly : Sized unary a) (c N : ℕ)
    (short : ∀ n ≥ N, ∃ t, 0 < t ∧ t ≤ a n ∧ ∀ l : List Word, l.length = t →
      l.Nodup → (∀ x ∈ l, x.length ≤ n) → Together R l → (∀ x ∈ l, D x = false) →
      (f l).length ≤ t*(c*logWidth n)) : NP = coNP := by
  apply logarithmic hard cl (tag_time nodup_time fast) (ok.separates cl) poly (c+1) N
  intro n le
  obtain ⟨t,pos,size,out⟩ := short n le
  refine ⟨t,pos,size,fun l eq nd len same no => ?_⟩
  have h := out l eq nd len same no
  have hp : 0 < logWidth n := (Nat.lt_clog_iff_pow_lt (by decide : 1 < 2)).mpr (by simp; omega)
  change (tag (fun l => l.Nodup) f l).length ≤ _
  rw [tag,ite_eq_left nd,List.length_cons,Nat.add_mul,one_mul,Nat.mul_add]
  exact Nat.add_le_add h (Nat.mul_pos pos hp)

end Knowing.Compression
