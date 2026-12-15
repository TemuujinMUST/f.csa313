#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_0 = calc_.letter_grade(score=3.8)
    assert var_0 == "F"


def test_1():
    with pytest.raises(ValueError):
        calc_.gpa(scores=None)


def test_2():
    var_51 = calc_.gpa(scores={50})
    assert var_51 == pytest.approx(0.0, abs=0.01, rel=0.01)


def test_3():
    var_10 = calc_.scholarship(gpa_val=False, credits=True, has_violation=None)
    assert var_10 == 0


def test_4():
    with pytest.raises(ValueError):
        calc_.letter_grade(score=-94.73)


def test_5():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x01B\xb4")


def test_6():
    var_9 = lambda *args, **kwargs: 70
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=3600, credits=var_9, has_violation=var_9)


def test_7():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"T\x15Yv\xc9\xb0")


def test_8():
    var_53 = dict
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-1259, credits=var_53, has_violation=var_53)


def test_9():
    var_56 = 10
    var_77 = calc_.total_score(
        att=var_56, lab=var_56, quiz1=var_56, quiz2=var_56, exam=var_56
    )
    assert var_77 == 50
    var_78 = complex
    with pytest.raises(ValueError):
        calc_.total_score(att=-1744, lab=None, quiz1=var_77, quiz2=None, exam=var_78)


def test_10():
    var_56 = 2
    var_71 = calc_.total_score(
        att=var_56, lab=var_56, quiz1=var_56, quiz2=var_56, exam=var_56
    )
    assert var_71 == 10


def test_11():
    var_56 = 3
    var_72 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_72 == 50
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_72,
            lab=lambda *args, **kwargs: -725,
            quiz1=lambda *args, **kwargs: "y_piTQu/>i77LI'\t[",
            quiz2=False,
            exam=int,
        )


def test_12():
    var_51 = calc_.gpa(scores=[3])
    assert var_51 == pytest.approx(0.0, abs=0.01, rel=0.01)
    var_54 = lambda *args, **kwargs: [True, "C", 3244.72]
    var_55 = calc_.scholarship(gpa_val=var_51, credits=1, has_violation=var_54)
    assert var_55 == 0


def test_13():
    var_26 = calc_.letter_grade(score=100)
    assert var_26 == "A"


def test_14():
    var_10 = calc_.scholarship(gpa_val=False, credits=True, has_violation=None)
    assert var_10 == 0
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_10, credits=-1510.26, has_violation=var_10)


def test_15():
    var_56 = 2
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56, lab=60, quiz1=['cr**uf"'], quiz2=var_56, exam=-1973.85
        )


def test_16():
    var_56 = 0
    var_72 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_72 == 0
    var_82 = calc_.total_score(
        att=var_56, lab=var_56, quiz1=var_56, quiz2=var_56, exam=var_56
    )
    assert var_82 == 0
    var_83 = calc_.letter_grade(score=var_82)
    assert var_83 == "F"
    var_84 = bool
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56, lab=-2071.24, quiz1="'D}a7o(\x0b=X5", quiz2=var_82, exam=var_84
        )


def test_17():
    var_56 = 3
    var_72 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_72 == 50


def test_18():
    var_56 = 4
    var_72 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_72 == 50


def test_19():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"^CM\xdct\xaa%m\x8f\xf8\xe6\xe5\x05")


def test_20():
    var_56 = 1
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56,
            lab=var_56,
            quiz1=-1806.61,
            quiz2="BBШалгалт 0-30 хооронд",
            exam=3,
        )


def test_21():
    var_56 = 4
    var_79 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_79 == 50
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56,
            lab=var_56,
            quiz1=var_79,
            quiz2=var_79,
            exam=b"\xb1Lu\xf6\xaa\xa0\x07Xq\xf4\xc9/\xb6",
        )


def test_22():
    var_56 = 4
    with pytest.raises(ValueError):
        calc_.total_score(att=var_56, lab=var_56, quiz1=var_56, quiz2=1174, exam=var_56)


def test_23():
    var_56 = 4
    var_93 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_93 == 50
    var_94 = calc_.scholarship(gpa_val=var_56, credits=var_93, has_violation=[])
    assert var_94 == 100


def test_24():
    var_56 = 0
    var_84 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_84 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_84, lab=var_84, quiz1=var_56, quiz2=-406, exam=None)


def test_25():
    var_56 = 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56, lab=var_56, quiz1=var_56, quiz2=var_56, exam=443.97
        )


@pytest.mark.xfail(strict=True)
def test_26():
    var_56 = 4
    var_96 = calc_.total_score(
        att=var_56, lab=var_56, quiz1=False, quiz2=var_56, exam=True
    )
    assert var_96 == 13
    var_97 = calc_.scholarship(gpa_val=var_56, credits=var_96, has_violation=None)
    assert var_97 == 70
    calc_.letter_grade(score="gy\x0c")


def test_27():
    var_56 = 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_56, lab=var_56, quiz1=var_56, quiz2=var_56, exam=-357.44
        )
