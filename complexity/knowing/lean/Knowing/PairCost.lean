import Knowing.PairScores

/-! # From a printed table of agreement scores to a forbidden label -/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Batch Finset Pairs
open scoped Classical

namespace Fast
variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {K : ∀ i, Scores (T i)}

theorem Small.diagonal (d : Small e T) (k : E e K) :
    E e (fun i => Pairs.diagonal (K i)) := by
  let s := fun i => (univ : Finset (T i))
  have j := item e s
  exact d.sets.zsum (f:=fun i a => K i a a) (((k.over s).apply j).apply j)

theorem E.sign {b : I → Bool} (h : E e b) : E e (fun i => Pairs.sign (b i)) :=
  h.test.choose (fixed (-1:ℤ)) (fixed (1:ℤ))

theorem Small.total (d : Small e T) (k : E e K) {f : ∀ i, T i → Bool} (h : E e f) :
    E e (fun i => Pairs.total (K i) (f i)) := by
  let s := fun i => (univ : Finset (T i))
  let t := fun x : Σ i, ↥(s i) => s x.1
  have a := item e s
  have b := item (inside e s) t
  have x := (h.over s).apply a
  have y := ((h.over s).over t).apply b
  have pair := (((k.over s).apply a).over t).apply b
  exact d.sets.zsum (f:=fun i a => ∑ b, Pairs.sign (f i a) * Pairs.sign (f i b) * K i a b)
    ((d.sets.over s).zsum (f:=fun x j =>
      Pairs.sign (f x.1 x.2.val) * Pairs.sign (f x.1 j) * K x.1 x.2.val j)
      ((((x.sign.over t).zmul y.sign)).zmul pair))

theorem Small.pairReject {r : I → ℕ} {k : ∀ i, Scores (Masks (r i))}
    (d : Small e (fun i => Masks (r i))) (h : E e r) (hk : E e k) :
    E e (fun i => Pairs.reject (k i)) := by
  let G := fun i => Masks (r i)
  have a : Small (extra e G) (fun x => G x.1) := d.sets.up _
  have f : E (extra e G) (fun x => Pairs.column x.2) :=
    a.tabulate (((h.up G).up _).dot (inner _ _) ((inner e G).up _))
  have s := d.select (p:=fun i y => Pairs.total (k i) (Pairs.column y) ≤ Pairs.diagonal (k i))
    ((a.total (hk.up G) f).zle ((d.diagonal hk).up G))
  exact s.first (fun _ => can_reject _)

end Fast

variable {D : Word → Bool}

theorem PairScores.walsh (h : PairScores D) : WalshComparable D := by
  obtain ⟨r,time,b,k,fast,ok⟩ := h
  let B := fun n => WalshBatch (r n)
  have d : Small (extra unary B) (fun x => Masks (r x.1)) :=
    (time.masks b).sets.up _
  exact ⟨r,time,b,fun n q => Pairs.reject (k n q),d.pairReject (time.up B) fast,
    fun n q le => excluded _ _ (ok n q le)⟩

/-- The special case of a single pair function, independent of the batch.
The required strict advantage may be as little as one in the integer sum. -/
theorem PairScores.of_kernel {K : Word → Word → ℤ} (cost : Point raw K)
    {b : ℕ → ℕ} (size : E unary b)
    (good : ∀ (n r : ℕ), b n < Fintype.card (Masks r) → ∀ q : WalshBatch r,
      (∀ z, (q z).length ≤ n) →
        diagonal (fun x y => K (q x) (q y)) <
          total (fun x y => K (q x) (q y)) (fun z => D (q z))) :
    PairScores D := by
  let r := fun n => Nat.clog 2 (b n+1)
  have t : E unary r := size.succ.clog
  have pack := size.succ.round.bound
  let G := fun n => Masks (r n)
  let B := fun n => WalshBatch (r n)
  let S := fun x : Sigma B => G x.1
  let T := fun x : Sigma S => G x.1.1
  let table := fun n (q : B n) x y => K (q x) (q y)
  refine ⟨_,t,pack,table,?_,fun n => good n (r n) ?_⟩
  · have d : Small (extra unary B) S := (t.masks pack).sets.up B
    have u : Small (extra (extra unary B) S) T := d.sets.up S
    have words := (inner unary B).up S
    have x := (words.apply (inner _ _)).up T
    have y := (words.up T).apply (inner _ _)
    exact d.tabulate (u.tabulate ((cost.pull _ x).eval y))
  simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
  exact Nat.le_pow_clog (by decide) _

theorem equal_of_scores (h : PairScores Book.counter) : P = NP := walsh_iff.mp h.walsh

end Knowing
