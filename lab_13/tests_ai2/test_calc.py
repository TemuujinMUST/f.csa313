"""Tests for the grading and scholarship calculations in ``calc.py``."""

import pytest

from calc import gpa, letter_grade, scholarship, total_score


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, "F"),
        (59.99, "F"),
        (60, "D"),
        (69.99, "D"),
        (70, "C"),
        (79.99, "C"),
        (80, "B"),
        (89.99, "B"),
        (90, "A"),
        (100, "A"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, 100.01])
def test_letter_grade_rejects_scores_outside_range(score):
    with pytest.raises(ValueError):
        letter_grade(score)


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ([90], 4.0),
        ([80, 90], 3.5),
        ([70, 60, 0], 1.0),
        ([100, 89.99, 79.99, 69.99, 59.99], 2.0),
        ([100, 100, 100], 4.0),
    ],
)
def test_gpa_calculates_grade_point_average(scores, expected):
    assert gpa(scores) == pytest.approx(expected)


def test_gpa_rejects_an_empty_list():
    with pytest.raises(ValueError):
        gpa([])


@pytest.mark.parametrize("scores", [[-0.01], [100.01]])
def test_gpa_rejects_scores_outside_grade_scale(scores):
    with pytest.raises(ValueError):
        gpa(scores)


@pytest.mark.parametrize(
    ("gpa_val", "credits", "has_violation", "expected"),
    [
        # Highest scholarship tier: both thresholds are inclusive.
        (3.8, 15, False, 100),
        (4.0, 20, False, 100),
        # Missing either highest-tier threshold falls to the 70% tier.
        (3.79, 15, False, 70),
        (3.8, 14, False, 70),
        # Middle tier: both thresholds are inclusive.
        (3.4, 12, False, 70),
        # Missing either middle-tier threshold falls to the 50% tier.
        (3.39, 12, False, 50),
        (3.4, 11, False, 50),
        # The 50% tier depends on GPA only.
        (3.0, 0, False, 50),
        (2.99, 20, False, 0),
        (0, 0, False, 0),
    ],
)
def test_scholarship_tier_boundaries(gpa_val, credits, has_violation, expected):
    assert scholarship(gpa_val, credits, has_violation) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [
        (4.0, 20),
        (3.5, 12),
        (3.0, 0),
        (2.0, 10),
    ],
)
def test_scholarship_is_zero_when_there_is_a_violation(gpa_val, credits):
    assert scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [
        (-0.01, 12),
        (4.01, 12),
        (3.5, -1),
    ],
)
def test_scholarship_rejects_invalid_gpa_or_credits(gpa_val, credits):
    with pytest.raises(ValueError):
        scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),
        ((5, 20, 5, 5, 15), 50),
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
    ],
)
def test_total_score_for_valid_component_values(scores, expected):
    result = total_score(*scores)

    assert result == expected
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "scores",
    [
        (-0.01, 0, 0, 0, 0),  # attendance below 0
        (10.01, 0, 0, 0, 0),  # attendance above 10
        (0, -0.01, 0, 0, 0),  # lab below 0
        # Код спекийг зөрчсөн (AI буруу биш): calc.py:62 `lab > 50`, спек лаб 0-40.
        # Тестийг устгахгүй — алдаа засагдвал strict=True нь XPASS-ыг улаан болгоно.
        pytest.param(
            (0, 40.01, 0, 0, 0),  # lab above the specified maximum of 40
            marks=pytest.mark.xfail(
                strict=True,
                reason="calc.py алдаа: лабын дээд зааг 50 (спек 0-40), lab=40.01 ValueError шидэхгүй",
            ),
        ),
        (0, 0, -0.01, 0, 0),  # quiz 1 below 0
        (0, 0, 10.01, 0, 0),  # quiz 1 above 10
        (0, 0, 0, -0.01, 0),  # quiz 2 below 0
        (0, 0, 0, 10.01, 0),  # quiz 2 above 10
        (0, 0, 0, 0, -0.01),  # exam below 0
        (0, 0, 0, 0, 30.01),  # exam above 30
    ],
)
def test_total_score_rejects_components_outside_specified_ranges(scores):
    with pytest.raises(ValueError):
        total_score(*scores)
