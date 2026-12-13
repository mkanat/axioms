import ReasonSpace.Core

namespace ReasonSpace
namespace System
variable {E D P : Type*} [LinearOrder D] [OrderBot D] (s : System E D)

/-- No dead end. A shortest pair of actual marks has an unoccupied joint
effect. This argument needs no real coordinates or metric representation. -/
theorem fresh [Finite P] [Nontrivial P] (p : P → E) (hp : Function.Injective p) :
    ∃ a b, a ≠ b ∧ s.j (p a) (p b) ∉ Set.range p := by
  obtain ⟨x,y,xy⟩ := exists_pair_ne P
  let pairs : Set (P × P) := {z | z.1 ≠ z.2}
  obtain ⟨⟨a,b⟩, ab, h⟩ := Set.exists_min_image pairs
    (fun z => s.d (p z.1) (p z.2)) (Set.toFinite pairs) ⟨(x,y),xy⟩
  have ne := hp.ne (show a ≠ b from ab)
  refine ⟨a,b,ab,?_⟩
  rintro ⟨c,hc⟩
  have ac : a ≠ c := by
    intro e
    exact s.left_ne ne (hc.symm.trans (congrArg p e.symm))
  have low : s.d (p a) (p b) ≤ s.d (p a) (p c) := h (a,c) ac
  rw [hc] at low
  exact (s.closer ne).not_ge low

def insert (p : P → E) (x : E) : Option P → E
  | none => x
  | some a => p a

theorem insert_inj {p : P → E} (hp : Function.Injective p) {x : E}
    (hx : x ∉ Set.range p) : Function.Injective (insert p x) := by
  rintro (_|a) (_|b) h
  · rfl
  · exact (hx ⟨b,h.symm⟩).elim
  · exact (hx ⟨a,h⟩).elim
  · exact congrArg some (hp h)

theorem unchanged (p : P → E) (x : E) (t : Term P) :
    (t.rename some).eval s.j (insert p x) = t.eval s.j p :=
  t.eval_rename some _ _

theorem continue_stage [Finite P] [Nontrivial P] (p : P → E) (hp : Function.Injective p) :
    ∃ q : Option P → E, Function.Injective q ∧
      (∃ a b, a ≠ b ∧ q none = s.j (p a) (p b)) ∧
      ∀ t : Term P, (t.rename some).eval s.j q = t.eval s.j p := by
  obtain ⟨a,b,ab,h⟩ := s.fresh p hp
  exact ⟨_,insert_inj hp h,⟨a,b,ab,rfl⟩,s.unchanged p _⟩

def Marks (P : Type*) : ℕ → Type _
  | 0 => P
  | n+1 => Option (Marks P n)

theorem indefinitely [Finite P] [Nontrivial P] (p : P → E) (hp : Function.Injective p)
    (n : ℕ) : ∃ q : Marks P n → E, Function.Injective q ∧
      ∃ i : P → Marks P n, ∀ t : Term P, (t.rename i).eval s.j q = t.eval s.j p := by
  have instances (k : ℕ) : Finite (Marks P k) ∧ Nontrivial (Marks P k) := by
    induction k with
    | zero => exact ⟨inferInstanceAs (Finite P), inferInstanceAs (Nontrivial P)⟩
    | succ k ih =>
      obtain ⟨f,g⟩ := ih
      rw [Marks]
      exact ⟨inferInstance, inferInstance⟩
  induction n with
  | zero => exact ⟨p,hp,id,fun t => t.eval_rename id _ _⟩
  | succ n ih =>
    obtain ⟨f,g⟩ := instances n
    rw [Marks]
    obtain ⟨q,hq,i,hi⟩ := ih
    obtain ⟨a,b,_,h⟩ := s.fresh q hq
    refine ⟨_,insert_inj hq h,some ∘ i,fun t => ?_⟩
    rw [Term.eval_rename, ← hi t, Term.eval_rename]
    rfl

/-- Restrict all five rules to a closed family of effects. -/
def restrict (U : Set E) (closed : ∀ {a b}, a ∈ U → b ∈ U → s.j a b ∈ U) :
    System U D where
  j a b := ⟨s.j a b,closed a.property b.property⟩
  idem _ := Subtype.ext (s.idem _)
  comm _ _ := Subtype.ext (s.comm _ _)
  medial _ _ _ _ := Subtype.ext (s.medial _ _ _ _)
  d a b := s.d a b
  same a b := (s.same a b).trans Subtype.ext_iff.symm
  symm _ _ := s.symm _ _
  third := by
    intro x y h
    have n := mt Subtype.ext h
    exact ⟨⟨_,closed x.property y.property⟩,
      mt (congrArg Subtype.val) (s.left_ne n), mt (congrArg Subtype.val) (s.right_ne n)⟩
  shrink := s.shrink
  bottom := s.bottom
  mono := s.mono
  smaller := fun h => s.smaller (mt Subtype.ext h)
  context := fun h k l => s.context (mt Subtype.ext h) (mt Subtype.ext k) (mt Subtype.ext l)
  agree := fun h i j k l m n o => s.agree (mt Subtype.ext h) (mt Subtype.ext i)
    (mt Subtype.ext j) (mt Subtype.ext k) (mt Subtype.ext l) (mt Subtype.ext m)
    (fun e => n (Subtype.ext e)) (fun e => o (Subtype.ext e))
  stable := by
    intro p x y h k
    obtain ⟨n,hn,hs⟩ := s.stable (mt Subtype.ext h) k
    refine ⟨n,hn,?_⟩
    let f : U → U := fun z => ⟨s.j z y, closed z.property y.property⟩
    have e : ∀ i : ℕ, (f^[i] p).val = (fun z => s.j z y)^[i] p.val := by
      intro i
      induction i with
      | zero => rfl
      | succ i ih =>
        rw [Function.iterate_succ_apply', Function.iterate_succ_apply']
        exact congrArg (fun z => s.j z y) ih
    rw [← e] at hs
    exact hs

def generated (p : P → E) : System (Set.range (Term.eval s.j p)) D :=
  s.restrict _ (by
    rintro _ _ ⟨t,rfl⟩ ⟨u,rfl⟩
    exact ⟨.joint t u,rfl⟩)

end System
end ReasonSpace
