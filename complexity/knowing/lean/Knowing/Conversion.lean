import Knowing.Blocks
import FormalConjecturesForMathlib.Computability.Complexity
import PaperLib.Computability.Complexity.PolynomialTime.ArrayMachine
import PaperLib.Computability.Complexity.KarpReduction.Basic

/-!
# Moving the tapes between two formulations of P and NP

All four conversions are TM2 polynomial-time statements. Bounds on witness
length are carried across literally. We never import the open conjecture.
-/

open BitstringEncoding Computability ComplexityTheory


namespace Knowing.Blocks

abbrev raw := (id : Word → Word)
abbrev pair := encodeProdList raw raw
abbrev packed := (bitEncode : Word → Word)
abbrev paired := (bitEncode : Word × Word → Word)

section Helpers
variable {α β A B : Type} {ea : α → List A} {eb : β → List B}
variable {f g : α → ℕ}

theorem fstP [Finite A] [Finite B] :
    ComputableInPolyTime (encodeProdList ea eb) ea Prod.fst :=
  computableInPolyTime_fst ea eb

theorem sndP [Finite A] [Finite B] :
    ComputableInPolyTime (encodeProdList ea eb) eb Prod.snd :=
  computableInPolyTime_snd ea eb

theorem constP [Finite A] (b : β) : ComputableInPolyTime ea eb (fun _ => b) :=
  computableInPolyTime_const ea eb b

theorem addP (hf : ComputableInPolyTime ea unaryUnit f)
    (hg : ComputableInPolyTime ea unaryUnit g) :
    ComputableInPolyTime ea unaryUnit (fun x => f x + g x) :=
  (hf.prodMk hg).comp computableInPolyTime_add_unary

theorem mulP (hf : ComputableInPolyTime ea unaryUnit f)
    (hg : ComputableInPolyTime ea unaryUnit g) :
    ComputableInPolyTime ea unaryUnit (fun x => f x * g x) :=
  (hf.prodMk hg).comp computableInPolyTime_mul_unary

theorem subP (hf : ComputableInPolyTime ea unaryUnit f)
    (hg : ComputableInPolyTime ea unaryUnit g) :
    ComputableInPolyTime ea unaryUnit (fun x => f x - g x) :=
  (hf.prodMk hg).comp computableInPolyTime_sub_unary

theorem divP (hf : ComputableInPolyTime ea unaryUnit f)
    (hg : ComputableInPolyTime ea unaryUnit g) :
    ComputableInPolyTime ea unaryUnit (fun x => f x / g x) :=
  (hf.prodMk hg).comp computableInPolyTime_div_unary

theorem getP {w : α → Word} (hw : ComputableInPolyTime ea raw w)
    (hf : ComputableInPolyTime ea unaryUnit f) :
    ComputableInPolyTime ea encodeBool (fun x => (w x).getD (f x) false) :=
  (hw.prodMk hf).comp computableInPolyTime_list_getD

theorem appendP {u v : α → Word} (hu : ComputableInPolyTime ea raw u)
    (hv : ComputableInPolyTime ea raw v) :
    ComputableInPolyTime ea raw (fun x => u x ++ v x) :=
  (hu.prodMk hv).comp computableInPolyTime_list_append

theorem lengthP : ComputableInPolyTime raw unaryUnit List.length :=
  computableInPolyTime_length raw

private theorem expandP (block : Bool → Word) :
    ComputableInPolyTime raw raw (fun x => x.flatMap block) := by
  have h : ComputableInPolyTime (encodeProdList raw unaryUnit) raw
      (fun p => block (p.1.getD p.2 false)) := by
    refine (computableInPolyTime_list_getD.ite
      (constP (block true)) (constP (block false))).of_eq fun p => ?_
    cases p.1.getD p.2 false <;> simp
  refine (lengthP.build_flatMap_bool h).of_eq fun x => ?_
  simpa only [List.flatMap_map] using congrArg (fun l => l.flatMap block) (by_index x)

end Helpers

/-- The TM2 machine sees one word and writes a triple per bit. -/
theorem to_packed : ComputableInPolyTime raw packed id :=
  (expandP single).reencode (fun x => pack x)

theorem from_packed : ComputableInPolyTime packed raw id := by
  have h : ComputableInPolyTime raw raw unpack :=
    (divP lengthP (constP 3)).build_bool_list
      (getP fstP (addP (mulP (constP 3) sndP) (constP 1)))
  exact h.reencode fun x => (unpack_pack x).symm

theorem to_paired : ComputableInPolyTime pair paired id := by
  have h : ComputableInPolyTime pair raw paired := by
    refine (appendP (appendP (fstP.comp (expandP double)) (constP [false]))
      (sndP.comp (expandP single))).of_eq ?_
    rintro ⟨x, y⟩
    exact (pack_pair x y).symm
  obtain ⟨M⟩ := h
  exact ⟨{ M with outputsFun := fun p => M.outputsFun p }⟩

/-- The block boundary is found using a bounded search on the *encoded* tape. -/
def splitAt (s : Word) : ℕ :=
  ((List.range s.length).filter fun i =>
    (List.range (i + 1)).all fun k => s.getD (6 * k) false).length

theorem split_spec (x y : Word) : splitAt (paired (x, y)) = x.length := by
  let s := paired (x, y)
  let ok := fun i => (List.range (i + 1)).all fun k => s.getD (6 * k) false
  have bound : x.length < s.length := by
    dsimp [s, paired]
    rw [length_bitEncode_prod_bitstring]
    omega
  have valid (i : ℕ) : ok i = true ↔ i < x.length := by
    simp only [ok, List.all_eq_true, List.mem_range]
    constructor
    · intro h
      by_contra! bad
      exact Bool.false_ne_true ((separator x y).symm.trans (h x.length (by omega)))
    · exact fun hi k hk => (double_payload x y (i := k) (by omega)).1
  have e : ((List.range s.length).filter ok).toFinset = Finset.range x.length := by
    ext i
    simp only [List.mem_toFinset, List.mem_filter, List.mem_range, valid, Finset.mem_range]
    omega
  have eq := congrArg Finset.card e
  rwa [List.toFinset_card_of_nodup ((List.nodup_range).filter ok), Finset.card_range] at eq

theorem splitP : ComputableInPolyTime raw unaryUnit splitAt :=
  lengthP.count_lt ((addP sndP (constP 1)).forall_lt
    (getP (fstP.comp fstP) (mulP (constP 6) sndP)))

def left (s : Word) : Word :=
  (List.range (splitAt s)).map fun i => s.getD (6 * i + 3) false

def right (s : Word) : Word :=
  (List.range ((s.length - (6 * splitAt s + 1)) / 3)).map fun i =>
    s.getD (6 * splitAt s + 2 + 3 * i) false

theorem left_spec (x y : Word) : left (paired (x, y)) = x := by
  rw [left, split_spec]
  refine Eq.trans ?_ (by_index x)
  apply List.map_congr_left
  intro i hi
  exact (double_payload x y (List.mem_range.mp hi)).2

theorem right_spec (x y : Word) : right (paired (x, y)) = y := by
  simp only [right, split_spec, paired, length_bitEncode_prod_bitstring, right_payload]
  rw [show (6 * x.length + 3 * y.length + 1 - (6 * x.length + 1)) / 3 = y.length by omega]
  exact by_index y

theorem from_paired : ComputableInPolyTime paired pair id := by
  have l : ComputableInPolyTime raw raw left :=
    splitP.build_bool_list (getP fstP (addP (mulP (constP 6) sndP) (constP 3)))
  have r : ComputableInPolyTime raw raw right :=
    (divP (subP lengthP (addP (mulP (constP 6) splitP) (constP 1))) (constP 3)).build_bool_list
      (getP fstP (addP (addP (mulP (constP 6) (fstP.comp splitP)) (constP 2))
        (mulP (constP 3) sndP)))
  have l' : ComputableInPolyTime paired raw Prod.fst :=
    l.reencode fun ⟨x,y⟩ => (left_spec x y).symm
  have r' : ComputableInPolyTime paired raw Prod.snd :=
    r.reencode fun ⟨x,y⟩ => (right_spec x y).symm
  exact l'.prodMk r'

theorem verify_iff (R : Word × Word → Bool) :
    IsPolyTime R ↔ ComputableInPolyTime pair encodeBool R :=
  ⟨fun h => to_paired.comp (show ComputableInPolyTime paired encodeBool R from h),
   fun h => from_paired.comp h⟩

theorem decide_iff (d : DecisionProblem) :
    IsPolyTime d ↔ ComputableInPolyTime raw encodeBool d :=
  ⟨fun h => to_packed.comp (show ComputableInPolyTime packed encodeBool d from h),
   fun h => from_packed.comp h⟩

def language (d : DecisionProblem) : Set Word := {x | d x = true}

theorem p_iff (d : DecisionProblem) : d ∈ P ↔ InP raw (language d) := by
  constructor
  · exact fun hd => ⟨d, fun _ => .rfl, (decide_iff d).mp hd⟩
  · rintro ⟨f, spec, time⟩
    have eq : d = f := by
      funext x
      exact Bool.eq_iff_iff.mpr (spec x)
    exact (decide_iff d).mpr (eq.symm ▸ time)

theorem np_iff (d : DecisionProblem) : d ∈ NP ↔ InNP raw (language d) := by
  constructor
  · rintro ⟨p, R, time, ok⟩
    exact ⟨p, R, (verify_iff R).mp time, ok⟩
  · rintro ⟨p, R, time, ok⟩
    exact ⟨p, R, (verify_iff R).mpr time, ok⟩

theorem binary_classes :
    P = NP ↔ {L : Set Word | InP raw L} = {L : Set Word | InNP raw L} := by
  classical
  constructor
  · intro eq
    apply Set.ext
    intro L
    let f : DecisionProblem := fun x => decide (x ∈ L)
    have e : L = language f := Set.ext fun x => by simp [language, f]
    change InP raw L ↔ InNP raw L
    rw [e, ← p_iff, ← np_iff, eq]
  · intro eq
    apply Set.ext
    intro d
    rw [p_iff, np_iff]
    exact Set.ext_iff.mp eq _

end Knowing.Blocks
