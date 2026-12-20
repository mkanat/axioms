import ReasonProblem.Possibility.Bounds
import ReasonProblem.LineTests

/-! Sharpness. The bound must be allowed to depend on the question,
even in one system. It cannot always be made uniform across systems,
even for a single question, even when all finite demands can be met. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Completions Filter

theorem no_constant {J : Type} [Fintype J] (N : 3 ≤ Fintype.card J) (s : Laws J) (n : ℕ) :
    ∃ q, ¬By s.r q n := by
  let _ : Nontrivial J := Fintype.one_lt_card_iff_nontrivial.mp (by omega)
  obtain ⟨i,j,ne⟩ := exists_pair_ne J
  obtain ⟨_,_,_,_,_,p,h⟩ := s.representation
  obtain ⟨t,g⟩ := exists_full (I := J)
  let d := dist (mark p (atom i)) (mark p (atom j))
  have pos : 0 < d := by simpa [d] using dist_pos.mpr (h.1.ne ne)
  have upper : share n ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  have lower : 0 < share n := by unfold share; positivity
  obtain ⟨x,hx,l,r⟩ := between_full g (atom_valid i) (atom_valid j) p
    (mul_nonneg (sub_nonneg.mpr upper) pos.le) (mul_lt_of_lt_one_left pos (by linarith))
  have ij : atom i ≠ atom j := fun e => ne (h.1 (by
    simpa only [mark_atom] using congrArg (mark p) e))
  have ok := (hx.ask N (atom_valid j) (atom_valid i) (apart j ne.symm (hx.pos i)).symm
    (apart i ne (hx.pos j)).symm ij.symm).turn.turn
  refine ⟨⟨_,_,_,ok⟩,fun b => ?_⟩
  obtain ⟨k,m,u,a,no⟩ := b (fun e => r.not_ge ((h.weak ok.rev).mp e))
  apply no
  apply (h.weak a.rev).mpr
  change dist (mark p (atom i)) (mark p (mix (atom i) (atom j) k)) ≤ _
  rw [distance_mix _ _ _ k]
  have le : share n ≤ share k := pow_le_pow_of_le_one (by norm_num) (by norm_num) u
  exact (mul_le_mul_of_nonneg_right (sub_le_sub_left le 1) pos.le).trans l.le

namespace Escaping
open StabilitySearch FirstSuccess Evidence

def demand (i : ℕ) (s : World) := premise s ∧ ¬wins (i+1) s
noncomputable def start : Question I := ⟨A,X,B,initial⟩

theorem finitely : Selection.Fits demand (fun _ => True) := by
  intro ds
  obtain ⟨s,h,g⟩ := no_finite_list (ds.map Nat.succ)
  exact ⟨s,trivial,fun i m => ⟨h,g (i+1) (List.mem_map.mpr ⟨i,m,rfl⟩) (by omega)⟩⟩

theorem never : ¬∃ s, ∀ i, demand i s := by
  rintro ⟨s,h⟩
  obtain ⟨i,k⟩ := stops ⟨s,(h 0).1⟩
  exact (h i).2 k

theorem early_fails : ¬Uniform premise := by
  intro h
  obtain ⟨n,m⟩ := h start
  obtain ⟨s,g,p⟩ := late n
  obtain ⟨k,pos,u,_,no⟩ := m s g g.2
  exact no (p k pos u).1

theorem finite_evidence (i : ℕ) : Observable answer (fun s => ¬demand i s) := by
  intro s h
  refine ⟨[start,ask i],fun t e u => h ?_⟩
  have a := e start (by simp)
  have b := e (ask i) (by simp)
  have v (q : Question I) (h : answer s q = answer t q) :
      s.favors q.p q.x q.y ↔ t.favors q.p q.x q.y :=
    and_congr (iff_of_eq (congrArg Prod.fst h)) (not_congr (iff_of_eq (congrArg Prod.snd h)))
  exact ⟨(v _ a).mpr u.1,mt (v _ b).mp u.2⟩

theorem no_allowance : ¬BoundedFit demand := mt (consistent_iff finite_evidence).mpr never

noncomputable def seq (n : ℕ) := (exampleAt n).val
def limit : Weak I := fun a x y => ∀ᶠ n in atTop, (seq n).r a x y

theorem settles : Settles seq limit := by
  intro a x y
  by_cases ok : Ask a x y
  · obtain ⟨v,g⟩ := LineTests.settles ⟨_,_,_,ok⟩
    have h : ∀ᶠ n in atTop, (seq n).r a x y = v.1 :=
      g.mono fun _ e => congrArg Prod.fst e
    filter_upwards [h] with n hn
    rw [hn]
    constructor
    · exact fun p => h.mono fun _ e => Eq.mpr e p
    intro p
    obtain ⟨m,t,k⟩ := (h.and p).exists
    exact Eq.mp t k
  filter_upwards with n
  refine iff_of_false (fun e => ok ((seq n).domain e)) ?_
  intro g
  obtain ⟨m,a⟩ := g.exists
  exact ok ((seq m).domain a)

theorem unstable : ¬Stable limit := by
  intro h
  obtain ⟨t,e⟩ := settles.complete_iff.mpr h
  have u : Settles seq t.r := by rw [e]; exact settles
  have g : premise t := by
    refine ⟨u.eventual.mpr (Eventually.of_forall fun n => (exampleAt n).property.1),?_⟩
    exact u.missing.mpr (Eventually.of_forall fun n => (exampleAt n).property.2)
  obtain ⟨i,b⟩ := stops ⟨t,g⟩
  have d : ∀ᶠ n in atTop, success (exampleAt n) i :=
    (u.truth b.1).and (u.missing.mp b.2)
  obtain ⟨n,k,gt⟩ := (d.and (eventually_gt_atTop i)).exists
  exact earlier (exampleAt n) i (by rw [exact_index]; exact gt) k

end Escaping
end ReasonProblem.Possibility
