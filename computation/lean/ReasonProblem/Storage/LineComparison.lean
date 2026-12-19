import ReasonProblem.Storage.Controller
import ReasonProblem.FirstSuccess
import ReasonComputation.Universal

/-! This separate comparison uses only the literal page language and
the source compilation theorem of Computation on a Line. The proof of
the controller itself imports neither a line machine nor its history. -/
namespace ReasonProblem.Machine
open ReasonSpace ReasonComputation Relation

def bits : Letter → Bool × Bool
  | .A => (false,false)
  | .B => (false,true)
  | .C => (true,false)
  | .D => (true,true)

def spell : Word → List Bool
  | [] => []
  | i::p => (bits i).1 :: (bits i).2 :: spell p

theorem splice (p q : Word) : spell (p ++ q) = spell p ++ spell q := by
  induction p with
  | nil => rfl
  | cons i p h => exact congrArg (List.cons _) (congrArg (List.cons _) h)

open Inscription.Stack in
theorem cut_correct (p w : Word) :
    cut (spell p) (spell w) = (if p <+: w then some (spell (rest p w)) else none) := by
  induction p generalizing w with
  | nil => simp [spell,cut,rest]
  | cons i p ih =>
    cases w with
    | nil => simp [spell,cut]
    | cons j w =>
      cases i <;> cases j <;>
        simp [spell,cut,bits,rest,List.cons_prefix_cons,ih]

theorem faithful (p w : Word) (e : spell p = spell w) : p = w := by
  have sub (v z : Word) (h : spell v = spell z) : v <+: z := by
    by_contra n
    have q := cut_correct v z
    rw [ite_eq_right n,h] at q
    have u := (Inscription.Stack.cut_iff (spell z) (spell z) []).mpr (List.append_nil _).symm
    rw [q] at u
    contradiction
  exact (sub p w e).eq_of_length_le (sub w p e.symm).length_le

def store (x : Row) : Table.Words Slot := fun k => spell (x k)
def literal (p : Page) : Table.Page Slot := (store p.1,store p.2)
def pages (b : Book) := b.map literal

theorem unique {x y : Row} (e : store x = store y) : x = y :=
  funext fun k => faithful _ _ (congrFun e k)

theorem hits (p : Page) (x : Row) : Table.Hits (Table.suffixes (literal p) (store x)) ↔
    Fits p x := by
  apply forall_congr'
  intro k
  change (Inscription.Stack.cut (spell (p.1 k)) (spell (x k))).isSome = true ↔ _
  rw [cut_correct]
  split <;> simp_all

theorem copy_ok {p : Page} {x : Row} (h : Fits p x) :
    Table.copy (literal p) (store x) = store (copy p x) := by
  funext k
  change spell (p.2 k) ++ (Inscription.Stack.cut (spell (p.1 k)) (spell (x k))).getD [] =
    spell (p.2 k ++ rest (p.1 k) (x k))
  rw [cut_correct,ite_eq_left (h k),splice]
  rfl

theorem next_ok (b : Book) (x : Row) :
    Table.next (pages b) (store x) = (next b x).map store := by
  induction b with
  | nil => rfl
  | cons p b h =>
    change Table.next (literal p :: pages b) _ = _
    rw [Table.next,next]
    by_cases m : Fits p x
    · rw [ite_eq_left ((hits p x).mpr m),ite_eq_left m,copy_ok m]
      rfl
    · rw [ite_eq_right (mt (hits p x).mp m),ite_eq_right m]
      exact h

end ReasonProblem.Machine

namespace ReasonProblem.Machine
open ReasonSpace ReasonComputation Relation

theorem forward {b : Book} {x y : Row}
    (r : ReflTransGen (fun x y => next b x = some y) x y) :
    ReflTransGen (fun u v => Table.next (pages b) u = some v) (store x) (store y) := by
  induction r with
  | refl => exact .refl
  | tail _ g h => exact h.tail (by rw [next_ok,g]; rfl)

theorem backward {b : Book} {x : Row} {v : Table.Words Slot}
    (r : ReflTransGen (fun u v => Table.next (pages b) u = some v) (store x) v) :
    ∃ y, ReflTransGen (fun x y => next b x = some y) x y ∧ store y = v := by
  induction r with
  | refl => exact ⟨_,.refl,rfl⟩
  | tail _ g h =>
    obtain ⟨z,r,rfl⟩ := h
    rw [next_ok,Option.map_eq_some_iff] at g
    obtain ⟨w,e,rfl⟩ := g
    exact ⟨_,r.tail e,rfl⟩

theorem complete (b : Book) (x : Row) (z : Table.Words Slot) :
    Table.Gives (pages b) (store x) z ↔ ∃ y, Result b x y ∧ store y = z := by
  constructor
  · rintro ⟨r,g⟩
    obtain ⟨y,h,rfl⟩ := backward r
    rw [next_ok,Option.map_eq_none_iff] at g
    exact ⟨_,⟨h,g⟩,rfl⟩
  rintro ⟨y,⟨r,k⟩,rfl⟩
  exact ⟨forward r,by rw [next_ok,k]; rfl⟩

variable {I : Type} [Fintype I] {a b c : I} (s : Paper.Laws I)

/-- Concrete input and output are only the current stack references. -/
def RunTo (a b c : I) (table : Book) (x : Row) (d : Table.Memory I Slot) :=
  Table.Finishes s a b c (pages table) (Table.start a b (store x)) d

theorem exact_run (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (table : Book) (x y : Row) :
    (∃ d, RunTo s a b c table x d ∧ Table.Represents a b d (store y)) ↔ Result table x y := by
  rw [show (∃ d, RunTo s a b c table x d ∧ Table.Represents a b d (store y)) ↔
      Table.Gives (pages table) (store x) (store y) from
    Table.equivalent s ab ac bc (Table.loaded ab _),complete]
  constructor
  · rintro ⟨z,r,e⟩
    exact unique e ▸ r
  exact fun r => ⟨_,r,rfl⟩

theorem final_row (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    {table : Book} {x : Row} {d : Table.Memory I Slot} (r : RunTo s a b c table x d) :
    ∃ y, Result table x y ∧ Table.Represents a b d (store y) := by
  obtain ⟨_,g,k⟩ := Table.cannot_lose s ab ac bc (Table.loaded ab (store x)) r
  obtain ⟨y,t,rfl⟩ := (complete table x _).mp g
  exact ⟨_,t,k⟩

def Computes (a b c : I) (t : Program) (p : ℕ) (f : ℕ →. ℕ) :=
  ∀ n,
    (∀ m, (∃ d, RunTo s a b c (compile t) (input t p n) d ∧
        Table.Represents a b d (store (output t m))) ↔ m ∈ f n) ∧
    (∀ d, RunTo s a b c (compile t) (input t p n) d →
        ∃ m ∈ f n, Table.Represents a b d (store (output t m)))

/-- The same table and program code work on every triple, independent
of the Similarity system. The last conjunct excludes stray halting states. -/
theorem universal : ∃ t : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p,
    ∀ {J : Type} [Fintype J] (s : Paper.Laws J) (a b c : J),
      a ≠ b → a ≠ c → b ≠ c → Computes s a b c t p f := by
  obtain ⟨t,g⟩ := ReasonComputation.universal
  refine ⟨t,?_⟩
  intro f hf
  obtain ⟨p,k⟩ := g f hf
  refine ⟨p,?_⟩
  intro J inst laws A B C AB AC BC n
  constructor
  · intro m
    rw [exact_run laws AB AC BC,k]
    constructor
    · rintro ⟨r,h,e⟩
      exact output_injective t e ▸ h
    exact fun h => ⟨_,h,rfl⟩
  intro d h
  obtain ⟨w,r,e⟩ := final_row laws AB AC BC h
  obtain ⟨m,l,rfl⟩ := (k n w).mp r
  exact ⟨m,l,e⟩

/-- The quantification over three distinct current individuals has
an actual model. -/
theorem on_three : ∃ (s : Paper.Laws (Fin 3)) (t : Program),
    ∀ f : ℕ →. ℕ, Partrec f → ∃ p, Computes s 0 1 2 t p f := by
  obtain ⟨t,k⟩ := universal
  refine ⟨(FirstSuccess.exampleAt 0).val,t,?_⟩
  intro f hf
  obtain ⟨p,w⟩ := k f hf
  exact ⟨p,w _ _ _ _ (by decide) (by decide) (by decide)⟩

end ReasonProblem.Machine
