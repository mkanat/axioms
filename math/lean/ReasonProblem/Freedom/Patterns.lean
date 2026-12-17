import ReasonProblem.Freedom.Nested
import ReasonProblem.Current

/-! One fixed finite instruction for every requested position.
The proof chooses the initial expressions once for a given family. -/
namespace ReasonProblem.Freedom
open ReasonSpace ReasonSpace.Paper Classical Possibility Reader
noncomputable section
variable {J K : Type} [Fintype J] {C : Laws J → Prop}
  {d : Triple J} {w : PairOf J} {u : Span} {p : Path C}

def permitted (d : Triple J) (t : Term J) :=
  Legal t ∧ Read.Uses d.a d.b t ∧ Ask (atom d.a) (atom d.x) (weights t)

def ask (d : Triple J) (s : Laws J) (t : Term J) :=
  if s.r (atom d.a) (atom d.x) (weights t) then false else true

def observe (d : Triple J) (w : PairOf J) (s : Laws J) (n : Current.Count) :=
  Read.walk (ask d s) (Current.useAt d.a d.b n) w

def digits (d : Triple J) (w : PairOf J) (s : Laws J) : Replies :=
  fun i => (observe d w s (Current.encode i)).1

theorem first (d : Triple J) (w : PairOf J) (s : Laws J) :
    digits d w s 0 = ask d s (middle w) := rfl

theorem after (d : Triple J) (w : PairOf J) (s : Laws J) (n : ℕ) :
    digits d w s (n+1) = digits d (Read.keep w (ask d s (middle w))) s n := rfl

theorem valid_steps (h : Represents d w u) (q : Term J → Bool) (n : Term K) :
    (Read.walk q n w).2.length = Numerals.number n + 1 ∧
    ∀ t ∈ (Read.walk q n w).2, permitted d t := by
  induction n generalizing w u with
  | point =>
    exact ⟨rfl,fun t m => (List.mem_singleton.mp m).symm ▸ h.legal⟩
  | joint _ n _ ih =>
    obtain ⟨a,b⟩ := ih (h.keep (q (middle w)))
    exact ⟨congrArg Nat.succ a,fun t m => (List.mem_cons.mp m).elim
      (fun e => e.symm ▸ h.legal) (b t)⟩

def Ready (d : Triple J) (w : PairOf J) :=
  Legal w.left ∧ Legal w.right ∧ Read.Uses d.a d.b w.left ∧ Read.Uses d.a d.b w.right ∧
  ∀ s n, (observe d w s n).2.length = Current.standard n + 1 ∧
    ∀ t ∈ (observe d w s n).2, permitted d t

theorem ready (h : Represents d w u) : Ready d w := by
  refine ⟨h.left.made,h.right.made,h.left.only,h.right.only,fun s n => ?_⟩
  have k := valid_steps h (ask d s) (Current.useAt d.a d.b n)
  rw [(Current.placed _ _ _).2] at k
  exact k

theorem choose_side (h : Represents d w u) {s : Laws J} {b : Bool}
    (e : In (child u b) (rel d s)) : ask d s (middle w) = b := by
  have k := (on_side h.live e).2
  unfold ask
  rw [h.center.weak h.positive]
  cases b
  · exact ite_eq_left (le_of_not_gt (fun a => Bool.false_ne_true (k.mp a)))
  exact ite_eq_right (not_le.mpr (k.mpr rfl))

theorem decode_at (h : Represents d w u) {s : Laws J} (z : Replies)
    (e : ∀ j, In (segment u z j) (rel d s)) :
    ∀ n, digits d w s n = z n := by
  intro n
  suffices g : ∀ k w, Represents d w (segment u z k) → digits d w s n = z (k+n) by
    simpa only [zero_add] using g 0 w h
  induction n with
  | zero =>
    intro k w a
    rw [first]
    exact choose_side a (e (k+1))
  | succ n ih =>
    intro k w a
    have f : ask d s (middle w) = z k := choose_side a (e (k+1))
    rw [after,f,ih (k+1) _ (a.keep (z k)),show k+1+n = k+(n+1) by omega]

theorem all_digits (h : Represents p.d w u) (m : Within p u) (z : Replies) :
    ∃ r, In u r ∧ digits p.d w (p.f r) = z := by
  obtain ⟨r,k⟩ := realize h.live z
  have f := p.reads r (m.contains (k 0))
  exact ⟨r,k 0,funext (decode_at h z (s := p.f r) (by rw [f]; exact k))⟩

def Universal (C : Laws J → Prop) (d : Triple J) (w : PairOf J) :=
  Ready d w ∧ ∀ z : Replies, ∃ s, C s ∧ digits d w s = z

theorem flexible (h : Prescribed C) (a : Multiple C) : ∃ d w, Universal C d w := by
  obtain ⟨p⟩ := path h a
  obtain ⟨w,u,g,m⟩ := Freedom.beginAt p
  refine ⟨_,_,ready g,fun z => ?_⟩
  obtain ⟨r,k,e⟩ := all_digits g m z
  exact ⟨p.f r,p.valid _ (m.contains k),e⟩

theorem dichotomy (h : Prescribed C) :
    Multiple C ↔ ∃ d w, Universal C d w := by
  refine ⟨flexible h,?_⟩
  rintro ⟨d,w,_,f⟩
  obtain ⟨s,a,b⟩ := f (fun _ => true)
  obtain ⟨t,c,g⟩ := f (fun _ => false)
  refine ⟨s,t,a,c,fun e => ?_⟩
  subst t
  exact Bool.false_ne_true (congrFun (g.symm.trans b) 0)

end
end ReasonProblem.Freedom
