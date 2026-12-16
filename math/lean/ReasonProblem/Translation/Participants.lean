import ReasonProblem.Ground.Execution
import ReasonProblem.Ground.Stage
import ReasonProblem.Translation.Analysis
import ReasonProblem.Translation.Predictor

/-! Read a numeral from its participant, without a canonical
input spelling. Every final stack of the fixed computation then
gives a legal output meeting the original request on the given input.
The parsing, compilation and packaging of the request precede
execution on the table, as in Translation.Delivery. -/
namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Script Written Inscription

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Device}
  {k : Kind} {p : Binary k} {f : Code .num .num} {u : W I}

def OnTerms (m : Device) (s : Laws I) (a b c : I) (p : Binary k) (f : Code .num .num) :=
  ∀ x, Ground.Number a b x →
    ∃ n q, Presence.Classify s a b c (weights x) (some n,q) ∧
      (∃ d, m.Stops s a b c (Simulate.task f (.num n)) d) ∧
      ∀ d, m.Stops s a b c (Simulate.task f (.num n)) d →
        ∃ j, Ground.Meets a b p x (useAt a b j) ∧
          ∀ z, Stack.Reads s a b c (d .third) z ↔ z = j

theorem on_terms (r : Start.Ready s a b c) (h : Solves m s a b c p f) :
    OnTerms m s a b c p f := by
  intro x t
  obtain ⟨k,l⟩ := Presence.eligible r (.inl t)
  obtain ⟨z,e,_⟩ := Presence.classify r l
  obtain ⟨n,v⟩ := t.read
  have g := ((Presence.exact_roles r k l e).1 n).mpr v
  obtain ⟨_,endRun,final⟩ := h n
  refine ⟨n,z.2,?_,endRun,fun d stop => ?_⟩
  · rw [← g]
    exact e
  obtain ⟨j,_,ok,out⟩ := final d stop
  exact ⟨j,(Ground.meets r.first v (Ground.literal r.first _)).mpr ok,out⟩

def Delivered (m : Device) (s : Laws I) (a b c : I) (p : Binary k)
    (parse : List Bool → Option (Code .num .num)) (u : W I) :=
  ∃ w, Read s a b c u [] w ∧ ∃ f, parse w = some f ∧ OnTerms m s a b c p f

theorem delivery (r : Start.Ready s a b c) {parse}
    (g : Delivers m s a b c p parse u) : Delivered m s a b c p parse u := by
  obtain ⟨w,e,f,k,h⟩ := g
  exact ⟨w,e,f,k,on_terms r h⟩

open ClassicalProof

theorem checked_direct (h : m.Accurate) (r : Start.Ready s a b c) (g : OnBoth a b u)
    (p : Binary k) :
    Reports s a b c (weights (goal (.all (.witness p)) a b)) u true ↔
      Delivered m s a b c p (Reading.extract p) u := by
  refine (from_direct h r g p).trans ⟨delivery r,?_⟩
  rintro ⟨w,t,f,e,_⟩
  exact ⟨w,t,f,e,delivers h r (fun n => Reading.works e n (run f (.num n)).2)⟩

theorem checked_classical (h : m.Accurate) (r : Start.Ready s a b c) (q : Positive p) :
    SourceReply s (.all (.witness p)) a b c u true ↔
      Delivered m s a b c p (Parse.compile q) u := by
  refine (from_classical h r q).trans ⟨delivery r,?_⟩
  rintro ⟨w,t,f,e,_⟩
  exact ⟨w,t,f,e,delivers h r (fun n => Parse.works q e n (run f (.num n)).2)⟩

/-- One machine, including its initial tag and index, works on
every permitted triple. The two proof languages, the list of
approximation rules and the predictor use the same device. -/
structure Common (m : Device) (s : Laws I) (a b c : I) : Prop where
  language : Presence.Stage s a b c
  direct : ∀ {k} (p : Binary k) u, OnBoth a b u →
    (Reports s a b c (weights (goal (.all (.witness p)) a b)) u true ↔
      Delivered m s a b c p (Reading.extract p) u)
  classical : ∀ {k} {p : Binary k} (q : Positive p) u,
    (SourceReply s (.all (.witness p)) a b c u true ↔
      Delivered m s a b c p (Parse.compile q) u)
  exampleDirect : ∃ t, Legal t ∧ OnBoth a b (weights t) ∧
    Delivered m s a b c half (Reading.extract half) (weights t)
  exampleClassical : ∃ t, Legal t ∧ OnBoth a b (weights t) ∧
    Delivered m s a b c half (Parse.compile halfDecision) (weights t)
  names : Analyses m s a b c
  forecast : Predicts m s a b c

theorem together (h : m.Accurate) (r : Start.Ready s a b c) : Common m s a b c := by
  obtain ⟨⟨t,l,g,e⟩,⟨u,k,w,v⟩⟩ := both m h r
  obtain ⟨p,q⟩ := whole_list h r
  exact ⟨Presence.at_stage r,fun _ _ i => checked_direct h r i _,
    fun f _ => checked_classical h r f,⟨t,l,g,delivery r e⟩,⟨u,k,w,delivery r v⟩,
    ⟨r,p,q,independent r⟩,predicts h r.first r.second r.third⟩

theorem one_device : ∃ m : Device, m.Accurate ∧ ∀ {I : Type} [Fintype I] (s : Laws I),
    ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
    Extends s t ∧ Extends t u ∧ Extends u v ∧ Common m v (some (some none)) (some none) none := by
  obtain ⟨m,h⟩ := single
  refine ⟨m,h,?_⟩
  intro I inst s
  obtain ⟨t,u,v,x,y,z,r⟩ := Start.from_any s
  exact ⟨t,u,v,x,y,z,together h r⟩

end ReasonProblem.Implementation
