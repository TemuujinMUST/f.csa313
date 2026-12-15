# AI 1 — Claude (Anthropic)

| Талбар | Утга |
|---|---|
| AI | Claude (Anthropic) |
| Загвар / хувилбар | Claude Opus 5.5 (`claude-opus-5-5`) |
| Орчин | Claude Code — VS Code extension (агент горим: файл бичих, pytest ажиллуулах эрхтэй) |
| Огноо | 2026-12-15 |
| Гаралт | `tests_ai1/test_calc.py` (prompt 1), `tests_ai1/test_calc_iter1.py` (prompt 2) |

## Prompt 1 — анхны үүсгэлт

Оролт: `calc.py`-гийн бүтэн агуулга (толгойн тайлбар = спецификаци + код) + доорх текст.

```
Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд,
parametrize ашигла. Спецификаци нь docstring-д бий.
Тестүүдээ tests_ai1/test_calc.py файлд бич.
```

### Prompt 1-ийн үр дүн
- `pytest tests_ai1` → **1 failed, 57 passed** (`results/pytest-ai1-initial.txt`): `test_total_score_field_out_of_range_raises[lab-41]` — `DID NOT RAISE ValueError`.
- Ангилал: **код буруу** (спек лаб 0-40, `calc.py:62` нь `lab > 50`) → тестийг устгаагүй, `pytest.param(..., marks=xfail(strict=True))`.
- Давталтын өмнөх хамралт: Line 39/39 = 100.0%, Branch 30/30 = 100.0% (`results/cov-ai1-before.json`) — **Missing багана хоосон**.

## Prompt 2 — хэмжүүрээр давтах (Лекц 13, слайд 25, алхам 4–6)

Хамралт аль хэдийн 100% (Missing хоосон) тул «хамрагдаагүй мөрийг хамрах тест бич» гэсэн prompt-д AI-д өгөх мэдээлэл байхгүй. Тиймээс лекцийн мөчлөгийн дараагийн хэмжүүр — mutation testing (`mutmut`)-ийн амьд үлдсэн мутантуудыг AI-д өгөв.

Оролт: `results/pytest-ai1-before.txt` (term-missing), `results/mutmut-ai1-before.txt` (27 амьд мутантын diff) + доорх текст.

```
pytest-cov: calc.py Line 100%, Branch 100%, Missing багана хоосон.
Гэхдээ mutmut 107 мутантаас 27 нь амьд үлдсэн (diff-үүд хавсралтад):
  - total_score: `lab > 50` -> `lab >= 50`, `lab > 51`
  - бүх `raise ValueError("...")`-ийн мессежийг None / "XX...XX" / жижиг / том үсгээр сольсон 25 мутант.
Спецификацид (docstring) тулгуурласан НЭМЭЛТ тест бичиж эдгээрийг ал.
Спекийг зөрчсөн хүлээлт бүү бич; спекэд байхгүй зүйлийг (мессежийн яг үг) хэт нарийн бүү тогтоо.
Тестүүдээ tests_ai1/test_calc_iter1.py файлд бич.
```
