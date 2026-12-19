import ReasonProblem.Recognition.Visits
import ReasonProblem.Recognition.Transcripts

/-! Mix two independent lists fairly by enumerating all pairs.
An accepted row carries its source's answer. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
open Classical
variable {J : Type} [Fintype J]

def side (u : Row) : Bool := decide (u.2.unpair.2 = 0)
def original (u : Row) : Row := (u.1,u.2.unpair.1)
def place (c : Cell) : Cell := (original c.1,c.2)

theorem side_ok : Computable side := by
  have g := (relation Primrec.eq word_ok (Computable.const 0)).decide
  apply g.of_eq
  intro x
  apply Bool.eq_iff_iff.mpr
  exact decide_eq_true_iff.trans (decide_eq_true_iff.symm)

theorem original_ok : Computable original := Computable.fst.pair depth_ok
theorem place_ok : Computable place := (original_ok.comp Computable.fst).pair Computable.snd

def merge (a b : Book J) : Book J where
  enabled u := if side u then a.enabled (original u) else b.enabled (original u)
  width u := if side u then a.width (original u) else b.width (original u)
  query c := if side c.1 then a.query (place c) else b.query (place c)
  keep c y := if side c.1 then a.keep (place c) y else b.keep (place c) y

variable {a b : Book J}

theorem Written.merge_ok (h : Written a) (k : Written b) : Written (merge a b) := by
  have row := relation Primrec.eq side_ok (Computable.const true)
  have cell : ComputablePred (fun c : Cell => side c.1 = true) := pull row Computable.fst
  have fp : Computable (fun z : Cell × Pair => (place z.1,z.2)) :=
    (place_ok.comp Computable.fst).pair Computable.snd
  have cond := conditional row (pull h.enabled original_ok) (pull k.enabled original_ok)
  have len := Computable.cond side_ok (h.width.comp original_ok) (k.width.comp original_ok)
  have q := select cell (h.query.pullback place_ok) (k.query.pullback place_ok)
  have t := conditional (pull cell Computable.fst) (pull h.keep fp) (pull k.keep fp)
  refine ⟨cond.of_eq ?_,len.of_eq ?_,?_,t.of_eq ?_⟩
  · intro x
    cases e : side x <;> simp [merge,e]
  · intro x
    cases e : side x <;> simp [merge,e]
  · have eq : (fun c : Cell => @ite _ (side c.1 = true) (propDecidable _)
          (a.query (place c)) (b.query (place c))) = (merge a b).query := by
      funext c
      cases e : side c.1 <;> simp [merge,e]
    exact eq ▸ q
  intro z
  cases e : side z.1.1 <;> simp [merge,e]

theorem merged (u : Row) (s : Laws J) : Pass (merge a b) s u ↔
    if side u then Pass a s (original u) else Pass b s (original u) := by
  cases h : side u <;> simp [Pass,Accept,merge,place,h]

theorem one_row {s : Laws J} {n j : ℕ} (a b : Book J) (v : Bool)
    (k : if v then Pass a s (n,j) else Pass b s (n,j)) :
    ∃ i, Pass (merge a b) s (n,i) := by
  refine ⟨Nat.pair j (tag v),?_⟩
  rw [merged]
  cases v <;> simpa [original,side,tag] using k

end
end ReasonProblem.Recognition
