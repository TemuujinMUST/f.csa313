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
