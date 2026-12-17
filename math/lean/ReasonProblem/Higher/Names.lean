import ReasonProblem.Possibility.Predicates
import ReasonProblem.Freedom.Size

/-! Present any countable catalogue of two-direction questions as a
sequence. The enumeration is used in the proof of representation only. -/
namespace ReasonProblem.Higher
open ReasonSpace.Paper StabilitySearch Completions Evidence Possibility
noncomputable section
open Classical

structure Catalogue (Q : Type) where
  list : ℕ → Option (Q × Bool)
  covers : Function.Surjective list

variable {Q W : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)

def catalogue (Q : Type) [Countable Q] : Catalogue Q :=
  let h := exists_surjective_nat (Option (Q × Bool))
  ⟨h.choose,h.choose_spec⟩

def entry (a : Prop × Prop) (b : Bool) := if b then a.1 else a.2
def stream (w : W) : Replies := fun i =>
  decide ((c.list i).elim False (fun p => entry (read w p.1) p.2))

theorem at_entry (w : W) {i : ℕ} {q : Q} {b : Bool} (h : c.list i = some (q,b)) :
    stream c read w i = true ↔ entry (read w q) b := by
  simp [stream,h]

theorem forward (n : ℕ) :
    ∃ l, ∀ x y, Agree read l x y → Prefix (stream c read x) (stream c read y) n := by
  induction n with
  | zero => exact ⟨[],fun _ _ _ _ h => (Nat.not_lt_zero _ h).elim⟩
  | succ n ih =>
    obtain ⟨l,h⟩ := ih
    cases e : c.list n with
    | none =>
      refine ⟨l,fun x y t i k => ?_⟩
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ k) with u|rfl
      · exact h x y t i u
      simp [stream,e]
    | some p =>
      refine ⟨p.1 :: l,fun x y t i k => ?_⟩
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ k) with u|rfl
      · exact h x y (fun q m => t q (List.mem_cons_of_mem _ m)) i u
      simp [stream,e,t p.1 (List.mem_cons_self ..)]

theorem backward (l : List Q) :
    ∃ n, ∀ x y, Prefix (stream c read x) (stream c read y) n → Agree read l x y := by
  induction l with
  | nil => exact ⟨0,by simp [Agree]⟩
  | cons q l ih =>
    obtain ⟨i,a⟩ := c.covers (some (q,true))
    obtain ⟨j,b⟩ := c.covers (some (q,false))
    obtain ⟨n,h⟩ := ih
    refine ⟨i+j+n+1,fun x y t r m => ?_⟩
    rcases List.mem_cons.mp m with rfl|u
    · have both {p : ℕ} {d} (e : c.list p = some (r,d)) (k : p < i+j+n+1) :
          entry (read x r) d = entry (read y r) d := by
        apply propext
        rw [← at_entry c read x e,← at_entry c read y e,t p k]
      exact Prod.ext (both a (by omega)) (both b (by omega))
    exact h x y (fun p k => t p (by omega)) r u

theorem criterion (P : W → Prop) :
    Observable read P ↔ ∀ x, P x → ∃ n, ∀ y,
      Prefix (stream c read x) (stream c read y) n → P y := by
  constructor
  · intro h x a
    obtain ⟨qs,e⟩ := h x a
    obtain ⟨n,t⟩ := backward c read qs
    exact ⟨n,fun y k => e y (t x y k)⟩
  intro h x a
  obtain ⟨n,t⟩ := h x a
  obtain ⟨qs,e⟩ := forward c read n
  exact ⟨qs,fun y k => t y (e x y k)⟩

variable {J : Type} [Fintype J]

def all (s : Laws J) := stream (catalogue (Question J)) answer s

theorem distinct : Function.Injective (all (J := J)) := by
  intro s t h
  apply separate
  intro q
  obtain ⟨_,g⟩ := backward (catalogue _) answer [q]
  exact g s t (fun i _ => congrFun h i) q (List.mem_singleton.mpr rfl)

end
end ReasonProblem.Higher
