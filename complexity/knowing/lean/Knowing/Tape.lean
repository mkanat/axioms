import Knowing.Conversion
import Knowing.Reader
import PaperLib.Computability.Complexity.BitChunkList

/-!
# Total recognition of binary inputs

A reader may be arbitrary off the printer's image. Acceptance checks
the entire tape by printing again. Both directions, including validation,
are machines in the complexity model.
-/

open Computability
namespace Knowing

open Blocks

structure Codec where
  print : ThreeSATInstance → Word
  read : Word → ThreeSATInstance
  roundtrip : ∀ f, read (print f) = f
  printP : ComputableInPolyTime encodeThreeSAT raw print
  readP : ComputableInPolyTime raw encodeThreeSAT read

namespace Codec
variable (c : Codec)

def valid (s : Word) := decide (c.print (c.read s) = s)

def parse (s : Word) : Option ThreeSATInstance := if c.valid s then some (c.read s) else none

theorem parse_iff (s : Word) (f : ThreeSATInstance) :
    c.parse s = some f ↔ c.print f = s := by
  constructor
  · intro h
    unfold parse valid at h
    split at h
    · rw [← Option.some.inj h]
      exact of_decide_eq_true (by assumption)
    · contradiction
  · rintro rfl
    simp [parse, valid, roundtrip]

theorem validP : ComputableInPolyTime raw encodeBool c.valid :=
  ((c.readP.comp c.printP).prodMk (computableInPolyTime_id raw)).comp
    computableInPolyTime_list_eq_bool

theorem valid_inP : InP raw {s | c.valid s = true} :=
  ⟨_, fun _ => Iff.rfl, c.validP⟩

theorem print_valid (f : ThreeSATInstance) : c.valid (c.print f) = true := by
  simp [valid, roundtrip]

end Codec

namespace Tape

abbrev index := encodeProdList raw unaryUnit

section
variable {A Γ : Type} {e : A → List Γ} {s : A → Word} {f g : A → ℕ}

theorem eqP (hf : ComputableInPolyTime e unaryUnit f) (hg : ComputableInPolyTime e unaryUnit g) :
    ComputableInPolyTime e encodeBool (fun x => decide (f x = g x)) :=
  (hf.prodMk hg).comp computableInPolyTime_eq_unary

theorem ltP (hf : ComputableInPolyTime e unaryUnit f) (hg : ComputableInPolyTime e unaryUnit g) :
    ComputableInPolyTime e encodeBool (fun x => decide (f x < g x)) :=
  (hf.prodMk hg).comp computableInPolyTime_lt_unary

theorem readP (hs : ComputableInPolyTime e raw s) (hf : ComputableInPolyTime e unaryUnit f) :
    ComputableInPolyTime e unaryUnit (fun x => nthUnaryToken (s x) (f x)) :=
  (hs.prodMk hf).comp computableInPolyTime_nthUnaryToken

theorem unaryP (hf : ComputableInPolyTime e unaryUnit f) :
    ComputableInPolyTime e raw (fun x => encodeUnaryNat (f x)) :=
  hf.comp computableInPolyTime_encodeUnaryNat

theorem signP [Finite Γ] {b : A → Bool} (hb : ComputableInPolyTime e encodeBool b) :
    ComputableInPolyTime e raw (fun x => encodeUnaryNat (cond (b x) 1 0)) := by
  refine (hb.ite (constP (encodeUnaryNat 1)) (constP (encodeUnaryNat 0))).of_eq fun x => ?_
  cases b x <;> rfl

end

theorem countP : ComputableInPolyTime raw unaryUnit count :=
  divP (subP (((computableInPolyTime_id raw).prodMk lengthP).comp
    computableInPolyTime_falseBefore) (constP 1)) (constP 6)

theorem tokenP (off : ℕ) :
    ComputableInPolyTime index unaryUnit (fun p => token p.1 p.2 off) :=
  readP fstP (addP (mulP (constP 6) sndP) (constP off))

theorem litP (off : ℕ) :
    ComputableInPolyTime index raw (fun p => cleanLit p.1 p.2 off) :=
  appendP (unaryP ((ltP (tokenP off) (readP fstP (constP 0))).ite (tokenP off) (constP 0)))
    (signP (eqP (tokenP (off + 1)) (constP 1)))

theorem cleanP : ComputableInPolyTime raw raw clean :=
  let n := readP (computableInPolyTime_id raw) (constP 0)
  (eqP n (constP 0)).ite (constP [false])
    (appendP (unaryP n) (countP.build_flatMap_bool (appendP (appendP (litP 1) (litP 3)) (litP 5))))

def formula : Codec where
  print := encodeThreeSAT
  read := candidate
  roundtrip := read_write
  printP := (computableInPolyTime_id raw).reencode (fun _ => rfl)
  readP := cleanP.reencode write_read

end Tape
end Knowing
