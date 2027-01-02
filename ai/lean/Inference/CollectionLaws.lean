import Inference.Records
import Inference.Simplex
import Inference.PairMenu
import Inference.Examples
import ReasonSpace.Consequences.Decisions.Model

/-! Description bounds for axiom systems. Agreement only concerns the two
weak answers, even where a geometric proof preserves exact scores. -/

noncomputable section
namespace Inference.Collections
open ReasonSpace ReasonSpace.Paper ReasonSpace.Term
open Heights (Question squared)
open Consequences (Represents entry coordinates laws_of_coordinates)
open SignType (sign)

variable {I D F : Type} [Fintype I] [Fintype D] [Fintype F]
  {s t : Laws I} {p : D → I → ℝ} {v : F → I → ℝ}

/-- Reverse Agreement directly from Agreement and totality. Swap X and Y
for the opposite preference. A tie at A transfers both weak answers. -/
theorem reverse_agreement_laws (s : Laws I) {a c x y : W I}
    (hc : Ask c x y) (hm : Ask (pair a c) x y) :
    (s.favors a x y → s.r (pair a c) y x → s.favors c y x) ∧
    (s.tie a x y → (s.r (pair a c) x y ↔ s.r c x y) ∧
      (s.r (pair a c) y x ↔ s.r c y x)) := by
  have transfer {u v : W I} (h : Ask c u v) (g : Ask (pair a c) u v)
      (au : s.r a u v) (av : s.r a v u) : s.r (pair a c) u v ↔ s.r c u v := by
    refine ⟨fun m => ?_,fun cu => (s.agree au cu g).1⟩
    by_contra n
    have rev := g.rev
    rw [Paper.pair_comm] at rev
    exact (s.agree ((s.total h).resolve_left n) av rev).2 n (by rwa [Paper.pair_comm])
  constructor
  · intro pref m
    have n : ¬s.r c x y := fun cx => (s.agree pref.1 cx hm).2 pref.2 m
    exact ⟨(s.total hc).resolve_left n,n⟩
  · exact fun h => ⟨transfer hc hm h.1 h.2,transfer hc.rev hm.rev h.2 h.1⟩

theorem midpoint_preferences (s : Laws I) {a b c : I} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (s.favors (atom a) (atom b) (two a c) →
      s.favors (atom a) (atom b) (atom c) ∧ s.favors (atom b) (atom a) (atom c)) ∧
    (s.tie (atom a) (atom b) (two a c) →
      s.favors (atom a) (atom b) (atom c) ∧ s.r (atom b) (atom a) (atom c)) := by
  have r := s.model.represents
  obtain ⟨g,h⟩ := midpoint_questions ab ac bc
  rw [r.favors h,r.favors (ask_atoms ab ac bc),r.favors g,r.tie h,r.weak g]
  simp only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv]
  simpa only [mid,one_div] using And.intro (preferences (s.point a) (s.point b) (s.point c))
    (eliminate (s.point a) (s.point b) (s.point c) (r.1.ne ac))

theorem line_answers_laws (s : Laws I) (u : ℕ → I) (k : ℕ) (ne : u 1 ≠ u 0)
    (ties : ∀ i < k, s.tie (atom (u (i+1))) (two (u i) (u (i+2)))
      (pair (atom (u (i+1))) (two (u i) (u (i+2)))))
    (i j l : ℕ) (hi : i ≤ k+1) (hj : j ≤ k+1) (hl : l ≤ k+1)
    (ij : u i ≠ u j) (il : u i ≠ u l) (jl : u j ≠ u l) :
    s.r (atom (u i)) (atom (u j)) (atom (u l)) ↔ |(i : ℝ) - j| ≤ |(i : ℝ) - l| := by
  have r := s.model.represents
  rw [r.weak (ask_atoms ij il jl),mark_atom,mark_atom,mark_atom]
  apply line_answers (fun n => s.point (u n)) k (r.1.ne ne) _ i j l hi hj hl
  intro n hn
  simpa only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv,mid,one_div]
    using r.tie_of (ties n hn)

theorem nine_laws (s : Laws I) {a b c d : I} (ab : a ≠ b) (ac : a ≠ c) (ad : a ≠ d)
    (bc : b ≠ c) (bd : b ≠ d) (cd : c ≠ d)
    (first : s.favors (atom a) (two b c) (two a b))
    (second : s.favors (two c d) (atom b) (two a d)) :
    s.favors (atom a) (atom b) (atom d) ∧ s.favors (atom a) (atom c) (atom d) ∧
    s.favors (atom b) (atom a) (atom c) ∧ s.favors (atom c) (atom a) (atom b) ∧
    s.favors (atom c) (atom b) (atom d) ∧ s.favors (atom c) (atom a) (atom d) ∧
    s.favors (atom d) (atom b) (atom a) ∧ s.favors (atom d) (atom a) (atom c) ∧
    s.favors (atom d) (atom b) (atom c) := by
  have r := s.model.represents
  have f := (r.favors (s.domain first.1)).mp first
  have g := (r.favors (s.domain second.1)).mp second
  simp only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv] at f g
  have result := nine (s.point a) (s.point b) (s.point c) (s.point d)
    (by simpa only [mid,one_div] using f) (by simpa only [mid,one_div] using g)
  rw [r.favors (ask_atoms ab ad bd),r.favors (ask_atoms ac ad cd),
    r.favors (ask_atoms ab.symm bc ac),r.favors (ask_atoms ac.symm bc.symm ab),
    r.favors (ask_atoms bc.symm cd bd),r.favors (ask_atoms ac.symm cd ad),
    r.favors (ask_atoms bd.symm ad.symm ab.symm),r.favors (ask_atoms ad.symm cd.symm ac),
    r.favors (ask_atoms bd.symm cd.symm bc)]
  simpa only [mark_atom,dist_comm (s.point b) (s.point a),dist_comm (s.point c) (s.point a),
    dist_comm (s.point c) (s.point b),dist_comm (s.point d)] using result

def SameAnswer (s t : Laws I) (q : Question I) : Prop :=
  (s.answers q.judge q.left q.right ↔ t.answers q.judge q.left q.right) ∧
  (s.answers q.judge q.right q.left ↔ t.answers q.judge q.right q.left)

def DescribesIndividuals {k : ℕ} (s : Laws I) (qs : Fin k → Question I) : Prop :=
  ∀ t : Laws I, (∀ j, SameAnswer s t (qs j)) → ∀ a b c : I, a ≠ b → a ≠ c → b ≠ c →
    (s.r (atom a) (atom b) (atom c) ↔ t.r (atom a) (atom b) (atom c))

private theorem same_of_sign (hs : Represents s p) (ht : Represents t v) (q : Question I)
    (h : sign (Heights.score v q) = sign (Heights.score p q)) : SameAnswer s t q := by
  have a := (hs q _).mpr rfl
  have b := (ht q _).mpr h
  exact ⟨a.1.symm.trans b.1,a.2.symm.trans b.2⟩

private theorem weak (hs : Represents s p) {a b c : I} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    s.r (atom a) (atom b) (atom c) ↔ squared p (point a) (point b) ≤ squared p (point a) (point c) := by
  let q : Question I := ⟨point a,point b,point c,(permitted_iff ..).mpr (ask_atoms ab ac bc)⟩
  have h := ((hs q _).mpr rfl).1.symm
  simpa only [atom,entry,decide_eq_true_eq,ne_eq,sign_eq_one_iff,Heights.score,q,sub_pos,not_lt] using h

theorem nested_lower {k : ℕ} {qs : Fin k → Question I} (h : DescribesIndividuals s qs) :
    Fintype.card I - 2 ≤ k := by
  obtain ⟨D,_,p,inj,hs⟩ := coordinates s
  apply Heights.nested_lower p qs
  intro u keep a b c ab ac bc le
  obtain ⟨t,ht⟩ := laws_of_coordinates (Heights.distinct p u inj)
  have same := h t (fun j => same_of_sign hs ht _ (congrArg sign (keep j))) a b c ab ac bc
  exact (weak ht ab ac bc).mp (same.mp ((weak hs ab ac bc).mpr le))

theorem worst_case (I : Type) [Fintype I] :
    ∃ s : Laws I, (∀ a b c : I, a ≠ b → a ≠ c → b ≠ c → s.tie (atom a) (atom b) (atom c)) ∧
      ∀ (k : ℕ) (qs : Fin k → Question I), DescribesIndividuals s qs →
        (Fintype.card I).choose 2 - 1 ≤ k := by
  classical
  obtain ⟨base,inj,tied,lower⟩ := Simplex.worst_case I
  obtain ⟨s,hs⟩ := laws_of_coordinates inj
  have all (a b c : I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :=
    (weak hs ab ac bc).mpr (tied a b c ab ac bc).le
  refine ⟨s,fun a b c ab ac bc => ⟨all a b c ab ac bc,all a c b ac ab bc.symm⟩,?_⟩
  intro k qs h
  apply lower k qs
  intro v hv scale pos keep
  obtain ⟨t,ht⟩ := laws_of_coordinates hv
  have same (j) : SameAnswer s t (qs j) := by
    apply same_of_sign hs ht
    rw [keep,sign_mul,sign_pos pos,one_mul]
  have le (a b c : I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :=
    (weak ht ab ac bc).mp ((h t same a b c ab ac bc).mp (all a b c ab ac bc))
  exact fun a b c ab ac bc => le_antisymm (le a b c ab ac bc) (le a c b ac ab bc.symm)

/-- C, B and A witness Participation even in the case B = D. -/
theorem Test.ask (x : Test I) : Ask (two x.a x.c) (two x.b x.c) (two x.a x.d) := by
  refine { subject := two_valid .., first := two_valid .., second := two_valid ..,
           px := ?_, py := two_apart x.ac.symm x.cd _, xy := two_apart x.ac.symm x.cd _,
           reps := ⟨x.c,x.b,x.a,two_right_pos ..,two_left_pos ..,two_left_pos ..,
             x.bc.symm,x.ac.symm,x.ab.symm⟩ }
  unfold two
  rw [Paper.pair_comm (atom x.a)]
  exact two_apart x.ab x.ac _

def Test.question (x : Test I) : Question I :=
  ⟨joint (point x.a) (point x.c),joint (point x.b) (point x.c),joint (point x.a) (point x.d),
    (permitted_iff ..).mpr x.ask⟩

private theorem Test.same (x : Test I) (h : SameAnswer s t x.question) :
    Same (score s.point x) (score t.point x) (x.b,x.c) (x.a,x.d) := by
  change (s.r (two x.a x.c) (two x.b x.c) (two x.a x.d) ↔
          t.r (two x.a x.c) (two x.b x.c) (two x.a x.d)) ∧
         (s.r (two x.a x.c) (two x.a x.d) (two x.b x.c) ↔
          t.r (two x.a x.c) (two x.a x.d) (two x.b x.c)) at h
  rw [s.model.represents.weak x.ask,t.model.represents.weak x.ask,
    s.model.represents.weak x.ask.rev,t.model.represents.weak x.ask.rev] at h
  simpa only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv,Same,score,mid,one_div] using h

theorem simple_upper (s : Laws I) :
    ∃ (J : Finset (Finset I × Finset I)) (tests : J → Test I),
      J.card ≤ (Fintype.card I).choose 2 - 1 ∧
      ∀ t : Laws I, (∀ j, SameAnswer s t (tests j).question) →
        ∀ a b c d : I, a ≠ b → c ≠ d →
          (s.length a b ≤ s.length c d ↔ t.length a b ≤ t.length c d) := by
  classical
  obtain ⟨J,tests,bound,h⟩ := collection_upper s.point
  exact ⟨J,tests,bound,fun t same => h t.point (fun j => (tests j).same (same j))⟩

end Inference.Collections
