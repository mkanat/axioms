import Knowing.BitEvidence

/-! # A polynomial tape verifier for two tables and six digits -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch RoundProof

variable {V : Type} {e : V → Word} {n u d : V → ℕ}

theorem read_fin (len : E e d) (pos : ∀ i, 0 < d i) :
    Readable e (fun i => Fin (d i)) := by
  let read := fun i (w : Word) => (⟨min w.length (d i-1),lt_of_le_of_lt
    (min_le_right ..) (Nat.sub_lt (pos i) (by decide))⟩ : Fin (d i))
  have a := (inner e (Proofs V)).length.min ((len.sub (fixed 1)).up _)
  refine ⟨read,d,a,len.bound,fun i j => ⟨unary j.val,⟨?_,by simp⟩,?_⟩⟩
  · simp
  apply Fin.ext
  simp [read,min_eq_left (show j.val ≤ d i-1 by omega)]

theorem read_witness (len : E e d) (pos : ∀ i, 0 < d i) :
    Readable e (fun i => Evidence (d i)) := by
  have x := bitReader.table (triple_small len)
  exact x.pair (x.pair ((read_fin len pos).table digit_small))

variable {f : Pack} {q : ∀ i, WalshBatch (Width (u i))} {w : ∀ i, Evidence (Alphabet (u i))}

theorem select_cost (h : E e u) (s : Sized e (fun i => 2^u i)) (hq : E e q) :
    E e (fun i => select (q i)) := by
  let A := fun i => Addr (Alphabet (u i))
  have j := query_cost (h.up A) ((h.pow_two s).up A).bound (inner e A)
  exact (addr_small (h.masks s).card).tabulate ((hq.up A).apply j)

theorem encoder_cost (fast : ComputableInPolyTime encodeThreeSAT raw f) :
    E encodeThreeSAT f :=
  ⟨_,Tape.formula.readP.comp fast,fun F => congrArg f (Tape.formula.roundtrip F)⟩

theorem pass_cost (fast : ComputableInPolyTime encodeThreeSAT raw f)
    (h : E e u) (s : Sized e (fun i => 2^u i)) (hn : E e n) (hq : E e q) (hw : E e w) :
    Test e (fun i => pass f (n i) (q i) (w i)) := by
  have qs := select_cost h s hq
  have len := (h.masks s).card
  have a := (encoder_cost fast).pull _ (board_cost len hn qs hw.fst)
  have b := (encoder_cost fast).pull _ (board_cost len hn qs hw.snd.fst)
  exact (a.eq b).and ((allowed_cost len hw.fst hw.snd.snd).and
    (allowed_cost len hw.snd.fst hw.snd.snd).not)

end Knowing.SATBits
