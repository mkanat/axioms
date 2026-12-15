import ReasonComputation.Line

/-! One register names an individual. Old stack cells are retained.
The list occurs in the invariant and never in the read or write instruction. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace.Paper ReasonSpace.Paper.Display
open scoped Classical

def Stored (d : Board) : List Letter → Prop
  | [] => d.Has (1/2)
  | a :: w => d.Has (code (a :: w)) ∧ d.Has (middle a (code w)) ∧ Stored d w

variable {d e : Board} {w : List Letter} {a : Letter} {x y : ℝ}

theorem Stored.point (s : Stored d w) : d.Has (code w) := by
  cases w
  · exact s
  · exact s.1

theorem Stored.keep (s : Stored d w) (h : History d e) : Stored e w := by
  induction w with
  | nil => exact h.retain s
  | cons _ _ ih => exact ⟨h.retain s.1,h.retain s.2.1,ih s.2.2⟩

/-- Two midpoint tests on individuals. They work in either direction. -/
def Link (d : Board) (x : ℝ) (a : Letter) (y : ℝ) :=
  ∃ u, Mid d (anchor a) u x ∧ Mid d 0 y u

theorem link_value (h : Link d x a y) : y = put a x := by
  obtain ⟨u,h,k⟩ := h
  rw [mid_value k,zero_add,mid_value h]
  rfl

theorem previous (h : Link d x a (put a y)) : x = y := by
  have eq := link_value h
  unfold put middle at eq
  linarith

theorem anchor_ne (a : Letter) (w : List Letter) : anchor a ≠ code w := by
  cases a <;> simp only [anchor] <;> intro eq <;> linarith [inside w]

theorem positive (a : Letter) (w : List Letter) : 0 < middle a (code w) := by
  have h := (inside (a :: w)).1
  change 0 < middle a (code w) / 2 at h
  linarith

theorem Stored.link (r : Ready d) (s : Stored d (a :: w)) : Link d (code w) a (code (a :: w)) :=
  ⟨_,mid_of (r.1 a) s.2.1 (Stored.point s.2.2) (anchor_ne a w) rfl,
    mid_of (r.1 .A) s.1 s.2.1 (positive a w).ne (by rw [zero_add]; rfl)⟩

def Push (d : Board) (x : ℝ) (a : Letter) (e : Board) (y : ℝ) :=
  History d e ∧ Link e x a y

theorem push_exists (r : Ready d) (s : Stored d w) (a : Letter) :
    ∃ e, Push d (code w) a e (code (a :: w)) := by
  obtain ⟨f,h,m⟩ := bisect (r.1 a) s.point (anchor_ne a w)
  obtain ⟨g,k,n⟩ := bisect (x := 0) (z := middle a (code w))
    (h.retain (r.1 .A)) (by obtain ⟨_,j,_,_,eq,_⟩ := m; exact ⟨j,eq⟩) (positive a w).ne
  rw [zero_add] at n
  have old : Stored g w := s.keep (h.thenDo k)
  obtain ⟨_,j,l,_,eq,eq',_⟩ := n
  have save : Stored g (a :: w) := ⟨⟨j,eq⟩,⟨l,eq'⟩,old⟩
  exact ⟨g,h.thenDo k,save.link (retain (h.thenDo k) r)⟩

theorem push_correct (s : Stored d w) (h : Push d (code w) a e y) :
    y = code (a :: w) ∧ Stored e (a :: w) := by
  have eq := link_value h.2
  obtain ⟨u,m,_,j,k,_,hj,hk,_⟩ := h.2
  exact ⟨eq,⟨j,hj.trans eq⟩,⟨k,hk.trans (mid_value m)⟩,s.keep h.1⟩

/-- The reverse weak preference is the other half of the same ternary answer. -/
theorem right_iff (r : Ready d) (s : Stored d w) :
    Near d (code w) 1 0 ↔ 1 ≤ 2 * code w := by
  have hx := s.point
  have ha : d.Has 0 := r.1 .A
  have hb : d.Has 1 := r.1 .B
  obtain ⟨i,hi⟩ := hx
  obtain ⟨j,hj⟩ := ha
  obtain ⟨k,hk⟩ := hb
  obtain ⟨lo,up⟩ := inside w
  have legal := ask_atoms (show i ≠ k by rintro rfl; linarith)
    (show i ≠ j by rintro rfl; linarith) (show k ≠ j by rintro rfl; linarith)
  have inj := d.verifies.1
  unfold Near
  conv_lhs => rw [← hi, ← hk, ← hj]
  simp only [inj.eq_iff,exists_eq_left,d.verifies.weak legal,mark_atom]
  rw [Real.dist_eq,Real.dist_eq,abs_of_neg (by linarith),abs_of_pos (by linarith)]
  constructor <;> intro h <;> linarith

/-- The first question detects the empty word on a tie. Only a strict
preference can lead to a question involving the center. -/
def top (d : Board) (x : ℝ) : Option Letter :=
  if Near d x 0 1 then
    if Near d x 1 0 then none else
    if Near d x 0 (1/2) then some .A else some .B
  else if Near d x (1/2) 1 then some .C else some .D

theorem top_correct (r : Ready d) (s : Stored d w) : top d (code w) = w.head? := by
  have zero : d.Has 0 := r.1 .A
  have one : d.Has 1 := r.1 .B
  obtain ⟨lo,hi⟩ := inside w
  rw [top,near_iff s.point zero one lo.ne' hi.ne (by norm_num),right_iff r s]
  cases w with
  | nil => norm_num [code]
  | cons a w =>
    have h := interval a w
    obtain ⟨lo,hi⟩ := inside (a :: w)
    have ne : code (a :: w) ≠ 1/2 := by
      intro eq
      cases code_injective (show code (a :: w) = code [] from eq)
    rw [near_iff s.point zero r.2 lo.ne' ne (by norm_num),
      near_iff s.point r.2 one ne hi.ne (by norm_num)]
    cases a <;> simp only [anchor] at h <;> split_ifs <;> first | rfl | exfalso; linarith

/-- Empty pop leaves the register alone. Otherwise search existing labels
for the two midpoint ties with the just-read anchor. -/
def Pop (d : Board) (x y : ℝ) :=
  match top d x with
  | none => y = x
  | some a => Link d y a x

theorem pop_correct (r : Ready d) (s : Stored d w) :
    Pop d (code w) y ↔ y = code w.tail := by
  unfold Pop
  rw [top_correct r s]
  cases w with
  | nil => rfl
  | cons a w =>
    change Link d y a (put a (code w)) ↔ y = code w
    exact ⟨previous,fun eq => eq.symm ▸ s.link r⟩

theorem Stored.tail (s : Stored d w) : Stored d w.tail := by
  cases w
  · exact s
  · exact s.2.2

theorem load (r : Ready d) (w : List Letter) : ∃ e, History d e ∧ Stored e w := by
  induction w with
  | nil => exact ⟨d,.start,r.2⟩
  | cons a w ih =>
    obtain ⟨f,h,s⟩ := ih
    obtain ⟨e,k⟩ := push_exists (retain h r) s a
    exact ⟨e,h.thenDo k.1,(push_correct s k).2⟩

end ReasonComputation
