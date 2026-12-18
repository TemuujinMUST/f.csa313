#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


STALE_BEFORE = date(2024, 9, 1)   # updated_at < энэ огноо → хуучирсан (толь: 2 жил)

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
FIELDS = REQUIRED + OPTIONAL

JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}

# Кирилл үсэгтэй ижил харагддаг латин үсэг → кирилл (зөвхөн харьцуулахад)
HOMOGLYPHS = str.maketrans({
    "a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у",
    "v": "ү", "k": "к", "m": "м", "h": "н", "b": "в", "t": "т",
})
PLACEHOLDER_NO_INFO = "мэдээлэл байхгүй"

CYRILLIC_NAME_CHAR = re.compile(r"[А-ЯЁӨҮа-яёөү-]")
STAFF_ID_RE = re.compile(r"S\d{5}")
EMAIL_RE = re.compile(r"[^@\s,;]+@[^@\s,;.]+(\.[^@\s,;.]+)+")
EMAIL_SEPARATOR_RE = re.compile(r"[,;\s]")
PHONE_RE = re.compile(r"\d{4}")
ROOM_RE = re.compile(r"\d{3}[а-яёөү]?")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def fold(value):
    """Харьцуулахад зориулж: жижиг үсэг, латин ижил дүрс → кирилл, зай нэгтгэх."""
    return " ".join(value.lower().translate(HOMOGLYPHS).split())


def placeholder_code(value):
    """Орлуулагч утга бол Completeness-ийн дүрмийн код, үгүй бол None."""
    v = value.strip()
    if v == "":
        return "C1"                       # хоосон / зөвхөн зай
    if v in ("-", "0"):
        return "C2"                       # '-' эсвэл '0'
    if fold(v) == PLACEHOLDER_NO_INFO:
        return "C3"                       # 'мэдээлэл байхгүй' (латин үсэгтэй ч)
    return None


def has_value(row, field):
    return placeholder_code(row[field]) is None


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй, бодит огноо бол date, үгүй бол None."""
    if not DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:                    # ж: 2026-13-01
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: яг ижил мөр. U2: нэг staff_id өөр овог/нэртэй хүнд. Доод мөр нь зөрчил."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)

    first_person = {}  # staff_id -> (овог, нэр) — зай, латин ижил дүрсийг үл тооно
    for n, r in rows:
        sid = r["staff_id"]
        person = (fold(r["lastname"]), fold(r["firstname"]))
        if sid in first_person and first_person[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        first_person.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 хоосон/зай, C2 '-'/'0', C3 'мэдээлэл байхгүй' — заавал ба заавал биш бүх талбарт."""
    found = []
    for n, r in rows:
        for field in FIELDS:
            code = placeholder_code(r[field])
            if code:
                found.append((n, f"{code} {field}={r[field]!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж — зөвхөн утга байгаа (орлуулагч биш) үед шалгана."""
    found = []
    for n, r in rows:
        if has_value(r, "staff_id") and not STAFF_ID_RE.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id={r['staff_id']!r}"))

        if has_value(r, "email"):
            email = r["email"].strip()
            if EMAIL_SEPARATOR_RE.search(email):
                found.append((n, f"V2 нэг нүдэнд олон email {r['email']!r}"))
            elif not EMAIL_RE.fullmatch(email):
                found.append((n, f"V3 email формат {r['email']!r}"))

        if has_value(r, "ext_phone") and not PHONE_RE.fullmatch(r["ext_phone"]):
            found.append((n, f"V4 ext_phone={r['ext_phone']!r}"))

        if has_value(r, "room") and not ROOM_RE.fullmatch(r["room"]):
            found.append((n, f"V5 room={r['room']!r}"))

        for field in ("hire_date", "updated_at"):
            if has_value(r, field) and parse_date(r[field]) is None:
                found.append((n, f"V6 {field}={r[field]!r} (YYYY-MM-DD биш)"))

        hired = parse_date(r["hire_date"])
        if hired and hired > AS_OF:
            found.append((n, f"V7 hire_date={r['hire_date']} > as-of {AS_OF}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 нэрэнд кирилл бус тэмдэгт, K2 нэрэнд зай, K3 education, K4 job_title жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            if not has_value(r, field):
                continue
            value = r[field]
            foreign = sorted({ch for ch in value if not ch.isspace()
                              and not CYRILLIC_NAME_CHAR.fullmatch(ch)})
            if foreign:
                found.append((n, f"K1 {field}={value!r} кирилл бус: {''.join(foreign)}"))
            if any(ch.isspace() for ch in value):
                found.append((n, f"K2 {field}={value!r} илүү зай"))

        if has_value(r, "education") and r["education"] not in EDUCATION:
            found.append((n, f"K3 education={r['education']!r}"))
        if has_value(r, "job_title") and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title={r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id лавлахад алга, A2 unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        if not has_value(r, "unit_id"):
            continue
        uid = r["unit_id"]
        if uid not in units:
            found.append((n, f"A1 unit_id={uid!r} units.csv-д алга"))
        elif has_value(r, "unit_name") and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid}: {r['unit_name']!r} ≠ {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү)."""
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated and updated < STALE_BEFORE:
            found.append((n, f"T1 updated_at={r['updated_at']} < {STALE_BEFORE}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
