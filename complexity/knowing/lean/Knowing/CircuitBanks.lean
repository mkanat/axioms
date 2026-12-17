import Knowing.CliquePanel

/-! # Two disjoint copies of a verification graph -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

/-- A vertex outside the guards belongs to a proof bank or to neither.
The ticket of an ordinary vertex is ignored. -/
structure Rooms (X T : Type) where
  role : X → Option Bool
  tag : X → T
variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}

def zone (a : Rooms X T) (W : Finset X) (i : Option Bool) :=
  W.filter (fun x => a.role x = i)

def outside (a : Rooms X T) (W : Finset X) (i : Bool) :=
  W.filter (fun x => a.role x ≠ some i)

theorem split_total (a : Rooms X T) (W : Finset X) :
    W.card = (zone a W none).card + (zone a W (some false)).card +
      (zone a W (some true)).card := by
  have all := card_eq_sum_card_fiberwise (s:=W) (t:=univ) (f:=a.role)
    (fun _ _ => mem_univ _)
  rw [Fintype.sum_option,Fintype.sum_bool] at all
  unfold zone
  omega

theorem split_at (a : Rooms X T) (W : Finset X) (b : Bool) :
    (zone a W (some b)).card + (outside a W b).card = W.card :=
  card_filter_add_card_filter_not _

/-- The graph induced on a single bank is the given row graph with
nonadjacent copies of each ticket. -/
def Local (a : Rooms X T) (E : X → X → Prop) (U : T → T → Prop) :=
  ∀ b : Bool, ∀ x y, a.role x = some b → a.role y = some b →
    (E x y ↔ a.tag x ≠ a.tag y ∧ U (a.tag x) (a.tag y))

def projected (a : Rooms X T) (W : Finset X) (b : Bool) :=
  (zone a W (some b)).image a.tag

variable {W : Finset X}

theorem project (law : Local a E U) (cl : compatible E W) (b : Bool) :
    compatible U (projected a W b) ∧
      (projected a W b).card = (zone a W (some b)).card := by
  have same {x y : X} (hx : x ∈ zone a W (some b)) (hy : y ∈ zone a W (some b))
      (ne : x ≠ y) : a.tag x ≠ a.tag y ∧ U (a.tag x) (a.tag y) :=
    (law b x y (mem_filter.mp hx).2 (mem_filter.mp hy).2).mp
      (cl _ (mem_filter.mp hx).1 _ (mem_filter.mp hy).1 ne)
  exact ⟨compatible.image (fun _ hx _ hy ne => (same hx hy ne).2),
    card_image_of_injOn (fun _ hx _ hy eq => by_contra fun ne => (same hx hy ne).1 eq)⟩

def Capped (U : T → T → Prop) (r : ℕ) := ∀ W, compatible U W → W.card ≤ r

/-- The two hypotheses supplied by the absence of a large ordinary clique
and a large complete bipartite graph across the banks. -/
def Small (a : Rooms X T) (E : X → X → Prop) (h : ℕ) :=
  ∀ W, compatible E W → (zone a W none).card ≤ h ∧
    ((zone a W (some false)).card ≤ h ∨ (zone a W (some true)).card ≤ h)

theorem bank_cap (law : Local a E U) (cap : Capped U r)
    (cl : compatible E W) (b : Bool) : (zone a W (some b)).card ≤ r := by
  obtain ⟨ok,eq⟩ := project law cl b
  exact eq ▸ cap _ ok

theorem total_cap (law : Local a E U) (cap : Capped U r)
    (small : Small a E h) (cl : compatible E W) : W.card ≤ r+2*h := by
  have := bank_cap law cap cl false
  have := bank_cap law cap cl true
  have := small _ cl
  have := split_total a W
  omega

end Knowing.CircuitBanks
