import ReasonProblem.Continuum.Affine

/-! Connect the terminating reader and the obstruction to precisely
the same comparison strategy model. -/
namespace ReasonProblem.Continuum
open ReasonSpace Continuum.Order StabilitySearch Completions Possibility Possibility.Reader
noncomputable section
open Classical

inductive Tree where
  | done (b : Bool)
  | test (q : Question I) (k : Bool → Tree)

def bit (a : Prop × Prop) := if a.1 then false else true

def run : Rule I Tree
  | .done b => .inl b
  | .test q k => .inr (q,k ∘ bit)

def plan : Term I → {w : PairOf I} → {u : Band} → Describes w u → Tree
  | .point _, _, _, h => .test ⟨_,_,_,h.question⟩ .done
  | .joint _ n, _, _, h => .test ⟨_,_,_,h.question⟩ fun b =>
      .test ⟨_,_,_,(h.sub b).question⟩ fun c => plan n (h.block b c)

theorem carries_out (s : Line) (n : Term I) {w : PairOf I} {u : Band} (h : Describes w u) :
    Decision.Returns inspectAll run s (plan n h) (walk (turn s.val) n w).1 := by
  induction n generalizing w u with
  | point => exact .query rfl (.done rfl)
  | joint _ n _ ih =>
    let b := turn s.val (middle w)
    let c := turn s.val (middle (side w b))
    exact .query rfl (.query rfl (ih (h.block b c)))

theorem deterministic {S : Type} {f : Rule I S} {s : Line} {z : S} {a b : Bool}
    (h : Decision.Returns inspectAll f s z a) (k : Decision.Returns inspectAll f s z b) :
    a = b := by
  induction h with
  | done e =>
    cases k with
    | done t => exact Sum.inl.inj (e.symm.trans t)
    | query t _ => rw [e] at t; contradiction
  | query e _ ih =>
    cases k with
    | done t => rw [e] at t; contradiction
    | query t g =>
      rw [e] at t
      cases Sum.inr.inj t
      exact ih g

def Answers (a b : Number) :=
  ∃ (S : Type) (f : Rule I S) (start : Request → S),
    ∀ (q : Request) (s : Line),
      (∃ t, Decision.Returns inspectAll f s (start q) t) ∧
      ∀ t, Decision.Returns inspectAll f s (start q) t →
        (t = true ↔ Above a b (val q) (number s))

def program (r t : ℚ) (q : Request) : Tree :=
  plan (Current.useAt 0 1 (Request.transform (ask r⁻¹) (ask t) q).address) start_ok

theorem solves {r : ℚ} (p : 0 < r) (t : ℚ) : Answers r t := by
  refine ⟨Tree,run,program r t,fun q s => ?_⟩
  let n := (Request.transform (ask r⁻¹) (ask t) q).address
  have c : Decision.Returns inspectAll run s (program r t q) (look s.val n) :=
    carries_out s _ start_ok
  exact ⟨⟨_,c⟩,fun _ h => (deterministic h c) ▸ reply p t q s⟩

theorem possible_iff {a b : Number} (nz : a ≠ 0) :
    Answers a b ↔ ∃ r t : ℚ, 0 < r ∧ (r : Number) = a ∧ (t : Number) = b := by
  constructor
  · rintro ⟨S,f,z,h⟩
    apply (classification nz).mp
    intro q
    have e := necessary (P := Above a b (val (ask q))) (f := f) (z := z (ask q))
      (fun s => (h _ s).1) (fun s => (h _ s).2)
    rwa [read_back] at e
  rintro ⟨r,t,p,rfl,rfl⟩
  exact solves p t

end
end ReasonProblem.Continuum
