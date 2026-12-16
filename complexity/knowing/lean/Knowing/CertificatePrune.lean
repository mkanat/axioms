import Knowing.CertificateDrop

/-!
# Reducing the width at one level

The cap at step j is the larger of the desired width and the number
of unused deletion steps. It holds for every possible reply.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ} {cert : Bool} {p : I → Prop} {U : ∀ i, Finset (T i) → Prop}

theorem Excludes.prune (h : Excludes cert e p U r)
    (d : Small e T) (m : E e r) (g : Small e (fun i => Masks (r i)))
    {t : ∀ i, Finset (T i)} {C : ∀ i, Finset (Finset (T i))}
    (ht : E e t) (hc : E e C) :
    Can cert e p (A:=fun i => Pool (T i) (slots (r i)))
      (fun i a => ∀ y, U i y → y ∩ t i ∈ C i → y ∩ t i ∈ a.val) := by
  let n := fun i => (C i).card
  let B := fun i => slots (r i)
  let A := fun i j => Pool (T i) (max (B i) (n i - j))
  let z : ∀ i, A i 0 := fun i => ⟨C i,le_max_right _ _⟩
  have start : E e z := hc
  let P := fun i j (_ : A i j) => p i
  let R := fun i j (a : A i j) => ∀ y, U i y → y ∩ t i ∈ C i → y ∩ t i ∈ a.val
  obtain ⟨b,size,bound⟩ := d.listSize (g.card.sq.add hc.card).bound
  have length (i j) (_ : j ≤ n i) (a : A i j) : (put a).length ≤ b i := by
    apply bound i a.val
    exact a.property.trans (max_le (Nat.le_add_right ..)
      ((Nat.sub_le ..).trans (Nat.le_add_left ..)))
  have reach : Can cert e p (A:=fun i => A i (n i)) (fun i => R i (n i)) := by
    refine Can.loop (T:=A) hc.card start size length P R (fun _ _ _ x => x) ?_
    let D := nowAt n A
    let addr := (outer e (fun i => Fin (n i))).up D
    let a := fun x : Sigma D => x.1.1
    let u := fun x : Sigma D => n x.1.1 - (x.1.2.val+1)
    have c (x : Sigma D) : x.2.val.card ≤ max (B (a x)) (u x + 1) := by
      have lt := x.1.2.isLt
      have eq : u x + 1 = n x.1.1 - x.1.2.val := by unfold u; omega
      rw [eq]
      exact x.2.property
    have step := (h.pull a addr).drop (d.sets.pull a addr) (m.pull a addr)
      (g.sets.pull a addr) (ht.pull a addr) (inner _ D).getVal c
    exact step.weaken (fun _ hp => hp) (fun _ _ ok =>
      ⟨fun hp => hp,fun prev y hy here => ok y hy (prev y hy here)⟩)
  let done := fun i (x : A i (n i)) =>
    (⟨x.val,by simpa [A,B] using x.property⟩ : Pool (T i) (slots (r i)))
  have cost : Point e done := inner _ _
  exact reach.map cost (fun _ _ ok => ok)

end Knowing.Fast
