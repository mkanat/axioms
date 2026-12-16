import ReasonProblem.Ground.Interpretation

/-! A mathematical test of any proposed notation for questions.
No operation evaluating an arbitrary notation is assumed. When
all the proposed spellings are legal, one atomic question with
parameters detects every failure to preserve meaning. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

def Carries (F : Clause → Term I) (z : Term I) (w : Writing) :=
  Legal z ∧ Regroup z (F (Questions.read w))

def Printed (F : Clause → Term I) (z : Term I) := ∃ q, Legal z ∧ Regroup z (F q)

def Test (a b : I) (m : Mode) (F : Clause → Term I) (z x : Term I) :=
  Number a b x ∧ ∃ q, (Legal z ∧ Regroup z (F q)) ∧ arithmetic a b m q.2 (bind Empty.elim x)

def ReadingOf (a b : I) (m : Mode) (F : Clause → Term I) (p : Form V W)
    (r : V → Term I) (d : W → Term I) :=
  Evaluate a b m (Printed F) (Test a b m F) p r d

def Preserves (a b : I) (m : Mode) (F : Clause → Term I) :=
  ∀ {V W : Type} (φ : Form V W) {r : V → Term I} {d : W → Term I}
    {u : V → Count} {v : W → Writing},
    (∀ i, Gives a b (r i) (u i)) → (∀ j, Carries F (d j) (v j)) →
    (ReadingOf a b m F φ r d ↔ m.holds φ u v)

def Compatible (m : Mode) (F : Clause → Term I) :=
  ∀ p q, Regroup (F p) (F q) → ∀ n, m.asks (Questions.write p) n ↔ m.asks (Questions.write q) n

variable {F : Clause → Term I} {m : Mode}

theorem carries {z : Term I} {q : Clause} (h : Legal z) (g : Regroup z (F q)) :
    Carries F z (Questions.write q) := by
  unfold Carries
  rw [Questions.read_write]
  exact ⟨h,g⟩

theorem printed (l : ∀ q, Legal (F q)) : Range (Printed F) (Carries F) := by
  refine ⟨fun {x w} h => ⟨Questions.read w,h⟩,?_,fun w => ⟨_,l _,.refl _⟩⟩
  rintro _ ⟨q,h,g⟩
  exact ⟨_,carries h g⟩

theorem testing (ab : a ≠ b) (c : Compatible m F) {z : Term I} {w : Writing}
    (k : Carries F z w) (n : Count) : Test a b m F z (useAt a b n) ↔ m.asks w n := by
  have e := extend (rel := Gives a b) (r := Empty.elim) (u := absent)
    (fun i => Empty.elim i) (literal ab n)
  constructor
  · rintro ⟨_,q,⟨_,h⟩,p⟩
    have g := c q (Questions.read w) (h.symm.trans k.2) n
    rw [Questions.write_read] at g
    exact g.mp ((m.asks_write q n).mpr ((inner ab m _ e).mp p))
  intro y
  exact ⟨(literal ab _).number,Questions.read w,k,(inner ab m _ e).mpr y⟩

theorem sufficient (ab : a ≠ b) (l : ∀ q, Legal (F q)) (c : Compatible m F) :
    Preserves a b m F := by
  intro V W φ r d u v h g
  exact evaluate ab m _ (Test a b m F) _ (.inr ⟨_,printed l,fun _ _ => testing ab c⟩)
    h (fun j => testing ab c (g j))

theorem necessary (ab : a ≠ b) (l : ∀ q, Legal (F q)) (h : Preserves a b m F) :
    Compatible m F := by
  intro p q e n
  let atom : Form Unit Unit := .test () (.var ())
  have t : ∀ j : Unit, Gives a b (useAt a b n) n := fun _ => literal ab n
  have g : ∀ s, Regroup (F p) (F s) →
      (ReadingOf a b m F atom (fun _ => useAt a b n) (fun _ => F p) ↔
        m.asks (Questions.write s) n) :=
    fun s k => h atom (u := fun _ => n) (v := fun _ => Questions.write s)
      t (fun _ => carries (l p) k)
  exact (g p (.refl _)).symm.trans (g q e)

theorem criterion (ab : a ≠ b) (l : ∀ q, Legal (F q)) :
    Preserves a b m F ↔ Compatible m F :=
  ⟨necessary ab l,sufficient ab l⟩

end ReasonProblem.Ground
