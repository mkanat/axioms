import ReasonProblem.Diagrams.BindingBlocks

/-! Each set description has a fixed finite number of writing and predicate
slots. Another tuple can supply parameters. Blocks, including empty blocks, are
abbreviations for ordinary quantifiers. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

structure Tuple (I J N V : Type) where
  n : I → N
  p : J → V

abbrev Values (I J : Type) := Tuple I J Word Sign

variable {I J A B N V : Type}

def frontTuple : Tuple I J (I ⊕ N) (J ⊕ V) := ⟨.inl,.inl⟩

def Tuple.behind (x : Tuple I J N V) : Tuple I J (A ⊕ N) (B ⊕ V) :=
  ⟨fun i => .inr (x.n i),fun j => .inr (x.p j)⟩

def Tuple.reads (x : Tuple I J N V) (ρ : N → Word) (δ : V → Sign) (y : Values I J) :=
  (∀ i, ρ (x.n i) = y.n i) ∧ (∀ j, δ (x.p j) = y.p j)

variable {x : Tuple I J N V} {ρ : N → Word} {δ : V → Sign} {y : Values I J}

theorem Tuple.reads.behind (k : x.reads ρ δ y) (a : Values A B) :
    x.behind.reads (Sum.elim a.n ρ) (Sum.elim a.p δ) y := k

theorem readsFront (a : Values I J) (ρ : N → Word) (δ : V → Sign) :
    frontTuple.reads (Sum.elim a.n ρ) (Sum.elim a.p δ) a :=
  ⟨fun _ => rfl,fun _ => rfl⟩

def over (a : Block I) (b : Block J) (p : Sentence (I ⊕ N) (J ⊕ V)) : Sentence N V :=
  blockN a (blockP b p)

def someTuple (a : Block I) (b : Block J) (p : Sentence (I ⊕ N) (J ⊕ V)) :
    Sentence N V := negF (over a b (negF p))

theorem forAllTuples (a : Block I) (b : Block J) (p : Sentence (I ⊕ N) (J ⊕ V))
    (ρ : N → Word) (δ : V → Sign) : Means (over a b p) ρ δ ↔
      ∀ u : Values I J, Means p (Sum.elim u.n ρ) (Sum.elim u.p δ) := by
  apply (blockSigns a _ _ _).trans
  exact ⟨fun h u => (blockPredicates b p _ _).mp (h u.n) u.p,
    fun h n => (blockPredicates b p _ _).mpr fun t => h ⟨n,t⟩⟩

theorem forSomeTuple (em : Space.ClassicalCases) (a : Block I) (b : Block J)
    (p : Sentence (I ⊕ N) (J ⊕ V)) (ρ : N → Word) (δ : V → Sign) :
    Means (someTuple a b p) ρ δ ↔
      ∃ u : Values I J, Means p (Sum.elim u.n ρ) (Sum.elim u.p δ) := by
  apply (not_congr (forAllTuples a b (negF p) ρ δ)).trans
  exact ⟨fun h => (em _).resolve_right fun n => h fun u k => n ⟨u,k⟩,
    fun ⟨u,t⟩ k => k u t⟩

end Henkin

end ReasonProblem.Diagrams.Reflection
