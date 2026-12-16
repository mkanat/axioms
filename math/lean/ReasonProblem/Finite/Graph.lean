import ReasonProblem.Finite.Key

/-! Images, graphs and relations are single numeral descriptions.
A value need not be bounded by the input. -/
namespace ReasonProblem.Selection
open Current Quantity CollectionOrderSyntax Arithmetic
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def record (n a : Count) (f : Count → Count) :=
  Attach.recOn zero (fun i b => if member i a then insert (f i) b else b) n

theorem recorded_value (a : Count) (f : Count → Count) (u : Count) : ∀ n,
    member u (record n a f) = true ↔ ∃ i, i <ₙ n ∧ member i a = true ∧ u = f i := by
  apply Attach.every (fun n =>
    member u (record n a f) = true ↔ ∃ i, i <ₙ n ∧ member i a = true ∧ u = f i)
  · exact ⟨fun h => (not_lt_zero _ (smaller h)).elim,
      fun ⟨i,h,_⟩ => (not_lt_zero i h).elim⟩
  intro n ih
  have e : record (next n) a f =
      if member n a then insert (f n) (record n a f) else record n a f :=
    Attach.continue_at (P := fun _ => Count) _ _ n
  have step : member u (record (next n) a f) = true ↔
      (member n a = true ∧ u = f n) ∨ member u (record n a f) = true := by
    rw [e]
    cases member n a
    · exact ⟨.inr,fun h => h.resolve_left (fun q => Bool.false_ne_true q.1)⟩
    exact (inserted _ _ _).trans ⟨fun h => h.imp (fun k => ⟨rfl,k⟩) id,
      fun h => h.imp And.right id⟩
  apply step.trans
  constructor
  · rintro (h|h)
    · exact ⟨n,before _,h⟩
    obtain ⟨i,k,w⟩ := ih.mp h
    exact ⟨i,k.then_le (le_next _),w⟩
  rintro ⟨i,k,w⟩
  rcases (lt_next.mp k).cases with rfl|h
  · exact .inl w
  exact .inr (ih.mpr ⟨i,h,w⟩)

def image (a : Count) (f : Count → Count) := record a a f

theorem in_image (a : Count) (f : Count → Count) (u : Count) :
    member u (image a f) = true ↔ ∃ i, member i a = true ∧ u = f i :=
  (recorded_value _ _ _ _).trans ⟨fun ⟨i,_,h⟩ => ⟨i,h⟩,
    fun ⟨i,h,k⟩ => ⟨i,smaller h,h,k⟩⟩

def graph (a : Count) (f : Count → Count) := image a (fun i => key i (f i))
def relates (g x y : Count) := member (key x y) g

theorem in_graph (a : Count) (f : Count → Count) (u : Count) :
    member u (graph a f) = true ↔ ∃ x, member x a = true ∧ u = key x (f x) :=
  in_image _ _ _

theorem lookup (a : Count) (f : Count → Count) (x y : Count) :
    relates (graph a f) x y = true ↔ member x a = true ∧ y = f x := by
  apply (in_graph _ _ _).trans
  constructor
  · rintro ⟨i,h,k⟩
    obtain ⟨rfl,r⟩ := key_unique _ _ _ _ k
    exact ⟨h,r⟩
  exact fun ⟨h,k⟩ => ⟨x,h,congrArg (key x) k⟩

def read (g x : Count) := find g (relates g x)

theorem read_yes {g x : Count} (h : ∃ y, relates g x y = true) :
    relates g x (read g x) = true := by
  obtain ⟨y,k⟩ := h
  exact (found (relates g x) g ⟨y,(key_right y x).then_le (smaller k).le,k⟩).2

theorem read_graph (a : Count) (f : Count → Count) (x : Count) (h : member x a = true) :
    read (graph a f) x = f x :=
  ((lookup _ _ _ _).mp (read_yes ⟨f x,(lookup _ _ _ _).mpr ⟨h,rfl⟩⟩)).2

def table (a b : Count) (p : Count → Count → Bool) :=
  union (image a (fun i => image (restrict b (p i)) (key i)))

theorem rows (a b : Count) (p : Count → Count → Bool) (u : Count) :
    member u (table a b p) = true ↔
      ∃ x y, member x a = true ∧ member y b = true ∧ p x y = true ∧ u = key x y := by
  apply (in_union _ _).trans
  constructor
  · rintro ⟨r,h,k⟩
    obtain ⟨x,hx,rfl⟩ := (in_image _ _ _).mp h
    obtain ⟨y,hy,e⟩ := (in_image _ _ _).mp k
    obtain ⟨w,m⟩ := (restricted _ _ _).mp hy
    exact ⟨x,y,hx,w,m,e⟩
  rintro ⟨x,y,h,k,t,rfl⟩
  exact ⟨_,(in_image _ _ _).mpr ⟨x,h,rfl⟩,
    (in_image _ _ _).mpr ⟨y,(restricted _ _ _).mpr ⟨k,t⟩,rfl⟩⟩

theorem cell (a b : Count) (p : Count → Count → Bool) (x y : Count) :
    relates (table a b p) x y = true ↔
      member x a = true ∧ member y b = true ∧ p x y = true := by
  apply (rows _ _ _ _).trans
  constructor
  · rintro ⟨i,j,h,k,t,q⟩
    obtain ⟨rfl,rfl⟩ := key_unique _ _ _ _ q
    exact ⟨h,k,t⟩
  exact fun ⟨h,k,t⟩ => ⟨x,y,h,k,t,rfl⟩

def indices (g : Count) := select g (fun _ => true)

/-- Every well-formed relation has this description, with bounds supplied
by the name of the relation itself. -/
theorem from_table (g : Count) (ok : member zero g = false) :
    g = table (indices g) (indices g) (relates g) := by
  apply exact_answers
  intro u
  apply same_answer
  apply Iff.trans _ (rows _ _ _ _).symm
  constructor
  · intro h
    have e : u ≠ zero := fun t => Bool.false_ne_true (ok.symm.trans (t ▸ h))
    obtain ⟨x,y,rfl⟩ := nonzero_key u e
    exact ⟨x,y,(selected _ _ _).mpr ⟨(key_left y x).then_le (smaller h).le,rfl⟩,
      (selected _ _ _).mpr ⟨(key_right y x).then_le (smaller h).le,rfl⟩,h,rfl⟩
  rintro ⟨x,y,_,_,h,rfl⟩
  exact h

end ReasonProblem.Selection

namespace ReasonProblem.Instructions
open Current Quantity Selection CollectionOrderSyntax Script
variable {s : Kind} {m n r : Value s → Count} {f : Value s → Count → Count}
  {p : Value s → Count → Count → Bool}

abbrev Supplied (s : Kind) (f : Value s → Count → Count) :=
  Makes (.both s .num) (fun x => f x.1 x.2)

def mapValues (a : Makes s n) (c : Supplied s f) :
    Makes s (fun x => image (n x) (f x)) :=
  repeatFor (t := .num)
    (step := fun x i b => if member i (n x) then Selection.insert (f x i) b else b)
    a (value s zero) (conditional (inspect (index s .num) (a.extend _))
      (adjoin (c.after ((env s .num).withOther (index s .num))) (result s .num))
      (result s .num))

def tabulate (a : Makes s n) (c : Supplied s f) :
    Makes s (fun x => graph (n x) (f x)) :=
  mapValues (f := fun x i => key i (f x i)) a (couple (last s .num) c)

def related (g : Makes s r) (a : Makes s m) (b : Makes s n) :
    Asks s (fun x => relates (r x) (m x) (n x)) :=
  inspect (couple a b) g

def fetch (g : Makes s r) (a : Makes s m) :
    Makes s (fun x => read (r x) (m x)) :=
  search (p := fun x => relates (r x) (m x)) g
    (related (g.extend .num) (a.extend .num) (last s .num))

abbrev Query (s : Kind) (p : Value s → Count → Count → Bool) :=
  CheckedAt (.both s .num) (fun x => p x.1 x.2)

def relation (a : Makes s m) (b : Makes s n) (c : Query s p) :
    Makes s (fun x => table (m x) (n x) (p x)) :=
  unite (mapValues (f := fun x i => image (restrict (n x) (p x i)) (key i)) a
    (mapValues (s := .both s .num) (f := fun x => key x.2)
      (filter (s := .both s .num) (p := fun x => p x.1 x.2) (b.extend .num) c)
      (couple ((last s .num).extend .num) (last _ .num))))

def allIndices (a : Makes s n) : Makes s (fun x => indices (n x)) :=
  fromAnswers (p := fun _ _ => true) (givenAnswer _ true) a

end ReasonProblem.Instructions
