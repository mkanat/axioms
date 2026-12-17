import ReasonProblem.Diagrams.InfiniteQuestions

/-! The number of forks in a writing bounds how often a positive share can have
been halved. This bound can be read even from malformed entries in a proposed
record. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

open Quantity CollectionOrderSyntax CollectionRatioSyntax
open Formation

def cost : Sign → Count
  | tip => zero
  | fork u v => next (plus (cost u) (cost v))

theorem sumCost (x y : Sign) :
    next (plus (cost x) (cost y)) ≤ₙ cost (bracket x y) :=
  (le_sum_right (cost (fork tip tip)) (cost (fork x y))).chain (le_next _)

theorem lessShare {n m : Count} (h : n ≤ₙ m) : value m ≤ᵣ value n := by
  obtain ⟨r,rfl⟩ := h
  rw [Arithmetic.commute n r]
  apply Attach.every (fun k => value (plus k n) ≤ᵣ value n) (Ratio.refl _) _ r
  intro k w
  exact (middle (bounds (plus k n)).1).2.le.chain w

theorem lessStill {n m : Count} (h : n <ₙ m) : value m <ᵣ value n :=
  (lessShare h).then_lt (middle (bounds n).1).2

variable {s : Sign} {a b c : Label s}

theorem costShare (u : Description s) {p : Ratio} (h : Rate a b u p) :
    p ≃ᵣ Ratio.none ∨ value (cost (encode u)) ≤ᵣ p := by
  induction u generalizing p with
  | point i =>
    rcases h with ⟨_,t⟩|⟨_,t⟩
    · exact .inl t
    exact .inr ((bounds _).2.chain t.2)
  | joint x y l r =>
    obtain ⟨m,n,g,k,e⟩ := h
    have base := lessShare (sumCost (encode x) (encode y))
    have leftBound := lessShare (le_sum (cost (encode x)) (cost (encode y)))
    have rightBound := lessShare (le_sum_right (cost (encode x)) (cost (encode y)))
    rcases l g with f|f
    · rcases r k with t|t
      · exact .inl (e.link ((Formation.combine f t).link (unchanged _)))
      exact .inr (base.chain ((sum_iff.mpr ((Ratio.bottom _).add (rightBound.chain t))).chain e.2))
    exact .inr (base.chain ((sum_iff.mpr
      (((Ratio.bottom _).add (leftBound.chain f)).chain (Ratio.flip_add _ _).1)).chain e.2))

theorem outside {t : Sign} {n : Count} (ab : a.val ≠ b.val) (l : cost t <ₙ n) :
    ¬Same s t (arm a b n) := by
  intro h
  obtain ⟨u,rfl⟩ := h.formed.1.recovers
  have g := (paper_identity u (useAt a b n)).mp (same_iff.mpr h)
  have d : a ≠ b := fun e => ab (congrArg Subtype.val e)
  rcases costShare u ((preserves d g).mpr (rates _ _ n)) with f|f
  · exact (bounds n).1.not_le f.1
  exact (lessStill l).not_le f

def recordCost : Record → Count
  | .blank => zero
  | .decide p x y _ r => plus (plus (cost p) (cost x)) (plus (cost y) (recordCost r))

def Mentioned (s t : Sign) : Record → Prop
  | .blank => False
  | .decide p x y _ r => Same s p t ∨ Same s x t ∨ Same s y t ∨ Mentioned s t r

theorem unread (ab : a.val ≠ b.val) (r : Record) {n : Count} (l : recordCost r <ₙ n) :
    ¬Mentioned s (arm a b n) r := by
  induction r with
  | blank => exact id
  | decide p x y _ r ih =>
    have k := (le_sum (plus (cost p) (cost x)) (plus (cost y) (recordCost r))).then_lt l
    have m := (le_sum_right (plus (cost p) (cost x)) (plus (cost y) (recordCost r))).then_lt l
    rintro (h|h|h|h)
    · exact outside ab ((le_sum _ _).then_lt k) h
    · exact outside ab ((le_sum_right _ _).then_lt k) h
    · exact outside ab ((le_sum _ _).then_lt m) h
    exact ih ((le_sum_right _ _).then_lt m) h

theorem beyondRecord (d : Different a.val b.val c.val) (r : Record) :
    let t := arm a b (next (recordCost r))
    Built s t ∧ Ask s (point c.val) (point a.val) t ∧ ¬Mentioned s t r :=
  ⟨armBuilt d.1 _,armQuestion d _,unread d.1 r (before _)⟩

theorem anyRecord (s : Sign) :
    (∀ r : Record, ∃ p x y, Built s y ∧ Ask s p x y ∧ ¬Mentioned s y r) ↔ Three s := by
  constructor
  · intro k
    obtain ⟨_,_,_,_,h,_⟩ := k .blank
    exact existing h
  rintro ⟨i,j,k,u,v,w,d⟩ r
  exact ⟨_,_,_,beyondRecord (a := ⟨i,u⟩) (b := ⟨j,v⟩) (c := ⟨k,w⟩) d r⟩

end Space

end ReasonProblem.Diagrams.Reflection
