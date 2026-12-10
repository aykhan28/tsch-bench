# PoC v4 Sonuçları — İki Bileşenli (Hurdle/Karışım) Dönüşüm Modeli, v3 Verisi Üzerinde

Tarih: 2026-12-10. Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak kullanılır.

- **Yeni koşu yok.** Girdi, v3'ün 120 koşusundan `analyze_poc_v3.py` ile üretilen `experiments/pilot_v3_3sim/analysis/{per_run.csv, per_node.csv}` dosyalarıdır.
- **Betik:** `scripts/analyze_poc_v4_mixture.py`. Çıktılar `experiments/pilot_v3_3sim/analysis/v4/{summary_v4.json, tables_v4.md}`, grafik `docs/figures/fig7_v4_bimodal_calibration.png` (300 DPI).
- **Önceden belirleme:** Tasarım, betik ilk kez çalıştırılmadan önce `docs/mathematical_models.md` §7'ye yazıldı. Sonradan yalnızca grafik düzeni değişti (§6).
- Aşağıdaki bütün sayılar `[VERIFIED]`, yani bu çıktılardan birebir alındı. Yorumlar ayrıca etiketlendi.

## Özet

| Soru | Sonuç |
|---|---|
| Karışım modeli imkânsız PI genişliklerini ortadan kaldırıyor mu? | **Evet.** `[VERIFIED]` PDR'de LORO %95 PI genişliği 42–52 pp ve [0, 100] içinde kalıyor; v3'te heteroskedastik Gauss PI 222–370 pp, homoskedastik 56–61 pp idi. Kapsama bütün metrik × yöntem kombinasyonlarında %88–95, yani hedef bandın içinde. |
| Karışım, tek modlu modelden daha mı iyi? | **Kısmen.** `[VERIFIED]` Rejim ortalaması hatası 4 metrikte de düşüyor (PDR 5,69 → 3,98 pp; DC 5,66 → 2,48 pp). CRPS'de anlamlı kazanç yalnızca görev döngüsünde (taban −1,67 pp, p = 0,008; 6TiSCH −1,67 pp, p = 0,004). |
| Kaynak simülatör, simülatörsüz tabanı geçiyor mu? | **Hayır.** `[VERIFIED]` 6TiSCH → Cooja tabanla istatistiksel olarak aynı (bütün metriklerde \|Δ CRPS\| < %2, p > 0,4). TSCH-Sim → Cooja dört metrikte de **anlamlı ölçüde kötü** (p ≤ 0,004). |
| Rejim ortalaması ne kadar iyi tahmin ediliyor? | `[VERIFIED]` Taban ve 6TiSCH karışımında rejim ortalaması MAE'si, Cooja rejim ortalamasının standart hatası düzeyinde (PDR 3,7–4,0 pp, SE 3,7 pp; DC 2,2–2,5 pp, SE 2,2 pp). 40 koşuluk referans verisiyle bundan daha iyisi ölçülemez. |

**Ana yorum** `[HYPOTHESIS]`: v3'teki PI patlamasının asıl nedeni tek modlu Gauss varsayımı ile orijinal birimde varyans ekstrapolasyonuydu. Sınırlı dönüşüm uzayında bootstrap kullanmak bu sorunun büyük kısmını çözüyor: tek modlu sürüm bile PDR'de 50 pp. Karışım yapısı genişliği bir adım daha daraltıyor ve rejim ortalamasını iyileştiriyor.

Kaynak simülatörün bilgi katkısı ise Bileşen 1'de, yani çöküş olasılığında ortaya çıkmıyor. Bunun nedeni, 6TiSCH'in ve TSCH-Sim'in R1–R3 aralığında hiç çökmemesi. TSCH-Sim'de çöküş yalnızca R4'te başlıyor (3/10), Cooja'da ise R1'den itibaren var (2/10). Kaynaklar Cooja'nın çöküş eşiğini "görmüyor".

## 1. Mod tanımı ve kaynak tıkanıklık indeksi

### Tablo V4-1 — Mod yapısı (birincil tanım: PDR_net < %95 veya gecikme > 10 s)

| Rejim | ρ | Cooja çöküş oranı | 6TiSCH çöküş oranı | TSCH-Sim çöküş oranı | c (6TiSCH) | c (TSCH-Sim) | c (taban = ρ z) |
|---|---|---|---|---|---|---|---|
| R1_light | 0.174 | 2/10 | 0/10 | 0/10 | -1.30 | -0.69 | -1.38 |
| R2_mod | 0.261 | 6/10 | 0/10 | 0/10 | -0.57 | -0.65 | -0.43 |
| R3_heavy | 0.348 | 8/10 | 0/10 | 0/10 | +0.60 | -0.38 | +0.52 |
| R4_stress | 0.418 | 8/10 | 1/10 | 3/10 | +1.27 | +1.72 | +1.28 |

`[VERIFIED]` Rejim düzeyindeki ortalama hop, her iki kaynakta ve her rejimde 2,400. Hop sayısı yükle değişmediği için §7.2'deki kurala göre indeksten otomatik olarak çıktı (Tablo V4-7). Kuyruk doluluğu yerine düşürülen paket oranı vekil olarak kullanıldı (§7.2).

### Tablo V4-7 — Kaynak öznitelikleri (rejim ortalaması) ve indeks işaretleri

| Kaynak | Öznitelik | işaret | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|---|
| 6TiSCH | retx | + | 0.3997 | 0.4202 | 0.443 | 0.4448 |
| 6TiSCH | ctrl_rate | − | 23.83 | 23.02 | 22.47 | 20.92 |
| 6TiSCH | rho_eff | + | 2.368 | 2.423 | 2.536 | 2.478 |
| 6TiSCH | drop_rate | + | 0.004531 | 0.005231 | 0.007576 | 0.007624 |
| 6TiSCH | hop | sabit/NaN — dışarıda | 2.4 | 2.4 | 2.4 | 2.4 |
| 6TiSCH | src_collapse | + | 0 | 0 | 0 | 0.1 |
| TSCH-Sim | retx | + | 0.2529 | 0.3101 | 0.3323 | 0.4492 |
| TSCH-Sim | ctrl_rate | + | 4.107 | 3.887 | 3.887 | 4.354 |
| TSCH-Sim | rho_eff | + | 0.5498 | 0.6326 | 0.7228 | 0.9424 |
| TSCH-Sim | drop_rate | + | 0 | 0 | 0.006307 | 0.04808 |
| TSCH-Sim | hop | sabit/NaN — dışarıda | 2.4 | 2.4 | 2.4 | 2.4 |
| TSCH-Sim | src_collapse | + | 0 | 0 | 0 | 0.3 |

`[VERIFIED]` TSCH-Sim indeksi R1–R3'te neredeyse düz (−0,69, −0,65, −0,38), R4'te ise sıçrıyor (+1,72). Bunun nedeni, düşürülen paket oranının ve kaynaktaki çöküş oranının yalnızca R4'te sıfırdan ayrılması. Cooja'nın çöküş oranı ise R1'den R3'e hızla artıyor (0,2 → 0,6 → 0,8).

Doğrusal bağlantı fonksiyonu bu iki eğriyi eşleyemiyor. TSCH-Sim'in LORO'da R1'i 0,70 ve R3'ü 0,47 öngörmesinin nedeni bu (Tablo V4-2).

## 2. Bileşen 1: çöküş olasılığı

### Tablo V4-2 — Bileşen 1: p_collapse, LORO

| Yöntem | R1 p̂ (gözlenen) | R2 p̂ (gözlenen) | R3 p̂ (gözlenen) | R4 p̂ (gözlenen) | ort. |p̂−p| | Brier |
|---|---|---|---|---|---|---|
| Simülatörsüz taban | 0.55 (0.2) | 0.48 (0.6) | 0.70 (0.8) | 0.87 (0.8) | 0.163 | 0.219 |
| 6TiSCH → Cooja | 0.57 (0.2) | 0.42 (0.6) | 0.71 (0.8) | 0.87 (0.8) | 0.175 | 0.225 |
| TSCH-Sim → Cooja | 0.70 (0.2) | 0.48 (0.6) | 0.47 (0.8) | 0.85 (0.8) | 0.250 | 0.274 |

## 3. V4 ana özet tablosu

### Tablo V4-3 — V4 ana özet (LORO, 4 katlı; 40 Cooja koşusu)

Δ CRPS = koşu başına CRPS(yöntem) − CRPS(simülatörsüz karışım tabanı); negatif = daha iyi. GA: rejim içinde tabakalı bootstrap; p: Wilcoxon.

| Metrik | Yöntem | Rejim ort. MAE | Cooja ort. SE | CRPS | Δ CRPS vs taban [%95 GA] (p) | W1 | PI kapsama | PI genişliği |
|---|---|---|---|---|---|---|---|---|
| PDR [pp] | Tek modlu taban (karşılaştırma) | 5.69 | 3.72 | 7.113 | — | 6.78 | 92% | 50.04 |
| PDR [pp] | Karışım · Simülatörsüz taban | 3.98 | 3.72 | 6.701 | — (referans) | 5.80 | 90% | 43.41 |
| PDR [pp] | Karışım · 6TiSCH → Cooja | 3.70 | 3.72 | 6.630 | -0.071 [-0.227, 0.084] (0.45) | 5.66 | 90% | 42.19 |
| PDR [pp] | Karışım · TSCH-Sim → Cooja | 8.68 | 3.72 | 8.269 | 1.568 [0.508, 2.502] (0.0039) | 9.26 | 88% | 51.64 |
| Gecikme [s] | Tek modlu taban (karşılaştırma) | 5.55 | 3.34 | 6.631 | — | 9.05 | 92% | 70.47 |
| Gecikme [s] | Karışım · Simülatörsüz taban | 4.05 | 3.34 | 6.273 | — (referans) | 6.17 | 92% | 39.97 |
| Gecikme [s] | Karışım · 6TiSCH → Cooja | 3.95 | 3.34 | 6.284 | 0.011 [-0.109, 0.132] (0.69) | 6.38 | 95% | 40.60 |
| Gecikme [s] | Karışım · TSCH-Sim → Cooja | 9.52 | 3.34 | 8.141 | 1.868 [0.992, 2.623] (0.00094) | 10.81 | 95% | 54.62 |
| Görev döngüsü [pp] | Tek modlu taban (karşılaştırma) | 5.66 | 2.20 | 5.827 | — | 7.69 | 95% | 41.44 |
| Görev döngüsü [pp] | Karışım · Simülatörsüz taban | 2.48 | 2.20 | 4.161 | — (referans) | 3.43 | 95% | 29.58 |
| Görev döngüsü [pp] | Karışım · 6TiSCH → Cooja | 2.16 | 2.20 | 4.154 | -0.007 [-0.163, 0.141] (0.95) | 3.29 | 95% | 29.60 |
| Görev döngüsü [pp] | Karışım · TSCH-Sim → Cooja | 8.19 | 2.20 | 6.556 | 2.395 [1.417, 3.245] (5.4e-05) | 8.82 | 88% | 37.83 |
| Kontrol [/düğüm/dk] | Tek modlu taban (karşılaştırma) | 0.64 | 0.51 | 0.980 | — | 0.93 | 98% | 7.29 |
| Kontrol [/düğüm/dk] | Karışım · Simülatörsüz taban | 0.43 | 0.51 | 0.958 | — (referans) | 0.84 | 90% | 6.23 |
| Kontrol [/düğüm/dk] | Karışım · 6TiSCH → Cooja | 0.49 | 0.51 | 0.964 | 0.006 [-0.016, 0.024] (0.84) | 0.85 | 88% | 6.00 |
| Kontrol [/düğüm/dk] | Karışım · TSCH-Sim → Cooja | 0.85 | 0.51 | 1.094 | 0.136 [0.048, 0.213] (0.0015) | 1.07 | 92% | 6.22 |

**v3 ile karşılaştırma** (aynı 40 Cooja koşusu, LORO, ağ düzeyi):

| Metrik | v3 taban, Gauss homo / hetero | v3 grey-box, Gauss hetero (6TiSCH / TSCH-Sim) | v4 karışım (taban / 6TiSCH / TSCH-Sim) |
|---|---|---|---|
| PDR | 61,2 / 295,7 pp | 222,4 / 369,5 pp | 43,4 / 42,2 / 51,6 pp |
| Gecikme | 50,2 / 205,3 s | 148,0 / 977,9 s | 40,0 / 40,6 / 54,6 s |
| Görev döngüsü | 40,4 / 136,9 pp | 36,5 / 202,2 pp | 29,6 / 29,6 / 37,8 pp |
| Kontrol | 9,02 / 9,35 | 9,76 / 8,58 | 6,23 / 6,00 / 6,22 |

v3 değerleri `docs/POC_V3_RESULTS.md` Tablo B'den alındı.

## 4. Rejime göre ayrıntı

### Tablo V4-4 — Rejime göre: öngörülen vs gözlenen rejim ortalaması ve %95 PI

| Metrik | Yöntem | R1 ŷ [PI] / Cooja ort. | R2 ŷ [PI] / Cooja ort. | R3 ŷ [PI] / Cooja ort. | R4 ŷ [PI] / Cooja ort. |
|---|---|---|---|---|---|
| PDR | Simülatörsüz taban | 90.5 [69.4, 99.3] / 89.9 | 82.8 [45.1, 98.5] / 89.1 | 82.8 [62.1, 98.5] / 76.3 | 76.6 [43.2, 97.1] / 79.2 |
| PDR | 6TiSCH → Cooja | 90.1 [69.6, 99.2] / 89.9 | 83.9 [51.1, 98.6] / 89.1 | 82.3 [60.9, 98.5] / 76.3 | 75.6 [42.9, 96.9] / 79.2 |
| PDR | TSCH-Sim → Cooja | 83.7 [48.7, 98.4] / 89.9 | 83.7 [47.3, 97.6] / 89.1 | 88.2 [63.0, 98.4] / 76.3 | 67.9 [25.5, 96.6] / 79.2 |
| Gecikme | Simülatörsüz taban | 9.1 [0.2, 28.5] / 8.3 | 15.1 [0.2, 47.1] / 9.2 | 14.5 [1.9, 36.4] / 19.8 | 21.6 [0.3, 50.5] / 17.3 |
| Gecikme | 6TiSCH → Cooja | 9.3 [0.2, 27.6] / 8.3 | 14.2 [0.2, 49.1] / 9.2 | 14.9 [2.3, 37.7] / 19.8 | 22.3 [0.3, 50.9] / 17.3 |
| Gecikme | TSCH-Sim → Cooja | 14.2 [0.2, 36.3] / 8.3 | 14.1 [0.2, 41.9] / 9.2 | 10.1 [1.4, 40.9] / 19.8 | 35.0 [0.1, 101.3] / 17.3 |
| Görev döngüsü | Simülatörsüz taban | 8.4 [0.4, 20.0] / 6.1 | 12.5 [1.9, 30.0] / 11.0 | 16.7 [2.4, 34.1] / 20.3 | 23.4 [8.6, 47.5] / 20.9 |
| Görev döngüsü | 6TiSCH → Cooja | 9.0 [0.5, 20.5] / 6.1 | 11.1 [1.6, 28.7] / 11.0 | 17.4 [2.9, 34.5] / 20.3 | 23.7 [9.1, 48.7] / 20.9 |
| Görev döngüsü | TSCH-Sim → Cooja | 14.7 [1.0, 29.2] / 6.1 | 12.2 [1.0, 30.0] / 11.0 | 9.9 [1.1, 23.4] / 20.3 | 33.4 [8.5, 80.3] / 20.9 |
| Kontrol | Simülatörsüz taban | 6.7 [2.8, 11.1] / 5.7 | 6.6 [4.2, 10.1] / 7.0 | 7.2 [4.1, 9.7] / 7.2 | 7.0 [4.8, 10.1] / 7.3 |
| Kontrol | 6TiSCH → Cooja | 6.8 [3.0, 11.0] / 5.7 | 6.4 [4.2, 9.7] / 7.0 | 7.2 [4.2, 9.6] / 7.2 | 7.0 [4.9, 10.1] / 7.3 |
| Kontrol | TSCH-Sim → Cooja | 7.1 [3.5, 10.3] / 5.7 | 6.4 [4.3, 10.2] / 7.0 | 6.6 [3.6, 10.1] / 7.2 | 6.5 [4.3, 10.1] / 7.3 |

## 5. Karışımın katkısı ve duyarlılık

### Tablo V4-5 — Karışım vs tek modlu taban (aynı ρ girdisi): Δ CRPS

| Metrik | Yöntem | Δ CRPS vs tek modlu [%95 GA] (p) |
|---|---|---|
| PDR | Karışım · Simülatörsüz taban | -0.411 [-0.954, 0.105] (0.41) |
| PDR | Karışım · 6TiSCH → Cooja | -0.482 [-0.957, -0.017] (0.2) |
| PDR | Karışım · TSCH-Sim → Cooja | 1.157 [0.037, 2.072] (0.0024) |
| Gecikme | Karışım · Simülatörsüz taban | -0.358 [-0.769, 0.018] (0.21) |
| Gecikme | Karışım · 6TiSCH → Cooja | -0.347 [-0.786, 0.049] (0.24) |
| Gecikme | Karışım · TSCH-Sim → Cooja | 1.510 [0.444, 2.418] (0.00023) |
| Görev döngüsü | Karışım · Simülatörsüz taban | -1.666 [-2.306, -0.871] (0.0076) |
| Görev döngüsü | Karışım · 6TiSCH → Cooja | -1.673 [-2.273, -0.929] (0.0037) |
| Görev döngüsü | Karışım · TSCH-Sim → Cooja | 0.729 [-0.205, 1.546] (0.29) |
| Kontrol | Karışım · Simülatörsüz taban | -0.023 [-0.096, 0.049] (0.75) |
| Kontrol | Karışım · 6TiSCH → Cooja | -0.017 [-0.084, 0.048] (0.7) |
| Kontrol | Karışım · TSCH-Sim → Cooja | 0.113 [0.004, 0.207] (0.0098) |

### Tablo V4-6 — Duyarlılık: ortalama CRPS (LORO)

| Varyant | Metrik | Taban | 6TiSCH | TSCH-Sim |
|---|---|---|---|---|
| birincil | PDR | 6.701 | 6.630 | 8.269 |
| birincil | Gecikme | 6.273 | 6.284 | 8.141 |
| birincil | Görev döngüsü | 4.161 | 4.154 | 6.556 |
| birincil | Kontrol | 0.958 | 0.964 | 1.094 |
| dc>3% | PDR | 6.816 | 6.740 | 10.554 |
| dc>3% | Gecikme | 6.139 | 6.097 | 9.457 |
| dc>3% | Görev döngüsü | 4.252 | 4.212 | 8.326 |
| dc>3% | Kontrol | 0.929 | 0.937 | 1.054 |
| 2-means | PDR | 6.679 | 6.605 | 8.223 |
| 2-means | Gecikme | 6.282 | 6.279 | 8.084 |
| 2-means | Görev döngüsü | 4.105 | 4.097 | 6.507 |
| 2-means | Kontrol | 0.942 | 0.956 | 1.099 |
| retx-only index | PDR | 6.701 | 6.576 | 7.408 |
| retx-only index | Gecikme | 6.273 | 6.134 | 6.631 |
| retx-only index | Görev döngüsü | 4.161 | 3.917 | 5.105 |
| retx-only index | Kontrol | 0.958 | 0.940 | 1.015 |

Mod tanımı `dc>3%` ile Cooja çöküş oranları: R1 0.4, R2 0.9, R3 1.0, R4 1.0

Mod tanımı `2-means` ile Cooja çöküş oranları: R1 0.2, R2 0.6, R3 0.8, R4 0.9

Duyarlılık sonuçları `[VERIFIED]`:
- **Mod tanımı:** "DC > %3" ve "2-ortalamalar" tanımlarıyla sıralama aynı kalıyor: taban ≈ 6TiSCH, TSCH-Sim daha kötü. "DC > %3" tanımında Cooja R3 ve R4'te bütün koşuları çöküş sayıyor. Bu yüzden bu tanım daha kaba; birincil tanım 2-ortalamalar kümelemesiyle neredeyse çakışıyor (yalnızca R4'te 0,8'e karşı 0,9).
- **Yalnızca retx indeksi** `[HYPOTHESIS]` (keşifsel, önceden belirlenmedi): Bu varyantta 6TiSCH bütün metriklerde, TSCH-Sim'in açığı ise azalarak, tabana yaklaşıyor ya da tabanı biraz geçiyor (ör. DC CRPS 3,92'ye karşı 4,16 pp). Bunun anlamlılığı test edilmedi. Bir öznitelik seçme kararı sonuç görüldükten sonra verilirse buna sonradan uydurma (HARKing) denir; bu yüzden ancak yeni verideki bir doğrulamayla kabul edilebilir.

## 6. Sonradan yapılan değişiklikler

- fig7'nin alt satırındaki iki yatay çubuk paneli, okunabilirlik için tek bir gruplu panelle değiştirildi ("PI genişliği, tek modlu taban = 100"). Sayılar değişmedi (sabit RNG seed'i 0).
- Bunun dışında §7 tasarımından sapma yok.

## 7. Bulgular

1. `[VERIFIED]` **Sınırlı, iki modlu öngörü dağılımı kalibre ve bilgilendirici.**
   - Bütün yöntemlerde kapsama %88–95.
   - PI genişlikleri fiziksel aralığın içinde: PDR'de aralığın yaklaşık %42–52'si.
   - Kalan genişlik keyfi değil, Cooja'nın gerçek iki modlu yayılımı. Düğüm ortalaması PDR'de sağlıklı koşuların (16) medyanı %97,5 (aralık %79–98), çöken koşuların (24) medyanı %77,6 (aralık %47–91).
2. `[VERIFIED]` **Karışımın faydası en çok görev döngüsünde.** Normalize DC'nin medyanı sağlıklı modda %5,3 (aralık %1,0–24), çöküş modunda %19,9 (aralık %6,8–38). Modlar arasındaki ayrım en net bu metrikte. Karışım, CRPS'i tek modlu modele göre yaklaşık %29 düşürüyor (p < 0,01).
3. `[VERIFIED]` **Mevcut kaynak simülatörler çöküş olasılığı hakkında bilgi taşımıyor.** p_collapse tahmininde 6TiSCH ve taban eşit (Brier 0,225 / 0,219); TSCH-Sim daha kötü (0,274).
4. `[HYPOTHESIS]` **Kaynakların çöküş eşiği Cooja'nınkinden en az bir rejim yukarıda.** Bu eşiği yakalayacak bir kaynak sinyali bu senaryoda yok. Olası nedenler `docs/source_code_audit.md`'de doğrulanmış yapısal farklar:
   - TSCH-Sim yalnızca storing MOP destekliyor.
   - TSCH-Sim'in DIO zamanlayıcısı farklı çalışıyor.
   - 6TiSCH'te EB politikası olasılıksal ve desync eşiği 17,5 s.

## 8. Sonraki adımlar `[PROPOSED]`

- **Bileşen 1'i doğrusal olmayan bir bağlantıyla kurmak:** Kaynak çöküş oranı ile Cooja çöküş oranı arasında bir eşik kayması parametresi ($p_C(\rho) = p_S(\rho + \delta)$). Bunu tahmin edebilmek için hem kaynakta hem Cooja'da ρ ekseninde daha çok nokta gerekiyor (8–10 rejim).
- **Erken uyarı sinyali olarak kaynak dağılımının kuyruğu:** Ortalama retx yerine kaynakta en kötü düğümün retx'i veya ebeveyn değiştirme sıklığı gibi göstergeler kullanılabilir. Bunlar v3 loglarından yeniden ayrıştırma gerektiriyor; yeni koşu gerekmiyor.
- **Benchmark platformunda bu çerçevenin raporlama birimi:** "Metrik ortalaması" yerine "(p_collapse, sağlıklı mod dağılımı, çöküş modu dağılımı)" üçlüsü önerilir. Leaderboard skoru olarak CRPS ve PI kapsama/genişlik çifti kullanılabilir.
