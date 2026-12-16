import Knowing.Certificates
import Knowing.MenuCost

/-!
# Collecting certificates for a finite list of applications

The input program prints the index set. It suffices to check one
packet, uniformly in an index, to check the whole collection.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T A : I → Type}
  [∀ i, Code (T i)] [∀ i, Fintype (T i)] [∀ i, Code (A i)]
  {cert : Bool} {p : I → Prop} {R : ∀ i, T i → A i → Prop}

theorem Small.forallAll (h : Small e T) {q : ∀ i, T i → Prop}
    (a : Test (extra e T) (fun x => q x.1 x.2)) : Test e (fun i => ∀ x, q i x) := by
  let u := fun i => (univ : Finset (T i))
  have b := a.pull (fun x : Σ i, ↥(u i) => ⟨x.1,x.2.val⟩)
    (((outer _ _).pair (item e u)).write)
  exact (h.sets.forall_mem (p:=q) b).iff fun _ => by simp

theorem Can.collect (dom : Small e T)
    (h : Can cert (extra e T) (fun x => p x.1) (fun x => R x.1 x.2)) :
    Can cert e p (A:=fun i => T i → A i) (fun i f => ∀ j, R i j (f j)) := by
  obtain ⟨f,ok,_,time,test,size,sound,good⟩ := h
  obtain ⟨b,clk,le⟩ := size.uniform dom.sets.length_bound
    (fun _ j => key_le (mem_univ j))
  obtain ⟨g,fast,atPos⟩ := packet_reader
  let slot := fun i (w : Word) (j : T i) => g w ((orderAll (T i)).symm j).val
  let out := fun i (w : Word) (j : T i) => f ⟨i,j⟩ (slot i w j)
  let pass := fun i (w : Word) (j : T i) => ok ⟨i,j⟩ (slot i w j) = true
  let W := Proofs I
  let D := fun x : Sigma W => T x.1
  have d : Small (extra e W) D := dom.sets.up _
  have j := inner (extra e W) D
  have u : Small (extra (extra e W) D) (fun x => T x.1.1) := d.sets.up D
  have arg := fast ((inner e W).up D) (u.indexOf j).val
  have src := (((outer e W).up D).pair j).write
  let tag := fun x : Sigma D => (⟨x.1.1,x.2⟩ : Sigma T)
  have v := d.forallAll (q:=fun x => pass x.1 x.2) (((test.pull tag src).eval arg).test)
  refine ⟨out,fun i w => decide (∀ j, pass i w j),_,
    d.tabulate ((time.pull tag src).eval arg),v.decide,dom.card.bound.cells clk.bound,?_,?_⟩
  · intro i w valid j
    exact sound _ _ (of_decide_eq_true valid j)
  intro i hp
  choose z cost yes using fun j : T i => good ⟨i,j⟩ hp
  let v := fun k => z (orderAll (T i) k)
  have bound (k) : Budget cert (b i) (v k) :=
    ⟨(cost _).1.trans (le _ _),(cost _).2⟩
  refine ⟨_,packets_size bound,decide_eq_true ?_⟩
  intro j
  unfold pass slot
  rw [atPos bound]
  simpa [v] using yes j

end Knowing.Fast
