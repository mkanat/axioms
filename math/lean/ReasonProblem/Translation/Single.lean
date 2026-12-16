import ReasonProblem.Foundations.Dispatch
import ReasonProblem.Translation.Format

/-! One finite table, one initial tag and one fixed prefix. Only the
marks of the input change. Prove both the existence of a run and the
behavior of every final stack, even for raw inputs. -/
namespace ReasonProblem.Implementation
open ReasonSpace Paper ReasonComputation Current Simulate Script Inscription

structure Device where
  table : Table.Pages Slot
  tag : List Bool
  index : List Bool

namespace Device
variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Device}

def Stops (m : Device) (s : Laws I) (a b c : I) (i : Count) (d : Table.Memory I Slot) :=
  Table.Finishes s a b c m.table (Table.start a b (prepare m.tag m.index i)) d

def Returns (m : Device) (s : Laws I) (a b c : I) (i y : Count) :=
  ∃ d, m.Stops s a b c i d ∧ Stack.Reads s a b c (d .third) y

def Accurate (m : Device) :=
  ∀ {I : Type} [Fintype I] (s : Laws I) (a b c : I), a ≠ b → a ≠ c → b ≠ c → ∀ i,
    ((∃ d, m.Stops s a b c i d) ↔ ∃ y, dispatcher.Reports i y) ∧
    (∀ d, m.Stops s a b c i d → ∃ y, dispatcher.Reports i y ∧
      ∀ n, Stack.Reads s a b c (d .third) n ↔ n = y)

theorem reads (g : m.Accurate) (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (i y : Count) : m.Returns s a b c i y ↔ dispatcher.Reports i y := by
  obtain ⟨domain,safe⟩ := g s a b c ab ac bc i
  constructor
  · rintro ⟨d,h,r⟩
    obtain ⟨z,t,e⟩ := safe d h
    exact ((e y).mp r).symm ▸ t
  intro t
  obtain ⟨d,h⟩ := domain.mpr ⟨_,t⟩
  obtain ⟨z,u,e⟩ := safe d h
  exact ⟨_,h,(e y).mpr (Certificate.unique_first choices i _ _ t u)⟩

theorem runs (g : m.Accurate) (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    {k j : Kind} (p : Code k j) (x : Data k) (z : Count) :
    m.Returns s a b c (task p x) z ↔ z = data (run p x).1 :=
  (reads g s ab ac bc _ _).trans (computed p x z)

theorem decides (g : m.Accurate) (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (p : Code .num .num) (x z : Count) :
    m.Returns s a b c (task p (.num x)) z ↔ z = eval p x :=
  (reads g s ab ac bc _ _).trans ((Simulate.direct _ _).trans (numerical p x z))

theorem finds (g : m.Accurate) (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (d : Certificate) (x : Count) :
    ((∃ f, m.Stops s a b c (searchFor d x) f) ↔ ∃ y, d.Reports x y) ∧
    (∀ f, m.Stops s a b c (searchFor d x) f → ∃ y, d.Reports x y ∧
      ∀ n, Stack.Reads s a b c (f .third) n ↔ n = y) := by
  obtain ⟨h,u⟩ := g s a b c ab ac bc (searchFor d x)
  refine ⟨h.trans (Simulate.succeeds d x),fun f r => ?_⟩
  obtain ⟨y,t,e⟩ := u f r
  exact ⟨y,Simulate.sound t,e⟩

theorem exactly (g : m.Accurate) (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (d : Certificate) (h : d.Single) (x y : Count) :
    m.Returns s a b c (searchFor d x) y ↔ d.Reports x y :=
  (reads g s ab ac bc _ _).trans (specified d x y h)

end Device

noncomputable def machine (t : Program) (p : ℕ) : Device :=
  ⟨Machine.pages (compile t),Machine.spell (tag t (Turing.PartrecToTM2.init t []).l),
    Machine.spell (raw (Turing.PartrecToTM2.trNat p ++ [.cons]))⟩

theorem single : ∃ m : Device, m.Accurate := by
  obtain ⟨t,f⟩ := Implementation.exact
  obtain ⟨p,r⟩ := (f dispatcher.Reports).mpr
    ⟨Certificate.unique_first choices,dispatcher,fun _ _ => Iff.rfl⟩
  refine ⟨machine t p,?_⟩
  intro I inst s a b c ab ac bc i
  obtain ⟨h,k⟩ := r s a b c ab ac bc i
  have stops (d : Table.Memory I Slot) :
      (machine t p).Stops s a b c i d ↔
        Machine.RunTo s a b c (compile t) (input t p (standard i)) d := by
    unfold Device.Stops machine
    dsimp only
    rw [same_input]
    exact Iff.rfl
  constructor
  · constructor
    · rintro ⟨d,g⟩
      obtain ⟨y,t,_⟩ := k d ((stops d).mp g)
      exact ⟨y,t⟩
    rintro ⟨y,e⟩
    obtain ⟨d,g,_⟩ := (h y).mpr e
    exact ⟨d,(stops d).mpr g⟩
  intro d g
  obtain ⟨y,u,v⟩ := k d ((stops d).mp g)
  have j := v .third
  rw [same_output] at j
  exact ⟨y,u,Stack.reads_iff s ab ac bc j⟩

end ReasonProblem.Implementation
