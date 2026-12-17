import Knowing.GraphDual

/-! # Printing a list on which the compressor loses an edge -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

variable {N : ℕ}

abbrev Work (N : ℕ) := fun n => Jobs (Probe (level N n))
abbrev ListOut (N : ℕ) :=
  ∀ i : Sigma (Work N), Finset (Table (Masks (level N i.1)))

def separates (f : Pack) (n : ℕ) (q : Jobs (Probe u)) (s : Finset (Table (Masks u))) :=
  ∀ B ∈ s, ∀ D ∈ s, f (build n q B) = f (build n q D) →
    ∀ x y, edge B x y → edge D x y

def trials (s : Finset (Table (Masks u))) : Finset (Proof u) :=
  s ×ˢ (s ×ˢ univ)

def failures (f : Pack) (n : ℕ) (r : WalshBatch (Width u)) (s : Finset (Table (Masks u))) :=
  (trials s).filter (pass f n r)

theorem finds {r : WalshBatch (Width u)} {s : Finset (Table (Masks u))}
    (bad : ¬separates f n (sample r) s) :
    (failures f n r s).Nonempty := by
  unfold separates at bad
  push Not at bad
  obtain ⟨B,hB,D,hD,eq,x,y,left,right⟩ := bad
  refine ⟨(B,D,(x,y)),mem_filter.mpr ⟨?_,eq,left,right⟩⟩
  exact mem_product.mpr ⟨hB,mem_product.mpr ⟨hD,mem_univ _⟩⟩

variable {V : Type} {e : V → Word} {m h : V → ℕ} {r : ∀ i, WalshBatch (Width (h i))}
  {s : ∀ i, Finset (Table (Masks (h i)))}

theorem failures_cost (fast : ComputableInPolyTime encodeClique raw f)
    (len : E e h) (dims : E e (fun i => 2^h i)) (size : E e m)
    (ask : E e r) (tables : E e s) :
    E e (fun i => failures f (m i) (r i) (s i)) := by
  have x := item_small len dims.bound
  have t : E e (fun i => trials (s i)) := tables.product (tables.product (x.pair x).sets)
  let a := fun i => trials (s i)
  exact t.filter (p:=fun i => pass f (m i) (r i)) (pass_cost fast (len.over a)
    (dims.over a).bound (size.over a) (ask.over a) (item e a))

def replies (w : Finset (Proof u)) := w.image (fun a => target a.2.2)

theorem replies_cost {a : ∀ i, Finset (Proof (h i))} (len : E e h) (set : E e a) :
    E e (fun i => replies (a i)) :=
  set.image (f:=fun _ w => target w.2.2) (target_cost (len.over a) (item e a).snd.snd)

end Knowing.CliqueBits
