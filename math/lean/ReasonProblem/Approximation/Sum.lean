import ReasonProblem.Approximation.Order

/-! Arithmetic by requesting finer replies from the operands. -/
namespace ReasonProblem.Ratio
open Current CollectionRatioSyntax

theorem errors {a b c d : Ratio} (n : Count)
    (h : a ≤ᵣ b +ᵣ eps (half n)) (k : c ≤ᵣ d +ᵣ eps (half n)) :
    a +ᵣ c ≤ᵣ b +ᵣ d +ᵣ eps n :=
  (h.add k).chain ((four _ _ _ _).1.chain ((refl _).add (two_parts n).1))

theorem exchange (a b c : Ratio) : a +ᵣ (b +ᵣ c) ≃ᵣ b +ᵣ (a +ᵣ c) :=
  (assoc_add _ _ _).flip.link (((flip_add _ _).add (same c)).link (assoc_add _ _ _))

theorem flip_last (a b c : Ratio) : a +ᵣ b +ᵣ c ≃ᵣ a +ᵣ c +ᵣ b :=
  (assoc_add _ _ _).link (((same a).add (flip_add _ _)).link (assoc_add _ _ _).flip)

theorem rearrange (a b c d : Ratio) : a +ᵣ b +ᵣ c +ᵣ d ≃ᵣ c +ᵣ (b +ᵣ d) +ᵣ a :=
  ((assoc_add a b c).add (same d)).link ((assoc_add _ _ _).link
    ((flip_add _ _).link ((((flip_add b c).add (same d)).link (assoc_add _ _ _)).add (same a))))

theorem error_minus {a b c d : Ratio} (n : Count)
    (h : a ≤ᵣ b +ᵣ eps (half n)) (k : c ≤ᵣ d +ᵣ eps (half n)) :
    a -ᵣ d ≤ᵣ b -ᵣ c +ᵣ eps n := by
  let x := b -ᵣ c
  have step : a ≤ᵣ (c +ᵣ x) +ᵣ eps (half n) := h.chain ((restore b c).add (refl _))
  have more := errors n step k
  apply (sub_iff _ _ _).mpr
  have e : (c +ᵣ x) +ᵣ d +ᵣ eps n ≃ᵣ (d +ᵣ (x +ᵣ eps n)) +ᵣ c :=
    rearrange _ _ _ _
  exact (more.chain e.1).remove

end ReasonProblem.Ratio

namespace ReasonProblem.Measure.Name
open Current Script Instructions CollectionRatioSyntax MeasureNotation
variable {x y u v : Name}

def sumBand (x y : Name) (n : Count) : Band :=
  let i := Ratio.half n
  ⟨x.lo i +ᵣ y.lo i,x.hi i +ᵣ y.hi i⟩

def sum (x y : Name) : Name :=
  let i := half (use .num)
  ⟨sumBand x y,both (plus (x.lower.after i) (y.lower.after i))
    (plus (x.upper.after i) (y.upper.after i)),fun _ _ => (x.overlap _ _).add (y.overlap _ _),
    fun n => Ratio.errors n (x.narrow _) (y.narrow _)⟩

def differenceBand (x y : Name) (n : Count) : Band :=
  let i := Ratio.half n
  ⟨x.lo i -ᵣ y.hi i,x.hi i -ᵣ y.lo i⟩

def difference (x y : Name) : Name :=
  let i := half (use .num)
  ⟨differenceBand x y,both (minus (x.lower.after i) (y.upper.after i))
    (minus (x.upper.after i) (y.lower.after i)),fun _ _ => (x.overlap _ _).sub (y.overlap _ _),
    fun n => Ratio.error_minus n (x.narrow _) (y.narrow _)⟩

end ReasonProblem.Measure.Name

namespace MeasureNotation
scoped infixl:65 " +ₘ " => ReasonProblem.Measure.Name.sum
scoped infixl:65 " -ₘ " => ReasonProblem.Measure.Name.difference
end MeasureNotation

namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation
variable {x y u v : Name}

theorem lo_add (x y : Name) (n : Count) :
    (x +ₘ y).lo n = x.lo (Ratio.half n) +ᵣ y.lo (Ratio.half n) := rfl

theorem hi_add (x y : Name) (n : Count) :
    (x +ₘ y).hi n = x.hi (Ratio.half n) +ᵣ y.hi (Ratio.half n) := rfl

theorem lo_sub (x y : Name) (n : Count) :
    (x -ₘ y).lo n = x.lo (Ratio.half n) -ᵣ y.hi (Ratio.half n) := rfl

theorem hi_sub (x y : Name) (n : Count) :
    (x -ₘ y).hi n = x.hi (Ratio.half n) -ᵣ y.lo (Ratio.half n) := rfl

theorem Le.add (e : x ≤ₘ y) (h : u ≤ₘ v) : x +ₘ u ≤ₘ y +ₘ v :=
  fun _ _ => (e _ _).add (h _ _)

theorem Le.sub (e : x ≤ₘ y) (h : u ≤ₘ v) : x -ₘ v ≤ₘ y -ₘ u :=
  fun _ _ => (e _ _).sub (h _ _)

theorem Same.add (e : x ≃ₘ y) (h : u ≃ₘ v) : x +ₘ u ≃ₘ y +ₘ v :=
  ⟨e.1.add h.1,e.2.add h.2⟩

theorem Same.sub (e : x ≃ₘ y) (h : u ≃ₘ v) : x -ₘ u ≃ₘ y -ₘ v :=
  ⟨e.1.sub h.2,e.2.sub h.1⟩

def zeroName := exactRatio Ratio.none
def unitName := exactRatio Ratio.one

theorem flip_add (x y : Name) : x +ₘ y ≃ₘ y +ₘ x :=
  ⟨fun _ _ => (Ratio.flip_add _ _).1.chain ((y.overlap _ _).add (x.overlap _ _)),
   fun _ _ => (Ratio.flip_add _ _).1.chain ((x.overlap _ _).add (y.overlap _ _))⟩

theorem assoc_add (x y z : Name) : x +ₘ y +ₘ z ≃ₘ x +ₘ (y +ₘ z) :=
  ⟨fun _ _ => (Ratio.assoc_add _ _ _).1.chain
    ((x.overlap _ _).add ((y.overlap _ _).add (z.overlap _ _))),
   fun _ _ => (Ratio.assoc_add _ _ _).2.chain
    (((x.overlap _ _).add (y.overlap _ _)).add (z.overlap _ _))⟩

theorem zero_right (x : Name) : x +ₘ zeroName ≃ₘ x :=
  ⟨fun _ _ => (Ratio.add_none _).1.chain (x.overlap _ _),
    fun _ _ => (x.overlap _ _).chain (Ratio.add_none _).2⟩

theorem grow (x y : Name) : x ≤ₘ x +ₘ y :=
  (zero_right _).2.chain ((refl _).add (bottom _))

theorem grow_right (x y : Name) : y ≤ₘ x +ₘ y :=
  (grow y x).chain (flip_add _ _).1

theorem Le.remove (h : x +ₘ u ≤ₘ y +ₘ u) : x ≤ₘ y := by
  intro i j
  apply Ratio.close
  intro n
  let k := Ratio.third n
  let m := Ratio.half k
  have e := h k k
  rw [lo_add,hi_add] at e
  have closer (v : Name) : v.hi m ≤ᵣ v.lo m +ᵣ Ratio.eps k :=
    (v.narrow m).chain ((Ratio.refl _).add (Ratio.halve_le _))
  have l : x.lo i ≤ᵣ x.lo m +ᵣ Ratio.eps k := (x.overlap _ _).chain (closer x)
  have r : y.hi m ≤ᵣ y.hi j +ᵣ Ratio.eps k := (closer y).chain
    ((y.overlap _ _).add (Ratio.refl _))
  have t := (l.add (Ratio.refl (u.lo m))).chain
    ((Ratio.assoc_add _ _ _).1.chain (((Ratio.refl _).add (Ratio.flip_add _ _).1).chain
      ((Ratio.assoc_add _ _ _).2.chain ((e.chain (r.add (closer u))).add (Ratio.refl _)))))
  have law : (y.hi j +ᵣ Ratio.eps k) +ᵣ (u.lo m +ᵣ Ratio.eps k) +ᵣ Ratio.eps k ≃ᵣ
      y.hi j +ᵣ (Ratio.eps k +ᵣ Ratio.eps k +ᵣ Ratio.eps k) +ᵣ u.lo m :=
    ((Ratio.four _ _ _ _).add (Ratio.same _)).link
      ((Ratio.assoc_add _ _ _).link (Ratio.flip_last _ _ _))
  exact (t.chain law.1).remove.chain ((Ratio.refl _).add (Ratio.three_parts n).1)

end ReasonProblem.Measure.Name

namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation
variable {x y z : Name}

theorem Le.remove_left (h : z +ₘ x ≤ₘ z +ₘ y) : x ≤ₘ y :=
  ((flip_add x z).1.chain (h.chain (flip_add z y).1)).remove

theorem restore (a b : Name) : a ≤ₘ b +ₘ (a -ₘ b) := by
  intro i j
  let k := Ratio.half j
  let m := Ratio.half k
  rw [hi_add,hi_sub]
  exact (a.overlap i m).chain
    ((Ratio.restore (a.hi m) (b.lo m)).chain ((b.overlap m k).add (Ratio.refl _)))

theorem restore_eq (h : y ≤ₘ x) : y +ₘ (x -ₘ y) ≃ₘ x := by
  refine ⟨?_,restore x y⟩
  intro i j
  rw [lo_add,lo_sub]
  let k := Ratio.half i
  let m := Ratio.half k
  exact ((Ratio.refl (y.lo k)).add ((x.overlap m j).sub (y.overlap k m))).chain
    (Ratio.restore_eq (h k j)).1

theorem diff_iff (x y z : Name) : x -ₘ y ≤ₘ z ↔ x ≤ₘ y +ₘ z := by
  refine ⟨fun h => (restore x y).chain ((refl y).add h),?_⟩
  intro h
  exact (h.sub (refl y)).chain (restore_eq (grow y z)).1.remove_left

theorem exact_add (a b : Ratio) :
    exactRatio a +ₘ exactRatio b ≃ₘ exactRatio (a +ᵣ b) :=
  ⟨fun _ _ => Ratio.refl _,fun _ _ => Ratio.refl _⟩

theorem exact_sub (a b : Ratio) :
    exactRatio a -ₘ exactRatio b ≃ₘ exactRatio (a -ᵣ b) :=
  ⟨fun _ _ => Ratio.refl _,fun _ _ => Ratio.refl _⟩

theorem flip_last (x y z : Name) : x +ₘ y +ₘ z ≃ₘ x +ₘ z +ₘ y :=
  (assoc_add _ _ _).link (((same x).add (flip_add _ _)).link (assoc_add _ _ _).flip)

theorem four (a b c d : Name) : a +ₘ b +ₘ (c +ₘ d) ≃ₘ a +ₘ c +ₘ (b +ₘ d) :=
  (assoc_add _ _ _).flip.link (((flip_last _ _ _).add (same d)).link (assoc_add _ _ _))

end ReasonProblem.Measure.Name
