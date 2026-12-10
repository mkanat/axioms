module

/-! §§1–10. A comparison is a decision on distinct items. A table also returns
the recorded degree for identical inputs, without making a decision on them. -/

@[expose] public section
namespace ScaleneSpace

/-- §1 designates an observer in an arbitrary carrier. -/
structure Observer (Agent : Type u := PUnit) where
  self : Agent

/-- A concrete witness for the one named role in the construction. -/
def Observer.observer : Observer := ⟨PUnit.unit⟩

/-- Distinguish outcomes by their constructors, without encoding them as numbers. -/
def outcomeMatches : Ordering → Ordering → Prop
  | .lt => Ordering.rec (motive := fun _ => Prop) True False False
  | .eq => Ordering.rec (motive := fun _ => Prop) False True False
  | .gt => Ordering.rec (motive := fun _ => Prop) False False True

theorem differentOutcomes {a b : Ordering} (different : ¬ outcomeMatches a b) : a ≠ b := by
  rintro rfl
  cases a <;> exact different True.intro

scoped instance (priority := high) outcomeEquality : DecidableEq Ordering := fun a b => by
  cases a <;> cases b <;> first | exact isTrue rfl | exact isFalse (differentOutcomes id)

macro "separate_outcomes" : tactic => `(tactic| first
  | exact (differentOutcomes (a := .lt) (b := .eq) id (by assumption)).elim
  | exact (differentOutcomes (a := .lt) (b := .gt) id (by assumption)).elim
  | exact (differentOutcomes (a := .eq) (b := .lt) id (by assumption)).elim
  | exact (differentOutcomes (a := .eq) (b := .gt) id (by assumption)).elim
  | exact (differentOutcomes (a := .gt) (b := .eq) id (by assumption)).elim
  | exact (differentOutcomes (a := .gt) (b := .lt) id (by assumption)).elim)

theorem old_ne_fresh (x : P) : some x ≠ none :=
  fun e => Eq.subst (motive := fun p => match p with | none => False | some _ => True) e True.intro

/-- The domain after a single creation contains exactly the old points and the new point. -/
abbrev Created (P : Type u) := Option P

inductive Births : Type → Type 1 where
  | empty : Births Empty
  | create : Births P → Births (Created P)

/-- Birth labels are distinguishable by construction. This supplies decidable
identity for created points without assuming it for arbitrary types. -/
def Births.pointEquality : (births : Births P) → DecidableEq P
  | .empty => fun p => nomatch p
  | .create s => fun
    | none, none => isTrue rfl
    | none, some q => isFalse (old_ne_fresh q).symm
    | some p, none => isFalse (old_ne_fresh p)
    | some p, some q => match s.pointEquality p q with
      | isTrue e => isTrue (congrArg some e)
      | isFalse ne => isFalse fun e => ne (Option.some.inj e)

structure Side (P : Type u) where
  first : P
  second : P
  distinct : first ≠ second

instance [DecidableEq P] : DecidableEq (Side P) := fun e f => by
  obtain ⟨x,y,xy⟩ := e
  obtain ⟨u,v,uv⟩ := f
  by_cases h : x = u
  · subst u
    by_cases k : y = v
    · subst v; exact isTrue rfl
    · exact isFalse fun eq => k (congrArg Side.second eq)
  · exact isFalse fun eq => h (congrArg Side.first eq)

def Side.reverse (a : Side P) : Side P := ⟨a.second, a.first, a.distinct.symm⟩

def Side.map (f : P → Q) (inj : ∀ {x y}, f x = f y → x = y) (e : Side P) : Side Q :=
  ⟨f e.first, f e.second, fun h => e.distinct (inj h)⟩

/-- A comparison table. The diagonal and reversal specify how to look up the
same record. The only substantive ordering laws are the two clauses of §8. -/
structure Table (I : Type u) where
  read : I → I → Ordering
  diag : ∀ x, read x x = .eq
  flip : ∀ x y, read y x = (read x y).swap
  strictTrans : ∀ {x y z}, read x y = .lt → read y z = .lt → read x z = .lt
  tieTrans : ∀ {x y z}, read x y = .eq → read y z = .eq → read x z = .eq

/-- §5 decides exactly one outcome. The propositions are “the first has
lower degree” and “the second has lower degree”, respectively. -/
inductive PairComparison (lower higher : Prop) where
  | less (yes : lower) (no : ¬ higher)
  | tied (noLower : ¬ lower) (noHigher : ¬ higher)
  | greater (no : ¬ lower) (yes : higher)

namespace PairComparison
variable {lower higher : Prop}

def outcome : PairComparison lower higher → Ordering
  | .less .. => .lt
  | .tied .. => .eq
  | .greater .. => .gt

theorem lt_iff (d : PairComparison lower higher) : d.outcome = .lt ↔ lower := by
  cases d with
  | less yes _ => exact ⟨fun _ => yes, fun _ => rfl⟩
  | tied no _ => exact ⟨fun h => (differentOutcomes (a := .eq) (b := .lt) id h).elim,
      fun h => (no h).elim⟩
  | greater no _ => exact ⟨fun h => (differentOutcomes (a := .gt) (b := .lt) id h).elim,
      fun h => (no h).elim⟩

theorem eq_iff (d : PairComparison lower higher) :
    d.outcome = .eq ↔ ¬ lower ∧ ¬ higher := by
  cases d with
  | less yes _ => exact ⟨fun h => (differentOutcomes (a := .lt) (b := .eq) id h).elim,
      fun h => (h.1 yes).elim⟩
  | tied l r => exact ⟨fun _ => ⟨l,r⟩, fun _ => rfl⟩
  | greater _ yes => exact ⟨fun h => (differentOutcomes (a := .gt) (b := .eq) id h).elim,
      fun h => (h.2 yes).elim⟩

theorem reversed (d : PairComparison lower higher) (r : PairComparison higher lower) :
    r.outcome = d.outcome.swap := by
  cases d <;> cases r <;> first | rfl | contradiction
end PairComparison

/-- The §8 transitivity rule is stated only on pairwise distinct items. -/
def TransitiveOnDistinct (r : I → I → Prop) : Prop :=
  ∀ {x y z}, x ≠ y → y ≠ z → x ≠ z → r x y → r y z → r x z

def TiedBy (lower : I → I → Prop) (x y : I) : Prop := ¬ lower x y ∧ ¬ lower y x

namespace Table
variable (T : Table I)

def observe (x y : I) (_ : x ≠ y) : Ordering := T.read x y

/-- Construct the table from just the decisions on distinct items, without
asking the Observer for a self-comparison. Identity tests belong to the representation. -/
def ofDistinct [DecidableEq I] (decision : (x y : I) → x ≠ y → Ordering)
    (reverse : ∀ x y h, decision y x h.symm = (decision x y h).swap)
    (strict : ∀ x y z xy yz xz, decision x y xy = .lt → decision y z yz = .lt →
      decision x z xz = .lt)
    (tied : ∀ x y z xy yz xz, decision x y xy = .eq → decision y z yz = .eq →
      decision x z xz = .eq) : Table I where
  read x y := if h : x = y then .eq else decision x y h
  diag _ := dite_eq_left rfl
  flip x y := by
    by_cases h : x = y
    · subst y; rw [dite_eq_left rfl]; rfl
    · rw [dite_eq_right (Ne.symm h), dite_eq_right h]
      exact reverse x y h
  strictTrans := by
    intro x y z h k
    by_cases xy : x = y
    · subst y; rw [dite_eq_left rfl] at h; separate_outcomes
    by_cases yz : y = z
    · subst z; rw [dite_eq_left rfl] at k; separate_outcomes
    by_cases xz : x = z
    · subst z
      rw [dite_eq_right xy] at h
      rw [dite_eq_right (Ne.symm xy)] at k
      rw [reverse x y xy, h] at k
      separate_outcomes
    rw [dite_eq_right xz]
    exact strict x y z xy yz xz ((dite_eq_right xy).symm.trans h) ((dite_eq_right yz).symm.trans k)
  tieTrans := by
    intro x y z h k
    by_cases xy : x = y
    · subst y; exact k
    by_cases yz : y = z
    · subst z; exact h
    by_cases xz : x = z
    · rw [dite_eq_left xz]
    rw [dite_eq_right xz]
    exact tied x y z xy yz xz ((dite_eq_right xy).symm.trans h) ((dite_eq_right yz).symm.trans k)

/-- Build the entire table using §5 and the two clauses of Transitivity on
distinct triples. Diagonal lookup and reversed reading require no decisions. -/
def ofComparisons [DecidableEq I] (lower : I → I → Prop)
    (compare : ∀ x y, x ≠ y → PairComparison (lower x y) (lower y x))
    (strict : TransitiveOnDistinct lower) (tied : TransitiveOnDistinct (TiedBy lower)) :
    Table I :=
  ofDistinct (fun x y h => (compare x y h).outcome)
    (fun x y h => (compare x y h).reversed (compare y x h.symm))
    (fun x y z xy yz xz h k => (compare x z xz).lt_iff.mpr
      (strict xy yz xz ((compare x y xy).lt_iff.mp h) ((compare y z yz).lt_iff.mp k)))
    (fun x y z xy yz xz h k => (compare x z xz).eq_iff.mpr
      (tied xy yz xz ((compare x y xy).eq_iff.mp h) ((compare y z yz).eq_iff.mp k)))

theorem ofComparisons_observe [DecidableEq I] (lower : I → I → Prop) (compare strict tied)
    (x y : I) (different : x ≠ y) :
    (ofComparisons lower compare strict tied).observe x y different = (compare x y different).outcome :=
  dite_eq_right different

def pullback (f : J → I) : Table J where
  read x y := T.read (f x) (f y)
  diag x := T.diag (f x)
  flip x y := T.flip (f x) (f y)
  strictTrans := T.strictTrans
  tieTrans := T.tieTrans

theorem tie_symm {x y : I} (h : T.read x y = .eq) : T.read y x = .eq := by
  rw [T.flip x y, h]; rfl

theorem asymm {x y : I} (h : T.read x y = .lt) : T.read y x ≠ .lt := by
  rw [T.flip x y, h]; decide

theorem tied_strict {x y z : I} (h : T.read x y = .eq) (k : T.read y z = .lt) :
    T.read x z = .lt := by
  cases q : T.read x z with
  | lt => rfl
  | eq => have bad := T.tieTrans (T.tie_symm h) q; rw [k] at bad; separate_outcomes
  | gt =>
    have zx : T.read z x = .lt := by rw [T.flip x z, q]; rfl
    have bad := T.strictTrans k zx
    rw [T.tie_symm h] at bad; separate_outcomes

theorem strict_tied {x y z : I} (h : T.read x y = .lt) (k : T.read y z = .eq) :
    T.read x z = .lt := by
  cases q : T.read x z with
  | lt => rfl
  | eq => have bad := T.tieTrans q (T.tie_symm k); rw [h] at bad; separate_outcomes
  | gt =>
    have zx : T.read z x = .lt := by rw [T.flip x z, q]; rfl
    have bad := T.strictTrans zx h
    rw [T.tie_symm k] at bad; separate_outcomes

/-- Substituting representatives preserves the complete outcome, including ties. -/
theorem congr {a b c d : I} (h : T.read a b = .eq) (k : T.read c d = .eq) :
    T.read a c = T.read b d := by
  cases q : T.read a c with
  | lt => exact (T.strict_tied (T.tied_strict (T.tie_symm h) q) k).symm
  | eq => exact (T.tieTrans (T.tieTrans (T.tie_symm h) q) k).symm
  | gt =>
    have ca : T.read c a = .lt := by rw [T.flip a c, q]; rfl
    have db := T.strict_tied (T.tied_strict (T.tie_symm k) ca) h
    rw [T.flip d b, db]; rfl

/-- A degree class is specified by its members. No quotient or choice of representatives is needed. -/
def classOf (a : I) (x : I) : Prop := T.read a x = .eq

theorem sameClass {a b : I} : (∀ x, T.classOf a x ↔ T.classOf b x) ↔ T.read a b = .eq :=
  ⟨fun h => (h b).mpr (T.diag b), fun h _ => ⟨T.tieTrans (T.tie_symm h), T.tieTrans h⟩⟩

/-- Any strict order realizing the recorded outcomes agrees on every pair. -/
theorem uniqueOrdering (before : I → I → Prop)
    (less : ∀ x y, T.read x y = .lt → before x y ∧ ¬ before y x)
    (tie : ∀ x y, T.read x y = .eq → ¬ before x y) (x y : I) :
    before x y ↔ T.read x y = .lt := by
  refine ⟨fun h => ?_, fun k => (less x y k).1⟩
  cases k : T.read x y with
  | lt => rfl
  | eq => exact (tie x y k h).elim
  | gt =>
    have yx : T.read y x = .lt := by rw [T.flip x y, k]; rfl
    exact ((less y x yx).2 h).elim

/-- Represent a class extensionally by its members. Class equality below is
pointwise equivalence, so quotient soundness and choice are unnecessary. -/
structure Degree (T : Table I) where
  member : I → Prop
  represented : ∃ x, ∀ y, member y ↔ T.classOf x y

namespace Degree
variable {T : Table I}

def ofItem (x : I) : Degree T := ⟨T.classOf x, x, fun _ => Iff.rfl⟩

def Same (A B : Degree T) := ∀ i, A.member i ↔ B.member i

def Before (A B : Degree T) := ∃ x y, A.member x ∧ B.member y ∧ T.read x y = .lt

theorem ties {A : Degree T} {x y} (hx : A.member x) (hy : A.member y) : T.read x y = .eq := by
  obtain ⟨r,rep⟩ := A.represented
  exact T.tieTrans (T.tie_symm ((rep x).mp hx)) ((rep y).mp hy)

theorem before_iff {A B : Degree T} {x y} (hx : A.member x) (hy : B.member y) :
    A.Before B ↔ T.read x y = .lt := by
  refine ⟨?_, fun h => ⟨x,y,hx,hy,h⟩⟩
  rintro ⟨u,v,hu,hv,h⟩
  exact (T.congr (ties hu hx) (ties hv hy)).symm.trans h

theorem same_iff {A B : Degree T} {x y} (hx : A.member x) (hy : B.member y) :
    A.Same B ↔ T.read x y = .eq := by
  refine ⟨fun e => ties ((e x).mp hx) hy, ?_⟩
  intro tie i
  obtain ⟨r,ra⟩ := A.represented
  obtain ⟨s,sb⟩ := B.represented
  have rs := T.tieTrans ((ra _).mp hx) (T.tieTrans tie (T.tie_symm ((sb _).mp hy)))
  exact (ra i).trans (((T.sameClass.mpr rs) i).trans (sb i).symm)

theorem irreflexive (A : Degree T) : ¬ A.Before A := by
  rintro ⟨x,y,hx,hy,h⟩
  rw [ties hx hy] at h; separate_outcomes

theorem transitive {A B C : Degree T} (ab : A.Before B) (bc : B.Before C) : A.Before C := by
  obtain ⟨u,v,hu,hv,uv⟩ := ab
  obtain ⟨w,x,hw,hx,wx⟩ := bc
  exact ⟨u,x,hu,hx,T.strictTrans uv (T.tied_strict (ties hv hw) wx)⟩

theorem trichotomy (A B : Degree T) : A.Before B ∨ A.Same B ∨ B.Before A := by
  obtain ⟨x,rx⟩ := A.represented
  obtain ⟨y,ry⟩ := B.represented
  have hx := (rx x).mpr (T.diag x)
  have hy := (ry y).mpr (T.diag y)
  cases h : T.read x y with
  | lt => exact .inl ((before_iff hx hy).mpr h)
  | eq => exact .inr (.inl ((same_iff hx hy).mpr h))
  | gt => exact .inr (.inr ((before_iff hy hx).mpr (by rw [T.flip x y,h]; rfl)))

/-- An order on classes agreeing with the observations is unique, pointwise. -/
theorem unique (other : Degree T → Degree T → Prop)
    (agrees : ∀ A B x y, A.member x → B.member y → (other A B ↔ T.read x y = .lt))
    (A B : Degree T) : other A B ↔ A.Before B := by
  obtain ⟨x,rx⟩ := A.represented
  obtain ⟨y,ry⟩ := B.represented
  have hx := (rx x).mpr (T.diag x)
  have hy := (ry y).mpr (T.diag y)
  exact (agrees A B x y hx hy).trans (before_iff hx hy).symm

end Degree
end Table

/-- §§5,7. Endpoint presentations may be reversed without changing their degree. -/
structure Sides (P : Type u) extends Table (Side P) where
  symmetric : ∀ e, read e e.reverse = .eq

def Side.Same (a b : Side P) := a = b ∨ a.reverse = b

/-- At a created stage, only different sides need an Observer decision.
The reversed presentation is filled from Symmetry. -/
def Sides.ofComparisons (history : Births P) (lower : Side P → Side P → Prop)
    (compare : ∀ e f, ¬ e.Same f → PairComparison (lower e f) (lower f e))
    (symmetry : ∀ e, TiedBy lower e e.reverse)
    (strict : TransitiveOnDistinct lower) (tied : TransitiveOnDistinct (TiedBy lower)) : Sides P := by
  letI := history.pointEquality
  let judge (e f : Side P) (ne : e ≠ f) : PairComparison (lower e f) (lower f e) :=
    if h : e.reverse = f then h ▸ PairComparison.tied (symmetry e).1 (symmetry e).2
    else compare e f (fun same => same.elim ne h)
  refine { toTable := Table.ofComparisons lower judge strict tied, symmetric := fun e => ?_ }
  have ne : e ≠ e.reverse := fun h => e.distinct (congrArg Side.first h)
  exact (Table.ofComparisons_observe lower judge strict tied e e.reverse ne).trans
    ((judge e e.reverse ne).eq_iff.mpr (symmetry e))

def Sides.compare (S : Sides P) (a b : Side P) (different : ¬ a.Same b) : Ordering :=
  S.observe a b (fun h => different (.inl h))

theorem Sides.ofComparisons_compare (history : Births P) (lower : Side P → Side P → Prop)
    (compare symmetry strict tied) (e f : Side P) (different : ¬ e.Same f) :
    (ofComparisons history lower compare symmetry strict tied).compare e f different =
      (compare e f different).outcome := by
  have ne : e ≠ f := fun h => different (.inl h)
  have rev : e.reverse ≠ f := fun h => different (.inr h)
  dsimp only [Sides.compare, ofComparisons, Table.observe, Table.ofComparisons, Table.ofDistinct]
  exact (dite_eq_right ne).trans (congrArg PairComparison.outcome (dite_eq_right rev))

/-- §4. A single similarity decision requires only the three existing points. -/
structure SimilarityDecision (x y z : P) where
  xy : x ≠ y
  xz : x ≠ z
  yz : y ≠ z
  outcome : Ordering

def Observer.decideSimilarity (_ : Observer Agent) {x y z : P}
    (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) (outcome : Ordering) : SimilarityDecision x y z :=
  ⟨xy,xz,yz,outcome⟩

/-- Universal Similarity is the shared-endpoint instance of Comparability. -/
def Sides.similarity (S : Sides P) (x y z : P) (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) :
    Ordering :=
  S.compare ⟨x,y,xy⟩ ⟨x,z,xz⟩ (by
    rintro (h | h)
    · exact yz (congrArg Side.second h)
    · exact xy (congrArg Side.first h).symm)

/-- §6. Comparability supplies a decision at every distinct triple, with
exactly the outcome recorded for its two sides. -/
def Sides.universalSimilarity (S : Sides P) {x y z : P}
    (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) :
    { d : SimilarityDecision x y z // d.outcome = S.read ⟨x,y,xy⟩ ⟨x,z,xz⟩ } :=
  ⟨⟨xy,xz,yz,S.similarity x y z xy xz yz⟩, rfl⟩

end ScaleneSpace
