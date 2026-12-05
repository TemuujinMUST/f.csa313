# Лаб 12: Загварт суурилсан тест ба мини model checker

- Нэр: Г. Тэмүүжин
- Оюутны код: B232270020

## java -version
```
java 17 2021-09-14 LTS
Java(TM) SE Runtime Environment (build 17+35-LTS-2724)
Java HotSpot(TM) 64-Bit Server VM (build 17+35-LTS-2724, mixed mode, sharing)
```

## mvn -version
```
Apache Maven 3.9.10 (5f519b97e944483d878815739f519b2eade0a91d)
Maven home: /opt/homebrew/Cellar/maven/3.9.10/libexec
Java version: 17, vendor: Oracle Corporation, runtime: /Library/Java/JavaVirtualMachines/jdk-17.jdk/Contents/Home
Default locale: en_MN, platform encoding: UTF-8
OS name: "mac os x", version: "26.6", arch: "aarch64", family: "mac"
```

## Хэсэг A: FSM (Mermaid)

```mermaid
stateDiagram-v2
    [*] --> IDLE : new GumballMachine(n) [n > 0]
    [*] --> SOLD_OUT : new GumballMachine(n) [n == 0]

    %% IDLE — 4 шилжилт
    IDLE --> READY : insertCoin / hasCoin=true (true)
    IDLE --> IDLE : ejectCoin / үл тоомсорлоно (false)
    IDLE --> IDLE : turnCrank / үл тоомсорлоно (false)
    IDLE --> IDLE : refill(n) [n > 0] / gumballs += n (true)

    %% READY — 5 шилжилт
    READY --> READY : insertCoin / илүү зоосыг буцаана (false)
    READY --> IDLE : ejectCoin / зоос буцаана, hasCoin=false (true)
    READY --> IDLE : turnCrank [gumballs > 1] / бохь гаргана, hasCoin=false (true)
    READY --> SOLD_OUT : turnCrank [gumballs == 1] / бохь гаргана, hasCoin=false (true)
    READY --> READY : refill(n) [n > 0] / gumballs += n (true)

    %% SOLD_OUT — 4 шилжилт
    SOLD_OUT --> SOLD_OUT : insertCoin / зоосыг шууд буцаана (false)
    SOLD_OUT --> SOLD_OUT : ejectCoin / үл тоомсорлоно (false)
    SOLD_OUT --> SOLD_OUT : turnCrank / үл тоомсорлоно (false)
    SOLD_OUT --> IDLE : refill(n) [n > 0] / gumballs += n (true)
```

**Шилжилтийн тоо:** 13 (IDLE 4 + READY 5 + SOLD_OUT 4) + эхлэлийн 2. 3 төлөв × 4 event = 12; READY дээрх `turnCrank` нь guard-аараа (`[gumballs > 1]` → IDLE, `[gumballs == 1]` → SOLD_OUT) хоёр тусдаа шилжилт болж 13 болно.

## Хэсэг B: Шилжилтийн 100% хамралттай тестүүд

Тест файл: [`src/test/java/mn/edu/must/sqat/GumballMachineTest.java`](src/test/java/mn/edu/must/sqat/GumballMachineTest.java). Шилжилт бүрд НЭГ тест: тухайн эх төлөвт хүргэх хамгийн богино бэлтгэл → event → assert (очих төлөв, буцаах утга, `gumballs`, `dispensed`).

| № | Эх төлөв | Event | Guard | Очих төлөв | Тестийн нэр |
|---|---|---|---|---|---|
| E1 | `[*]` | `new GumballMachine(n)` | `n > 0` | IDLE | `init_positiveGumballs_startsInIdle` |
| E2 | `[*]` | `new GumballMachine(n)` | `n == 0` | SOLD_OUT | `init_zeroGumballs_startsInSoldOut` |
| 1 | IDLE | `insertCoin` | — | READY | `idle_insertCoin_goesToReady` |
| 2 | IDLE | `ejectCoin` | — | IDLE (false) | `idle_ejectCoin_ignoredStaysIdle` |
| 3 | IDLE | `turnCrank` | — | IDLE (false) | `idle_turnCrank_ignoredStaysIdle` |
| 4 | IDLE | `refill(n)` | `n > 0` | IDLE | `idle_refillPositive_staysIdleAddsGumballs` |
| 5 | READY | `insertCoin` | — | READY (false) | `ready_insertCoin_ignoredStaysReady` |
| 6 | READY | `ejectCoin` | — | IDLE | `ready_ejectCoin_goesToIdle` |
| 7 | READY | `turnCrank` | `gumballs > 1` | IDLE | `ready_turnCrank_moreThanOne_dispensesGoesToIdle` |
| 8 | READY | `turnCrank` | `gumballs == 1` | SOLD_OUT | `ready_turnCrank_lastOne_dispensesGoesToSoldOut` |
| 9 | READY | `refill(n)` | `n > 0` | READY | `ready_refillPositive_staysReadyAddsGumballs` |
| 10 | SOLD_OUT | `insertCoin` | — | SOLD_OUT (false) | `soldOut_insertCoin_ignoredStaysSoldOut` |
| 11 | SOLD_OUT | `ejectCoin` | — | SOLD_OUT (false) | `soldOut_ejectCoin_ignoredStaysSoldOut` |
| 12 | SOLD_OUT | `turnCrank` | — | SOLD_OUT (false) | `soldOut_turnCrank_ignoredStaysSoldOut` |
| 13 | SOLD_OUT | `refill(n)` | `n > 0` | IDLE | `soldOut_refillPositive_goesToIdle` |
| R | дурын | `refill(n)` | `n <= 0` | өөрчлөлтгүй (false) | `anyState_refillNonPositive_ignored` |

### Үр дүн

```
mvn clean test 2>&1 | tee results/mvn-test-B.txt
```

`results/mvn-test-B.txt`:
```
[INFO] Tests run: 16, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

16 тест (13 шилжилт + эхлэлийн 2 + `refill(n <= 0)` 1) бүгд **ногоон** — шилжилтийн хамралт 13/13 (100%).

### Юу баталсан, юу баталж чадахгүй вэ

Эдгээр тест нь 13 шилжилт тус бүр *шинээр үүсгэсэн машинаас хамгийн богино замаар* эх төлөвтөө хүрсэн үед спецификацийн дагуу зөв төлөв рүү шилжиж, зөв утга буцааж, `gumballs`/`dispensed`-ийг зөв өөрчилдгийг баталж байна. Харин тест бүр ганцхан шилжилтийг, тодорхой нэг өмнөх түүхтэйгээр (жишээ нь SOLD_OUT-д зөвхөн `new GumballMachine(0)`-ээр орж) шалгадаг бөгөөд oracle нь `hasCoin` талбарыг огт шалгадаггүй тул машин өөр замаар тухайн төлөвт орсон үед далд талбарууд зөв эсэх, инвариантууд (I1–I3) урт дарааллын алхам бүрд биелэх эсэхийг баталж **чадахгүй**. Өөрөөр хэлбэл "шилжилт бүрийг нэг удаа дайрсан" нь "бүх гүйцэтгэл зөв" гэсэн үг биш.

## Хэсэг C: Мини bounded model checker

Checker: [`src/test/java/mn/edu/must/sqat/ExplorerTest.java`](src/test/java/mn/edu/must/sqat/ExplorerTest.java) — JUnit тест.

- Event-үүд: `insertCoin`, `ejectCoin`, `turnCrank`, `refill(2)`; эхний бохь: `0, 1, 3`; гүн `0..5`.
- Гүнийг **өсгөж** хайна (iterative deepening): гүн бүрд 3 эхлэл × 4^гүн дараалал. Дарааллыг `0..4^гүн-1` индексийг 4-тын тооллоор задалж гаргана.
- Дараалал бүрийг шинэ машин дээр гүйцэтгээд эцсийн төлөвт I1–I3-ийг шалгана. Гүн *d*-ийн дарааллын бүх угтвар (prefix) нь *d*-ээс бага гүнд мөн шалгагддаг тул 5 хүртэлх алхамд хүрэх бүх төлөв шалгагдана.
- Зөрчил олдсон ч хайлтыг зогсоохгүй — нийт ба зөрчилтэй дарааллын тоог хэвлэнэ; ЭХНИЙ олдсон зөрчлийг хамгийн богино сөрөг жишээ болгон хадгална. Төгсгөлд нь `assertEquals(0, violations)`.

```
mvn test -Dtest=ExplorerTest 2>&1 | tee results/checker-bug.txt
```

`results/checker-bug.txt`:
```
[checker] гүн 0: шалгасан 3, зөрчилтэй 0
[checker] гүн 1: шалгасан 12, зөрчилтэй 0
[checker] гүн 2: шалгасан 48, зөрчилтэй 1
[checker] гүн 3: шалгасан 192, зөрчилтэй 7
[checker] гүн 4: шалгасан 768, зөрчилтэй 35
[checker] гүн 5: шалгасан 3072, зөрчилтэй 153
[checker] ================================================
[checker] Шалгасан дараалал НИЙТ (хоосныг оруулаад): 4095
[checker] Шалгасан дараалал (хоосон дарааллыг тоолохгүй): 4092
[checker] Зөрчилтэй дараалал: 196
[checker] Хамгийн богино сөрөг жишээ: 
    эхний бохь = 1, дараалал = [insertCoin, turnCrank] (урт 2)
    зөрчсөн инвариант: I3 (hasCoin <=> state == READY)
    эцсийн төлөв: state=SOLD_OUT, hasCoin=true, gumballs=0, dispensed=1
...
[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0
[INFO] BUILD FAILURE
```

| Хэмжүүр | Утга |
|---|---|
| Шалгасан дараалал (нийт / хоосныг тоолохгүй) | 4095 / 4092 |
| Зөрчилтэй дараалал | 196 |
| Хамгийн богино сөрөг жишээ | `new GumballMachine(1)` → `insertCoin` → `turnCrank` |
| Зөрчсөн инвариант | I3 — `state=SOLD_OUT`, гэтэл `hasCoin=true` |

### Яагаад Хэсэг B-ийн тестүүд үүнийг алдсан бэ

Хачирхалтай нь сөрөг жишээний дараалал яг Хэсэг B-ийн `ready_turnCrank_lastOne_dispensesGoesToSoldOut` тесттэй **ижил** (1 бохьтой машин, `insertCoin`, `turnCrank`) — тест энэ замыг ажиллуулсан ч ногоон гарсан. Учир нь тэр тестийн oracle зөвхөн очих төлөв (SOLD_OUT), буцаах утга (true), `gumballs` (0), `dispensed` (1)-ийг шалгадаг бөгөөд эдгээр нь бүгд зөв; буруу утга нь oracle-д ороогүй `hasCoin` талбарт нуугдсан байна. Мөн SOLD_OUT төлөвийн 4 тест (10–13) тэр төлөвт `new GumballMachine(0)`-ээр (`hasCoin=false`) ордог тул "зоос хэвээр SOLD_OUT"-д ороод цааш `refill` хийгдэх (IDLE мөртлөө `hasCoin=true`) гэх мэт өөр түүхтэй замуудыг хэзээ ч туршаагүй. Шилжилтийн хамралт "шилжилт бүрийг нэг удаа дайрсан уу" гэдгийг л хэмждэг бол checker нь инвариантыг *бүх* богино дарааллын *бүх* эцсийн төлөвт шалгадаг тул oracle-ийн цоорхой ч, түүхээс хамаарах алдаа ч түүнээс зугтаж чадахгүй.

## Хэсэг D: Алдааг засах ба дахин баталгаажуулах

### Алдааг олох

Сөрөг жишээ: 1 бохьтой машинд `insertCoin` → `turnCrank` хийхэд машин SOLD_OUT болсон ч `hasCoin=true` хэвээр үлдэв. Өөрөөр хэлбэл **`hasCoin` талбар SOLD_OUT руу шилжих үед "мартагдсан"**. `GumballMachine.turnCrank()`-ийг харахад `gumballs > 0` салаа (→ IDLE) `hasCoin = false` хийдэг, харин `else` салаа (→ SOLD_OUT) зөвхөн `state`-ийг өөрчлөөд `hasCoin`-ийг цэвэрлэдэггүй:

```java
if (gumballs > 0) {
    hasCoin = false;          // IDLE салаа: зоос зарцуулагдана
    state = State.IDLE;
} else {
    state = State.SOLD_OUT;   // SOLD_OUT салаа: hasCoin = false МАРТАГДСАН
}
```

Үүний үр дагавар цааш тархдаг: зоостой SOLD_OUT-д `refill` хийвэл машин IDLE болсон ч `hasCoin=true` хэвээр үлдэж, I3 дахин зөрчигдөнө — тиймээс урт (гүн 3–5) дараалалд зөрчил олон болж байна.

### D1: Регресс тест (засварын өмнө — УЛААН)

Сөрөг жишээг `GumballMachineTest`-д энгийн JUnit тест болгож нэмэв:

```java
@Test // эхний бохь = 1, [insertCoin, turnCrank] -> SOLD_OUT байхад hasCoin=true (I3 зөрчил)
void regression_lastGumballSold_coinMustNotRemain_I3() {
    GumballMachine m = new GumballMachine(1);
    m.insertCoin();
    m.turnCrank();
    assertEquals(State.SOLD_OUT, m.getState());
    assertFalse(m.hasCoin(), "I3: SOLD_OUT төлөвт зоос үлдэх ёсгүй (hasCoin <=> state == READY)");
}
```

```
mvn test -Dtest=GumballMachineTest 2>&1 | tee results/mvn-test-regression-red.txt
```

`results/mvn-test-regression-red.txt`:
```
[ERROR]   GumballMachineTest.regression_lastGumballSold_coinMustNotRemain_I3:181 I3: SOLD_OUT төлөвт зоос үлдэх ёсгүй (hasCoin <=> state == READY) ==> expected: <false> but was: <true>
[ERROR] Tests run: 17, Failures: 1, Errors: 0, Skipped: 0
[INFO] BUILD FAILURE
```

17 тестээс 16 (Хэсэг B-ийнх) ногоон, зөвхөн шинэ регресс тест **улаан** — алдааг засахаас өмнө тест үүнийг барьж байгааг батлав.
