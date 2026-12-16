import ReasonProblem.Approximation.Closeness

/-! Uniformly given sequences. A written Cauchy rate supplies a
written limit and a rate of convergence, and conversely. -/
namespace ReasonProblem.Measure
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Sequence where
  reply : Count → Count → Band
  program : Sends Two (fun x => reply x.1 x.2)
  valid : ∀ n, Valid (reply n)

namespace Sequence

def term (s : Sequence) (i : Count) : Name :=
  ⟨s.reply i,s.program.after ((value .num i).withOther (use .num)),s.valid i⟩

def CauchyAt (s : Sequence) (r : Code .num .num) :=
  ∀ n i j, eval r n ≤ₙ i → eval r n ≤ₙ j → (s.term i).Within (s.term j) (Ratio.eps n)

def ConvergesAt (s : Sequence) (x : Name) (r : Code .num .num) :=
  ∀ n i, eval r n ≤ₙ i → (s.term i).Close x n

variable {s : Sequence} {r t : Code .num .num} {x y : Name}

theorem ConvergesAt.cauchy (h : s.ConvergesAt x r) :
    s.CauchyAt (.thenDo (half (use .num)).code r) := by
  intro n i j a b
  have e : eval (.thenDo (half (use .num)).code r) n = eval r (Ratio.half n) :=
    congrArg (eval r) ((half (use .num)).ok n)
  rw [e] at a b
  exact (h _ _ a).1.twice (h _ _ b).2

theorem unique (h : s.ConvergesAt x r) (k : s.ConvergesAt y t) : x ≃ₘ y := by
  apply Name.exact_of_close
  intro n
  let m := Ratio.half n
  let i := eval r m +ₙ eval t m
  exact (h m i (Quantity.le_sum _ _)).flip.twice (k m i (Quantity.le_sum_right _ _))

def center (s : Sequence) (r : Code .num .num) (n : Count) :=
  s.term (eval r (Ratio.third n))

def outer (s : Sequence) (r : Code .num .num) (n : Count) : Band :=
  let k := Ratio.third n
  ⟨(s.center r n).lo k -ᵣ Ratio.eps k,(s.center r n).hi k +ᵣ Ratio.eps k⟩

def approximate (s : Sequence) (r : Code .num .num) : Sends .num (s.outer r) :=
  let k := third (use .num)
  let b := s.program.after (((written r).after k).withOther k)
  both (minus (low b) (eps k)) (plus (high b) (eps k))

theorem ceiling (s : Sequence) (r : Code .num .num) (n : Count) :
    (s.outer r n).high ≤ᵣ (s.outer r n).low +ᵣ Ratio.eps n := by
  let i := Ratio.third n
  let e := Ratio.eps i
  let u := (s.center r n).lo i
  let l := u -ᵣ e
  have t := (s.center r n).narrow i
  have m : u ≤ᵣ l +ᵣ e := (Ratio.restore _ _).chain (Ratio.flip_add _ _).1
  have a : (s.outer r n).high ≤ᵣ l +ᵣ e +ᵣ e +ᵣ e :=
    (t.chain (m.add (Ratio.refl e))).add (Ratio.refl e)
  have w := ((Ratio.assoc_add l e e).add (Ratio.same e)).link (Ratio.assoc_add _ _ _)
  exact a.chain (w.1.chain ((Ratio.refl _).add (Ratio.three_parts n).1))

theorem CauchyAt.between (h : s.CauchyAt r) (i j a b : Count)
    (u : eval r i ≤ₙ a) (v : eval r j ≤ₙ b) :
    (s.term a).Within (s.term b) (Ratio.eps j +ᵣ Ratio.eps i) :=
  let m := eval r i +ₙ eval r j
  (h i a m u (Quantity.le_sum _ _)).compose (h j m b (Quantity.le_sum_right _ _) v)

theorem CauchyAt.valid (h : s.CauchyAt r) : Valid (s.outer r) := by
  refine ⟨?_,ceiling _ _⟩
  intro i j
  let a := Ratio.third i
  let b := Ratio.third j
  have t := (h.between a b _ _ (Quantity.le_self _) (Quantity.le_self _)).reply a b
  apply (Ratio.sub_iff _ _ _).mpr
  exact t.chain ((Ratio.assoc_add _ _ _).2.chain (Ratio.flip_add _ _).1)

def limit (h : s.CauchyAt r) : Name :=
  ⟨s.outer r,s.approximate r,h.valid⟩

theorem reaches (h : s.CauchyAt r) : s.ConvergesAt (limit h) r := by
  intro n i k
  constructor
  · apply Name.within
    intro a b
    let j := Ratio.third b
    have t := (h.between n j i _ k (Quantity.le_self _)).reply a j
    exact t.chain (Ratio.assoc_add _ _ _).2
  apply Name.within
  intro a b
  let j := Ratio.third a
  have t := (h.between j n _ i (Quantity.le_self _) k).reply j b
  apply (Ratio.sub_iff _ _ _).mpr
  exact t.chain ((Ratio.assoc_add _ _ _).2.chain (Ratio.flip_add _ _).1)

theorem exact_requirement (s : Sequence) :
    (∃ r, s.CauchyAt r) ↔ ∃ x r, s.ConvergesAt x r :=
  ⟨fun ⟨r,h⟩ => ⟨_,r,reaches h⟩,fun ⟨_,_,h⟩ => ⟨_,h.cauchy⟩⟩

end Sequence
end ReasonProblem.Measure
