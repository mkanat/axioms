import ReasonProblem.Possibility.Systems

/-! All possible paths of the reader obey the formation rules, including
paths on systems outside the coding family. The rational labels in this
file occur only in the proof of the invariant. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper StabilitySearch Reader
variable {a b : Term I} {r s : ℚ} {w : PairOf I} {u : Band}

structure AtValue (a : Term I) (r : ℚ) : Prop where
  made : Legal a
  atB : weights a 1 = (r:ℝ)
  atX : weights a 2 = 0

theorem AtValue.join (x : AtValue a r) (y : AtValue b s) (h : r < s) :
    AtValue (.joint a b) (half r s) := by
  have ne : ¬ Regroup a b := by
    intro e
    have k := congrFun (Regroup.iff_weights.mp e) 1
    rw [x.atB,y.atB] at k
    exact h.ne (Rat.cast_injective k)
  refine ⟨.group x.made y.made ne,?_,?_⟩
  · change pair (weights a) (weights b) 1 = _
    simp [pair_apply,x.atB,y.atB,half]
  change pair (weights a) (weights b) 2 = _
  simp [x.atX,y.atX]

structure Describes (w : PairOf I) (u : Band) : Prop where
  left : AtValue w.left u.left
  right : AtValue w.right u.right
  lt : good u
  low : 0 ≤ u.left

namespace Describes
variable (h : Describes w u)
include h

theorem mid : AtValue (middle w) (u.middle half) := h.left.join h.right h.lt

theorem sub (b : Bool) : Describes (side w b) (u.side half b) := by
  obtain ⟨g,i⟩ := bisect h.lt b
  have z := h.low.trans i.1
  cases b
  · exact ⟨h.left,h.mid,g,z⟩
  exact ⟨h.mid,h.right,g,z⟩

theorem trimmed : Describes (w.inner Term.joint) (u.inner half) := by
  obtain ⟨g,i⟩ := narrow h.lt
  have lt := h.lt
  unfold good at lt
  refine ⟨h.left.join h.mid ?_,h.mid.join h.right ?_,g,h.low.trans i.sub.1⟩ <;>
    unfold Window.middle half <;> linarith

theorem block (b c : Bool) : Describes (step w b c) (u.step half b c) :=
  ((h.sub b).sub c).trimmed

theorem positive : 0 < u.middle half := by
  have l := h.lt
  unfold good at l
  unfold Window.middle half
  linarith [h.low]

theorem question : Ask A X (weights (middle w)) := by
  have g : 0 < weights (middle w) 1 := by rw [h.mid.atB]; exact_mod_cast h.positive
  exact ⟨initial.subject,initial.first,valid_weights _,initial.px,
    Numerals.apart 1 (by simpa [A] using g.ne),
    Numerals.apart 1 (by simpa [X] using g.ne),0,2,1,by simp [A],by simp [X],g,
    by decide,by decide,by decide⟩

end Describes

theorem start_ok : Describes (beginAt (0:I) 1) (Window.start half 0 1) := by
  have h : Describes (⟨.point 0,.point 1⟩ : PairOf I) ⟨0,1⟩ := by
    refine ⟨⟨.single _,?_,?_⟩,⟨.single _,?_,?_⟩,zero_lt_one,le_refl _⟩
    all_goals change atom _ _ = _; simp
  exact h.trimmed

def Permitted (a : Term I) := Legal a ∧ Paper.Permitted (.point 0) (.point 2) a

theorem Describes.permitted (h : Describes w u) : Permitted (middle w) :=
  ⟨h.mid.made,(permitted_iff ..).mpr h.question⟩

theorem ready {K : Type} (ask : Term I → Bool) (n : Term K) (h : Describes w u) :
    (walk ask n w).2.length = 2*Numerals.number n + 1 ∧
      ∀ a ∈ (walk ask n w).2, Permitted a := by
  induction n generalizing w u with
  | point =>
    exact ⟨rfl,fun a m => by
      have eq : a = middle w := List.mem_singleton.mp m
      subst a
      exact h.permitted⟩
  | joint _ n _ ih =>
    let b := ask (middle w)
    let c := ask (middle (side w b))
    obtain ⟨size,g⟩ := ih (h.block b c)
    constructor
    · change (walk ask n (step w b c)).2.length + 1 + 1 = 2*(Numerals.number n+1)+1
      omega
    intro a m
    simp only [walk,List.mem_cons] at m
    rcases m with rfl|rfl|e
    · exact h.permitted
    · exact (h.sub b).permitted
    exact g _ e

end ReasonProblem.Possibility
