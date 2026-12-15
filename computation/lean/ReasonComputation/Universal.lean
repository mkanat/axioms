import ReasonComputation.Runs

/-! A single finite table, with the program and argument both on the line. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace.Paper ReasonSpace.Paper.Display Turing Turing.PartrecToTM2
open Denumerable

abbrev Index := Nat.Partrec.Code
def interpret (p n : ℕ) := (ofNat Index p).eval n

theorem interpreter : Partrec₂ interpret :=
  Nat.Partrec.Code.eval_part.comp ((Computable.ofNat Index).comp Computable.fst) Computable.snd

def output (n : ℕ) := encode (halt [n])

/-- Read a binary numeral in mathlib's external format up to its separator. -/
def number : List Letter → ℕ
  | .bit0 :: t => number t + number t
  | .bit1 :: t => number t + number t + 1
  | _ => 0

theorem number_pos (p : PosNum) :
    number (trPosNum p ++ [.cons]) = (p : ℕ) := by
  induction p with
  | one => rfl
  | bit0 _ ih => simp [trPosNum,number,ih,PosNum.cast_bit0]
  | bit1 _ ih => simp [trPosNum,number,ih,PosNum.cast_bit1]

theorem number_output (n : ℕ) : number (trList [n]) = n := by
  have h (m : Num) : number (trNum m ++ [.cons]) = (m : ℕ) := by
    cases m
    · rfl
    · exact number_pos _
  exact (h n).trans (Num.to_of_nat n)

theorem output_injective : Function.Injective output := by
  intro n m eq
  have a : code (trList [n]) = code (trList [m]) := congrArg (fun z => z.ptr .main) eq
  simpa only [number_output] using congrArg number (code_injective a)

def Interprets (c : Program) :=
  ∀ p n : ℕ, c.eval [p,n] = Part.map (fun m => [m]) (interpret p n)

theorem fixed_table : ∃ c, Interprets c := by
  obtain ⟨c,h⟩ := ToPartrec.Code.exists_code (Nat.Partrec'.part_iff₂.mpr interpreter)
  exact ⟨c,fun p n => h ⟨[p,n],rfl⟩⟩

theorem exact_run {c : Program} (hc : Interprets c) {p n : ℕ} {u : World}
    (start : Start c [p,n] u) (z : State) :
    Finishes c u z ↔ ∃ m ∈ interpret p n, output m = z := by
  rw [execution start,hc]
  simp only [Part.mem_map_iff]
  constructor
  · rintro ⟨_,⟨m,h,rfl⟩,eq⟩
    exact ⟨m,h,eq⟩
  · rintro ⟨m,h,eq⟩
    exact ⟨[m],⟨m,h,rfl⟩,eq⟩

theorem no_stuck {c : Program} {input : List ℕ} {u v : World} (h : Start c input u)
    (p : Relation.ReflTransGen (Step c) u v) (live : v.2.pc ≠ none) :
    ∃ t, Step c v t := by
  obtain ⟨_,_,_,match'⟩ := backward (initial h) p
  exact progress match' live

/-- Exactly two initial individuals. Coordinates fix a unit in the proof. -/
def ends : Bool → ℝ := fun i => if i then 1 else 0

theorem distinct : Function.Injective ends := by
  intro i j
  cases i <;> cases j <;> norm_num [ends]

def seed : Board := ⟨Bool,inferInstance,ofDrawing ends distinct,ends,converse ends distinct⟩

theorem start_exists (c : Program) (p n : ℕ) :
    ∃ u, History seed u.1 ∧ Start c [p,n] u :=
  prepare c _ ⟨false,rfl⟩ ⟨true,rfl⟩

/-- The table is chosen before the function, its index and the argument. -/
theorem universal :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ,
      (∃ u, History seed u.1 ∧ Start c [p,n] u) ∧
      ∀ u, Start c [p,n] u → ∀ z, Finishes c u z ↔ ∃ m ∈ f n, output m = z := by
  obtain ⟨c,h⟩ := fixed_table
  refine ⟨c,?_⟩
  intro f hf
  obtain ⟨a,rfl⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp hf)
  refine ⟨Encodable.encode a,fun n => ⟨start_exists ..,?_⟩⟩
  intro u start z
  simpa only [interpret,ofNat_encode] using exact_run h start z

/-- Finite stock limits the current depth of each represented stack,
even with exact Similarity and with sharing between stacks. -/
theorem depth_bound {d : Board} {w : List Letter} (s : Stored d w) :
    w.length + 1 ≤ Fintype.card d.labels := by
  have suffix (j : ℕ) : Stored d (w.drop j) := by
    induction j with
    | zero => simpa using s
    | succ j prev => simpa using prev.tail
  have has (i : Fin (w.length + 1)) : ∃ l, d.drawing l = code (w.drop i.val) :=
    (suffix i.val).point
  choose f hf using has
  have inj : Function.Injective f := by
    intro i j eq
    have same := congrArg d.drawing eq
    rw [hf,hf] at same
    have len := congrArg List.length (code_injective same)
    simp only [List.length_drop] at len
    exact Fin.ext (by omega)
  simpa using Fintype.card_le_of_injective f inj

/-- Length is an external count of completed dispatches, not an input. -/
inductive Prefix (c : Program) (u : World) : ℕ → World → Prop
  | start : Prefix c u 0 u
  | next {n v t} : Prefix c u n v → Step c v t → Prefix c u (n+1) t

theorem Prefix.path {c u n v} (h : Prefix c u n v) : Relation.ReflTransGen (Step c) u v := by
  induction h with
  | start => exact .refl
  | next _ m ih => exact ih.tail m

theorem unbounded {c : Program} (hc : Interprets c) {p n : ℕ} {u : World}
    (start : Start c [p,n] u) (undefined : ¬ (interpret p n).Dom) (k : ℕ) :
    ∃ v, Prefix c u k v := by
  induction k with
  | zero => exact ⟨_,.start⟩
  | succ k ih =>
    obtain ⟨v,h⟩ := ih
    have live : v.2.pc ≠ none := by
      intro done
      obtain ⟨m,hm,_⟩ := (exact_run hc start v.2).mp ⟨v,h.path,rfl,done⟩
      exact undefined (Part.dom_iff_mem.mpr ⟨m,hm⟩)
    obtain ⟨t,m⟩ := no_stuck start h.path live
    exact ⟨t,.next h m⟩

end ReasonComputation
