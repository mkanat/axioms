import ReasonComputer.Machine
import ReasonComputation.Universal

/-! Only the comparison theorem needs numerical programs. -/
noncomputable section
namespace ReasonComputer
open ReasonComputation ReasonSpace.Paper.Display Relation

variable {c : Program} {d e : Board} {p n : ℕ}

theorem execute (hc : Interprets c) (h : Ready (compile c) (input c p n) d) (y : Row) :
    Returns d y ↔ ∃ m ∈ interpret p n, output c m = y :=
  (execution h).trans (ReasonComputation.execute hc p n y)

/-- The same physical relation works for every book. Even the universal
book can be fixed before choosing a function, program or input. -/
theorem universal :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ,
      (∃ d, History seed d ∧ Ready (compile c) (input c p n) d) ∧
      ∀ d, Ready (compile c) (input c p n) d → ∀ y, Returns d y ↔ ∃ m ∈ f n, output c m = y := by
  obtain ⟨c,h⟩ := ReasonComputation.universal
  refine ⟨c,?_⟩
  intro f hf
  obtain ⟨p,g⟩ := h f hf
  exact ⟨p,fun n => ⟨prepare ..,fun _ a _ => (execution a).trans (g n _)⟩⟩

theorem unbounded (hc : Interprets c) (h : Ready (compile c) (input c p n) d)
    (undefined : ¬ (interpret p n).Dom) (k : ℕ) : ∃ e, Pulses d k e := by
  induction k with
  | zero => exact ⟨d,.start⟩
  | succ k ih =>
    obtain ⟨e,g⟩ := ih
    obtain ⟨_,w,_,b⟩ := project_path h g.path
    have live : tick w ≠ none := by
      intro stop
      obtain ⟨j,t,r⟩ := reading_exists b
      obtain ⟨m,hm,_⟩ := (execute hc h _).mp ⟨e,g.path,w,j,t,r,stop,rfl⟩
      exact undefined (Part.dom_iff_mem.mpr ⟨m,hm⟩)
    obtain ⟨z,step⟩ := progress b live
    exact ⟨z,.next g step⟩

theorem handoff {b : Board} {w : Tape} {y : Row} (hc : Interprets c)
    (h : Ready (compile c) (input c p n) d)
    (path : ReflTransGen Pulse d e) (g : Prints b w)
    (r : e.labels ≃ b.labels) (obs : ∀ i j k, comparePoints e.decisions i j k ↔
      comparePoints b.decisions (r i) (r j) (r k)) :
    Returns b y ↔ ∃ m ∈ interpret p n, output c m = y := by
  obtain ⟨_,u,_,a⟩ := project_path h path
  cases anonymous a g r obs
  rw [runs g,← runs a,← restart h path,execute hc h]

/-- A single first-paper display supports both choices of designated row. -/
theorem two_starts (b : Book) (i j : Row) :
    ∃ d : Board, History seed d ∧ ReasonComputation.Ready d ∧
      Written d b ∧ Holds d i ∧ Holds d j := by
  obtain ⟨d,h,r,g,k⟩ := ReasonComputation.prepare ((i,j)::b) i
  exact ⟨d,h,r,fun _ m => g _ (List.mem_cons_of_mem _ m),k,(g _ (List.mem_cons_self ..)).2⟩

end ReasonComputer
