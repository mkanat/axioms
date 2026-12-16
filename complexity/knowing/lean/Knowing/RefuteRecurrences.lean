import Knowing.RefutePattern
import Knowing.AllPatterns

/-!
# Even a batch consisting entirely of no instances

An objection to a proposed answer sheet is a word. True sheets must
survive every objection. If the word can always be empty we get a
statement about P. Allowing polynomial length gives one about coNP.
-/

noncomputable section
namespace Knowing
open Fast Blocks Batch Feedback Finset
open scoped Classical

abbrev Objections (m : ℕ → ℕ) :=
  ∀ n, Word → Requests (m n) × Masks (m n) → Bool

def Quick {m : ℕ → ℕ} (A : Objections m) :=
  Point (extra unary (Proofs ℕ)) (fun x => A x.1 x.2)

def SoundSheets (D : Word → Bool) {m : ℕ → ℕ} (A : Objections m) :=
  ∀ n w q, (∀ i, (q i).length ≤ n) → A n w (q,D ∘ q) = true

namespace Feedback

theorem false_min {m k : ℕ} (test : Requests m × Masks m → Bool)
    (q : WalshBatch (2*k)) (size : m ≤ 2^(2*k))
    {p y : Masks k} (no : test (sample m q,sequence p y) = false) :
    test (sample m q,output m (chooseLabel test q)) = false := by
  obtain ⟨a,shape⟩ := allPairs (show 2*k/2 = k by omega) p y
  have eq : output m a = sequence p y := funext fun i => by
    rw [output,shape,index_addr (i.isLt.trans_le size)]
    rfl
  have min : loss test q (chooseLabel test q) ≤ loss test q a :=
    least _ univ_nonempty (loss test q) _ (mem_univ a)
  simpa [loss,eq,no] using min

variable {D : Word → Bool} {m k budget : ℕ → ℕ} {A : Objections m} {cert : Bool}

theorem refute (u : E unary m) (clk : E unary k)
    (few : Sized unary (fun n => 2^k n)) (room : ∀ n, m n ≤ 2^(2*k n))
    (cost : Quick A) (pass : SoundSheets D A)
    (length : E unary budget)
    (no : ∀ n q, (∀ j, (q j).length ≤ n) → (∀ j, D (q j) = false) →
      ∃ (p y : Masks (k n)) (w : Word), Budget cert (budget n) w ∧ A n w (q,sequence p y) = false) :
    RefutePattern cert D Feedback.bit := by
  let r := fun n => 2*k n
  have width : E unary r := (fixed 2).mul clk
  have count : Sized unary (fun n => 2^r n) :=
    (few.pow 2).le fun n => by unfold r; rw [mul_comm 2,pow_mul]
  let B := fun n => WalshBatch (r n)
  let W := Proofs (Sigma B)
  let a := extra unary B
  let tape := extra a W
  let tag := fun x : Sigma W => (⟨x.1.1,x.2⟩ : Sigma (Proofs ℕ))
  have test := Point.pull cost tag ((((outer unary B).up W).pair (inner a W)).write)
  have batches := (inner unary B).up W
  have sizes := (u.up B).up W
  have bits := (width.up B).up W
  have dom : Small tape (fun x => Masks (r x.1.1)) := ((width.masks count).sets.up B).up W
  have out := price sizes bits batches test dom
  have check := test.eval ((sample_time sizes bits batches).pair (output_time sizes bits out))
  let response := fun (x : Sigma B) w => chooseLabel (A x.1 w) x.2
  let ok := fun (x : Sigma B) w =>
    !A x.1 w (sample (m x.1) x.2,output (m x.1) (response x w))
  refine ⟨r,width,count,response,ok,_,out,check.neg,(length.up B).bound,?_,?_⟩
  · rintro ⟨n,q⟩ w reject le
    have truth := pass n w (sample (m n) q) (fun i => le _)
    by_contra! all
    have eq : output (m n) (response ⟨n,q⟩ w) = D ∘ sample (m n) q :=
      funext fun i => (all _).symm
    unfold ok at reject
    simp only [eq,truth,Bool.not_true] at reject
    contradiction
  rintro ⟨n,q⟩ ⟨le,dead⟩
  obtain ⟨p,y,w,short,bad⟩ := no n (sample (m n) q) (fun i => le _) (fun i => dead _)
  refine ⟨w,short,?_⟩
  change (!A n w (sample (m n) q,output (m n) (chooseLabel (A n w) q))) = true
  rw [false_min _ _ (room n) bad]
  rfl

end Feedback

theorem hard_recurrences {m k budget : ℕ → ℕ} {A : Objections m} {cert : Bool}
    (different : ¬Target cert) (u : E unary m) (clk : E unary k)
    (few : Sized unary (fun n => 2^k n)) (room : ∀ n, m n ≤ 2^(2*k n))
    (cost : Quick A) (pass : SoundSheets Book.counter A) (length : E unary budget) (N : ℕ) :
    ∃ n ≥ N, ∃ q, (∀ j, (q j).length ≤ n) ∧ (∀ j, Book.counter (q j) = false) ∧
      ∀ (p y : Masks (k n)) w, Budget cert (budget n) w → A n w (q,sequence p y) = true := by
  by_contra! no
  let f := fun n => n+N
  have id : E unary (fun n => n) := input unary
  have t : E unary f := id.add (fixed N)
  let next := fun n => A (f n)
  have quick : Quick next :=
    Point.pull cost (fun x : Sigma (Proofs ℕ) => ⟨f x.1,x.2⟩)
      (((t.write.up (Proofs ℕ)).pair (inner unary _)).write)
  have valid (n) (q : Requests (m (f n))) (le : ∀ i, (q i).length ≤ n) :
      ∀ i, (q i).length ≤ f n := fun i => (le i).trans (Nat.le_add_right _ _)
  apply different
  refine RefutePattern.target (refute (u.pull f t.write) (clk.pull f t.write)
    (((clk.pow_two few).pull f t.write).bound) (fun n => room (f n)) quick
    (fun n w q le => pass _ _ _ (valid n q le)) (length.pull f t.write) ?_) bit_cost
  intro n q le dead
  obtain ⟨p,y,w,short,bad⟩ := no (f n) (Nat.le_add_left ..) q (valid _ _ le) dead
  exact ⟨p,y,w,short,by simpa [next] using bad⟩

end Knowing
