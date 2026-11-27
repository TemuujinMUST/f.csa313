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
