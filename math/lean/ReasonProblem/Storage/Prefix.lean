import ReasonProblem.Storage.Stack

/-! An attempt is a finite scan of a literal pattern. Mismatches return
an explicit failure. Continuing with a different page reuses the original
current references, which the attempted scan leaves unchanged. -/
namespace ReasonProblem.Inscription.Stack
open ReasonSpace ReasonSpace.Paper

variable {I : Type} {a b c : I}

def prepend (d : Stack I) : List Bool → Stack I
  | [] => d
  | i :: w => (prepend d w).push i

theorem prepend_ok (ab : a ≠ b) (p : List Bool) {d : Stack I} {w : List Bool}
    (h : Holds a b d w) : Holds a b (prepend d p) (p ++ w) := by
  induction p with
  | nil => exact h
  | cons i p ih => exact put ab ih i

def load (a b : I) (w : List Bool) := prepend (start a b) w

theorem load_ok (ab : a ≠ b) (w : List Bool) : Holds a b (load a b w) w := by
  have e := prepend_ok ab w (initial ab)
  rw [List.append_nil] at e
  exact e

theorem determined {d : Stack I} {w z : List Bool} (ab : a ≠ b)
    (h : Holds a b d w) (k : Holds a b d z) : w = z := by
  have eq := h.coded.symm.trans k.coded
  exact unique ab w z (mul_left_cancel₀ (sub_pos.mpr h.spread).ne' (add_left_cancel eq))

def cut : List Bool → List Bool → Option (List Bool)
  | [],w => some w
  | _::_,[] => none
  | i::p,j::w => if i = j then cut p w else none

theorem cut_iff (p w z : List Bool) : cut p w = some z ↔ w = p ++ z := by
  induction p generalizing w with
  | nil => simp [cut]
  | cons i p h =>
    cases w with
    | nil => simp [cut]
    | cons j w => by_cases e : i = j <;> simp [cut,e,h,Ne.symm]

variable [Fintype I] (s : Laws I)

def Scan (a b c : I) : List Bool → Stack I → Option (Stack I) → Prop
  | [],d,result => result = some d
  | i::p,d,result =>
    ∃ answer, Says s a b c d answer ∧
      if answer = some i then Scan a b c p (pop d answer) result else result = none

def Relates (a b : I) : Option (Stack I) → Option (List Bool) → Prop
  | some d,some w => Holds a b d w
  | none,none => True
  | _,_ => False

theorem end_scan (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (p : List Bool) {d : Stack I} {w : List Bool} (h : Holds a b d w) :
    ∃ out, Scan s a b c p d out ∧ Relates a b out (cut p w) := by
  induction p generalizing d w with
  | nil => exact ⟨_,rfl,h⟩
  | cons i p ih =>
    have ok := top s ab ac bc h
    cases w with
    | nil => exact ⟨none,⟨_,ok,by simp⟩,trivial⟩
    | cons j w =>
      by_cases e : i = j
      · subst j
        obtain ⟨y,t,g⟩ := ih (pop_correct ab h)
        exact ⟨y,⟨_,ok,by simpa using t⟩,by simpa [cut] using g⟩
      · exact ⟨none,⟨_,ok,by simp [Ne.symm e]⟩,by simp [cut,e,Relates]⟩

theorem unique_scan (p : List Bool) (d : Stack I) {x y : Option (Stack I)}
    (h : Scan s a b c p d x) (k : Scan s a b c p d y) : x = y := by
  induction p generalizing d with
  | nil => exact Eq.trans h (Eq.symm k)
  | cons i p ih =>
    obtain ⟨u,r,v⟩ := h
    obtain ⟨u',r',v'⟩ := k
    obtain rfl := unique_reply s r r'
    split at v <;> rename_i g
    · rw [ite_eq_left g] at v'
      exact ih _ v v'
    · rw [ite_eq_right g] at v'
      exact v.trans v'.symm

theorem scan_ok (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    {p w : List Bool} {d : Stack I} {out : Option (Stack I)}
    (h : Holds a b d w) (g : Scan s a b c p d out) :
    Relates a b out (cut p w) := by
  obtain ⟨y,r,k⟩ := end_scan s ab ac bc p h
  exact unique_scan s p d r g ▸ k

end ReasonProblem.Inscription.Stack
