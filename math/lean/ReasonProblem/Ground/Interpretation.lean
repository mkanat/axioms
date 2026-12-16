import ReasonProblem.Ground.Quantifiers

/-! Apply the change of range twice. An arithmetic writing
has no question variables. This gives the meaning of application
in the outer language, even inside alternating quantifiers. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {m : Mode} {r : V → Term I} {u : V → Count}
  {d : W → Term I} {v : W → Writing}

theorem inner (ab : a ≠ b) (m : Mode) {s : Script.Kind}
    (p : Claim Closed V s) (h : ∀ i, Gives a b (r i) (u i)) :
    arithmetic a b m p r ↔ m.interprets p u :=
  (evaluate ab m (fun _ => False) (fun _ _ => False) (includeClaim Empty p)
    (.inl (Questions.standard _ _)) (v := Empty.elim) h (fun i => Empty.elim i)).trans
    (m.included p u Empty.elim)

theorem application (ab : a ≠ b) (m : Mode) {z x : Term I} {w : Writing} {n : Count}
    (k : Contains a b z w) (h : Gives a b x n) :
    Applies a b m z x ↔ m.asks w n := by
  have e : ∀ i, Gives a b (bind Empty.elim x i) (bind absent n i) :=
    extend (r := Empty.elim) (u := absent) (fun i => Empty.elim i) h
  constructor
  · rintro ⟨_,q,t,y⟩
    have f : w = Questions.write q := k.unique ab t
    rw [f]
    exact (m.asks_write q n).mpr ((inner ab m q.2 e).mp y)
  intro y
  have g : Bears a b z (Questions.read w) := by
    have l : Contains a b z (Questions.write (Questions.read w)) := by
      rw [Questions.write_read]
      exact k
    exact l
  exact ⟨h.number,_,g,(inner ab m _ e).mpr y⟩

theorem available (ab : a ≠ b) (m : Mode) : Available a b m (Question a b) (Applies a b m) :=
  ⟨Contains a b,questions ab,fun _ _ h n => application ab m h (literal ab n)⟩

theorem meaning (ab : a ≠ b) (m : Mode) (φ : Form V W)
    (h : ∀ i, Gives a b (r i) (u i)) (g : ∀ j, Contains a b (d j) (v j)) :
    Says a b m φ r d ↔ m.holds φ u v :=
  evaluate ab m _ _ _ (.inr (available ab m)) h (fun j n => application ab m (g j) (literal ab n))

theorem sentence (ab : a ≠ b) (m : Mode) (φ : Form Empty Empty) :
    Sentence a b m φ ↔ m.holds φ absent (Empty.elim : Empty → Writing) :=
  meaning ab m φ (fun i => Empty.elim i) (fun j => Empty.elim j)

theorem realized (ab : a ≠ b) (m : Mode) (φ : Form V W) (u : V → Count) (v : W → Writing) :
    let r := fun i => useAt a b (u i)
    let d := fun j => spell a b (v j).val
    Inputs a b r d ∧ (Says a b m φ r d ↔ m.holds φ u v) :=
  ⟨⟨fun _ => (literal ab _).number,fun _ => (written ab _).question⟩,
    meaning ab m φ (fun _ => literal ab _) (fun _ => written ab _)⟩

/-- A change of individuals, including a change of the whole stock.
No relation between the two stocks is required. -/
theorem independent {c e : J} (ab : a ≠ b) (ce : c ≠ e) (m : Mode) (φ : Form Empty Empty) :
    Sentence a b m φ ↔ Sentence c e m φ :=
  (sentence ab m φ).trans (sentence ce m φ).symm

theorem regroup (ab : a ≠ b) (m : Mode) (φ : Form V W)
    (s : Answers.Roles V) (t : Answers.Roles W)
    {r' : V → Term I} {d' : W → Term I} (h : Inputs a b r d)
    (x : ∀ i, Legal (r' i) ∧ Regroup (r' i) (r i))
    (y : ∀ j, Legal (d' j) ∧ Regroup (d' j) (d j)) :
    Says a b m φ r d ↔ Says a b m φ r' d' := by
  obtain ⟨u,v,f,g⟩ := assign s t h
  exact (meaning ab m φ f g).trans
    (meaning ab m φ (u := u) (v := v)
      (fun i => ⟨(x i).1,(x i).2.trans (f i).2⟩)
      (fun j => ⟨(y j).1,(y j).2.trans (g j).2⟩)).symm

end ReasonProblem.Ground
