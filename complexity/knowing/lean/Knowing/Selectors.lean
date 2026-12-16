import Knowing.Geometry

/-!
# Forced answers with pins

One name for each original variable, one for Q, three per clause
(private target Y and two selectors). The universal quantifiers in
`rules` range over occurrences, including duplicates.
-/

open ReasonSpace.Paper
namespace Knowing

abbrev Lit (n : ℕ) := Fin n × Bool
abbrev Clause (n : ℕ) := Lit n × Lit n × Lit n
abbrev Formula (n : ℕ) := List (Clause n)
abbrev Pins (n : ℕ) := Fin n → Option Bool
abbrev Name (n m : ℕ) := Fin n ⊕ Option (Fin m × Fin 3)

variable {n m : ℕ}

theorem individuals :
    Fintype.card (Label (Name n m)) = n + 3 * m + 3 := by
  simp [Label, Name]
  omega

/-- The three alternatives are exhaustive. A tie selects the middle slot. -/
def row (s : Reply) (a b c : Prop) : Prop :=
  (s = some true → a) ∧ (s = none → b) ∧ (s = some false → c)

theorem row_iff (a b c : Prop) : (∃ s, row s a b c) ↔ a ∨ b ∨ c := by
  constructor
  · rintro ⟨(_ | (_ | _)), ha, hb, hc⟩
    · exact .inr (.inl (hb rfl))
    · exact .inr (.inr (hc rfl))
    · exact .inl (ha rfl)
  · rintro (h | h | h)
    · exact ⟨some true, by simp [row, h]⟩
    · exact ⟨none, by simp [row, h]⟩
    · exact ⟨some false, by simp [row, h]⟩

def rules (u : Fin 3 → Reply) (a b c : Prop) (q : Reply) : Prop :=
  row (u 1) a b (u 0 = some true) ∧ row (u 2) (u 0 = some false) c (q = some true)

theorem rules_iff (a b c : Prop) (q : Reply) :
    (∃ u, rules u a b c q) ↔ (a ∨ b ∨ c) ∨ q = some true := by
  constructor
  · rintro ⟨u, h, k⟩
    rcases (row_iff ..).mp ⟨_, h⟩ with ha | hb | hy
    · exact .inl (.inl ha)
    · exact .inl (.inr (.inl hb))
    rcases (row_iff ..).mp ⟨_, k⟩ with h' | hc | hq
    · simp [hy] at h'
    · exact .inl (.inr (.inr hc))
    · exact .inr hq
  · rintro ((ha | hb | hc) | hq)
    · exact ⟨![some false, some true, some true], by simp [rules, row, ha]⟩
    · exact ⟨![some false, none, some true], by simp [rules, row, hb]⟩
    · exact ⟨![some true, some false, none], by simp [rules, row, hc]⟩
    · exact ⟨![some true, some false, some false], by simp [rules, row, hq]⟩

def extendsPins (ρ : Pins n) (b : Fin n → Bool) : Prop :=
  ∀ i t, ρ i = some t → b i = t

def sat (f : Formula n) (ρ : Pins n) : Prop :=
  ∃ b : Fin n → Bool, extendsPins ρ b ∧ ∀ c ∈ f,
    b c.1.1 = c.1.2 ∨ b c.2.1.1 = c.2.1.2 ∨ b c.2.2.1 = c.2.2.2

def fits (f : Formula n) (ρ : Pins n) (v : Name n f.length → Reply) (q : Reply) : Prop :=
  v (.inr none) = q ∧
  (∀ i t, ρ i = some t → v (.inl i) = some t) ∧
  ∀ j : Fin f.length, let c := f.get j
                      rules (fun k => v (.inr (some (j, k))))
                        (v (.inl c.1.1) = some c.1.2)
                        (v (.inl c.2.1.1) = some c.2.1.2)
                        (v (.inl c.2.2.1) = some c.2.2.2) q

/-- Quantify over complete lawful spaces, including all their unasked questions. -/
def possible (f : Formula n) (ρ : Pins n) (q : Reply) : Prop :=
  ∃ s : Laws (Label (Name n f.length)), fits f ρ (answer s) q

def forced (f : Formula n) (ρ : Pins n) : Prop :=
  (∃ q, possible f ρ q) ∧ ∀ q, possible f ρ q → q = some true

theorem exact_answers (f : Formula n) (ρ : Pins n) (q : Reply) :
    possible f ρ q ↔ sat f ρ ∨ q = some true := by
  constructor
  · rintro ⟨s, _, pins, h⟩
    by_cases pos : q = some true
    · exact .inr pos
    left
    have fill {i : Fin n} {t : Bool} (a : answer s (.inl i) = some t) :
        (answer s (.inl i)).getD false = t := by rw [a]; rfl
    refine ⟨fun i => (answer s (.inl i)).getD false, fun i t e => fill (pins i t e), ?_⟩
    intro c hc
    obtain ⟨j, rfl⟩ := List.mem_iff_get.mp hc
    exact (((rules_iff ..).mp ⟨_, h j⟩).resolve_right pos).imp fill (Or.imp fill fill)
  · intro h
    have aux : ∃ b : Fin n → Bool, extendsPins ρ b ∧ ∀ j : Fin f.length,
        ∃ u, rules u (some (b (f.get j).1.1) = some (f.get j).1.2)
          (some (b (f.get j).2.1.1) = some (f.get j).2.1.2)
          (some (b (f.get j).2.2.1) = some (f.get j).2.2.2) q := by
      rcases h with ⟨b, pins, ok⟩ | pos
      · refine ⟨b, pins, fun j => (rules_iff ..).mpr (.inl ?_)⟩
        simpa using ok _ (f.get_mem j)
      · refine ⟨fun i => (ρ i).getD false, ?_, fun _ => (rules_iff ..).mpr (.inr pos)⟩
        intro i t e
        simp [e]
    obtain ⟨b, pins, ok⟩ := aux
    choose u hu using ok
    let v : Name n f.length → Reply
      | .inl i => some (b i)
      | .inr none => q
      | .inr (some (j, k)) => u j k
    obtain ⟨s, hs⟩ := realize v
    refine ⟨s, ?_⟩
    rw [hs]
    exact ⟨rfl, fun i t e => congrArg some (pins i t e), hu⟩

theorem consistent (f : Formula n) (ρ : Pins n) : possible f ρ (some true) :=
  (exact_answers ..).mpr (.inr rfl)

theorem forced_iff (f : Formula n) (ρ : Pins n) : forced f ρ ↔ ¬ sat f ρ := by
  constructor
  · intro h hs
    cases h.2 none ((exact_answers ..).mpr (.inl hs))
  · exact fun h => ⟨⟨_, consistent f ρ⟩, fun q hp => ((exact_answers ..).mp hp).resolve_left h⟩

theorem negative_iff (f : Formula n) (ρ : Pins n) :
    possible f ρ (some false) ↔ sat f ρ := by simp [exact_answers]

/-- Total pins suffice to distinguish any two different sets of solutions. -/
theorem continuation_iff (f g : Formula n) :
    (∀ ρ, possible f ρ (some false) ↔ possible g ρ (some false)) ↔
    ∀ b : Fin n → Bool, sat f (some ∘ b) ↔ sat g (some ∘ b) := by
  simp only [negative_iff]
  have transport (a d : Formula n) (ρ : Pins n)
      (h : ∀ b : Fin n → Bool, sat a (some ∘ b) → sat d (some ∘ b)) :
      sat a ρ → sat d ρ := by
    rintro ⟨b, hb, ok⟩
    obtain ⟨c, hc, good⟩ := h b ⟨b, fun _ _ e => Option.some.inj e, ok⟩
    exact ⟨c, fun i t e => (hc i _ rfl).trans (hb i t e), good⟩
  exact ⟨fun h _ => h _, fun h ρ =>
    ⟨transport f g ρ (fun b => (h b).mp), transport g f ρ (fun b => (h b).mpr)⟩⟩

end Knowing
