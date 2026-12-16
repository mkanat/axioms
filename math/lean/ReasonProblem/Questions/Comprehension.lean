import ReasonProblem.Questions.Substitution

/-! A writing for every arithmetic comprehension instance. Input
predicates can themselves be quantified arithmetic questions. We
splice each writing into the new formula once per occurrence,
substituting its argument in scope. Evaluating it is unnecessary. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {V W : Type}
namespace Form

def numerical : {V W : Type} → Form V W → Prop
  | _,_,.empty => True
  | _,_,.eq _ _ => True
  | _,_,.test _ _ => True
  | _,_,.both a b => numerical a ∧ numerical b
  | _,_,.either a b => numerical a ∧ numerical b
  | _,_,.give a b => numerical a ∧ numerical b
  | _,_,.all a => numerical a
  | _,_,.witness a => numerical a
  | _,_,.every _ => False
  | _,_,.someQ _ => False

def paste (w : Writing) (x : Expr V) : Reading.Formula V :=
  ⟨_,(read w).2.sub (fun _ => x)⟩

def expand : {V W : Type} → Form V W → (W → Writing) → Reading.Formula V
  | _,_,.empty,_ => ⟨_,.empty⟩
  | _,_,.eq x y,_ => ⟨_,.eq x y⟩
  | _,_,.test j x,d => paste (d j) x
  | _,_,.both a b,d => ⟨_,.both (expand a d).2 (expand b d).2⟩
  | _,_,.either a b,d => ⟨_,.either (expand a d).2 (expand b d).2⟩
  | _,_,.give a b,d => ⟨_,.give (expand a d).2 (expand b d).2⟩
  | _,_,.all a,d => ⟨_,.all (expand a d).2⟩
  | _,_,.witness a,d => ⟨_,.witness (expand a d).2⟩
  | _,_,.every _,_ => ⟨_,.empty⟩
  | _,_,.someQ _,_ => ⟨_,.empty⟩

def parameters (r : V → Count) : Option V → Expr (Option Empty) :=
  bind (fun i => (Describe.numeral (r i)).sub Empty.elim) (.var none)

theorem parameters_ok (r : V → Count) (x : Count) :
    ∀ i, (parameters r i).read (bind absent x) = bind r x i := by
  intro i
  cases i with
  | none => rfl
  | some i => exact (Expr.subst_value (ρ := absent) (δ := bind absent x) (σ := Empty.elim)
      (fun i => Empty.elim i) _).trans (Describe.numeral_at _)

def compile (a : Form (Option V) W) (r : V → Count) (d : W → Writing) : Writing :=
  write ⟨_,(a.expand d).2.sub (parameters r)⟩

def comprehension (a : Form (Option V) W) : Form V W :=
  .someQ (.all ((Form.test none (.var none)).equiv a.raise))

end Form
namespace Mode

variable (m : Mode) (r : V → Count) (d : W → Writing)

theorem pasted (w : Writing) (x : Expr V) :
    m.interprets (Form.paste w x).2 r ↔ m.asks w (x.read r) :=
  m.expression (read w).2 (f := fun _ => x) (by
    intro j
    cases j with
    | none => rfl
    | some i => exact Empty.elim i)

theorem expanded (a : Form V W) (h : a.numerical) :
    m.interprets (a.expand d).2 r ↔ m.holds a r d := by
  induction a with
  | empty | eq => cases m <;> exact Iff.rfl
  | test => exact m.pasted _ _ _
  | both _ _ u v =>
    have g := m.congr (and_congr (u r d h.1) (v r d h.2))
    cases m <;> exact g
  | either _ _ u v =>
    have g := m.congr (or_congr (u r d h.1) (v r d h.2))
    cases m <;> exact g
  | give _ _ u v =>
    have g := imp_congr (u r d h.1) (v r d h.2)
    cases m <;> exact g
  | all _ u =>
    have g := forall_congr' fun i => u (bind r i) d h
    cases m <;> exact g
  | witness _ u =>
    have g := m.congr (exists_congr fun i => u (bind r i) d h)
    cases m <;> exact g
  | every | someQ => exact False.elim h

theorem compiled (a : Form (Option V) W) (h : a.numerical) (x : Count) :
    m.asks (a.compile r d) x ↔ m.holds a (bind r x) d :=
  (m.asks_write _ _).trans ((m.expression (a.expand d).2
    (Form.parameters_ok r x)).trans (m.expanded _ _ a h))

section
variable {D : Type} [View m D] (d : W → D)

def represents (a : Form (Option V) W) (w : D) :=
  ∀ x, m.atWord w x ↔ m.holds a (bind r x) d

theorem sides {A B C : Prop} (e : B ↔ C) : (A ↔ B) ↔ (A ↔ C) :=
  ⟨fun h => h.trans e,fun h => h.trans e.symm⟩

theorem means_comprehension (a : Form (Option V) W) :
    m.holds a.comprehension r d ↔ m.wrap (∃ w, m.represents r d a w) := by
  apply m.congr
  apply exists_congr
  intro w
  apply forall_congr'
  intro x
  exact (m.equivalence (bind r x) (bind d w) (.test none (.var none)) a.raise).trans
    (sides (m.raise _ _ _ _))

end

def Adequate (D : Type) [View m D] :=
  ∀ {V W : Type} (r : V → Count) (d : W → D) (a : Form (Option V) W),
    a.numerical → ∃ w, m.represents r d a w

theorem basic_adequate : m.Adequate Writing :=
  fun r d a h => ⟨_,m.compiled r d a h⟩

theorem comprehension {D : Type} [View m D] (g : m.Adequate D) (d : W → D) (a : Form (Option V) W) (h : a.numerical) :
    m.holds a.comprehension r d :=
  (m.means_comprehension _ _ a).mpr (m.includeProof (g r d a h))

end Mode
end ReasonProblem.Questions
