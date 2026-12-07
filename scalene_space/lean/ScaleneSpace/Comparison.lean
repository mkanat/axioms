module

/-! Ordinal comparisons in §§1–9. Point types contain the points of the current stage. -/

@[expose] public section
namespace ScaleneSpace

/-- An endpoint presentation of an unordered difference. Reversal represents the same degree. -/
structure Pair (P : Type u) where
  first : P
  second : P
  distinct : first ≠ second

def Pair.reverse (e : Pair P) : Pair P := ⟨e.second, e.first, e.distinct.symm⟩

/-- Equality of the unordered pairs presented by two endpoint lists. -/
def Pair.Same (e f : Pair P) : Prop := e = f ∨ e.reverse = f

theorem Pair.same_reverse (e : Pair P) : e.Same e.reverse := Or.inr rfl

theorem Pair.same_equivalence : Equivalence (Same (P := P)) where
  refl _ := Or.inl rfl
  symm := by
    rintro _ _ (rfl | rfl)
    · exact Or.inl rfl
    · exact Or.inr rfl
  trans := by
    rintro _ _ _ (rfl | rfl) h <;> rcases h with rfl | rfl
    · exact Or.inl rfl
    · exact Or.inr rfl
    · exact Or.inr rfl
    · exact Or.inl rfl

def Pair.Within (e : Pair P) (s : P → Prop) : Prop := s e.first ∧ s e.second

theorem Pair.within_same {e f : Pair P} (h : e.Same f) {s : P → Prop} :
    e.Within s → f.Within s := by
  rcases h with rfl | rfl
  · exact id
  · exact fun p => ⟨p.2, p.1⟩

/-- Distinct pairs with a common endpoint can be presented from that endpoint. -/
theorem Pair.from_common {x : P} {e f : Pair P}
    (xe : x = e.first ∨ x = e.second) (xf : x = f.first ∨ x = f.second)
    (different : ¬ e.Same f) :
    ∃ (y z : P) (xy : x ≠ y) (xz : x ≠ z),
      y ≠ z ∧ e.Same ⟨x, y, xy⟩ ∧ f.Same ⟨x, z, xz⟩ := by
  have orient (p : Pair P) (atX : x = p.first ∨ x = p.second) :
      ∃ (y : P) (xy : x ≠ y), p.Same ⟨x, y, xy⟩ := by
    rcases atX with h | h <;> subst x
    · exact ⟨_, p.distinct, Or.inl rfl⟩
    · exact ⟨_, p.distinct.symm, Or.inr rfl⟩
  obtain ⟨y, xy, ey⟩ := orient e xe
  obtain ⟨z, xz, fz⟩ := orient f xf
  refine ⟨y, z, xy, xz, ?_, ey, fz⟩
  rintro rfl
  exact different (same_equivalence.trans ey (same_equivalence.symm fz))

def Pair.map (label : P → Q) (inj : ∀ {x y}, label x = label y → x = y) (e : Pair P) : Pair Q :=
  ⟨label e.first, label e.second, fun eq => e.distinct (inj eq)⟩

abbrev Relation (P : Type u) := Pair P → Pair P → Prop

def Tied (lt : Relation P) (e f : Pair P) : Prop := ¬ lt e f ∧ ¬ lt f e

def Compared (lt : Relation P) (e f : Pair P) : Prop :=
  (lt e f ∧ ¬ lt f e) ∨ Tied lt e f ∨ (lt f e ∧ ¬ lt e f)

/-- Endpoints are included. At any third point, membership requires a viewpoint comparison. -/
def OnScale (lt : Relation P) (scale : Pair P) (x : P) : Prop :=
  ∀ (ha : x ≠ scale.first) (hz : x ≠ scale.second),
    Compared lt ⟨x, scale.first, ha⟩ ⟨x, scale.second, hz⟩

def PairOn (lt : Relation P) (scale e : Pair P) : Prop :=
  OnScale lt scale e.first ∧ OnScale lt scale e.second

/-- Similarity alone supplies the common-endpoint comparison, in its viewpoint presentation. -/
theorem incident_from_similarity {lt : Relation P} (similarity : ∀ s p, OnScale lt s p)
    {x : P} {e f : Pair P} (xe : x = e.first ∨ x = e.second)
    (xf : x = f.first ∨ x = f.second) (different : ¬ e.Same f) :
    ∃ p q : Pair P, e.Same p ∧ f.Same q ∧ Compared lt p q := by
  obtain ⟨y, z, xy, xz, yz, he, hf⟩ := Pair.from_common xe xf different
  exact ⟨_, _, he, hf, similarity ⟨y, z, yz⟩ x xy xz⟩

/-- Comparability (§4) and the two transitivity clauses (§6), restricted to one scale. -/
structure ScaleLaws (lt : Relation P) (scale : Pair P) : Prop where
  compare : ∀ {e f}, PairOn lt scale e → PairOn lt scale f → Compared lt e f
  strictTrans : ∀ {e f g}, PairOn lt scale e → PairOn lt scale f → PairOn lt scale g →
    lt e f → lt f g → lt e g
  tieTrans : ∀ {e f g}, PairOn lt scale e → PairOn lt scale f → PairOn lt scale g →
    Tied lt e f → Tied lt f g → Tied lt e g

structure Ranking (P : Type u) where
  lt : Relation P
  /-- Two presentations of the same unordered pair (§5). -/
  reverse : ∀ e, Tied lt e e.reverse
  /-- Similarity (§1). -/
  similarity : ∀ scale x, OnScale lt scale x
  onScale : ∀ scale, ScaleLaws lt scale

namespace Ranking
variable (R : Ranking P)

/-- §9. Fix any endpoints. Both endpoints of every existing pair belong to that scale. -/
theorem covers (scale e : Pair P) : PairOn R.lt scale e :=
  ⟨R.similarity scale e.first, R.similarity scale e.second⟩

theorem compare (e f : Pair P) : Compared R.lt e f :=
  (R.onScale e).compare (R.covers e e) (R.covers e f)

theorem strictTrans {e f g : Pair P} : R.lt e f → R.lt f g → R.lt e g :=
  (R.onScale e).strictTrans (R.covers e e) (R.covers e f) (R.covers e g)

theorem tieTrans {e f g : Pair P} : Tied R.lt e f → Tied R.lt f g → Tied R.lt e g :=
  (R.onScale e).tieTrans (R.covers e e) (R.covers e f) (R.covers e g)

/-- Restrict to named existing points. In particular, a diamond may lie in a larger universe. -/
def restrict (label : Q → P) (inj : ∀ {x y}, label x = label y → x = y) : Ranking Q where
  lt e f := R.lt (e.map label inj) (f.map label inj)
  reverse e := R.reverse (e.map label inj)
  similarity _ _ _ _ := R.compare _ _
  onScale _ := {
    compare := fun _ _ => R.compare _ _
    strictTrans := fun _ _ _ => R.strictTrans
    tieTrans := fun _ _ _ => R.tieTrans }

end Ranking

theorem Tied.symm {lt : Relation P} {e f} (h : Tied lt e f) : Tied lt f e := ⟨h.2, h.1⟩

/-- The mixed clause needs only the comparisons on these three pairs (§2). -/
theorem mixed_of_compared {lt : Relation P} {e f g : Pair P}
    (outcome : Compared lt e g)
    (strictChain : lt f g → lt g e → lt f e)
    (tieChain : Tied lt f e → Tied lt e g → Tied lt f g)
    (ef : Tied lt e f) (fg : lt f g) : lt e g := by
  rcases outcome with h | h | h
  · exact h.1
  · exact ((tieChain ef.symm h).1 fg).elim
  · exact (ef.2 (strictChain fg h.1)).elim

/-- The three viewpoint implications of §2. -/
def TriangleSymmetry (lt : Relation P) {a b z : P}
    (hab : a ≠ b) (haz : a ≠ z) (hbz : b ≠ z) : Prop :=
  let ab : Pair P := ⟨a, b, hab⟩
  let az : Pair P := ⟨a, z, haz⟩
  let bz : Pair P := ⟨b, z, hbz⟩
  (lt ab az → lt bz ab → lt bz az) ∧
  (Tied lt ab az → lt ab bz → lt az bz) ∧
  (Tied lt ab az → Tied lt ab bz → Tied lt az bz)

namespace Ranking
variable (R : Ranking P)

theorem tiedRefl (e : Pair P) : Tied R.lt e e := by
  rcases R.compare e e with h | h | h
  · exact (h.2 h.1).elim
  · exact h
  · exact (h.2 h.1).elim

theorem tiedStrict {e f g} : Tied R.lt e f → R.lt f g → R.lt e g :=
  mixed_of_compared (R.compare e g) R.strictTrans R.tieTrans

theorem strictTied {e f g} (ef : R.lt e f) (fg : Tied R.lt f g) : R.lt e g := by
  rcases R.compare e g with h | h | h
  · exact h.1
  · exact ((R.tieTrans h fg.symm).1 ef).elim
  · exact (fg.2 (R.strictTrans h.1 ef)).elim

theorem symmetry {a b z : P} (hab : a ≠ b) (haz : a ≠ z) (hbz : b ≠ z) :
    TriangleSymmetry R.lt hab haz hbz :=
  ⟨fun h k => R.strictTrans k h, fun h k => R.tiedStrict h.symm k,
    fun h k => R.tieTrans h.symm k⟩

def Le (e f : Pair P) : Prop := R.lt e f ∨ Tied R.lt e f

theorem leRefl (e) : R.Le e e := Or.inr (R.tiedRefl e)

theorem leTotal (e f) : R.Le e f ∨ R.Le f e := by
  rcases R.compare e f with h | h | h
  · exact Or.inl (Or.inl h.1)
  · exact Or.inl (Or.inr h)
  · exact Or.inr (Or.inl h.1)

theorem leTrans {e f g} (ef : R.Le e f) (fg : R.Le f g) : R.Le e g := by
  rcases ef with h | h <;> rcases fg with k | k
  · exact Or.inl (R.strictTrans h k)
  · exact Or.inl (R.strictTied h k)
  · exact Or.inl (R.tiedStrict h k)
  · exact Or.inr (R.tieTrans h k)

/-- Any ranking that realizes the given strict outcomes and ties has the same weak order. -/
theorem uniqueOrdering (other : Relation P)
    (strict : ∀ {e f}, R.lt e f → other e f ∧ ¬ other f e)
    (tie : ∀ {e f}, Tied R.lt e f → other e f) (e f : Pair P) :
    other e f ↔ R.Le e f := by
  constructor
  · intro h
    rcases R.compare e f with k | k | k
    · exact Or.inl k.1
    · exact Or.inr k
    · exact ((strict k.1).2 h).elim
  · rintro (h | h)
    · exact (strict h).1
    · exact tie h

theorem mutualLe_iff_tied {e f} : (R.Le e f ∧ R.Le f e) ↔ Tied R.lt e f := by
  constructor
  · rintro ⟨h | h, k | k⟩
    · exact ((R.tiedRefl e).1 (R.strictTrans h k)).elim
    · exact k.symm
    · exact h
    · exact h
  · exact fun h => ⟨Or.inr h, Or.inr h.symm⟩

/-- Degree classes, compared by their members. This uses only pointwise logical equivalence. -/
theorem sameDegree_iff {e f} :
    (∀ g, Tied R.lt e g ↔ Tied R.lt f g) ↔ Tied R.lt e f :=
  ⟨fun h => (h f).mpr (R.tiedRefl f),
    fun h _ => ⟨R.tieTrans h.symm, R.tieTrans h⟩⟩

theorem strict_congr {e e' f f'} (he : Tied R.lt e e') (hf : Tied R.lt f f') :
    R.lt e f ↔ R.lt e' f' :=
  ⟨fun h => R.strictTied (R.tiedStrict he.symm h) hf,
    fun h => R.strictTied (R.tiedStrict he h) hf.symm⟩

theorem tied_of_same {e f} (h : Pair.Same e f) : Tied R.lt e f := by
  rcases h with rfl | rfl
  · exact R.tiedRefl _
  · exact R.reverse _

/-- The weak order on degrees is independent of the representatives. -/
theorem le_congr {e e' f f'} (he : Tied R.lt e e') (hf : Tied R.lt f f') :
    R.Le e f ↔ R.Le e' f' := by
  constructor
  · rintro (h | h)
    · exact Or.inl ((R.strict_congr he hf).mp h)
    · exact Or.inr (R.tieTrans he.symm (R.tieTrans h hf))
  · rintro (h | h)
    · exact Or.inl ((R.strict_congr he hf).mpr h)
    · exact Or.inr (R.tieTrans he (R.tieTrans h hf.symm))

end Ranking
end ScaleneSpace
