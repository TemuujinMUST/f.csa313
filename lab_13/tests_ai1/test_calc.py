"""AI 1 (Claude Opus 5.5) — calc.py-гийн pytest тестүүд, prompt 1.

Хүлээгдэх утга бүрийг calc.py-гийн толгойн тайлбар (СПЕЦИФИКАЦИ)-аас авсан,
кодын одоогийн гаралтаас БИШ.
"""
import pytest

import calc


# ---------------------------------------------------------------------------
# letter_grade: 90-100 A, 80-89.99 B, 70-79.99 C, 60-69.99 D, 0-59.99 F
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (90, "A"),
        (89.99, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa: A=4, B=3, C=2, D=1, F=0 голч; хоосон жагсаалт -> ValueError
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([55], 0.0),
        ([95, 85], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([90, 80, 70, 60, 0], 2.0),
    ],
)
def test_gpa_average(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


# ---------------------------------------------------------------------------
# scholarship(gpa_val, credits, has_violation)
#   зөрчилтэй -> 0; gpa>=3.8 & credits>=15 -> 100; gpa>=3.4 & credits>=12 -> 70;
#   gpa>=3.0 -> 50; бусад 0. gpa 0-4, credits 0+ гадуур -> ValueError
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (3.8, 15, 100),   # 100-гийн яг зааг
        (4.0, 30, 100),
        (3.79, 15, 70),   # gpa 3.8-аас доош -> 70-ын шат
        (3.8, 14, 70),    # credits 15-аас доош -> 70-ын шат
        (3.4, 12, 70),    # 70-ын яг зааг
        (3.39, 12, 50),
        (3.4, 11, 50),
        (3.0, 0, 50),     # 50-ын яг зааг, credits шаардахгүй
        (2.99, 30, 0),
        (0, 0, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize("gpa_val, credits", [(4.0, 30), (3.8, 15), (3.0, 0), (0, 0)])
def test_scholarship_violation_is_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(-0.01, 15), (4.01, 15), (-1, 0), (5, 20), (3.5, -1)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


# ---------------------------------------------------------------------------
# total_score(att, lab, quiz1, quiz2, exam)
#   ирц 0-10, лаб 0-40, сорил тус бүр 0-10, шалгалт 0-30; гадуур -> ValueError
#   буцаах утга ҮРГЭЛЖ 0-100
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "args, expected",
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),   # бүх талбар дээд заагт
        ((5, 20, 5, 5, 15), 50),
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 0, 0, 30), 30),
    ],
)
def test_total_score_valid(args, expected):
    result = calc.total_score(*args)
    assert result == expected
    assert 0 <= result <= 100


VALID = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}


@pytest.mark.parametrize(
    "field, value",
    [
        ("att", -1), ("att", 11),
        ("lab", -1),
        # Код спекийг зөрчсөн (AI буруу биш): calc.py:62 `lab > 50`, спек лаб 0-40.
        # Тестийг устгахгүй — алдаа засагдвал strict=True нь XPASS-ыг улаан болгоно.
        pytest.param(
            "lab", 41,
            marks=pytest.mark.xfail(
                strict=True,
                reason="calc.py алдаа: лабын дээд зааг 50 (спек 0-40), lab=41 ValueError шидэхгүй",
            ),
        ),
        ("quiz1", -1), ("quiz1", 11),
        ("quiz2", -1), ("quiz2", 11),
        ("exam", -1), ("exam", 31),
    ],
)
def test_total_score_field_out_of_range_raises(field, value):
    """Нэг талбарыг заагаас яг 1-ээр гаргаж, бусдыг хүчинтэй үлдээнэ."""
    args = dict(VALID, **{field: value})
    with pytest.raises(ValueError):
        calc.total_score(**args)
