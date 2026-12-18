"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:
    python3 check_data.py users.csv
    python3 check_data.py users-bad.csv

Шалгалтууд (асуудал бүрийг мөрийн дугаартай хэвлэнэ, толгой мөр = 1):
    1. Толгой мөр — name,email,age,country,role байх ёстой
    2. Мөрийн тоо — өгөгдлийн мөр EXPECTED_ROWS (20) байх ёстой
    3. Хоосон талбар — багана бүр хоосон/зөвхөн зай биш, багана дутуу/илүү биш
    4. И-мэйлийн формат — яг нэг '@', өмнөх хэсэг хоосон биш, домэйнд '.', зайгүй
    5. И-мэйлийн давхардал — том/жижиг үсэг, урд/хойд зайг үл тоон харьцуулна
    6. Насны муж — бүхэл тоо, 0 < age < 120
    7. PII эрсдэл — и-мэйлийн домэйн нь бодит эзэнгүй гэж баталгаатай
       нөөцлөгдсөн домэйн (RFC 2606 / RFC 6761) байх ёстой

Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

EXPECTED_HEADER = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
AGE_MIN, AGE_MAX = 0, 120  # хатуу тэнцэтгэл биш: 0 < age < 120

# local@domain.tld — '@' яг нэг, хэсэг бүр хоосон биш, зайгүй, домэйнд '.'
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$")

# Бодит хүнд хэзээ ч хүрэхгүй нь баталгаатай домэйнууд
RESERVED_DOMAINS = {"example.com", "example.net", "example.org"}
RESERVED_TLDS = (".example", ".test", ".invalid", ".localhost")


def is_reserved_domain(domain):
    domain = domain.lower()
    return domain in RESERVED_DOMAINS or domain.endswith(RESERVED_TLDS)


def check(path):
    """([(мөрийн_дугаар эсвэл None, мессеж), ...], өгөгдлийн_мөрийн_тоо) буцаана."""
    problems = []

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return [(None, "Файл хоосон — толгой мөр ч алга")], 0
        if [h.strip() for h in header] != EXPECTED_HEADER:
            problems.append((1, f"толгой мөр {header} — хүлээгдэж буй {EXPECTED_HEADER}"))

        rows = []  # (мөрийн_дугаар, dict)
        for values in reader:
            line = reader.line_num
            if not any(v.strip() for v in values):
                problems.append((line, "хоосон мөр"))
                continue
            if len(values) != len(EXPECTED_HEADER):
                problems.append((line, f"баганын тоо {len(values)} — хүлээгдэж буй {len(EXPECTED_HEADER)}"))
            # Дутуу баганыг хоосон гэж үзэж үргэлжлүүлнэ
            padded = values + [""] * (len(EXPECTED_HEADER) - len(values))
            rows.append((line, dict(zip(EXPECTED_HEADER, padded))))

    # 2. Мөрийн тоо
    if len(rows) != EXPECTED_ROWS:
        problems.append((None, f"мөрийн тоо {len(rows)} — хүлээгдэж буй {EXPECTED_ROWS}"))

    emails = defaultdict(list)  # normalized email -> [мөрийн дугаарууд]
    for line, row in rows:
        # 3. Хоосон талбар
        for col in EXPECTED_HEADER:
            if not row[col].strip():
                problems.append((line, f"{col} хоосон"))

        email = row["email"].strip()
        if email:
            # 4. Формат
            if not EMAIL_RE.match(email):
                problems.append((line, f"email={email!r} — формат буруу"))
            else:
                # 7. PII эрсдэл (формат зөв үед л домэйныг шалгана)
                domain = email.rsplit("@", 1)[1]
                if not is_reserved_domain(domain):
                    problems.append((line, f"email={email} — домэйн {domain} нөөцлөгдсөн биш (бодит эзэнтэй байж болзошгүй, PII эрсдэл)"))
            emails[email.lower()].append(line)

        # 6. Нас
        age = row["age"].strip()
        if age:
            try:
                age_value = int(age)
            except ValueError:
                problems.append((line, f"age={age!r} — бүхэл тоо биш"))
            else:
                if not (AGE_MIN < age_value < AGE_MAX):
                    problems.append((line, f"age={age_value} — мужаас гадуур ({AGE_MIN} < age < {AGE_MAX})"))

    # 5. Давхардал
    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append((lines[0], f"Мөр {', '.join(map(str, lines))}: {email} давхардсан"))

    return problems, len(rows)


def main():
    if len(sys.argv) != 2:
        print("Хэрэглээ: python3 check_data.py <file.csv>")
        return 2
    path = sys.argv[1]
    problems, n_rows = check(path)

    print(f"Файл: {path}")
    print(f"Өгөгдлийн мөр: {n_rows} (толгой мөр = 1, өгөгдөл 2-оос эхэлнэ)")
    print()

    # Мөрийн дугаараар эрэмбэлнэ; мөргүй (файлын түвшний) асуудал эхэнд
    problems.sort(key=lambda p: (p[0] is not None, p[0] or 0))
    for line, msg in problems:
        if msg.startswith("Мөр "):
            print(msg)  # давхардал — олон мөрийн дугаар аль хэдийн агуулсан
        elif line is None:
            print(msg)
        else:
            print(f"Мөр {line}: {msg}")

    print()
    if problems:
        print(f"ДҮН: {len(problems)} асуудал олдлоо")
        return 1
    print("ДҮН: асуудал олдсонгүй")
    return 0


if __name__ == "__main__":
    sys.exit(main())
