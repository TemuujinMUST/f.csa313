"""
validators.py-ийн тестүүд — СПЕЦИФИКАЦИ (модулийн docstring)-ЙН дагуу бичсэн.

AI: Claude Opus 5.5 (claude-opus-5-5), 2026-12-18.
Prompt: Лекц 14, слайд 33 («Сайн prompt») — prompts/ajil2.md.

Код спецификациас зөрвөл тест спецификацийн дагуу бичигдсэн тул УНАНА —
унасан тест нь олдвор.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email — эерэг зам (бүх дүрэм биелсэн)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("email", [
    "a@b.co",                 # спецификацийн жишээ домэйн (b.co)
    "user@example.com",
    "first.last@example.com",  # '.' '@'-ийн өмнө ч байж болно
    "user@mail.example.com",   # домэйнд олон '.'
    "user@nottest.com",        # 'test.com'-оор ТӨГСӨХ ч test.com домэйн биш
])
def test_all_rules_satisfied_returns_true(email):
    assert is_valid_email(email) is True


# ---------------------------------------------------------------------------
# Дүрэм 1: '@' тэмдэгт яг НЭГ байх ёстой
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("email", [
    "userexample.com",  # 0 ширхэг '@'
    "",                 # хоосон мөр — '@' алга
])
def test_rule1_no_at_sign_returns_false(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "a@@b.com",       # 2 ширхэг '@' дараалсан
    "a@b@c.com",      # 2 ширхэг '@' тусдаа
    "a@b.com@c.com",  # 2 ширхэг '@', хоёр хэсэг хоёулаа '.'-тэй
])
def test_rule1_more_than_one_at_sign_returns_false(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# Дүрэм 2: '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("email", [
    "user@examplecom",   # домэйнд '.' алга
    "first.last@localhost",  # '.' зөвхөн '@'-ийн ӨМНӨ байна — тооцохгүй
    "user@",             # '@'-ийн дараа юу ч алга
])
def test_rule2_no_dot_after_at_returns_false(email):
    assert is_valid_email(email) is False


def test_rule2_dot_only_without_domain_name_returns_true_by_literal_spec():
    # Спецификаци тодорхойгүй. AI анх "b.co г.м" жишээнээс '.'-ийн өмнө домэйны
    # нэр байх ёстой гэж тайлбарлаад False гэж бичсэн. Дүрэм 2 нь зөвхөн
    # "'@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.'" гэсэн ба ".com"-д '.' бий —
    # дүрмийг үгчлэн мөрдөж True гэж засав ("г.м" нь жишээ, нэмэлт дүрэм биш).
    assert is_valid_email("a@.com") is True


# ---------------------------------------------------------------------------
# Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
# ---------------------------------------------------------------------------

def test_rule3_empty_local_part_returns_false():
    assert is_valid_email("@example.com") is False


def test_rule3_single_char_local_part_returns_true():
    # Зааг утга: өмнөх хэсэг 1 тэмдэгт — хоосон биш тул хүчинтэй
    assert is_valid_email("a@example.com") is True


# ---------------------------------------------------------------------------
# Дүрэм 4: test.com домэйныг хүлээж авахгүй
# ---------------------------------------------------------------------------

def test_rule4_test_com_domain_returns_false():
    assert is_valid_email("user@test.com") is False


def test_rule4_test_com_domain_uppercase_returns_false():
    # Домэйн нэр том/жижиг үсэг ялгадаггүй (DNS) — TEST.COM нь мөн test.com домэйн
    assert is_valid_email("A@TEST.COM") is False


def test_rule4_other_domain_containing_test_returns_true():
    # 'test' гэдэг үг агуулсан ч test.com биш домэйн — хүлээж авна
    assert is_valid_email("user@test.org") is True


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("pw", [
    "",          # урт 0
    "a1",        # богино, үсэг+тоо байгаа ч урт < 8
    "abc1234",   # зааг: урт 7 (үсэг+тоо) — weak
    "abcdefg",   # урт 7, зөвхөн үсэг
    "1234567",   # урт 7, зөвхөн тоо
])
def test_weak_when_length_less_than_8(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", [
    "abcdefgh",   # зааг: урт 8, зөвхөн үсэг (тоо дутуу)
    "12345678",   # зааг: урт 8, зөвхөн тоо (үсэг дутуу)
    "!!!!!!!!",   # урт 8, тоо ч үсэг ч алга — дутуу
    "abcdefghijklmnop",  # урт > 8, зөвхөн үсэг
])
def test_medium_when_length_8_or_more_but_digit_or_letter_missing(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", [
    "abcdefg1",   # зааг: урт 8, яг нэг тоо
    "1234567a",   # зааг: урт 8, яг нэг үсэг
    "Passw0rd!",  # тусгай тэмдэгт ч байж болно
    "нууцүг1234", # кирилл үсэг ч «үсэг»
])
def test_strong_when_length_8_or_more_with_digit_and_letter(pw):
    assert password_strength(pw) == "strong"
