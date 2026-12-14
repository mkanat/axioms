import RelationalSpace.Comparison.Loci

/-! Ball tangency and Proposition 1 of the space paper (§3.2). -/

namespace ObserverAxioms.Comparison

variable {P : Type*} (C : Comparison P)

def Between (a b c : P) : Prop := C.ball a b ∩ C.ball c b = {b}

def line (a b : P) : Set P := {x | C.Between a b x ∨ C.Between b x a ∨ C.Between x a b}

def segment (a b : P) : Set P := {x | C.Between a x b}

def ray (a b : P) : Set P := {x | C.Between a x b ∨ C.Between a b x}

theorem between_iff {a b c : P} :
    C.Between a b c ↔ ∀ x ∈ C.ball a b, x ∈ C.ball c b → x = b := by
  constructor
  · intro h x h₁ h₂
    have hx : x ∈ C.ball a b ∩ C.ball c b := ⟨h₁, h₂⟩
    rwa [show C.ball a b ∩ C.ball c b = {b} from h] at hx
  · intro h
    ext x
    exact ⟨fun hx => h x hx.1 hx.2, fun hx => by
      obtain rfl : x = b := hx
      exact ⟨C.boundary_mem _ _, C.boundary_mem _ _⟩⟩

theorem between_left (a c : P) : C.Between a a c :=
  C.between_iff.mpr fun x hx _ => by rwa [C.ball_self] at hx

theorem between_comm {a b c : P} : C.Between a b c ↔ C.Between c b a := by
  unfold Between
  rw [Set.inter_comm]

theorem between_right (a c : P) : C.Between a c c := C.between_comm.mp (C.between_left c a)

theorem between_self {a b : P} : C.Between a b a ↔ b = a :=
  ⟨fun h => (C.between_iff.mp h a (C.center_mem a b) (C.center_mem a b)).symm,
   fun h => h ▸ C.between_left a a⟩

theorem lt_of_between {a b c : P} (h : C.Between a b c) (ne : b ≠ c) :
    C.lt (a,b) (a,c) := by
  let := C.decidableLt
  by_cases smaller : C.lt (a,b) (a,c)
  · exact smaller
  · exact (ne (C.between_iff.mp h c (C.le_iff.mpr smaller) (C.center_mem c b)).symm).elim

end ObserverAxioms.Comparison

namespace RelationalSpace.Comparison
export ObserverAxioms.Comparison
  (Between line segment ray between_iff between_left between_comm between_right between_self lt_of_between)
end RelationalSpace.Comparison
