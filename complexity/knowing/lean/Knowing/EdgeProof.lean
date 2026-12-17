import Knowing.PanelSize

/-! # A pair of matrices that proves a label cannot be the sole output -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}

abbrev Proof (u : ℕ) := Table (Masks u) × Table (Masks u) × Pair u

def sample (q : WalshBatch (Width u)) : Jobs (Probe u) := fun z => q (query z)

def pass (f : Pack) (n : ℕ) (q : WalshBatch (Width u)) (w : Proof u) :=
  f (build n (sample q) w.1) = f (build n (sample q) w.2.1) ∧
    edge w.1 w.2.2.1 w.2.2.2 ∧ ¬ edge w.2.1 w.2.2.1 w.2.2.2

theorem sound (ok : agrees cliqueLanguage f) {q : WalshBatch (Width u)} {w : Proof u}
    (check : pass f n q w) (len : ∀ i, (q i).length ≤ n) :
    ∃ z, FormulaSAT.sat (q z) ≠ SATBits.includes (Width u) (z,target w.2.2) := by
  by_contra! all
  have only (p b) : FormulaSAT.sat (sample q (p,b)) = true ↔ b = correct w.2.2 p := by
    rw [sample,all,query_spec]
  have le : ∀ a, (sample q a).length ≤ n := fun a => len _
  obtain ⟨eq,left,right⟩ := check
  exact right ((build_reads le only).mp ((ok _ _ eq).mp ((build_reads le only).mpr left)))

variable {V : Type} {e : V → Word} {m h : V → ℕ} {r : ∀ i, WalshBatch (Width (h i))}
  {w : ∀ i, Proof (h i)}

theorem reader (len : E e h) (s : Sized e (fun i => 2^h i)) :
    Readable e (fun i => Proof (h i)) := by
  have x := item_small len s
  have t := bitReader.table (x.pair x)
  have a := (mask_reader len).pair (mask_reader len)
  exact t.pair (t.pair (a.pair a))

theorem sample_cost (len : E e h) (ask : E e r) : E e (fun i => sample (r i)) := by
  let D := fun i => Probe (h i) × Reply
  have all : Small e D := (probes len).pair (bool_small.pair bool_small)
  exact all.tabulate ((ask.up D).apply (query_cost (len.up D) (inner e D)))

theorem edge_cost {B : ∀ i, Table (Masks (h i))} {p : ∀ i, Pair (h i)}
    (hb : E e B) (hp : E e p) : Test e (fun i => edge (B i) (p i).1 (p i).2) := by
  have a := (hp.fst.fst.eq hp.snd.fst).not.and (hb.apply hp).test
  have b := (hp.snd.fst.eq hp.fst.fst).not.and (hb.apply (hp.snd.pair hp.fst)).test
  exact a.and b

theorem pass_cost (fast : ComputableInPolyTime encodeClique raw f)
    (len : E e h) (s : Sized e (fun i => 2^h i)) (size : E e m) (ask : E e r) (proof : E e w) :
    Test e (fun i => pass f (m i) (r i) (w i)) := by
  have jobs := sample_cost len ask
  have x := ((build_cost len s size jobs proof.fst).map fast).word
  have y := ((build_cost len s size jobs proof.snd.fst).map fast).word
  exact (x.eq y).and ((edge_cost proof.fst proof.snd.snd).and
    (edge_cost proof.snd.fst proof.snd.snd).not)

end Knowing.CliqueBits
