import ReasonProblem.FiniteRecord.Table

/-! Use one verified device to return the encoded value of any
computable function, including on types with spare numerical codes. -/
namespace ReasonProblem.Recognition.Control
open ReasonSpace.Paper Current Simulate Implementation Interpret.Recursive
noncomputable section
variable {J X Y : Type} [Fintype J] [Primcodable X] [Primcodable Y]
  {m : Device} {a b c : J}

def Gives (m : Device) (s : Laws J) (a b c : J) (d : Certificate) (i y : ℕ) :=
  m.Returns s a b c (searchFor d (standard.symm i)) (standard.symm y)

def Calculates (m : Device) (s : Laws J) (a b c : J) (d : Certificate) (f : X → Y) :=
  ∀ x y, Gives m s a b c d (Encodable.encode x) y ↔ y = Encodable.encode (f x)

theorem calculate (h : m.Accurate) {f : X → Y} (p : Computable f) :
    ∃ d, ∀ {J : Type} [Fintype J] (s : Laws J) (a b c : J),
      a ≠ b → a ≠ c → b ≠ c → Calculates m s a b c d f := by
  let z (i : ℕ) := ((Encodable.decode (α := X) i).map (fun x => Encodable.encode (f x))).getD 0
  have ok : Computable z := Computable.option_getD
    (Computable.option_map Computable.decode
      ((Computable.encode.comp p).comp Computable.snd).to₂) (Computable.const 0)
  obtain ⟨d,e⟩ := (total_graph z).mp ok
  have u : d.Single := by
    intro x y t v w
    exact standard.injective (((e _ _).mp v).trans ((e _ _).mp w).symm)
  refine ⟨d,?_⟩
  intro I _ s i j k ab ac bc x y
  unfold Gives
  rw [Device.exactly h s ab ac bc d u,e]
  simp [z]

end
end ReasonProblem.Recognition.Control
