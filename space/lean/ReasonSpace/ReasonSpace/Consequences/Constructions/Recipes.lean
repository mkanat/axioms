import ReasonSpace.Consequences.Constructions.Grid
import ReasonSpace.Consequences.Constructions.FiniteSearch

/-! A recipe is realized by a finite history. Each step has a new label,
a completion extending every old answer, and the two legal decisions.
The sets and drawings in this file are certificates for that assertion. -/
noncomputable section
namespace ReasonSpace.Paper
universe u
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
structure Display (V : Type*) [NormedAddCommGroup V] [InnerProductSpace ℝ V] where
  labels : Type u
  finite : Fintype labels
  decisions : @Laws labels finite
  drawing : labels → V
  verifies : @RepresentsAll labels V finite _ _ drawing decisions

attribute [instance] Display.finite
namespace Display
variable {d f g : Display.{u} V}

def Has (d : Display.{u} V) (x : V) := x ∈ Set.range d.drawing

/-- At each addition choose which role the new label fills. -/
inductive History (d : Display.{u} V) : Display.{u} V → Prop
  | start : History d d
  | step {f : Display.{u} V} (h : History d f)
      {next : Laws (Option f.labels)} {x : V}
      (ok : Extends f.decisions next)
      (h' : RepresentsAll (System.insert f.drawing x) next)
      (i j : f.labels) (test :
        next.M (atom (some i)) (atom none) (atom (some j)) ∨
        next.M (atom (some i)) (atom (some j)) (atom none)) :
      History d ⟨_,inferInstance,next,_,h'⟩

theorem History.thenDo (h : History d f) (k : History f g) : History d g := by
  induction k with
  | start => exact h
  | step _ ok u i j test ih => exact ih.step ok u i j test

theorem History.retain (h : History d f) {x : V} (a : d.Has x) : f.Has x := by
  induction h with
  | start => exact a
  | step _ _ _ _ _ _ ih =>
    obtain ⟨i,e⟩ := ih
    exact ⟨some i,e⟩

end Display

namespace FiniteSearch
open Display
variable {I : Type u}

/-- Bound the number of questions on every branch. Charge each scan its
worst case and each creation the two decisions in its request. -/
def Within : {J : Type u} → Plan J → [DecidableEq J] → ℕ → Prop
  | _,.done _,_,_ => True
  | J,.step o a b reuse fresh,_,limit =>
    ∀ xs : List J, xs.Nodup → (∀ i, i ∈ xs) →
      let cost := (choose o a b xs).bound
      cost + 2 ≤ limit ∧
      (∀ j, Within (reuse j) (limit - cost)) ∧ Within fresh (limit - cost - 2)

/-- After j operations there are at most k+j labels. Charge two questions
per non-endpoint and two for creation. Sum over j from 0 to n-1. -/
def budget (k n : ℕ) := 2 * n * (k - 2) + n * (n + 1)

theorem Steps.within [Fintype I] [DecidableEq I] {plan : Plan I} {n limit : ℕ}
    (steps : Steps plan n) (enough : budget (Fintype.card I) n ≤ limit) :
    Within plan limit := by
  induction n generalizing I limit with
  | zero =>
    cases plan with
    | done => trivial
    | step => obtain ⟨m,e,_⟩ := steps; omega
  | succ n ih =>
    cases plan with
    | done => cases (show n+1 = 0 from steps)
    | step o a b reuse fresh =>
      obtain ⟨m,e,r,f⟩ := steps
      cases Nat.succ.inj e
      intro xs nodup full
      have h := bound o a b xs nodup full
      have k : (choose o a b xs).bound + 2 + budget (Fintype.card I + 1) n ≤ limit := by
        apply le_trans _ enough
        unfold budget
        have inc : Fintype.card I + 1 - 2 ≤ Fintype.card I - 2 + 1 := by omega
        nlinarith [Nat.mul_le_mul_left (2*n) inc]
      have mono : budget (Fintype.card I) n ≤ budget (Fintype.card I + 1) n :=
        Nat.add_le_add_right (Nat.mul_le_mul_left _ (by omega)) _
      refine ⟨by omega,fun j => ih (r j) ?_,ih f ?_⟩
      · omega
      · rw [Fintype.card_option]
        omega

def program (r : Recipe I) : Plan I := compile r id (fun _ _ i => .done i)

/-- Run a certified plan from the current stage, scanning each label once.
The history records every fresh label and the legal decisions that placed it. -/
theorem Good.history [Fintype I] [DecidableEq I] {s : Laws I} {p : I → V} {x : V}
    {plan : Plan I} {n : ℕ} (good : Good x plan p) (steps : Steps plan n)
    (h : RepresentsAll p s) :
    let start : Display.{u} V := ⟨I,inferInstance,s,p,h⟩
    ∃ e, start.History e ∧ e.Has x := by
  classical
  induction n generalizing I with
  | zero =>
    cases plan with
    | done i => exact ⟨_,.start,i,good⟩
    | step => obtain ⟨_,e,_⟩ := steps; omega
  | succ n ih =>
    cases plan with
    | done => cases (show n+1 = 0 from steps)
    | step op a b reuse fresh =>
      obtain ⟨m,e,old,new⟩ := steps
      cases Nat.succ.inj e
      let bits (q : Test I) :=
        (decide (s.tie (atom q.t) (atom q.a) (atom q.b)),
         decide (s.tie (atom q.a) (atom q.t) (two q.a q.b)))
      have ok : Agrees s bits := by intro q; simp [bits]
      let xs := (Finset.univ : Finset I).toList
      have k := good s h bits ok xs (by simp [xs])
      cases result : (choose op a b xs).run bits <;> rw [result] at k
      · obtain ⟨⟨next,ext,rep,test⟩,rest⟩ := k
        obtain ⟨e,hist,hit⟩ := ih rest new rep
        refine ⟨e,Display.History.thenDo (.step .start ext rep a b ?_) hist,hit⟩
        cases op
        · exact Or.inl test
        exact Or.inr test
      exact ih k (old _) h

def Certified [Fintype I] [DecidableEq I] (p : I → V) (r : Recipe I) (x : V) :=
  Good x (program r) p ∧ Steps (program r) (size r) ∧
  Within (program r) (budget (Fintype.card I) (size r)) ∧
  ∀ s : Laws I, ∀ h : RepresentsAll p s,
    let start : Display.{u} V := ⟨I,inferInstance,s,p,h⟩
    ∃ e, start.History e ∧ e.Has x

theorem certify [Fintype I] [DecidableEq I] (p : I → V) (r : Recipe I) :
    Certified p r (value p r) :=
  ⟨recipe_correct r p,recipe_steps r,(recipe_steps r).within le_rfl,
    fun _ h => (recipe_correct r p).history (recipe_steps r) h⟩

end FiniteSearch

open Display FiniteSearch
variable {D : Type*} {v : D → V}

/-- A reachable point has a recipe from any labels for the origin and the unit points. -/
theorem Reach.recipe {I : Type u} {p : I → V} {x : V} (g : Reach v x) {o : I} (zero : p o = 0)
    (ends : ∀ i, ∃ j, p j = v i) : ∃ r : Recipe I, value p r = x := by
  induction g with
  | origin => exact ⟨.leaf o,zero⟩
  | unit i =>
    obtain ⟨j,e⟩ := ends i
    exact ⟨.leaf j,e⟩
  | mean _ _ l r =>
    obtain ⟨a,rfl⟩ := l
    obtain ⟨b,rfl⟩ := r
    exact ⟨.pair .bisect a b,rfl⟩
  | extend _ _ l r =>
    obtain ⟨a,rfl⟩ := l
    obtain ⟨b,rfl⟩ := r
    exact ⟨.pair .extend a b,rfl⟩

/-- Run the recipe's compiled plan in the given display. -/
theorem Display.realize (d : Display.{u} V) (r : Recipe d.labels) :
    ∃ f : Display.{u} V, History d f ∧ f.Has (value d.drawing r) := by
  classical
  exact (recipe_correct r d.drawing).history (recipe_steps r) d.verifies

theorem Reach.history {t : V} (h : Reach v t) (d : Display.{u} V)
    (o : d.Has 0) (ends : ∀ i, d.Has (v i)) :
    ∃ f : Display.{u} V, History d f ∧ f.Has t := by
  obtain ⟨b,zero⟩ := o
  obtain ⟨r,rfl⟩ := h.recipe zero ends
  exact d.realize r

theorem grid_history [Fintype D] (d : Display.{u} V) (o : d.Has 0) (ends : ∀ i, d.Has (v i))
    (h : Orthonormal ℝ v) (r : D → ℝ) {ε : ℝ} (pos : 0 < ε) :
    ∃ f : Display.{u} V, History d f ∧ ∃ i, dist (grid v r) (f.drawing i) < ε := by
  obtain ⟨t,g,k⟩ := precision h r pos
  obtain ⟨f,a,i,rfl⟩ := g.history d o ends
  exact ⟨f,a,i,k⟩

/-- A single bisection or extension is a recipe on two existing labels. -/
theorem Display.place {d : Display.{u} V} {x y t : V} (a : d.Has x) (b : d.Has y)
    (e : t = midpoint ℝ x y ∨ t = (2:ℝ) • y - x) :
    ∃ f : Display.{u} V, History d f ∧ f.Has t := by
  obtain ⟨i,rfl⟩ := a
  obtain ⟨j,rfl⟩ := b
  rcases e with rfl | rfl
  · exact d.realize (.pair .bisect (.leaf i) (.leaf j))
  · exact d.realize (.pair .extend (.leaf i) (.leaf j))

end ReasonSpace.Paper
