import ReasonProblem.Freedom.Together
import ReasonProblem.FiniteRecord.Observation

/-! Apply the effective completion theorem to this reader on an
arbitrary finite stock. Simulate an endpoint by its vector of shares. -/
namespace ReasonProblem.Freedom.Simulation
open ReasonSpace ReasonSpace.Paper Possibility Reader FiniteRecord Classical
noncomputable section
variable {J : Type} [Fintype J] {m : ℕ} {s : Laws J} {d : Triple J}
    {w : PairOf J} {u : Span}

abbrev State (m : ℕ) := Shares m × Shares m
def mid (z : State m) := FiniteRecord.join z.1 z.2
def sub (z : State m) (b : Bool) : State m := if b then (mid z,z.2) else (z.1,mid z)
def trim (z : State m) : State m := (FiniteRecord.join z.1 (mid z),FiniteRecord.join (mid z) z.2)
def advance (test : Shares m → Bool) (z : State m) := trim (sub z (test (mid z)))

theorem mid_ok : Computable (mid (m := m)) :=
  join_computable.to_comp.comp Computable.fst Computable.snd

theorem advance_ok {test : Shares m → Bool} (c : Computable test) :
    Computable (advance test) := by
  have t : Computable (trim (m := m)) :=
    (join_computable.to_comp.comp Computable.fst mid_ok).pair
      (join_computable.to_comp.comp mid_ok Computable.snd)
  apply t.comp
  apply (Computable.cond (c.comp mid_ok) (mid_ok.pair Computable.snd)
    (Computable.fst.pair mid_ok)).of_eq
  intro z
  by_cases e : test (mid z) = true
  · simp [sub,e]
  simp [sub,Bool.eq_false_iff.mpr e]

variable (e : J ≃ Fin m)

def convert (t : Term J) : Shares m :=
  t.eval FiniteRecord.join fun i j => if e i = j then (1,0) else (0,0)

omit [Fintype J] in
theorem recover (t : Term J) : unpack e (convert e t) = weights t := by
  induction t with
  | point i =>
    change _ = atom i
    funext j
    by_cases h : i = j <;> simp [unpack,convert,Term.eval,weight,h]
  | joint u v l r =>
    change unpack e (FiniteRecord.join (convert e u) (convert e v)) = pair (weights u) (weights v)
    rw [← l,← r]
    funext i
    rw [pair_apply]
    exact average_ok _ _

def encode (w : PairOf J) : State m := (convert e w.left,convert e w.right)

theorem run {test : Shares m → Bool}
    (ok : ∀ a, permitted d a → test (convert e a) = ask d s a)
    (h : Represents d w u) (n : ℕ) :
    test (mid ((advance test)^[n] (encode e w))) = digits d w s n := by
  have good {w : PairOf J} {u : Span} (a : Represents d w u) :
      test (mid (encode e w)) = ask d s (middle w) := ok _ a.legal
  induction n generalizing u w with
  | zero => exact good h
  | succ n ih =>
    have keep (b : Bool) : trim (sub (encode e w) b) = encode e (Read.keep w b) := by
      cases b <;> rfl
    have z : advance test (encode e w) = encode e (Read.keep w (ask d s (middle w))) := by
      rw [advance,good h,keep]
    rw [Function.iterate_succ_apply,z,after]
    exact ih (h.keep _)

theorem computed_digits (h : Represents d w u) (a : Answerable s) :
    Computable (digits d w s) := by
  let e := Fintype.equivFin J
  obtain ⟨yes,c,k⟩ := a.uniform e
  let l := convert e (.point d.a)
  let x := convert e (.point d.x)
  let test (v) := !(yes (l,x,v))
  have ct : Computable test := Primrec.not.to_comp.comp
    (c.comp ((Computable.const _).pair ((Computable.const _).pair Computable.id)))
  have ok (t) (p : permitted d t) : test (convert e t) = ask d s t := by
    have i : yes (l,x,convert e t) = true ↔ s.r (atom d.a) (atom d.x) (weights t) := by
      have a : unpack e l = atom d.a := recover _ _
      have b : unpack e x = atom d.x := recover _ _
      rw [← a,← b,← recover e t]
      exact k _ _ _ (by rw [a,b,recover]; exact p.2.2)
    rw [ask,← i]
    simp only [test]
    cases yes (l,x,convert e t) <;> simp
  have z := repeated (advance_ok ct) (Computable.const (encode e w)) (Computable.id (α := ℕ))
  exact ((ct.comp mid_ok).comp z).of_eq (run e ok h)

end
end ReasonProblem.Freedom.Simulation

namespace ReasonProblem.Freedom
open ReasonSpace.Paper Possibility Reader FiniteRecord
variable {J : Type} [Fintype J]

theorem cannot_force {d : Triple J} {w : PairOf J} {u : Span}
    (h : Represents d w u) (l : List (Entry J)) (a : ∃ s, Matches l s) :
    ∃ s, Matches l s ∧ Computable (digits d w s) := by
  obtain ⟨s,g,c⟩ := completion l a
  exact ⟨s,g,Simulation.computed_digits h c⟩

/-- Every pattern is possible via one reader. For this same reader
every consistent finite extension still permits a computable pattern. -/
theorem possible (l : List (Entry J)) (v : Multiple (Matches l)) :
    ∃ d w, Universal (Matches l) d w ∧
      ∀ more : List (Entry J), (∃ s, Matches (l ++ more) s) →
        ∃ s, Matches (l ++ more) s ∧ Computable (digits d w s) := by
  obtain ⟨p⟩ := path (record l) v
  obtain ⟨w,u,g,m⟩ := Freedom.beginAt p
  refine ⟨p.d,w,⟨ready g,fun z => ?_⟩,fun _ => cannot_force g _⟩
  obtain ⟨r,k,e⟩ := all_digits g m z
  exact ⟨p.f r,p.valid _ (m.contains k),e⟩

end ReasonProblem.Freedom
