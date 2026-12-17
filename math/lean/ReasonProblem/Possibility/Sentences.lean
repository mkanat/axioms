import ReasonProblem.Possibility.Predicates
import ReasonProblem.Questions.Independent
import ReasonProblem.Ground.Quantifiers

/-! Return to the two sorts of the papers on written questions. Keep
the same legal number expressions and the same formulas, but allow a
predicate variable to range over the possible systems on A, X and B
satisfying the one preference. -/
namespace ReasonProblem.Possibility.Sentences
open ReasonSpace StabilitySearch FirstSuccess Current Written Questions
open Satisfaction
noncomputable section

/-- Both readings use exactly the same answer to a comparison. -/
scoped instance reading (m : Mode) : Mode.View m Input where
  ask s i := look s.val i = true
  closed := by
    intro s i
    cases m
    · exact id
    exact not_not.mp

/-- The only new atomic clause uses the reader on the numeral just
built. The predicate quantifiers concern complete systems, not writings. -/
def interpret (m : Mode) :
    {V W : Type} → Form V W → (V → Term I) → (W → Input) → Prop
  | _,_,.empty,_,_ => m.wrap False
  | _,_,.eq x y,r,_ => m.wrap (Ground.Equation 0 1 r x y)
  | _,_,.test j e,r,d => ∃ x, Ground.Build 0 1 r e x ∧ Reader.read (turn (d j).val) 0 1 x = true
  | _,_,.both p q,r,d => m.wrap (interpret m p r d ∧ interpret m q r d)
  | _,_,.either p q,r,d => m.wrap (interpret m p r d ∨ interpret m q r d)
  | _,_,.give p q,r,d => interpret m p r d → interpret m q r d
  | _,_,.all p,r,d => ∀ x, Ground.Number 0 1 x → interpret m p (bind r x) d
  | _,_,.witness p,r,d => m.wrap (∃ x, Ground.Number 0 1 x ∧ interpret m p (bind r x) d)
  | _,_,.every p,r,d => ∀ s, interpret m p r (bind d s)
  | _,_,.someQ p,r,d => m.wrap (∃ s, interpret m p r (bind d s))

variable (m : Mode) {V W : Type}

theorem agrees (φ : Form V W) {r : V → Term I} {u : V → Count} (d : W → Input)
    (g : ∀ i, Ground.Gives 0 1 (r i) (u i)) :
    interpret m φ r d ↔ m.holds φ u d := by
  have ne : (0:I) ≠ 1 := by decide
  induction φ with
  | empty => exact Iff.rfl
  | eq x y => exact m.congr (Ground.equation ne g x y)
  | test j x =>
    constructor
    · rintro ⟨t,e,h⟩
      rw [(Ground.computes ne g _ _).mp e] at h
      exact h
    exact fun h => ⟨_,(Ground.computes ne g _ _).mpr rfl,h⟩
  | both _ _ l k => exact m.congr (and_congr (l d g) (k d g))
  | either _ _ l k => exact m.congr (or_congr (l d g) (k d g))
  | give _ _ l k => exact imp_congr (l d g) (k d g)
  | all p h =>
    exact (Ground.numbers ne).all (f := fun x => interpret m p (bind r x) d)
      (g := fun y => m.holds p (bind u y) d) (fun _ _ e => h d (Ground.extend g e))
  | witness p h =>
    exact m.congr ((Ground.numbers ne).some (f := fun x => interpret m p (bind r x) d)
      (g := fun y => m.holds p (bind u y) d) (fun _ _ e => h d (Ground.extend g e)))
  | every _ h => exact forall_congr' fun _ => h _ g
  | someQ _ h => exact m.congr (exists_congr fun _ => h _ g)

theorem full (u : V → Count) (d : W → Input) (φ : Form (Option V) W) :
    ∃ s, m.represents u d φ s := by
  obtain ⟨s,h,_,e⟩ := realizes_all fun i => m.holds φ (bind u i) d
  exact ⟨⟨s,h⟩,e⟩

theorem adequate : m.Adequate Input := fun u d φ _ => full m u d φ

theorem comprehension (u : V → Count) (d : W → Input) (φ : Form (Option V) W) :
    m.holds φ.comprehension u d :=
  (m.means_comprehension u d φ).mpr (m.includeProof (full m u d φ))

theorem in_terms (φ : Form (Option Empty) Empty) :
    interpret m φ.comprehension Empty.elim Empty.elim :=
  (agrees m _ (noneGiven Input) (u := absent) fun i => Empty.elim i).mpr (comprehension m _ _ _)

/-- The same sentence whose assertion and denial both escaped the
earlier proof rules now has a definite answer in this interpretation. -/
theorem truth_clause : interpret m truth.comprehension Empty.elim Empty.elim ∧
    ¬m.holds truth.comprehension absent (noneGiven Writing) ∧
    Independent m truth.comprehension :=
  ⟨in_terms m truth,fails m,independent m⟩

/-- A single system simultaneously gives the right answer on every
closed arithmetic sentence. Its answers have no single arithmetic writing. -/
theorem truth_system :
    ∃ s : Input, (∀ i, look s.val i = true ↔ asked m i) ∧
      (∀ {k : Script.Kind} (q : Claim Closed Empty k),
        look s.val (Numbering.claim Numbering.empty q) = true ↔ m.interprets q absent) ∧
      ¬∃ w : Writing, ∀ i, m.asks w i ↔ look s.val i = true := by
  obtain ⟨s,h,_,e⟩ := realizes_all (asked m)
  refine ⟨⟨s,h⟩,e,fun q => (e _).trans (sentence m q),?_⟩
  rintro ⟨w,g⟩
  exact omitted m w fun i => (g i).trans (e i)

end
end ReasonProblem.Possibility.Sentences
