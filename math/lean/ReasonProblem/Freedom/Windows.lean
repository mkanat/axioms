import ReasonProblem.Freedom.Threshold

/-! Each finite pair of endpoints has a proof interpretation as an
interval. A step stays strictly inside the selected open half. -/
namespace ReasonProblem.Freedom
open ReasonSpace ReasonSpace.Paper Possibility Reader
noncomputable section

abbrev Span := Window ℝ
def avg (x y : ℝ) := (x+y)/2
def mid (u : Span) := u.middle avg
def child (u : Span) (b : Bool) := (u.side avg b).inner avg

def Narrow (v u : Span) := u.left < v.left ∧ v.right < u.right
def Live (u : Span) := u.left < u.right
def In (u : Span) (r : ℝ) := u.left < r ∧ r < u.right

variable {u v : Span} {r : ℝ}
theorem halves (h : Live u) : u.left < mid u ∧ mid u < u.right := by
  unfold mid Window.middle avg
  unfold Live at h
  constructor <;> linarith

theorem split (h : Live u) (b : Bool) : Live (u.side avg b) ∧
    u.left ≤ (u.side avg b).left ∧ (u.side avg b).right ≤ u.right := by
  obtain ⟨l,k⟩ := halves h
  cases b
  · exact ⟨l,le_rfl,k.le⟩
  exact ⟨k,l.le,le_rfl⟩

theorem smaller (h : Live u) : Live (u.inner avg) ∧ Narrow (u.inner avg) u := by
  unfold Live at h
  simp only [Live,Narrow,Window.inner,Window.middle,avg]
  exact ⟨by linarith,by linarith,by linarith⟩

theorem next (h : Live u) (b : Bool) :
    Live (child u b) ∧ Narrow (child u b) (u.side avg b) ∧ Narrow (child u b) u := by
  obtain ⟨e,l,r⟩ := split h b
  obtain ⟨k,f⟩ := smaller e
  exact ⟨k,f,l.trans_lt f.1,f.2.trans_le r⟩

theorem Narrow.encloses (a : Narrow v u) (e : In v r) : In u r :=
  ⟨a.1.trans e.1,e.2.trans a.2⟩

theorem on_side (h : Live u) {b : Bool} (a : In (child u b) r) :
    In u r ∧ ((mid u < r) ↔ b = true) := by
  have g := next h b
  have f := g.2.1.encloses a
  refine ⟨g.2.2.encloses a,?_⟩
  cases b
  · exact iff_of_false (not_lt.mpr (le_of_lt f.2)) (by decide)
  exact iff_of_true f.1 rfl

variable {J : Type} {d : Triple J} {w : PairOf J}

structure Represents (d : Triple J) (w : PairOf J) (u : Span) : Prop where
  left : At d w.left u.left
  right : At d w.right u.right
  live : Live u
  pos : 0 < u.left

namespace Represents
variable (h : Represents d w u)
include h

theorem center : At d (middle w) (mid u) := h.left.join h.right h.live

theorem positive : 0 < mid u := h.pos.trans (halves h.live).1

theorem sub (b : Bool) : Represents d (side w b) (u.side avg b) := by
  cases b
  · exact ⟨h.left,h.center,(halves h.live).1,h.pos⟩
  exact ⟨h.center,h.right,(halves h.live).2,h.positive⟩

theorem inner : Represents d (w.inner Term.joint) (u.inner avg) := by
  have k := smaller h.live
  exact ⟨h.left.join h.center (halves h.live).1,
    h.center.join h.right (halves h.live).2,k.1,h.pos.trans k.2.1⟩

theorem keep (b : Bool) : Represents d (Read.keep w b) (child u b) := (h.sub b).inner

variable [Fintype J]
theorem legal : Legal (middle w) ∧ Read.Uses d.a d.b (middle w) ∧
    Ask (atom d.a) (atom d.x) (weights (middle w)) :=
  ⟨h.center.made,h.center.only,h.center.ok h.positive⟩

end Represents

variable [Fintype J] {C : Laws J → Prop} (p : Path C)

def Within (p : Path C) (u : Span) := p.lo < u.left ∧ u.right < p.hi
theorem beginAt : ∃ w u, Represents p.d w u ∧ Within p u := by
  obtain ⟨l,x,a,b,g⟩ := threshold p.d p.pos.le p.gap p.top
  obtain ⟨r,y,c,f,k⟩ := threshold p.d (p.pos.trans a).le b p.top
  exact ⟨⟨l,r⟩,⟨x,y⟩,⟨g,k,c,p.pos.trans a⟩,a,f⟩

variable {p}

theorem Within.more (a : Within p u) (h : Live u) (b : Bool) : Within p (child u b) :=
  ⟨a.1.trans (next h b).2.2.1,(next h b).2.2.2.trans a.2⟩

theorem Within.contains (a : Within p u) (h : In u r) : r ∈ Set.Ioo p.lo p.hi :=
  ⟨a.1.trans h.1,h.2.trans a.2⟩

end
end ReasonProblem.Freedom
