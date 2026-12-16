import Knowing.CertificateTrail

/-!
# Iteration with checked transitions

All intermediate states have a uniform bound, on every history. This
lets us bound the total length of the certificate before taking a step.
The premise used to supply a packet may differ from the invariant used
to prove soundness.
-/

noncomputable section
namespace Knowing.Fast
open Blocks
open scoped Classical

variable {I : Type} {e : I → Word} {n b : I → ℕ} {cert : Bool}
  {T : I → ℕ → Type} [∀ i j, Code (T i j)] [∀ i j, Nonempty (T i j)]

abbrev moment (n : I → ℕ) := Σ i, Fin (n i)
abbrev nowAt (n : I → ℕ) (T : I → ℕ → Type) (x : moment n) := T x.1 x.2.val

theorem Sized.under {U : I → Type} [∀ i, Code (U i)] (h : Sized e b) :
    Sized (extra e U) (fun x => b x.1) := by
  obtain ⟨u,clk,le⟩ := h.majorant
  exact (clk.up _).bound.le fun _ => le _

omit [∀ i j, Nonempty (T i j)] in
theorem Sized.stepBound {d : Sigma (nowAt n T) → ℕ}
    (h : Sized (extra (indexed e n) (nowAt n T)) d)
    (count : E e n) (size : Sized e b)
    (le : ∀ i j, j ≤ n i → ∀ a : T i j, (put a).length ≤ b i) :
    ∃ u, Sized e u ∧ ∀ i j a, d ⟨⟨i,j⟩,a⟩ ≤ u i := by
  obtain ⟨_,t,l⟩ := h.uniform size.under (fun x => le _ _ x.2.isLt.le)
  obtain ⟨_,z,k⟩ := t.bound.uniform count.bound (fun i j => by
    change (unary j.val).length ≤ n i
    simp)
  exact ⟨_,z.bound,fun i j a => (l _ a).trans (k i j)⟩

theorem Trail.cost (M : ∀ i, Trail (n i) (T i))
    (count : E e n) (size : Sized e b)
    (le : ∀ i j, j ≤ n i → ∀ a : T i j, (put a).length ≤ b i)
    (init : E e (fun i => (M i).start))
    (mv : Point (extra (indexed e n) (nowAt n T))
      (fun x => (M x.1.1).move x.1.2 x.2))
    (ck : Point (extra (indexed e n) (nowAt n T))
      (fun x => (M x.1.1).check x.1.2 x.2))
    (g : Word → ℕ → Word)
    (read : ∀ {X : Type} {a : X → Word} {u : X → Word} {j : X → ℕ},
        E a u → E a j → E a (fun x => g (u x) (j x))) :
    Point e (fun i w => (M i).replay (fun j => g w j.val)) := by
  let W := Proofs I
  let N := fun x : Sigma W => n x.1
  let a := extra e W
  let z := fun (x : Sigma W) => (M x.1).record (fun j _ => g x.2 j.val)
  have bound := (size.under (U:=W)).duo (constSized 1)
  have length (x : Sigma W) (j) (hj : j ≤ N x) :
      (put (z x j)).length ≤ duo (b x.1) 1 := by
    rw [← Prod.mk.eta (p:=z x j),pair_length]
    change 6*(put (z x j).1).length+3*1+1 ≤ 6*b x.1+3*1+1
    have := le x.1 j hj (z x j).1
    omega
  refine run z (count.up W) ((init.up W).pair (fixed true)) ?_ bound length
  let v := fun x : moment N => z x.1 x.2.val
  have s := state (indexed a N) v
  have j := (atIndex a N).more v
  have tape := read (((inner e W).ix N).more v) j.val
  let src := fun x : moment N =>
    (⟨⟨x.1.1,x.2⟩,(v x).1⟩ : Sigma (nowAt n T))
  have base := (((((outer e W).ix N).more v).pair j).write.pair s.fst).write
  have step := (mv.pull src base).eval tape
  have ok := (ck.pull src base).eval tape
  have both := (s.snd.test.and ok.test).decide
  apply (step.pair both).congr
  intro x
  unfold z
  rw [Trail.step _ _ x.2]
  apply Prod.ext rfl
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]

theorem Can.loop {start : ∀ i, T i 0} (count : E e n) (init : E e start)
    (size : Sized e b) (le : ∀ i j, j ≤ n i → ∀ a : T i j, (put a).length ≤ b i)
    (P R : ∀ i j, T i j → Prop) (first : ∀ i, R i 0 (start i))
    (move : Can cert (extra (indexed e n) (nowAt n T))
      (fun x => P x.1.1 x.1.2.val x.2)
      (A:=fun x => T x.1.1 (x.1.2.val+1))
      (fun x y =>
        (P x.1.1 x.1.2.val x.2 → P x.1.1 (x.1.2.val+1) y) ∧
        (R x.1.1 x.1.2.val x.2 → R x.1.1 (x.1.2.val+1) y))) :
    Can cert e (fun i => P i 0 (start i)) (fun i => R i (n i)) := by
  obtain ⟨f,ok,_,mv,ck,h,valid,supply⟩ := move
  obtain ⟨u,cost,bound⟩ := h.stepBound count size le
  let M : ∀ i, Trail (n i) (T i) := fun i =>
    ⟨start i,fun j x => f ⟨⟨i,j⟩,x⟩,fun j x => ok ⟨⟨i,j⟩,x⟩⟩
  obtain ⟨g,read,correct⟩ := packet_reader
  have time := Trail.cost M count size le init mv ck g read
  let out := fun i w => (M i).replay (fun j => g w j.val)
  refine ⟨fun i w => (out i w).1,fun i w => (out i w).2,_,E.fst time,E.snd time,
    count.bound.cells cost,?_,?_⟩
  · intro i w
    exact (M i).sound (fun j _ => g w j.val) (R i) (first i)
      (fun j x z yes => (valid ⟨⟨i,j⟩,x⟩ z yes).2) _ le_rfl
  intro i hp
  have get (j : Fin (n i)) (x : T i j.val) (a : P i j.val x) :
      ∃ w, Budget cert (u i) w ∧ (M i).check j x w = true := by
    obtain ⟨w,⟨small,nil⟩,pass⟩ := supply ⟨⟨i,j⟩,x⟩ a
    exact ⟨w,⟨small.trans (bound _ _ _),nil⟩,pass⟩
  obtain ⟨v,short,good⟩ := (M i).complete (P i) hp
    (fun j x z yes => (valid ⟨⟨i,j⟩,x⟩ z yes).1) get
  refine ⟨_,packets_size short,?_⟩
  change ((M i).replay (fun j => g (packets cert v) j.val)).2 = true
  rwa [funext (correct short)]

end Knowing.Fast
