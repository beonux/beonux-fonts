/-
  SPDX-FileCopyrightText: 2026 Sebastien Rousseau
  SPDX-License-Identifier: MIT OR Apache-2.0
-/
namespace BeonuxFontsProofs.Typography

/-- The side is within half a unit of em × (√5 − 1) / 2.
    Moving em inside the two half-unit bounds permits exact integer squaring. -/
def nearestGoldenMinor (em side : Nat) : Bool :=
  decide (0 < side ∧ side < em ∧
    (em + 2 * side - 1)^2 < 5 * em^2 ∧ 5 * em^2 < (em + 2 * side + 1)^2)

/-- Two different integral script sizes cannot both satisfy the rounding interval. -/
theorem rounded_unique {em a b : Nat}
    (ha : nearestGoldenMinor em a = true) (hb : nearestGoldenMinor em b = true) : a = b := by
  simp [nearestGoldenMinor] at ha hb
  have exclude (x y : Nat) (hxy : x < y)
      (h₁ : 5 * em^2 < (em + 2*x + 1)^2)
      (h₂ : (em + 2*y - 1)^2 < 5 * em^2) : False := by
    have h : em + 2*x + 1 ≤ em + 2*y - 1 := by omega
    have hh := Nat.pow_le_pow_left h 2
    omega
  rcases Nat.lt_trichotomy a b with h | h | h
  · exact False.elim (exclude a b h ha.2.2.2 hb.2.2.1)
  · exact h
  · exact False.elim (exclude b a h hb.2.2.2 ha.2.2.1)

/-- Millionth bounds for the positive root of t² + t = 1. -/
theorem inverse_phi_bracket :
    618033^2 + 618033 * 1000000 < (1000000 : Nat)^2 ∧
    (1000000 : Nat)^2 < 618034^2 + 618034 * 1000000 := by decide

/-- Coefficients of t^n in the basis (1,t), reduced by t² = 1 − t. -/
def minorPower : Nat → Int × Int
  | 0 => (1, 0)
  | n + 1 =>
    let (a, b) := minorPower n
    (b, a - b)

/-- Evaluate a reduced power at one end of the millionth bracket. -/
def scaledMinorPower (n : Nat) (endpoint : Int) : Nat :=
  let (a, b) := minorPower n
  (a * 1000000 + b * endpoint).toNat

/-- With t = 1/φ, t⁴ = 2 − 3t. -/
theorem fullness_power : minorPower 4 = (2, -3) := by decide

/-- A cubic quarter whose handles leave u and v of its two sides free leaves 1/20 + 3/20 (u + v + uv) of its
    box empty. `sum` is u + v and `prod` is uv in the source, in millionths, and `area` is what the finished
    font leaves empty. Both u and v must have shrunk by 1 − 1/φⁿ. Points on the grid move a curve, so the area
    may differ by 3/10 of a unit along the two sides. -/
def fullerCorner (n wide high sum prod area : Nat) : Bool :=
  let million := 1000000
  let a := million - scaledMinorPower n 618033
  let b := million - scaledMinorPower n 618034
  let empty (s : Nat) := wide * high * (million^3 + 3 * (s * million * sum + s^2 * prod))
  let allowance := million^3 * (6 * (wide + high))
  decide (0 < wide ∧ 0 < high ∧ 0 < area ∧
    empty (min a b) ≤ million^3 * (20 * area) + allowance ∧
    million^3 * (20 * area) ≤ empty (max a b) + allowance)

/-- The corner is at the fourth step of φ, and at neither step beside it. -/
def goldenCorner (wide high sum prod area : Nat) : Bool :=
  fullerCorner 4 wide high sum prod area &&
    !fullerCorner 3 wide high sum prod area && !fullerCorner 5 wide high sum prod area

/-- The steps beside the fourth are refused on a real corner, the lower right of a bold letter. -/
theorem neighbours_refused :
    goldenCorner 842 917 849974 177750 137721 = true ∧
    fullerCorner 4 842 917 849974 177750 125822 = false ∧
    fullerCorner 4 842 917 849974 177750 145212 = false := by decide

/-- The arms of the x in Beonux Display stand apart by the stroke divided by φ³, or φ⁵ in the heaviest weight,
    and never by less than 26 units. Stroke and opening are in thousandths of a unit, with one unit of tolerance. -/
def goldenOpening (power stroke opening : Nat) : Bool :=
  let a := scaledMinorPower power 618033 * stroke
  let b := scaledMinorPower power 618034 * stroke
  decide (0 < stroke ∧ (power = 3 ∨ power = 5) ∧
    1000000 * opening ≤ max (max a b) (26000 * 1000000) + 1000000 * 1000 ∧
    max (min a b) (26000 * 1000000) ≤ 1000000 * opening + 1000000 * 1000)

/-- Two fonts have capitals of one height on lines of one height, whatever the size of their grids. -/
def sameLine (em capital up down em' capital' up' down' : Nat) : Bool :=
  decide (0 < em ∧ 0 < em' ∧ 0 < capital ∧ capital * em' = capital' * em ∧ up * em' = up' * em ∧ down * em' = down' * em)

/-- Fonts that share a line can take each other's place, in both directions. -/
theorem sameLine_symm {em c u d em' c' u' d' : Nat} (h : sameLine em c u d em' c' u' d' = true) :
    sameLine em' c' u' d' em c u d = true := by
  simp only [sameLine, decide_eq_true_eq] at h ⊢
  obtain ⟨h₁, h₂, h₃, h₄, h₅, h₆⟩ := h
  refine ⟨h₂, h₁, ?_, h₄.symm, h₅.symm, h₆.symm⟩
  exact Nat.pos_of_mul_pos_right (h₄ ▸ Nat.mul_pos h₃ h₂)

/-- Every basic Latin letter has a distinct mapped glyph, positive outline extents and advance. -/
def latinCaseMetrics (distinct minWidth minHeight minAdvance : Nat) : Bool :=
  decide (distinct = 52 ∧ 0 < minWidth ∧ 0 < minHeight ∧ 0 < minAdvance)

end BeonuxFontsProofs.Typography
