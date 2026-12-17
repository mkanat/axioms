import ReasonProblem.Diagrams.IterationFormula

/-! An explicit chain from the natural numbers through their successive power
sets. This proof requires no case principle for arbitrary propositions. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax

variable {x y g a b : Value}

theorem omega_large : (old omega).large := by
  rintro ⟨n,p⟩
  obtain ⟨i,h,k,e⟩ := p (ordinal n) (ordinal_mem _)
  obtain ⟨j,_,rfl⟩ := (at_root _ _ _).mp k
  have eq : n = j := ordinal_unique (e.trans (copy (fun _ => True) ordinal j j))
  exact (Selection.key_left j j).not_le (eq ▸ h.le)

theorem old_part_large (a : Value) :
    a.large → ¬a.fresh → ∃ d : Name, ¬Bounded d ∧ Includes d a.body := by
  apply build (fun a => a.large → ¬a.fresh → ∃ d : Name, ¬Bounded d ∧ Includes d a.body) _ _ _ _ a
  · exact fun d h _ => ⟨d,h,fun _ => id⟩
  · exact fun _ _ _ h => h.elim
  · exact fun _ _ _ _ h => (h trivial).elim
  intro u v ih jh large plain
  rcases large with k|k
  · obtain ⟨d,p,q⟩ := ih k (fun e => plain (.inl e))
    exact ⟨d,p,fun z m => (in_merge _ _ _).mpr (.inl (q z m))⟩
  obtain ⟨d,p,q⟩ := jh k (fun e => plain (.inr e))
  exact ⟨d,p,fun z m => (in_merge _ _ _).mpr (.inr (q z m))⟩

theorem singleton_ordinal {x : Name} (h : pair x x ∈ᵈ omega) : x ≈ᵈ ordinal zero := by
  obtain ⟨i,t⟩ := (in_omega _).mp h
  rcases Arithmetic.split i with rfl|⟨j,rfl⟩
  · exact (empty_set _ ((t.trans ordinal_zero).right (mem_left _ _))).elim
  have k : ordinal zero ∈ᵈ ordinal (next j) := (order _ _).mpr (lt_next.mpr (first j))
  exact (singleton (t.symm.right k)).symm

theorem singleton_bound {d : Name}
    (h : ∀ x, x ∈ᵈ d → pair x x ∈ᵈ omega) (p : ¬Bounded d) : False := by
  have one : ∀ x, x ∈ᵈ d → x ≈ᵈ ordinal zero := fun x m => singleton_ordinal (h x m)
  apply p
  refine ⟨zero,fun x m => ?_⟩
  have e := one x m
  obtain ⟨i,k,t⟩ := m
  exact (p ⟨next i,fun y q => ⟨i,before _,k,(one _ q).trans (e.symm.trans t)⟩⟩).elim

theorem no_arg_below_omega (p : Subset x (old omega)) (q : Arg g x) : False := by
  have small := (in_old.mp (p g (arg_inside q (.refl _)))).1
  obtain ⟨d,t,k⟩ := old_part_large g (arg_data q).1 small
  refine singleton_bound (fun u m => ?_) t
  apply old_inside.mp
  apply p
  apply arg_inside q
  apply plain_sub id
  exact fun _ h => (singleton h).symm.left (k u m)

def ExactTarget (a : Value) := ∀ x, Subset x a → Sub x a

theorem omega_exact : ExactTarget (old omega) := by
  intro x p
  apply close
  exact ⟨fun _ m => p _ (direct_inside m),fun _ q => (no_arg_below_omega p q).elim⟩

theorem power_exact (h : a.large) : ExactTarget (power a h) := by
  intro x p
  apply close
  refine ⟨fun _ m => p _ (direct_inside m),?_⟩
  intro g k
  exact ⟨a,(arg_power h).mpr rfl,(power_iff h).mp (p g (arg_inside k (.refl _)))⟩

abbrev Stage := {a : Value // a.large ∧ ExactTarget a}

def advance (s : Stage) : Stage :=
  ⟨power s.val s.property.1,trivial,power_exact _⟩

def stages := Attach.iterate (X := Stage) ⟨old omega,omega_large,omega_exact⟩ advance
def level (i : Count) := (stages i).val

theorem begins : level zero = old omega := rfl

theorem successive_powers (i : Count) : PowerSet (level i) (level (next i)) :=
  fun x => (power_iff (stages i).property.1).trans
    ⟨fun h _ m => h.push m,(stages i).property.2 x⟩

theorem all_layers : ∀ i, Layer i (level (next i)) :=
  Attach.every (fun i => Layer i (level (next i))) (successive_powers zero)
    fun i h => ⟨level (next i),h,successive_powers (next i)⟩

theorem all_iterates (i : Count) : Iterate (old (ordinal i)) (level (next i)) :=
  (iterate_ordinal _ _).mpr (all_layers i)

theorem no_container (a : Value) : ∃ i, ¬Inside (level (next i)) a := by
  obtain ⟨n,h⟩ := height a
  exact ⟨n,fun m => layer_height (all_layers n) (descends (higher (le_next _) h) m)⟩

end ReasonProblem.Diagrams.Extended
