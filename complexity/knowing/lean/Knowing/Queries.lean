import Knowing.Numbering
import Knowing.Extend

/-!
# Compiling existential questions into canonical row tapes

The existential quantifier can range over all subsets of an enumerable
domain. Even when the index type is an arbitrary promise, we first
produce a language of raw strings with a total polynomial-time verifier.
This matters when the queries are used inside another computation.
-/

noncomputable section
open Computability ComplexityTheory PaperLib.Computability.Complexity
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {I : Type} {e : I → Word} {p q : I → Prop}

def NPTest (e : I → Word) (p : I → Prop) :=
  ∃ L, InNP raw L ∧ ∀ i, e i ∈ L ↔ p i

theorem NPTest.iff (h : NPTest e p) (eq : ∀ i, p i ↔ q i) : NPTest e q := by
  obtain ⟨L,hl,k⟩ := h
  exact ⟨L,hl,fun i => (k i).trans (eq i)⟩

theorem NPTest.compile (h : NPTest e p) :
    ∃ f : I → Word, E e f ∧ ∀ i, Book.counter (f i) = true ↔ p i := by
  obtain ⟨L,hl,k⟩ := h
  obtain ⟨f,time,spec⟩ := polyTimeManyOneReducible_of_inNP_threeSAT hl
  refine ⟨fun i => Book.write (f (e i)),⟨_,time.comp Book.writeP,fun _ => rfl⟩,fun i => ?_⟩
  exact (Book.codec.on_image _).1.trans ((spec _).symm.trans (k i))

theorem verified {v : I → Word → Prop} {b : I → ℕ}
    (test : Test (extra e (fun _ => Word)) (fun x => v x.1 x.2))
    (cost : Sized e b) (yes : ∀ i, p i → ∃ w, w.length ≤ b i ∧ v i w)
    (no : ∀ i w, v i w → p i) : NPTest e p := by
  obtain ⟨f,time,spec⟩ := test
  obtain ⟨poly,bound⟩ := cost
  let V := fun x : Word × Word => f (paired x)
  let L := {x : Word | ∃ w : Word, w.length ≤ poly.eval x.length ∧ V (x,w) = true}
  have ok : InNP raw L :=
    inNP_iff.mpr ⟨poly,V,(rawPair fstP sndP).comp time,fun _ => Iff.rfl⟩
  refine ⟨L,ok,fun i => ⟨?_,?_⟩⟩
  · rintro ⟨w,_,hw⟩
    exact no i w ((spec ⟨i,w⟩).mp hw)
  intro h
  obtain ⟨w,hw,good⟩ := yes i h
  exact ⟨w,hw.trans (bound i),(spec ⟨i,w⟩).mpr good⟩

theorem Small.guess {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
    (d : Small e T) {f : ∀ i, Finset (T i) → Prop}
    (v : Test (extra e (fun i => Finset (T i))) (fun x => f x.1 x.2)) :
    NPTest e (fun i => ∃ s, f i s) := by
  let U := fun _ : I => Word
  have dx : Small (extra e U) (fun x => T x.1) := d.sets.up U
  have bits := dx.readSet (inner e U)
  have test := v.pull (fun x : Sigma U => ⟨x.1,Fast.readSet (T x.1) x.2⟩)
    ((outer _ _).pair bits).write
  refine verified (v:=fun i w => f i (Fast.readSet (T i) w)) test d.card.bound ?_ (fun _ _ h => ⟨_,h⟩)
  rintro i ⟨s,hs⟩
  obtain ⟨w,hw,eq⟩ := readSet_onto s
  exact ⟨w,hw.le,eq.symm ▸ hs⟩

end Knowing.Fast
