import ReasonProblem.Higher.Approximate
import ReasonProblem.Higher.Classification

/-! A supplied table can support approximations to any continuous
function of the number represented by the input system. Even with a
table, exact cut decisions still have the previous affine obstruction. -/
namespace ReasonProblem.Higher
open Current Possibility Continuum Continuum.Order Evidence
noncomputable section

def ContinuousValue (f : Number → Number) :=
  ∀ x e, 0 < e → ∃ d, 0 < d ∧ ∀ y, |y-x| < d → |f y - f x| < e

theorem interval {d : Number} (hd : 0 < d) (x : Number) :
    ∃ a b, inside a b x ∧ ∀ y, inside a b y → |y-x| < d := by
  obtain ⟨a,p,q⟩ := exists_rat_btwn (sub_lt_self x hd)
  obtain ⟨b,r,t⟩ := exists_rat_btwn (lt_add_of_pos_right x hd)
  exact ⟨a,b,⟨q,r.le⟩,fun y h => abs_lt.mpr (by
    obtain ⟨y1,y2⟩ := h
    constructor <;> linarith)⟩

theorem responds {f : Number → Number} (h : ContinuousValue f) :
    Responds inspectAll (f ∘ number) := by
  intro s e he
  obtain ⟨d,hd,t⟩ := h (number s) e he
  obtain ⟨a,b,p,r⟩ := interval hd (number s)
  obtain ⟨l,m⟩ := observable_interval a b s p
  exact ⟨l,fun y g => t _ (r _ (m _ g))⟩

theorem continuous {f : Number → Number} (h : ContinuousValue f) :
    ∃ s : StabilitySearch.World, coded s ∧ StabilitySearch.premise s ∧
      answersNear (catalogue _) inspectAll (f ∘ number) (decode s) := by
  obtain ⟨t,k⟩ := (approximation (catalogue _) _ _).mpr (responds h)
  exact ⟨system t,⟨_,rfl⟩,initial_preference _,by rwa [recovered]⟩

theorem exact_affine {a b : Number} (h : a ≠ 0) :
    (∀ q, Possible (catalogue _) inspectAll (both (Above a b q ∘ number))) ↔
      ∃ r t : ℚ, 0 < r ∧ (r : Number) = a ∧ (t : Number) = b := by
  rw [← Continuum.classification h]
  exact forall_congr' fun _ => decision _ _ _

theorem reflection :
    (∃ t, answersNear (catalogue _) inspectAll (fun s => -number s) t) ∧
      ¬Possible (catalogue _) inspectAll (both (fun s => 0 < -number s)) := by
  constructor
  · refine (approximation _ _ _).mpr (responds (f := fun x => -x) ?_)
    intro x e he
    exact ⟨e,he,fun y t => by simpa only [neg_sub_neg,abs_sub_comm] using t⟩
  have h : (fun s => 0 < -number s) = (fun s => number s < 0) := by
    funext s
    simp
  rw [h,decision]
  exact reversed 0

end
end ReasonProblem.Higher
