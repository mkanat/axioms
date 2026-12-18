import ReasonProblem.Diagrams.IdentificationsAndContributors

/-! A numbering uses one row. Repeated occurrences of the same individual get the
same number, and distinct listed individuals get different numbers. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space (point bracket)
open Grammar
namespace Labels

variable [Cases] {s i j x y z : Word} {f : Sign}

def Numbering (s : Word) (f : Sign) :=
  (∀ i, Listed s i → ∃ x, Number x ∧ Entry f i x) ∧
  (∀ i x y, Entry f i x → Entry f i y → Eqv x y) ∧
  (∀ i j x, Entry f i x → Entry f j x → Eqv i j)

def HasNumbers (s : Word) := ∃ f, Numbering s f

theorem numberings : Test HasNumbers := by
  intro C w m
  unfold HasNumbers Numbering
  apply Definable.someP Cases.em
  have a := Letter.latest C
  have x := Named.latest C.moreP
  have y := Named.latest C.moreP.moreN
  have z := Named.latest C.moreP.moreN.moreN
  have b := a.moreN.moreN.moreN
  apply Definable.and
  · apply Definable.allN
    apply (listName m.moreP.moreN x).imp
    apply Definable.someN Cases.em
    exact (numberName y).and (entryName a.moreN.moreN x.moreN y)
  apply Definable.and
  · apply Definable.allN
    apply Definable.allN
    apply Definable.allN
    exact (entryName b x.moreN.moreN y.moreN).imp
      ((entryName b x.moreN.moreN z).imp (y.moreN.eq z))
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  exact (entryName b x.moreN.moreN z).imp
    ((entryName b y.moreN z).imp (x.moreN.moreN.eq y.moreN))

omit [Cases] in
theorem adjust (h : Entry f i x) (l : Eqv i j) (r : Eqv x y) : Entry f j y :=
  ((l.pair r).respects f).mp h

theorem empty : HasNumbers blank := by
  have t : Link (fun _ _ => False) := fun _ _ => .bottom _
  obtain ⟨f,k⟩ := t.table
  exact ⟨f,fun i h => (initially i h).elim,
    fun _ _ _ h => ((k _ _).mp h).elim,fun _ _ _ h => ((k _ _).mp h).elim⟩

end Labels
end

/-! When a name is put at the head of the stock, give it zero and increase every
other number by one. This also handles a name already present. -/
section
open Space (point bracket)
open Grammar
namespace Labels

variable [Cases] {s i j x y z : Word} {f : Sign}

def Added (f : Sign) (j i x : Word) :=
  (Eqv j i ∧ Eqv x blank) ∨ (¬Eqv j i ∧ ∃ y, Entry f i y ∧ Eqv x (tick y))

theorem newTable (f : Sign) (j : Word) : Link (Added f j) := by
  intro C i x p q
  unfold Added
  have l := (Named.given j).eq p
  apply (l.and (q.eq (.given blank))).or Cases.em
  apply l.not.and
  apply Definable.someN Cases.em
  exact (entryName (.given f) p.moreN (.latest _)).and (q.moreN.eq (tickName (.latest _)))

theorem numbered {g : Sign} (j : Word) (a : Numbering s f)
    (e : ∀ i x, Entry g i x ↔ Added f j i x) : Numbering (.pair j s) g := by
  obtain ⟨h,u,v⟩ := a
  refine ⟨?_,?_,?_⟩
  · intro i l
    rcases Cases.em (Eqv j i) with t|t
    · exact ⟨_,start,(e _ _).mpr (.inl ⟨t,.self _⟩)⟩
    obtain ⟨x,m,k⟩ := h i ((tailOfList l).resolve_left t)
    exact ⟨_,m.step,(e _ _).mpr (.inr ⟨t,x,k,.self _⟩)⟩
  · intro i x y l r
    rcases (e _ _).mp l with ⟨a,b⟩|⟨a,w,c,d⟩ <;>
      rcases (e _ _).mp r with ⟨t,k⟩|⟨t,z,p,q⟩
    · exact b.trans k.symm
    · exact (t a).elim
    · exact (a t).elim
    exact d.trans (((u _ _ _ c p).pairRight blank).trans q.symm)
  intro i k x l r
  rcases (e _ _).mp l with ⟨a,b⟩|⟨_,w,c,d⟩ <;>
    rcases (e _ _).mp r with ⟨t,m⟩|⟨_,z,p,q⟩
  · exact a.symm.trans t
  · exact (Eqv.separate _ _ (q.symm.trans b)).elim
  · exact (Eqv.separate _ _ (d.symm.trans m)).elim
  exact v _ _ _ (adjust c (.self _) (d.symm.trans q).parts.2) p

theorem add (j : Word) (a : HasNumbers s) : HasNumbers (.pair j s) := by
  obtain ⟨f,h⟩ := a
  obtain ⟨g,e⟩ := Link.table (newTable f j)
  exact ⟨g,numbered j h e⟩

theorem available (s : Word) : HasNumbers s :=
  FormulaOn.induction Cases.em (R := HasNumbers) (numberings (.latest _)) empty
    (fun j _ _ h => add j h) s

end Labels
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
