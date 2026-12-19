import ReasonProblem.Recognition.Branches

/-! A finite list of questions with fixed replies gives one row.
The replies are finite constants, even for a noncomputable system. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord Evidence
noncomputable section
open Classical

theorem finite_table {Y : Type} {P : (ℕ → Y) → Prop}
    (fixed : ∀ y, P fun _ => y)
    (update : ∀ i y f, P f → P (fun n => if n = i then y else f n))
    (f : ℕ → Y) (d : Y) (m : ℕ) (tail : ∀ n ≥ m, f n = d) : P f := by
  induction m generalizing f with
  | zero =>
    have e : f = fun _ => d := funext fun n => tail n (Nat.zero_le n)
    rw [e]
    exact fixed _
  | succ m ih =>
    let g n := if n = m then d else f n
    have a : P g := by
      apply ih
      intro n h
      by_cases e : n = m
      · simp [g,e]
      simp [g,e,tail n (by omega)]
    have eq : (fun n => if n = m then f m else g n) = f := by
      funext n
      by_cases e : n = m <;> simp [g,e]
    exact eq ▸ update m (f m) g a

variable {J : Type} [Fintype J] (q : Question J) (l : List (Question J)) (s : Laws J)
def atIndex (j : ℕ) := l[j]?.getD q
def test : Book J where
  enabled _ := True
  width _ := l.length
  query c := atIndex q l c.2
  keep c b := reply (answer s (atIndex q l c.2)) = b

theorem fixed_question {X : Type} [Primcodable X] :
    ListedQuestion fun _ : X => q :=
  ⟨Computed.fixed q.ok.subject,Computed.fixed q.ok.first,Computed.fixed q.ok.second⟩

theorem test_ok : Written (test q l s) := by
  have tail (n : ℕ) (h : n ≥ l.length) : atIndex q l n = q := by
    simp [atIndex,List.getElem?_eq_none h]
  have queries : ListedQuestion (atIndex q l) := by
    apply finite_table (P := ListedQuestion) (fun y => fixed_question y) _ _ q l.length tail
    intro i y f u
    have h := select (relation Primrec.eq Computable.id (Computable.const i)) (fixed_question y) u
    have e : (fun n : ℕ => @ite _ (id n = i) (propDecidable _) y (f n)) =
        fun n => if n = i then y else f n := by
      funext n
      by_cases a : n = i <;> simp [a]
    exact e ▸ h
  have values : Computable (fun n => reply (answer s (atIndex q l n))) := by
    refine finite_table (P := Computable) Computable.const ?_ _ (reply (answer s q)) l.length ?_
    · intro i y f u
      apply (choose (relation Primrec.eq Computable.id (Computable.const i))
        (Computable.const y) u).of_eq
      intro n
      by_cases h : n = i <;> simp [h]
    intro n h
    rw [tail n h]
  have t : Computable (fun c : Cell × Pair => c.1.2) := Computable.snd.comp Computable.fst
  have k := relation Primrec.eq (values.comp t) (Computable.snd (α := Cell))
  exact ⟨decide_via (Computable.const true) (by simp [test]),Computable.const l.length,
    queries.pullback Computable.snd,k⟩

theorem reply_injective : Function.Injective reply := by
  rintro ⟨a,b⟩ ⟨c,d⟩ h
  have x := Bool.eq_iff_iff.mp (congrArg Prod.fst h)
  have y := Bool.eq_iff_iff.mp (congrArg Prod.snd h)
  simp only [reply,decide_eq_true_eq] at x y
  exact Prod.ext (propext x) (propext y)

theorem test_correct (t : Laws J) (u : Row) :
    Pass (test q l s) t u ↔ Agree answer l s t := by
  simp only [Pass,Accept,test,true_and,reply_injective.eq_iff]
  constructor
  · intro h p m
    obtain ⟨i,lt,rfl⟩ := List.mem_iff_getElem.mp m
    simpa [atIndex,List.getElem?_eq_getElem lt] using h i lt
  intro h i lt
  simpa [atIndex,List.getElem?_eq_getElem lt] using h l[i] (List.getElem_mem lt)

end
end ReasonProblem.Recognition
