import ReasonProblem.Storage.Coverage

/-! Read both the proposed conclusion and the proposed proof from current
participants. The decision procedure for the supplied certificate is total
on this entire domain, even when one or both strings are meaningless. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Written Reading Script

def checkPair (goal proof : List Bool) :=
  match unpack goal with
  | some g => test g proof
  | none => false

variable {I : Type} [Fintype I] (s : Laws I) {a b c : I} {g u : W I}

def Reports (a b c : I) (g u : W I) (v : Bool) :=
  ∃ x y, Read s a b c g [] x ∧ Read s a b c u [] y ∧ checkPair x y = v

theorem total (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (hg : OnBoth a b g) (hu : OnBoth a b u) :
    ∃! v, Reports s a b c g u v := by
  obtain ⟨x,r,f⟩ := read_every s ab ac bc hg
  obtain ⟨y,t,k⟩ := read_every s ab ac bc hu
  refine ⟨_,⟨x,y,r,t,rfl⟩,?_⟩
  rintro _ ⟨z,w,p,q,rfl⟩
  rw [f z p,k w q]

variable {t : Kind} (p : Claim Closed Empty t)

def goal (a b : I) := store a b (write closed p)

theorem examines (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (w : List Bool) (answer : Bool) :
    Reports s a b c (weights (goal p a b)) (weights (spell a b w)) answer ↔
      test (write closed p) w = answer := by
  constructor
  · rintro ⟨x,y,g,u,rfl⟩
    obtain rfl := (read_iff s ab ac bc (pack (write closed p)) x).mp g
    obtain rfl := (read_iff s ab ac bc w y).mp u
    unfold checkPair
    rw [unpack_pack]
  intro h
  refine ⟨_,_,(read_iff s ab ac bc _ _).mpr rfl,(read_iff s ab ac bc _ _).mpr rfl,?_⟩
  unfold checkPair
  rw [unpack_pack]
  exact h

def proof {p : Claim Closed Empty t} (a b : I) (d : TheoremOf p) :=
  store a b (record closed d.discharge)

theorem present_proof (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (d : TheoremOf p) :
    Legal (goal p a b) ∧ Legal (proof a b d) ∧
    Reports s a b c (weights (goal p a b)) (weights (proof a b d)) true :=
  ⟨legal ab _,legal ab _,(examines s p ab ac bc _ _).mpr (accepts d)⟩

theorem exact_derivability (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (∃ u, OnBoth a b u ∧ Reports s a b c (weights (goal p a b)) u true) ↔
      Nonempty (TheoremOf p) := by
  constructor
  · rintro ⟨u,h,r⟩
    obtain ⟨w,rfl⟩ := (precisely ab).mp h
    exact (exact_proof p).mp ⟨_,(examines s p ab ac bc w true).mp r⟩
  rintro ⟨d⟩
  exact ⟨_,(precisely ab).mpr ⟨_,rfl⟩,(present_proof s p ab ac bc d).2.2⟩

theorem accepted_truth (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : OnBoth a b u)
    (r : Reports s a b c (weights (goal p a b)) u true) :
    Claim.trueAt noRoles absent p := by
  obtain ⟨d⟩ := (exact_derivability s p ab ac bc).mp ⟨_,h,r⟩
  exact proven d

end ReasonProblem.Inscription
