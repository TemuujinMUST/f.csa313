"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(n, "U2 ..."), ...] -> [(n, "U2"), ...]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness
def test_u2_same_id_different_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сараа", email="saraa.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_with_extra_space_is_not_u2():
    # Нэрний зай нь Consistency (K2) — өөр хүн гэж Uniqueness-д давхар тоолохгүй
    rows = rows_of(row(), row(firstname="Болд ", room="305"))
    assert check_uniqueness(rows) == []


def test_u1_exact_duplicate_is_not_also_reported_as_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("field, value, code", [
    ("email", "", "C1"),
    ("room", " ", "C1"),
    ("room", "-", "C2"),
    ("ext_phone", "0", "C2"),
    ("room", "мэдээлэл байхгүй", "C3"),
    ("room", "мэдээлэл байхгvй", "C3"),   # латин 'v' — нүдэнд 'ү' мэт
])
def test_completeness_placeholders_are_found(field, value, code):
    assert codes(check_completeness(rows_of(row(**{field: value})))) == [(2, code)]


def test_completeness_clean_row_has_no_violation():
    assert check_completeness(rows_of(row())) == []


def test_completeness_real_values_like_room_with_letter_are_not_placeholders():
    assert check_completeness(rows_of(row(room="321а", ext_phone="0123"))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("kw, code", [
    ({"staff_id": "S1001"}, "V1"),
    ({"email": "a.b@example.edu; info@example.edu"}, "V2"),
    ({"email": "a.b@example.edu info@example.edu"}, "V2"),
    ({"email": "a.b@example"}, "V3"),
    ({"email": "a.b@@example.edu"}, "V3"),
    ({"email": "a.bexample.edu"}, "V3"),
    ({"email": "a.b@example.edu."}, "V3"),
    ({"ext_phone": "123"}, "V4"),
    ({"room": "3041"}, "V5"),
    ({"room": "304A"}, "V5"),            # латин том үсэг
    ({"hire_date": "2019/03/15"}, "V6"),
    ({"hire_date": "2026-13-01"}, "V6"),  # формат таарсан ч бодит огноо биш
    ({"hire_date": "2026-09-02"}, "V7"),  # as-of-оос 1 өдрийн дараа
])
def test_validity_violations_are_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


def test_validity_clean_row_has_no_violation():
    assert check_validity(rows_of(row())) == []


def test_validity_boundary_hire_date_equal_to_as_of_is_valid():
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_validity_skips_placeholder_values_no_double_count():
    # '0' утас, хоосон email нь Completeness — Validity-д дахин тоологдохгүй
    assert check_validity(rows_of(row(ext_phone="0", email="", room="-"))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("kw, code", [
    ({"firstname": "Жaргал"}, "K1"),      # латин 'a'
    ({"lastname": "Tөмөр"}, "K1"),        # латин 'T'
    ({"firstname": " Болд"}, "K2"),
    ({"lastname": "Бат  "}, "K2"),
    ({"education": "магистр"}, "K3"),
    ({"education": "Магистр "}, "K3"),
    ({"education": "MSc"}, "K3"),
    ({"job_title": "Ахлах  багш"}, "K4"),
])
def test_consistency_violations_are_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


def test_consistency_clean_row_has_no_violation():
    assert check_consistency(rows_of(row())) == []


def test_consistency_hyphenated_cyrillic_name_is_allowed():
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ", firstname="Өнөр-Үүрийн"))) == []


# ------------------------------------------------------------------ Accuracy
def test_accuracy_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_accuracy_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_accuracy_matching_unit_is_clean():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_timeliness_one_day_before_threshold_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_timeliness_boundary_threshold_date_is_not_stale():
    # Толь: «< 2024-09-01» — яг 2024-09-01 хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_timeliness_clean_row_is_not_stale():
    assert check_timeliness(rows_of(row())) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination_is_k1():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combination_is_not_k1():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх"))
    assert k_anonymity(rows) == []
