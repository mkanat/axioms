module
public import ScaleneSpace.Comparison

/-! §§11–12. A gap is presented with the lesser side first. Only unequal existing
side degrees have such a presentation. Gap results need not be degrees of sides. -/

@[expose] public section
namespace ScaleneSpace

structure Gap (S : Sides P) where
  low : Side P
  high : Side P
  ordered : S.read low high = .lt

inductive Item (S : Sides P) where
  | side (e : Side P)
  | gap (g : Gap S)

instance {S : Sides P} [DecidableEq P] : DecidableEq (Gap S) := fun g k => by
  obtain ⟨a,b,ab⟩ := g
  obtain ⟨c,d,cd⟩ := k
  by_cases h : a = c
  · subst c
    by_cases j : b = d
    · subst d; exact isTrue rfl
    · exact isFalse fun eq => j (congrArg Gap.high eq)
  · exact isFalse fun eq => h (congrArg Gap.low eq)

/-- At each actual stage one can distinguish the presentations in the
comparison table without an extra decidable-identity axiom. -/
def Births.itemEquality (history : Births P) (S : Sides P) : DecidableEq (Item S) := by
  letI := history.pointEquality
  let side? : Item S → Option (Side P)
    | .side e => some e
    | .gap _ => none
  let gap? : Item S → Option (Gap S)
    | .side _ => none
    | .gap g => some g
  intro i j
  cases i <;> cases j with
  | side x =>
    first
    | exact match decEq _ x with
      | isTrue h => isTrue (congrArg Item.side h)
      | isFalse h => isFalse fun eq => h (Option.some.inj (congrArg side? eq))
    | exact isFalse fun eq => old_ne_fresh x (congrArg side? eq.symm)
  | gap g =>
    first
    | exact match decEq _ g with
      | isTrue h => isTrue (congrArg Item.gap h)
      | isFalse h => isFalse fun eq => h (Option.some.inj (congrArg gap? eq))
    | exact isFalse fun eq => old_ne_fresh g (congrArg gap? eq.symm)

theorem Gap.no_tied_inputs {S : Sides P} (g : Gap S) : S.read g.low g.high ≠ .eq := by
  rw [g.ordered]; decide

theorem Gap.present {S : Sides P} (e f : Side P) (h : S.read e f ≠ .eq) :
    (∃ g : Gap S, g.low = e ∧ g.high = f) ∨ (∃ g : Gap S, g.low = f ∧ g.high = e) := by
  cases q : S.read e f with
  | lt => exact .inl ⟨⟨e,f,q⟩, rfl, rfl⟩
  | eq => exact (h q).elim
  | gt =>
    have fe : S.read f e = .lt := by rw [S.flip e f, q]; rfl
    exact .inr ⟨⟨f,e,fe⟩, rfl, rfl⟩

/-- Swapping inputs asks for the same normalized record. -/
def Gap.ofPair {S : Sides P} (g : Gap S) (a b : Side P) : Prop :=
  (g.low = a ∧ g.high = b) ∨ (g.low = b ∧ g.high = a)

theorem Gap.swap {S : Sides P} {g : Gap S} {a b} : g.ofPair a b ↔ g.ofPair b a :=
  ⟨Or.symm, Or.symm⟩

theorem Gap.exists_iff {S : Sides P} (a b : Side P) :
    (∃ g : Gap S, g.ofPair a b) ↔ S.read a b ≠ .eq := by
  constructor
  · rintro ⟨g,⟨rfl,rfl⟩ | ⟨rfl,rfl⟩⟩
    · exact g.no_tied_inputs
    · exact fun h => g.no_tied_inputs (S.tie_symm h)
  · intro h
    rcases Gap.present a b h with ⟨g,k⟩ | ⟨g,k⟩
    · exact ⟨g,.inl k⟩
    · exact ⟨g,.inr k⟩

theorem Gap.unique {S : Sides P} {g k : Gap S} {a b} (h : g.ofPair a b) (j : k.ofPair a b) :
    g = k := by
  obtain ⟨u,v,uv⟩ := g
  obtain ⟨r,s,rs⟩ := k
  rcases h with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> rcases j with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;>
    first | rfl | exact (S.asymm uv rs).elim

structure Split (S : Sides P) where
  low : Side P
  middle : Side P
  high : Side P
  left_lt : S.read low middle = .lt
  right_lt : S.read middle high = .lt

def Split.left (s : Split S) : Gap S := ⟨_, _, s.left_lt⟩
def Split.right (s : Split S) : Gap S := ⟨_, _, s.right_lt⟩
def Split.whole (s : Split S) : Gap S := ⟨_, _, S.strictTrans s.left_lt s.right_lt⟩

/-- For componentwise dominance, equality of the whole occurs precisely
when both step ranks agree. Shared steps use the diagonal rank lookup. -/
def Combined (left right whole : Ordering) : Prop :=
  left ≠ .gt → right ≠ .gt → whole ≠ .gt ∧ (whole = .eq ↔ left = .eq ∧ right = .eq)

structure Stage (P : Type u) extends Sides P where
  ranks : Table (Item toSides)
  sideRank : ∀ e f, ranks.read (.side e) (.side f) = read e f
  substitute : ∀ g k : Gap toSides, read g.low k.low = .eq → read g.high k.high = .eq →
    ranks.read (.gap g) (.gap k) = .eq
  smaller : ∀ g, ranks.read (.gap g) (.side g.high) = .lt
  complement : ∀ (e f h : Side P) (eh : read e h = .lt) (fh : read f h = .lt),
    ranks.read (.gap ⟨e,h,eh⟩) (.side f) = ranks.read (.gap ⟨f,h,fh⟩) (.side e)
  nested : ∀ s : Split toSides, ranks.read (.gap s.left) (.gap s.whole) = .lt ∧
    ranks.read (.gap s.right) (.gap s.whole) = .lt
  combined : ∀ s t : Split toSides, ∀ swapped : Bool,
    Combined (ranks.read (.gap s.left) (.gap (if swapped then t.right else t.left)))
      (ranks.read (.gap s.right) (.gap (if swapped then t.left else t.right)))
      (ranks.read (.gap s.whole) (.gap t.whole))
  triangle : ∀ x y z (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z)
    (h : read ⟨x,y,xy⟩ ⟨x,z,xz⟩ = .lt),
    ranks.read (.gap ⟨_,_,h⟩) (.side ⟨y,z,yz⟩) ≠ .gt

theorem Stage.triangle_either (S : Stage P) {x y z : P} (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z)
    (g : Gap S.toSides) (inputs : g.ofPair ⟨x,y,xy⟩ ⟨x,z,xz⟩) :
    S.ranks.read (.gap g) (.side ⟨y,z,yz⟩) ≠ .gt := by
  obtain ⟨lo,hi,h⟩ := g
  rcases inputs with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
  · exact S.triangle x y z xy xz yz h
  · let side : Side P := ⟨y,z,yz⟩
    have eq := S.ranks.congr (S.ranks.diag (Item.gap ⟨_,_,h⟩))
      ((S.sideRank side side.reverse).trans (S.symmetric side))
    exact fun larger => S.triangle x z y xz xy yz.symm h (eq.symm.trans larger)

/-- The old and new tables agree on every old outcome: side/side, side/gap and gap/gap.
The new side table is chosen before its gap domain can even be formed. -/
structure Preservation (S : Stage P) (T : Stage Q) (f : P → Q)
    (inj : ∀ {x y}, f x = f y → x = y) : Prop where
  sides : ∀ e k, T.read (e.map f inj) (k.map f inj) = S.read e k
  items : let old : Item S.toSides → Item T.toSides
            | .side e => .side (e.map f inj)
            | .gap g => .gap ⟨_,_, (sides g.low g.high).trans g.ordered⟩
          ∀ i j, T.ranks.read (old i) (old j) = S.ranks.read i j

abbrev Placement (S : Stage P) (T : Stage (Created P)) := Preservation S T some Option.some.inj

end ScaleneSpace
