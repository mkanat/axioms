import Knowing.SparseVectors

/-!
# Polynomial-time reductions that count hits in a sparse set

The threshold may depend on the entire input. The special cases are
majority (more than half) and disjunction (more than zero). The sparse
language need not be decidable.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Finset
open scoped Classical

def IsSparse (A : Word → Bool) :=
  ∃ p : ℕ → ℕ, E unary p ∧ ∀ n (s : Finset Word),
    (∀ a ∈ s, a.length ≤ n) → (s.filter (fun a => A a)).card ≤ p n

def SparseVote (D : Word → Bool) :=
  ∃ A, IsSparse A ∧ ∃ q : Sparse.Queries, E raw q ∧ ∃ c : Word → ℕ, E raw c ∧
    ∀ x, D x = true ↔ c x < ((q x).filter (fun a => A a)).card

def MajoritySparse (D : Word → Bool) :=
  ∃ A, IsSparse A ∧ ∃ q : Sparse.Queries, E raw q ∧
    ∀ x, D x = true ↔ (q x).card < 2 * ((q x).filter (fun a => A a)).card

def DisjunctiveSparse (D : Word → Bool) :=
  ∃ A, IsSparse A ∧ ∃ q : Sparse.Queries, E raw q ∧
    ∀ x, D x = true ↔ ∃ a ∈ q x, A a = true

namespace Sparse

def through (n : ℕ) := (range (n+1)).biUnion Threshold.wordsAt

theorem mem_through {x : Word} {n : ℕ} : x ∈ through n ↔ x.length ≤ n := by
  simp [through,Threshold.at_iff]

variable {q : Queries} {c : Word → ℕ}

theorem cost (hq : E raw q) (hc : E raw c) : Point raw (kernel q c) := by
  let W := fun _ : Word => Word
  have x := outer raw W
  have y := inner raw W
  have u := (fixed 2).mul hc |>.succ
  have pair := (x.fromRaw u).toInt.zmul (y.fromRaw u).toInt
  have overlap := ((x.fromRaw hq).inter (y.fromRaw hq)).card.toInt
  exact (pair.zadd overlap).congr fun i => by simp [kernel,Blocks.raw]

theorem bound (hq : E raw q) (hc : E raw c) :
    ∃ b : ℕ → ℕ, E unary b ∧ ∀ m (x : Word), x.length ≤ m → kernel q c x x ≤ (b m:ℤ) := by
  let v := fun x => (2*c x+1)^2 + (q x).card
  have time : E raw v := (((fixed 2).mul hc).succ.sq).add hq.card
  obtain ⟨b,fast,le⟩ := time.write.maxLength
  refine ⟨b,fast,fun m x len => ?_⟩
  have yes : v x ≤ b m := by rw [← length_unary (v x)]; exact le m x len
  simpa [v,kernel,pow_two] using (Int.ofNat_le.mpr yes)

end Sparse

variable {D : Word → Bool}

theorem MajoritySparse.votes (h : MajoritySparse D) : SparseVote D := by
  obtain ⟨A,sparse,q,cost,good⟩ := h
  refine ⟨A,sparse,q,cost,_,cost.card.div (fixed 2),fun x => ?_⟩
  rw [good]
  omega

theorem DisjunctiveSparse.votes (h : DisjunctiveSparse D) : SparseVote D := by
  obtain ⟨A,sparse,q,cost,good⟩ := h
  refine ⟨A,sparse,q,cost,_,fixed 0,fun x => ?_⟩
  rw [good,card_pos]
  simp [Finset.Nonempty]

theorem SparseVote.kernel (h : SparseVote D) : KernelTest D := by
  obtain ⟨A,⟨p,fast,small⟩,q,hq,c,hc,answer⟩ := h
  obtain ⟨a,time,size⟩ := hq.write.maxLength
  obtain ⟨b,cost,diag⟩ := Sparse.bound hq hc
  have w := (fixed 1).add ((fixed 4).mul (fast.pull a time.write))
  refine ⟨_,Sparse.cost hq hc,_,b,w,cost,fun n => ⟨diag n,?_⟩⟩
  let s := Sparse.through (a n)
  have le (x : Word) (len : x.length ≤ n) : q x ⊆ s :=
    fun _ hy => Sparse.mem_through.mpr ((key_le hy).trans (size n x len))
  refine ⟨_,Sparse.lifted s,fun x => Sparse.features (q x) (c x),Sparse.weights A,?_,
    fun x y _ len => Sparse.product q c s x y (le y len),
    fun x len => Sparse.margin _ _ _ _ (le x len) (answer x)⟩
  rw [Sparse.norm_weights]
  have u := small (a n) s (fun _ hx => Sparse.mem_through.mp hx)
  exact_mod_cast Nat.add_le_add_left (Nat.mul_le_mul_left 4 u) 1


def justEmpty (a : Word) := decide (a = [])

theorem sparse_empty : IsSparse justEmpty := by
  refine ⟨_,fixed 1,fun _ s _ => card_le_one.mpr ?_⟩
  intro a ha b hb
  simp [justEmpty] at ha hb
  exact ha.2.trans hb.2.symm

theorem easy_queries (h : D ∈ P) : MajoritySparse D ∧ DisjunctiveSparse D := by
  let q := fun x => if D x then ({[]} : Finset Word) else ∅
  have k : E raw q := ((input raw).runBool h).test.choose (fixed {([] : Word)}) (fixed ∅)
  refine ⟨⟨_,sparse_empty,q,k,fun x => ?_⟩,⟨_,sparse_empty,q,k,fun x => ?_⟩⟩ <;>
    cases v : D x <;> simp [justEmpty,q,v,filter_singleton]

theorem vote_iff : SparseVote Book.counter ↔ P = NP :=
  ⟨fun h => kernel_iff.mp h.kernel,fun h => (easy_queries (Book.search_iff.mp h)).1.votes⟩

theorem majority_iff : MajoritySparse Book.counter ↔ P = NP :=
  ⟨fun h => vote_iff.mp h.votes,fun h => (easy_queries (Book.search_iff.mp h)).1⟩

theorem disjunctive_iff : DisjunctiveSparse Book.counter ↔ P = NP :=
  ⟨fun h => vote_iff.mp h.votes,fun h => (easy_queries (Book.search_iff.mp h)).2⟩


theorem equal_of_sparse_hard (h : SparseVote D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := equal_of_walsh_hard h.kernel.pairs.walsh hard

end Knowing
