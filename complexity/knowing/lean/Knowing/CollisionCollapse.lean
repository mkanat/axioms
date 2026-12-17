import Knowing.CollisionPull
import Knowing.CollisionTime
import Knowing.CollisionCover

/-! # Certified exclusions from collisions imply a uniform collapse -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D : Word → Bool} {b : Bool} {R : Related} {f : Encoder}

theorem refute_of_supply {m r : ℕ → ℕ} (rel : E paired R) (fast : E encodeBitChunks f)
    (correct : Separates D b R f) (len : E unary m) (width : E unary r)
    (count : Sized unary (fun n => 2^r n))
    (supply : ∀ n (q : WalshBatch (r n)), (∀ i, (q i).length ≤ n) →
      (∀ i, D (q i) = false) → ∃ w : Evidence (Masks (r n)) (m n), Pass q R f w) :
    RefutePattern true D (single b) := by
  let B := fun n => WalshBatch (r n)
  let W := Proofs (Sigma B)
  obtain ⟨read,budget,time,sized,onto⟩ :=
    (read_evidence width len).up B
  have live := (time.up W).eval (inner _ W)
  have verify := check_cost rel fast ((len.up B).up W) ((inner unary B).up W) live
  refine ⟨r,width,count,fun x l => answer (read x l),
    fun x l => decide (Pass x.2 R f (read x l)),_,answer_cost live,verify.decide,sized,?_,?_⟩
  · intro x l ok _
    exact Pass.excludes (of_decide_eq_true ok) correct
  rintro ⟨n,q⟩ ⟨fits,no⟩
  obtain ⟨w,accepted⟩ := supply n q fits no
  obtain ⟨l,short,eq⟩ := onto ⟨n,q⟩ w
  exact ⟨l,short,decide_eq_true (eq.symm ▸ accepted)⟩

theorem refute (rel : E paired R) (fast : E encodeBitChunks f)
    (correct : Separates D b R f) (small : Covered D R f) :
    RefutePattern true D (single b) := by
  obtain ⟨k₀,m₀,ks,ms,all⟩ := small
  obtain ⟨k,clk,hk⟩ := ks.majorant
  obtain ⟨m,len,hm⟩ := ms.majorant
  let r := fun n => Nat.clog 2 (k n*(m n+1)+1)
  have many (n) : k n*(m n+1) < Fintype.card (Masks (r n)) := by
    simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
    exact Nat.le_pow_clog (by decide) _
  have cost := (clk.mul len.succ).succ
  refine refute_of_supply rel fast correct len cost.clog cost.round.bound ?_
  exact fun n q fits no => ((all n).mono (hk n) (hm n)).accepts (many n) (q:=q) fits no

/-- Only collision existence on certain negative inputs is needed.
In particular the output length can be unbounded on positive inputs
apart from the polynomial clock. -/
theorem collapse
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D))
    (rel : E paired R) (fast : E encodeBitChunks f)
    (correct : Separates D b R f) (small : Covered D R f) :
    NP = coNP :=
  (pull (refute rel fast correct small) hard).target (single_fast b)

end Knowing.Compression
