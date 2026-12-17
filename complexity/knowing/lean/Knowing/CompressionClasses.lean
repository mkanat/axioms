import Knowing.CollisionCollapse
import Knowing.CompressionSize

/-! # Polynomial equivalence classes and promise compression -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

/-- Binary version of the usual polynomial equivalence relation. -/
structure Classes (R : Related) : Prop where
  relation : Equivalence fun a c => R (a,c) = true
  fast : E paired R
  few : ∃ k, Sized unary k ∧ ∀ n, ∃ T : Finset Word, T.card ≤ k n ∧
    ∀ a : Word, a.length ≤ n → ∃ z ∈ T, R (z,a) = true

def Together (R : Related) (l : List Word) :=
  ∀ a ∈ l, ∀ c ∈ l, R (a,c) = true

/-- For b = true the target is the OR language. For b = false it is
the complement of the AND language. Correctness is only required
at Hamming distance at most one from the constant !b vector. -/
def Promise (D : Word → Bool) (b : Bool) (R : Related) (f : Encoder) (B : Set Word) :=
  ∀ (t : ℕ) (u : Fin t → Word), 0 < t → (∀ i j, R (u i,u j) = true) →
    (∀ i j, D (u i) = b → D (u j) = b → i=j) →
    (f (List.ofFn u) ∈ B ↔ ∃ i, D (u i) = b)

variable {D : Word → Bool} {b : Bool} {R : Related} {f : Encoder}
    {B : Set Word} {t : ℕ → ℕ}

theorem Classes.link (h : Classes R) {z a c : Word}
    (p : R (z,a) = true) (q : R (z,c) = true) : R (a,c) = true :=
  h.relation.trans (h.relation.symm p) q

theorem Promise.separates (h : Promise D b R f B) (cl : Classes R) : Separates D b R f := by
  intro k j u v links yes others eq
  have pos : 0 < k := Fin.pos j
  have unique (i) (p : D (u i) = b) : i = j := by
    by_contra ne
    exact (others i).1 ne p
  have left := h k u pos (fun i z => cl.link (links i).1 (links z).1)
    (fun i z hi hz => (unique i hi).trans (unique z hz).symm)
  have right := h k v pos (fun i z => cl.link (links i).2 (links z).2)
    (fun i _ hi => False.elim ((others i).2 hi))
  have mem := left.mpr ⟨j,yes⟩
  rw [eq] at mem
  obtain ⟨i,wrong⟩ := right.mp mem
  exact (others i).2 wrong

/-- A length bound on the all-negative tuples alone suffices. -/
def Short (D : Word → Bool) (R : Related) (f : Encoder) (t : ℕ → ℕ) :=
  ∀ n (l : List Word), l.length = t n → (∀ a ∈ l, a.length ≤ n) →
    Together R l → (∀ a ∈ l, D a = false) → (f l).length < t n

theorem Short.covered (short : Short D R f t) (cl : Classes R)
    (bound : Sized unary t) : Covered D R f := by
  obtain ⟨k,size,all⟩ := cl.few
  refine ⟨k,t,size,bound,fun n => ?_⟩
  obtain ⟨T,few,cover⟩ := all n
  let part := fun z => {x : Word | x.length ≤ n ∧ D x = false ∧ R (z,x) = true}
  refine ⟨T.image part,card_image_le.trans few,?_,?_⟩
  · intro x len no
    obtain ⟨z,hz,ok⟩ := cover x len
    exact ⟨part z,mem_image_of_mem part hz,len,no,ok⟩
  intro S mem
  obtain ⟨z,_,rfl⟩ := mem_image.mp mem
  have links (a) (ha : a ∈ part z) (c) (hc : c ∈ part z) : R (a,c) = true :=
    cl.link ha.2.2 hc.2.2
  refine ⟨links,t n,Nat.le_succ _,collision_of_list ?_⟩
  intro l len inside
  exact short n l len (fun a ha => (inside a ha).1)
    (fun a ha c hc => links _ (inside _ ha) _ (inside _ hc))
    (fun a ha => (inside a ha).2.1)

theorem promise_compression (hard : IsNPHard raw (language D))
    (cl : Classes R) (fast : E encodeBitChunks f) (ok : Promise D b R f B)
    (bound : Sized unary t) (short : Short D R f t) : NP = coNP :=
  collapse (hard _ Book.complete.1) cl.fast fast (ok.separates cl) (short.covered cl bound)

end Knowing.Compression
