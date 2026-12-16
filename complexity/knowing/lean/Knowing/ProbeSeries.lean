import Knowing.ProbeExpansion
import Knowing.SignedAtoms

/-! # Computing all coefficients and labels on the two binary tapes -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

variable {I : Type} {e : I → Word} {n : I → ℕ} {y : I → Sheet}
    {ask : Processor} {post : Output} {q k : ℕ → ℕ}

def binomial (q k : ℕ → ℕ) (n : ℕ) := (q n + k n).choose (k n)

def series (q k : ℕ → ℕ) (ask : Processor) (post : Output) : Atoms Term (ℕ × Addresses) where
  row x := terms (q x.length) (k x.length)
  label x t := (x.length, support ask x t)
  weight x t := coeff post x (q x.length) t

theorem flags_cost (size : E e n) (yes : E e y) :
    E e (fun i => flags (n i) (y i)) :=
  bits (f:=fun i j => decide (j.val ∈ y i))
    size ((yes.ix n).mem (atIndex _ _).val).decide

theorem signs_cost (h : E e n) :
    E e (fun i => (-1:ℤ)^(n i)) := by
  apply (((h.mod (fixed 2)).eq (fixed 0)).choose (fixed (1:ℤ)) (fixed (-1:ℤ))).congr
  intro i
  simp only [neg_one_pow_eq_ite,Nat.even_iff]

theorem row_cost (qcost : E unary q) (kcost : E unary k)
    (small : Sized unary (binomial q k)) :
    E raw (series q k ask post).row := by
  have qs := (qcost.pull _ (input raw).length.write)
  have ks := (kcost.pull _ (input raw).length.write)
  have sz : Sized raw (fun x : Word => ((range (q x.length)).card+k x.length).choose (k x.length)) := by
    obtain ⟨p,hp⟩ := small
    exact ⟨p,fun x => by simpa only [length_unary,binomial,card_range,raw,id_eq] using hp x.length⟩
  have a := thin_sets qs.range ks sz
  exact a.product a

theorem label_cost (queries : Point raw ask) :
    Point raw (series q k ask post).label := by
  let E₀ := extra raw (fun _ => Term)
  let u := fun x : Σ _ : Word, Term => x.2.1 ∪ x.2.2
  have t := inner raw (fun _ => Term)
  have ht : E E₀ u := t.fst.union t.snd
  have h := flags_cost (item E₀ u) (t.fst.over u)
  exact (outer raw (fun _ => Term)).length.pair (ht.image
    (f:=fun x => address ask x.1 x.2.1) (((queries.up _).over u).eval h))

theorem weight_cost (qcost : E unary q) (out : Point raw post) :
    Point raw (series q k ask post).weight := by
  have t := inner raw (fun _ => Term)
  have n := qcost.pull _ (outer raw (fun _ => Term)).length.write
  have last := (out.up _).eval (flags_cost n t.fst)
  exact ((t.snd.inter t.fst).eq (fixed (∅ : Sheet))).choose
    (last.sign.zmul (signs_cost t.snd.card)) (fixed (0:ℤ))

theorem unit_weights (x : Word) (t : Term) :
    ((series q k ask post).weight x t).natAbs ≤ 1 := by
  simp only [series,coeff]
  split
  · rcases neg_one_pow_eq_or ℤ t.2.card with h|h <;>
      cases a : post x (flags (q x.length) t.1) <;> simp [Pairs.sign,h]
  · simp

end Knowing.Probes
