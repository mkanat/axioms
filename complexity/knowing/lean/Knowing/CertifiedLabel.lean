import Knowing.RoundSizes

/-! # A polynomial certificate of an impossible label for sparse adaptive queries -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

open Probes

abbrev Attempt (r t u w m d : ℕ) :=
  Masks r × Maps r t u × Tree (Fin m) (Masks w) (Seed r t u) d

abbrev Input (r t u : ℕ) := Maps r t u × Seed r t u

variable {V : Type} {e : V → Word} {r t u w m : V → ℕ}
    {d : ℕ} {a : ℕ → Addresses} {q : ℕ → ℕ} {ask : Processor} {post : Output}
    {D : Word → Bool}

def check {r t u w m d : ℕ} (ask : Processor) (post : Output) (q : ℕ → ℕ)
    (word : Input r t u → Word) (z : Attempt r t u w m d) :=
  Valid (circuit w (fun x => word (z.2.1,x)) ask post q)
    (fun x => column z.2.1 x z.1) [] z.2.2

theorem obtainable {r t w m b : ℕ} (fit : Fits a q b r t w m d)
    (ask : Processor) (post : Output) (word : Input r t (alphabet t) → Word) :
    ∃ z : Attempt r t (alphabet t) w m d, check ask post q word z := by
  obtain ⟨c,ok⟩ := label_test r fit.pos (alpha_large _) d fit.budget fit.labels
  obtain ⟨l,T,yes⟩ := ok (circuit w (fun x => word (c,x)) ask post q) []
  exact ⟨(l,c,T),yes⟩

theorem valid_label {r t u w m b : ℕ} (fit : Fits a q b r t w m d)
    (answers : ∀ x : Word, D x = post x (transcript (Probes.lookup (a x.length))
      ask x (q x.length))) {word : Input r t u → Word}
    (bound : ∀ z, (word z).length ≤ b) {z : Attempt r t u w m d} (pass : check ask post q word z) :
    ∃ y, D (word y) ≠ column y.1 y.2 z.1 := by
  have many : Fintype.card (Slot w) * (joint a b).card < Fintype.card (Fin m) := by
    rw [Fintype.card_fin]; exact fit.many
  have : Nonempty (Fin m) := Fintype.card_pos_iff.mp (Nat.zero_le _ |>.trans_lt many)
  let W := fun x => word (z.2.1,x)
  have ok : ∀ x, (W x).length ≤ b := fun x => bound _
  obtain ⟨x,_,bad⟩ := sound (local_reply ok) many pass
  have eq := execute (word:=W) (w:=w) (d:=d) answers (fun x => fit.enough _ (ok x)) x
  exact ⟨(z.2.1,x),fun e => bad (eq.trans e)⟩

theorem cost_of_check (d : ℕ) (nr : E e r) (nt : E e t) (nu : E e u)
    (nw : E e w) (nm : E e m) (size : Sized e (fun i => 2^w i))
    (questions : Point raw ask) (last : Point raw post) (count : E unary q)
    {word : ∀ i, Input (r i) (t i) (u i) → Word} (run : Point e word)
    {z : ∀ i, Attempt (r i) (t i) (u i) (w i) (m i) d} (read : E e z) :
    Test e (fun i => check ask post q (word i) (z i)) := by
  let A := fun i => Seed (r i) (t i) (u i)
  have js : Small e (fun i => Fin (m i)) := nm.finset
  have steps : Small e (fun i => Fin (w i)) := nw.finset
  have zs := nw.masks size
  have slots : Small e (fun i => Slot (w i)) := steps.pair zs
  have x := inner e A
  have c := read.snd.fst.up A
  have src : Point e (fun i (x : A i) => word i ((z i).2.1,x)) := (run.up A).eval (c.pair x)
  have ok := circuit_cost nw src questions last count
  have goal : Point e (fun i (x : A i) => column (z i).2.1 x (z i).1) :=
    column_cost (nr.up A) (nt.up A) (nu.up A) c x (read.fst.up A)
  exact valid_cost js zs slots ok goal (fixed []) read.snd.snd

theorem eliminate (d : ℕ) (nr : E e r) (nt : E e t)
    (nw : E e w) (nm : E e m) (size : Sized e (fun i => 2^w i))
    (questions : Point raw ask) (last : Point raw post) (count : E unary q)
    (answers : ∀ x : Word, D x = post x (transcript (Probes.lookup (a x.length))
      ask x (q x.length)))
    {word : ∀ i, Input (r i) (t i) (alphabet (t i)) → Word} (run : Point e word)
    {b : V → ℕ} (bound : ∀ i y, (word i y).length ≤ b i)
    (fit : ∀ i, Fits a q (b i) (r i) (t i) (w i) (m i) d) :
    Can true e (fun _ => True) (A:=fun i => Masks (r i))
      (fun i l => ∃ y, D (word i y) ≠ column y.1 y.2 l) := by
  obtain ⟨nu,small⟩ := alpha_cost nt
  have js : Small e (fun i => Fin (m i)) := nm.finset
  have trees := treeReader (seed_reader nr nt nu small) js (nw.masks size) d
  obtain ⟨f,len,read,space,onto⟩ := (mask_reader nr).pair ((map_reader nr nt nu).pair trees)
  let W := Proofs V
  have large := ((nw.pow_two size).up W).bound
  have valid := cost_of_check d (nr.up W) (nt.up W) (nu.up W) (nw.up W) (nm.up W)
    large questions last count (run.up W) (z:=fun x : Sigma W => f x.1 x.2) read
  refine ⟨fun i v => (f i v).1,fun i v => decide (check ask post q (word i) (f i v)),_,
    E.fst read,valid.decide,space,?_,?_⟩
  · exact fun i v yes => valid_label (fit i) answers (bound i) (z:=f i v) (of_decide_eq_true yes)
  intro i _
  obtain ⟨z,h⟩ := obtainable (fit i) ask post (word i)
  obtain ⟨v,cost,eq⟩ := onto i z
  exact ⟨v,cost,decide_eq_true (by rwa [eq])⟩

end Knowing.RoundProof
