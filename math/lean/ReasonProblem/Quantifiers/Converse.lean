import ReasonProblem.Quantifiers.Consistent

/-! Both a property and its denial can be witnessed in this way
exactly when the property belongs to the initial countable closure. -/
namespace ReasonProblem.Quantifiers
open Possibility Separation

theorem separation {P Q : Replies → Prop} (p : Witness P) (q : Witness Q)
    (disjoint : ∀ x, P x → ¬Q x) : Apart P Q := by
  obtain ⟨O,o,f⟩ := p
  obtain ⟨V,v,g⟩ := q
  let a := take (fun _ => false) 0
  have empty (x : Replies) : fits a x := fun i => Fin.elim0 i
  by_contra bad
  have no : ¬Apart (From O a) (From V a) := by
    rintro ⟨B,h,r,s⟩
    apply bad
    refine ⟨B,h,fun x k => ?_,fun x k => ?_⟩
    · obtain ⟨y,t⟩ := (f x).mp k
      exact r x ⟨_,empty _,take_left x y,t⟩
    obtain ⟨y,t⟩ := (g x).mp k
    exact s x ⟨_,empty _,take_left x y,t⟩
  obtain ⟨x,y,e,h,k⟩ := simultaneous o v ⟨a,a,no⟩
  apply disjoint (left x)
  · exact (f _).mpr ⟨right x,by simpa using h⟩
  rw [e]
  exact (g _).mpr ⟨right y,by simpa using k⟩

theorem both_iff (P : Replies → Prop) :
    Built P ↔ Witness P ∧ Witness (fun x => ¬P x) := by
  refine ⟨both_sides,?_⟩
  rintro ⟨p,q⟩
  obtain ⟨B,g,u,v⟩ := separation p q (fun _ h no => no h)
  exact g.change fun x => ⟨fun k => not_not.mp (fun t => v x t k),u x⟩

variable {S X : Type} {d : S → Replies}

theorem exactly (a : Valid d) {c : X → Replies} (h : Built (fun p => ∃ x, c x = p))
    (P : X → Prop) : Generated c P ↔ Checks d c P ∧ Checks d c (fun x => ¬P x) := by
  refine ⟨certificates a,?_⟩
  rintro ⟨p,q⟩
  obtain ⟨U,u,e⟩ := (across a 1 c _).mp ((first a _ _).mpr p)
  obtain ⟨V,v,g⟩ := (across a 1 c _).mp ((first a _ _).mpr q)
  have k := (level_one _).mp (u.combine h).2
  have disjoint : ∀ y, (U y ∧ ∃ x, c x = y) → ¬V y := by
    rintro _ ⟨t,x,rfl⟩ w
    exact (g x).mpr w ((e x).mpr t)
  obtain ⟨B,b,r,s⟩ := separation k ((level_one _).mp v) disjoint
  refine (extension c P).mpr ⟨B,b,fun x => ?_⟩
  exact ⟨fun t => r _ ⟨(e x).mp t,x,rfl⟩,
    fun t => not_not.mp fun n => s _ ((g x).mp n) t⟩

theorem two_sides (a : Valid d) (P : S → Prop) :
    At d 0 d P ↔ At d 1 d P ∧ At d 1 d (fun s => ¬P s) := by
  rw [first a,first a]
  exact exactly a a.1 P

end ReasonProblem.Quantifiers
