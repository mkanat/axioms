module
public import ScaleneSpace.FourDirections

/-! A finite witness for the choices in §§18–19. The records witness ranks,
including gap ranks. They make no assignment of Euclidean lengths. -/

@[expose] public section
namespace ScaleneSpace.Cross
open Five Strip

def select (a b c d e : α) : Five → α
  | .a => a | .b => b | .c => c | .d => d | .e => e

inductive Degree where | arm | cross | diameter

def degree : Five → Five → Degree
  | .a => select .arm .arm .diameter .cross .cross
  | .b => select .arm .arm .arm .arm .arm
  | .c => select .diameter .arm .arm .cross .cross
  | .d => select .cross .arm .cross .arm .diameter
  | .e => select .cross .arm .cross .diameter .arm

def row : Degree → Record
  | .arm => [(),(),()]
  | .cross => [(),(),(),()]
  | .diameter => [(),(),(),(),(),()]

def records (p : P → Five) : SideRecords P where
  strip s := row (degree (p s.first) (p s.second))
  reverse s := by
    change row (degree (p s.first) (p s.second)) = row (degree (p s.second) (p s.first))
    cases p s.first <;> cases p s.second <;> rfl
  positive s := by cases degree (p s.first) (p s.second) <;> rfl
  bound x y z _ _ _ := by
    cases degree (p x) (p z) <;> cases degree (p x) (p y) <;> cases degree (p y) (p z) <;> decide

def third : Five → Five → Five
  | .a => select .b .c .b .b .b
  | .b => select .c .b .a .e .d
  | .c => select .b .a .b .b .b
  | .d => select .b .e .b .b .b
  | .e => select .b .d .b .b .b

private theorem triples {x y z : Five}
    (strict : read (row (degree x y)) (row (degree x z)) = .lt)
    (fills : read (gap (row (degree x y)) (row (degree x z))) (row (degree y z)) = .eq)
    (xy : x ≠ y) (yz : y ≠ z) :
    third x y = z ∧ third y z = x ∧ third z x = y := by
  cases x <;> cases y <;> cases z <;> first
    | exact ⟨rfl,rfl,rfl⟩
    | exact (xy rfl).elim
    | exact (yz rfl).elim
    | separate_outcomes

theorem linear (p : P → Five) (inj : ∀ {x y}, p x = p y → x = y) :
    LinearConsistency (records p).stage := by
  have ends {x y z} (h : Between (records p).stage x y z) :=
    triples (x := p x) (y := p y) (z := p z) h.shorter h.fills
      (fun eq => h.xy (inj eq)) (fun eq => h.yz (inj eq))
  have one {x y z} (h : Straight (records p).stage x y z) : third (p x) (p y) = p z := by
    rcases h with h | h | h
    · exact (ends h).1
    · exact (ends h).2.2
    · exact (ends h).2.1
  intro f distinct h k
  have coincide := distinct (inj ((one h.reverse.cycle.cycle).symm.trans (one k)))
  exact ((show Four.b ≠ .d by distinct_label) coincide).elim

def base : FirstFrame.Point → Five
  | none => .c
  | some none => .b
  | some (some none) => .a
  | some (some (some x)) => nomatch x

def fourth : Created FirstFrame.Point → Five
  | none => .d
  | some p => base p

def fifth : Created (Created FirstFrame.Point) → Five
  | none => .e
  | some p => fourth p

def labels : Labels Five (Created (Created FirstFrame.Point)) where
  point
    | .a => some (some FirstFrame.a)
    | .b => some (some FirstFrame.b)
    | .c => some (some FirstFrame.c)
    | .d => some none
    | .e => none
  injective := by intro i j eq; cases i <;> cases j <;> exact congrArg fifth eq

theorem choices : CrossChoices (records fifth).stage labels :=
  ⟨⟨⟨labels.ab.distinct,labels.ac.distinct,(labels.edge b c (by distinct_five)).distinct,
      rfl,rfl⟩,rfl⟩,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩

private theorem label_fifth (p) : labels.point (fifth p) = p := by
  repeat' first | rfl | split | cases ‹Option _› | cases ‹Empty›

theorem fifth_linear : LinearConsistency (records fifth).stage :=
  linear fifth (fun {x y} h => (label_fifth x).symm.trans ((congrArg labels.point h).trans (label_fifth y)))

theorem fourth_linear : LinearConsistency (records fourth).stage :=
  linear fourth (fun {x y} h => Option.some.inj ((label_fifth (some x)).symm.trans
    ((congrArg labels.point h).trans (label_fifth (some y)))))

/-- The first perpendicular point is already fixed at the four-point stage. -/
theorem fourth_mark :
    let A := some FirstFrame.a
    let B := some FirstFrame.b
    let C := some FirstFrame.c
    let D : Created FirstFrame.Point := none
    let S := (records fourth).stage
    let ab : Side _ := ⟨A,B,fun h => FirstFrame.midpoint.xy (Option.some.inj h)⟩
    let ad : Side _ := ⟨A,D,old_ne_fresh _⟩
    let ac : Side _ := ⟨A,C,fun h => FirstFrame.midpoint.xz (Option.some.inj h)⟩
    let bd : Side _ := ⟨B,D,old_ne_fresh _⟩
    Perpendicular S A B C D ∧ S.read bd ab = .eq ∧
    ∃ (lo : S.read ab ad = .lt) (hi : S.read ad ac = .lt),
      S.ranks.read (.gap ⟨_,_,lo⟩) (.gap ⟨_,_,hi⟩) = .lt ∧
      S.ranks.read (.gap ⟨_,_,hi⟩) (.side ab) = .lt := by
  dsimp only
  refine ⟨perpendicular_of_tie fourth_linear ?_ (old_ne_fresh _) (old_ne_fresh _)
    (old_ne_fresh _) rfl,rfl,rfl,rfl,rfl,rfl⟩
  exact ⟨⟨fun h => FirstFrame.midpoint.xy (Option.some.inj h),
    fun h => FirstFrame.midpoint.xz (Option.some.inj h),
    fun h => FirstFrame.midpoint.yz (Option.some.inj h),rfl,rfl⟩,rfl⟩

theorem fifth_placement : Placement (records fourth).stage (records fifth).stage := by
  refine ⟨fun _ _ => rfl, ?_⟩
  dsimp only
  intro i j; cases i <;> cases j <;> rfl

private def tripleRow : Record → Record
  | [] => []
  | u :: s => u :: u :: u :: tripleRow s

private theorem triple_read (x y : Record) : read (tripleRow x) (tripleRow y) = read x y := by
  induction x generalizing y with
  | nil => cases y <;> rfl
  | cons u x ih =>
    cases y with
    | nil => rfl
    | cons v y =>
      exact ih y

private theorem triple_gap (x y : Record) : gap (tripleRow x) (tripleRow y) = tripleRow (gap x y) := by
  induction x generalizing y with
  | nil => cases y <;> rfl
  | cons u x ih =>
    cases y with
    | nil => rfl
    | cons v y =>
      exact ih y

theorem fourth_placement : Placement FirstFrame.triple.stage (records fourth).stage := by
  have side (s : Side FirstFrame.Point) :
      (records fourth).strip (s.map some Option.some.inj) = tripleRow (FirstFrame.triple.strip s) := by
    obtain ⟨x,y,h⟩ := s
    repeat' first | rfl | exact (h rfl).elim | cases ‹Option _› | cases ‹Empty›
  have ranked (s t : Side FirstFrame.Point) :
      (records fourth).stage.read (s.map some Option.some.inj) (t.map some Option.some.inj) =
        FirstFrame.triple.stage.read s t := by
    change read ((records fourth).strip _) ((records fourth).strip _) = _
    rw [side,side]; exact triple_read ..
  refine ⟨ranked, ?_⟩
  dsimp only
  intro i j
  cases i <;> cases j <;> change read _ _ = read _ _ <;>
    simp only [SideRecords.value,side,triple_gap,triple_read] <;> rfl

end ScaleneSpace.Cross
