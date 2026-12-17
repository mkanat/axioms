import ReasonProblem.FiniteRecord.Comparison

/-! Keeping the given answers, including exact ties and the
distinctness of the individual marks, by weak rational inequalities. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical
noncomputable section
variable {I : Type} [Fintype I] {G H : Sq I}

theorem hold (G : Sq I) (f : Form I) :
    ∃ g : Form I, 0 ≤ g.val G ∧ ∀ H, 0 ≤ g.val H → (0 ≤ f.val G ↔ 0 ≤ f.val H) := by
  by_cases h : 0 ≤ f.val G
  · exact ⟨f,h,fun _ k => iff_of_true h k⟩
  obtain ⟨r,l,d⟩ := exists_rat_btwn (neg_pos.mpr (not_le.mp h))
  let g : Form I := ⟨f.neg.c-r,f.neg.w⟩
  have v (H) : g.val H = -f.val H - r := by
    rw [← Form.val_neg]
    simp only [g,Form.val,Rat.cast_sub]
    ring
  refine ⟨g,by rw [v]; linarith,fun H m => iff_of_false h ?_⟩
  rw [v] at m
  linarith

theorem keep (p : G.PosSemidef) (fs : List (Form I)) :
    ∃ H, H.PosSemidef ∧ Effective H ∧ ∀ f ∈ fs, (0 ≤ f.val G ↔ 0 ≤ f.val H) := by
  choose g yes same using hold G
  have a : Allowed (fs.map g) G := by
    refine ⟨p,fun u v => ?_⟩
    obtain ⟨f,_,rfl⟩ := List.mem_map.mp v
    exact yes f
  obtain ⟨H,b,c⟩ := exists_effective a
  exact ⟨H,b.1,c,fun f e => same f H (b.2 _ (List.mem_map_of_mem e))⟩

def gaps (i : I × I) := difference (atom i.1) (atom i.1) (atom i.2)
def forward (e : Entry I) := difference e.subject e.second e.first
def reverseForm (e : Entry I) := difference e.subject e.first e.second

theorem gap (i j : I) (G : Sq I) :
    (gaps (i,j)).val G = -quad G (atom i) (atom j) := by
  rw [gaps,difference_val G (atom_valid _) (atom_valid _) (atom_valid _)]
  simp [quad]

theorem preserve {l : List (Entry I)} (h : Certifies G l) :
    ∃ H, Certifies H l ∧ Effective H := by
  let ps := (Finset.univ : Finset (I × I)).toList
  obtain ⟨H,p,e,z⟩ := keep h.1 (ps.map gaps ++ l.map forward ++ l.map reverseForm)
  refine ⟨H,⟨p,fun i j ne => ?_,fun u v => ?_⟩,e⟩
  · have a := z (gaps (i,j)) (by simp [ps])
    rw [gap,gap,neg_nonneg,neg_nonneg] at a
    exact lt_of_not_ge (mt a.mpr (h.2.1 i j ne).not_ge)
  obtain ⟨m,n⟩ := h.2.2 u v
  have b := z (forward u) (List.mem_append.mpr (.inl
    (List.mem_append.mpr (.inr (List.mem_map_of_mem v)))))
  have c := z (reverseForm u) (List.mem_append.mpr (.inr (List.mem_map_of_mem v)))
  exact ⟨m.trans ((bit_iff G u.legal).trans (b.trans (bit_iff H u.legal).symm)),
    n.trans ((bit_iff G u.legal.rev).trans (c.trans (bit_iff H u.legal.rev).symm))⟩

def Answerable (s : Laws I) := ∃ G : Sq I, Effective G ∧ s.r = bits G

/-- Every consistent finite record admits one completion on which all
computably presented legal comparisons have computable answers. -/
theorem completion (l : List (Entry I)) (h : ∃ s : Laws I, Fits s.r l) :
    ∃ s : Laws I, Fits s.r l ∧ Answerable s := by
  obtain ⟨_,a⟩ := (certificate l).mp h
  obtain ⟨H,⟨p,d,u⟩,e⟩ := preserve a
  obtain ⟨v,rfl⟩ := ReasonSpace.vectors p
  have inj : Function.Injective v := by
    intro i j eq
    by_contra ne
    have t := d i j ne
    simp [gram_quad,eq] at t
  rw [gram_bits] at u
  exact ⟨ofDrawing v inj,u,_,e,(gram_bits _).symm⟩

end
end ReasonProblem.FiniteRecord
