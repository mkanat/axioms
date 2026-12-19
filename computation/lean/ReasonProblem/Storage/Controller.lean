import ReasonProblem.Storage.Prefix

/-! Fixed pages of literal prefixes. The operational definition uses
only the current three references per column, the literal rules, and the
actual Similarity answers. The word semantics are a separate comparison. -/
namespace ReasonProblem.Table
open ReasonSpace ReasonSpace.Paper Inscription Inscription.Stack

abbrev Words (K : Type) := K → List Bool
abbrev Page (K : Type) := Words K × Words K
abbrev Pages (K : Type) := List (Page K)
abbrev Memory (I K : Type) := K → Stack I

variable {I K : Type} {a b c : I}

def start (a b : I) (w : Words K) : Memory I K :=
  fun k => load a b (w k)

def Represents (a b : I) (d : Memory I K) (w : Words K) :=
  ∀ k, Holds a b (d k) (w k)

theorem loaded (ab : a ≠ b) (w : Words K) :
    Represents a b (start a b w) w :=
  fun _ => load_ok ab _

theorem determined_row {d : Memory I K} {x y : Words K}
    (ab : a ≠ b) (f : Represents a b d x) (g : Represents a b d y) :
    x = y := funext fun k => determined ab (f k) (g k)

def Hits {X : Type} (r : K → Option X) := ∀ k, (r k).isSome = true

instance {X : Type} [Fintype K] (r : K → Option X) : Decidable (Hits r) := by
  unfold Hits
  infer_instance

def replace (d : Memory I K) (r : K → Option (Stack I)) (w : Words K) : Memory I K :=
  fun k => prepend ((r k).getD (d k)) (w k)

variable [Fintype I] [Fintype K] (s : Laws I)

/-- Every tested column returns a failure or a new pair of endpoints
and a mark. A failed page changes no input to a later page. -/
def Move (a b c : I) : Pages K → Memory I K → Option (Memory I K) → Prop
  | [],_,out => out = none
  | p::ps,d,out =>
    ∃ r : K → Option (Stack I), (∀ k, Scan s a b c (p.1 k) (d k) (r k)) ∧
      if Hits r then out = some (replace d r p.2) else Move a b c ps d out

/-! Specification on ordinary finite strings, used only in the proof. -/
def suffixes (p : Page K) (x : Words K) : K → Option (List Bool) :=
  fun k => cut (p.1 k) (x k)

def copy (p : Page K) (x : Words K) : Words K :=
  fun k => p.2 k ++ (suffixes p x k).getD []

def next : Pages K → Words K → Option (Words K)
  | [],_ => none
  | p::ps,x => if Hits (suffixes p x) then some (copy p x) else next ps x

def Agrees (a b : I) : Option (Memory I K) → Option (Words K) → Prop
  | none,none => True
  | some d,some x => Represents a b d x
  | _,_ => False

omit [Fintype I] [Fintype K] in
theorem hit_iff {r : K → Option (Stack I)} {u : K → Option (List Bool)}
    (h : ∀ k, Relates a b (r k) (u k)) : Hits r ↔ Hits u := by
  apply forall_congr'
  intro k
  have ok := h k
  cases e : r k <;> cases f : u k <;> rw [e,f] at ok <;> first | exact Iff.rfl | exact False.elim ok

omit [Fintype I] [Fintype K] in
theorem copied (ab : a ≠ b) {p : Page K} {d : Memory I K} {r : K → Option (Stack I)}
    {x : Words K} (matchAll : Hits r)
    (h : ∀ k, Relates a b (r k) (suffixes p x k)) :
    Represents a b (replace d r p.2) (copy p x) := by
  intro k
  have ok := h k
  have m := matchAll k
  unfold replace copy
  cases e : r k with
  | none => rw [e] at m; contradiction
  | some l =>
    cases f : suffixes p x k with
    | none => rw [e,f] at ok; exact False.elim ok
    | some y =>
      rw [e,f] at ok
      exact prepend_ok ab _ (d := l) (w := y) ok

omit [Fintype I] in
/-- Assemble finitely many replies by named slots. -/
theorem collect [DecidableEq K] {X : Type} (z : X) {P : K → X → Prop}
    (h : ∀ k, ∃ x, P k x) : ∃ r : K → X, ∀ k, P k (r k) := by
  suffices ∀ ks : Finset K, ∃ r : K → X, ∀ k ∈ ks, P k (r k) by
    obtain ⟨r,a⟩ := this Finset.univ
    exact ⟨r,fun k => a k (Finset.mem_univ _)⟩
  intro ks
  induction ks using Finset.induction_on with
  | empty => exact ⟨fun _ => z,by simp⟩
  | insert i ks _ ih =>
    obtain ⟨r,f⟩ := ih
    obtain ⟨x,g⟩ := h i
    refine ⟨fun j => if j = i then x else r j,?_⟩
    intro j m
    by_cases e : j = i
    · subst j; simpa using g
    · dsimp only; rw [ite_eq_right e]
      exact f j ((Finset.mem_insert.mp m).resolve_left e)

theorem moved [DecidableEq K] (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (ps : Pages K) {d : Memory I K} {x : Words K} (h : Represents a b d x) :
    ∃ out, Move s a b c ps d out ∧ Agrees a b out (next ps x) := by
  induction ps with
  | nil => exact ⟨none,rfl,trivial⟩
  | cons p ps ih =>
    obtain ⟨r,hr⟩ := collect (P := fun k u =>
      Scan s a b c (p.1 k) (d k) u ∧ Relates a b u (suffixes p x k)) none
      (fun k => end_scan s ab ac bc (p.1 k) (h k))
    have rel := fun k => (hr k).2
    have same := hit_iff rel
    rw [next]
    by_cases m : Hits r
    · rw [ite_eq_left (same.mp m)]
      exact ⟨some (replace d r p.2),⟨r,fun k => (hr k).1,by rw [ite_eq_left m]⟩,
        copied ab (d := d) m rel⟩
    obtain ⟨out,u,v⟩ := ih
    exact ⟨out,⟨r,fun k => (hr k).1,by rw [ite_eq_right m]; exact u⟩,
      by rw [ite_eq_right (mt same.mpr m)]; exact v⟩

end ReasonProblem.Table

namespace ReasonProblem.Table
open ReasonSpace ReasonSpace.Paper Inscription Inscription.Stack Relation
variable {I K : Type} [Fintype I] [Fintype K] (s : Laws I) {a b c : I}

theorem unique_move (ps : Pages K) (d : Memory I K) {x y : Option (Memory I K)}
    (f : Move s a b c ps d x) (g : Move s a b c ps d y) : x = y := by
  induction ps with
  | nil => exact Eq.trans f (Eq.symm g)
  | cons p ps ih =>
    obtain ⟨u,f,h⟩ := f
    obtain ⟨v,g,k⟩ := g
    have eq : u = v := funext fun i => unique_scan s _ _ (f i) (g i)
    subst v
    by_cases e : Hits u
    · rw [ite_eq_left e] at h k
      exact h.trans k.symm
    · rw [ite_eq_right e] at h k
      exact ih h k

def Finishes (a b c : I) (ps : Pages K) (d e : Memory I K) :=
  ReflTransGen (fun f g => Move s a b c ps f (some g)) d e ∧ Move s a b c ps e none

def Gives (ps : Pages K) (x y : Words K) :=
  ReflTransGen (fun f g => next ps f = some g) x y ∧ next ps y = none

variable [DecidableEq K]
  {ps : Pages K} {x y : Words K} {d e : Memory I K}

theorem move_ok (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : Represents a b d x) {o : Option (Memory I K)} (m : Move s a b c ps d o) :
    Agrees a b o (next ps x) := by
  obtain ⟨_,f,g⟩ := moved s ab ac bc ps h
  exact unique_move s ps d f m ▸ g

theorem halted (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : Represents a b d x) : Move s a b c ps d none ↔ next ps x = none := by
  constructor
  · intro m
    have ok := move_ok s ab ac bc h m
    cases z : next ps x with
    | none => rfl
    | some y => rw [z] at ok; exact False.elim ok
  intro m
  obtain ⟨out,f,g⟩ := moved s ab ac bc ps h
  rw [m] at g
  cases out with
  | none => exact f
  | some => exact False.elim g

theorem forward (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Represents a b d x)
    (r : ReflTransGen (fun f g => next ps f = some g) x y) :
    ∃ e, ReflTransGen (fun f g => Move s a b c ps f (some g)) d e ∧
      Represents a b e y := by
  induction r with
  | refl => exact ⟨d,.refl,h⟩
  | tail _ step ih =>
    obtain ⟨_,path,k⟩ := ih
    obtain ⟨out,f,g⟩ := moved s ab ac bc ps k
    rw [step] at g
    cases out with
    | none => exact False.elim g
    | some z => exact ⟨z,path.tail f,g⟩

theorem backward (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Represents a b d x)
    (r : ReflTransGen (fun f g => Move s a b c ps f (some g)) d e) :
    ∃ y, ReflTransGen (fun f g => next ps f = some g) x y ∧ Represents a b e y := by
  induction r with
  | refl => exact ⟨x,.refl,h⟩
  | tail _ step ih =>
    obtain ⟨w,path,k⟩ := ih
    have ok := move_ok s ab ac bc k step
    cases g : next ps w with
    | none => rw [g] at ok; exact False.elim ok
    | some y => rw [g] at ok; exact ⟨y,path.tail g,ok⟩

theorem equivalent (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Represents a b d x) :
    (∃ e, Finishes s a b c ps d e ∧ Represents a b e y) ↔ Gives ps x y := by
  constructor
  · rintro ⟨e,⟨r,z⟩,g⟩
    obtain ⟨w,path,t⟩ := backward s ab ac bc h r
    obtain rfl := determined_row ab t g
    exact ⟨path,(halted s ab ac bc g).mp z⟩
  rintro ⟨r,z⟩
  obtain ⟨e,path,k⟩ := forward s ab ac bc h r
  exact ⟨e,⟨path,(halted s ab ac bc k).mpr z⟩,k⟩

theorem cannot_lose (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Represents a b d x)
    (r : Finishes s a b c ps d e) : ∃ y, Gives ps x y ∧ Represents a b e y := by
  obtain ⟨y,path,k⟩ := backward s ab ac bc h r.1
  exact ⟨y,⟨path,(halted s ab ac bc k).mp r.2⟩,k⟩

end ReasonProblem.Table
