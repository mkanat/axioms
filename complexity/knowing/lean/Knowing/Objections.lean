import Knowing.RefuteRecurrences

/-!
# When we can object to every unsound yes

The negative instances have short certificates if NP = coNP. We may
even take these certificates to be empty when P = NP. Check the
certificate length inside the verifier to obtain unconditional soundness.
-/

noncomputable section
open Computability ComplexityTheory PaperLib.Computability.Complexity
namespace Knowing.Fast
open Blocks Batch
open scoped Classical

def NoProofs (cert : Bool) (D : Word → Bool) :=
  ∃ (V : Word → Word → Bool) (b : ℕ → ℕ), Point raw V ∧ E unary b ∧
    (∀ x w, V x w = true → D x = false) ∧
    ∀ n x, x.length ≤ n → D x = false → ∃ w, Budget cert (b n) w ∧ V x w = true

theorem Target.noProofs {cert : Bool} (h : Target cert) :
    NoProofs cert Book.counter := by
  cases cert with
  | false =>
    have time := (input raw).runBool (Book.search_iff.mp h)
    exact ⟨fun x _ => !Book.counter x,_,time.neg.up _,fixed 0,
      fun _ _ a => by simpa using a,fun _ _ _ a => ⟨[],⟨le_rfl,fun _ => rfl⟩,by simp [a]⟩⟩
  | true =>
    have eq : NP = coNP := h
    have neg : Book.counter ∈ coNP := eq ▸ Book.verifier
    obtain ⟨p,V,time,ok⟩ := inNP_iff.mp ((np_iff Book.counterᶜ).mp neg)
    have spec (x) : Book.counter x = false ↔
        ∃ w : Word, w.length ≤ p.eval x.length ∧ V (x,w) = true := by
      apply Iff.trans _ (ok x)
      change Book.counter x = false ↔ (Book.counter x)ᶜ = true
      cases Book.counter x <;> decide
    let test := fun x w => decide ((w : Word).length ≤ p.eval (x : Word).length ∧ V (x,w) = true)
    let W := Proofs Word
    have z := outer raw W
    have a := inner raw W
    have run := (z.raw.binary a.raw time).test
    have size := (z.raw.map (computableInPolyTime_evalPoly_unary raw p)).number
    have limit : E unary (fun n => p.eval n) := by
      have u := ((input unary).raw.map (computableInPolyTime_evalPoly_unary raw p)).number
      exact u.congr fun _ => by simp
    refine ⟨test,_,((a.length.le size).and run).decide,limit,
      fun x w yes => (spec x).mpr ⟨w,of_decide_eq_true yes⟩,?_⟩
    intro n x le no
    obtain ⟨w,len,good⟩ := (spec x).mp no
    exact ⟨w,⟨len.trans (p.monotone_eval_nat le),by simp⟩,decide_eq_true ⟨len,good⟩⟩

/-- A single yes on a negative instance is already refutable. -/
def noTest (V : Word → Word → Bool) : Objections (fun _ => 1) :=
  fun _ w a => !(a.2 0 && V (a.1 0) w)

theorem noQuick {V : Word → Word → Bool} (time : Point raw V) : Quick (noTest V) := by
  let B := fun _ : Sigma (Proofs ℕ) => Requests 1 × Masks 1
  let e := extra unary (Proofs ℕ)
  have data := inner e B
  have key := data.fst.apply (fixed 0)
  have yes := data.snd.apply (fixed 0)
  have got := (time.pull _ key).eval ((inner unary _).up B)
  exact (yes.test.and got.test).not.decide.congr (fun _ => by simp [noTest])

end Knowing.Fast
