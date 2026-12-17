import ReasonProblem.Diagrams.PairedColumns

/-! The interpreted signs and their alphabet. Each distinct external literal
has a distinct internal reading. No surjectivity of the reading is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

abbrev Token (K : Carrier U) := {x : Obj U // x ∈ᵛ K.signs}

def alphabet (K : Carrier U) : Alphabet K.Token :=
  ⟨⟨empty,K.blank⟩,fun x y => ⟨K.bracket x.val y.val,joined x.property y.property⟩⟩

instance (K : Carrier U) : Raw.Build K.Token :=
  ⟨K.alphabet.blank,K.alphabet.join⟩

def literal (K : Carrier U) (a : Sign) := (K.alphabet.read a).val

theorem lit (K : Carrier U) (a : Sign) : K.literal a ∈ᵛ K.signs :=
  (K.alphabet.read a).property

theorem spell (K : Carrier U) (s : Sign) :
    Raw.spell s = K.alphabet.read s := by
  induction s with
  | tip => rfl
  | fork _ _ l r => exact congrArg₂ (Raw.Build.put (T := K.Token)) l r

theorem literalInj (K : Carrier U) (a b : Sign) (e : K.literal a ≈ᵛ K.literal b) :
    a = b := by
  induction a generalizing b with
  | tip =>
    cases b with
    | tip => rfl
    | fork b d => exact (K.apart (K.literal b) (K.literal d) e.symm).elim
  | fork a d l r =>
    cases b with
    | tip => exact (K.apart (K.literal a) (K.literal d) e).elim
    | fork p q =>
      obtain ⟨u,v⟩ := parts (K.lit a) (K.lit d) (K.lit p) (K.lit q) e
      exact congrArg₂ Sign.fork (l p u) (r q v)

def tag (K : Carrier U) (n : Sign) (t : Obj U) := K.bracket (K.literal n) t
def two (K : Carrier U) (n : Sign) (x y : Obj U) := K.tag n (K.bracket x y)

variable {x y a b : Obj U} {s t : Sign}

theorem tagged (n : Sign) (i : x ∈ᵛ K.signs) : K.tag n x ∈ᵛ K.signs :=
  joined (K.lit n) i

theorem twoIn (n : Sign) (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) :
    K.two n x y ∈ᵛ K.signs := tagged n (joined l r)

theorem tagParts (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs)
    (e : K.tag s x ≈ᵛ K.tag t y) : s = t ∧ x ≈ᵛ y :=
  have u := parts (K.lit s) l (K.lit t) r e
  ⟨K.literalInj _ _ u.1,u.2⟩

theorem twoParts (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs)
    (i : a ∈ᵛ K.signs) (j : b ∈ᵛ K.signs)
    (e : K.two s x y ≈ᵛ K.two t a b) : s = t ∧ x ≈ᵛ a ∧ y ≈ᵛ b :=
  have u := tagParts (s := s) (t := t) (joined l r) (joined i j) e
  ⟨u.1,parts l r i j u.2⟩

variable {C : Context U} {f g : C.X → Obj U}

theorem tagTerm (K : Carrier U) (n : Sign) (k : Term C f) :
    Term C (fun w => K.tag n (f w)) := K.bracketTerm (.param _) k

theorem twoTerm (K : Carrier U) (n : Sign) (l : Term C f) (r : Term C g) :
    Term C (fun w => K.two n (f w) (g w)) := K.tagTerm n (K.bracketTerm l r)

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
