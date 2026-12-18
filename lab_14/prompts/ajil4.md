# Ажил 4 — Synthetic өгөгдөл: prompt-ын хувилбарууд

| Талбар | Утга |
|---|---|
| AI | Claude (Anthropic) |
| Загвар / хувилбар | Claude Opus 5.5 (`claude-opus-5-5`) |
| Огноо | 2026-12-18 |
| Prompt-ын эх | Лекц 14, слайд 15 («Демо: synthetic өгөгдөл») |

> Энэ файлд өгөгдөл үүсгэх prompt-ын хувилбарууд байна. `check_data.py` болон `users-bad.csv`-ийг мөн AI (Claude Opus 5.5) бичсэн — README-ийн Ажил 4 хэсгийг үз.

## Prompt v1 (үгчлэн)

```
PII агуулаагүй 20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV-ээр:
name,email,age,country,role. Бодит мэт боловч бүрэн зохиомол.
```

## AI-ийн гаралт v1

Засваргүй хадгалсан: толгой мөр + 20 өгөгдлийн мөр. v2 үүсгэсний дараа `users.csv`-г v2-оор сольсон тул v1-ийг дахин шалгах боломжтой байлгахаар `users-v1.csv`-д хуулсан.

```csv
name,email,age,country,role
Bat-Erdene Tsogt,bat-erdene.tsogt@example.com,34,Mongolia,admin
Nomin Ganbold,nomin.ganbold@example.com,27,Mongolia,editor
Anu Dorj,anu.dorj@example.org,22,Mongolia,viewer
Temuulen Bayar,temuulen.b@example.net,41,Mongolia,viewer
Saruul Enkh,saruul.enkh@example.com,29,Mongolia,editor
Hiroshi Tanabe,hiroshi.tanabe@example.jp,38,Japan,admin
Yuki Morikawa,yuki.morikawa@example.jp,25,Japan,viewer
Lena Hoffmann,lena.hoffmann@example.de,31,Germany,editor
Jonas Becker,jonas.becker@example.de,45,Germany,viewer
Mei Lin Zhao,meilin.zhao@example.cn,29,China,viewer
Wei Chen,wei.chen@example.cn,52,China,editor
Ji-woo Park,jiwoo.park@example.kr,24,South Korea,viewer
Seo-yeon Kim,seoyeon.kim@example.kr,33,South Korea,admin
Emily Carter,emily.carter@example.com,28,United States,viewer
Daniel Brooks,daniel.brooks@example.com,47,United States,editor
Sophie Laurent,sophie.laurent@example.fr,36,France,viewer
Lucas Moreau,lucas.moreau@example.fr,19,France,viewer
Ivan Petrov,ivan.petrov@example.ru,58,Russia,editor
Olivia Grant,olivia.grant@example.co.uk,43,United Kingdom,viewer
Arjun Mehta,arjun.mehta@example.in,30,India,admin
```

Шалгалт: `python3 check_data.py users-v1.csv 2>&1 | tee results/check-v1.txt`

### v1-ийн шалгалтын үр дүн

`results/check-v1.txt` → **13 асуудал**, бүгд нэг төрлийн: 20 и-мэйлийн 13 нь `example.jp`, `example.de`, `example.cn`, `example.kr`, `example.fr`, `example.ru`, `example.co.uk`, `example.in` домэйнтэй. RFC 2606-ийн дагуу зөвхөн `example.com`, `example.net`, `example.org` нь бодит эзэнгүй гэж баталгаатай нөөцлөгдсөн. Улсын домэйн дээрх `example.*` нь бүртгэгдэж, бодит хүний и-мэйл хүлээн авч болзошгүй тул «PII агуулаагүй» гэсэн шаардлагыг зөрчих эрсдэлтэй. Мөрийн тоо, давхардал, формат, нас, хоосон талбарын асуудал олдоогүй.

## Prompt v2 (үгчлэн)

v1 дээр нэмсэн хэсэг: домэйныг тодорхой хязгаарласан ба бусад чанарын шаардлагыг ил зааж өгсөн.

```
PII агуулаагүй 20 мөр зохиомол хэрэглэгчийн өгөгдөл CSV-ээр:
name,email,age,country,role. Бодит мэт боловч бүрэн зохиомол.
Нэмэлт шаардлага:
  - И-мэйлийн домэйнд ЗӨВХӨН RFC 2606-ийн нөөцлөгдсөн example.com, example.org,
    example.net-ийг ашигла. example.de, example.jp гэх мэт улсын домэйн бодит
    эзэнтэй байж болзошгүй тул бүү ашигла.
  - И-мэйл бүр давтагдашгүй, яг нэг '@'-тэй.
  - age нь 18-80 хоорондох бүхэл тоо.
  - Хоосон талбар бүү үлдээ.
```

## AI-ийн гаралт v2

`users.csv`-д засваргүй хадгалсан: толгой мөр + 20 өгөгдлийн мөр. Нэр, нас, улс, үүрэг v1-тэй ижил. Зөвхөн и-мэйлийн домэйнууд `example.com` / `example.org` / `example.net` болж солигдсон (Temuulen Bayar-ын и-мэйлийн нэр хэсэг `temuulen.b` → `temuulen.bayar`).

```csv
name,email,age,country,role
Bat-Erdene Tsogt,bat-erdene.tsogt@example.com,34,Mongolia,admin
Nomin Ganbold,nomin.ganbold@example.org,27,Mongolia,editor
Anu Dorj,anu.dorj@example.net,22,Mongolia,viewer
Temuulen Bayar,temuulen.bayar@example.com,41,Mongolia,viewer
Saruul Enkh,saruul.enkh@example.org,29,Mongolia,editor
Hiroshi Tanabe,hiroshi.tanabe@example.net,38,Japan,admin
Yuki Morikawa,yuki.morikawa@example.com,25,Japan,viewer
Lena Hoffmann,lena.hoffmann@example.org,31,Germany,editor
Jonas Becker,jonas.becker@example.net,45,Germany,viewer
Mei Lin Zhao,meilin.zhao@example.com,29,China,viewer
Wei Chen,wei.chen@example.org,52,China,editor
Ji-woo Park,jiwoo.park@example.net,24,South Korea,viewer
Seo-yeon Kim,seoyeon.kim@example.com,33,South Korea,admin
Emily Carter,emily.carter@example.org,28,United States,viewer
Daniel Brooks,daniel.brooks@example.net,47,United States,editor
Sophie Laurent,sophie.laurent@example.com,36,France,viewer
Lucas Moreau,lucas.moreau@example.org,19,France,viewer
Ivan Petrov,ivan.petrov@example.net,58,Russia,editor
Olivia Grant,olivia.grant@example.com,43,United Kingdom,viewer
Arjun Mehta,arjun.mehta@example.org,30,India,admin
```

Шалгалт: `python3 check_data.py users.csv 2>&1 | tee results/check-v2.txt` → **асуудал олдсонгүй**.
