import ReasonCost.Costs

/-! Count visits on the stream reader's path, including unsuccessful pages.
Lengths and sums are in the analysis of the run, never instructions. -/
namespace ReasonCost
open ReasonComputation

def letters (w : Row) := ∑ k, (w k).length

def bill (p : Page) (w : Row) (c : Counts) : Counts where
  pages := 1 + c.pages
  left := letters p.1 + c.left
  right := letters p.2 + c.right
  missing := (∑ k, ((p.1 k).length - (w k).length)) + c.missing
  valid := Nat.add_le_add (Finset.sum_le_sum (fun _ _ => Nat.sub_le _ _)) c.valid

def empty : Counts := ⟨0,0,0,0,by decide⟩

def measured : Book → Row → Option Row × Counts
  | [], _ => (none,empty)
  | p :: b, w =>
    let trial := fun k => column (streams (p::b) k) (w k)
    if ∀ k, (trial k).1 = true then
      (some (fun k => (trial k).2.1),bill p w empty)
    else
      let (r,c) := measured b w
      (r,bill p w c)

theorem measured_eq (b : Book) (w : Row) :
    (measured b w).1 = scan (tally b) (streams b) w := by
  rw [scan_eq]
  induction b with
  | nil => rfl
  | cons p b ih =>
    simp only [measured,step_column,decide_eq_true_eq,next,Fits]
    split <;> simp [ih]

def width : Book → ℕ
  | [] => 0
  | p :: b => 13 + 3*(letters p.1 + letters p.2) + width b

theorem bounded (b : Book) (w : Row) : (measured b w).2.program ≤ width b := by
  induction b with
  | nil => exact Nat.le_refl 0
  | cons p b ih =>
    rw [measured,width]
    unfold Counts.program at *
    split <;> simp only [bill,empty] <;> omega

/-- k counts replacements. Work and stock increments include the last scan. -/
inductive Run (b : Book) : Row → Row → ℕ → ℕ → ℕ → Prop where
  | stop {x c} : measured b x = (none,c) → Run b x x 0 (c.charge false) c.creations
  | step {x y z c k w m} : measured b x = (some y,c) → Run b y z k w m →
      Run b x z (k+1) (c.charge true + w) (c.creations + m)

variable {b : Book} {x y : Row}

theorem run_bounds {k w m} (r : Run b x y k w m) :
    k+1 ≤ w ∧ w ≤ (k+1)*(39 + 68*width b) ∧ m ≤ (k+1)*(14*width b) := by
  induction r with
  | @stop x c e =>
    have h := bounded b x
    rw [e] at h
    have g := c.limits false
    simp only [Nat.zero_add,Nat.one_mul]
    change c.program ≤ _ at h
    have : 3 ≤ c.charge false := by simp only [Counts.charge]; omega
    omega
  | @step x y z c k w m e _ ih =>
    have h := bounded b x
    rw [e] at h
    change c.program ≤ _ at h
    have g := c.limits true
    have : 18 ≤ c.charge true := by simp only [Counts.charge]; omega
    rw [Nat.succ_mul (k+1),Nat.succ_mul (k+1)]
    omega

theorem measured_result :
    Result b x y ↔ ∃ k w m, Run b x y k w m := by
  have eq (a : Row) : (measured b a).1 = next b a := (measured_eq b a).trans (scan_eq b a)
  constructor
  · rintro ⟨path,done⟩
    induction path using Relation.ReflTransGen.head_induction_on with
    | refl => exact ⟨_,_,_,Run.stop (Prod.ext ((eq _).trans done) rfl)⟩
    | head h _ ih =>
      obtain ⟨_,_,_,r⟩ := ih
      exact ⟨_,_,_,Run.step (Prod.ext ((eq _).trans h) rfl) r⟩
  · rintro ⟨_,_,_,r⟩
    induction r with
    | stop h => exact ⟨.refl,by rw [← eq,h]⟩
    | step h _ ih => exact ⟨ih.1.head (by rw [← eq,h]),ih.2⟩

theorem measured_universal :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ, ∀ y : Row,
      (∃ k w m, Run (compile c) (input c p n) y k w m) ↔
        ∃ z ∈ f n, output c z = y := by
  simp only [← measured_result]
  exact ReasonComputation.universal

end ReasonCost
