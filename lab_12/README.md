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
