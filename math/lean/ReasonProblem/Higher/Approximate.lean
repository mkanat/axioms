import ReasonProblem.Higher.Reports

/-! Which real-valued functions admit one table giving replies at
all requested accuracies? The criterion is stated in finite observations. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Possibility Evidence Continuum Continuum.Order
noncomputable section

variable {Q W : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)
    (f : W → Number)

def Responds :=
  ∀ x e, 0 < e → Local read (fun y => |f y - f x| < e) x

def answersNear (t : Replies) :=
  ∀ x n, (∃ q, Output (stored c read t x) n q) ∧
      ∀ q, Output (stored c read t x) n q → near (f x) n q

def certifies (a : Count) (x : W) :=
  ∃ n q, Loop.index n q = a ∧ near (f x) n q

theorem indexed (n : Count) (q : Request) (x : W) :
    certifies f (Loop.index n q) x ↔ near (f x) n q := by
  refine ⟨?_,fun h => ⟨_,_,rfl,h⟩⟩
  rintro ⟨m,p,e,h⟩
  obtain ⟨rfl,t⟩ := Selection.key_unique m _ n _ e
  exact Request.unique p q t ▸ h

theorem finite_near (h : Responds read f) (a : Count) : Observable read (certifies f a) := by
  rintro x ⟨n,q,rfl,k⟩
  have e := sub_pos.mpr k
  obtain ⟨l,t⟩ := h x _ e
  refine ⟨l,fun y m => (indexed f n q y).mpr ?_⟩
  have g := t y m
  dsimp only at g
  rw [abs_sub_comm (f y)] at g
  unfold near
  linarith [abs_sub_le (val q : Number) (f x) (f y)]

theorem table_for_near (h : Responds read f) :
    ∃ t, ∀ x n q, Output (stored c read t x) n q ↔ near (f x) n q := by
  obtain ⟨t,r⟩ := (represents c read (certifies f)).mpr (finite_near read f h)
  exact ⟨t,fun x n q => by rw [outputs,r,indexed]⟩

theorem from_outputs (offer : W → Count → Request → Prop)
    (exists_ : ∀ x n, ∃ q, offer x n q)
    (valid : ∀ x n q, offer x n q → near (f x) n q)
    (finite : ∀ n q, Observable read (fun x => offer x n q)) : Responds read f := by
  intro x e he
  obtain ⟨n,k⟩ := small (half_pos he)
  obtain ⟨q,a⟩ := exists_ x n
  obtain ⟨l,b⟩ := finite n q x a
  refine ⟨l,fun y t => ?_⟩
  have u := valid x n q a
  have v := valid y n q (b y t)
  unfold near at u v
  rw [abs_sub_comm _ (f y)] at v
  linarith [abs_sub_le (f y) (val q) (f x)]

theorem approximation :
    (∃ t, answersNear c read f t) ↔ Responds read f := by
  constructor
  · rintro ⟨t,h⟩
    refine from_outputs read f (fun x => Output (stored c read t x))
      (fun x n => (h x n).1) (fun x n => (h x n).2) ?_
    intro n q x m
    obtain ⟨j,k⟩ := (outputs _ _ _).mp m
    obtain ⟨l,p⟩ := finite_trial c read t (Loop.index n q) j
    exact ⟨l,fun y r => (outputs _ _ _).mpr ⟨j,(p x y r).symm.trans k⟩⟩
  intro e
  obtain ⟨t,r⟩ := table_for_near c read f e
  refine ⟨t,fun x n => ⟨?_,fun q => (r x n q).mp⟩⟩
  obtain ⟨q,g⟩ := can_approximate (f x) n
  exact ⟨q,(r x n q).mpr g⟩

end
end ReasonProblem.Higher
