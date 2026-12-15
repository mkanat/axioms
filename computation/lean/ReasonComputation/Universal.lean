import ReasonComputation.Comparison
import ReasonComputation.Runs

/-! The interpretation of a sequence of matches is proved here.
The definition of a match has no dependency on the source semantics. -/
noncomputable section
namespace ReasonComputation
open Turing Turing.PartrecToTM2 StateTransition Relation Denumerable

abbrev Index := Nat.Partrec.Code
def interpret (p n : ℕ) := (ofNat Index p).eval n

theorem interpreter : Partrec₂ interpret :=
  Nat.Partrec.Code.eval_part.comp ((Computable.ofNat Index).comp Computable.fst) Computable.snd

/-- Read a binary numeral in mathlib's external format up to its separator. -/
def number : List Γ' → ℕ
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

def Interprets (c : Program) :=
  ∀ p n : ℕ, c.eval [p,n] = Part.map (fun m => [m]) (interpret p n)

theorem fixed_table : ∃ c, Interprets c := by
  obtain ⟨c,h⟩ := ToPartrec.Code.exists_code (Nat.Partrec'.part_iff₂.mpr interpreter)
  exact ⟨c,fun p n => h ⟨[p,n],rfl⟩⟩

variable {c : Program} {x y : Source}

theorem forward (v : Valid c x) (p : Reaches (TM2.step tr) x y) :
    Valid c y ∧ ReflTransGen (fun u w => next (compile c) u = some w) (showRow c x) (showRow c y) := by
  induction p with
  | refl => exact ⟨v,.refl⟩
  | tail _ m ih =>
    exact ⟨valid_next ih.1 m,ih.2.tail (by rw [compiled ih.1,Option.mem_def.mp m]; rfl)⟩

theorem backward {w : Row} (v : Valid c x)
    (p : ReflTransGen (fun u t => next (compile c) u = some t) (showRow c x) w) :
    ∃ y, Reaches (TM2.step tr) x y ∧ Valid c y ∧ showRow c y = w := by
  induction p with
  | refl => exact ⟨_,.refl,v,rfl⟩
  | tail _ m ih =>
    obtain ⟨z,h,g,rfl⟩ := ih
    rw [compiled g,Option.map_eq_some_iff] at m
    obtain ⟨t,k,rfl⟩ := m
    exact ⟨_,h.tail k,valid_next g k,rfl⟩

theorem exact_result (v : Valid c x) (w : Row) :
    Result (compile c) (showRow c x) w ↔ ∃ y ∈ eval (TM2.step tr) x, showRow c y = w := by
  constructor
  · rintro ⟨p,s⟩
    obtain ⟨y,h,g,rfl⟩ := backward v p
    rw [compiled g,Option.map_eq_none_iff] at s
    exact ⟨_,mem_eval.mpr ⟨h,s⟩,rfl⟩
  · rintro ⟨y,m,rfl⟩
    obtain ⟨p,s⟩ := mem_eval.mp m
    obtain ⟨g,t⟩ := forward v p
    exact ⟨t,by rw [compiled g,s]; rfl⟩

def input (c : Program) (p n : ℕ) := showRow c (init c [p,n])
def output (c : Program) (m : ℕ) := showRow c (halt [m])

theorem output_injective (c : Program) : Function.Injective (output c) := by
  intro i j h
  have g : word (trList [i]) = word (trList [j]) := congrFun h .third
  simpa only [number_output] using congrArg number (ends_word (g ▸ List.prefix_refl _ :
    word (trList [i]) <+: word (trList [j])))

theorem execute (hc : Interprets c) (p n : ℕ) (w : Row) :
    Result (compile c) (input c p n) w ↔ ∃ m ∈ interpret p n, output c m = w := by
  have v : Valid c (init c [p,n]) :=
    Finset.some_mem_insertNone.mpr (tr_supports c Cont'.halt).1
  rw [input,exact_result v]
  have aux (y : Source) : y ∈ eval (TM2.step tr) (init c [p,n]) ↔
      ∃ a ∈ c.eval [p,n], halt a = y := by
    erw [PartrecToTM2.tr_eval,Part.map_eq_map,Part.mem_map_iff]
    rfl
  simp only [aux,hc p n,Part.mem_map_iff]
  constructor
  · rintro ⟨_,⟨_,⟨m,h,rfl⟩,rfl⟩,rfl⟩
    exact ⟨m,h,rfl⟩
  · rintro ⟨m,h,rfl⟩
    exact ⟨_,⟨_,⟨m,h,rfl⟩,rfl⟩,rfl⟩

theorem universal :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ, ∀ w : Row,
      Result (compile c) (input c p n) w ↔ ∃ m ∈ f n, output c m = w := by
  obtain ⟨c,h⟩ := fixed_table
  refine ⟨c,?_⟩
  intro f hf
  obtain ⟨a,rfl⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp hf)
  refine ⟨Encodable.encode a,fun n w => ?_⟩
  simpa only [interpret,ofNat_encode] using execute h (Encodable.encode a) n w

end ReasonComputation
