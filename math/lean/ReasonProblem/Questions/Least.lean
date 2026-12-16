import ReasonProblem.Questions.Independent

/-! Least ranges, up to agreement at every numeral. No simultaneous
choice of representatives in the larger range is required. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Mode
variable (m : Mode) {D E V W : Type} [View m D] [View m E]

def Covers (D E : Type) [View m D] [View m E] :=
  ∀ w : E, ∃ z : D, ∀ i, m.atWord z i ↔ m.atWord w i

theorem numerical_transfer (a : Form V W) (g : a.numerical) (r : V → Count)
    {d : W → D} {e : W → E} (u : ∀ j i, m.atWord (d j) i ↔ m.atWord (e j) i) :
    m.holds a r d ↔ m.holds a r e := by
  induction a with
  | empty | eq => exact Iff.rfl
  | test => exact u _ _
  | both _ _ h k => exact m.congr (and_congr (h g.1 r u) (k g.2 r u))
  | either _ _ h k => exact m.congr (or_congr (h g.1 r u) (k g.2 r u))
  | give _ _ h k => exact imp_congr (h g.1 r u) (k g.2 r u)
  | all _ h => exact forall_congr' (fun i => h g (bind r i) u)
  | witness _ h => exact m.congr (exists_congr (fun i => h g (bind r i) u))
  | every | someQ => exact False.elim g

end Mode

namespace Extension
variable {m : Mode} {D : Type} [Mode.View m D]

theorem minimum (g : m.Adequate D) (z : Letter) :
    m.Covers D (Page z) ↔ ∃ d : D, ∀ i, m.atWord d i ↔ z.meaning m i := by
  constructor
  · intro h
    obtain ⟨d,k⟩ := h (literal z)
    exact ⟨d,fun i => (k i).trans (names z m i)⟩
  rintro ⟨d,t⟩ w
  obtain ⟨y,h⟩ := g absent (fun _ => d) (body w) (allowed _)
  exact ⟨y,fun i => (h i).trans (m.numerical_transfer (body w) (allowed _)
    (bind absent i) (d := fun _ => d) (e := setting z) (fun _ => t))⟩

end Extension

namespace Satisfaction
variable {m : Mode} {D : Type} [Mode.View m D]

theorem least (g : m.Adequate D) : m.Covers D Writing := inherits g

theorem exactly_larger (g : m.Adequate D) :
    m.Covers D Extended ↔ ∃ d : D, m.represents absent (noneGiven D) truth d := by
  apply (Extension.minimum g letter).trans
  apply exists_congr
  intro d
  apply forall_congr'
  intro i
  exact Mode.sides (uniform g i).symm

theorem conditional_iff (g : m.Adequate D) :
    m.holds conditional absent (noneGiven D) ↔ m.wrap (m.Covers D Extended) := by
  have e := (m.means_comprehension absent (noneGiven D) truth).trans
    (m.congr (exactly_larger g).symm)
  exact ⟨fun h => e.mp (h (coincide g)),fun h _ => e.mpr h⟩

theorem strict (m : Mode) : m.Covers Extended Writing ∧ ¬m.Covers Writing Extended :=
  ⟨least (Extension.adequate m _),fun g => larger m (g (Extension.literal letter))⟩

end Satisfaction
end ReasonProblem.Questions
