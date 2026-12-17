import ReasonProblem.Diagrams.GrammarReading

/-! Regrouping preserves exactly the participating individuals. Their
occurrence comes from the current stock. A bracket that repeats a reference
never makes a Collection. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {s i j x y z : Sign}

theorem particle {i j : Sign} (e : point i = point j) : i = j := (Raw.parts e).2

theorem composite {x y u v : Sign} (e : bracket x y = bracket u v) :
    x = u ∧ y = v := Raw.parts (Raw.parts e).2

theorem different (i x y : Sign) : point i ≠ bracket x y :=
  fun e => Raw.apart _ _ (Raw.parts e).1

theorem at_point : Uses (point j) i ↔ i = j := by
  have h : ∀ {p u}, Uses p u → ∀ a, p = point a → u = a := by
    intro p u k
    cases k with
    | one => exact fun _ e => particle e
    | left | right => exact fun _ e => (different _ _ _ e.symm).elim
  exact ⟨fun k => h k _ rfl,fun e => e.symm ▸ Uses.one _⟩

theorem at_bracket : Uses (bracket x y) i ↔ Uses x i ∨ Uses y i := by
  have h : ∀ {p u}, Uses p u → ∀ a b, p = bracket a b → Uses a u ∨ Uses b u := by
    intro p u k
    cases k with
    | one => exact fun _ _ e => (different _ _ _ e).elim
    | left _ h => exact fun _ _ e => Or.inl ((composite e).1 ▸ h)
    | right _ h => exact fun _ _ e => Or.inr ((composite e).2 ▸ h)
  exact ⟨fun k => h k _ _ rfl,fun k => k.elim (Uses.left _) (Uses.right _)⟩

theorem Form.existing (h : Form s x) (k : Uses x i) : Listed s i := by
  induction h with
  | single g => exact (at_point.mp k).symm ▸ g
  | joint _ _ l r => exact (at_bracket.mp k).elim l r

theorem Form.present (h : Form s x) : ∃ i, Uses x i := by
  induction h with
  | single => exact ⟨_,.one _⟩
  | joint _ _ l _ =>
    obtain ⟨i,k⟩ := l
    exact ⟨i,.left _ k⟩

theorem Same.formed (h : Same s x y) : Form s x ∧ Form s y := by
  induction h with
  | self k => exact ⟨k,k⟩
  | rev _ v => exact v.symm
  | chain _ _ l r => exact ⟨l.1,r.2⟩
  | joint _ _ l r => exact ⟨.joint l.1 r.1,.joint l.2 r.2⟩
  | swap u v => exact ⟨.joint u v,.joint v u⟩
  | exchange a b c d => exact ⟨.joint (.joint a b) (.joint c d),.joint (.joint a c) (.joint b d)⟩
  | repeatAt v => exact ⟨.joint v v,v⟩

theorem Same.preserves (h : Same s x y) (i : Sign) : Uses x i ↔ Uses y i := by
  induction h with
  | self => exact Iff.rfl
  | rev _ v => exact v.symm
  | chain _ _ l r => exact l.trans r
  | joint _ _ l r => exact at_bracket.trans ((or_congr l r).trans at_bracket.symm)
  | swap => exact at_bracket.trans (or_comm.trans at_bracket.symm)
  | exchange =>
    apply (at_bracket.trans (or_congr at_bracket at_bracket)).trans
    apply Iff.trans _ (at_bracket.trans (or_congr at_bracket at_bracket)).symm
    constructor <;> rintro ((h|h)|(h|h))
    all_goals
      first | exact .inl (.inl h) | exact .inr (.inl h) | exact .inl (.inr h) | exact .inr (.inr h)
  | repeatAt => exact at_bracket.trans ⟨fun u => u.elim id id,Or.inl⟩

theorem Same.individuals (h : Same s (point i) (point j)) : i = j :=
  at_point.mp ((h.preserves i).mp (.one _))

def Collection (s x y : Sign) := Form s x ∧ Form s y ∧ ¬Same s x y

theorem no_repeat : ¬Collection s x x := fun h => h.2.2 (.self h.1)

theorem same_reference (h : Same s x y) : Same s (bracket x y) x :=
  .chain (.joint (.self h.formed.1) (.rev h)) (.repeatAt h.formed.1)

theorem still_existing (h : Form s x) (j : Sign) : Form (.fork j s) x := by
  induction h with
  | single k => exact .single (.more _ k)
  | joint _ _ l r => exact .joint l r

theorem Later.form (a : Form s x) (b : Form s y) (h : Later x y z) : Form s z := by
  induction h with
  | once => exact .joint a b
  | next _ k => exact .joint k b

end Space

end ReasonProblem.Diagrams.Reflection
