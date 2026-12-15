"""

Oracle = calc.py-гийн толгойн тайлбар (СПЕЦИФИКАЦИ). Шинж чанар бүрийн төрлийг
Лекц 13-ын катологоос тэмдэглэсэн:
  [МУЖ]      муж / инвариант
  [ОЛОНЛОГ]  гаралтын олонлог
  [ГЭРЭЭ]    алдааны гэрээ (хүчингүй оролт -> ValueError)
  [МЕТАМОРФ] метаморф
  [МОНОТОН]  монотон
"""

import math

import pytest
from hypothesis import example, given, strategies as st

import calc

SPEC = {
    "att": (0, 10),
    "lab": (0, 40),
    "quiz1": (0, 10),
    "quiz2": (0, 10),
    "exam": (0, 30),
}


def valid(lo, hi):
    """Спекийн [lo, hi] мужид — бүхэл ба бутархай хоёулаа."""
    return st.one_of(
        st.integers(min_value=lo, max_value=hi),
        st.floats(min_value=lo, max_value=hi, allow_nan=False),
    )


def below(lo):
    """Мужаас ДООШ: lo-оос бага (заагийн хажуугаас -1000 хүртэл)."""
    return st.one_of(
        st.integers(min_value=lo - 1000, max_value=lo - 1),
        st.floats(min_value=lo - 1000, max_value=lo, exclude_max=True, allow_nan=False),
    )


def above(hi):
    """Мужаас ДЭЭШ: hi-аас их (заагийн хажуугаас +1000 хүртэл)."""
    return st.one_of(
        st.integers(min_value=hi + 1, max_value=hi + 1000),
        st.floats(min_value=hi, max_value=hi + 1000, exclude_min=True, allow_nan=False),
    )


def invalid(lo, hi):
    """Спекийн мужаас гадуур — доод БА дээд талд."""
    return st.one_of(below(lo), above(hi))


GRADES = {"A", "B", "C", "D", "F"}
RANK = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}
valid_score = st.floats(min_value=0, max_value=100, allow_nan=False)


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------


# [ОЛОНЛОГ] 0..100 доторх дурын оноонд дүн {A,B,C,D,F}-ийн нэг.
@given(score=valid_score)
def test_letter_grade_in_valid_set(score):
    assert calc.letter_grade(score) in GRADES


# [ГЭРЭЭ] 0..100-аас гадуурх оноо ҮРГЭЛЖ ValueError.
@given(score=invalid(0, 100))
def test_letter_grade_rejects_out_of_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# [МОНОТОН] Оноо өсөхөд дүн буурахгүй.
@given(a=valid_score, b=valid_score)
def test_letter_grade_monotone(a, b):
    lo, hi = sorted((a, b))
    assert RANK[calc.letter_grade(lo)] <= RANK[calc.letter_grade(hi)]


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------


# [МУЖ] Хоосон биш жагсаалтын голч 0..4 хооронд.
@given(scores=st.lists(valid_score, min_size=1, max_size=20))
def test_gpa_in_range(scores):
    assert 0 <= calc.gpa(scores) <= 4


# [МЕТАМОРФ] Нэг оноог n удаа давтахад голч өөрчлөгдөхгүй: gpa([x]*n) == gpa([x]).
@given(x=valid_score, n=st.integers(min_value=1, max_value=50))
def test_gpa_repeat_metamorphic(x, n):
    assert calc.gpa([x] * n) == calc.gpa([x])


# [МЕТАМОРФ] Жагсаалтын дарааллыг солиход голч өөрчлөгдөхгүй.
@given(data=st.data(), scores=st.lists(valid_score, min_size=1, max_size=20))
def test_gpa_permutation_metamorphic(data, scores):
    shuffled = data.draw(st.permutations(scores))
    assert math.isclose(calc.gpa(shuffled), calc.gpa(scores))


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------

valid_gpa = st.floats(min_value=0, max_value=4, allow_nan=False)
valid_credits = st.integers(min_value=0, max_value=40)


# [ОЛОНЛОГ] Тэтгэлэг {0, 50, 70, 100}-ийн нэг.
@given(g=valid_gpa, c=valid_credits, v=st.booleans())
def test_scholarship_in_valid_set(g, c, v):
    assert calc.scholarship(g, c, v) in {0, 50, 70, 100}


# [МУЖ/инвариант] Зөрчилтэй бол gpa, credits ямар ч байсан 0.
@given(g=valid_gpa, c=valid_credits)
def test_scholarship_violation_always_zero(g, c):
    assert calc.scholarship(g, c, True) == 0


# [МОНОТОН] credits тогтмол үед gpa өсөхөд тэтгэлэг буурахгүй.
@given(a=valid_gpa, b=valid_gpa, c=valid_credits)
def test_scholarship_monotone_in_gpa(a, b, c):
    lo, hi = sorted((a, b))
    assert calc.scholarship(lo, c, False) <= calc.scholarship(hi, c, False)


# [ГЭРЭЭ] gpa 0..4-өөс гадуур (доод/дээд) эсвэл credits < 0 бол ValueError.
@given(g=invalid(0, 4), c=valid_credits, v=st.booleans())
def test_scholarship_rejects_bad_gpa(g, c, v):
    with pytest.raises(ValueError):
        calc.scholarship(g, c, v)


@given(g=valid_gpa, c=below(0), v=st.booleans())
def test_scholarship_rejects_negative_credits(g, c, v):
    with pytest.raises(ValueError):
        calc.scholarship(g, c, v)


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------


# [МУЖ] Бүх талбар спекийн мужид бол үр дүн 0..100 хооронд.
#  (Багшийн тэмдэглэлийн дагуу: зөвхөн хүчинтэй мужаас үүсгэвэл энэ шинж
#   НОГООН байх ч нуугдсан алдааг хэзээ ч олохгүй — ногоон != алдаагүй.)
@given(
    att=valid(*SPEC["att"]),
    lab=valid(*SPEC["lab"]),
    quiz1=valid(*SPEC["quiz1"]),
    quiz2=valid(*SPEC["quiz2"]),
    exam=valid(*SPEC["exam"]),
)
def test_total_score_in_range_for_valid_inputs(att, lab, quiz1, quiz2, exam):
    assert 0 <= calc.total_score(att, lab, quiz1, quiz2, exam) <= 100


# [МЕТАМОРФ] Нэг талбарыг мужийнхаа дотор d-ээр нэмэхэд нийлбэр яг d-ээр өснө.
@given(data=st.data(), field=st.sampled_from(sorted(SPEC)))
def test_total_score_additive_metamorphic(data, field):
    lo, hi = SPEC[field]
    args = {f: data.draw(st.integers(*SPEC[f]), label=f) for f in SPEC}
    d = data.draw(st.integers(min_value=0, max_value=hi - args[field]), label="d")
    bumped = dict(args, **{field: args[field] + d})
    assert calc.total_score(**bumped) == calc.total_score(**args) + d


# [ГЭРЭЭ] ТАЛБАР БҮРД: тухайн НЭГ талбарыг мужаас гадуур (доод БА дээд),
# бусдыг нь мужид нь үүсгэхэд ValueError гарах ЁСТОЙ.
@given(
    att=invalid(*SPEC["att"]),
    lab=valid(*SPEC["lab"]),
    quiz1=valid(*SPEC["quiz1"]),
    quiz2=valid(*SPEC["quiz2"]),
    exam=valid(*SPEC["exam"]),
)
def test_total_score_rejects_att_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


# B2: Hypothesis-ийн олсон (хумисан) сөрөг жишээг @example-ээр ТОГТООВ — .hypothesis/
# сан gitignore-д тул шинэ clone дээр санамсаргүй үүсгэлт түүнийг дахин олохгүй байж болно.
# strict=True: calc.py засагдвал (lab > 40) тест XPASS болж УЛААН болно.
@pytest.mark.xfail(
    strict=True,
    reason="calc.py алдаа: total_score лабын дээд зааг 50 (спек 0-40) — "
    "lab=41 үед ValueError шидэхгүй, 41 буцаана",
)
@given(
    att=valid(*SPEC["att"]),
    lab=invalid(*SPEC["lab"]),
    quiz1=valid(*SPEC["quiz1"]),
    quiz2=valid(*SPEC["quiz2"]),
    exam=valid(*SPEC["exam"]),
)
@example(att=0, lab=41, quiz1=0, quiz2=0, exam=0)
def test_total_score_rejects_lab_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@given(
    att=valid(*SPEC["att"]),
    lab=valid(*SPEC["lab"]),
    quiz1=invalid(*SPEC["quiz1"]),
    quiz2=valid(*SPEC["quiz2"]),
    exam=valid(*SPEC["exam"]),
)
def test_total_score_rejects_quiz1_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@given(
    att=valid(*SPEC["att"]),
    lab=valid(*SPEC["lab"]),
    quiz1=valid(*SPEC["quiz1"]),
    quiz2=invalid(*SPEC["quiz2"]),
    exam=valid(*SPEC["exam"]),
)
def test_total_score_rejects_quiz2_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@given(
    att=valid(*SPEC["att"]),
    lab=valid(*SPEC["lab"]),
    quiz1=valid(*SPEC["quiz1"]),
    quiz2=valid(*SPEC["quiz2"]),
    exam=invalid(*SPEC["exam"]),
)
def test_total_score_rejects_exam_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)
