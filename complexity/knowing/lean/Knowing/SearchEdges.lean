import Knowing.EdgeLists

/-! # Polynomial-time collision search on negative graphs implies P equals NP -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

variable {N : ℕ} {A : ListOut N}

def succeeds (f : Pack) (A : ListOut N) :=
  ∀ n, ∀ q : Work N n, (∀ a, (q a).length ≤ n) →
    (∀ a, FormulaSAT.sat (q a) = false) → ¬separates f n q (A ⟨n,q⟩)

theorem search_refutes (fast : ComputableInPolyTime encodeClique raw f)
    (ok : agrees cliqueLanguage f) (time : E (extra unary (Work N)) A)
    (win : succeeds f A) :
    RefutePattern false FormulaSAT.sat SATBits.includes := by
  let B := fun n => WalshBatch (Width (level N n))
  have sz : E unary (fun n => n) := input unary
  have pos := level_cost N
  have size := side_cost N
  have len := pos.up B
  have ask := inner unary B
  let make := fun i : Sigma B => (⟨i.1,sample i.2⟩ : Sigma (Work N))
  have run := time.pull make (((sz.up B).pair (sample_cost len ask)).write)
  have good := failures_cost fast len (size.up B) (sz.up B) ask run
  have rep := replies_cost len good
  let out := fun i : Sigma B => replies (failures f i.1 i.2 (A (make i)))
  let opts := fun i : Sigma B => if (out i).Nonempty then out i else univ
  have cost : E (extra unary B) opts :=
    rep.nonempty.choose rep (((places pos).card.masks (count_cost size)).sets.up B)
  have always (i) : (opts i).Nonempty := by
    unfold opts
    split
    · assumption
    exact univ_nonempty
  obtain ⟨answer,clock,valid⟩ := cost.choose always
  refine ⟨_,(places pos).card,count_cost size,fun i _ => answer i,
    fun i _ => decide (out i).Nonempty,fun _ => 0,clock.up _,rep.nonempty.decide.up _,
    constSized 0,?_,?_⟩
  · intro i _ yes
    have h := valid i
    rw [show opts i = out i from ite_eq_left (of_decide_eq_true yes)] at h
    obtain ⟨w,hw,eq⟩ := mem_image.mp h
    dsimp only
    rw [← eq]
    exact sound ok (w:=w) (mem_filter.mp hw).2
  rintro ⟨n,r⟩ ⟨small,no⟩
  have bad := win n (sample r) (fun _ => small _) (fun _ => no _)
  exact ⟨[],⟨le_rfl,fun _ => rfl⟩,decide_eq_true ((finds bad).image _)⟩

theorem search_collapse (fast : ComputableInPolyTime encodeClique raw f)
    (ok : agrees cliqueLanguage f) (time : E (extra unary (Work N)) A)
    (win : succeeds f A) : P = NP := by
  have h := search_refutes fast ok time win
  exact (Compression.pull h (Tape.formula.complete.2 _ Book.complete.1)).target SATBits.includes_time

theorem list_hard (ne : P ≠ NP) (fast : ComputableInPolyTime encodeClique raw f)
    (ok : agrees cliqueLanguage f) (time : E (extra unary (Work N)) A) :
    ∃ n, ∃ q : Work N n, (∀ a, (q a).length ≤ n) ∧
      (∀ a, FormulaSAT.sat (q a) = false) ∧ separates f n q (A ⟨n,q⟩) := by
  by_contra none
  exact ne (search_collapse fast ok time fun n q small no sep => none ⟨n,q,small,no,sep⟩)

end Knowing.CliqueBits
