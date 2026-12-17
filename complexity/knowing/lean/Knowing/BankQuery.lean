import Knowing.WiredTicket
import Knowing.PublicCollision

/-! # Exact edge probes and certificates on PaperLib graphs -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

open Blocks Fast Computability

variable {X I : Type} [Fintype X] [Fintype I] [Code (X ⊕ Key I Symbol)]
    {q : Jobs (I × Fin 5)} {n m h : ℕ}
    {a : Rooms X (Work I n m)} {E : X → X → Prop} {c : X → I → Symbol}

def challenge (a : Rooms X (Work I n m)) (E : X → X → Prop) (c : X → I → Symbol)
    (q : Jobs (I × Fin 5)) :=
  query a E c (relax (wired q) m) (Count I n m)

theorem blank [Nonempty I]
    (law : Local a E (pad (checks q) m)) (small : Small a E h)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (len : ∀ t, (q t).length ≤ n) (empty : ∀ t, FormulaSAT.sat (q t) = false) :
    challenge a E c q ∉ cliqueLanguage :=
  negative law (bounded q n m) small sep many (no_output len m empty)

theorem edge_answer {x y : X}
    (law : Local a E (pad (checks q) m)) (small : Small a E h)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (ne : x ≠ y) (room : ∃ b, covered a E x y b)
    (len : ∀ t, (q t).length ≤ n)
    (one : ∀ i j b, FormulaSAT.sat (q ((i,j),b)) = true ↔
       b = observe (words c x y i) j) :
    challenge a E c q ∈ cliqueLanguage ↔ E x y ∧ E y x :=
  reads law (bounded q n m) small sep many ne room (one_output len m _ one)


open PublicFilter

/-- A table may fail the clique and coverage checks, or the compressed
output on that table may err. All three possibilities count as bad. -/
theorem recover {D Y : Type} (F : CliqueInstance → Y) (target : Set Y)
    (edges : D → X → X → Prop) (S B : Finset D) (bit : D → Bool) {x y : X}
    (law : ∀ t ∈ S, Local a (edges t) (pad (checks q) m))
    (small : ∀ t ∈ S, t ∉ B → Small a (edges t) h)
    (room : ∀ t ∈ S, t ∉ B → ∃ b, covered a (edges t) x y b)
    (correct : ∀ t ∈ S, t ∉ B → (F (challenge a (edges t) c q) ∈ target ↔
      challenge a (edges t) c q ∈ cliqueLanguage))
    (read : ∀ t ∈ S, (edges t x y ∧ edges t y x) ↔ bit t = true)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I) (ne : x ≠ y)
    (len : ∀ t, (q t).length ≤ n)
    (one : ∀ i j b, FormulaSAT.sat (q ((i,j),b)) = true ↔
       b = observe (words c x y i) j) :
    determines (fun t => F (challenge a (edges t) c q)) S bit B := by
  have decode (t) (ht : t ∈ S) (safe : t ∉ B) :
      F (challenge a (edges t) c q) ∈ target ↔ bit t = true :=
    (correct t ht safe).trans ((edge_answer (law _ ht) (small _ ht safe)
      sep many ne (room _ ht safe) len one).trans (read _ ht))
  intro t ht u hu eq good good'
  apply Bool.eq_iff_iff.mpr
  have l := decode t ht good
  have r := decode u hu good'
  dsimp only at eq
  rw [eq] at l
  exact l.symm.trans r

end Knowing.CircuitBanks
