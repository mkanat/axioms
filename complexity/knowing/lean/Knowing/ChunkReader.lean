import Knowing.Iteration

/-!
# A total reader for delimited arrays

The library gives fast indexed access on encoded arrays. Normalize
arbitrary input by completing one row. On a valid array this appends
one empty row, which we ignore.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

private def block (s : Word) (j : ℕ) : Word :=
  if s.getD (2*j) false then [true,s.getD (2*j+1) false] else [false,false]

private def clean (s : Word) :=
  (List.range (s.length/2)).flatMap (block s) ++ [false,false]

private theorem clean_cons (a b : Bool) (s : Word) :
    clean (a::b::s) = (if a then [true,b] else [false,false]) ++ clean s := by
  unfold clean
  rw [show (a::b::s).length / 2 = s.length/2+1 by simp; omega,
    List.range_succ_eq_map,List.flatMap_cons,List.flatMap_map,List.append_assoc]
  have eq : (fun i : ℕ => block (a::b::s) i.succ) = block s := by
    funext i
    simp only [block,Nat.mul_succ]
    rfl
  rw [eq]
  rfl

private def readFull : Word → List Word
  | a::b::s =>
    if a then ((b :: (readFull s).headD []) :: (readFull s).tail)
    else []::readFull s
  | _ => [[]]

private theorem nonempty (s : Word) : ∃ x l, readFull s = x::l := by
  cases s with
  | nil => exact ⟨[],[],rfl⟩
  | cons a s =>
    cases s with
    | nil => exact ⟨[],[],rfl⟩
    | cons b t => cases a <;> simp [readFull]

private theorem clean_eq : ∀ s, clean s = encodeBitChunks (readFull s)
  | a::b::s => by
    obtain ⟨x,l,h⟩ := nonempty s
    rw [clean_cons,clean_eq s,readFull,h]
    cases a <;> simp [encodeBitChunks_cons]
  | [] => rfl
  | [a] => by cases a <;> rfl

private theorem unpack (x : Word) (l : List Word) :
    readFull (encodeBitChunks (x::l)) = x :: readFull (encodeBitChunks l) := by
  induction x with
  | nil => simp [readFull]
  | cons b x ih =>
    rw [show encodeBitChunks ((b::x)::l) = true::b::encodeBitChunks (x::l) from rfl,
      readFull,ih]
    rfl

private theorem read_ok (s : List Word) :
    readFull (encodeBitChunks s) = s ++ [[]] := by
  induction s with
  | nil => rfl
  | cons x l ih => rw [unpack,ih,List.cons_append]

private theorem clean_fast : ComputableInPolyTime raw raw clean := by
  have b : ComputableInPolyTime stage raw (fun x => block x.1 x.2) := by
    let i := (mulP (constP 2) (sndP (ea:=raw) (eb:=unaryUnit)))
    exact (getP fstP i).ite (((constP true).prodMk
      ((getP fstP (addP i (constP 1))).comp computableInPolyTime_list_encodeBool_to_list)).comp
      computableInPolyTime_list_cons) (constP [false,false])
  exact appendP ((divP lengthP (constP 2)).build_flatMap_bool b) (constP [false,false])

private theorem reader : ComputableInPolyTime raw encodeBitChunks readFull :=
  clean_fast.reencode fun i => (clean_eq i).symm

variable {I : Type} {e : I → Word} {n : I → ℕ} {w : I → List Word}

theorem array_size (h : E e (fun x => encodeBitChunks (w x))) :
    E e (fun x => (w x).length) := by
  have l := (h.raw.map (reader.comp computableInPolyTime_bitChunks_length)).number
  refine (l.sub (fixed 1)).congr fun i => ?_
  simp [read_ok]

theorem read_array (h : E e (fun x => encodeBitChunks (w x))) (hn : E e n)
    (le : ∀ i, n i < (w i).length) :
    E e (fun i => (w i).getD (n i) []) := by
  refine ((h.raw.map reader).binary hn.nat computableInPolyTime_bitChunks_getD).word.congr ?_
  intro i
  simp only [read_ok]
  exact List.getD_append _ _ _ _ (le i)


/-- A polynomial decoder on arbitrary inputs, with an extra blank row. -/
theorem decoder :
    ∃ f : Word → List Word, ComputableInPolyTime raw encodeBitChunks f ∧
      ∀ q, f (encodeBitChunks q) = q ++ [[]] := ⟨_,reader,read_ok⟩

end Knowing.Fast
