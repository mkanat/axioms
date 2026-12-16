import Knowing.PositiveTable
import Knowing.Copies

/-! # Interpreting shared Boolean gates as monotone real gates -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

abbrev Subsets (n : ℕ) := Finset (Fin n)

def bits (n : ℕ) : Set (Signal (Subsets n)) :=
  {p | (∃ a : Prop, p = fun _ => a) ∨ ∃ i, p = fun x => i ∈ x}

def logic (c : Bool) (v : Fin 2 → ℝ) : ℝ :=
  if c then min (v 0) (v 1) else max (v 0) (v 1)

theorem logic_mono (c : Bool) : IsMonotoneGate 2 (logic c) := by
  intro a b le
  cases c
  · exact max_le_max (le _) (le _)
  · exact min_le_min (le _) (le _)

variable {n s : ℕ} {c : Bool} {a b : Wire n s}
  {C : MonotoneRealCircuit 2 n s} {x : Subsets n}

def attachGate (C : MonotoneRealCircuit 2 n s) (c : Bool) (a b : Wire n s) :
    MonotoneRealCircuit 2 n (s+1) where
  gateFn := Fin.lastCases (logic c) C.gateFn
  gateMono := by
    intro i
    cases i using Fin.lastCases
    · simpa using logic_mono c
    · simpa using C.gateMono _
  gateIn := Fin.lastCases (fun i => if i = 0 then a else b) C.gateIn
  out := .gate (Fin.last s)

theorem preserve (C : MonotoneRealCircuit 2 n s) (c : Bool) (a b : Wire n s) (x : Subsets n)
    (m : ℕ) (hm : m ≤ s) (j : Fin m) :
    (attachGate C c a b).evalPrefix x m (Nat.le_succ_of_le hm) j = C.evalPrefix x m hm j := by
  induction m with
  | zero => exact Fin.elim0 j
  | succ m ih =>
    have l := Nat.le_of_succ_le hm
    by_cases h : j.val < m
    · rw [← evalPrefix_eq _ _ (Nat.le_succ m) _ ⟨j.val,h⟩,← evalPrefix_eq C _ (Nat.le_succ m) _ ⟨j.val,h⟩]
      exact ih l _
    have eq : j = ⟨m,Nat.lt_succ_self _⟩ := Fin.ext (by change j.val = m; omega)
    rw [eq,evalPrefix_succ_last,evalPrefix_succ_last C]
    let g : Fin s := ⟨m,hm⟩
    have fn : (attachGate C c a b).gateFn g.castSucc = C.gateFn g := by simp [attachGate]
    have wire : (attachGate C c a b).gateIn g.castSucc = C.gateIn g := by simp [attachGate]
    change (attachGate C c a b).gateFn g.castSucc
      (fun i => (attachGate C c a b).evalWire x (Nat.le_succ_of_le l)
        ((attachGate C c a b).gateIn g.castSucc i)) = _
    rw [fn,wire]
    congr 1
    funext i
    change _ = C.evalWire x l (C.gateIn g i)
    cases C.gateIn g i
    · rfl
    · rfl
    · rw [evalWire_gate_eq_evalPrefix,evalWire_gate_eq_evalPrefix C]
      exact ih _ _

theorem old_value (C : MonotoneRealCircuit 2 n s) (c : Bool) (a b : Wire n s) (x : Subsets n)
    (w : Wire n s) : (attachGate C c a b).evalWire x (Nat.le_succ s) w = C.evalWire x le_rfl w := by
  cases w
  · rfl
  · rfl
  · rw [evalWire_gate_eq_evalPrefix,evalWire_gate_eq_evalPrefix C]
    exact preserve ..

theorem last_value (C : MonotoneRealCircuit 2 n s) (c : Bool) (a b : Wire n s) (x : Subsets n) :
    (attachGate C c a b).eval x =
      logic c (fun i => if i = 0 then C.evalWire x le_rfl a else C.evalWire x le_rfl b) := by
  change evalGate _ _ (Fin.last s) = _
  rw [evalGate_eq]
  have fn : (attachGate C c a b).gateFn (Fin.last s) = logic c := by simp [attachGate]
  have ins : (attachGate C c a b).gateIn (Fin.last s) = fun i => if i = 0 then a else b := by
    simp [attachGate]
  rw [fn,ins]
  congr 1
  funext i
  by_cases h : i = 0 <;> simp only [h,↓reduceIte,old_value]


def promote : Wire n s → Wire n (s+1)
  | .const z => .const z
  | .input i => .input i
  | .gate i => .gate i.castSucc

theorem promoted (w : Wire n s) :
    (attachGate C c a b).evalWire x le_rfl (promote w) = C.evalWire x le_rfl w := by
  rw [← old_value C c a b x w]
  cases w <;> rfl

def serves (C : MonotoneRealCircuit 2 n s) (p : Signal (Subsets n)) :=
  ∃ w : Wire n s, ∀ x, 1 ≤ C.evalWire x le_rfl w ↔ p x

theorem translate {A : Set (Signal (Subsets n))} (h : Gates (bits n) s A) :
    ∃ C : MonotoneRealCircuit 2 n s, ∀ p ∈ A, serves C p := by
  induction h with
  | start =>
    refine ⟨⟨Fin.elim0,fun i => Fin.elim0 i,fun i => Fin.elim0 i,.const 0⟩,?_⟩
    rintro p (⟨d,rfl⟩|⟨i,rfl⟩)
    · exact ⟨.const (if d then 1 else 0),fun x => by
        by_cases hd : d <;> simp [MonotoneRealCircuit.evalWire,hd]⟩
    exact ⟨.input i,fun x => by by_cases h : i ∈ x <;> simp [MonotoneRealCircuit.evalWire,h]⟩
  | @join m D f g op _ hf hg ih =>
    obtain ⟨C,lift⟩ := ih
    obtain ⟨a,ha⟩ := lift _ hf
    obtain ⟨b,hb⟩ := lift _ hg
    refine ⟨attachGate C op a b,?_⟩
    intro p hp
    rcases Set.mem_insert_iff.mp hp with rfl | old
    · refine ⟨.gate (Fin.last _),fun x => ?_⟩
      change 1 ≤ (attachGate C op a b).eval x ↔ _
      rw [last_value]
      cases op <;> simp [logic,le_min_iff,le_max_iff,ha,hb,binaryGate]
    obtain ⟨w,ok⟩ := lift _ old
    exact ⟨promote w,fun x => by rw [promoted]; exact ok x⟩

theorem rewire (C : MonotoneRealCircuit 2 n s) (w : Wire n s) (x : Subsets n) :
    ({C with out := w} : MonotoneRealCircuit 2 n s).eval x = C.evalWire x le_rfl w := by
  let D := {C with out := w}
  have common (m : ℕ) (hm : m ≤ s) (i : Fin m) : D.evalPrefix x m hm i = C.evalPrefix x m hm i := by
    induction m with
    | zero => exact Fin.elim0 i
    | succ m ih =>
      unfold MonotoneRealCircuit.evalPrefix
      simp only [show D.gateFn = C.gateFn from rfl,show D.gateIn = C.gateIn from rfl,ih]
  change D.evalWire x le_rfl w = _
  cases w
  · rfl
  · rfl
  · exact common _ _ _

theorem cost_table {l s : ℕ} (big : 10 ≤ l)
    (run : Computes (bits (hrN 2 l)) s (harnikRazFn 2 (hrN 2 l))) : 4^l ≤ 2*s := by
  obtain ⟨A,h,ha⟩ := run
  obtain ⟨C,m⟩ := translate h
  obtain ⟨w,ok⟩ := m _ ha
  apply cost_real big {C with out := w}
  intro x
  rw [rewire]
  exact ⟨(ok x).mpr,fun no => lt_of_not_ge (mt (ok x).mp no)⟩

theorem cost_copies {l : ℕ} {I : Type} [Fintype I] {b : ℕ}
    (big : 10 ≤ l) (room : 2^b ≤ Fintype.card I)
    (h : Circuit (bundle I (bits (hrN 2 l))) s b (copies I (harnikRazFn 2 (hrN 2 l)))) :
    4^l ≤ 2*s := by
  apply cost_table big
  refine eliminate (fun z => .inl ⟨z,rfl⟩) ?_ (not_harnikRazFn_empty _ _) room h
  rintro f (⟨d,rfl⟩|⟨i,rfl⟩) x
  · exact id
  · simp

end Knowing.Packing
