import ReasonCost.History

/-! Copy a frame into an empty interval in six placements.
One more placement changes the scale in either direction. -/
noncomputable section
namespace ReasonCost

structure Cap (s : Stock) (t : ℝ) : Prop where
  zero : 0 ∈ s
  tip : t ∈ s
  pos : 0 < t
  max : ∀ x ∈ s, x ≤ t

structure Frame (s : Stock) (t l x r : ℝ) : Prop where
  left : l ∈ s
  mark : x ∈ s
  right : r ∈ s
  lo : 0 ≤ l
  lx : l < x
  xr : x < r
  hi : r < t

variable {s u : Stock} {t l x r : ℝ}

theorem Frame.keep (f : Frame s t l x r) {n} (h : Plan s n u) {v : ℝ} (le : t ≤ v) :
    Frame u v l x r :=
  ⟨h.keep f.left,h.keep f.mark,h.keep f.right,f.lo,f.lx,f.xr,f.hi.trans_le le⟩

def scaled (t x : ℝ) := (x+6*t)/2

def fresh (s : Stock) (t l x r : ℝ) : Stock :=
  scaled t r :: scaled t x :: scaled t l :: 6*t :: 4*t :: 2*t :: s

theorem copy_frame (b : Cap s t) (f : Frame s t l x r) :
    Plan s 6 (fresh s t l x r) := by
  have hn (v : ℝ) (h : t < v) : v ∉ s := fun m => h.not_ge (b.max _ m)
  have p := b.pos
  have lt := f.lx
  have gt := f.xr
  have low := f.lo
  have up := f.hi
  have a : Plan s 1 (2*t :: s) :=
    Plan.start.step b.zero b.tip (.inr (by ring)) (hn _ (by linarith))
  have c : Plan s 2 (4*t :: 2*t :: s) :=
    a.step (a.keep b.zero) List.mem_cons_self (.inr (by ring)) (by
      simp only [List.mem_cons,not_or]; exact ⟨by linarith,hn _ (by linarith)⟩)
  have d : Plan s 3 (6*t :: 4*t :: 2*t :: s) :=
    c.step (List.mem_cons_of_mem _ List.mem_cons_self) List.mem_cons_self (.inr (by ring)) (by
      simp only [List.mem_cons,not_or]; exact ⟨by linarith,by linarith,hn _ (by linarith)⟩)
  have clear (y : ℝ) (a : 2*t < y) (c : y < 4*t) :
      y ∉ (6*t :: 4*t :: 2*t :: s) := by
    simp only [List.mem_cons,not_or]
    exact ⟨by linarith,c.ne,a.ne',hn _ (by linarith)⟩
  have e : Plan s 4 (scaled t l :: 6*t :: 4*t :: 2*t :: s) :=
    d.step (d.keep f.left) List.mem_cons_self (.inl rfl)
      (clear _ (by unfold scaled; linarith) (by unfold scaled; linarith))
  have g : Plan s 5 (scaled t x :: scaled t l :: 6*t :: 4*t :: 2*t :: s) :=
    e.step (e.keep f.mark) (List.mem_cons_of_mem _ List.mem_cons_self) (.inl rfl) (by
      rw [List.mem_cons,not_or]
      unfold scaled
      exact ⟨by linarith,clear _ (by linarith) (by linarith)⟩)
  refine g.step (g.keep f.right)
    (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self)) (.inl rfl) ?_
  rw [List.mem_cons,List.mem_cons,not_or,not_or]
  unfold scaled
  exact ⟨by linarith,by linarith,clear _ (by linarith) (by linarith)⟩

def Next (s : Stock) (t l x r : ℝ) :=
  ∃ u, Plan s 7 u ∧ Cap u (6*t) ∧ Frame u (6*t) l x r

theorem finish (b : Cap s t) (f : Frame s t l x r) {a c z i j : ℝ}
    (ha : a ∈ fresh s t l x r) (hc : c ∈ fresh s t l x r)
    (eq : z = (a+c)/2 ∨ z = 2*c-a) (lo : 2*t < z) (hi : z < 4*t)
    (nl : z ≠ scaled t l) (nx : z ≠ scaled t x) (nr : z ≠ scaled t r)
    (li : i = z ∨ i = scaled t l) (rj : j = z ∨ j = scaled t r)
    (ix : i < scaled t x) (xj : scaled t x < j) :
    Next s t i (scaled t x) j := by
  have p := b.pos
  have h := f.lo
  have g := f.hi
  have k := f.lx
  have w := f.xr
  have free : z ∉ fresh s t l x r := by
    simp only [fresh,List.mem_cons,not_or]
    exact ⟨nr,nx,nl,by linarith,hi.ne,lo.ne',fun m => by linarith [b.max _ m]⟩
  have path := (copy_frame b f).step ha hc eq free
  refine ⟨_,path,⟨path.keep b.zero,by simp [fresh],by linarith,?_⟩,
    ⟨?_,by simp [fresh],?_,?_,ix,xj,?_⟩⟩
  · intro y hy
    simp only [fresh,List.mem_cons] at hy
    unfold scaled at *
    rcases hy with rfl|rfl|rfl|rfl|rfl|rfl|rfl|m <;> first | linarith | exact (b.max _ m).trans (by linarith)
  · rcases li with rfl|rfl <;> simp [fresh]
  · rcases rj with rfl|rfl <;> simp [fresh]
  · unfold scaled at li
    rcases li with h'|h' <;> linarith
  · unfold scaled at rj
    rcases rj with h'|h' <;> linarith

end ReasonCost
