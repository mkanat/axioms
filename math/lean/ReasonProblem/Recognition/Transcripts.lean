import ReasonProblem.Recognition.Play

/-! One candidate per length and predicted answer string.
Every position tests the exact pair of weak directions. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord
noncomputable section
variable {J S : Type} [Fintype J] (q : Question J) (r : Rule J S)
  (start : ℕ → S) (b : Bool)

def depth (u : Row) := u.2.unpair.1
def word (u : Row) := u.2.unpair.2

def proposed (q : Question J) (r : Rule J S) (start : ℕ → S) (b : Bool) : Book J where
  enabled u := r (play r (start u.1) (word u) (depth u)) = .inl b
  width := depth
  query c := question r q (play r (start c.1.1) (word c.1) c.2)
  keep c a := guess (word c.1) c.2 = a

theorem depth_ok : Computable depth := Computable.fst.comp (Computable.unpair.comp Computable.snd)
theorem word_ok : Computable word := Computable.snd.comp (Computable.unpair.comp Computable.snd)

theorem specified [Primcodable S] (p : Program r) (k : Computable start) :
    Written (proposed q r start b) := by
  have a := pull (p.stops b) (play_ok p (k.comp Computable.fst) word_ok depth_ok)
  have z : Computable (fun c : Cell => play r (start c.1.1) (word c.1) c.2) :=
    play_ok p (k.comp (Computable.fst.comp Computable.fst)) (word_ok.comp Computable.fst)
      Computable.snd
  have g : Computable (fun y : Cell × Pair => guess (word y.1.1) y.1.2) :=
    guess_ok.comp (word_ok.comp (Computable.fst.comp Computable.fst))
      (Computable.snd.comp Computable.fst)
  have t := relation Primrec.eq g Computable.snd
  have v := (question_ok p q).pullback z
  exact ⟨a,depth_ok,v,t⟩

theorem transcript (s : Laws J) (n : ℕ) :
    Returns answer r s (start n) b ↔ ∃ k, Pass (proposed q r start b) s (n,k) := by
  rw [execution]
  let state (i : ℕ) := (move r s)^[i] (start n)
  let actual (i : ℕ) := reply (answer s (question r q (state i)))
  have step (i : ℕ) : usingReply r (state i) (actual i) = state (i+1) := by
    unfold actual
    rw [real_step r q s]
    exact (Function.iterate_succ_apply' (move r s) i (start n)).symm
  constructor
  · rintro ⟨j,e⟩
    obtain ⟨k,w,h⟩ := proposals j actual
    have same (i : ℕ) (l : i ≤ j) : play r (start n) k.unpair.2 i = state i := by
      induction i with
      | zero => rfl
      | succ i ih =>
        rw [play,ih (by omega),h i l,step]
    refine ⟨k,?_,?_⟩
    · change r (play r (start n) k.unpair.2 k.unpair.1) = .inl b
      rw [w,same j le_rfl]
      exact e
    intro i t
    change i < k.unpair.1 at t
    rw [w] at t
    change guess k.unpair.2 i =
      reply (answer s (question r q (play r (start n) k.unpair.2 i)))
    rw [same i t.le]
    exact h i t
  rintro ⟨k,e,h⟩
  have same (i : ℕ) (l : i ≤ k.unpair.1) : play r (start n) k.unpair.2 i = state i := by
    induction i with
    | zero => rfl
    | succ i ih =>
      have y : guess k.unpair.2 i =
          reply (answer s (question r q (play r (start n) k.unpair.2 i))) := h i l
      rw [play,y,ih (by omega)]
      exact step i
  change r (play r (start n) k.unpair.2 k.unpair.1) = .inl b at e
  rw [same _ le_rfl] at e
  exact ⟨_,e⟩

end
end ReasonProblem.Recognition
