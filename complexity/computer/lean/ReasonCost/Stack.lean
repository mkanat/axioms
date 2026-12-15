import ReasonCost.Frames

/-! Geometric stack operations. Each bit occupies a half of the current
interval. Lists and real numbers are certificates for the proof only. -/
noncomputable section
namespace ReasonCost
open ReasonComputation

def val : List Bool → ℝ
  | [] => 1/2
  | false :: w => val w / 2
  | true :: w => (1 + val w) / 2

theorem internal (w : List Bool) : 0 < val w ∧ val w < 1 := by
  induction w with
  | nil => norm_num [val]
  | cons b w ih => cases b <;> rw [val] <;> constructor <;> linarith

def bits : List Letter → List Bool
  | [] => []
  | .A :: w => false :: false :: bits w
  | .B :: w => false :: true :: bits w
  | .C :: w => true :: false :: bits w
  | .D :: w => true :: true :: bits w

theorem compatible (w : List Letter) : val (bits w) = ReasonComputation.code w := by
  induction w with
  | nil => rfl
  | cons a w ih =>
    cases a <;> simp only [bits,val,ReasonComputation.code,put,middle,anchor,ih] <;> ring

def Holds (l x r : ℝ) (w : List Bool) := x = l + (r-l)*val w

variable {s : Stock} {t l x r : ℝ} {w : List Bool}

theorem initial :
    Plan [0,1] 2 [1/2,2,0,1] ∧ Cap [1/2,2,0,1] 2 ∧
    Frame [1/2,2,0,1] 2 0 (1/2) 1 ∧ Holds 0 (1/2) 1 [] := by
  have p : Plan [0,1] 1 [2,0,1] := Plan.start.step (a := 0) (b := 1)
    (by simp) (by simp) (.inr (by norm_num)) (by norm_num)
  refine ⟨p.step (a := 0) (b := 1) (by simp) (by simp) (.inl (by norm_num)) (by norm_num),
    ⟨by simp,by simp,by norm_num,?_⟩,?_,by norm_num [Holds,val]⟩
  · intro x h
    simp only [List.mem_cons,List.not_mem_nil,or_false] at h
    rcases h with rfl|rfl|rfl|rfl <;> norm_num
  · constructor <;> norm_num

theorem read (f : Frame s t l x r) (h : Holds l x r w) :
    match w.head? with
    | none => 2*x = l+r
    | some false => 2*x < l+r
    | some true => l+r < 2*x := by
  have p := sub_pos.mpr (f.lx.trans f.xr)
  cases w with
  | nil => simp only [List.head?_nil]; unfold Holds at h; rw [val] at h; linarith
  | cons b w =>
    have u := mul_pos p (internal w).1
    have v := mul_lt_mul_of_pos_left (internal w).2 p
    cases b <;> simp only [List.head?_cons] <;> simp only [Holds,val] at h <;> linarith

theorem push (b : Cap s t) (f : Frame s t l x r) (h : Holds l x r w) (bit : Bool) :
    ∃ i j, Next s t i (scaled t x) j ∧ Holds i (scaled t x) j (bit :: w) := by
  have p := b.pos
  have low := f.lo
  have a := f.lx
  have c := f.xr
  have upper := f.hi
  cases bit
  · refine ⟨scaled t l,2*scaled t r-scaled t l,?_,?_⟩
    · refine finish b f (a := scaled t l) (c := scaled t r) (by simp [fresh]) (by simp [fresh])
        (.inr rfl) ?_ ?_ ?_ ?_ ?_ (.inr rfl) (.inl rfl) ?_ ?_ <;> unfold scaled <;> linarith
    · simp only [Holds,scaled,val] at h ⊢; rw [h]; ring
  · refine ⟨2*scaled t l-scaled t r,scaled t r,?_,?_⟩
    · refine finish b f (a := scaled t r) (c := scaled t l) (by simp [fresh]) (by simp [fresh])
        (.inr rfl) ?_ ?_ ?_ ?_ ?_ (.inl rfl) (.inr rfl) ?_ ?_ <;> unfold scaled <;> linarith
    · simp only [Holds,scaled,val] at h ⊢; rw [h]; ring

theorem pop {bit : Bool} (b : Cap s t) (f : Frame s t l x r)
    (h : Holds l x r (bit :: w)) :
    ∃ i j, Next s t i (scaled t x) j ∧ Holds i (scaled t x) j w := by
  have p := b.pos
  have low := f.lo
  have a := f.lx
  have c := f.xr
  have upper := f.hi
  let m := (scaled t l + scaled t r)/2
  have side := read f h
  cases bit <;> simp only [List.head?_cons] at side
  · refine ⟨scaled t l,m,?_,?_⟩
    · refine finish b f (a := scaled t l) (c := scaled t r) (by simp [fresh]) (by simp [fresh])
        (.inl rfl) ?_ ?_ ?_ ?_ ?_ (.inr rfl) (.inl rfl) ?_ ?_ <;> simp only [m,scaled] <;> linarith
    · simp only [Holds,m,scaled,val] at h ⊢; rw [h]; ring
  · refine ⟨m,scaled t r,?_,?_⟩
    · refine finish b f (a := scaled t l) (c := scaled t r) (by simp [fresh]) (by simp [fresh])
        (.inl rfl) ?_ ?_ ?_ ?_ ?_ (.inl rfl) (.inr rfl) ?_ ?_ <;> simp only [m,scaled] <;> linarith
    · simp only [Holds,m,scaled,val] at h ⊢; rw [h]; ring

end ReasonCost
