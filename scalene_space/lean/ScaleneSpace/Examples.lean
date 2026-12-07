module
public import ScaleneSpace.Model

/-! The purely relational content of the triangle and diamond examples (§§6, 9–10). -/

@[expose] public section
namespace ScaleneSpace

def Equilateral (lt : Relation P) (ab bc ac : Pair P) : Prop :=
  Tied lt ab bc ∧ Tied lt bc ac

/-- A necessary comparison pattern for three distinct points on a Euclidean line. -/
def StrictLongest (lt : Relation P) (ab bc ac : Pair P) : Prop :=
  (lt bc ab ∧ lt ac ab) ∨ (lt ab bc ∧ lt ac bc) ∨ (lt ab ac ∧ lt bc ac)

theorem equilateral_no_strict_longest (R : Ranking P) {ab bc ac : Pair P}
    (h : Equilateral R.lt ab bc ac) : ¬ StrictLongest R.lt ab bc ac := by
  rintro (k | k | k)
  · exact h.1.2 k.1
  · exact h.1.1 k.1
  · exact h.2.1 k.2

inductive Corner where
  | a | b | c | d

namespace Corner
/-- Each corner has a predicate inhabited only at that corner. -/
def atCorner : Corner → Corner → Prop
  | .a => Corner.rec (motive := fun _ => Prop) True False False False
  | .b => Corner.rec (motive := fun _ => Prop) False True False False
  | .c => Corner.rec (motive := fun _ => Prop) False False True False
  | .d => Corner.rec (motive := fun _ => Prop) False False False True

theorem distinct {x y : Corner} (h : ¬ x.atCorner y) : x ≠ y := by
  rintro rfl
  cases x <;> exact h True.intro

instance : DecidableEq Corner := by
  intro x y
  cases x <;> cases y <;> first | exact isTrue rfl | exact isFalse (distinct id)

def ab : Pair Corner := ⟨a, b, by decide⟩
def ac : Pair Corner := ⟨a, c, by decide⟩
def ad : Pair Corner := ⟨a, d, by decide⟩
def bc : Pair Corner := ⟨b, c, by decide⟩
def bd : Pair Corner := ⟨b, d, by decide⟩
def cd : Pair Corner := ⟨c, d, by decide⟩
end Corner

namespace Diamond
open Corner

def Pattern (R : Ranking Corner) : Prop :=
  Tied R.lt ab bc ∧ Tied R.lt bc ac ∧ Tied R.lt ac ad ∧ Tied R.lt ad cd ∧ R.lt cd bd

/-- Both equilateral faces, matching distances to the hinge endpoints, and failure
of mutual equidistance for all four corners. -/
theorem observations (R : Ranking Corner) (h : Pattern R) :
    Equilateral R.lt ab bc ac ∧ Equilateral R.lt ac ad cd ∧
    (Tied R.lt ab ad ∧ Tied R.lt bc cd) ∧ ¬ (∀ e f, Tied R.lt e f) := by
  obtain ⟨h₁, h₂, h₃, h₄, longer⟩ := h
  exact ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩, ⟨R.tieTrans h₁ (R.tieTrans h₂ h₃),
    R.tieTrans h₂ (R.tieTrans h₃ h₄)⟩, fun all => (all cd bd).1 longer⟩

def labeling : Model.Labeling Corner where
  size e := match e.first with
    | .a | .c => .short
    | .b => if e.second = .d then .long else .short
    | .d => if e.second = .b then .long else .short
  reverse := by rintro ⟨x, y, _⟩; cases x <;> cases y <;> rfl

theorem realizes : Pattern labeling.ranking :=
  ⟨labeling.tied_iff.mpr rfl, labeling.tied_iff.mpr rfl, labeling.tied_iff.mpr rfl,
    labeling.tied_iff.mpr rfl, ⟨rfl, rfl⟩⟩

def representative : Model.Size → Pair Corner
  | .short => ab
  | .long => bd

/-- Every existing difference in the diamond has the degree of AB or BD. -/
theorem classify (R : Ranking Corner) (h : Pattern R) (e : Pair Corner) :
    Tied R.lt (representative (labeling.size e)) e := by
  obtain ⟨hab_bc, hbc_ac, hac_ad, had_cd, _⟩ := h
  have hab_ac := R.tieTrans hab_bc hbc_ac
  have hab_ad := R.tieTrans hab_ac hac_ad
  have hab_cd := R.tieTrans hab_ad had_cd
  have reversed {f g : Pair Corner} (tie : Tied R.lt f g) : Tied R.lt f g.reverse :=
    R.tieTrans tie (R.reverse g)
  obtain ⟨x, y, ne⟩ := e
  cases x <;> cases y <;> try exact (ne rfl).elim
  · exact R.tiedRefl ab
  · exact hab_ac
  · exact hab_ad
  · exact R.reverse ab
  · exact hab_bc
  · exact R.tiedRefl bd
  · exact reversed hab_ac
  · exact reversed hab_bc
  · exact hab_cd
  · exact reversed hab_ad
  · exact R.reverse bd
  · exact reversed hab_cd

/-- Any realization with the diamond pattern answers every pair comparison identically. -/
theorem allComparisons (R : Ranking Corner) (h : Pattern R) (e f : Pair Corner) :
    R.lt e f ↔ labeling.smaller e f := by
  have longest : R.lt ab bd := R.tiedStrict (classify R h cd) h.2.2.2.2
  apply (R.strict_congr (classify R h e) (classify R h f)).symm.trans
  unfold Model.Labeling.smaller
  cases labeling.size e <;> cases labeling.size f
  · exact ⟨fun k => ((R.tiedRefl ab).1 k).elim, fun k => (Model.Size.short_ne_long k.2).elim⟩
  · exact ⟨fun _ => ⟨rfl, rfl⟩, fun _ => longest⟩
  · exact ⟨fun k => ((R.tiedRefl ab).1 (R.strictTrans longest k)).elim,
           fun k => (Model.Size.short_ne_long k.1.symm).elim⟩
  · exact ⟨fun k => ((R.tiedRefl bd).1 k).elim, fun k => (Model.Size.short_ne_long k.1.symm).elim⟩

theorem long_iff_bd (e : Pair Corner) : labeling.size e = .long ↔ e.Same bd := by
  constructor
  · obtain ⟨x, y, ne⟩ := e
    intro long
    cases x <;> cases y <;> first
      | exact (Model.Size.short_ne_long long).elim
      | exact Or.inl rfl
      | exact Or.inr rfl
  · rintro (h | h)
    · exact congrArg labeling.size h
    · exact (labeling.reverse e).symm.trans (congrArg labeling.size h)

theorem strict_iff_bd (R : Ranking Corner) (h : Pattern R) (e f : Pair Corner) :
    R.lt e f ↔ ¬ e.Same bd ∧ f.Same bd := by
  apply (allComparisons R h e f).trans
  constructor
  · exact fun k => ⟨fun he => Model.Size.short_ne_long (k.1.symm.trans ((long_iff_bd e).mpr he)),
                     (long_iff_bd f).mp k.2⟩
  · rintro ⟨he, hf⟩
    refine ⟨?_, (long_iff_bd f).mpr hf⟩
    cases hs : labeling.size e with
    | short => rfl
    | long => exact (he ((long_iff_bd e).mp hs)).elim

/-- The same comparison holds among four named points of any ambient ranking. -/
theorem strict_on_named_points (R : Ranking P) (point : Corner → P)
    (inj : ∀ {x y}, point x = point y → x = y) (h : Pattern (R.restrict point inj))
    (e f : Pair Corner) :
    R.lt (e.map point inj) (f.map point inj) ↔ ¬ e.Same bd ∧ f.Same bd :=
  strict_iff_bd (R.restrict point inj) h e f

def Equidistant (R : Ranking Corner) (s : Corner → Prop) : Prop :=
  ∀ e f : Pair Corner, e.Within s → f.Within s → Tied R.lt e f

/-- Among the four corners, the largest equidistant subsets are precisely ABC and ACD.
Containing all corners except possibly one expresses the size bound without arithmetic. -/
theorem largestEquidistant (R : Ranking Corner) (h : Pattern R) (s : Corner → Prop) :
    (Equidistant R s ∧ ∃ p, ∀ x, x ≠ p → s x) ↔
    (∀ x, s x ↔ x ≠ d) ∨ (∀ x, s x ↔ x ≠ b) := by
  have longest : R.lt ab bd := R.tiedStrict (classify R h cd) h.2.2.2.2
  have no_bcd (eqd : Equidistant R s) (hb : s b) (hc : s c) (hd : s d) : False :=
    (eqd cd bd ⟨hc, hd⟩ ⟨hb, hd⟩).1 h.2.2.2.2
  have no_abd (eqd : Equidistant R s) (ha : s a) (hb : s b) (hd : s d) : False :=
    (eqd ab bd ⟨ha, hb⟩ ⟨hb, hd⟩).1 longest
  have face {p : Corner} (off : ∀ x, x ≠ p → s x) (missing : ¬ s p) :
      ∀ x, s x ↔ x ≠ p :=
    fun x => ⟨fun hx eq => missing (eq ▸ hx), off x⟩
  have equidistant (missing : ¬ bd.Within s) : Equidistant R s := by
    intro e f he hf
    exact ⟨fun k => missing (Pair.within_same ((strict_iff_bd R h e f).mp k).2 hf),
           fun k => missing (Pair.within_same ((strict_iff_bd R h f e).mp k).2 he)⟩
  constructor
  · rintro ⟨eqd, p, off⟩
    cases p with
    | a => exact (no_bcd eqd (off b (by decide)) (off c (by decide)) (off d (by decide))).elim
    | b => exact Or.inr (face off (fun hb => no_abd eqd (off a (by decide)) hb (off d (by decide))))
    | c => exact (no_abd eqd (off a (by decide)) (off b (by decide)) (off d (by decide))).elim
    | d => exact Or.inl (face off (fun hd => no_abd eqd (off a (by decide)) (off b (by decide)) hd))
  · rintro (hs | hs)
    · exact ⟨equidistant (fun both => (hs d).mp both.2 rfl), d, fun x => (hs x).mpr⟩
    · exact ⟨equidistant (fun both => (hs b).mp both.1 rfl), b, fun x => (hs x).mpr⟩

/-- The consistency witness contains a diamond and admits a genuine, repeatable creation. -/
theorem creation_from_diamond :
    ∃ T : Stage (Option Corner), Model.Admitted T ∧ Placement labeling.stage T bd ab :=
  Model.creation (S := labeling.stage) ⟨⟨inferInstance⟩, labeling, rfl⟩ bd ab
    (fun h => h.2 ⟨rfl, rfl⟩)

end Diamond

namespace Cycle
open Corner

/-- A spoke carries its outer endpoint. A rim pair carries no endpoint. -/
def spoke (e : Pair Corner) : Option Corner :=
  match e.first with
  | .a => some e.second
  | .b | .c | .d => match e.second with
    | .a => some e.first
    | .b | .c | .d => none

def successor : Corner → Corner
  | .a => .a
  | .b => .c
  | .c => .d
  | .d => .b

def before : Option Corner → Option Corner → Bool
  | none => fun _ => false
  | some x => fun
    | none => true
    | some y => decide (x ≠ .a ∧ y = successor x)

def smaller (e f : Pair Corner) : Prop := before (spoke e) (spoke f) = true

theorem pattern :
    (smaller ab ac ∧ smaller ac ad ∧ smaller ad ab) ∧
    (∀ e f, (∃ x, spoke e = some x) → spoke f = none → smaller e f) ∧
    (∀ e f, spoke e = none → spoke f = none → Tied smaller e f) := by
  refine ⟨⟨rfl, rfl, rfl⟩, ?_, ?_⟩
  · rintro e f ⟨x, he⟩ hf
    unfold smaller
    rw [he, hf]
    rfl
  · intro e f he hf
    unfold Tied smaller
    rw [he, hf]
    exact ⟨Bool.noConfusion, Bool.noConfusion⟩

theorem comparable (e f) : Compared smaller e f := by
  unfold Compared Tied smaller
  cases spoke e with
  | none =>
    cases spoke f with
    | none => decide
    | some y => cases y <;> decide
  | some x =>
    cases spoke f with
    | none => cases x <;> decide
    | some y => cases x <;> cases y <;> decide

theorem reverse (e : Pair Corner) : Tied smaller e e.reverse := by
  obtain ⟨x, y, h⟩ := e
  cases x <;> cases y <;> dsimp only [Tied, smaller, Pair.reverse, spoke] <;> decide

theorem triangle {x y z : Corner} (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) :
    TriangleSymmetry smaller xy xz yz := by
  cases x <;> cases y <;> cases z <;>
    first | exact (xy rfl).elim | exact (xz rfl).elim | exact (yz rfl).elim |
      dsimp only [TriangleSymmetry, Tied, smaller, spoke]; decide

theorem not_transitive : ¬ (∀ e f g, smaller e f → smaller f g → smaller e g) :=
  fun trans => Bool.noConfusion (trans ab ac ad rfl rfl)

end Cycle

namespace Triangle
open Corner

/-- The existing points are exactly A, B and D. -/
abbrev Vertex := {x : Corner // x ≠ c}

def forget (e : Pair Vertex) : Pair Corner := e.map Subtype.val Subtype.ext

def sideAB : Pair Vertex :=
  ⟨⟨a, by decide⟩, ⟨b, by decide⟩, fun eq => ab.distinct (congrArg Subtype.val eq)⟩
def sideAD : Pair Vertex :=
  ⟨⟨a, by decide⟩, ⟨d, by decide⟩, fun eq => ad.distinct (congrArg Subtype.val eq)⟩
def sideBD : Pair Vertex :=
  ⟨⟨b, by decide⟩, ⟨d, by decide⟩, fun eq => bd.distinct (congrArg Subtype.val eq)⟩

def labeling : Model.Labeling Vertex where
  size e := Diamond.labeling.size (forget e)
  reverse e := Diamond.labeling.reverse (forget e)

theorem creation_from_triangle :
    ∃ T : Stage (Option Vertex), Model.Admitted T ∧ Placement labeling.stage T sideBD sideAB :=
  Model.creation (S := labeling.stage) ⟨⟨inferInstance⟩, labeling, rfl⟩ sideBD sideAB
    (fun h => h.2 ⟨rfl, rfl⟩)

/-- On ABD, the cycle example orders the sides AD < AB < BD. -/
def smaller (e f : Pair Vertex) : Prop := Cycle.smaller (forget e) (forget f)

theorem side_cases (e : Pair Vertex) :
    Cycle.spoke (forget e) = some d ∨ Cycle.spoke (forget e) = some b ∨
      Cycle.spoke (forget e) = none := by
  obtain ⟨⟨x, hx⟩, ⟨y, hy⟩, ne⟩ := e
  cases x <;> cases y <;> first
    | exact (hx rfl).elim | exact (hy rfl).elim | exact (ne rfl).elim
    | exact Or.inl rfl | exact Or.inr (Or.inl rfl) | exact Or.inr (Or.inr rfl)

theorem chains (e f g : Pair Vertex) :
    (smaller e f → smaller f g → smaller e g) ∧
    (Tied smaller e f → Tied smaller f g → Tied smaller e g) := by
  unfold Tied smaller Cycle.smaller
  rcases side_cases e with he | he | he <;> rcases side_cases f with hf | hf | hf <;>
    rcases side_cases g with hg | hg | hg <;> rw [he, hf, hg] <;> decide

def scalene : Ranking Vertex where
  lt := smaller
  reverse e := Cycle.reverse (forget e)
  similarity _ _ _ _ := Cycle.comparable _ _
  onScale _ := {
    compare := fun _ _ => Cycle.comparable _ _
    strictTrans := fun _ _ _ => (chains _ _ _).1
    tieTrans := fun _ _ _ => (chains _ _ _).2 }

theorem sideOrder : scalene.lt sideAD sideAB ∧ scalene.lt sideAB sideBD := ⟨rfl, rfl⟩

/-- Both alternatives for the excess occur on the same ranked triangle. -/
theorem alternative_excesses :
    ∃ S T : Stage Vertex, S.toRanking = scalene ∧ T.toRanking = scalene ∧
      S.excess sideBD sideAD sideAD ∧ T.excess sideBD sideAD sideAB ∧
      ¬ T.excess sideBD sideAD sideAD :=
  excess_undetermined scalene sideOrder.1 sideOrder.2

end Triangle
end ScaleneSpace
