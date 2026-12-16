import ReasonProblem.Rewriting.Induction

/-! Read just one path to B to bound the search. Testing a numeral
checks every proposed pairing and uses only regrouping on the writing. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

theorem bound (ab : a ≠ b) :
    ∀ d k, Shows b (useAt a b k) (Formation.value d) → k ≤ₙ d := by
  apply Attach.every
  · intro k h
    rcases Arithmetic.split k with rfl|⟨j,rfl⟩
    · exact first _
    exact (cannot (u := point a) (v := useAt a b j) h ab).elim
  intro d ih k h
  rcases Arithmetic.split k with rfl|⟨j,rfl⟩
  · exact first _
  exact (ih j (down (n := d) (u := point a) h ab)).raise

def seek (test : Count → Bool) :=
  Attach.recOn (if test zero then some zero else Option.none)
    (fun k prior => if test (next k) then some (next k) else prior)

theorem more (test : Count → Bool) (k : Count) :
    seek test (next k) = if test (next k) then some (next k) else seek test k :=
  Attach.continue_at (P := fun _ => Option Count) _ _ k

theorem result (test : Count → Bool) :
    ∀ k m, seek test k = some m → test m = true := by
  apply Attach.every
  · intro m e
    change (if test zero then some zero else Option.none) = _ at e
    split at e
    · exact Option.some.inj e ▸ (show test zero = true from ‹_›)
    exact (Bool.false_ne_true (congrArg Option.isSome e)).elim
  intro k ih m e
  rw [more] at e
  split at e
  · exact Option.some.inj e ▸ (show test (next k) = true from ‹_›)
  exact ih _ e

theorem finds (test : Count → Bool) (m : Count) (ok : test m = true)
    (unique : ∀ x, test x = true → x = m) : ∀ k, m ≤ₙ k → seek test k = some m := by
  apply Attach.every
  · intro h
    obtain rfl := zero_iff h
    change (if test zero then some zero else Option.none) = _
    exact ite_eq_left ok
  intro k ih l
  rw [more]
  split
  · exact congrArg some (unique _ ‹_›)
  rcases l.cases with rfl|u
  · contradiction
  exact ih (lt_next.mp u)

variable [DecidableEq I]

def contains (b : I) (t : Term I) := scan (fun i => decide (i = b)) t

theorem contains_iff (b : I) (t : Term I) : contains b t = true ↔ Occurs b t := by
  apply (scan_iff _ _).trans
  exact ⟨fun ⟨i,h,g⟩ => (show i = b from of_decide_eq_true g) ▸ h,
    fun h => ⟨_,h,decide_eq_true rfl⟩⟩

def depth (b : I) : Term I → Count
  | .point _ => zero
  | .joint l r => next (if contains b l then depth b l else depth b r)

theorem citation (h : Occurs b t) : Shows b t (Formation.value (depth b t)) := by
  induction t with
  | point => exact .inl ⟨h,Ratio.refl _⟩
  | joint l r a c =>
    rw [depth]
    by_cases g : contains b l = true
    · rw [ite_eq_left g]
      exact ((a ((contains_iff b l).mp g)).join (Shows.zero_bound b r)).relax
        (Formation.swap _ _).1
    rw [ite_eq_right g]
    exact (Shows.zero_bound b l).join (c (h.resolve_left (mt (contains_iff _ _).mpr g)))

theorem limit (ab : a ≠ b) (e : Regroup t (useAt a b n)) : n ≤ₙ depth b t :=
  bound ab _ _ ((Shows.respects e).mp (citation ((path e b).mpr (present a b n))))

def accepts (a b : I) (t : Term I) :=
  if legal t then seek (fun n => equivalent t (useAt a b n)) (depth b t)
  else Option.none

theorem accepts_iff (ab : a ≠ b) (t : Term I) (m : Count) :
    accepts a b t = some m ↔ Legal t ∧ Regroup t (useAt a b m) := by
  unfold accepts
  by_cases e : legal t = true
  · rw [ite_eq_left e]
    refine ⟨fun h => ⟨(legal_iff _).mp e,(equivalent_iff _ _).mp (result _ _ _ h)⟩,?_⟩
    rintro ⟨_,g⟩
    exact finds (fun n => equivalent t (useAt a b n)) m ((equivalent_iff _ _).mpr g)
      (fun i h => (Formation.exact ab i m).mp (((equivalent_iff _ _).mp h).symm.trans g))
      _ (limit ab g)
  rw [ite_eq_right e]
  exact ⟨fun h => (Bool.false_ne_true (congrArg Option.isSome h)).elim,
    fun h => (e ((legal_iff _).mpr h.1)).elim⟩

theorem rejects_iff (ab : a ≠ b) (t : Term I) :
    accepts a b t = Option.none ↔ ¬Admits a b t := by
  constructor
  · rintro h ⟨g,n,e⟩
    have f := h.symm.trans ((accepts_iff ab t n).mpr ⟨g,e⟩)
    exact Bool.false_ne_true (congrArg Option.isSome f)
  intro h
  cases e : accepts a b t with
  | none => rfl
  | some k =>
    obtain ⟨g,v⟩ := (accepts_iff ab _ _).mp e
    exact (h ⟨g,k,v⟩).elim

end ReasonProblem.Rewriting
