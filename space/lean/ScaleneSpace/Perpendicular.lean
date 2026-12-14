module
public import ScaleneSpace.Construction

/-! Incidence consequences of §§16–19, quantified only over existing points. -/

@[expose] public section
namespace ScaleneSpace
variable {P : Type u} {S : Stage P} {a b c d e : P}

/-- Constructor distinction without encoding the labels as indices. -/
macro "distinct_label" : tactic => `(tactic| (intro h; first
  | exact Eq.subst (motive := Four.rec (motive := fun _ => Prop) True False False False) h True.intro
  | exact Eq.subst (motive := Four.rec (motive := fun _ => Prop) False True False False) h True.intro
  | exact Eq.subst (motive := Four.rec (motive := fun _ => Prop) False False True False) h True.intro
  | exact Eq.subst (motive := Four.rec (motive := fun _ => Prop) False False False True) h True.intro))

theorem Straight.cycle (h : Straight S a b c) : Straight S b c a := by
  rcases h with h | h | h
  · exact .inr (.inr h)
  · exact .inl h
  · exact .inr (.inl h)

theorem Straight.reverse (h : Straight S a b c) : Straight S c b a := by
  rcases h with h | h | h
  · exact .inl h.reverse
  · exact .inr (.inr h.reverse)
  · exact .inr (.inl h.reverse)

theorem Aligned.straight {o : Chain I} {p : I → P} (h : Aligned S p o)
    {x y z} (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) : Straight S (p x) (p y) (p z) := by
  rcases o.total xy with xy | yx <;> rcases o.total yz with yz | zy
  · exact .inl (h xy yz)
  · rcases o.total xz with xz | zx
    · exact .inr (.inl (h xz zy).reverse)
    · exact .inr (.inr (h zx xy))
  · rcases o.total xz with xz | zx
    · exact .inr (.inr (h yx xz).reverse)
    · exact .inr (.inl (h yz zx))
  · exact .inl (h zy yx).reverse

/-- Replace either point of a straight pair using §16. -/
theorem straight_exchange (linear : LinearConsistency S)
    (abc : Straight S a b c) (abd : Straight S a b d)
    (ac : a ≠ c) (ad : a ≠ d) (cd : c ≠ d) : Straight S a c d := by
  have distinct {x y z : P} (h : Straight S x y z) : x ≠ y := by
    rcases h with h | h | h
    · exact h.xy
    · exact h.xz.symm
    · exact h.yz
  obtain ⟨o, h⟩ := linear (Four.name a c b d)
    (Four.name_injective ac (distinct abc) ad (distinct abc.cycle).symm cd (distinct abd.cycle))
    abc.reverse.cycle.cycle abd
  exact h.straight (x := .a) (y := .b) (z := .d) (by distinct_label)
    (by distinct_label) (by distinct_label)

/-- A straight triple with equal sides to its third point places that point in the middle. -/
theorem midpoint_of_equal_sides (ad : a ≠ d) (cd : c ≠ d)
    (tie : S.read ⟨a,d,ad⟩ ⟨c,d,cd⟩ = .eq)
    (straight : Straight S a c d) : Midpoint S a d c := by
  let x : Side P := ⟨a,d,ad⟩
  let y : Side P := ⟨c,d,cd⟩
  have tied : S.read x y.reverse = .eq := S.tieTrans tie (S.symmetric y)
  rcases straight with h | h | h
  · have impossible := S.strict_tied h.other_shorter tie
    rw [S.diag] at impossible; separate_outcomes
  · exact ⟨h.reverse, tied⟩
  · have less := h.reverse.other_shorter
    have impossible := S.strict_tied less (S.tie_symm tie)
    rw [S.diag] at impossible; separate_outcomes

theorem nonstraight_of_three_ties (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (first : S.read ⟨a,b,ab⟩ ⟨b,c,bc⟩ = .eq) (second : S.read ⟨b,c,bc⟩ ⟨a,c,ac⟩ = .eq) :
    ¬ Straight S a b c := by
  intro straight
  have m := midpoint_of_equal_sides ac bc (S.tie_symm second) straight
  have smaller := m.toBetween.shorter
  have tied := S.tie_symm (S.tieTrans first second)
  rw [tied] at smaller; separate_outcomes

def Perpendicular (S : Stage P) (a b c d : P) : Prop :=
  ∃ (_ : Midpoint S a b c) (_ : b ≠ d) (ad : a ≠ d) (cd : c ≠ d),
    ¬ Straight S a c d ∧ S.read ⟨a,d,ad⟩ ⟨c,d,cd⟩ = .eq

theorem perpendicular_of_tie (linear : LinearConsistency S) (m : Midpoint S a b c)
    (bd : b ≠ d) (ad : a ≠ d) (cd : c ≠ d) (tie : S.read ⟨a,d,ad⟩ ⟨c,d,cd⟩ = .eq) :
    Perpendicular S a b c d :=
  ⟨m,bd,ad,cd,fun h => no_distinct_midpoints linear m (midpoint_of_equal_sides ad cd tie h) bd,tie⟩

theorem off_entire_line [DecidableEq P] (linear : LinearConsistency S) (h : Perpendicular S a b c d)
    {marks : P → Prop} (line : Line S marks) (ha : marks a) (hc : marks c)
    {x y : P} (hx : marks x) (hy : marks y) : ¬ Straight S x y d := by
  obtain ⟨m,_,ad,cd,off,_⟩ := h
  intro xyd
  have through {w : P} (hw : marks w) (wd : w ≠ d) {i j : P}
      (hi : marks i) (hj : marks j) (ij : i ≠ j) (id' : i ≠ d)
      (iw : i ≠ w) (ijd : Straight S i j d) : Straight S i w d := by
    by_cases jw : j = w
    · exact jw ▸ ijd
    exact straight_exchange linear (line _ _ _ hi hj hw ij iw jw) ijd iw id' wd
  have xy : x ≠ y := by
    rcases xyd with h | h | h
    · exact h.xy
    · exact h.xz.symm
    · exact h.yz
  have xd : x ≠ d := by
    rcases xyd with h | h | h
    · exact h.xz
    · exact h.yz.symm
    · exact h.xy.symm
  by_cases xa : x = a
  · subst x; exact off (through hc cd ha hy xy ad m.xz xyd)
  have xad := through ha ad hx hy xy xd xa xyd
  exact off (through hc cd ha hx (Ne.symm xa) ad m.xz xad.reverse.cycle)

theorem Births.off_entire_line {P : Type} (history : Births P) {S : Stage P} {a b c d : P}
    (linear : LinearConsistency S) (h : Perpendicular S a b c d)
    {marks : P → Prop} (line : Line S marks) (ha : marks a) (hc : marks c)
    {x y : P} (hx : marks x) (hy : marks y) : ¬ Straight S x y d := by
  letI := history.pointEquality
  exact ScaleneSpace.off_entire_line linear h line ha hc hx hy

/-- The terminal mark at a specified separation on the same ray is unique. -/
theorem opposite_unique [DecidableEq P] (linear : LinearConsistency S)
    (m : Midpoint S d b e) (h : Midpoint S d b a) : e = a := by
  by_cases ea : e = a
  · exact ea
  let p := Four.name d e b a
  obtain ⟨o,align⟩ := linear p
    (Four.name_injective m.xz m.xy h.xz m.yz.symm ea h.yz)
    (show Straight S d e b from .inr (.inl m.toBetween.reverse))
    (.inl h.toBetween)
  let rev : Chain Four := ⟨fun i j => o.before j i,o.irrefl,fun h k => o.trans k h,
    fun ne => (o.total ne).symm⟩
  have back : Aligned S p rev := fun h k => (align k h).reverse
  have forward (chain : Chain Four) (f : Aligned S p chain) (db : chain.before .a .c) : False := by
    have ends {k l : Four} (kl : chain.before k l) (u : Midpoint S (p .a) (p .c) (p k))
        (v : Midpoint S (p .a) (p .c) (p l)) : False := by
      have ak : chain.before .a k := by
        rcases chain.total (fun eq => u.xz (congrArg p eq)) with ak | ka
        · exact ak
        · exact (chain.irrefl .a (chain.trans db (f.interior u.reverse.toBetween ka).2)).elim
      have small := (f (f.interior u.toBetween ak).2 kl).shorter
      have tied := S.tieTrans (S.tie_symm u.equalParts) v.equalParts
      rw [tied] at small; separate_outcomes
    rcases chain.total (show Four.b ≠ .d by distinct_label) with k | k
    · exact ends k m h
    · exact ends k h m
  rcases o.total (show Four.a ≠ .c by distinct_label) with k | k
  · exact (forward o align k).elim
  · exact (forward rev back k).elim

end ScaleneSpace
