# Лаб 11: Mutation Testing - PIT

- Нэр: Г. Тэмүүжин
- Оюутны код: B232270020

## java version
```
java 17 2021-09-14 LTS
Java(TM) SE Runtime Environment (build 17+35-LTS-2724)
Java HotSpot(TM) 64-Bit Server VM (build 17+35-LTS-2724, mixed mode, sharing)
```

## maven version
```
Apache Maven 3.9.10 (5f519b97e944483d878815739f519b2eade0a91d)
Maven home: /opt/homebrew/Cellar/maven/3.9.10/libexec
Java version: 17, vendor: Oracle Corporation, runtime: /Library/Java/JavaVirtualMachines/jdk-17.jdk/Contents/Home
Default locale: en_MN, platform encoding: UTF-8
OS name: "mac os x", version: "26.6", arch: "aarch64", family: "mac"
```

## Алхам 1: Эхний хэмжилт

### JaCoCo (Line 100%, Branch 38/41)

![JaCoCo эхний хэмжилт](jacoco-proof.png)

`results/jacoco-start.csv`: `LINE_MISSED=0, LINE_COVERED=25`, `BRANCH_MISSED=3, BRANCH_COVERED=38`.

### PIT (STRONGER) — эхний Mutation Coverage

`results/pit-start.txt`:
```
>> Line Coverage (for mutated classes only): 25/25 (100%)
>> Generated 71 mutations Killed 17 (24%)
>> Mutations with no coverage 0. Test strength 24%
```

| Хэмжүүр | Утга |
|---|---|
| Line Coverage | 25/25 (100%) |
| Branch Coverage (JaCoCo) | 38/41 (92%) |
| Mutation Coverage | 17/71 (24%) |
| Test Strength | 24% |

### Эхний ажиглалт

Line Coverage 100% гэдэг нь тестүүд кодын мөр бүрийг *ажиллуулсан* гэсэн үг боловч, Mutation Coverage ердөө 24% байгаа нь кодыг эвдсэн 71 мутантаас 54 нь ямар ч тест унагалгүй амьд үлдсэнийг харуулж байна. Өөрөөр хэлбэл тестүүд кодыг ажиллуулдаг ч `assertNotNull`, `assertTrue(0 <= x <= 100)` гэх мэт сул assertion-уудаас болж буцаасан утга буруу болсныг огт мэдэрдэггүй. Хамралт "код ажилласан уу?" гэдгийг, mutation score "тест алдааг барьж чадах уу?" гэдгийг хэмждэг тул өндөр хамралт нь тестийн чанарын баталгаа болохгүй.

## Хэсэг A: Амьд мутантуудын ангилал

Эхний хэмжилтэд 71 мутантаас **54 нь SURVIVED** (NO_COVERAGE 0). Доорх хүснэгтэд нэг мөрийн ижил шалтгаантай мутантуудыг нэгтгэв.

> **Тэмдэглэл ("replaced ... check with true/false"-ийг хэрхэн уншсан):** PIT байт-код дээр ажилладаг тул `javap -c`-ээр шалгахад "with true" нь тухайн нөхцөлт үсрэлтийг (jump) **хэзээ ч хийхгүй**, "with false" нь **үргэлж хийнэ** гэсэн утгатай. Энгийн `if (cond) return X;` дээр энэ нь эх кодын `cond`-ийг true/false болгосонтой ижил. Харин мөр 36, 48-д үсрэлтийн чиглэл эсрэг тул утгыг байт-кодоос тайлбарлав.

| Мөр | Мутаци (PIT-ийн тайлбар) | Тоо | Ангилал | Үндэслэл | Арга хэмжээ |
|---|---|---|---|---|---|
| 20 | changed conditional boundary ×2 (`score < 0` → `<= 0`, `score > 100` → `>= 100`) | 2 | Тест дутуу | 0 ба 100 нь хүчинтэй оноо боловч мутант дээр exception шиднэ; тестэд 0, 100 утга алга. | `letterGrade(0) == "F"`, `letterGrade(100) == "A"` |
| 23 | replaced return value with ""; changed conditional boundary (`>= 90` → `> 90`); replaced comparison check with true; …with false | 4 | Тест дутуу | `assertNotNull` нь `""`-г ч, буруу үсгийг ч хүлээн авдаг тул бодит зан төлөвийн өөрчлөлтийг барихгүй. | `assertEquals("A", letterGrade(95))`; зааг 90 → "A", 89.99 → "B" |
| 24 | ижил 4 төрөл (`>= 80`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 85 → "B"; зааг 80 → "B", 79.99 → "C" |
| 25 | ижил 4 төрөл (`>= 70`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 75 → "C"; зааг 70 → "C", 69.99 → "D" |
| 26 | ижил 4 төрөл (`>= 60`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 65 → "D"; зааг 60 → "D", 59.99 → "F" |
| 27 | replaced return value with "" | 1 | Тест дутуу | `""` нь `null` биш тул `assertNotNull` давна. | `assertEquals("F", letterGrade(30))` |
| 36 | removed conditional – replaced equality check with **true** ×4 (`"A"/"B"/"C"/"D".equals(...)` үсрэлт хийгдэхгүй → case-ийн бие алгасагдана) | 4 | Тест дутуу | A/B/C/D дүн голчид нэмэгдэхгүй болж голч буурдаг ч тест зөвхөн [0, 4] мужийг шалгадаг. | `gpa({95}) == 4.0`, `gpa({85}) == 3.0`, `gpa({75}) == 2.0`, `gpa({65}) == 1.0` |
| 36 | removed conditional – replaced equality check with **false** ×4 (`equals` шалгалтгүйгээр case руу шууд үсэрнэ) | 4 | **Equivalent** | `letterGrade` зөвхөн "A","B","C","D","F" буцаадаг бөгөөд hashCode 65–68 нь зөвхөн "A"–"D"-д таардаг тул тэр байрлалд `equals` үргэлж true — зан төлөв ЯГ ИЖИЛ. | Хасна (алах боломжгүй) |
| 36 | Changed switch default to be first case | 1 | **Equivalent** | Default (зөвхөн "F") case "A"-ийн `equals` шалгалт руу очих боловч `"F".equals("A")` false тул яг хуучин default руу буцна — зан төлөв ижил. | Хасна (алах боломжгүй) |
| 38 | Replaced double addition with subtraction (`total -= 3`) | 1 | Тест дутуу | `gpa({95, 85})` = 0.5 болж мужид багтсаар байна. | `assertEquals(3.0, gpa({85}))` |
| 40 | Replaced double addition with subtraction (`total -= 1`) | 1 | Тест дутуу | `gpa({75, 65})` = 0.5 болж мужид багтсаар байна. | `assertEquals(1.0, gpa({65}))` |
| 44 | replaced double return with 0.0d | 1 | Тест дутуу | 0.0 нь [0, 4] мужид багтдаг тул сул assertion барихгүй. | `assertEquals(3.5, gpa({95, 85}), 1e-9)` |
| 48 | changed conditional boundary ×2 (`gpa < 0` → `<= 0`, `credits < 0` → `<= 0`) | 2 | Тест дутуу | gpa = 0, credits = 0 нь хүчинтэй оролт боловч мутант дээр exception болно; тестэд эдгээр утга алга. | `scholarship(0.0, 0, false) == 0` (exception шидэхгүй) |
| 48 | removed conditional – replaced comparison check with true (`gpa < 0` шалгалт хасагдсан) | 1 | Тест дутуу | Сөрөг голч хүлээн авагдана, гэтэл сөрөг голчийн тест байхгүй. | `assertThrows(..., () -> scholarship(-0.1, 10, false))` |
| 51 | removed conditional – replaced equality check with true; …with false (`hasViolation`) | 2 | Тест дутуу | Зөрчилтэй оюутан 100, зөрчилгүй нь 0 авсан ч хоёул [0, 100]-д багтана. | `scholarship(4.0, 20, true) == 0`, `scholarship(3.9, 16, false) == 100` |
| 52 | replaced int return with 0; replaced comparison check with true ×2, …with false ×2; changed conditional boundary ×2 (`gpa >= 3.8`, `credits >= 15`) | 7 | Тест дутуу | 100-ийн оронд 0/70 (эсвэл эсрэгээр) буцаасан ч мужид багтана; зааг 3.8/15 шалгагдаагүй. | `(3.8, 15) == 100`, `(3.79, 15) == 70`, `(3.8, 14) == 70` |
| 53 | ижил 7 төрөл (`gpa >= 3.4`, `credits >= 12`, return 70) | 7 | Тест дутуу | Мөр 52-той ижил; зааг 3.4/12 шалгагдаагүй. | `(3.4, 12) == 70`, `(3.39, 12) == 50`, `(3.4, 11) == 50` |
| 54 | replaced int return with 0; changed conditional boundary; replaced comparison check with true; …with false | 4 | Тест дутуу | 50 ↔ 0 солигдсон ч мужид; зааг 3.0 шалгагдаагүй. | `(3.0, 5) == 50`, `(2.99, 5) == 0` |

**Дүн:** 54 амьд мутант = **49 тест дутуу** + **5 equivalent** (бүгд мөр 36-д, Java-гийн `String` switch-ийн компайлер үүсгэсэн далд кодонд). Иймд хамгийн өндөр боломжит Mutation Coverage = 66/71 ≈ 93%; equivalent-уудыг хассан Test Strength 100% байх ёстой.

**Ажиглалт:** "changed conditional boundary" (зааг утгын тест дутуу) болон "replaced return value / int return with 0" (assertion сул) хоёр нь амьд мутантуудын дийлэнхийг бүрдүүлж байна — Лекц 11-ийн "сул assertion + зааг утгагүй" гэсэн оношлогоотой яг таарч байна.
