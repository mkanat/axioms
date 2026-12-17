import Knowing.EdgeLabels

/-! # Compiling blockwise adjacency tests on disjoint vertex sets -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

variable {V W : Type} {e : V → Word} {t : W → Word} {X Y : V → Type}
    [∀ i, Code (X i)] [∀ i, Code (Y i)] [∀ i, Fintype (X i)] [∀ i, Fintype (Y i)]

theorem by_part (mx : Small e X) (my : Small e Y) {v : ∀ i, X i ⊕ Y i}
    (p : ∀ i, X i ⊕ Y i → Prop) (hv : E e v)
    (left : Test (extra e X) (fun z => p z.1 (.inl z.2)))
    (right : Test (extra e Y) (fun z => p z.1 (.inr z.2))) :
    Test e (fun i => p i (v i)) := by
  have l := SATBits.in_left (fun z : Sigma X => Y z.1) (inner e X)
  have r := SATBits.in_right (fun z : Sigma Y => X z.1) (inner e Y)
  have a := mx.forallAll (q:=fun i x => v i = .inl x → p i (.inl x))
    (((hv.up X).eq l).imp left)
  have b := my.forallAll (q:=fun i y => v i = .inr y → p i (.inr y))
    (((hv.up Y).eq r).imp right)
  apply (a.and b).iff
  intro i
  cases v i <;> simp

def FastRel (e : V → Word) (L : ∀ i, X i → Y i → Prop) :=
  Test (extra e (fun i => X i × Y i)) (fun z => L z.1 z.2.1 z.2.2)

variable {L : ∀ i, X i → X i → Prop} {U : ∀ i, Y i → Y i → Prop}
  {K : ∀ i, X i → Y i → Prop}

omit [∀ i, Fintype (X i)] [∀ i, Fintype (Y i)] in
theorem FastRel.apply (k : FastRel e K) (f : W → V) (h : E t (fun i => e (f i)))
    {x : ∀ i, X (f i)} {y : ∀ i, Y (f i)} (a : E t x) (b : E t y) :
    Test t (fun i => K (f i) (x i) (y i)) :=
  Test.pull k (fun i => ⟨f i,x i,y i⟩) (h.pair (a.pair b)).write

theorem trivial_test : Test e (fun _ => True) :=
  ⟨fun _ => true,constP true,fun _ => by simp⟩

theorem join_cost (mx : Small e X) (my : Small e Y)
    (l : FastRel e L) (r : FastRel e U) (k : FastRel e K) :
    FastRel e (fun i => joined (L i) (U i) (K i)) := by
  let A := fun i => X i ⊕ Y i
  let Z := fun i => A i × A i
  let X' := fun z : Sigma Z => X z.1
  let Y' := fun z : Sigma Z => Y z.1
  have p := inner e Z
  have x : Small (extra e Z) X' := mx.sets.up Z
  have y : Small (extra e Z) Y' := my.sets.up Z
  apply by_part x y (fun z a => joined (L z.1) (U z.1) (K z.1) a z.2.2) p.fst
  · let X'' := fun z : Sigma X' => X z.1.1
    let Y'' := fun z : Sigma X' => Y z.1.1
    apply by_part (X:=X'') (Y:=Y'') (x.sets.up X') (y.sets.up X')
      (fun z a => joined (L z.1.1) (U z.1.1) (K z.1.1) (.inl z.2) a) (p.snd.up X')
    · exact l.apply (fun z : Sigma X'' => z.1.1.1) (((input e).up Z).up X' |>.up X'')
        ((Fast.inner _ X').up X'') (Fast.inner _ X'')
    exact k.apply (fun z : Sigma Y'' => z.1.1.1) (((input e).up Z).up X' |>.up Y'')
      ((Fast.inner _ X').up Y'') (Fast.inner _ Y'')
  let X'' := fun z : Sigma Y' => X z.1.1
  let Y'' := fun z : Sigma Y' => Y z.1.1
  apply by_part (X:=X'') (Y:=Y'') (x.sets.up Y') (y.sets.up Y')
    (fun z a => joined (L z.1.1) (U z.1.1) (K z.1.1) (.inr z.2) a) (p.snd.up Y')
  · exact trivial_test
  exact r.apply (fun z : Sigma Y'' => z.1.1.1) (((input e).up Z).up Y' |>.up Y'')
    ((Fast.inner _ Y').up Y'') (Fast.inner _ Y'')

end Knowing.CliqueBits
