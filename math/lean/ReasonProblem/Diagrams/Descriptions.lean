import ReasonProblem.Diagrams.Sequence

/-! The two logical indices track a nonempty extra list and the syntactic
condition for an infinite description. Neither index requires a decision
procedure. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq

def merge (a b : Name) := union (pair a b)

theorem in_merge (a b x : Name) : x ∈ᵈ merge a b ↔ x ∈ᵈ a ∨ x ∈ᵈ b := by
  apply (in_union _ _).trans
  constructor
  · rintro ⟨s,h,m⟩
    exact ((pairing _ _ _).mp h).imp (fun e => e.right m) (fun e => e.right m)
  rintro (k|k)
  · exact ⟨a,(pairing _ _ _).mpr (.inl (.refl _)),k⟩
  exact ⟨b,(pairing _ _ _).mpr (.inr (.refl _)),k⟩

inductive Writing : Prop → Prop → Type where
  | old (a : Name) : Writing False (¬Bounded a)
  | entry {p q} (s : Writing p q) (h : p) : Writing True False
  | power {p q} (s : Writing p q) (h : q) : Writing True True
  | combine {p q r s} (u : Writing p q) (v : Writing r s) : Writing (p ∨ r) (q ∨ s)

structure Value where
  fresh : Prop
  large : Prop
  text : Writing fresh large

def old (a : Name) : Value := ⟨_,_,.old a⟩
def entry (x : Value) (h : x.fresh) : Value := ⟨_,_,.entry x.text h⟩
def power (x : Value) (h : x.large) : Value := ⟨_,_,.power x.text h⟩
def combine (x y : Value) : Value := ⟨_,_,.combine x.text y.text⟩

theorem build (P : Value → Prop)
    (leaf : ∀ a, P (old a))
    (one : ∀ x h, P x → P (entry x h))
    (all : ∀ x h, P x → P (power x h))
    (both : ∀ x y, P x → P y → P (combine x y)) (x : Value) : P x := by
  obtain ⟨p,q,t⟩ := x
  induction t with
  | old a => exact leaf a
  | entry u h ih => exact one ⟨_,_,u⟩ h ih
  | power u h ih => exact all ⟨_,_,u⟩ h ih
  | combine u v ih jh => exact both ⟨_,_,u⟩ ⟨_,_,v⟩ ih jh

def Writing.body : {p q : Prop} → Writing p q → Name
  | _,_,.old a => a
  | _,_,.entry _ _ => empty
  | _,_,.power _ _ => empty
  | _,_,.combine a b => merge a.body b.body

def Writing.entries : {p q : Prop} → Writing p q → List Value
  | _,_,.old _ => []
  | _,_,.entry s _ => [⟨_,_,s⟩]
  | _,_,.power _ _ => []
  | _,_,.combine a b => append a.entries b.entries

def Writing.arguments : {p q : Prop} → Writing p q → List Value
  | _,_,.old _ => []
  | _,_,.entry _ _ => []
  | _,_,.power s _ => [⟨_,_,s⟩]
  | _,_,.combine a b => append a.arguments b.arguments

def Value.body (x : Value) := x.text.body
def Value.entries (x : Value) := x.text.entries
def Value.arguments (x : Value) := x.text.arguments

def Point (u y : Value) := Has u y.entries
def Arg (g y : Value) := Has g y.arguments

variable {x y u g : Value}

theorem point_combine : Point u (combine x y) ↔ Point u x ∨ Point u y := join _ _ _
theorem arg_combine : Arg g (combine x y) ↔ Arg g x ∨ Arg g y := join _ _ _

theorem point_entry (h : x.fresh) : Point u (entry x h) ↔ u = x := single
theorem arg_power (h : x.large) : Arg g (power x h) ↔ g = x := single

theorem below (P : Value → Prop)
    (step : ∀ y, (∀ x, Point x y → P x) → (∀ g, Arg g y → P g) → P y) :
    ∀ y, P y := by
  let S := fun y => (∀ x, Point x y → P x) ∧ ∀ g, Arg g y → P g
  have h : ∀ y, S y := by
    apply build S
    · exact fun _ => ⟨fun _ h => h.elim,fun _ h => h.elim⟩
    · intro x a ih
      exact ⟨fun u h => ((point_entry a).mp h).symm ▸ step x ih.1 ih.2,fun _ h => h.elim⟩
    · intro x a ih
      exact ⟨fun _ h => h.elim,fun u h => ((arg_power a).mp h).symm ▸ step x ih.1 ih.2⟩
    intro x y ih jh
    exact ⟨fun u p => (point_combine.mp p).elim (ih.1 u) (jh.1 u),
      fun u p => (arg_combine.mp p).elim (ih.2 u) (jh.2 u)⟩
  exact fun y => step y (h y).1 (h y).2

theorem point_data : Point u y → u.fresh ∧ y.fresh := by
  apply build (fun y => Point u y → u.fresh ∧ y.fresh)
  · exact fun _ h => h.elim
  · exact fun _ h _ p => ⟨((point_entry h).mp p).symm ▸ h,trivial⟩
  · exact fun _ _ _ h => h.elim
  intro x y ih jh h
  exact (point_combine.mp h).elim
    (fun p => ⟨(ih p).1,.inl (ih p).2⟩) (fun p => ⟨(jh p).1,.inr (jh p).2⟩)

theorem arg_data : Arg g y → g.large ∧ y.fresh ∧ y.large := by
  apply build (fun y => Arg g y → g.large ∧ y.fresh ∧ y.large)
  · exact fun _ h => h.elim
  · exact fun _ _ _ h => h.elim
  · exact fun _ h _ p => ⟨((arg_power h).mp p).symm ▸ h,trivial,trivial⟩
  intro x y ih jh h
  exact (arg_combine.mp h).elim
    (fun p => ⟨(ih p).1,.inl (ih p).2.1,.inl (ih p).2.2⟩)
    (fun p => ⟨(jh p).1,.inr (jh p).2.1,.inr (jh p).2.2⟩)

theorem fresh_parts : y.fresh → (∃ x, Point x y) ∨ ∃ g, Arg g y := by
  apply build (fun y => y.fresh → (∃ x, Point x y) ∨ ∃ g, Arg g y)
  · exact fun _ h => h.elim
  · exact fun x h _ _ => .inl ⟨x,(point_entry h).mpr rfl⟩
  · exact fun x h _ _ => .inr ⟨x,(arg_power h).mpr rfl⟩
  intro x y ih jh h
  rcases h with p|q
  · exact (ih p).imp (fun ⟨z,a⟩ => ⟨z,point_combine.mpr (.inl a)⟩)
      (fun ⟨z,a⟩ => ⟨z,arg_combine.mpr (.inl a)⟩)
  exact (jh q).imp (fun ⟨z,a⟩ => ⟨z,point_combine.mpr (.inr a)⟩)
    (fun ⟨z,a⟩ => ⟨z,arg_combine.mpr (.inr a)⟩)

theorem fresh_split (y : Value) : y.fresh ∨ ¬y.fresh := by
  apply build (fun x => x.fresh ∨ ¬x.fresh) _ _ _ _ y
  · exact fun _ => .inr id
  · exact fun _ _ _ => .inl trivial
  · exact fun _ _ _ => .inl trivial
  intro x y hx hy
  rcases hx with h|h
  · exact .inl (.inl h)
  exact hy.imp Or.inr (fun k e => e.elim h k)

end ReasonProblem.Diagrams.Extended
