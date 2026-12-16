import ReasonProblem.Ground.Language
import ReasonProblem.Foundations.Choice
import ReasonProblem.Rewriting.Induction

/-! Connect the two grammatical domains to numeral descriptions and
one-place arithmetic writings. Each connection works in both directions.
All existence claims involving free roles are on finite lists of roles. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {x y : Term I} {n k : Count} {w v : Writing}

def Gives (a b : I) (x : Term I) (n : Count) := Legal x ∧ Regroup x (useAt a b n)
def Contains (a b : I) (x : Term I) (w : Writing) := Legal x ∧ Regroup x (spell a b w.val)

theorem literal (ab : a ≠ b) (n : Count) : Gives a b (useAt a b n) n :=
  ⟨Formation.usable ab _,.refl _⟩

theorem written (ab : a ≠ b) (w : Writing) : Contains a b (spell a b w.val) w :=
  ⟨Formation.written ab _,.refl _⟩

theorem Gives.unique (ab : a ≠ b) (h : Gives a b x n) (g : Gives a b x k) : n = k :=
  (Formation.exact ab _ _).mp (h.2.symm.trans g.2)

theorem Contains.unique (ab : a ≠ b) (h : Contains a b x w) (g : Contains a b x v) : w = v :=
  Subtype.ext ((Formation.same_writing ab _ _).mp (h.2.symm.trans g.2))

theorem same_number (ab : a ≠ b) (h : Gives a b x n) (g : Gives a b y k) :
    Regroup x y ↔ n = k :=
  (Rewriting.sides h.2 g.2).trans (Formation.exact ab _ _)

theorem same_writing (ab : a ≠ b) (h : Contains a b x w) (g : Contains a b y v) :
    Regroup x y ↔ w = v :=
  (Rewriting.sides h.2 g.2).trans ((Formation.same_writing ab _ _).trans
    ⟨Subtype.ext,fun e => congrArg Subtype.val e⟩)

theorem Gives.number (h : Gives a b x n) : Number a b x :=
  ⟨h.1,_,Spelling.names _ _ _,h.2⟩

theorem Contains.question (h : Contains a b x w) : Question a b x := by
  obtain ⟨q,e⟩ := w.property
  exact ⟨q,h.1,(congrArg (spell a b) e) ▸ h.2⟩

theorem Number.read (h : Number a b x) : ∃ n, Gives a b x n := by
  obtain ⟨l,t,u,e⟩ := h
  exact ⟨Spelling.erase t,l,by rw [Spelling.recover u]; exact e⟩

theorem Question.read (h : Question a b x) : ∃ w, Contains a b x w := by
  obtain ⟨q,e⟩ := h
  exact ⟨Questions.write q,e⟩

theorem counts (ab : a ≠ b) (x : Term I) : Number a b x ↔ ∃! n, Gives a b x n := by
  refine ⟨fun h => ?_,fun h => h.exists.elim fun _ e => e.number⟩
  obtain ⟨n,e⟩ := h.read
  exact ⟨n,e,fun k t => t.unique ab e⟩

theorem texts (ab : a ≠ b) (x : Term I) : Question a b x ↔ ∃! w, Contains a b x w := by
  refine ⟨fun h => ?_,fun h => h.exists.elim fun _ e => e.question⟩
  obtain ⟨w,e⟩ := h.read
  exact ⟨w,e,fun v t => t.unique ab e⟩

theorem local_laws (ab : a ≠ b) {D : Term I → Prop} (p : Rewriting.Laws a b D) (x : Term I) :
    D x ↔ Number a b x := by
  apply (Rewriting.exact_range ab p x).trans
  constructor
  · rintro ⟨l,n,e⟩
    exact Gives.number (n := n) ⟨l,e⟩
  intro h
  obtain ⟨n,e⟩ := h.read
  exact ⟨e.1,_,e.2⟩

def Inputs (a b : I) (r : V → Term I) (d : W → Term I) :=
  (∀ i, Number a b (r i)) ∧ ∀ i, Question a b (d i)

theorem assign (s : Answers.Roles V) (t : Answers.Roles W) {r : V → Term I} {d : W → Term I}
    (h : Inputs a b r d) :
    ∃ (u : V → Count) (v : W → Writing), (∀ i, Gives a b (r i) (u i)) ∧
      ∀ i, Contains a b (d i) (v i) := by
  obtain ⟨u,f⟩ := Answers.finite s (fun i => Gives a b (r i)) fun i => (h.1 i).read
  obtain ⟨v,g⟩ := Answers.finite t (fun i => Contains a b (d i)) fun i => (h.2 i).read
  exact ⟨_,_,f,g⟩

end ReasonProblem.Ground
