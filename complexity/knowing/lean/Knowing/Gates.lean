import Knowing.Restriction

/-!
# Shared gates under restriction

A circuit starts with a set of available signals and adds the result of
one gate at a time. Either input may be any earlier signal, without
consuming it. Restricting inputs does not unfold a circuit to a formula.
-/

namespace Knowing

abbrev Signal (X : Type) := X → Prop

def binaryGate {X : Type} (conj : Bool) (a b : Signal X) : Signal X :=
  if conj then fun x => a x ∧ b x else fun x => a x ∨ b x

inductive Gates {X : Type} (base : Set (Signal X)) : ℕ → Set (Signal X) → Prop
  | start : Gates base 0 base
  | join {n A a b} (conj : Bool) (h : Gates base n A) (ha : a ∈ A) (hb : b ∈ A) :
      Gates base (n+1) (insert (binaryGate conj a b) A)

def Computes {X : Type} (base : Set (Signal X)) (n : ℕ) (f : Signal X) :=
  ∃ A, Gates base n A ∧ f ∈ A

variable {X Y : Type}

theorem Computes.restrict {src : Set (Signal X)} {dst : Set (Signal Y)} {f : Signal X}
    {n : ℕ} (c : Computes src n f) (r : Y → X) (legal : ∀ a ∈ src, (a ∘ r) ∈ dst) :
    Computes dst n (f ∘ r) := by
  obtain ⟨A, hA, hf⟩ := c
  suffices ∃ B, Gates dst n B ∧ ∀ a ∈ A, (a ∘ r) ∈ B by
    obtain ⟨B, gen, maps⟩ := this
    exact ⟨B, gen, maps f hf⟩
  clear hf
  induction hA with
  | start => exact ⟨_, .start, legal⟩
  | @join n A a b op _ ha hb ih =>
    obtain ⟨B, gen, maps⟩ := ih
    refine ⟨_, .join op gen (maps a ha) (maps b hb), ?_⟩
    intro z hz
    rcases Set.mem_insert_iff.mp hz with rfl | hz
    · cases op <;> exact Set.mem_insert _ _
    · exact Set.mem_insert_of_mem _ (maps z hz)

namespace Matching
variable {V : Type}

/-- Free constants and input wires. -/
def inputs (V : Type) : Set (Signal (Graph V)) :=
  {f | (∃ p : Prop, ∀ g, f g ↔ p) ∨ ∃ i j, ∀ g, f g ↔ g i j}

def fixedOutside (green : Graph V) (g h : Graph V) : Prop :=
  ∀ i j, ¬green i j → (g i j ↔ h i j)

/-- Preprocessing can use any function whatsoever of the other edge bits. -/
def advice (green : Graph V) : Set (Signal (Graph V)) :=
  {f | ∀ g h, fixedOutside green g h → (f g ↔ f h)}

def rises (green : Graph V) (f : Signal (Graph V)) :=
  ∀ g h, fixedOutside green g h → (∀ i j, g i j → h i j) → f g → f h

/-- If neither end of a NOT gate can drop when green bits increase,
both ends are independent of the green bits. -/
theorem stable_not {green : Graph V} {f : Signal (Graph V)}
    (h : rises green f) (hn : rises green (fun g => ¬ f g)) :
    (fun g => ¬ f g) ∈ advice green := by
  intro g k same
  let u : Graph V := fun i j => g i j ∨ k i j
  have a : fixedOutside green g u :=
    fun i j e => ⟨Or.inl, fun h' => h'.elim id (same i j e).mpr⟩
  have b : fixedOutside green k u :=
    fun i j e => ⟨Or.inr, fun h' => h'.elim (same i j e).mp id⟩
  exact ⟨fun hg hk => hn g u a (fun _ _ => Or.inl) hg (h k u b (fun _ _ => Or.inr) hk),
    fun hk hg => hn k u b (fun _ _ => Or.inr) hk (h g u a (fun _ _ => Or.inl) hg)⟩

/-- No loss of size, no ordering assumption and arbitrary overlap at AND gates. -/
theorem switch_bound [Fintype V] (green : Graph V) {m s : ℕ}
    (space : (m+1)*(m+1) + (m+1)*m ≤ Fintype.card V)
    (a b : Cell m → V) (ha : Function.Injective a) (hb : Function.Injective b)
    (pass : ∀ z, green (a z) (b z))
    (h : Computes (inputs V ∪ advice green) s perfect) :
    Computes (inputs (Fin (m+1))) s perfect := by
  obtain ⟨p⟩ := restrict green space a b ha hb pass
  have eq : (perfect ∘ p.apply) = perfect := funext fun g => propext (p.correct g)
  rw [← eq]
  apply h.restrict p.apply
  intro f hf
  let zero : Graph (Fin (m+1)) := fun _ _ => False
  rcases hf with (⟨q, hq⟩ | ⟨i, j, hij⟩) | red
  · exact .inl ⟨q, fun g => hq _⟩
  · rcases p.coordinate i j with ⟨u, v, step⟩ | constant
    · exact .inr ⟨u, v, fun g => (hij _).trans (step g)⟩
    · exact .inl ⟨p.apply zero i j, fun g => (hij _).trans (constant g zero)⟩
  · exact .inl ⟨f (p.apply zero), fun g =>
      red _ _ fun i j e => p.fixed i j e g zero⟩

end Matching
end Knowing
