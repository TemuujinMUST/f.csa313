# Лаб 11: Mutation Testing - PIT

- Нэр: Г. Тэмүүжин
- Оюутны код: B232270020

## java --version
```
java 17 2021-09-14 LTS
Java(TM) SE Runtime Environment (build 17+35-LTS-2724)
Java HotSpot(TM) 64-Bit Server VM (build 17+35-LTS-2724, mixed mode, sharing)
```

## maven --version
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
>> Generated 63 mutations Killed 17 (27%)
>> Mutations with no coverage 0. Test strength 27%
```

> **JDK-ийн тэмдэглэл:** Анх JDK 24-ээр (Homebrew-ийн default) ажиллуулахад 71 мутант гарсан. Шалтгаан нь `switch (letterGrade(s))` (String switch)-ийг javac 24 өөр байт-кодоор (нэг `lookupswitch` + 4 `equals` үсрэлт) компайлдаг бөгөөд PIT энэ хэлбэрийг шүүж чаддаггүй тул 8 нэмэлт мутант үүсгэдэг. JDK 17-ийн javac сонгодог хэлбэрээр (2 switch) компайлдаг тул PIT түүнийг шүүж, заавартай ижил **63** мутант гарна. Иймд бүх хэмжилтийг JDK 17-оор хийв:
> ```
> export JAVA_HOME=$(/usr/libexec/java_home -v 17)
> ```

| Хэмжүүр | Утга |
|---|---|
| Line Coverage | 25/25 (100%) |
| Branch Coverage (JaCoCo) | 38/41 (92%) |
| Mutation Coverage | 17/63 (27%) |
| Test Strength | 27% |

### Эхний ажиглалт

Line Coverage 100% гэдэг нь тестүүд кодын мөр бүрийг *ажиллуулсан* гэсэн үг боловч, Mutation Coverage ердөө 27% байгаа нь кодыг эвдсэн 63 мутантаас 46 нь ямар ч тест унагалгүй амьд үлдсэнийг харуулж байна. Өөрөөр хэлбэл тестүүд кодыг ажиллуулдаг ч `assertNotNull`, `assertTrue(0 <= x <= 100)` гэх мэт сул assertion-уудаас болж буцаасан утга буруу болсныг огт мэдэрдэггүй. Хамралт "код ажилласан уу?" гэдгийг, mutation score "тест алдааг барьж чадах уу?" гэдгийг хэмждэг тул өндөр хамралт нь тестийн чанарын баталгаа болохгүй.

## Хэсэг A: Амьд мутантуудын ангилал

Эхний хэмжилтэд 63 мутантаас **46 нь SURVIVED** (NO_COVERAGE 0). Доорх хүснэгтэд нэг мөрийн ижил шалтгаантай мутантуудыг нэгтгэв.

> **Тэмдэглэл ("replaced ... check with true/false"-ийг хэрхэн уншсан):** PIT байт-код дээр ажилладаг тул `javap -c`-ээр шалгахад "with true" нь тухайн нөхцөлт үсрэлтийг (jump) **хэзээ ч хийхгүй**, "with false" нь **үргэлж хийнэ** гэсэн утгатай. Энгийн `if (cond) return X;` дээр энэ нь эх кодын `cond`-ийг true/false болгосонтой ижил. Харин мөр 48-ийн `||` нөхцөлд үсрэлтийн чиглэл эсрэг тул утгыг байт-кодоос тайлбарлав.

| Мөр | Мутаци (PIT-ийн тайлбар) | Тоо | Ангилал | Үндэслэл | Арга хэмжээ |
|---|---|---|---|---|---|
| 20 | changed conditional boundary ×2 (`score < 0` → `<= 0`, `score > 100` → `>= 100`) | 2 | Тест дутуу | 0 ба 100 нь хүчинтэй оноо боловч мутант дээр exception шиднэ; тестэд 0, 100 утга алга. | `letterGrade(0) == "F"`, `letterGrade(100) == "A"` |
| 23 | replaced return value with ""; changed conditional boundary (`>= 90` → `> 90`); replaced comparison check with true; …with false | 4 | Тест дутуу | `assertNotNull` нь `""`-г ч, буруу үсгийг ч хүлээн авдаг тул бодит зан төлөвийн өөрчлөлтийг барихгүй. | `assertEquals("A", letterGrade(95))`; зааг 90 → "A", 89.99 → "B" |
| 24 | ижил 4 төрөл (`>= 80`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 85 → "B"; зааг 80 → "B", 79.99 → "C" |
| 25 | ижил 4 төрөл (`>= 70`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 75 → "C"; зааг 70 → "C", 69.99 → "D" |
| 26 | ижил 4 төрөл (`>= 60`) | 4 | Тест дутуу | Мөр 23-тай ижил. | 65 → "D"; зааг 60 → "D", 59.99 → "F" |
| 27 | replaced return value with "" | 1 | Тест дутуу | `""` нь `null` биш тул `assertNotNull` давна. | `assertEquals("F", letterGrade(30))` |
| 36 | Changed switch default to be first case (`default` → `case "A"` руу үсэрнэ) | 1 | Тест дутуу | "F" дүн голчид 0-ийн оронд 4 нэмдэг болох ч тест зөвхөн [0, 4] мужийг шалгадаг. | `assertEquals(0.0, gpa({40}))` |
| 38 | Replaced double addition with subtraction (`total -= 3`) | 1 | Тест дутуу | `gpa({95, 85})` = 0.5 болж мужид багтсаар байна. | `assertEquals(3.0, gpa({85}))` |
| 40 | Replaced double addition with subtraction (`total -= 1`) | 1 | Тест дутуу | `gpa({75, 65})` = 0.5 болж мужид багтсаар байна. | `assertEquals(1.0, gpa({65}))` |
| 44 | replaced double return with 0.0d | 1 | Тест дутуу | 0.0 нь [0, 4] мужид багтдаг тул сул assertion барихгүй. | `assertEquals(3.5, gpa({95, 85}), 1e-9)` |
| 48 | changed conditional boundary ×2 (`gpa < 0` → `<= 0`, `credits < 0` → `<= 0`) | 2 | Тест дутуу | gpa = 0, credits = 0 нь хүчинтэй оролт боловч мутант дээр exception болно; тестэд эдгээр утга алга. | `scholarship(0.0, 0, false) == 0` (exception шидэхгүй) |
| 48 | removed conditional – replaced comparison check with true (`gpa < 0` шалгалт хасагдсан) | 1 | Тест дутуу | Сөрөг голч хүлээн авагдана, гэтэл сөрөг голчийн тест байхгүй. | `assertThrows(..., () -> scholarship(-0.1, 10, false))` |
| 51 | removed conditional – replaced equality check with true; …with false (`hasViolation`) | 2 | Тест дутуу | Зөрчилтэй оюутан 100, зөрчилгүй нь 0 авсан ч хоёул [0, 100]-д багтана. | `scholarship(4.0, 20, true) == 0`, `scholarship(3.9, 16, false) == 100` |
| 52 | replaced int return with 0; replaced comparison check with true ×2, …with false ×2; changed conditional boundary ×2 (`gpa >= 3.8`, `credits >= 15`) | 7 | Тест дутуу | 100-ийн оронд 0/70 (эсвэл эсрэгээр) буцаасан ч мужид багтана; зааг 3.8/15 шалгагдаагүй. | `(3.8, 15) == 100`, `(3.79, 15) == 70`, `(3.8, 14) == 70` |
| 53 | ижил 7 төрөл (`gpa >= 3.4`, `credits >= 12`, return 70) | 7 | Тест дутуу | Мөр 52-той ижил; зааг 3.4/12 шалгагдаагүй. | `(3.4, 12) == 70`, `(3.39, 12) == 50`, `(3.4, 11) == 50` |
| 54 | replaced int return with 0; changed conditional boundary; replaced comparison check with true; …with false | 4 | Тест дутуу | 50 ↔ 0 солигдсон ч мужид; зааг 3.0 шалгагдаагүй. | `(3.0, 5) == 50`, `(2.99, 5) == 0` |

**Дүн:** 46 амьд мутант бүгд **тест дутуу**; equivalent мутант олдсонгүй — мутант бүр бодит зан төлөвийг өөрчилдөг бөгөөд түүнийг барих оролт (дээрх "Арга хэмжээ") байгаа. Иймд зорилт нь Mutation Coverage 63/63 (100%).

**Ажиглалт:** "changed conditional boundary" (зааг утгын тест дутуу) болон "replaced return value / int return with 0" (assertion сул) хоёр нь амьд мутантуудын дийлэнхийг бүрдүүлж байна — Лекц 11-ийн "сул assertion + зааг утгагүй" гэсэн оношлогоотой яг таарч байна.

## Хэсэг B: Тестүүдээ хүчтэй болгох

### B1 — Assertion-уудыг ЯГ утгын болгох

Шинэ оролт нэмэлгүйгээр, байсан оролтууд дээрх сул шалгалтуудыг яг утгын `assertEquals` болгов:

| Тест | Өмнө (сул) | Дараа (B1) |
|---|---|---|
| `letterGrade_returnsExactLetterForAllRanges` | `assertNotNull(letterGrade(95))` … | `assertEquals("A", letterGrade(95))`, 85→"B", 75→"C", 65→"D", 30→"F" |
| `gpa_returnsExactAverage` | `assertTrue(g >= 0 && g <= 4)` | `{95,85}` → 3.5, `{75,65}` → 1.5, `{40}` → 0.0 |
| `scholarship_returnsExactPercent` | `assertTrue(s >= 0 && s <= 100)` | `(3.9,16)`→100, `(3.5,13)`→70, `(3.1,5)`→50, `(2.0,1)`→0, зөрчилтэй→0 |

`results/pit-B1.txt`:
```
>> Line Coverage (for mutated classes only): 25/25 (100%)
>> Generated 63 mutations Killed 45 (71%)
>> Mutations with no coverage 0. Test strength 71%
```

B1-ийн дараа "replaced return value", "replaced int return with 0", MATH, switch мутантууд **бүгд алагдсан** (assertion сул байсныг баталж байна). Үлдсэн 18 амьд мутант:
- **changed conditional boundary ×13** — зааг утга (90, 80, 70, 60, 0, 100, 3.8/15, 3.4/12, 3.0, gpa 0, credits 0) тестлэгдээгүй;
- **replaced comparison check with true ×5** — мөр 48-ийн `gpa < 0` (сөрөг голчийн тест алга), мөр 52, 53-ийн gpa/credits нөхцөлүүд (нэг нөхцөл биелж, нөгөө нь биелээгүй оролт алга).

Эдгээрийг B2-ийн зааг утгын тестүүд алах ёстой.

### B2 — Зааг утгын тестүүд нэмэх

| Шинэ тест | Шалгах утгууд | Алах мутант (Хэсэг A-ийн мөр) |
|---|---|---|
| `letterGrade_boundaries_90_80_70_60` | 90→A, 89.99→B, 80→B, 79.99→C, 70→C, 69.99→D, 60→D, 59.99→F | 23–26 boundary |
| `letterGrade_validRangeEdges_0_and_100` | 0→F, 100→A | 20 boundary ×2 |
| `gpa_eachLetterGrade_mapsToExactPoints` | {95}→4, {85}→3, {75}→2, {65}→1, {30}→0 | 36–40 (switch-ийн үсэг бүр тусдаа) |
| `gpa_boundaryScores_allLetters` | {90, 80, 70, 60, 59.99} → 2.0 | 23–26, 36–40 |
| `scholarship_boundary_3_8_and_15` | (3.8, 15)→100, (3.79, 15)→70, (3.8, 14)→70 | 52 boundary ×2, true ×2 |
| `scholarship_boundary_3_4_and_12` | (3.4, 12)→70, (3.39, 12)→50, (3.4, 11)→50 | 53 boundary ×2, true ×2 |
| `scholarship_boundary_3_0` | (3.0, 5)→50, (2.99, 5)→0 | 54 boundary |
| `scholarship_violation_overridesTopTier` | (3.9, 16, true)→0, (3.9, 16, false)→100 | 51 |
| `scholarship_inputLimits_areValid` | gpa 0 → 0, gpa 4 → 100, credits 0 → 50 | 48 boundary ×2 |
| `scholarship_negativeGpa_throws` | gpa −0.1 → exception | 48 "replaced comparison check with true" (`gpa < 0`) |

`results/pit-B2.txt` (эцсийн):
```
>> Line Coverage (for mutated classes only): 25/25 (100%)
>> Generated 63 mutations Killed 63 (100%)
>> Mutations with no coverage 0. Test strength 100%
```

Хэсэг A-д "тест дутуу" гэж ангилсан 46 мутант бүгд алагдсан нь ангилал зөв байсныг баталж байна (equivalent мутант байгаагүй тул Test Strength 100%).

### Хэмжилтийн явц

| Хэмжилт | Killed / Generated | Mutation Coverage | Test Strength |
|---|---|---|---|
| Эхлэл (`pit-start.txt`) | 17 / 63 | 27% | 27% |
| B1 (`pit-B1.txt`) | 45 / 63 | 71% | 71% |
| B2 (`pit-B2.txt`, эцсийн) | 63 / 63 | **100%** | **100%** |

![Эцсийн PIT тайлан](pit-final.png)

## Хэсэг C: Гараар нэг мутант — PIT-гүйгээр

### C1 — `gpa >= 3.8` → `gpa > 3.8`

`scholarship()`-ийн 52-р мөрийг гараар өөрчилж (ROR, "changed conditional boundary"-тэй ижил мутаци) тестээ ажиллуулав:

```java
if (gpa > 3.8 && credits >= 15) return 100;   // эх нь: gpa >= 3.8
```

```bash
mvn test 2>&1 | tee results/mvn-test-manual-mutant.txt
git restore src/main      # мутацитай кодыг буцаасан, commit хийгээгүй
```

`results/mvn-test-manual-mutant.txt`:
```
[ERROR] Tests run: 16, Failures: 1, Errors: 0, Skipped: 0
[ERROR]   ScholarshipCalculatorTest.scholarship_boundary_3_8_and_15:111 expected: <100> but was: <70>
[INFO] BUILD FAILURE
```

- **Унасан тест:** `scholarship_boundary_3_8_and_15`
- **Алдааны мөр:** `ScholarshipCalculatorTest.java:111` — `assertEquals(100, calc.scholarship(3.8, 15, false));`
- **Тайлбар:** Голч яг 3.8 үед мутант `3.8 > 3.8 = false` болж 100%-ийн дүрмийг алгасан, дараагийн дүрмээр 70 буцаасан. B2-д нэмсэн зааг утгын тест (3.8, 15) энэ мутантыг барьсан — эхний сул багцын `assertTrue(0 <= s <= 100)` бол 70-ыг ч хүлээн авч мутант амьд үлдэх байсан (Лаб 9-ийн `> 60` алдаатай яг ижил төрөл).

### C2 — Өөрийн зохиосон EQUIVALENT мутант

`gpa()`-ийн switch-ийн хамгийн сүүлийн `default` салааны `break`-ийг устгах (statement deletion):

```java
case "D": total += 1; break;
default:  break;     // эх
default:  ;          // мутант — break устгагдсан
```

**Яагаад ямар ч тест барихгүй вэ:** `default` бол switch-ийн хамгийн сүүлийн салаа тул `break` байхгүй ч удирдлага "дараагийн case руу унах" газаргүй, шууд switch-ээс гарч давталтын дараагийн алхам руу очдог — зан төлөв ямар ч оролтод ЯГ ИЖИЛ.

> Харьцуулбал: `case "D"`-ийн `break`-ийг устгавал D дүн `default` руу унах боловч `default` юу ч хийдэггүй тул энэ нь мөн equivalent; харин `case "A"`-ийн `break`-ийг устгавал A дүн `case "B"` руу унаж 4+3 = 7 нэмэх тул алагдах (тест дутуу биш, жинхэнэ согог) мутант болно.

## Дүгнэлт

Энэ лабын гол сургамж бол хамралт ба тестийн чанар хоёр өөр зүйл гэдэг: эхний багц Line Coverage 100% (25/25) өгч байхад Mutation Coverage ердөө 27% (17/63) байсан. Хамралт зөвхөн "код ажилласан уу?" гэдгийг хэмждэг тул `assertNotNull` эсвэл `assertTrue(0 <= x <= 100)` гэх мэт юу ч бараг шалгадаггүй тест ч 100% хамралт өгч чаддаг. Харин mutation score "кодыг эвдвэл тест мэдрэх үү?" гэдгийг хэмждэг бөгөөд амьд үлдсэн мутант бүр тестийн яг аль газар сул байгааг (сул assertion эсвэл дутуу зааг утга) зааж өгдөг. Тестийн кодыг огт нэмэлгүйгээр зөвхөн assertion-уудыг яг утгын болгоход (B1) score 27% → 71% өсөж, дараа нь зааг утгын тестүүдийг нэмэхэд (B2) 100% хүрсэн — хамралт энэ бүх хугацаанд 100% хэвээр байсан. Мөн Хэсэг C-д `>=` → `>` гэсэн нэг тэмдэгтийн алдааг (Лаб 9-ийн согогтой ижил) зөвхөн зааг утгын тест барьж байгааг гараар баталсан. AI тест бичихдээ кодыг "дайрч өнгөрөх" тестийг маш хурдан үүсгэдэг тул хамралт өндөр боловч assertion нь сул, зааг утга дутуу байх эрсдэлтэй — яг энэ лабын эхний багц шиг. Иймд AI-ийн бичсэн тестийг хамралтаар биш mutation score-оор шүүх хэрэгтэй бөгөөд амьд мутантуудыг "энэ мутантыг алах тест бич" гэсэн тодорхой даалгавар болгон AI-д буцааж өгөх нь тестийн чанарыг баталгаажуулах үр дүнтэй арга юм. Эцэст нь, equivalent мутантыг таних, PIT-ийн тоо JDK-ийн хувилбараас хамаарч (71 vs 63) өөрчлөгдөж байсан зэрэг нь mutation score-ийг ч сохроор биш, хүний дүгнэлттэй хослуулж хэрэглэх ёстойг харуулсан.
