import ReasonProblem.Ground.Interpretation

/-! The two roles need not have disjoint ranges. In this particular
notation the intersection consists of exactly one participant.
As a numeral it is three. As a question it rejects every numeral. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

open CollectionRatioSyntax
variable {x y : Term I}

def HasB : List Bool → Prop
  | [] => False
  | i :: w => i = true ∨ HasB w

theorem retain (t : Reading.Tree) (w : List Bool) (h : HasB w) : HasB (Reading.post t w) := by
  induction t generalizing w with
  | point => exact .inr (.inr h)
  | joint a b l r => exact l _ (r _ (.inl rfl))

def never : Clause := ⟨_,.empty⟩

theorem shapes (p : Clause) :
    p = never ∨ ∃ x y, Reading.write Reading.closed.more p.2 = .joint x y := by
  obtain ⟨k,p⟩ := p
  cases p with
  | empty => exact .inl rfl
  | test i => exact Empty.elim i
  | eq | both | either | give | all | witness => exact .inr ⟨_,_,rfl⟩

theorem other (p : Clause) : p = never ∨ HasB (marks p) := by
  rcases shapes p with e|⟨x,y,h⟩
  · exact .inl e
  right
  unfold marks
  rw [h]
  exact retain x _ (retain y _ (.inl rfl))

theorem no_B (w : List Bool) (n : Count) (h : Formation.score w ≃ᵣ Formation.value n) :
    ¬ HasB w := by
  induction w generalizing n with
  | nil => exact id
  | cons i w ih =>
    rcases Arithmetic.split n with rfl|⟨t,rfl⟩
    · exact ((Formation.inner (i :: w)).2.not_le h.2).elim
    cases i
    · have k : Formation.score w ≃ᵣ Formation.value t :=
        Formation.cancel (x := Ratio.none) h
      exact fun z => ih t k (Or.resolve_left z Bool.false_ne_true)
    have k : Formation.value (next t) ≤ᵣ Formation.center :=
      Formation.sum_iff.mpr ((Ratio.refl _).add (Formation.bounds t).2)
    exact ((Formation.high w).not_le (h.1.chain k)).elim

theorem only_one (ab : a ≠ b) (v : Number a b x) {q : Clause} (u : Bears a b x q) :
    q = never := by
  obtain ⟨n,h⟩ := v.read
  have g := Formation.test ab (Formation.reads a b (marks q)) (Formation.rates a b n)
    (u.2.symm.trans h.2)
  exact (other q).resolve_right (no_B _ _ g)

def three (a b : I) := wrap a (wrap a (wrap a (.point b)))

theorem overlap (ab : a ≠ b) (x : Term I) :
    Number a b x ∧ Question a b x ↔ Legal x ∧ Regroup x (three a b) := by
  constructor
  · rintro ⟨v,q,u⟩
    cases only_one ab v u
    exact u
  rintro ⟨k,e⟩
  exact ⟨⟨k,_,.more (.more (.more .base)),e⟩,never,k,e⟩

theorem actual_three (ab : a ≠ b) : Number a b (three a b) ∧ Question a b (three a b) :=
  (overlap ab _).mpr ⟨Formation.written ab [false,false],.refl _⟩

theorem always_no (ab : a ≠ b) (m : Mode) (v : Number a b x) : ¬Applies a b m x y := by
  rintro ⟨_,q,u,h⟩
  cases only_one ab v u
  exact m.refuted h

end ReasonProblem.Ground
