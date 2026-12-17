import ReasonProblem.Recognition.Arithmetic
import ReasonProblem.Recognition.Branches

/-! Both directions of the correspondence with finite descriptions.
Failed numerical candidates need no Similarity answer. -/
namespace ReasonProblem.Recognition.Description
open ReasonSpace ReasonSpace.Paper FiniteRecord Completions
noncomputable section
open Classical
variable {n : ℕ} {J X : Type} [Fintype J] [Primcodable X]
  {f g : X → W J} (e : J ≃ Fin n) (a : J)

theorem equal (l : Computed f) (r : Computed g) :
    ComputablePred (fun x => f x = g x) := by
  apply (all_in (f := fun x i => f x i = g x i) Finset.univ
    (fun i => (l i).eq (r i))).of_eq
  simp [funext_iff]

theorem evaluate {w : X → Steps n} (h : Computable w) :
    Computed fun x => weights (term e a (w x)) := by
  apply fields_equal (pull_fields (computed e) ((shares_ok (e a)).to_comp.comp h))
  exact fun x => represents e a (w x)

theorem can_compare : ComputablePred fun z : Steps n × Steps n =>
    weights (term e a z.1) = weights (term e a z.2) :=
  equal (evaluate e a Computable.fst) (evaluate e a Computable.snd)

def candidate (n k : ℕ) : Steps n := (Encodable.decode k).getD []

theorem numbers : Computable (candidate n) :=
  Computable.option_getD Computable.decode (Computable.const [])

theorem recover (h : Computed f) (v : ∀ x, Valid (f x)) :
    ∃ w : X → Steps n, Computable w ∧ ∀ x, Legal (term e a (w x)) ∧
      weights (term e a (w x)) = f x := by
  let P (x : X) (k : ℕ) := weights (term e a (candidate n k)) = f x
  have test : ComputablePred (fun z : X × ℕ => P z.1 z.2) :=
    equal (evaluate e a (numbers.comp Computable.snd)) (pull_fields h Computable.fst)
  have exists_word (x : X) : ∃ k, P x k := by
    obtain ⟨w,g⟩ := complete e a (v x)
    exact ⟨Encodable.encode w,by simpa [P,candidate] using g⟩
  have c := Computable.find (P := P) test exists_word
  exact ⟨_,numbers.comp c,fun x => ⟨written e a _,Nat.find_spec (exists_word x)⟩⟩

abbrev Triple (n : ℕ) := Steps n × Steps n × Steps n

def describes (z : Triple n) (q : Question J) :=
  weights (term e a z.1) = q.p ∧ weights (term e a z.2.1) = q.x ∧
    weights (term e a z.2.2) = q.y

theorem questions {u : X → Question J} : ListedQuestion u ↔
    ∃ w : X → Triple n, Computable w ∧ ∀ x, describes e a (w x) (u x) := by
  constructor
  · rintro ⟨l,r,t⟩
    obtain ⟨p,b,m⟩ := recover e a l (fun x => (u x).ok.subject)
    obtain ⟨i,c,k⟩ := recover e a r (fun x => (u x).ok.first)
    obtain ⟨j,d,g⟩ := recover e a t (fun x => (u x).ok.second)
    exact ⟨_,b.pair (c.pair d),fun x => ⟨(m x).2,(k x).2,(g x).2⟩⟩
  rintro ⟨w,h,g⟩
  exact ⟨fields_equal (evaluate e a (Computable.fst.comp h)) (fun x => (g x).1),
    fields_equal (evaluate e a (Computable.fst.comp (Computable.snd.comp h)))
      (fun x => (g x).2.1),
    fields_equal (evaluate e a (Computable.snd.comp (Computable.snd.comp h)))
      (fun x => (g x).2.2)⟩

theorem askable {z : Triple n} {q : Question J} (h : describes e a z q) :
    Ask (weights (term e a z.1)) (weights (term e a z.2.1)) (weights (term e a z.2.2)) := by
  rw [h.1,h.2.1,h.2.2]
  exact q.ok

end
end ReasonProblem.Recognition.Description
