import ReasonProblem.Diagrams.PowerByRules

/-! The full family of internal subsets can be presented by a rule exactly for
the finite and the universal inputs. Every other input fails for every complete
reading of names. A bounded separation of the universal family already fails.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Power

variable {read : Sign → Rule} {s : Sign} {r m : Rule}

theorem arbitrarySupport (r : Rule) (s : Sign)
    (h : Limited (fun t => ¬subsets r t) s) : r.Same Rule.always := by
  intro x
  refine ⟨fun _ => Rule.present _,?_⟩
  intro _
  cases r.reply x with
  | isTrue k => exact k
  | isFalse k =>
    let t : Rule := ⟨false,fork x (fork s tip)⟩
    have g : ¬subsets r t := fun z => k (z x (.here _ _))
    exact (fresh s (h t g s (.more _ (.here _ _)))).elim

theorem singletons (t s : Sign) (h : Limited (subsets ⟨true,t⟩) s) : False := by
  obtain ⟨a,b⟩ := outside t s
  have l : subsets ⟨true,t⟩ (Rule.just (join t s)) :=
    fun _ g => (Rule.only.mp g).symm ▸ a
  exact b (h _ l _ (.here _ _))

theorem necessary (h : Complete read) (k : Presents read m (subsets r)) :
    r.base = false ∨ r.Same Rule.always := by
  obtain ⟨b,t⟩ := m
  cases b with
  | false =>
    obtain ⟨a,u⟩ := r
    cases a with
    | false => exact .inl rfl
    | true => exact (singletons _ _ (inside k)).elim
  | true => exact .inr (arbitrarySupport _ _ (outsideSupport h k))

theorem classification (r : Rule) :
    (∃ m, Presents Rule.fromText m (subsets r)) ↔
      r.base = false ∨ r.Same Rule.always := by
  refine ⟨fun ⟨_,k⟩ => necessary texts k,?_⟩
  rintro (e|h)
  · obtain ⟨a,t⟩ := r
    change a = false at e
    cases e
    exact ⟨_,finite t⟩
  exact ⟨_,all texts h⟩

def except (x : Sign) : Rule := ⟨true,fork x tip⟩
def rejects (x : Sign) : Family := fun t => ¬t.Yes x

theorem rejectsIff (x : Sign) (t : Rule) : subsets (except x) t ↔ rejects x t :=
  ⟨fun k h => k x h (.here _ _),fun g _ h j => g ((alone.mp j) ▸ h)⟩

theorem noRemoval (h : Complete read) (x : Sign) :
    ¬∃ m, Presents read m (rejects x) := by
  rintro ⟨m,k⟩
  have g : Presents read m (subsets (except x)) := fun t => (rejectsIff x t).trans (k t)
  rcases necessary h g with u|u
  · exact (congrArg Rule.normally u).mp trivial
  exact (u x).mpr (Rule.present x) (.here _ _)

theorem recode (h : Complete read) (old : Sign → Rule) (s : Sign) :
    ∃ v, ∀ t : Rule, (∃ u, Listed s u ∧ t.Same (old u)) ↔
      ∃ i, Listed v i ∧ t.Same (read i) := by
  induction s with
  | tip =>
    exact ⟨tip,fun _ => ⟨fun ⟨_,k,_⟩ => (initially _ k).elim,
      fun ⟨_,k,_⟩ => (initially _ k).elim⟩⟩
  | fork a s _ k =>
    obtain ⟨i,g⟩ := h (old a)
    obtain ⟨v,w⟩ := k
    refine ⟨fork i v,fun t => ⟨?_,?_⟩⟩
    · rintro ⟨u,e,f⟩
      rcases listed.mp e with rfl|e
      · exact ⟨_,.here _ _,f.link g⟩
      obtain ⟨j,m,l⟩ := (w t).mp ⟨_,e,f⟩
      exact ⟨j,.more _ m,l⟩
    rintro ⟨u,e,f⟩
    rcases listed.mp e with rfl|e
    · exact ⟨_,.here _ _,f.link g.flip⟩
    obtain ⟨j,m,l⟩ := (w t).mpr ⟨_,e,f⟩
    exact ⟨j,.more _ m,l⟩

theorem anyReading (h : Complete read) (r : Rule) :
    (∃ m, Presents read m (subsets r)) ↔
      r.base = false ∨ r.Same Rule.always := by
  refine ⟨fun ⟨_,k⟩ => necessary h k,?_⟩
  rintro (e|g)
  · obtain ⟨a,t⟩ := r
    change a = false at e
    cases e
    obtain ⟨v,k⟩ := recode h Rule.fromText (parts t).changes
    exact ⟨⟨false,v⟩,fun r => (finite t r).trans (k r)⟩
  exact ⟨_,all h g⟩

end Power

end Patterns

end ReasonProblem.Diagrams.Reflection
