import ReasonSpace.Foundations.Questions

/-! When do the eventual answers of lawful systems give a lawful system?
One fixed witness is needed for each pair in Separation and each strict
comparison in Stability. All the remaining laws pass to the answers. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Filter
variable {J : Type} [Fintype J] {s : ℕ → Laws J} {r : Weak J}

def Settles (s : ℕ → Laws J) (r : Weak J) :=
  ∀ a x y, ∀ᶠ n in atTop, (s n).r a x y ↔ r a x y

def Separates (r : Weak J) :=
  3 ≤ Fintype.card J → ∀ {i j : J}, i ≠ j → ¬ SameAnswers r (atom i) (atom j)

def Stable (r : Weak J) :=
  ∀ {a x y}, Ask a x y → ¬ r a y x →
  ∃ k, 0 < k ∧ Ask a x (mix a y k) ∧ ¬ r a (mix a y k) x

variable {a b x y : W J}

theorem Settles.truth (u : Settles s r) (t : r a x y) :
    ∀ᶠ n in atTop, (s n).r a x y :=
  (u a x y).mono fun _ e => e.mpr t

theorem Settles.sameness (u : Settles s r)
    (e : ∀ᶠ n in atTop, SameAnswers (s n).r a b) : SameAnswers r a b := by
  refine ⟨?_,?_,?_⟩ <;> intro x y g h
  · obtain ⟨n,f,v,w⟩ := (e.and ((u a x y).and (u b x y))).exists
    exact v.symm.trans ((f.1 x y g h).trans w)
  · obtain ⟨n,f,v,w⟩ := (e.and ((u x a y).and (u x b y))).exists
    exact v.symm.trans ((f.2.1 x y g h).trans w)
  obtain ⟨n,f,v,w⟩ := (e.and ((u x y a).and (u x y b))).exists
  exact v.symm.trans ((f.2.2 x y g h).trans w)

def Settles.law (u : Settles s r) (sep : Separates r) (st : Stable r) : Laws J where
  r := r
  domain := by
    intro a x y h
    obtain ⟨n,t⟩ := (u.truth h).exists
    exact (s n).domain t
  total := by
    intro a x y ok
    obtain ⟨n,f,g⟩ := ((u a x y).and (u a y x)).exists
    exact ((s n).total ok).imp f.mp g.mp
  trans := by
    intro a x y z h k ok
    obtain ⟨n,f,g,t⟩ := ((u.truth h).and ((u.truth k).and (u a x z))).exists
    exact t.mp ((s n).trans f g ok)
  agreement := by
    intro a b x y ne h k ok
    obtain ⟨n,f,g,t,v,w⟩ := ((u.truth h).and ((u.truth k).and
      ((u (pair a b) x y).and ((u a y x).and (u (pair a b) y x))))).exists
    obtain ⟨l,m⟩ := (s n).agreement ne f g ok
    exact ⟨t.mp l,fun j d => m (mt v.mp j) (w.mpr d)⟩
  separation := sep
  balance := by
    intro x y ok
    obtain ⟨n,f⟩ := (u (pair x y) x y).exists
    exact f.mp ((s n).balance ok)
  closer := by
    intro x y ok ne h
    apply ne
    apply u.sameness
    filter_upwards [u.truth h] with n k
    exact not_not.mp (fun no => (s n).closer ok no k)
  stable := st

theorem Settles.criterion (u : Settles s r) :
    (∃ t : Laws J, t.r = r) ↔ Separates r ∧ Stable r := by
  constructor
  · rintro ⟨t,rfl⟩
    exact ⟨t.separation,t.stable⟩
  exact fun ⟨h,k⟩ => ⟨u.law h k,rfl⟩

theorem Settles.eventual (u : Settles s r) :
    r a x y ↔ ∀ᶠ n in atTop, (s n).r a x y := by
  refine ⟨u.truth,fun h => ?_⟩
  obtain ⟨_,f,g⟩ := (h.and (u a x y)).exists
  exact g.mp f

theorem Settles.missing (u : Settles s r) :
    ¬r a x y ↔ ∀ᶠ n in atTop, ¬ (s n).r a x y := by
  constructor
  · exact fun h => (u a x y).mono fun _ e => mt e.mp h
  intro h m
  obtain ⟨_,f,g⟩ := (h.and (u.truth m)).exists
  exact f g

theorem Settles.stability (u : Settles s r) :
    Stable r ↔ ∀ {a x y}, Ask a x y → (∀ᶠ n in atTop, ¬(s n).r a y x) →
      ∃ k, 0 < k ∧ Ask a x (mix a y k) ∧ ∀ᶠ n in atTop, ¬(s n).r a (mix a y k) x := by
  simp only [← u.missing,Stable]

end ReasonProblem.Possibility
