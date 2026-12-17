import ReasonProblem.Diagrams.ReadingExpressions

/-! At the one fixed question it suffices to evaluate the closure formula and
the mark at the repeated input. This calculation involves no evaluation of an
arbitrary external proof in the interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def InAll (K : Carrier U) (b : Book) :=
  ∀ z, z ∈ᵛ power K.signs → Reflection.Closed K.alphabet b (K.member z) →
    K.literal (atSelf b) ∈ᵛ z

def antecedent (b : Book) : Sentence (Option Empty) (Option Empty) :=
  .imp ((b.change some).say none) (.bit none self)

variable {b : Book} {ρ δ z : Obj U}

theorem readAntecedent (h : K.InAll b) (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows)
    (t : z ∈ᵛ power K.signs) :
    K.holds (K.literal ((antecedent b).write (Ink.push Empty.elim) (Ink.push Empty.elim)))
      (K.addN ρ (K.literal (text (question b)))) (K.addP δ z) := by
  let n := Ink.push (Empty.elim : Empty → Sign)
  let a := K.alphabet.read (text (question b))
  let f := place (Empty.elim : Empty → K.Token) a
  let q := (b.change some).say (none : Option Empty)
  have c : K.Covers (K.addN ρ a.val) n f :=
    coversMore (n := Empty.elim) (f := Empty.elim) (fun k => k.elim) l a
  have i := bindIn l a.property
  have j := bindIn r t
  have d : pull (K.addP δ z) (K.literal (n none)) ≈ᵛ z := K.head t δ
  apply (holdsArrow i j (K.lit (q.write n n))
    (K.lit ((Sentence.bit none self).write n n))).mpr
  intro g
  have u := (closureFormula c i j none n d (b.change some)).mp g
  have w : Reflection.Closed K.alphabet b (K.member z) :=
    (b.changed K.alphabet (K.member z) (ρ := Empty.elim) (σ := f) (f := some)
      (fun k => k.elim)).mp u
  apply (markedBit c i j none n d self).mpr
  exact h z t w

theorem outputDenies (k : K.Output (K.literal (text (question b)))
    (K.literal (text (question b)))) : ¬K.InAll b := by
  intro h
  let n := Ink.push (Empty.elim : Empty → Sign)
  let p : Sentence (Option Empty) Empty := .allP (antecedent b)
  have l := K.nameHere
  have r := K.rowHere
  have i := bindIn l (K.lit (text (question b)))
  have g := (holdsArrow i r (K.lit (p.write n Empty.elim)) K.blank).mp (k _ _ l r)
  apply absurdAt i r
  apply g
  apply (holdsEvery i r (K.lit ((antecedent b).write n n))).mpr
  exact fun _ t => readAntecedent h l r t

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
