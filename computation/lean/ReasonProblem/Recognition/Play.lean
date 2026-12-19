import ReasonProblem.Recognition.Guess

/-! Predict the next question by running with a proposed sequence
of answers. Pad after stopping with an ignored legal question. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
open Classical
variable {J S : Type} [Fintype J] (r : Rule J S)

def question (q : Question J) (x : S) : Question J :=
  match r x with
  | .inl _ => q
  | .inr (t,_) => t

def usingReply (x : S) (a : Pair) : S :=
  if a.1 then
    if a.2 then follow r True True x else follow r True False x
  else follow r False True x

def play (x : S) (w : ℕ) : ℕ → S
  | 0 => x
  | n+1 => usingReply r (play x w n) (guess w n)

theorem real_step (q : Question J) (s : Laws J) (x : S) :
    usingReply r x (reply (answer s (question r q x))) = move r s x := by
  cases e : r x with
  | inl b => simp [question,move,usingReply,follow,e]
  | inr z =>
    obtain ⟨t,k⟩ := z
    have h := s.total t.ok
    simp only [question,move,usingReply,reply,answer,follow,e,decide_eq_true_eq]
    rcases h with a|a
    · by_cases b : s.r t.p t.y t.x <;> simp [a,b]
    by_cases b : s.r t.p t.x t.y <;> simp [a,b]

variable {r} [Primcodable S]
theorem question_ok (p : Program r) (q : Question J) : ListedQuestion (question r q) := by
  have c := either (p.stops true) (p.stops false)
  have k (v : Question J → W J) (g : Computed (fieldOf r v)) (h : Valid (v q)) :
      Computed (fun x => v (question r q x)) := by
    apply fields_equal (on_fields c (Computed.fixed h) g)
    intro x
    cases e : r x with
    | inl b => cases b <;> simp [e,question]
    | inr z => simp [e,question,fieldOf]
  exact ⟨k _ p.subject q.ok.subject,k _ p.first q.ok.first,k _ p.second q.ok.second⟩

theorem usingReply_ok (p : Program r) : Computable₂ (usingReply r) := by
  have a : ComputablePred (fun x : S × Pair => x.2.1 = true) :=
    relation Primrec.eq (Computable.fst.comp Computable.snd) (Computable.const _)
  have b : ComputablePred (fun x : S × Pair => x.2.2 = true) :=
    relation Primrec.eq (Computable.snd.comp Computable.snd) (Computable.const _)
  apply Computable₂.mk
  apply (choose a (choose b (p.tie.comp Computable.fst) (p.left.comp Computable.fst))
    (p.right.comp Computable.fst)).of_eq
  rintro ⟨x,u,v⟩
  cases u <;> cases v <;> simp [usingReply]

theorem play_ok {X : Type} [Primcodable X] {a : X → S} {w n : X → ℕ}
    (p : Program r) (ha : Computable a) (hw : Computable w) (hn : Computable n) :
    Computable (fun x => play r (a x) (w x) (n x)) := by
  let f (x : X) (z : ℕ × S) := usingReply r z.2 (guess (w x) z.1)
  have cf : Computable₂ f := Computable₂.mk
    ((usingReply_ok p).comp (Computable.snd.comp Computable.snd)
      (guess_ok.comp (hw.comp Computable.fst) (Computable.fst.comp Computable.snd)))
  apply (Computable.nat_rec hn ha cf).of_eq
  intro x
  generalize n x = j
  induction j with
  | zero => rfl
  | succ j ih =>
    simp only [play, f, ih]

end
end ReasonProblem.Recognition
