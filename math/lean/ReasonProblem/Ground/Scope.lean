import ReasonProblem.Ground.Convention
import ReasonProblem.Questions.Independent

/-! Consequences on the participants themselves. In particular the
existential witness to arithmetic comprehension is a legal writing,
including for the negative interpretation. No use of double-negation
elimination is required to produce it. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {r : V → Term I} {u : V → Count} {d : W → Term I} {v : W → Writing}
  {m : Mode} {p h : Form V W}

theorem sound (ab : a ≠ b) (s : Answers.Roles V) (t : Answers.Roles W)
    (data : Inputs a b r d) (proof : Proof m h p) (given : Says a b m h r d) :
    Says a b m p r d := by
  obtain ⟨u,v,f,g⟩ := assign s t data
  exact (meaning ab m p f g).mpr (proof.sound m.basic_adequate u v ((meaning ab m h f g).mp given))

theorem closed (ab : a ≠ b) {φ : Form Empty Empty} (proof : Proof m .yes φ) :
    Sentence a b m φ :=
  (sentence ab _ _).mpr (proof.holds_in m.basic_adequate _ _)

def Represents (a b : I) (m : Mode) (φ : Form (Option V) W)
    (r : V → Term I) (d : W → Term I) (z : Term I) :=
  Question a b z ∧ ∀ x, Number a b x → (Applies a b m z x ↔ Says a b m φ (bind r x) d)

theorem represents (ab : a ≠ b) (m : Mode) (φ : Form (Option V) W)
    (f : ∀ i, Gives a b (r i) (u i)) (g : ∀ j, Contains a b (d j) (v j))
    {z : Term I} {w : Writing} (k : Contains a b z w) :
    Represents a b m φ r d z ↔ m.represents u v φ w := by
  constructor
  · intro h n
    exact (application ab m k (literal ab n)).symm.trans
      ((h.2 _ (literal ab n).number).trans (meaning ab m φ (extend f (literal ab n)) g))
  intro h
  refine ⟨k.question,fun x l => ?_⟩
  obtain ⟨n,t⟩ := l.read
  exact (application ab m k t).trans ((h n).trans (meaning ab m φ (extend f t) g).symm)

theorem comprehension (ab : a ≠ b) (s : Answers.Roles V) (t : Answers.Roles W)
    (data : Inputs a b r d) (φ : Form (Option V) W) (e : φ.numerical) :
    ∃ z, Legal z ∧ ∀ m, Represents a b m φ r d z := by
  obtain ⟨u,v,f,g⟩ := assign s t data
  have k := written ab (φ.compile u v)
  exact ⟨_,k.1,fun m => (represents ab m φ f g k).mpr (m.compiled u v φ e)⟩

open Satisfaction

theorem truth_at (ab : a ≠ b) (m : Mode) {s : Script.Kind} (q : Claim Closed Empty s)
    {x : Term I} (e : Gives a b x (Numbering.claim Numbering.empty q)) :
    Says a b m truth (bind Empty.elim x) Empty.elim ↔ arithmetic a b m q Empty.elim := by
  have h : ∀ i, Gives a b (Empty.elim i) (absent i) := fun i => Empty.elim i
  have g : ∀ j, Contains a b (Empty.elim j) ((Empty.elim : Empty → Writing) j) :=
    fun j => Empty.elim j
  exact (meaning ab m truth (extend h e) g).trans
    ((Satisfaction.sentence m q).trans (inner ab m q h).symm)

theorem missing (ab : a ≠ b) (m : Mode) (z : Term I) :
    ¬Represents a b m truth Empty.elim Empty.elim z := by
  intro h
  obtain ⟨w,e⟩ := h.1.read
  exact omitted m w ((represents ab m truth (fun i => Empty.elim i) (fun j => Empty.elim j) e).mp h)

theorem change_of_writing {F : Clause → Term I} (ab : a ≠ b) (l : ∀ q, Legal (F q))
    (c : Compatible m F) (φ : Form Empty Empty) :
    ReadingOf a b m F φ Empty.elim Empty.elim ↔ Sentence a b m φ :=
  (sufficient ab l c φ (u := absent) (v := Empty.elim)
    (fun i => Empty.elim i) (fun j => Empty.elim j)).trans (sentence ab _ _).symm

theorem boundary (ab : a ≠ b) (m : Mode) :
    ¬Sentence a b m truth.comprehension ∧ Sentence a b m truth.comprehension.deny ∧
      Independent m truth.comprehension := by
  refine ⟨mt (sentence ab _ _).mp (fails m),?_,Satisfaction.independent m⟩
  exact (sentence ab _ _).mpr ((m.denial _ _ _).mpr (fails m))

theorem still_missing {F : Clause → Term I} (ab : a ≠ b) (l : ∀ q, Legal (F q))
    (c : Compatible m F) :
    ¬ReadingOf a b m F truth.comprehension Empty.elim Empty.elim :=
  mt (change_of_writing ab l c _).mp (boundary ab m).1

end ReasonProblem.Ground
