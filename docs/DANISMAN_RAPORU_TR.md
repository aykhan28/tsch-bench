# TSCH Ağları için Simülatörler Arası Karşılaştırma, Kalibrasyon ve Açık Benchmark Çerçevesi

> **v1.5 notu (2026-12-28):** Bu belgedeki sayılar v1 çöküş kuralıyla (PDR_net < 0,95 veya gecikme > 10 s) ve yamasız TSCH-Sim ile hesaplandı. v1.5'ten itibaren site ve `LEADERBOARD.md` yeni kuralı (oluşmadı / sunulan yüke göre PDR < 0,90 / gecikme > 10 s) ve zamanlayıcı yaması uygulanmış TSCH-Sim'i kullanıyor. "Dedicated static" artık "Static collision-free schedule (control reference)" adıyla sıralanmayan bir kontrol referansı. Güncel sayılar ve neyin değiştiği: [`METRIC_REVISION_V1_5.md`](METRIC_REVISION_V1_5.md).

**Teknik İlerleme ve Sonuç Raporu (v0.1 → v1.4.1)**

Tarih: 2026-12-12 · Depo: <https://github.com/aykhan28/tsch-bench> · Canlı platform: <https://aykhan28.github.io/tsch-bench/>

---

## Bu rapor hakkında

Bu rapor, çalışmanın tamamını tek bir metinde toplar. Raporda yeni bir deney ya da yeni bir hesap yoktur. Her sayı, depodaki doğrulanmış sonuç belgelerinden birebir alınmıştır ve kaynağı her bölümün sonunda verilmiştir:

- `docs/source_code_audit.md`
- `docs/mathematical_models.md`
- `docs/POC_RESULTS.md`, `docs/POC_V2_RESULTS.md`, `docs/POC_V3_RESULTS.md`, `docs/POC_V4_RESULTS.md`
- `docs/CASE_STUDIES_VALIDATION.md`
- `docs/GENERALIZATION_RESULTS.md`
- `docs/upstream_bug_report/VALIDATION_REPORT.md`
- `benchmark/README.md`, `benchmark/leaderboard/LEADERBOARD.md`

**Etiketler** (kaynak belgelerdekiyle aynı anlamda):

| Etiket | Anlamı |
|---|---|
| `[VERIFIED]` | Ham koşu çıktılarından ya da kaynak koddan doğrulandı. |
| `[HYPOTHESIS]` | Yorum; henüz ayrı bir deneyle sınanmadı. |
| `[PROPOSED]` | Bu çalışmanın yöntem veya tasarım önerisi; dışarıdan doğrulanmadı. |
| `[OPEN]` | Bilinen, henüz yapılmamış iş. |

Bu çalışmada Cooja/Contiki-NG, gerçek firmware çalıştırdığı için **yüksek doğruluklu referans simülatör** (high-fidelity reference simulator) olarak kullanılır. Hiçbir sonuç fiziksel gerçeklik iddiası taşımaz. Bütün sonuçlar "soyut bir simülatör Cooja referansından ne kadar sapıyor ve bu sapma ne ölçüde düzeltilebiliyor?" sorusuna yanıttır.

**İncelenen sürümler** (`docs/VERSIONS.md`):
- 6TiSCH Simulator `develop@5b6e9f28`
- TSCH-Sim `master@20890b2b`
- Contiki-NG `develop@0c5e78b9`
- Cooja `fabff3ee`

---

## 1. Yönetici Özeti ve Problemin Tanımı

### 1.1 Problem

IEEE 802.15.4e TSCH çizelgeleme algoritmaları literatürde genellikle **tek bir simülatörde** değerlendirilir. En sık kullanılanlar:
- 6TiSCH Simulator (Python, soyut),
- TSCH-Sim (JavaScript, soyut),
- Cooja/Contiki-NG (gerçek firmware, emülasyon).

Bu simülatörler aynı protokolü farklı varsayılanlar, farklı kanal modelleri ve farklı hatalarla uygular. Bu yüzden farklı simülatörde yayımlanmış iki algoritmanın sonuçları doğrudan karşılaştırılamaz. İlk pilotta bu fark ölçüldü `[VERIFIED]`. Eşitlenmemiş varsayılanlarla 6TiSCH Simulator, Cooja'ya göre:
- PDR'ı yaklaşık **+18–20 yüzde puan** yüksek,
- ortalama gecikmeyi **33–49 s** düşük,
- normalize radyo görev döngüsünü **38–46 yüzde puan** yüksek

raporladı (§3.1).

### 1.2 Hipotez

Çalışmanın başlangıç hipotezi şuydu: Kaynak kod düzeyinde belirlenen yapısal farklar eşitlenir ve kalan sapma istatistiksel bir dönüşüm modeliyle kalibre edilirse, soyut bir simülatörün sonucu Cooja'nın sonucuna belirsizliği nicelenmiş biçimde **çevrilebilir**.

Çalışma bu hipotezi kısmen doğruladı, kısmen de sınırını gösterdi:

- **Doğrulanan kısım** `[VERIFIED]`: Ağ çökmediği sürece ("sağlıklı mod") çeviri çalışıyor. Hiç görülmemiş çizelgeleyicilere ve hiç görülmemiş topolojilere de aktarılıyor.
- **Sınır** `[VERIFIED]`: Stres altında Cooja **iki modlu** davranıyor; bir koşu ya sağlıklı kalıyor ya da çöküyor. İncelenen soyut simülatörler bu çöküş eşiğini görmüyor. Bu bilgi, kalibrasyonla soyut simülatörden çıkarılamıyor.

### 1.3 Somut çıktılar

| Çıktı | Durum |
|---|---|
| 3 simülatörün 5 eksende kaynak kod denetimi; dosya ve satır numarasıyla yapısal fark tablosu ve kod hataları | `[VERIFIED]`, §2 |
| 4 aşamalı kalibrasyon çalışması (v1–v4); iki bileşenli (karışım) dönüşüm modeli | `[VERIFIED]`, §3 |
| Açık, eklentili çok-simülatörlü benchmark; Tri-Modal skor ve CSCS; 5 referans çizelgeleyici, 450 koşu | `[VERIFIED]` sonuçlar, `[PROPOSED]` skor kuralı, §4 |
| Canlı leaderboard: <https://aykhan28.github.io/tsch-bench/> (sıralama, vaka çalışmaları, tarayıcıda çalışan "Paper Metric Translator", genelleme sekmesi) | Yayında (GitHub Pages) |
| Vaka doğrulamaları: MSF (RFC 9033) ve ALICE'den esinlenen Orchestra; naif aktarımda CSPA 0,03, kalibre modelde 1,00 | `[VERIFIED]`, §5 |
| 4 topolojide toplam 720 benchmark koşusu (450 + 270); sıfır-ayar (zero-shot) aktarımda CSPA_healthy 0,90 | `[VERIFIED]`, §6 |
| Contiki-NG Orchestra `rpl_ns` kuralında kuyruk tıkanması hatasının keşfi, minimal reproducer ve yama (çöküş 5/5 → 0/5) | `[VERIFIED]`, §6.4 |
| Upstream katkı: issue [contiki-ng/contiki-ng#3354](https://github.com/contiki-ng/contiki-ng/issues/3354), pull request [contiki-ng/contiki-ng#3355](https://github.com/contiki-ng/contiki-ng/pull/3355) | İkisi de açık, inceleme bekliyor (2026-12-12) |
| Açık kaynak depo (MIT lisansı), sürüm etiketleri `v0.1-poc-2sim` … `v1.4.1-ui-polish` | Yayında |

### 1.4 Koşu envanteri

Aşağıdaki tablo yalnızca ana matrisleri sayar. Smoke testleri ve 1-seed taramaları dahil değildir.

| Aşama (etiket) | Matris | Koşu |
|---|---|---|
| v0.1 pilot (`v0.1-poc-2sim`) | 2 simülatör × 2 rejim × 10 seed, 12 düğüm | 40 |
| v2 (`v0.3-poc-v2-3sim`) | 3 simülatör × 3 rejim × 10 seed, 12 düğüm | 90 |
| v3 (`v0.4-poc-v3-bimodal`) | 3 simülatör × 4 rejim × 10 seed, 16 düğüm | 120 |
| v4 (`v0.5-poc-v4-theory-complete`) | v3 verisi üzerinde yeni model; **yeni koşu yok** | 0 |
| Benchmark v1.0 (`v1.0-benchmark-suite`) | 5 çizelgeleyici × 3 profil × 10 seed × 3 simülatör | 450 |
| Vaka çalışması MSF (`v1.1-platform-release`) | 6TiSCH Simulator, 2 slotframe uzunluğu × 3 profil × 10 seed | 60 |
| Genelleme (`v1.2-generalization-suite`) | 3 topoloji × 3 çizelgeleyici × 2 rejim × 5 seed × 3 simülatör | 270 |
| Hata doğrulaması (`v1.3-upstream-bug-report`) | Yamalı Cooja koşuları (benchmark senaryoları) | 30 |
| | Minimal reproducer: 6 değişken × 5 seed | 30 |

---

## 2. Kaynak Kod Düzeyinde Yapısal Denetim Bulguları

### 2.1 Yöntem

Üç simülatörün kaynak kodu beş eksende tarandı:
1. PHY ve kanal modeli
2. TSCH MAC ve 6TiSCH Minimal
3. RPL (amaç fonksiyonu ve ETX)
4. Enerji ve zamanlama
5. Rastgelelik (RNG)

Tarama bir yardımcı araçla (`agy -p`) yapıldı. Ana satır aralıklarının her biri dosyanın kendisinde, beklenen sembol ve sabitler aranarak doğrulandı. Kritik iddialar ayrıca elle okundu.

Özet hücrelerindeki *ikincil* satır referansları tek tek doğrulanmadı. Bunlar `[HYPOTHESIS]` düzeyinde sayılır ve aşağıdaki tablolara alınmadı.

### 2.2 Beş eksende temel yapısal farklar `[VERIFIED]`

| Eksen | 6TiSCH Simulator | TSCH-Sim | Cooja / Contiki-NG (referans) |
|---|---|---|---|
| **1. Link modeli** | Pister-Hack (Friis − 20 dB ± U(−20, 20) dB, RSSI→PDR tablosu) | LogisticLoss (n = 3, %50 PDR @ −96 dBm); UDGM seçilebilir | UDGM disk modeli (50 / 100 m); MRM seçilebilir |
| Çarpışma / capture | En erken `txTime`'a kilitlenme + SINR→PDR; capture yok | mW toplamlı SINR; capture var (−3 dB) | UDGM: girişim menzilindeki her örtüşme alımı bozar |
| Kanal atlama | 16 kanal | 4 kanal | 4 kanal |
| **2. Slotframe (varsayılan)** | 101 | 7 (6tischMin) | 7 |
| BE min..max / en fazla iletim | 1..7 / 6 | 1..5 / 8 | 1..5 / 8 |
| Kuyruk | Global, 10 paket | Komşu başına 16 | Komşu başına halka tampon |
| Keep-alive / desync | 10 s / **17,5 s** | 60 s / 120 s | 12 s (en fazla 60 s) / 120 s |
| EB politikası | Olasılıksal: `ebProb/(1+komşu)` | 16 s periyodik | 16 s periyodik |
| **3. Varsayılan OF** | OF0 | MRHOF | MRHOF |
| ETX | 100 iletimlik toplu pencere; SFNone'da güncellenmez | EWMA (α = 0,1 / 0,25) | EWMA (α = 0,1 / 0,25) |
| DIO Trickle (Imin / doublings / k) | 2^14 ms / 9 / 3 (k fiilen etkisiz) | 2^12 ms / 8 / 0 | 2^12 ms / 8 / 0 |
| DIS aralığı | 60 s | 30 s | 30 s |
| MOP | Non-storing | **Yalnızca storing** | Non-storing (RPL-Lite) |
| **4. Enerji** | Slot türü başına sabit şarj (µC) | CC2650 bayt regresyonu (µC) | Energest süreleri; akım modeli yok |
| **5. PRNG** | Python global `random` | Global MWC (Marsaglia) | `SafeRandom` + düğüm seed'i → HKDF → CSPRNG → sfc32 |

**Ana çıkarım** `[VERIFIED]`: MAC ve RPL varsayılanlarında TSCH-Sim, Contiki-NG'ye 6TiSCH Simulator'dan çok daha yakındır. BE, yeniden deneme sayısı, desync eşiği, EB, DIS, ETX EWMA ve kanal atlama değerleri aynıdır.

Kod değiştirmeden eşitlenemeyen farklar şunlardır:
- 6TiSCH: desync eşiği 17,5 s, olasılıksal EB, BE 1..7.
- TSCH-Sim: yalnızca storing MOP.

### 2.3 Tespit edilen simülatör kod hataları `[VERIFIED]`

| Simülatör | Dosya : satır | Hata | Olası etkisi |
|---|---|---|---|
| 6TiSCH Simulator | `SimEngine/Connectivity.py:211` (blok `:182-217`) | Daha erken `txTime` bulununca girişim listesine önceki kilitli iletim yerine yeni iletim ekleniyor (lock-on listesi). | Çarpışma altında PDR saptırılıyor `[HYPOTHESIS]` |
| 6TiSCH Simulator | `SimEngine/Mote/tsch.py:251-252` | `stopSendingEBs()` bayrağı yanlışlıkla `self.iAmSendingEBs = True` yapıyor. | EB üretimi durdurulamıyor |
| 6TiSCH Simulator | `SimEngine/Mote/trickle_timer.py:85-92` | `increment_counter()` hiçbir yerden çağrılmıyor (`grep -rn` ile doğrulandı). | Trickle bastırması (k = 3) fiilen etkisiz |
| 6TiSCH Simulator | `SimEngine/SimEngine.py:372-389`, `bin/runSim.py:103-134` | Sabit tam sayı seed ve `numRuns > 1` birlikte kullanılınca bütün koşular aynı seed'i alıyor. | Özdeş koşular; tekrarlar bağımsız değil |
| TSCH-Sim | `source/node.mjs:1560-1578` | Capture döngüsünde `best_packet_rssi` `const` olarak kalıyor; girişim toplamından en güçlü paket yerine ilk paket çıkarılıyor. | Capture neredeyse hiç gerçekleşmiyor; çarpışma kötümser |
| TSCH-Sim | `source/routing_rpl.mjs:1243`, `:1310` | DIO gönderildikten sonra aralığın ikinci yarısı için `I − t` yerine yine `t` kuruluyor. | DIO hızı Contiki-NG'nin yaklaşık 2/3'ü `[HYPOTHESIS]` (analitik beklenen değer) |
| Contiki-NG (referans) | `os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c:73-139` | Zaman kaynağı değişiminde TX bağı siliniyor; kardeşe giden unicast paketler kuyrukta süresiz bekliyor. | Kuyruk tıkanması ve ağ çöküşü; ayrıntı §6.4 |

Contiki-NG hatası denetimde değil, §6'daki genelleme deneyinde ortaya çıktı. Tabloya bütünlük için eklendi.

**Kaynak:** `docs/source_code_audit.md` (eksen tabloları ve "Üç simülatörün yapısal karşılaştırması"), `docs/POC_RESULTS.md` §3.3.

---

## 3. Simülatörler Arası Kalibrasyon ve Belirsizlik Sınırı (V1–V4 Bulguları)

### 3.0 Yöntem çerçevesi

Model üç katmandan oluşuyor (`docs/mathematical_models.md`):

1. **Katman 1 — Analitik normalizasyon (white-box):** Ortak ölçüm penceresi, ortak PDR ve gecikme tanımları. Görev döngüsü, slot türü başına radyo-açık sürelerle (τ_c) ortak birime çevriliyor.
2. **Katman 2 — Grey-box kalibrasyon:** Dönüştürülmüş uzayda (PDR ve DC için logit, gecikme ve kontrol için log) Cooja değeri, kaynak simülatör değeri ve yük ρ ile tahmin ediliyor.
3. **Katman 3 — Belirsizlik nicelendirme (UQ):** Welch aralıkları, %95 tahmin aralıkları (PI) ve bootstrap.

Değerlendirme iki şemayla yapıldı:
- **LOSO:** Bir Cooja seed'i dışarıda bırakılıyor.
- **LORO:** Bir yük rejiminin tamamı dışarıda bırakılıyor. Bu, kalibrasyonun yeni bir yüke aktarılıp aktarılmadığının dürüst testidir.

### 3.1 V1 — İki simülatörlü pilot (12 düğüm, 40 koşu)

**Kurulum:** 6TiSCH Simulator ve Cooja, 6TiSCH Minimal, slotframe 101, iki yük rejimi. 40/40 koşu başarılı `[VERIFIED]`.

**Ham ve kalibre hata (MAE)** `[VERIFIED]`:

| Metrik | Ham 6TiSCH | Kalibre LOSO | Kalibre LORO | LORO %95 PI kapsaması |
|---|---|---|---|---|
| PDR | 18,41 yp | 8,75 yp | 8,15 yp | %95 |
| Gecikme | 41,02 s | 21,26 s | 20,76 s | %90 |
| Görev döngüsü (normalize) | 42,40 yp | 8,89 yp | 9,75 yp | %95 |
| Kontrol yükü [çerçeve/düğüm/dk] | 1,711 | 0,094 | 0,119 | %100 |

(yp = yüzde puan.)

**Sapmanın baskın kaynakları** eşitlenmemiş yapısal farklardı `[VERIFIED]`:
- 6TiSCH'in 17,5 s'lik desync eşiği. 6TiSCH düğümleri düğüm başına saatte yaklaşık 2,5 kez desync oluyor ve bu sürede radyo tam açık tarama yapıyor. Sonuç: görev döngüsü yaklaşık %70.
- DIS aralığı. Cooja'da DIS yaklaşık 35 kat fazla.
- EB politikası.
- Eşitlenmemiş kanal sayısı (4'e karşı 16).

**Sınırlar** `[VERIFIED]`:
- 20. dakikada düğümlerin yalnızca %41'i (Cooja) ile %55–62'si (6TiSCH) veri göndermeye başlamıştı; kararlı duruma ulaşılmadı.
- İki rejim ve iki parametre olduğundan model tam belirliydi.

### 3.2 V2 — Uyumlaştırılmış üç simülatörlü pilot (90 koşu)

**Kurulum:** TSCH-Sim eklendi. V1'in eksikleri giderildi:
- slotframe 11, 10 dk ısınma,
- 4 kanal,
- 3 yük rejimi,
- aynı 64 yönlü link matrisi.

**Bulgular** `[VERIFIED]`:
- **Yapısal uyum ham sapmayı azaltıyor.** Ham kontrol yükü MAE'si 6TiSCH'te 60,6, TSCH-Sim'de 1,96 çerçeve/düğüm/dk. Ham gecikme MAE'si düşük ve orta yükte 6TiSCH'te 0,18 / 0,29 s, TSCH-Sim'de 0,04 / 0,10 s.
- **"Simülatörsüz taban" eklendi.** Bu, Cooja'yı yalnızca yükten (ρ) tahmin eden bir referans modeldir. Kaynak simülatörün bilgi katkısı ("beceri") ancak buna göre ölçülebilir. LORO becerisi:
  - kontrol yükünde TSCH-Sim +%42,
  - gecikmede yaklaşık +%20 (6TiSCH +%19,6, TSCH-Sim +%20,6),
  - görev döngüsünde %0.
- **İlk uyarı işareti.** Cooja yüksek yükte seed'e bağlı kısmi kararsızlık gösterdi: DC %2,6–17, desync 0–3,8 /düğüm/saat. Kaynak simülatörler bunu yeniden üretmedi. Doğrusal yük teriminde uyum eksikliği testi PDR, gecikme ve DC'de anlamlı çıktı (p < 0,05).

### 3.3 V3 — Stresli 16 düğüm: tek modlu modelin yetersizliği (120 koşu)

**Kurulum:** Kökün yalnızca 2 tek-hop komşusu olan bir darboğaz topolojisi. Dört yük rejimi, ρ = 0,174 / 0,261 / 0,348 / 0,418. Düğüm düzeyinde çok değişkenli Ridge grey-box ve heteroskedastik UQ kullanıldı.

**Bulgular** `[VERIFIED]`:

1. **Cooja iki kararlı durumlu (bistable).** PDR kademeli olarak azalmıyor; "çöken" ve "çökmeyen" seed'lerin karışımı olarak düşüyor.
   - Cooja ağ PDR'ı rejimlere göre %94,8 → %92,0 → %84,4 → %84,8.
   - Seed standart sapması PDR'da 8–11 yp, gecikmede 7–13 s.
   - Kaynak simülatörler %97–100'de kaldı.
2. **Koşu bazında iyileştirme alanı yok.** Simülatörsüz tabanın LOSO hatası, ulaşılabilir alt sınıra zaten eşit. Bu alt sınır ("kâhin"), her Cooja koşusunu kendi rejiminin ortalamasıyla tahmin eder.

   | Metrik | Taban LOSO | Kâhin alt sınırı |
   |---|---|---|
   | PDR | 9,85 yp | 10,02 yp |
   | Gecikme | 9,00 s | 9,44 s |

   Önceden belirlenen anlamlılık ölçütünü yalnızca bir kombinasyon (kontrol, 6TiSCH, LORO) sağladı; kazanç %4.
3. **Tek modlu Gauss UQ çöküyor.** Heteroskedastik %95 PI'lar PDR'da **222–370 yp** genişliğe ulaştı; fiziksel aralık yalnızca 100 yp. Homoskedastik PI'lar da 56–61 yp. Bu genişlikler, Cooja'nın iki modlu dağılımının tek bir Gauss artıkla temsil edilemeyeceğini gösteriyor.

**Şeffaflık notu:** İlk analizde, hiç trafik üretmeyen düğümlere Haldane düzeltmesiyle %50 PDR atanıyordu. Bu bir hataydı; düzeltildi ve düzeltme öncesi sayılar da belgede tutuldu (`POC_V3_RESULTS.md` §6).

### 3.4 V4 — İki bileşenli (hurdle / karışım) dönüşüm modeli (v3 verisi, yeni koşu yok)

**Model** (önceden `mathematical_models.md` §7'ye yazıldı) `[PROPOSED]`:
- **Bileşen 1:** Çöküş olasılığı p_collapse. Çöküş tanımı: PDR_net < %95 veya gecikme > 10 s.
- **Bileşen 2:** Sağlıklı modda ve çöküş modunda ayrı ayrı metrik dağılımları.
- Kaynak simülatörün katkısı, kaynaktan türetilen bir "tıkanıklık indeksi" c üzerinden giriyor.

**Mod yapısı** `[VERIFIED]`:

| Rejim | ρ | Cooja çöküş | 6TiSCH çöküş | TSCH-Sim çöküş |
|---|---|---|---|---|
| R1_light | 0,174 | 2/10 | 0/10 | 0/10 |
| R2_mod | 0,261 | 6/10 | 0/10 | 0/10 |
| R3_heavy | 0,348 | 8/10 | 0/10 | 0/10 |
| R4_stress | 0,418 | 8/10 | 1/10 | 3/10 |

**Bulgular** `[VERIFIED]`:

1. **İmkânsız PI genişlikleri ortadan kalkıyor.** PDR'da LORO %95 PI genişliği 42–52 yp ve [0, 100] içinde. Kapsama, bütün metrik × yöntem kombinasyonlarında %88–95.

   | Metrik | v3 Gauss (taban homo / hetero) | v4 karışım (taban / 6TiSCH / TSCH-Sim) |
   |---|---|---|
   | PDR | 61,2 / 295,7 yp | 43,4 / 42,2 / 51,6 yp |
   | Gecikme | 50,2 / 205,3 s | 40,0 / 40,6 / 54,6 s |
   | Görev döngüsü | 40,4 / 136,9 yp | 29,6 / 29,6 / 37,8 yp |

2. **Rejim ortalaması hatası düşüyor.** Tek modludan karışıma: PDR 5,69 → 3,98 yp; DC 5,66 → 2,48 yp. Kalan hata, Cooja rejim ortalamasının standart hatası düzeyinde (PDR SE 3,7 yp). 40 koşuluk referans verisiyle bundan daha iyisi ölçülemez.
3. **Kaynak simülatör çöküş olasılığı hakkında bilgi taşımıyor.** p_collapse için Brier skoru:
   - simülatörsüz taban 0,219,
   - 6TiSCH 0,225,
   - TSCH-Sim 0,274.
4. **Belirsizlik sınırı.** Kaynakların çöküş eşiği, Cooja'nınkinden en az bir rejim yukarıda. Cooja R1'den itibaren çöküyor; TSCH-Sim yalnızca R4'te, 6TiSCH R4'te 1/10. Kaynak simülatörler Cooja'nın çöküş eşiğini **görmüyor**.
   - Olası nedenler `[HYPOTHESIS]`, §2.2'deki doğrulanmış yapısal farklar: TSCH-Sim'de yalnızca storing MOP ve DIO zamanlayıcı sapması; 6TiSCH'te olasılıksal EB ve 17,5 s desync eşiği.

**Bölümün sonucu:** "Tek bir ortalama metrik" raporlamak, iki modlu bir dağılımı yanıltıcı biçimde özetliyor. Raporlama birimi şu üçlü olmalı: **(çöküş olasılığı, sağlıklı mod dağılımı, çöküş modu dağılımı)**. Bu üçlü, benchmark platformunun "Tri-Modal" skoruna dönüştü (§4).

**Kaynak:** `docs/POC_RESULTS.md` §2–4, `docs/POC_V2_RESULTS.md` §3–5, `docs/POC_V3_RESULTS.md` Özet, §4, §6–7, `docs/POC_V4_RESULTS.md` Özet, Tablo V4-1 / V4-2 / V4-3, §7. Grafikler: `figures/fig4_error_reduction_3sim.png`, `figures/fig7_v4_bimodal_calibration.png`.

![V4 iki modlu kalibrasyon](figures/fig7_v4_bimodal_calibration.png)

---

## 4. Açık Çok-Simülatörlü TSCH Benchmark ve Leaderboard Platformu

### 4.1 Mimari: eklenti ve izolasyon

- **Senaryo tek kaynaktan üretiliyor.** Bir senaryo dosyası (`benchmark/schemas/scenario.schema.json`) topolojiyi, radyoyu, trafik profillerini, TSCH/MAC ayarlarını, ölçüm penceresini, çöküş kuralını ve seed'leri tanımlar. Harness bu tanımdan üç simülatörün girdilerini üretir.
- **Çizelgeleyici bir eklenti.** Her çizelgeleyici bir klasördür (`benchmark/submissions/<id>/submission.json`). Dosya her simülatör için bir adaptör bildirir:
  - 6TiSCH Simulator: Python çizelgeleme fonksiyonu eklentisi; fork gerekmez.
  - TSCH-Sim: `.mjs` eklentisi; TSCH-Sim'in özel bir kopyasında çalışır.
  - Cooja: Contiki-NG modülleri, kaynak dosyalar ve `#define`'lar.
- **Korunan anahtarlar (izolasyon).** Adaptörler yalnızca çizelgeleyici ayarlarını değiştirebilir. Topoloji, radyo, trafik, MAC retry/backoff/kuyruk, zamanlama ve seed üzerine yazma girişimleri reddedilir.
- **Sadakat beyanı.** Her adaptör `native`, `port` ya da `unavailable` olarak işaretlenir. Port'ların bilinen davranış sapmaları beyan edilir ve leaderboard'da gösterilir.
- **Hücre kullanım kontrolü** `[VERIFIED]`: Çizelgeleyicinin trafiği gerçekten kendi hücrelerinde taşıyıp taşımadığı `harness/verify_cells.py` ile kontrol edilir. Yeni çizelgeleyicilerde unicast çerçevelerin ≥ %99,5'i kendi hücrelerinde taşınıyor.
- **Çekirdek doğrulaması** `[VERIFIED]`: Minimal adaptörü PoC v3 koşularını birebir yeniden üretiyor. 18/18 koşuda KPI farkı 0.

### 4.2 Tri-Modal değerlendirme ve CSCS

| Bileşen | Tanım | Etiket |
|---|---|---|
| 1. P_collapse | PDR_net < 0,95 veya ortalama gecikme > 10 s olan koşuların payı; Jeffreys %95 aralığı | `[VERIFIED]` tanım (V4 §1) |
| 2. Sağlıklı mod | Çökmeyen koşularda PDR_net, PDR, gecikme, DC ve kontrol hızının medyanı, çeyrekleri ve aralığı | `[VERIFIED]` |
| 3. Çöküş modu | Aynı metrikler, çöken koşularda | `[VERIFIED]` |
| CSCS | (1 − \|p_s − p_ref\|) · [(1 − p_ref) · A_healthy + p_ref · A_collapse]; A = mean_m exp(−W1), logit / log ölçekte; %90 seed bootstrap | `[PROPOSED]` |
| Resmi sıra | Profil başına, yalnızca Cooja: düşük P_collapse → yüksek sağlıklı PDR_net → düşük sağlıklı gecikme | `[PROPOSED]` |

**CSCS (Cross-Simulator Consistency Score)** 0–1 arasında bir değerdir. Bir kaynak simülatörün, belirli bir çizelgeleyici için hem çöküş olasılığında hem de mod içi dağılımlarda Cooja ile ne kadar uyuştuğunu ölçer.

### 4.3 Referans çizelgeleyiciler ve sonuçlar (tree16_v3, 450 koşu)

**Matris** `[VERIFIED]`: 5 çizelgeleyici × 3 profil (R1_light, R2_mod, R3_heavy) × 10 seed × 3 simülatör = 450 koşu, `n_failed = 0`.
- İki koşunun tekrarlanması gerekti: biri düzeltilen bir `KeyError`, diğeri `TEST OK`'tan sonra oluşan bir Cooja kapanış NPE'si.
- Minimal'in Cooja çöküş sayıları (2/10, 6/10, 8/10), V4 Tablo V4-1 ile birebir aynı. Bu, platformun PoC sonuçlarını yeniden üretebildiğini gösteriyor.

**Genel sıralama** (yalnızca Cooja; P_collapse ve CSCS üç profilin ortalaması) `[VERIFIED]`:

| # | Çizelgeleyici | Sadakat (6TiSCH / TSCH-Sim / Cooja) | Cooja P_collapse | CSCS |
|---|---|---|---|---|
| 1 | Dedicated static (merkezî, çakışmasız) | port / port / port | 0,00 | 0,81 |
| 2 | Orchestra link-based (ALICE'den esinlenen, RPL storing) | port / native / native | 0,00 | 0,74 |
| 3 | Orchestra SB (sender-based, RPL storing) | port / native / native | 0,00 | 0,74 |
| 4 | Orchestra RB (receiver-based, RPL non-storing) | port / native / native | 0,00 | 0,75 |
| 5 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0,53 | 0,16 |

**Profil ayrıntısı** (Cooja; sağlıklı mod medyanları) `[VERIFIED]`:

| Çizelgeleyici | R1: P_collapse · gecikme [s] · DC [%] | R3: P_collapse · gecikme [s] · DC [%] | CSCS R1 (6TiSCH / TSCH-Sim) |
|---|---|---|---|
| Dedicated static | 0/10 · 0,15 · 3,49 | 0/10 · 0,14 · 3,50 | 0,73 / 0,90 |
| Orchestra link-based | 0/10 · 0,21 · 4,24 | 0/10 · 0,21 · 4,25 | 0,65 / 0,86 |
| Orchestra SB | 0/10 · 0,27 · 4,24 | 0/10 · 0,27 · 4,25 | 0,65 / 0,86 |
| Orchestra RB | 0/10 · 0,32 · 2,76 | 0/10 · 0,35 · 2,77 | 0,63 / 0,88 |
| 6TiSCH Minimal | **2/10** · 1,93 · 0,99 | **8/10** · 1,36 · 18,95 | 0,30 / 0,47 |

**Yorum:**
- `[VERIFIED]` Çökmeyen çizelgeleyicilerde TSCH-Sim'in CSCS'i (0,82–0,90) 6TiSCH'inkinden (0,63–0,73) sistematik olarak yüksek. Bu, §2.2'deki "TSCH-Sim, Contiki-NG'ye daha yakın" bulgusuyla uyumlu.
- `[VERIFIED]` Minimal'de iki kaynak da 0/10 çöküş veriyor, Cooja 2–8/10. Bu yüzden CSCS R3'te 0,01'e düşüyor.

### 4.4 Web platformu

Canlı leaderboard (<https://aykhan28.github.io/tsch-bench/>) dört sekmeden oluşur:

1. **Leaderboard:** Dört sıralama modu var: resmi, gecikme, enerji (DC) ve dengeli Pareto. Resmi olmayan modlar Cooja mod-karışım beklentilerine göre sıralar.
2. **Case studies.**
3. **Paper Metric Translator:** Kullanıcı kendi 6TiSCH Simulator sonuçlarını girer ve beklenen Cooja davranışını %95 aralıklarla alır. Hesap tamamen tarayıcıda yapılır.
4. **Generalization:** Topoloji genelleme sonuçları.

Her teknik terim için tıklamayla açılan, sade İngilizce bir açıklama kutusu (ⓘ) var. v1.4.1'de sayfa 1280 px genişliğinde yatay taşma olmadan görüntüleniyor. Bu, headless Chromium'da 5 genişlik × 4 sekme üzerinde ölçüldü.

**Kaynak:** `benchmark/README.md` ("Scoring", "Verification of the core"), `benchmark/leaderboard/LEADERBOARD.md` ("Overall", "tree16_v3 / R1–R3").

---

## 5. Literatür Vaka Doğrulamaları (MSF ve ALICE)

### 5.1 Tahminciler ve ölçüt

| Tahminci | Çöküş bileşeni | Sağlıklı mod | Eğitim verisi |
|---|---|---|---|
| **M1** — V4 aktarımı | V4 lojistiği (tıkanıklık indeksi c) | V4 mod içi Ridge | 40 Cooja Minimal koşusu |
| **M2** — V4-C1 + çizelgeleyiciler arası kalibrasyon `[PROPOSED]` | M1 ile aynı | T(Cooja) = a + b · T(6TiSCH sağlıklı medyanı); küme bootstrap | 5 çizelgeleyici × 3 profil; doğrulama **leave-one-scheduler-out** |
| **Naif** | — | 6TiSCH değeri olduğu gibi Cooja tahmini sayılır | — |

**CSPA (Cross-Simulator Prediction Accuracy)** `[PROPOSED]`: Gerçek Cooja koşularının %95 öngörü aralığına düşen payı. PDR, gecikme, DC ve kontrol üzerinden ortalanır; nominal değer 0,95.

CSPA'nın önemli bir sınırı var: profil başına n = 10 olduğundan 1,00'lik kapsama, aralıkların kalibre olduğunu kanıtlamaz. Bu yüzden CSPA, medyan hatasıyla birlikte okunmalıdır.

### 5.2 Vaka B — ALICE'den esinlenen Orchestra link-based

**Kapsam notu** `[VERIFIED]`: Contiki-NG'deki kural link tabanlı hücre ataması yapar. Ancak ALICE'in ASFN ile döndürülen, zamana bağlı hash'i bu kodda yok; "tam ALICE" üç simülatörün hiçbirinde bulunmuyor.

**Cooja tahmin doğruluğu** `[VERIFIED]`:

| Yöntem | CSPA | Gecikme medyan hatası | DC medyan hatası | Kontrol medyan hatası |
|---|---|---|---|---|
| Naif aktarım | **0,03** | %5 | %54 | %391 |
| M1 (V4 aktarımı) | 0,75 | %405 | %100 | %47 |
| **M2 (LOSO)** | **1,00** | %10 | %18 | %14 |

- **Naif aktarım neden başarısız?** 6TiSCH'in kontrol hızı (yaklaşık 27 /düğüm/dk) Cooja'dakinin (5,5) yaklaşık 5 katı. 6TiSCH'in DC'si (%1,9–2,0) ise Cooja'dakinin (%4,2) yaklaşık yarısı.
- **M1 neden başarısız?** Çöküş bileşeninde doğru: P̂ ≈ 0,01–0,02, gözlenen 0/10. Ama sağlıklı modda DC'yi yaklaşık %0'a, gecikmeyi yaklaşık 1 s'ye çekiyor; bunlar Minimal'e ait değerler. V4 modeli tek bir çizelgeleyicinin yük ekseninde kurulduğu için çizelgeleyiciler arası aktarıma yetmiyor.
- **Bütün çizelgeleyicilerde M2 (LOSO):** CSPA dört çizelgeleyicide 1,00. Farklı tek çizelgeleyici olan Minimal dışarıda bırakıldığında 0,79'a düşüyor. Naif aktarımın CSPA'sı çizelgeleyiciye göre 0,03–0,30.
- **Sınır** `[HYPOTHESIS]`: Orchestra ailesinin üç üyesi ve statik çizelge birbirine çok benziyor. LOSO'da her biri neredeyse kopyası olan diğerlerinden öğreniyor; bu da testi iyimser yapıyor. Gerçekçi güvenilirlik beklentisi 0,79'a daha yakın.

### 5.3 Vaka A — MSF (RFC 9033; yalnızca 6TiSCH Simulator'da uygulanmış)

- `[VERIFIED]` MSF, 6TiSCH Simulator'da 6P etkin olarak çalışıyor. 60/60 koşu başarılı.
- `[VERIFIED]` **Slotframe 29'da 6TiSCH'te bile kısmen çöküyor:** R1 4/10, R2 5/10, R3 5/10. Bunlar hafif çöküşler: PDR_net 0,90–0,94, gecikme ≤ 0,71 s. Çöken 14 koşunun 14'ünde düşürmeler aynı düğümde toplanıyor (`max_retries`). Slotframe 101'de çöküş **0/30**.
- `[VERIFIED]` **M1 MSF için kullanılamaz.** MSF'nin indeksi c = +9,7…+11,9, eğitim aralığı ise [−1,30, +1,27]. Verdiği P̂ = 1,00 bir tahmin değil, ekstrapolasyon.
- `[VERIFIED]` sayılar, `[HYPOTHESIS]` yorum. **M2'nin Cooja sağlıklı mod tahmini (L = 29, R1):**
  - PDR %92,1 [84,7, 95,5]; girdi kalibrasyon aralığının dışında olduğu için ekstrapolasyon.
  - Gecikme 0,33 s [0,25, 0,61].
  - DC ve kontrol için kalibrasyon eğimi 0'dan ayırt edilemiyor. Bu iki tahmin, MSF girdisinin bir çevirisi değil, havuzlanmış Cooja düzeyidir.
- **MSF'nin Cooja'daki çöküş olasılığı belirlenemiyor.** Bunu sınamak için Contiki-NG'de bir MSF uygulaması gerekir `[OPEN]`.

**Kaynak:** `docs/CASE_STUDIES_VALIDATION.md` Özet, §1.2–1.3, Tablo CS-2 / CS-3 / CS-4, §2.1, §3.1.

---

## 6. Çoklu Topoloji Genelleme Analizi ve Contiki-NG Çekirdek Hatası Keşfi

### 6.1 Tasarım

Bu deney şu hakem itirazına yanıt olarak tasarlandı: "Tek bir 16 düğümlü topolojide eğittiniz; sonuçlar genelleniyor mu?"

- **Yeni topolojiler:** Üç topoloji eklendi. Radyo, MAC, trafik, slotframe ve firmware tree16_v3 ile bayt bayt aynı; yalnızca düğüm sayısı ve koordinatlar değişti.
- **Koşular:** 270 yeni koşu, hepsi `exit 0`. tree16_v3'ün 450 koşusuyla birlikte **dört topolojide 720 benchmark koşusu** var.
- **Eşleşme** `[VERIFIED]`: Koordinatlar üç simülatörde düğüm düğüm aynı.

| Topoloji | N | Ortalama hop | Kök derecesi | ρ_minimal R1 / R3 |
|---|---|---|---|---|
| tree16_v3 (referans) | 16 | 2,40 | 2 | 0,174 / 0,348 |
| T_small_10n (3 kol, seyrek) | 10 | 1,89 | 3 | 0,082 / 0,164 |
| T_dense_24n (kökte 8 düğümlü halka + radyal kollar) | 24 | 2,04 | 8 | 0,227 / 0,454 |
| T_deep_20n (6 ve 5 hop'luk iki zincir) | 20 | 3,58 | 2 | 0,329 / 0,657 |

### 6.2 Sıralama ve CSCS tutarlılığı `[VERIFIED]`

- **Dedicated static 6/6 hücrede 1. sırada.** Çöküş 0/5; sağlıklı gecikme 0,14–0,16 s ve topolojiden bağımsız.
- **Sıralama ters dönmüyor.** Üç çizelgeleyicinin sırası 4/6 hücrede tree16 ile aynı (Kendall τ-b = 1,00).
  - Kalan 2 hücre T_dense_24n'de bir **beraberlik**: Orchestra RB ve Minimal ikisi de 5/5 çöküyor (τ-b = 0,82).
  - Resmi olmayan modlar bu beraberliği tree16 ile aynı yönde bozuyor. Orchestra'nın çöküş modu çok daha hafif: gecikme 0,24 s'ye karşı 16,7 s.
- **CSCS çöküşsüz hücrelerde bir çizelgeleyici özelliği gibi davranıyor.**
  - Dedicated static: 6TiSCH için 0,69–0,74, TSCH-Sim için 0,86–0,90 (tree16: 0,73 ve 0,87–0,90).
  - Hücre içinde en yüksek CSCS'li çizelgeleyici 11/12 hücrede aynı.
  - Bütün çiftlerde Spearman 0,57 (n = 36). Çöküşlü hücrelerde CSCS, kaynakların çöküşü görüp görmediğine bağlı olarak değişiyor.
- **Minimal'in çöküşü topolojiye çok duyarlı:** T_small_10n 0/5 ve 0/5, T_dense_24n 5/5 ve 5/5, T_deep_20n 3/5 ve 5/5.

### 6.3 Sıfır-ayar (zero-shot) kalibrasyon aktarımı `[VERIFIED]`

M2 modeli yalnızca tree16_v3 verisiyle eğitilmişti; yeni topolojilerde **hiçbir katsayı yeniden eğitilmedi**.

| Topoloji | CSPA_healthy (M2) | CSPA_mixture | CSPA naif |
|---|---|---|---|
| T_small_10n | 0,88 | 0,88 | 0,25 |
| T_dense_24n | 1,00 | 0,86 | 0,20 |
| T_deep_20n | 0,90 | 0,94 | 0,09 |
| **Üçü birlikte** | **0,90** | **0,89** | **0,18** |

- **Sağlıklı mod aktarılıyor.** CSPA_healthy 0,90 (nominal 0,95), tree16 içindeki LOSO aralığı olan 0,79–1,00'ın içinde.
  - Kontrol yükü medyan hatası M2'de %10, naif aktarımda %475.
  - PDR medyan hatası yaklaşık %0.
- **Görev döngüsü aktarılmıyor.** M2'nin medyan hatası %71, naif aktarımda %46. M2'nin DC eğimi 0'dan ayırt edilemiyor; DC çevirisi topolojiye ve çizelgeleyiciye özgü bir kalibrasyon gerektiriyor.
- **Çöküş bileşeni (V4-C1) aktarılmıyor.** 18 hücrenin 17'sinde c eğitim aralığının dışında; |P̂ − p| = 0,13.
  - Yön çoğunlukla doğru: düşük uçta 13 hücrenin 12'si doğru, yüksek uçta Minimal için P̂ = 0,97 ve gözlenen 3/5–5/5.
  - En önemli kaçırma, T_dense_24n'deki Orchestra RB çöküşü (P̂ = 0,29–0,34, gözlenen 5/5). Kaynak simülatörlerde bu çöküş hiç görülmüyor.

### 6.4 Contiki-NG Orchestra `rpl_ns` hatası: keşif, kök neden, yama

**Belirti** `[VERIFIED]`:
- T_dense_24n'de Orchestra RB, Cooja'da **10/10 koşuda** çöküyor. PDR_net 0,68–0,92, gecikme normal (0,22–0,32 s).
- Aynı topolojide 6TiSCH portu ve TSCH-Sim'de çöküş 0/10.
- Diğer üç topolojideki 50 Orchestra Cooja koşusunun hiçbirinde bu durum görülmüyor.
- Log imzası:
  - `queue 0/16 10/10`: global TSCH kuyruğu dolu.
  - `! add packet failed` ve `! can't send packet` satırları.
  - RPL'e `status 6` (`MAC_TX_QUEUE_FULL`) dönüyor.

**Kök neden** `[VERIFIED]`. Kod yolu satır satır okundu ve loglarla eşleştirildi. Dosya: `os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c`.

1. **Çift bağ.** `add_uc_link()` (satır 73-87) TX|SHARED bağını `do_remove = 0` ile ekliyor. Halkadaki kardeş düğüm hem zaman kaynağı (`new_time_source()`, satır 139) hem de DS6 komşusu (`neighbor_updated()`, satır 100-107) olduğu için aynı hücreye iki bağ kuruluyor.
2. **İki bağın birlikte silinmesi.** İlk RPL ebeveyni kök olunca `new_time_source()` → `remove_uc_link()` (satır 138) → `tsch_schedule_remove_link_by_offsets()` (`tsch-schedule.c:345-364`) çağrılıyor ve o hücredeki **iki bağ da** siliniyor.
3. **Bağ geri gelmiyor.** Kardeş DS6 komşusu olarak kaldığı için `neighbor_updated()` bir daha çağrılmıyor.
4. **Paketler takılıyor.** `select_packet()` (satır 109-130), TX bağı olup olmadığına bakmadan çerçeveyi kardeşin slotuyla damgalıyor. `TSCH_WITH_LINK_SELECTOR` etkin olduğundan damgalı paket ortak hücreden de gönderilemiyor (`tsch-queue.c:434-443`).
   - 10 dakika sonra link istatistikleri bayatlıyor (`link-stats.c:50`) ve RPL-Lite kardeşi unicast DIO ile yoklamaya başlıyor.
   - Bu paketler süresiz bekliyor ve `QUEUEBUF_NUM` havuzunu tüketiyor.

**Neden yalnızca bu topolojide?** `[VERIFIED]` Halka geometrisinde derinlik-1 düğümleri birbirini duyuyor. Bir düğüm TSCH'ye bir kardeşin EB'si üzerinden katılıyor, ama ilk RPL ebeveyni olarak kökü seçiyor. Diğer topolojilerde aynı derinlikteki düğümler birbirini duymadığı için bu sıra oluşmuyor.

**Şeffaflık notu:** v1.2'deki ilk hipotez "kardeş DS6 tablosunda değil" idi. Bu hipotez loglarla çürütüldü ve yukarıdaki mekanizmayla değiştirildi.

**Minimal reproducer** (3 düğüm, olay tetiklemeli hareketlilik, simülasyonda 60 dk) `[VERIFIED]`:

| Değişken | Seed 1–5 | İlk kuyruk hatası |
|---|---|---|
| Yamasız, hızlı probing (10 s) | 5/5 FAIL | 810–1157 s |
| Yamasız, stok probing (90 s) | 5/5 FAIL | 1464–1924 s |
| Fix A (`select_packet` için TX bağı kontrolü) | 5/5 PASS | — |
| Fix B (yalnızca zaman kaynağına giden çerçeveler) | 5/5 PASS | — |
| Fix C (eski zaman kaynağı hâlâ DS6 komşusuysa bağını koru) | 5/5 PASS | — |
| **Fix A+C (önerilen yama)** | **5/5 PASS** | — |

**Benchmark doğrulaması** `[VERIFIED]` (R1_light, 5 seed):

| Senaryo | Çöküş | PDR_net medyan | Gecikme medyan |
|---|---|---|---|
| T_dense_24n yamasız | **5/5** | 0,822 | 0,239 s |
| T_dense_24n Fix A+C | **0/5** | 1,000 | 0,241 s |
| tree16_v3 yamasız → Fix A+C (regresyon) | 0/5 → 0/5 | 1,000 → 1,000 | Seed başına **birebir aynı** |

- Fix B dense'te medyan gecikmeyi yaklaşık 23 ms artırdı (0,263'e karşı 0,240 s) ve aşağı yön trafiği paylaşımlı hücreye kaydırıyor. Bu yüzden upstream'e önerilmedi.
- Yama hem pin'lenen sürüme hem de güncel `develop`'a (`b6492b297`) `git apply --check` ile uyarısız uygulanıyor.
- `-Werror` ile `cooja`, `zoul` ve `nrf52840` hedeflerinde 0 uyarıyla derleniyor.
- Reproducer güncel `develop` üzerinde de aynı sonucu veriyor: yamasız 5/5 FAIL, yamalı 5/5 PASS.

**Upstream durumu:** Issue [#3354](https://github.com/contiki-ng/contiki-ng/issues/3354) ve PR [#3355](https://github.com/contiki-ng/contiki-ng/pull/3355) 2026-12-12'de açıldı ve inceleme bekliyor.

**Önem:** Bu bulgu, §3.4'teki genel sonucun ("soyut simülatörler Cooja'nın çöküş riskini görmüyor") kaynak koduna kadar izlenmiş somut bir örneğidir. Ayrıca çok-simülatörlü bir benchmark'ın, referans simülatörün kendi yazılım yığınındaki hataları da ortaya çıkarabildiğini gösteriyor.

**Kaynak:** `docs/GENERALIZATION_RESULTS.md` Özet, §1–5, `docs/upstream_bug_report/VALIDATION_REPORT.md` Özet, §1–3, §5. Grafik: `figures/fig8_multi_topology_generalization.png`.

![Çoklu topoloji genelleme](figures/fig8_multi_topology_generalization.png)

---

## 7. Yayın Planı ve Sonraki Adımlar

### 7.1 Hedef dergiler ve önerilen katkı çerçevesi

**Hedef dergiler:**
- IEEE Internet of Things Journal
- Elsevier Computer Networks

**Önerilen makale katkıları:**

1. **Üç TSCH simülatörünün kaynak kod düzeyinde yapısal denetimi.** 5 eksen; dosya ve satır numarasıyla belgelenmiş farklar ve 6 simülatör kod hatası (§2).
2. **Bulgu: Stres altında referans simülatörün iki modlu (sağlıklı / çöküş) davranışı.** Bu yüzden tek modlu kalibrasyon hem koşu bazında hem de belirsizlik nicelendirmede yetersiz kalıyor (§3.3).
3. **Yöntem: İki bileşenli (karışım) dönüşüm modeli** ve sınırının açık gösterimi: soyut simülatörler çöküş eşiğini taşımıyor (§3.4).
4. **Açık, eklentili, izolasyonlu çok-simülatörlü benchmark.** Tri-Modal raporlama, CSCS ve canlı leaderboard (§4).
5. **Doğrulama:** Çizelgeleyiciler arası ve topolojiler arası (zero-shot) tahmin doğruluğu. CSPA naif aktarımda 0,03–0,30, kalibre modelde 0,79–1,00; topolojiler arası 0,90 (§5–6).
6. **Referans yığında hata keşfi, yaması ve upstream katkısı** (§6.4).

### 7.2 Gönderim öncesi hazırlık durumu

**Hazır olanlar:**
- Bütün deneyler, sayılar ve grafikler (300 DPI) üretildi ve depoda sürüm etiketleriyle tekrarlanabilir.
- Her iddia `[VERIFIED]` / `[HYPOTHESIS]` / `[PROPOSED]` olarak etiketli.
- Platform ve kod açık kaynak (MIT lisansı).

**Hakemlerin büyük olasılıkla soracağı, kaynak belgelerde açıkça sınır olarak kayıtlı noktalar.** Bunların gönderimden önce kapatılması ya da makalede sınır olarak açıkça yazılması önerilir:

| Sınır | Durum | Kaynak |
|---|---|---|
| Genelleme hücrelerinde n = 5 seed; 0/5 için Jeffreys %95 aralığı [0, 0,38] | `[OPEN]` | GENERALIZATION §6 |
| Yalnızca UDGM ve ideal iletişim bağları; kayıplı ve iz (trace) tabanlı bağlar test edilmedi | `[OPEN]` | GENERALIZATION §6 |
| CSCS ve sıralama kuralı dış bir ölçütle doğrulanmadı | `[PROPOSED]` | benchmark/README |
| Çöküş indeksi (V4-C1) topolojiye bağımlı; düğüm başına normalize öznitelikler gerekiyor | `[OPEN]` | GENERALIZATION §5.2, §7 |
| DC çevirisi aktarılmıyor (medyan hata %71); hiyerarşik M2-DC modeli önerildi | `[OPEN]` | GENERALIZATION §5.2, §7 |
| Çizelgeleyiciler arası LOSO testi, benzer Orchestra ailesi nedeniyle iyimser | `[HYPOTHESIS]` | CASE_STUDIES §3.1 |
| MSF için Cooja karşılığı yok; Cooja'daki çöküş olasılığı belirlenemiyor | `[OPEN]` | CASE_STUDIES §2.1 |
| Kalibrasyon için rejim ekseninde yalnızca 4 nokta; 8–10 rejim önerildi | `[OPEN]` | POC_V3 §8, POC_V4 §8 |
| `rpl_ns` yaması R3_heavy, T_small_10n ve T_deep_20n'de koşulmadı; MRHOF altında tetikleyici aranmadı; uncrustify stil kontrolü çalıştırılmadı | `[OPEN]` | VALIDATION_REPORT §1, §3, §5 |

### 7.3 Önerilen sonraki adımlar (öncelik sırasıyla)

1. **Upstream süreci.** Contiki-NG bakımcılarının #3354 ve #3355'e geri bildirimlerini izlemek; gerekirse yamayı revize etmek. Kabul edilmesi, makalede güçlü bir dış doğrulama olur.
2. **Topolojiden bağımsız çöküş indeksi.** ρ_eff'i düğüm başına normalize etmek ve kök komşuluğu yoğunluğunu öznitelik olarak eklemek. Ardından 4 topoloji ile leave-one-topology-out testi yapmak.
3. **Seed ve rejim sayısını artırmak.** Genelleme hücrelerini 10 seed'e çıkarmak; kalibrasyon ekseninde 8–10 yük rejimi kullanmak (V3/V4 önerisi).
4. **Kayıplı ve trace tabanlı link modeliyle en az bir topoloji eklemek.** Bu, UDGM sınırını kapatır.
5. **Hiyerarşik DC kalibrasyonu.** Çizelgeleyici sınıfını (adanmış / otonom / paylaşımlı) ortak değişken olarak kullanmak.
6. **Makale taslağı.** §7.1'deki altı katkı ve §7.2'deki sınır tablosu iskelet olarak kullanılabilir.

### 7.4 Açık kaynak çıktılar

| Çıktı | Konum |
|---|---|
| Depo (kod, senaryolar, sonuçlar, belgeler) | <https://github.com/aykhan28/tsch-bench> |
| Canlı leaderboard | <https://aykhan28.github.io/tsch-bench/> |
| Upstream issue / PR | [contiki-ng/contiki-ng#3354](https://github.com/contiki-ng/contiki-ng/issues/3354) / [#3355](https://github.com/contiki-ng/contiki-ng/pull/3355) |
| Yama ve minimal reproducer | `docs/upstream_bug_report/` |
| Yeni çizelgeleyici ekleme rehberi | `benchmark/CONTRIBUTING_SCHEDULER.md` |
| Sürüm etiketleri | `v0.1-poc-2sim`, `v0.2-audit-3sim`, `v0.3-poc-v2-3sim`, `v0.4-poc-v3-bimodal`, `v0.5-poc-v4-theory-complete`, `v0.6-benchmark-core`, `v1.0-benchmark-suite`, `v1.1-platform-release`, `v1.2-generalization-suite`, `v1.3-upstream-bug-report`, `v1.4-ui-and-release`, `v1.4.1-ui-polish` |
