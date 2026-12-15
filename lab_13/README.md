# Лаб 13: Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

- Нэр: Г. Тэмүүжин
- Оюутны код: B232270020

## python3 --version
```
Python 3.14.0
```

## pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
```
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
```

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

### Ажиллуулсан командууд
```bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc \
        --output-path tests_pynguin --maximum-search-time 60 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json 2>&1 | tee results/covpct-pynguin.txt
```

### Үр дүн

| Хэмжүүр | Утга | Эх файл |
|---|---|---|
| Үүссэн тест | 28 (`test_0` … `test_27`) | `tests_pynguin/test_calc.py` |
| pytest | **27 passed, 1 xfailed** | `results/pytest-pynguin.txt` |
| Line % | **39/39 = 100.0%** | `results/cov-pynguin.json` → `results/covpct-pynguin.txt` |
| Branch % | **30/30 = 100.0%** | `results/cov-pynguin.json` → `results/covpct-pynguin.txt` |
| Pynguin-ийн өөрийн хэмжсэн хамралт | `calc, 1.0` | `pynguin-report/statistics.csv` |

`results/pynguin-run.txt`-д зөвхөн 9 ширхэг `Experienced timeout from test-case execution` WARNING мөр бий (Pynguin `-v`-гүй үед INFO лог хэвлэдэггүй). Эдгээр нь хайлтын үеийн зарим нэг тест-кейсийн ажиллуулалт хугацаа хэтэрсэн гэсэн анхааруулга бөгөөд үүсгэлтийг зогсоогоогүй: эцсийн тест файл бүрэн үүсч, хамралт 100% хүрсэн.

### Үүссэн тестүүдийн ажиглалт

**1. `test_0` — regression маягийн assertion**
```python
def test_0():
    var_0 = calc_.letter_grade(score=3.8)
    assert var_0 == "F"
```
Pynguin 3.8 гэсэн санамсаргүй тоог өгөөд кодын ОДООГИЙН гаралтыг (`"F"`) хуулж assert болгосон. Энэ нь «спецификацид 3.8 → F байх ёстой» гэж шалгаж байгаа биш, «өнөөдөр F буцааж байна, маргааш өөрчлөгдвөл анхааруулна» гэсэн regression тест юм. Хүн бол заагийн утгуудыг (59.99/60, 89.99/90, 100, 100.01) сонгож, `test_letter_grade_boundary_90_is_A` гэх мэт зорилгыг илэрхийлсэн нэр өгнө. Энд нэр нь `test_0`, хувьсагч нь `var_0` тул тест юуг баталж байгааг уншиж ойлгоход хэцүү.

**2. `test_5` / `test_2` — төрлийн мэдээлэлгүй тул «хачин» оролт**
```python
def test_5():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x01B\xb4")

def test_2():
    var_51 = calc_.gpa(scores={50})
    assert var_51 == pytest.approx(0.0, abs=0.01, rel=0.01)
```
`calc.py`-д type hint байхгүй тул Pynguin `bytes`, `set`, `lambda`, `dict`, `complex` зэрэг дурын төрлийг оролтоор өгч туршсан. `test_5`-д `bytes`-ийг давтахад `1, 66, 180` гэсэн бүхэл тоонууд гарч, 180 > 100 тул `letter_grade` ValueError өгдөг — тест ногоон боловч «хоосон жагсаалт → ValueError» гэсэн спекийн гэрээг БИШ, санамсаргүй зам шалгаж байна. Хүн бичсэн тест `gpa([])`-г шалгаж, жинхэнэ жагсаалтаар голчийг (`gpa([95, 85]) == 3.5`) шалгах байсан.

**3. `test_23` — өмнөх дуудлагын үр дүнг дараагийнх руу дамжуулсан**
```python
def test_23():
    var_56 = 4
    var_93 = calc_.scholarship(gpa_val=var_56, credits=var_56, has_violation=None)
    assert var_93 == 50
    var_94 = calc_.scholarship(gpa_val=var_56, credits=var_93, has_violation=[])
    assert var_94 == 100
```
Эхний дуудлагын үр дүн 50-ийг `credits` болгон дахин ашиглаж, `has_violation=[]` (falsy) өгснөөр 100-ийн салааг хамарсан. Хайлтын алгоритм (DynaMOSA) хамралтыг нэмэгдүүлэх хувьсагчийн дарааллыг санамсаргүй угсарсан бөгөөд «gpa ≥ 3.8, credits ≥ 15 → 100» гэдгийг ойлгосон биш. Assertion-ууд нь зөв боловч спекээс биш, кодын гаралтаас авсан.

**Хүний тесттэй ялгаа (товч):** Pynguin-ийн assertion-ууд нь *oracle-гүй* — кодын одоогийн зан төлөвийг хадгалдаг (regression). Хүн спекээс хүлээгдэх утгыг гаргаж, заагийн утгуудыг зориуд сонгож, утга учиртай нэр өгдөг. Pynguin оронд нь төрлийн хувьд хүчингүй олон оролт үүсгэдэг ч яг спекийн заагийг (жишээ нь `lab = 40/41`) онилдоггүй.

### `@pytest.mark.xfail(strict=True)` яагаад тавигдсан бэ? (`test_26`)
```python
@pytest.mark.xfail(strict=True)
def test_26():
    var_56 = 4
    var_96 = calc_.total_score(att=var_56, lab=var_56, quiz1=False, quiz2=var_56, exam=True)
    assert var_96 == 13
    var_97 = calc_.scholarship(gpa_val=var_56, credits=var_96, has_violation=None)
    assert var_97 == 70
    calc_.letter_grade(score="gy\x0c")
```
Сүүлийн мөрөнд `letter_grade`-д тэмдэгт мөр өгсөн тул `score < 0` харьцуулалт дээр Python өөрөө `TypeError: '<' not supported between instances of 'str' and 'int'` шиддэг. Pynguin кодонд `raise`-ээр ИЛ шидэгдсэн exception (`calc.py` дахь `ValueError`)-ийг «хүлээгдэж буй» гэж үзээд `pytest.raises` болгодог; харин кодод тодорхой бичигдээгүй, далд үүссэн exception (энд `TypeError`)-ийг «алдаа юм уу, буруу хэрэглээ юм уу — мэдэхгүй» гэж үзээд бүх тестийг `xfail(strict=True)`-ээр тэмдэглэдэг. Энэ нь **алдаа олсон гэсэн үг биш**: спек оноог тоо гэж тодорхойлсон тул `str` өгөх нь хүчингүй хэрэглээ, `TypeError` нь зөв хариу үйлдэл. `strict=True` нь хэрэв ирээдүйд код exception шидэхээ больвол XPASS → улаан болгож анхааруулна. Мөн нэг сул тал: тест бүхэлдээ xfail тул эхний хоёр `assert` (13, 70) унасан ч «xfailed» гэж харагдах тул тэдгээр нь бодитоор юу ч хамгаалахгүй.

### Асуулт: Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** Хамралт 100% байсан ч Pynguin нуугдсан алдааг олоогүй.

- Спек: `total_score`-д лаб **0-40**, бусад нь мужаас гадуур бол `ValueError`, буцаах утга **үргэлж 0-100**.
- Pynguin-ийн `total_score` дуудлагуудад лабын шалгалт хүртэл хүрсэн `lab`-ийн утгууд: `10, 2, 0, 1, 4` (хүчинтэй), `60` (`test_15`) ба `-2071.24` (`test_16`) (ValueError). Спекийн заагийн ойролцоох **40 < lab ≤ 50** мужаас нэг ч утга сонгогдоогүй.
- `lab=60` (`test_15`) нь `lab > 50` нөхцөлийн True салааг хамарсан тул branch coverage 100% болсон — гэхдээ 60 нь спекийн 40, кодын 50 зааг хоёулангаас нь гадуур тул спек ба кодын хоорондох зөрүүг ялгаж чадахгүй.
- **Алдаатай зан төлөвийг «зөв» гэж assert хийсэн тест байгаа юу?** Үгүй. Амжилттай `total_score`-ийн assertion-ууд нь `test_9` (=50), `test_10` (=10), `test_16` (=0), `test_26` (=13) — бүгд `lab ≤ 10`, үр дүн 0-100 дотор. Тиймээс Pynguin алдааг «хадгалж түгжээгүй» ч, алдаа засагдсан ч энэ багц яг адилхан ногоон хэвээр үлдэнэ — өөрөөр хэлбэл энэ алдаанд багц бүрэн **сохор**.
- Зарчмын хувьд ч олох боломжгүй: Pynguin спецификацийг (docstring) уншдаггүй, assertion-оо кодын одоогийн гаралтаас авдаг. Хэрэв `total_score(0, 45, 0, 0, 0)` гэж дуудсан бол `assert var == 45` гэж бичээд алдаатай зан төлөвийг «зөв» болгон түгжих байсан — «буруу» гэж хэлэх oracle түүнд байхгүй.

**Хамралт өндөр гарсан нь юу гэсэн үг вэ?** Line 100% / Branch 100% нь `calc.py`-ийн мөр бүр ажиллаж, `if` бүр True/False хоёр салаагаараа орсон гэсэн үг — гэхдээ буцаасан утга *спекийн дагуу зөв эсэхийг* огт хэлэхгүй. Хамралт бол «код ажилласан уу» гэсэн хэмжүүр, «зөв ажилласан уу» гэдгийг oracle (assertion) шийднэ; Лаб 9/11-д mutation testing-ээр харсан шиг 100% хамралттай багц ч заагийн (`>` ↔ `>=`, `40` ↔ `50`) алдааг алгасаж болно. Тиймээс Pynguin-ийн 100% нь «тест хангалттай» биш, «бүх зам дор хаяж нэг удаа ажилласан» гэдгийн баталгаа төдий.

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

### B1: Шинж чанарууд ба унасан гаралт

Тест файл: [`tests_hypothesis/test_properties.py`](tests_hypothesis/test_properties.py) — **18 шинж чанар**, Лекц 13-ын каталогоос **5 өөр төрөл**: муж/инвариант, гаралтын олонлог, алдааны гэрээ, метаморф, монотон. Oracle нь бүгд `calc.py`-гийн толгойн тайлбар (спецификаци).

| № | Шинж чанар (тест) | Төрөл | Утга |
|---|---|---|---|
| 1 | `test_letter_grade_in_valid_set` | Гаралтын олонлог | 0..100 → `{A,B,C,D,F}`-ийн нэг |
| 2 | `test_letter_grade_rejects_out_of_range` | Алдааны гэрээ | `score < 0` эсвэл `> 100` → `ValueError` |
| 3 | `test_letter_grade_monotone` | Монотон | оноо өсөхөд дүн буурахгүй |
| 4 | `test_gpa_in_range` | Муж / инвариант | `0 ≤ gpa ≤ 4` |
| 5 | `test_gpa_repeat_metamorphic` | Метаморф | `gpa([x]*n) == gpa([x])` |
| 6 | `test_gpa_permutation_metamorphic` | Метаморф | дарааллыг солиход голч өөрчлөгдөхгүй |
| 7 | `test_scholarship_in_valid_set` | Гаралтын олонлог | `{0, 50, 70, 100}`-ийн нэг |
| 8 | `test_scholarship_violation_always_zero` | Муж / инвариант | зөрчилтэй бол үргэлж 0 |
| 9 | `test_scholarship_monotone_in_gpa` | Монотон | credits тогтмол үед gpa өсөхөд тэтгэлэг буурахгүй |
| 10 | `test_scholarship_rejects_bad_gpa` | Алдааны гэрээ | gpa 0..4-өөс гадуур (доод/дээд) → `ValueError` |
| 11 | `test_scholarship_rejects_negative_credits` | Алдааны гэрээ | `credits < 0` → `ValueError` |
| 12 | `test_total_score_in_range_for_valid_inputs` | Муж / инвариант | бүх талбар спекийн мужид бол `0 ≤ total ≤ 100` |
| 13 | `test_total_score_additive_metamorphic` | Метаморф | нэг талбарыг мужид нь `d`-ээр нэмэхэд нийлбэр яг `d`-ээр өснө |
| 14–18 | `test_total_score_rejects_{att,lab,quiz1,quiz2,exam}_out_of_range` | Алдааны гэрээ | **талбар бүрд** тусдаа: тухайн НЭГ талбар мужаас гадуур, бусад нь мужид → `ValueError` |

**Алдааны гэрээг талбар бүрд өргөн мужаар шалгасан арга.** `invalid(lo, hi)` стратеги нь спекийн мужаас **доош** (`lo-1000 … lo`) БА **дээш** (`hi … hi+1000`) утгуудыг бүхэл болон бутархай хэлбэрээр үүсгэнэ. Бусад дөрвөн талбарыг `valid(lo, hi)`-аар яг спекийн мужид үүсгэнэ. Иймээс «бусад нь хүчинтэй» нөхцөл тохиолдлоор биш, үргэлж биелнэ. Таван талбарыг бүгдийг нэгэн зэрэг өргөн мужаас үүсгэвэл ихэнх жишээ өөр талбар дээр `ValueError` өгч «зөв татгалзсан» мэт болдог тул алдаа ховор олддог. Талбар бүрийг тусад нь шалгаснаар энэ асуудал арилна.

**Найдвартай эсэхийг шалгасан:** `.hypothesis/` санг устгаж (өмнөх олдворыг ашиглахгүйгээр) 20 удаа дараалан ажиллуулахад **20/20** удаа яг `test_total_score_rejects_lab_out_of_range` унаж, бусад 17 нь ногоон байв.

### Унасан гаралт ба хумисан сөрөг жишээ

```bash
pytest tests_hypothesis 2>&1 | tee results/hypothesis-bug.txt
```
Үр дүн ([`results/hypothesis-bug.txt`](results/hypothesis-bug.txt)): **1 failed, 17 passed**.

```
FAILED tests_hypothesis/test_properties.py::test_total_score_rejects_lab_out_of_range
E       Failed: DID NOT RAISE <class 'ValueError'>
E       Failing test case: test_total_score_rejects_lab_out_of_range(
E           # The test always failed when commented parts were varied together.
E           att=0,  # or any other generated value
E           lab=41,
E           quiz1=0,  # or any other generated value
E           quiz2=0,  # or any other generated value
E           exam=0,  # or any other generated value
E       )
E       Explanation:
E           These lines were always and only run by failing test cases:
E               .../lab_13/calc.py:64
```

**Сөрөг жишээ: `total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0)`** — `ValueError` шидэх ёстой байтал `41` буцаасан.

**Спецификацитай харьцуулсан тайлбар:**
- Спек: *«лаб 0-40 … гадуур бол ValueError»*. `lab = 41` нь спекийн дээд заагаас (40) яг 1-ээр давсан **хамгийн жижиг хүчингүй бүхэл утга**. Hypothesis shrinking-ээр олон жишээг ийм хамгийн энгийн хэлбэрт хумьсан: бусад талбар бүгд `0` бөгөөд «# or any other generated value» гэсэн тайлбар нь алдаа тэдгээрээс хамаарахгүй, зөвхөн `lab`-аас хамаардгийг харуулна.
- Код: `calc.py:62` — `if lab < 0 or lab > 50:`. Дээд зааг нь спекийн **40 биш 50** тул `40 < lab ≤ 50` мужийн утгууд татгалзагдахгүй, нийлбэрт шууд нэмэгддэг. Кодын алдааны мессеж хүртэл «Лаб 0-40 хооронд» гэсэн тул спек ба мессеж нь хоорондоо тохирч байгаа бөгөөд зөвхөн нөхцөл буруу.
- Hypothesis-ийн «Explanation» хэсэг `calc.py:64` (сорилын шалгалт)-ыг заасан. Энэ тестэд ногоон жишээ бүр лабын шалгалт дээр (мөр 62–63) `ValueError`-аар зогсдог. Зөвхөн лабын шалгалтыг буруугаар давсан утга л мөр 64 хүрдэг тул энэ нь алдаа яг мөр 62-ын нөхцөлд байгааг шууд зааж байна.
- Үр дагавар: спекийн *«Буцаах утга ҮРГЭЛЖ 0-100 хооронд»* гэсэн инвариант ч зөрчигдөнө — жишээ нь `total_score(10, 50, 10, 10, 30) == 110`.

**Ногоон шинж нь алдаагүйн баталгаа биш.** №12 `test_total_score_in_range_for_valid_inputs` («үр дүн 0–100») ногоон гарсан. Учир нь оролтыг спекийн мужаас (лаб 0..40) үүсгэсэн тул `40 < lab ≤ 50` муж хэзээ ч үүсгэгдэхгүй. Энэ нь багшийн хэмжилттэй ижил дүгнэлт: шинж чанар хэр сайн болох нь **оролтын стратеги** алдаатай мужийг хамарч байгаа эсэхээс шууд хамаарна. Мөн Pynguin 100% хамралттай байсан ч энэ алдааг олоогүй бол Hypothesis спекээс бичсэн oracle (`ValueError` гарах ЁСТОЙ) ба заагийн хажуугийн оролтын ачаар олсон.

### B2: Сөрөг жишээг тогтоох — `@example` + `xfail(strict=True)`

```python
@pytest.mark.xfail(
    strict=True,
    reason="calc.py алдаа: total_score лабын дээд зааг 50 (спек 0-40) — "
    "lab=41 үед ValueError шидэхгүй, 41 буцаана",
)
@given(att=valid(*SPEC["att"]), lab=invalid(*SPEC["lab"]), ...)
@example(att=0, lab=41, quiz1=0, quiz2=0, exam=0)
def test_total_score_rejects_lab_out_of_range(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)
```

- **`@example`** — Hypothesis тест бүрийн эхэнд тодорхой жишээг үргэлж ажиллуулдаг тул `.hypothesis/` сангүй шинэ clone дээр ч алдаа 100% давтагдана. Шалгасан: санг устгаж 10 удаа ажиллуулахад 10/10 `17 passed, 1 xfailed`.
- **`strict=True`** — алдаа засагдвал (XPASS) тест улаан болж, xfail-ийг арилгахыг сануулна.

```bash
pytest tests_hypothesis --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-hypothesis.json 2>&1 | tee results/pytest-hypothesis.txt
python covpct.py results/cov-hypothesis.json 2>&1 | tee results/covpct-hypothesis.txt
```

| Хэмжүүр | Утга | Эх файл |
|---|---|---|
| Шинж чанар | 18 | `tests_hypothesis/test_properties.py` |
| pytest | **17 passed, 1 xfailed** | `results/pytest-hypothesis.txt` |
| Line % | **37/39 = 94.9%** | `results/cov-hypothesis.json` → `results/covpct-hypothesis.txt` |
| Branch % | **28/30 = 93.3%** | `results/cov-hypothesis.json` → `results/covpct-hypothesis.txt` |
| Missing | `calc.py` мөр 41, 63 | `results/pytest-hypothesis.txt` |

**Дутуу мөрүүдийн тайлбар:**
- **Мөр 41** (`gpa([])` → `ValueError`): хоосон жагсаалт нь ганц тодорхой тохиолдол тул санамсаргүй үүсгэлтэд тохиромжгүй, шинж чанар болгож бичээгүй. Бүх gpa шинж `min_size=1` жагсаалт үүсгэдэг.
- **Мөр 63** (`raise ValueError("Лаб 0-40 хооронд")`): B1-д энэ мөр хамрагдаж байсан. Гэхдээ `@example` унахад Hypothesis санамсаргүй үүсгэлт хийлгүй тэр даруй алдааг мэдээлдэг (шалгасан: унасан `@example`-тэй туршилтын тест 1 л удаа дуудагдсан). Тиймээс xfail болсон лабын шинж `lab = -5` эсвэл `lab = 60` зэрэг утгыг үүсгэхээ больсон. Лабын доод/дээд хүчингүй утгыг өгдөг өөр шинж байхгүй тул мөр 63 хамрагдаагүй. Энэ нь сонирхолтой зөрчил: **алдааг ОЛСОН** багцын хамралт **алдааг олоогүй** Pynguin-ийнхоос (100%) бага байна. Хамралтын тоо алдаа илрүүлэх чадварыг хэмждэггүйн бас нэг жишээ.

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

AI тус бүрд `calc.py`-г (толгойн тайлбар = спецификацитай нь) бүтнээр нь өгч pytest тест бичүүлэв. Улаан тест бүрийг спецификацитай тулгаж ангилсан: **(1) AI буруу** (hallucination) → засах/хасах; **(2) Код буруу** → тестийг үлдээж `xfail(strict=True)`.

### AI 1 — Claude Opus 5.5 (`claude-opus-5-5`, Anthropic)

Prompt-ууд (нэр, загвар, огноо 2026-12-15): [`prompts/ai1.md`](prompts/ai1.md). Тестүүд: [`tests_ai1/test_calc.py`](tests_ai1/test_calc.py) (prompt 1), [`tests_ai1/test_calc_iter1.py`](tests_ai1/test_calc_iter1.py) (prompt 2, давталт).

**Prompt 1 → анхны ажиллуулалт** ([`results/pytest-ai1-initial.txt`](results/pytest-ai1-initial.txt)): 58 тест, **1 failed, 57 passed**. Claude хүлээгдэх утга бүрийг спекээс авсан (заагийн утгууд 89.99/90, 3.79/3.8, 14/15 кредит, талбар бүрийн `-1` ба `max+1`, parametrize).

#### Засварын бүртгэл (улаан тест бүр)

| Тест | Алдааны мөр | Аль нь буруу? | Юу хийсэн |
|---|---|---|---|
| `test_calc.py::test_total_score_field_out_of_range_raises[lab-41]` | `tests_ai1/test_calc.py:144` — `Failed: DID NOT RAISE <class 'ValueError'>`; шалтгаан `calc.py:62` `if lab < 0 or lab > 50:` | **Код** — спек «лаб 0-40, гадуур бол ValueError». AI-гийн хүлээлт зөв. | Тестийг **устгаагүй**. `pytest.param("lab", 41, marks=pytest.mark.xfail(strict=True, reason=...))` |
| `test_calc_iter1.py::test_total_score_lab_above_spec_raises[40.01]`, `[45]`, `[50]` (давталтаар нэмэгдсэн) | `DID NOT RAISE ValueError` — мөн л `calc.py:62` | **Код** — 40 < lab ≤ 50 муж спекээр хүчингүй | Эхнээс нь `xfail(strict=True)`-тэй бичсэн |

**Hallucination (AI буруу) тест: 0.** Claude-ийн бүх 57 ногоон хүлээлт спектэй таарсан, байхгүй функц дуудаагүй, буруу oracle зохиогоогүй. Засах, хасах шаардлагатай тест гараагүй.

Шалгасан: `calc.py`-гийн хуулбарт (scratch хавтсанд) `lab > 50` → `lab > 40` болгож ажиллуулахад 4 xfail бүгд `XPASS(strict)` → **FAILED** болсон. Иймд алдаа засагдвал багц үүнийг шууд мэдээлнэ.

#### Хэмжүүрээр давтах (Лекц 13, слайд 25)

Давталтын өмнө хамралт аль хэдийн **100% / 100%**, `term-missing`-ийн **Missing багана хоосон** байв. Тиймээс «хамрагдаагүй мөрүүдийг хамр» гэсэн prompt-д AI-д өгөх зүйл үлдээгүй. Лекцийн мөчлөгийн дараагийн хэмжүүр болох mutation testing-ийг (алхам 5–6: `mutmut run` → «энэ мутант амьд үлдлээ — алах тест бич») ашиглав.

| | Тест | Line % | Branch % | mutmut (killed / нийт) | Эх файл |
|---|---|---|---|---|---|
| Давталтын **өмнө** | 57 passed, 1 xfailed | **39/39 = 100.0%** | **30/30 = 100.0%** | **80/107 = 74.8%** (27 амьд) | `results/cov-ai1-before.json`, `results/covpct-ai1-before.txt`, `results/mutmut-ai1-before.txt` |
| Давталтын **дараа** | 72 passed, 4 xfailed | **39/39 = 100.0%** | **30/30 = 100.0%** | **99/107 = 92.5%** (8 амьд) | `results/cov-ai1-after.json`, `results/covpct-ai1-after.txt`, `results/mutmut-ai1-after.txt` |

Prompt 2-т өгсөн 27 амьд мутант ба Claude-ийн хариу:
- **`lab > 50` → `lab >= 50`, `lab > 51` (2):** prompt 1-ийн тестүүд лабыг зөвхөн `-1, 0, 20, 40, 41`-ээр шалгасан тул `41..51` муж огт туршигдаагүй байв. Claude спекийн дагуу `40.01, 45, 50` (ValueError ёстой → кодын алдаагаар xfail) ба `50.01, 51, 60` утгуудыг нэмсэн. `lab=50`-ийн xfail тест `>= 50` мутант дээр XPASS(strict) болж, `51` нь `> 51` мутант дээр унаж хоёуланг нь алсан.
- **`total_score`-ийн 16 ба `letter_grade`-ийн 1 мессежийн мутант:** анхны тестүүд «ValueError гарсан уу» гэдгийг л шалгаж, **ямар шалгалт** шидсэнийг мэддэггүй байв. Claude мессеж нь тухайн талбарын нэр ба **спекийн мужаар** эхэлж байгааг (`"Ирц 0-10"`, `"Лаб 0-40"`, `"Сорил 0-10"`, `"Шалгалт 0-30"`, `"0-100"`) шалгасан тест нэмж 17-г нь алсан.
- **Амьд үлдсэн 8 (`gpa`-ийн 4, `scholarship`-ийн 4):** `"Дүнгүй голч бодох боломжгүй"` ба `"Буруу оролт"` мессежүүд спекийн ямар ч мэдээлэл агуулдаггүй тул тэдгээрийн яг үгийг тогтоох нь хэт нарийн (over-specified) тест болно. Иймээс зориуд алаагүй, эдгээр нь спекийн хувьд эквивалент мутант.

Дүгнэлт: давталт **хамралтыг өөрчлөөгүй** (100% → 100%) боловч mutation score-ийг **74.8% → 92.5%** болгож, нуугдсан алдааны мужийг (41–50) илүү нарийн тогтоосон. 100% хамралт нь «тестүүд хангалттай» гэсэн үг биш гэдгийг Хэсэг A-тай адил дахин харууллаа.

> `mutmut`-ийг репогийн `pyproject.toml`-ыг өөрчлөхгүйн тулд түр хуулбар хавтсанд ажиллуулсан: `calc.py`, `pyproject.toml`, `tests_ai1/`-г хуулж, `pytest_add_cli_args_test_selection = ["tests_ai1/"]` болгоод `mutmut run` → `mutmut results` → `mutmut show calc.x_total_score__mutmut_13` (мутант бүрээр). Гаралт нь `results/mutmut-ai1-*.txt`.

#### AI 1 нуугдсан алдааг олсон уу?

**Тийм — анхны prompt-оор шууд.** `test_total_score_field_out_of_range_raises[lab-41]` нь `total_score(5, 41, 5, 5, 15)` ValueError шидэх ёстой гэж хүлээсэн боловч код 71 буцаасан. Олж чадсан шалтгаан нь **спецификацийг өгсөн** явдал: Claude хүлээгдэх утгыг кодоос биш docstring-ийн «лаб 0-40»-өөс гаргаж, талбар бүрийн заагаас яг `+1` (`41`)-ийг сонгосон. Хэрэв зөвхөн кодыг өгсөн бол AI заагийг кодын `lab > 50`-аас уншиж, `41`-ийг хүчинтэй гэж үзэх байсан. Ингэвэл Pynguin-ий адил одоогийн (алдаатай) зан төлөвийг «зөв» гэж баталгаажуулах эрсдэлтэй байв. Кодын мессеж `"Лаб 0-40 хооронд"` ба нөхцөл `> 50` хоорондоо зөрж буй нь спек ба кодыг хоёуланг нь уншсан LLM-д харагдах дохио юм.

### AI 2 — ChatGPT, GPT-5.6 Luna (OpenAI)

Prompt-ууд (нэр, загвар, огноо 2026-12-15, ChatGPT-ийн хариуны хураангуйтай): [`prompts/ai2.md`](prompts/ai2.md). Тестүүд: [`tests_ai2/test_calc.py`](tests_ai2/test_calc.py) (prompt 1), [`tests_ai2/test_calc_iter1.py`](tests_ai2/test_calc_iter1.py) (prompt 2, давталт). AI 1-тэй шударга харьцуулахын тулд **хоёр prompt-ыг үг үсгийн яг ижил** өгсөн. ChatGPT-ийн файлуудыг өөрчлөлтгүй хуулж, зөвхөн кодын алдаанд унасан кейсүүдэд `xfail(strict=True)` нэмсэн.

**Prompt 1 → анхны ажиллуулалт** ([`results/pytest-ai2-initial.txt`](results/pytest-ai2-initial.txt)): 52 тест, **1 failed, 51 passed**. ChatGPT өөрөө ажиллуулаад «51 Passed, 1 Failed» гэж мэдээлсэн нь манай ажиллуулалттай таарсан. Мөн унасан тест нь кодын алдааг илрүүлсэн гэж зөв тайлбарласан.

#### Засварын бүртгэл (улаан тест бүр)

| Тест | Алдааны мөр | Аль нь буруу? | Юу хийсэн |
|---|---|---|---|
| `test_calc.py::test_total_score_rejects_components_outside_specified_ranges[scores3]` — `total_score(0, 40.01, 0, 0, 0)` | `tests_ai2/test_calc.py:141` — `Failed: DID NOT RAISE <class 'ValueError'>`; шалтгаан `calc.py:62` `if lab < 0 or lab > 50:` | **Код** — спек «лаб 0-40, гадуур бол ValueError» | Тестийг **устгаагүй**. `pytest.param(..., marks=pytest.mark.xfail(strict=True, reason=...))` |
| `test_calc_iter1.py::test_total_score_rejects_lab_above_specified_upper_boundary[just-above-spec-limit]` (lab=40.01) | `tests_ai2/test_calc_iter1.py:29` — `DID NOT RAISE ValueError` (`results/pytest-ai2-iter1-initial.txt`) | **Код** — мөн л `calc.py:62` | `marks=_BUG` (`xfail(strict=True)`) |
| `test_calc_iter1.py::test_total_score_rejects_lab_above_specified_upper_boundary[at-reported-50-boundary]` (lab=50) | `tests_ai2/test_calc_iter1.py:29` — `DID NOT RAISE ValueError` | **Код** — мөн л `calc.py:62` | `marks=_BUG` (`xfail(strict=True)`) |

**Hallucination (AI буруу) тест: 0.** ChatGPT-ийн 51 + 2 ногоон хүлээлтийг спекээр тулгаж шалгасан (жишээ нь `gpa([70, 60, 0]) = (2+1+0)/3 = 1.0`, `gpa([100, 89.99, 79.99, 69.99, 59.99]) = 2.0`). Бүгд спектэй таарч, алдаатай зан төлөвийг «зөв» гэж батласан тест байхгүй. Нэг жижиг алдаа нь **тестэд биш тайлбарт** гарсан: ChatGPT «`lab >= 50` мутантыг устгасан гэж тооцох боломжгүй» гэсэн. Гэвч `lab=50` тест `xfail(strict=True)` тул мутант дээр XPASS болж унадаг бөгөөд mutmut түүнийг **killed** гэж тоолсон (`results/mutmut-ai2-after.txt`-ийн амьд жагсаалтад `mutmut_13` байхгүй).

Шалгасан: `calc.py`-гийн хуулбарт (scratch хавтсанд) `lab > 50` → `lab > 40` болгоход 3 xfail бүгд `XPASS(strict)` → **FAILED** болсон.

#### Хэмжүүрээр давтах

Давталтын өмнө хамралт **100% / 100%**, Missing хоосон байсан тул AI 1-ийн адил mutmut-ийн 27 амьд мутантыг AI-д өгсөн.

| | Тест | Line % | Branch % | mutmut (killed / нийт) | Эх файл |
|---|---|---|---|---|---|
| Давталтын **өмнө** | 51 passed, 1 xfailed | **39/39 = 100.0%** | **30/30 = 100.0%** | **80/107 = 74.8%** (27 амьд) | `results/cov-ai2-before.json`, `results/covpct-ai2-before.txt`, `results/mutmut-ai2-before.txt` |
| Давталтын **дараа** | 53 passed, 3 xfailed | **39/39 = 100.0%** | **30/30 = 100.0%** | **82/107 = 76.6%** (25 амьд) | `results/cov-ai2-after.json`, `results/covpct-ai2-after.txt`, `results/mutmut-ai2-after.txt` |

- **`lab >= 50`, `lab > 51` (2):** ChatGPT `lab = 40` (хүчинтэй), `40.01, 50, 51` (ValueError) тест нэмж хоёуланг нь алсан.
- **25 мессежийн мутант:** ChatGPT «docstring мессежийн агуулгыг тодорхойлоогүй» гэж үзэн **нэгийг ч алаагүй** бөгөөд зөвхөн exception-ий төрлийг шалгасан. Энэ нь AI 1 (Claude)-ээс ялгаатай: Claude спекийн мэдээлэл агуулсан хэсгийг (талбарын нэр + спекийн муж, жишээ нь `"Лаб 0-40"`) шалгаж 17-г алсан. Харин спекийн мэдээлэлгүй 8 мессежийг ChatGPT-ийн адил зориуд үлдээсэн.

#### AI 2 нуугдсан алдааг олсон уу?

**Тийм — анхны prompt-оор шууд.** `total_score(0, 40.01, 0, 0, 0)` ValueError шидэх ёстой гэж хүлээсэн боловч код `40.01` буцаасан. Мөн ChatGPT өөрийн хариундаа шалтгааныг (`calc.py`-д 50, спекэд 40) зөв тайлбарлаж, `calc.py`-г өөрчлөөгүй. AI 1-ийн адил энэ нь **спецификацийг өгсний** ачаар боломжтой болсон: хүлээгдэх утгыг кодоос биш docstring-ийн «лаб 0-40»-өөс гаргасан. ChatGPT заагаас `+0.01` (`40.01`), Claude `+1` (`41`)-ийг сонгосон. Хоёулаа 40 < lab ≤ 50 «алдаатай муж» дотор тул алдааг барьсан.

### AI 1 ба AI 2-ын товч харьцуулалт

| | AI 1 — Claude Opus 5.5 | AI 2 — ChatGPT GPT-5.6 Luna |
|---|---|---|
| Prompt 1 тест | 58 (57 passed, 1 failed) | 52 (51 passed, 1 failed) |
| Hallucination | 0 | 0 (тайлбарт 1 буруу дүгнэлт: `>= 50` мутант) |
| Нуугдсан алдаа (prompt 1) | **Олсон** — `lab=41` | **Олсон** — `lab=40.01` |
| Давталтын дараа: тест | 72 passed, 4 xfailed | 53 passed, 3 xfailed |
| Line / Branch (дараа) | 100.0% / 100.0% | 100.0% / 100.0% |
| mutmut (өмнө → дараа) | 74.8% → **92.5%** | 74.8% → **76.6%** |
| Мессежийн мутантад хандсан байдал | спекийн мэдээлэлтэй 17-г алсан, 8-г үлдээсэн | 25-г бүгдийг «спекэд байхгүй» гэж үлдээсэн |

Хоёр AI ижил prompt-оор, ижил хамралттай (100%), ижил mutation score-тойгоор (74.8%) эхэлсэн. Ялгаа нь давталтад гарсан: «спекэд байхгүй зүйлийг хэт нарийн бүү тогтоо» гэсэн заавраас Claude «мессежийн спекийн мэдээлэлтэй хэсэг (талбар + муж) тогтоож болно» гэж, ChatGPT «мессежийг огт шалгахгүй» гэж дүгнэсэн. Хоёулаа хамгаалагдах шийдэл боловч хамралт хоёуланд 100% хэвээр байхад mutation score нь эдгээр шийдлийн ялгааг л харуулж байна.

## Харьцуулалт ба дүгнэлт

### Гурван аргын нэгдсэн хүснэгт

Тоо бүр `results/`-ийн файлаас авсан (AI-ууд давталтын **дараах** тоогоор). Line/Branch нь `python covpct.py results/cov-*.json`-ийн гаралт. Mutation score нь нэмэлт даалгавар 1-ийн `mutmut` гаралт.

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? | Тест (pytest) | Mutation score (killed / 107) | Эх файл |
|---|---|---|---|---|---|---|
| Pynguin | **100.0%** (39/39) | **100.0%** (30/30) | **Үгүй** — `40 < lab ≤ 50` мужаас нэг ч оролт үүсгээгүй | 27 passed, 1 xfailed | 56 = **52.3%** | `results/cov-pynguin.json`, `results/pytest-pynguin.txt`, `results/mutmut-pynguin.txt` |
| Hypothesis | **94.9%** (37/39) | **93.3%** (28/30) | **Тийм** — сөрөг жишээ `total_score(0, 41, 0, 0, 0)` | 17 passed, 1 xfailed | 59 = **55.1%** | `results/cov-hypothesis.json`, `results/hypothesis-bug.txt`, `results/mutmut-hypothesis.txt` |
| AI 1 (Claude Opus 5.5) | **100.0%** (39/39) | **100.0%** (30/30) | **Тийм** — prompt 1, `lab=41` | 72 passed, 4 xfailed | 99 = **92.5%** | `results/cov-ai1-after.json`, `results/pytest-ai1-after.txt`, `results/mutmut-ai1-after.txt` |
| AI 2 (ChatGPT GPT-5.6 Luna) | **100.0%** (39/39) | **100.0%** (30/30) | **Тийм** — prompt 1, `lab=40.01` | 53 passed, 3 xfailed | 82 = **76.6%** | `results/cov-ai2-after.json`, `results/pytest-ai2-after.txt`, `results/mutmut-ai2-after.txt` |

**Нэмэлт даалгавар 1 — mutation шүүлтүүр (mutmut 3.10.0).** Хамралтын хүснэгттэй **зөрж** байна. Алдааг олсон Hypothesis хамралтаар хамгийн бага ч mutation score-оор Pynguin-ээс дээгүүр. 100% хамралттай гурван багцын mutation score 52.3%-аас 92.5% хүртэл хэлбэлзэж байна.
- **Pynguin (51 амьд):** 25 мессежийн мутантаас гадна бүх заагийн мутант амьд үлдсэн (`score >= 90` → `> 90`/`>= 91`, `gpa_val >= 3.8` → `> 3.8`, `credits >= 15` → `>= 16`, `att > 10` → `> 11`, `/ len` → `* len` …). Санамсаргүй сонгосон утгууд (`3.8`-ийг `letter_grade`-д, `4` кредит) заагийн яг дээр буудаггүй. Мөр бүрийг хамарсан ч зааг бүрийг шалгаагүй.
- **Hypothesis (48 амьд):** шинж чанарууд **харьцааг** шалгадаг (олонлогт багтах, монотон, метаморф), яг босгыг биш. Тиймээс `score >= 90` → `>= 91` эсвэл `gpa_val >= 3.8` → `>= 4.8` зэрэг мутант бүх шинжийг биелүүлсээр амьд үлдэнэ. Лабын шинж B2-т xfail болж, `@example` унахад үүсгэлтээ зогсоодог тул `lab` мутантууд (`lab < 0 and lab > 50` орно) мөн амьд үлдсэн. Hypothesis санамсаргүй үүсгэдэг тул энэ тоо ажиллуулалт бүрт бага зэрэг өөрчлөгдөж болно.
- **AI 1 (8 амьд) / AI 2 (25 амьд):** заагийн мутантуудыг бүгдийг алсан. Учир нь хоёулаа спекийн заагийг (89.99/90, 3.79/3.8, 14/15, 11/12) зориуд сонгосон. Ялгаа нь зөвхөн мессежийн мутантад байгаа.
- `mutmut`-ийг репогийн `pyproject.toml`-ыг өөрчлөхгүйн тулд түр хуулбар хавтсанд, `pytest_add_cli_args_test_selection`-ийг багц бүрээр (`["tests_pynguin/"]`, `["tests_hypothesis/"]`, `["tests_ai1/"]`, `["tests_ai2/"]`) сольж ажиллуулсан.

### Дүгнэлт

Нуугдсан алдааг (`total_score`-ийн лабын дээд зааг кодод 50, спекэд 40) спецификацийг oracle болгон ашигласан гурван арга (Hypothesis, Claude, ChatGPT) бүгд олсон бол спекийг уншдаггүй Pynguin 100% хамралттай байсан ч олоогүй. Pynguin нь гар оролцоогүйгээр хамралтыг хурдан 100% хүргэж, `bytes`, `set`, `lambda` зэрэг ер бусын оролтоор кодын бат бөх байдлыг шалгахад сайн боловч assertion-ууд нь одоогийн зан төлөвийг тэмдэглэдэг regression oracle тул «буруу»-г таньж чаддаггүй. Hypothesis нь нэг шинж чанараар олон зуун оролт шалгаж, сөрөг жишээг `lab=41` хүртэл хумьж дебаг хийхэд бэлэн болгодог ч үр дүн нь оролтын стратегиас бүрэн хамаардаг — зөвхөн спекийн мужаас үүсгэсэн «үр дүн 0–100» шинж ногоон байсан. LLM-үүд спекийг уншиж заагийн утгыг (`41`, `40.01`) өөрсдөө сонгон, уншигдахуйц тестийг анхны prompt-оор бичсэн бөгөөд hallucination тест гараагүй ч гаралтыг өөрөө ажиллуулж спекээр тулгах шаардлагатай хэвээр (ChatGPT-ийн mutmut-ийн тухай тайлбар буруу байв). Хамралт өндөр нь алдаа олдоно гэсэн үг **биш**: Pynguin, AI 1, AI 2 гурвуулаа 100%/100% хамралттай ч алдаа олдсон эсэх болон mutation score (52.3%, 92.5%, 76.6%) нь эрс ялгаатай, харин алдааг олсон Hypothesis-ийн хамралт хамгийн бага (94.9%/93.3%) байв. Энэ нь Лекц 9-ийн «хамралт нь код ажилласан эсэхийг хэмждэг, зөв ажилласан эсэхийг oracle шийднэ» гэсэн дүгнэлт, Лекц 11-ийн «mutation score нь oracle-ийн хүчийг илүү сайн тусгадаг» гэсэнтэй нийцнэ. Гэхдээ mutation score ч бүрэн хэмжүүр биш: mutmut `lab > 40` гэсэн «засварласан» мутант үүсгэдэггүй тул энэ алдааг олох эсэх нь эцэстээ спек-oracle-оос хамаарсан. Иймээс Pynguin-ийг спекгүй legacy кодыг refactor хийхээс өмнө одоогийн зан төлөвийг түгжих regression сүлжээнд, Hypothesis-ийг тодорхой инвариант, алдааны гэрээтэй, заагийн алдаа үнэтэй (санхүү, дүн, тэтгэлэг, парсер) модульд хэрэглэнэ. LLM-ийг баримт бичиг, спектэй ердийн бизнес логикийн unit тестийн эхний хувилбарыг хурдан бичүүлэхэд хэрэглэнэ. Хамгийн үр дүнтэй нь тэдгээрийг хослуулах: LLM уншигдахуйц тест бичиж, Hypothesis спекийн шинжийг шалгаж, хамралт ба mutation score шүүгч болж, эцсийн oracle-ийг хүн хянана.
