import Knowing.CliqueCarrier

/-! # A square matrix built from a total test, including on arbitrary input tapes -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability SimpleGraph

variable {V X : Type} {e : V → Word} {n : V → ℕ}

def make (R : X → X → Prop) : SimpleGraph X where
  Adj x y := x ≠ y ∧ R x y ∧ R y x
  symm := ⟨fun _ _ h => ⟨h.1.symm,h.2.2,h.2.1⟩⟩
  loopless := ⟨fun _ h => h.1 rfl⟩

abbrev Pairs (n : ℕ) := Fin n × Fin n

def graph (n : ℕ) (R : Fin n → Fin n → Prop) : FinGraph := ⟨n,make R⟩

def check (e : V → Word) (n : V → ℕ) (R : ∀ i, Fin (n i) → Fin (n i) → Prop) :=
  Test (extra e (fun i => Pairs (n i))) (fun z => R z.1 z.2.1 z.2.2)

variable {R : ∀ i, Fin (n i) → Fin (n i) → Prop}

theorem matrix (h : E e n) (p : check e n R) :
    E e (fun i => encodeFinGraph (graph (n i) (R i))) := by
  let J := fun i => Fin (n i)
  let m := fun z : Sigma J => n z.1
  let A := fun z : Sigma J => Fin (m z)
  have e0 := ((input e).ix n).ix m
  have a := (atIndex e n).ix m
  have b := atIndex (indexed e n) m
  unfold check at p
  have ab := p.pull (fun z : Sigma A => ⟨z.1.1,z.1.2,z.2⟩) (e0.pair (a.pair b)).write
  have ba := p.pull (fun z : Sigma A => ⟨z.1.1,z.2,z.1.2⟩) (e0.pair (b.pair a)).write
  let lit := fun i x y =>
    let _ := Classical.decRel (make (R i)).Adj
    decide ((make (R i)).Adj x y)
  have cell : E (indexed (indexed e n) m) (fun z => lit z.1.1 z.1.2 z.2) :=
    (((a.eq b).not.and (ab.and ba)).iff (q:=fun z => (make (R z.1.1)).Adj z.1.2 z.2)
      (fun _ => Iff.rfl)).decide.congr (by intros; simp [lit])
  have row := bits (f:=fun z : Sigma J => lit z.1 z.2) (h.ix n) cell
  apply (flat (f:=fun i j => List.ofFn (lit i j)) h row).congr
  intro i
  simp only [encodeFinGraph,graph,List.flatMap_def,List.finRange,List.map_ofFn,
    Function.comp_def,lit]
  rfl

def onTape (g : Word → Bool) (w : Word) (n : ℕ) (a b : Fin n) :=
  g (paired (w,put (a,b))) = true

theorem tape (h : E e n) (p : check e n R) :
    Reg e encodeFinGraph (fun i => graph (n i) (R i)) := by
  obtain ⟨m,tm,eq⟩ := h.nat
  obtain ⟨g,tg,yes⟩ := p
  have len : E raw m := Reg.number ⟨m,tm,fun _ => rfl⟩
  let a := fun w => onTape g w (m w)
  have hit : check raw m a := ⟨g,tg,fun _ => Iff.rfl⟩
  have print := matrix len hit
  obtain ⟨f,⟨M⟩,ef⟩ := print
  refine ⟨fun w => graph (m w) (a w),⟨{M with outputsFun := fun w => ?_}⟩,fun i => ?_⟩
  · rw [← show f w = encodeFinGraph (graph (m w) (a w)) from ef w]
    exact M.outputsFun w
  change graph (m (e i)) (onTape g (e i) _) = _
  rw [eq i]
  have agree : onTape g (e i) (n i) = R i := by
    funext x y
    exact propext (yes ⟨i,x,y⟩)
  rw [agree]

end Knowing.CliqueBits
