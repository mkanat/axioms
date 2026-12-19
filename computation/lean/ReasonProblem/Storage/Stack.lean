import ReasonProblem.Storage.Coverage

/-! Removing a mark by changing the endpoint references. The old writing
itself stays put. None of the instructions inspect a share or a subterm. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper

structure Stack (I : Type) where
  l : Term I
  r : Term I
  u : Term I

namespace Stack
variable {I : Type} {a b c : I}

def start (a b : I) : Stack I := ⟨.point a,.point b,.joint (.point a) (.point b)⟩

def mid (d : Stack I) := Term.joint d.l d.r

def push (d : Stack I) (i : Bool) : Stack I :=
  ⟨d.l,d.r,.joint (if i then d.r else d.l) d.u⟩

def pop (d : Stack I) : Option Bool → Stack I
  | none => d
  | some false => ⟨d.l,d.mid,d.u⟩
  | some true => ⟨d.mid,d.r,d.u⟩

def Safe (a b : I) (x : Term I) :=
  Legal x ∧ ∀ j, a ≠ j → b ≠ j → weights x j = 0

noncomputable def value (b : I) (x : Term I) := weights x b

structure Holds (a b : I) (d : Stack I) (w : List Bool) : Prop where
  left : Safe a b d.l
  right : Safe a b d.r
  mark : Safe a b d.u
  spread : value b d.l < value b d.r
  coded : value b d.u = value b d.l + (value b d.r - value b d.l) * share a b w

theorem single (a b : I) : Safe a b (.point a) ∧ Safe a b (.point b) := by
  classical
  exact ⟨⟨.single _,fun j h _ => by change atom a j = 0; simp [h]⟩,
    ⟨.single _,fun j _ h => by change atom b j = 0; simp [h]⟩⟩

theorem joining {x y : Term I} (u : Safe a b x) (v : Safe a b y)
    (ne : value b x ≠ value b y) : Safe a b (.joint x y) := by
  refine ⟨.group u.1 v.1 (fun e => ne (congrFun ((Regroup.iff_weights _ _).mp e) b)),?_⟩
  intro j l r
  change pair (weights x) (weights y) j = 0
  rw [pair_apply,u.2 j l r,v.2 j l r]
  norm_num

theorem average (b : I) (x y : Term I) :
    value b (.joint x y) = (value b x + value b y)/2 :=
  pair_apply _ _ b

theorem initial (ab : a ≠ b) : Holds a b (start a b) [] := by
  classical
  obtain ⟨l,r⟩ := single a b
  have s : value b (.point a) < value b (.point b) := by
    change atom a b < atom b b
    simp [ab]
  refine ⟨l,r,joining l r s.ne,s,?_⟩
  dsimp only [start]
  rw [average,middle ab]
  ring

variable {d : Stack I} {w : List Bool}

theorem Holds.inner (h : Holds a b d w) (ab : a ≠ b) :
    value b d.l < value b d.u ∧ value b d.u < value b d.r := by
  rw [h.coded]
  obtain ⟨p,q⟩ := inside ab w
  have s := sub_pos.mpr h.spread
  exact ⟨lt_add_of_pos_right _ (mul_pos s p),by nlinarith [mul_lt_mul_of_pos_left q s]⟩

theorem put (ab : a ≠ b) (h : Holds a b d w) (i : Bool) :
    Holds a b (d.push i) (i :: w) := by
  obtain ⟨l,r⟩ := h.inner ab
  cases i
  · refine ⟨h.left,h.right,joining h.left h.mark l.ne,h.spread,?_⟩
    simp [push]
    rw [average,h.coded,low ab]
    ring
  · refine ⟨h.left,h.right,joining h.right h.mark r.ne',h.spread,?_⟩
    simp [push]
    rw [average,h.coded,high]
    ring

theorem pop_correct (ab : a ≠ b) (h : Holds a b d w) :
    Holds a b (d.pop w.head?) w.tail := by
  have m := joining h.left h.right h.spread.ne
  have s := h.spread
  cases w with
  | nil => exact h
  | cons i w =>
    have e := h.coded
    cases i
    · refine ⟨h.left,m,h.mark,?_,?_⟩ <;> dsimp [pop,mid] <;> rw [average]
      · linarith
      rw [e,low ab]; ring
    · refine ⟨m,h.right,h.mark,?_,?_⟩ <;> dsimp [pop,mid] <;> rw [average]
      · linarith
      rw [e,high]; ring

end Stack
end ReasonProblem.Inscription

namespace ReasonProblem.Inscription.Stack
open ReasonSpace ReasonSpace.Paper
variable {I : Type} [Fintype I] {a b c : I} {d : Stack I} {w : List Bool}

theorem inner_safe (ab : a ≠ b) {x : Term I} (l : Safe a b x)
    (left : value b d.l < value b x) (right : value b x < value b d.r) :
    OnBoth a b (weights x) := by
  have v := valid_weights x
  have e := mass_two ab v l.2
  have lo : 0 ≤ value b d.l := (valid_weights d.l).nn b
  have hi : value b d.r ≤ 1 := Contribution.at_most_whole (valid_weights d.r) b
  have hh : weights x b < 1 := right.trans_le hi
  exact ⟨v,by linarith,lo.trans_lt left,l.2⟩

variable (s : Laws I)

/-- This single question chooses the empty, left or right case.
Neither the written word nor the meaning of the terms occurs as an input. -/
def Says (a b c : I) (d : Stack I) (i : Option Bool) :=
  let u := weights d.u
  let v := weights d.mid
  Permitted a b c u v ∧
    match i with
    | none => Left s a b c u v ∧ Right s a b c u v
    | some false => Left s a b c u v ∧ ¬ Right s a b c u v
    | some true => Right s a b c u v ∧ ¬ Left s a b c u v

theorem top (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : Holds a b d w) : Says s a b c d w.head? := by
  obtain ⟨ll,rr⟩ := h.inner ab
  have l := inner_safe ab (d := d) h.mark ll rr
  have m : value b d.mid = (value b d.l + value b d.r)/2 := average _ _ _
  have lt := h.spread
  have r := inner_safe ab (d := d) (x := d.mid) (joining h.left h.right lt.ne)
    (by linarith) (by linarith)
  obtain ⟨x,ex⟩ := (precisely ab).mp l
  obtain ⟨y,ey⟩ := (precisely ab).mp r
  have e₁ : share a b x = value b d.u := congrFun ex b
  have e₂ : share a b y = value b d.mid := congrFun ey b
  obtain ⟨a₁,b₁⟩ := compare s ab ac bc x y
  rw [e₁,e₂,ex,ey] at a₁ b₁
  have can := permitted ab ac bc x y
  rw [ex,ey] at can
  refine ⟨can,?_⟩
  have e := h.coded
  cases w with
  | nil =>
    rw [middle ab] at e
    exact ⟨a₁.mpr (by linarith),b₁.mpr (by linarith)⟩
  | cons i w =>
    have p := halves ab w
    rw [middle ab] at p
    have pos := sub_pos.mpr lt
    cases i
    · have less : value b d.u < value b d.mid := by
        nlinarith [mul_lt_mul_of_pos_left p.1 pos]
      exact ⟨a₁.mpr less.le,fun g => less.not_ge (b₁.mp g)⟩
    · have less : value b d.mid < value b d.u := by
        nlinarith [mul_lt_mul_of_pos_left p.2 pos]
      exact ⟨b₁.mpr less.le,fun g => less.not_ge (a₁.mp g)⟩

theorem unique_reply {i j : Option Bool}
    (l : Says s a b c d i) (r : Says s a b c d j) : i = j := by
  obtain _|(_|_) := i <;> obtain _|(_|_) := j <;> unfold Says at l r <;> tauto

theorem read_pop (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : Holds a b d w) (i : Option Bool) :
    Says s a b c d i ↔ i = w.head? ∧ Holds a b (d.pop i) w.tail := by
  have out := top s ab ac bc h
  constructor
  · intro r
    have e := unique_reply s r out
    exact ⟨e,e.symm ▸ pop_correct ab h⟩
  rintro ⟨rfl,_⟩
  exact out

end ReasonProblem.Inscription.Stack
