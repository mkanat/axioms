import ReasonProblem.Higher.Trials

/-! In the proof, mark a cell exactly when that finite observation
suffices. There need be no procedure for preparing the table. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Evidence Possibility Loop
noncomputable section
open Classical

variable {Q W : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)

def stored (t : Replies) (x : W) := bundle t (stream c read x)

def allows (P : Count → W → Prop) (a : Count) :=
  ∃ (i : Count) (s : Loop.State), slot i s = a ∧ ∀ y n,
    state (stream c read y) n = s → P i y

def guide (P : Count → W → Prop) := pattern (allows c read P)

theorem cell (P : Count → W → Prop) (i : Count) (s : Loop.State) :
    guide c read P (standard (slot i s)) = true ↔
      ∀ y n, state (stream c read y) n = s → P i y := by
  simp only [guide,pattern,Equiv.symm_apply_apply,decide_eq_true_eq,allows]
  constructor
  · rintro ⟨j,r,h,k⟩
    obtain ⟨rfl,rfl⟩ := Loop.unique h
    exact k
  exact fun k => ⟨i,s,rfl,k⟩

theorem recognizes (P : Count → W → Prop) (i : Count) (x : W) :
    Accepts (stored c read (guide c read P) x) i ↔ Local read (P i) x := by
  constructor
  · rintro ⟨n,h⟩
    rw [stored,checks,cell] at h
    obtain ⟨l,k⟩ := forward c read n
    exact ⟨l,fun y t => h y n (states.mpr ⟨rfl,k y x (fun q m => (t q m).symm)⟩)⟩
  rintro ⟨l,h⟩
  obtain ⟨n,k⟩ := backward c read l
  refine ⟨n,?_⟩
  rw [stored,checks,cell]
  intro y j e
  obtain ⟨rfl,t⟩ := states.mp e
  exact h y (fun q m => (k y x t q m).symm)

theorem finite_trial (t : Replies) (i : Count) (n : ℕ) :
    ∃ l, ∀ x y, Agree read l x y →
      test (stored c read t x) i n = test (stored c read t y) i n := by
  obtain ⟨l,h⟩ := forward c read n
  refine ⟨l,fun x y e => ?_⟩
  rw [stored,stored,checks,checks,states.mpr ⟨rfl,h x y e⟩]

theorem represents (P : Count → W → Prop) :
    (∃ t, ∀ i x, Accepts (stored c read t x) i ↔ P i x) ↔ ∀ i, Observable read (P i) := by
  constructor
  · rintro ⟨t,g⟩ i x h
    obtain ⟨n,e⟩ := (g i x).mpr h
    obtain ⟨l,k⟩ := finite_trial c read t i n
    exact ⟨l,fun y a => (g i y).mp ⟨n,(k x y a).symm.trans e⟩⟩
  intro h
  exact ⟨guide c read P,fun i x => (recognizes c read P i x).trans ⟨here,h i x⟩⟩

/-- Each bit in a countable family has a single common code, regardless
of which row or which input is later supplied. -/
theorem one_table (P : Count → W → Prop) (ok : ∀ i, Observable read (P i)) :
    ∃ s : World, premise s ∧ coded s ∧ ∀ i x,
      Accepts (stored c read (decode s) x) i ↔ P i x := by
  obtain ⟨t,h⟩ := (represents c read P).mpr ok
  exact ⟨system t,initial_preference _,⟨_,rfl⟩,by rwa [recovered]⟩

end
end ReasonProblem.Higher
