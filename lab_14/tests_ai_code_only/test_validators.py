"""
tests_ai_code_only/test_validators.py

Зөвхөн КОД дээр үндэслэн бичсэн pytest тестүүд (шаардлагын баримт бичиг ашиглаагүй).
Модуль: validators.is_valid_email, validators.password_strength
"""
import pytest

from validators import is_valid_email, password_strength


# ===========================================================================
# is_valid_email
# ===========================================================================

# --- Хүчинтэй (True) замууд ---------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "john.doe@mail.mn",
        "a@b",
    ],
)
def test_is_valid_email_returns_true_for_normal_address_with_at_sign(email):
    assert is_valid_email(email) is True


def test_is_valid_email_returns_true_for_only_at_sign():
    # Код зөвхөн "@" байгаа эсэхийг шалгадаг тул "@" дангаараа True болно
    assert is_valid_email("@") is True


def test_is_valid_email_returns_true_for_multiple_at_signs():
    # Олон "@" тэмдэгтийг код хориглодоггүй
    assert is_valid_email("a@b@c.com") is True


def test_is_valid_email_returns_true_when_test_com_is_not_at_the_end():
    # "@test.com" мөрийн ТӨГСГӨЛД биш тул татгалзахгүй
    assert is_valid_email("user@test.com.mn") is True


def test_is_valid_email_returns_true_for_similar_domain_mytest_com():
    # "user@mytest.com" нь "@test.com"-оор төгсөхгүй (өмнө нь "my" бий)
    assert is_valid_email("user@mytest.com") is True


def test_is_valid_email_test_com_check_is_case_sensitive_uppercase_accepted():
    # str.endswith нь том/жижиг үсэг ялгадаг -> "@TEST.COM" татгалзагдахгүй
    assert is_valid_email("user@TEST.COM") is True


def test_is_valid_email_returns_true_for_test_com_without_at_before_test():
    # "user.test.com" дотор "@" байхгүй -> False (эхний нөхцөл)
    # харин "user@sub.test.com" нь "@test.com"-оор төгсөхгүй -> True
    assert is_valid_email("user@sub.test.com") is True


# --- Хүчингүй (False) замууд --------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        "userexample.com",
        "user.example.com",
        "plainstring",
        " ",
    ],
)
def test_is_valid_email_returns_false_when_at_sign_missing(email):
    assert is_valid_email(email) is False


def test_is_valid_email_returns_false_for_empty_string_boundary():
    # Зааг утга: хоосон мөр (урт 0) -> "@" байхгүй
    assert is_valid_email("") is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "a@test.com",
        "@test.com",
        "x@y@test.com",
    ],
)
def test_is_valid_email_returns_false_when_ends_with_at_test_com(email):
    assert is_valid_email(email) is False


def test_is_valid_email_returns_false_for_test_com_without_at_sign():
    # "@" байхгүй тул эхний нөхцөлөөр False
    assert is_valid_email("usertest.com") is False


# --- Алдааны замууд ------------------------------------------------------

def test_is_valid_email_raises_type_error_for_none():
    with pytest.raises(TypeError):
        is_valid_email(None)


def test_is_valid_email_raises_type_error_for_integer_input():
    with pytest.raises(TypeError):
        is_valid_email(12345)


# ===========================================================================
# password_strength
# ===========================================================================

# --- "weak": урт < 8 -----------------------------------------------------

def test_password_strength_empty_string_is_weak_boundary_len_0():
    assert password_strength("") == "weak"


def test_password_strength_single_char_is_weak_boundary_len_1():
    assert password_strength("a") == "weak"


def test_password_strength_len_7_with_letters_and_digits_is_weak_boundary_below_8():
    # Зааг: 7 тэмдэгт -> үсэг+тоо байсан ч weak
    pw = "abc1234"
    assert len(pw) == 7
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["abcdefg", "1234567", "!!!!!!!", "Ab1!xyz"])
def test_password_strength_any_len_7_password_is_weak(pw):
    assert len(pw) == 7
    assert password_strength(pw) == "weak"


# --- "strong": урт >= 8, үсэг + тоо --------------------------------------

def test_password_strength_len_8_with_letters_and_digits_is_strong_boundary_exactly_8():
    pw = "abcd1234"
    assert len(pw) == 8
    assert password_strength(pw) == "strong"


def test_password_strength_len_9_with_letters_and_digits_is_strong_boundary_above_8():
    pw = "abcde1234"
    assert len(pw) == 9
    assert password_strength(pw) == "strong"


def test_password_strength_only_one_digit_and_one_letter_is_enough_for_strong():
    assert password_strength("a1!!!!!!") == "strong"


def test_password_strength_letters_digits_and_symbols_is_strong():
    assert password_strength("Passw0rd!@#") == "strong"


def test_password_strength_cyrillic_letters_count_as_alpha_strong():
    # str.isalpha() нь кирилл үсгийг үсэг гэж үзнэ
    pw = "нууцүг12"
    assert len(pw) == 8
    assert password_strength(pw) == "strong"


def test_password_strength_very_long_password_is_strong():
    assert password_strength("a1" * 500) == "strong"


# --- "medium": урт >= 8, үсэг+тоо хоёулаа биш ------------------------------

def test_password_strength_len_8_only_letters_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_password_strength_len_8_only_digits_is_medium():
    assert password_strength("12345678") == "medium"


def test_password_strength_len_8_only_symbols_is_medium():
    assert password_strength("!@#$%^&*") == "medium"


def test_password_strength_len_8_only_spaces_is_medium():
    assert password_strength("        ") == "medium"


def test_password_strength_letters_and_symbols_without_digit_is_medium():
    assert password_strength("abcd!@#$") == "medium"


def test_password_strength_digits_and_symbols_without_letter_is_medium():
    assert password_strength("1234!@#$") == "medium"


# --- Буцаах утгын төрөл ----------------------------------------------------

@pytest.mark.parametrize("pw", ["", "abcdefgh", "abcd1234"])
def test_password_strength_always_returns_one_of_three_labels(pw):
    assert password_strength(pw) in {"weak", "medium", "strong"}


# --- Алдааны замууд ------------------------------------------------------

def test_password_strength_raises_type_error_for_none():
    with pytest.raises(TypeError):
        password_strength(None)


def test_password_strength_raises_type_error_for_integer_input():
    with pytest.raises(TypeError):
        password_strength(12345678)
