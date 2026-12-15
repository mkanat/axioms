import ReasonComputation.Controller

/-! A symbol is one reflection in the current endpoint. The list is
newest first. Coordinates are only a normalized certificate. -/
noncomputable section
namespace ReasonComputer
open ReasonSpace ReasonSpace.Paper ReasonSpace.Paper.Display ReasonComputation

abbrev Data := Option Letter
abbrev Sign := Option Data
abbrev Tape := List Sign

def key : Sign → ℝ
  | some (some a) => anchor a
  | some none => 4
  | none => 5

theorem key_range (a : Sign) : 0 ≤ key a ∧ key a ≤ 5 := by
  rcases a with _|(_|(_|_|_|_)) <;> norm_num [key,anchor]

theorem keys : Function.Injective key := by
  rintro (_|(_|(_|_|_|_))) (_|(_|(_|_|_|_))) <;> norm_num [key,anchor]

def tip : Tape → ℝ
  | [] => 20
  | a :: w => 2 * tip w - key a

def marks : Tape → List ℝ
  | [] => [20,10,5,4,3,2,1,0]
  | a :: w => tip (a :: w) :: marks w

theorem big (w : Tape) : 20 ≤ tip w := by
  induction w with
  | nil => exact le_rfl
  | cons a w ih => rw [tip]; linarith [key_range a]

theorem grows (a : Sign) (w : Tape) : tip w < tip (a::w) := by
  rw [tip]; linarith [big w,key_range a]

theorem header {x : ℝ} (h : x ∈ marks []) (w : Tape) : x ∈ marks w := by
  induction w with
  | nil => exact h
  | cons _ _ ih => exact List.mem_cons_of_mem _ ih

theorem base (w : Tape) : (0:ℝ) ∈ marks w ∧ (1:ℝ) ∈ marks w ∧ (2:ℝ) ∈ marks w ∧
    (5:ℝ) ∈ marks w ∧ (10:ℝ) ∈ marks w := by
  refine ⟨header ?_ w,header ?_ w,header ?_ w,header ?_ w,header ?_ w⟩ <;> simp [marks]

theorem present (a : Sign) (w : Tape) : key a ∈ marks w := by
  apply header
  rcases a with _|(_|(_|_|_|_)) <;> simp [marks,key,anchor]

theorem last (w : Tape) : tip w ∈ marks w := by
  cases w <;> simp [marks,tip]

theorem bounds {w : Tape} {x : ℝ} (h : x ∈ marks w) :
    (x = 0 ∨ x = 1 ∨ 2 ≤ x) ∧ x ≤ tip w := by
  induction w with
  | nil =>
    simp [marks] at h
    rcases h with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> norm_num [tip]
  | cons a w ih =>
    rcases List.mem_cons.mp h with rfl|k
    · exact ⟨.inr (.inr (by linarith [big (a::w)])),le_rfl⟩
    · exact ⟨(ih k).1,(ih k).2.trans (grows a w).le⟩

theorem nonneg {w : Tape} {x : ℝ} (h : x ∈ marks w) : 0 ≤ x := by
  rcases (bounds h).1 with rfl|rfl|g <;> linarith

theorem sorted (w : Tape) : (marks w).Pairwise (· > ·) := by
  induction w with
  | nil => norm_num [marks,List.pairwise_cons]
  | cons a w ih =>
    exact List.pairwise_cons.mpr ⟨fun _ h => lt_of_le_of_lt (bounds h).2 (grows a w),ih⟩

def Prints (d : Board) (w : Tape) := ∀ x, d.Has x ↔ x ∈ marks w

/-- Exactly one fresh individual, with no movement or other additions. -/
def Write (d : Board) (l t : ℝ) (e : Board) :=
  ∃ (next : Laws (Option d.labels)) (h : RepresentsAll (System.insert d.drawing (2*t-l)) next),
    Extends d.decisions next ∧
    e = (⟨_,inferInstance,next,_,h⟩ : Board) ∧
    ∃ i j, d.drawing i = l ∧ d.drawing j = t ∧
      next.M (atom (some i)) (atom (some j)) (atom none)

theorem extend {d : Board} {l t : ℝ} (hl : d.Has l) (ht : d.Has t)
    (free : ¬d.Has (2*t-l)) :
    ∃ e, Write d l t e ∧ History d e ∧ ∀ x, e.Has x ↔ x = 2*t-l ∨ d.Has x := by
  obtain ⟨i,rfl⟩ := hl
  obtain ⟨j,rfl⟩ := ht
  have ne : i ≠ j := by
    rintro rfl
    exact free ⟨i,by ring⟩
  obtain ⟨n,k,h⟩ := d.verifies.create free
  have m : n.M (atom (some i)) (atom (some j)) (atom none) := by
    rw [h.midpoint_test (by simp [ne]) (by simp) (by simp),extend_iff]
    simp [System.insert]
  refine ⟨_,⟨n,h,k,rfl,i,j,rfl,rfl,m⟩,History.start.step k h i j (.inr m),fun x => ?_⟩
  constructor
  · rintro ⟨_|b,rfl⟩
    · exact .inl rfl
    · exact .inr ⟨b,rfl⟩
  · rintro (rfl|⟨b,rfl⟩)
    · exact ⟨none,rfl⟩
    · exact ⟨some b,rfl⟩

theorem append {d : Board} {w : Tape} (h : Prints d w) (a : Sign) :
    ∃ e, Write d (key a) (tip w) e ∧ History d e ∧ Prints e (a :: w) := by
  have free : ¬d.Has (2*tip w-key a) := fun m =>
    (grows a w).not_ge (bounds ((h _).mp m)).2
  obtain ⟨e,b,k,g⟩ := extend ((h _).mpr (present a w)) ((h _).mpr (last w)) free
  exact ⟨e,b,k,fun x => by rw [g,h,marks,List.mem_cons,tip]⟩

def Build (xs : List ℝ) := ∃ d : Board, History seed d ∧ ∀ x, d.Has x ↔ x ∈ xs

theorem add {xs : List ℝ} (h : Build xs) (l t x : ℝ) (hl : l ∈ xs) (ht : t ∈ xs)
    (eq : x = 2*t-l) (free : x ∉ xs) : Build (x :: xs) := by
  subst x
  obtain ⟨d,k,h⟩ := h
  obtain ⟨e,_,g,m⟩ := extend ((h _).mpr hl) ((h _).mpr ht) (fun u => free ((h _).mp u))
  exact ⟨e,k.thenDo g,fun y => by rw [m,h,List.mem_cons]⟩

theorem boot : Build (marks []) := by
  have s : Build [1,0] := by
    refine ⟨seed,.start,fun x => ?_⟩
    change (∃ i, ReasonComputation.ends i = x) ↔ _
    simp [ReasonComputation.ends,eq_comm,or_comm]
  have a := add s 0 1 2 (by simp) (by simp) (by norm_num) (by norm_num)
  have b := add a 1 2 3 (by simp) (by simp) (by norm_num) (by norm_num)
  have c := add b 2 3 4 (by simp) (by simp) (by norm_num) (by norm_num)
  have f := add c 3 4 5 (by simp) (by simp) (by norm_num) (by norm_num)
  have g := add f 0 5 10 (by simp) (by simp) (by norm_num) (by norm_num)
  exact add g 0 10 20 (by simp) (by simp) (by norm_num) (by norm_num)

theorem construct (w : Tape) : Build (marks w) := by
  induction w with
  | nil => exact boot
  | cons a w ih =>
    obtain ⟨d,h,m⟩ := ih
    obtain ⟨e,_,g,n⟩ := append (w := w) m a
    exact ⟨e,h.thenDo g,n⟩

end ReasonComputer
