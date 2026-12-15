"""AI 1 (Claude Opus 5.5) — давталт 1 (prompt 2): mutmut-ийн амьд мутантуудыг алах.

Хамралт 100% байсан ч 27 мутант амьд үлдсэн. Хүлээгдэх утга бүр спекээс:
  total_score: ирц 0-10, лаб 0-40, сорил 0-10, шалгалт 0-30; гадуур -> ValueError
  letter_grade: 0-100-аас гадуур -> ValueError
"""
import pytest

import calc

VALID = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}

_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.py алдаа: лабын дээд зааг 50 (спек 0-40), 40 < lab <= 50 үед ValueError шидэхгүй",
)


# ---------------------------------------------------------------------------
# 1) `lab > 50` -> `lab >= 50`, `lab > 51` мутантууд амьд үлдсэн:
#    41..51 мужийг огт туршаагүй байсан. Спекийн дагуу 40-өөс ДЭЭШ бүх утга
#    ValueError өгөх ЁСТОЙ.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "lab",
    [
        pytest.param(40.01, marks=_BUG),   # спекийн заагаас дөнгөж дээш
        pytest.param(45, marks=_BUG),
        pytest.param(50, marks=_BUG),      # `lab >= 50` мутантыг алдаг (XPASS strict)
        50.01,                             # `lab > 51` мутантыг алдаг
        51,                                # `lab > 51` мутантыг алдаг
        60,
    ],
)
def test_total_score_lab_above_spec_raises(lab):
    with pytest.raises(ValueError):
        calc.total_score(**dict(VALID, lab=lab))


# ---------------------------------------------------------------------------
# 2) Мессежийн мутантууд: ValueError гарч байгаа ч ЯМАР шалгалт шидсэнийг
#    тестүүд мэдэхгүй байсан. Спекийн мэдээлэл агуулсан хэсгийг л шалгана:
#    мессеж нь ТУХАЙН талбарын нэрээр эхэлж, СПЕКИЙН мужийг заана.
#    (Үгийн яг найруулгыг бус — талбар + муж.)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "field, value, expected_prefix",
    [
        ("att", -1, "Ирц 0-10"),
        ("att", 11, "Ирц 0-10"),
        ("lab", -1, "Лаб 0-40"),
        ("lab", 51, "Лаб 0-40"),
        ("quiz1", -1, "Сорил 0-10"),
        ("quiz1", 11, "Сорил 0-10"),
        ("quiz2", -1, "Сорил 0-10"),
        ("quiz2", 11, "Сорил 0-10"),
        ("exam", -1, "Шалгалт 0-30"),
        ("exam", 31, "Шалгалт 0-30"),
    ],
)
def test_total_score_error_names_field_and_spec_range(field, value, expected_prefix):
    with pytest.raises(ValueError) as exc:
        calc.total_score(**dict(VALID, **{field: value}))
    assert str(exc.value).startswith(expected_prefix)


@pytest.mark.parametrize("score", [-1, 101])
def test_letter_grade_error_mentions_valid_range(score):
    with pytest.raises(ValueError, match="0-100"):
        calc.letter_grade(score)


# gpa([]) ("Дүнгүй голч ...") ба scholarship ("Буруу оролт")-ийн мессеж спекийн
# ямар ч мэдээлэл агуулдаггүй — тэдгээрийн үгийг тогтоох нь хэт нарийн (over-specified)
# тест болно. Тиймээс эдгээр 8 мессежийн мутантыг зориуд алаагүй.
