import ReasonProblem.FiniteRecord.Programs

/-! A list of finite tests specified independently of the supplied
answers. At each position allow any selection of the three outcomes. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
open Classical
variable {J X : Type} [Fintype J]

abbrev Row := ℕ × ℕ
abbrev Cell := Row × ℕ
abbrev Pair := Bool × Bool

def reply (a : Prop × Prop) : Pair := (decide a.1,decide a.2)

structure Book (J : Type) [Fintype J] where
  enabled : Row → Prop
  width : Row → ℕ
  query : Cell → Question J
  keep : Cell → Pair → Prop

def ListedQuestion [Primcodable X] (f : X → Question J) :=
  Computed (fun x => (f x).p) ∧ Computed (fun x => (f x).x) ∧ Computed (fun x => (f x).y)

structure Written (p : Book J) : Prop where
  enabled : ComputablePred p.enabled
  width : Computable p.width
  query : ListedQuestion p.query
  keep : ComputablePred fun z : Cell × Pair => p.keep z.1 z.2

def Accept (p : Book J) (s : Laws J) (c : Cell) :=
  p.keep c (reply (answer s (p.query c)))

def Pass (p : Book J) (s : Laws J) (u : Row) :=
  p.enabled u ∧ ∀ i < p.width u, Accept p s (u,i)

def Lists (C : Laws J → Prop) (P : ℕ → Laws J → Prop) (p : Book J) :=
  ∀ n s, C s → (P n s ↔ ∃ k, Pass p s (n,k))

def Listed (C : Laws J → Prop) (P : ℕ → Laws J → Prop) :=
  ∃ p, Written p ∧ Lists C P p

def Recognized (C : Laws J → Prop) (P : ℕ → Laws J → Prop) :=
  ∃ (S : Type) (_ : Primcodable S) (r : Rule J S) (start : ℕ → S),
    Program r ∧ Computable start ∧ ∀ n s, C s →
      (P n s ↔ Returns answer r s (start n) true)

def Decided (C : Laws J → Prop) (P : ℕ → Laws J → Prop) :=
  ∃ (S : Type) (_ : Primcodable S) (r : Rule J S) (start : ℕ → S),
    Program r ∧ Computable start ∧ ∀ n s, C s →
      (∃ b, Returns answer r s (start n) b) ∧
        ∀ b, Returns answer r s (start n) b → (b = true ↔ P n s)

end
end ReasonProblem.Recognition
