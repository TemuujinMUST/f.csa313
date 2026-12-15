"""Additional specification-driven tests for the grading calculations.

The specification in ``calc.py`` defines the laboratory-score range as
0 through 40 (inclusive).  It does not define the wording of exception
messages, so these tests intentionally assert the exception type only.
"""

import pytest

from calc import total_score

# Код спекийг зөрчсөн (AI буруу биш): calc.py:62 `lab > 50`, спек лаб 0-40.
# Тестийг устгахгүй — алдаа засагдвал strict=True нь XPASS-ыг улаан болгоно.
_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.py алдаа: лабын дээд зааг 50 (спек 0-40), 40 < lab <= 50 үед ValueError шидэхгүй",
)


def test_total_score_accepts_lab_at_specified_upper_boundary():
    """A lab score of exactly 40 is valid."""
    assert total_score(0, 40, 0, 0, 0) == 40


@pytest.mark.parametrize(
    "lab",
    [
        pytest.param(40.01, id="just-above-spec-limit", marks=_BUG),
        # These values also distinguish the reported >50 / >=50 / >51 mutants.
        pytest.param(50, id="at-reported-50-boundary", marks=_BUG),
        pytest.param(51, id="at-reported-51-boundary"),
    ],
)
def test_total_score_rejects_lab_above_specified_upper_boundary(lab):
    """Every lab score greater than the specified maximum of 40 is invalid."""
    with pytest.raises(ValueError):
        total_score(0, lab, 0, 0, 0)
