# PoC v2 Sonuçları — 3 Simülatörlü Uyumlaştırılmış Pilot (6TiSCH Simulator · TSCH-Sim → Cooja)

Tarih: 2026-12-09. Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak kullanılır.

Bu belgedeki bütün sayılar `experiments/pilot_v2_3sim/runs/` altındaki 90 ham koşudan `scripts/analyze_poc_v2.py` ile üretildi. Ara dosyalar:
- `experiments/pilot_v2_3sim/analysis/per_run.csv`
- `summary.json`
- `tables.md`
- `smoke_join.json`

Sürümler `docs/VERSIONS.md` içinde. Senaryonun tek kaynağı `scripts/gen_pilot_v2_3sim.py` ve `experiments/pilot_v2_3sim/scenario_v2.json`. Model ekleri `docs/mathematical_models.md` §5'te.

## 1. Tasarım (v1 eksiklerinin giderilmesi)

| v1 sorunu | v2 çözümü | Etiket |
|---|---|---|
| 101 slotluk slotframe, 20 dk'da kararlı duruma ulaşılamadı | Slotframe 11 × 10 ms; 30 dk koşu, 10 dk ısınma; analiz penceresi 10–30 dk (PDR/gecikme için üretim zamanı 600–1770 s) | `[VERIFIED]` |
| Kanal sayısı eşitlenmemişti (4 ve 16) | Üç simülatörde 4 kanal (§5.1 tablosu) | `[VERIFIED]` |
| BE/retries farklı hedeflere eşitlenmişti | Retries 7 her yerde; BE 1..5 TSCH-Sim ve Contiki'de, 6TiSCH'te 1..7 (kod sabiti, §5.2) | `[VERIFIED]` |
| DIS/desync 6TiSCH'te farklı | TSCH-Sim ve Contiki: DIS 30 s, desync 120 s. 6TiSCH: 60 s ve 17,5 s, yalnızca kodla değişebilir; yapısal fark olarak belgelendi | `[VERIFIED]` |
| 2 rejim, 2 parametre → model tam belirli | 3 rejim (T = 20 / 10 / 6 s; ρ = 0.115 / 0.231 / 0.385) → 1 serbestlik dereceli uyum-eksikliği testi | `[VERIFIED]` |
| Capture/link modeli farklı | Aynı yönlü link matrisi (64 link). TSCH-Sim'de capture kapalı (`PHY_CO_CHANNEL_REJECTION_DB=-1000`) | `[VERIFIED]` |

**Seed'ler:**
- Matris: 2001–2010, aynı liste üç simülatörde.
- Smoke test: seed 2001.
- RNG akışları simülatörler arasında farklı olduğundan karşılaştırma dağılım düzeyindedir.

## 2. Smoke test (1 seed, 15 dk) — 10. dakikada kararlı durum katılımı

**Katılım tanımları:**
- **Protokol katılımı:** t anında düğüm TSCH'ye senkron VE RPL tercihli ebeveyni null değil. Olay kaynakları:
  - 6TiSCH: `tsch.synced/desynced`, `rpl.churn`
  - TSCH-Sim: `joined/associated`, `leaving network`, `parent switch`
  - Cooja: `association done`, `leaving the network`, `parent switch`, `found parent`, `no parent`
- **Uçtan uca:** Kök, düğümden en az 1 uygulama paketi almış.

### 2.1 Deneme r1 (T = 12 / 6 / 4 s) — BAŞARISIZ, rejimler revize edildi

| Simülatör | Rejim (T) | Protokol katılımı @600 s | Uçtan uca (≥1 paket kökte) @600 s | Ort. ilk ebeveyn [s] | PDR 10–15 dk |
|---|---|---|---|---|---|
| 6TiSCH | low_load | 11/11 (100%) | 11/11 (100%) | 349.5 | 100.00% |
| 6TiSCH | med_load | 11/11 (100%) | 11/11 (100%) | 347.5 | 98.58% |
| 6TiSCH | high_load | 11/11 (100%) | 11/11 (100%) | 348.1 | 88.77% |
| TSCH-Sim | low_load | 11/11 (100%) | 11/11 (100%) | 68.9 | 100.00% |
| TSCH-Sim | med_load | 9/11 (82%) | 9/11 (82%) | 204.9 | 100.00% |
| TSCH-Sim | high_load | 11/11 (100%) | 11/11 (100%) | 150.5 | 99.76% |
| Cooja (reference) | low_load | 11/11 (100%) | 11/11 (100%) | 131.4 | 100.00% |
| Cooja (reference) | med_load | 11/11 (100%) | 11/11 (100%) | 169.5 | 99.38% |
| Cooja (reference) | high_load | 4/11 (36%) | 10/11 (91%) | 177.6 | 99.63% |

`[VERIFIED]` Cooja `high_load` (T=4 s, ρ=0.58) koşusunda 400–600 s arasında düğümlerin çoğu ebeveynini kaybetti (`parent switch … -> (NULL IP addr)`, `no parent`). Ardından 530–600 s'de TSCH desync (`leaving the network`) ve 600–830 s'de yeniden katılım geldi. Bu bir tıkanma kaynaklı ağ çöküşüdür; kararlı durum yoktur. Ham çıktılar: `experiments/pilot_v2_3sim/smoke_test_r1_T12-6-4/`. Yük rejimleri bu nedenle aşağı çekildi.

### 2.2 Deneme r2 (T = 20 / 10 / 6 s) — kullanılan tasarım

| Simülatör | Rejim (T) | Protokol katılımı @600 s | Uçtan uca (≥1 paket kökte) @600 s | Ort. ilk ebeveyn [s] | PDR 10–15 dk |
|---|---|---|---|---|---|
| 6TiSCH | low_load | 11/11 (100%) | 11/11 (100%) | 348.2 | 100.00% |
| 6TiSCH | med_load | 11/11 (100%) | 11/11 (100%) | 349.0 | 100.00% |
| 6TiSCH | high_load | 11/11 (100%) | 11/11 (100%) | 347.5 | 98.58% |
| TSCH-Sim | low_load | 11/11 (100%) | 11/11 (100%) | 52.9 | 100.00% |
| TSCH-Sim | med_load | 11/11 (100%) | 11/11 (100%) | 79.5 | 100.00% |
| TSCH-Sim | high_load | 9/11 (82%) | 9/11 (82%) | 204.9 | 100.00% |
| Cooja (reference) | low_load | 11/11 (100%) | 11/11 (100%) | 90.8 | 100.00% |
| Cooja (reference) | med_load | 11/11 (100%) | 11/11 (100%) | 109.4 | 100.00% |
| Cooja (reference) | high_load | 11/11 (100%) | 11/11 (100%) | 169.5 | 99.38% |

`[VERIFIED]` 9 hücrenin 8'i %100 katılımla geçti. Geçemeyen tek hücre TSCH-Sim `high_load` (seed 2001, %82; r1 `med_load` ile aynı T=6 s ve aynı seed, deterministik olarak tekrarlandı):
- 1-hop düğüm 2 ancak 373 s'de EB yakaladı.
- Kök bu sürede 25 EB gönderdi. Bunların yalnızca 2'si düğüm 2'nin o anki rastgele tarama kanalına denk geldi (beklenen 6,25; binom P(≤2) ≈ 0,1) ve biri alınamadı.
- Düğüm 2'nin alt ağacındaki 3 ve 4 numaralı düğümler 681 ve 696 s'de katıldı. Bu bir yük etkisi değil, stokastik bir tarama gecikmesi: PDR %100 ve 731 s'de bütün düğümler katılmış durumda.

Seed değiştirerek kontrolü geçirmek sonuç seçmek anlamına geleceği için matris bu tasarımla çalıştırıldı. 10. dakika katılımı her koşu için ayrıca ölçüldü (§3, Tablo A):

| Simülatör | Kontrolü (≥%90) geçemeyen koşu |
|---|---|
| TSCH-Sim | 1/30 (seed 2001 high_load, %82) |
| Cooja | 1/30 (seed 2003 high_load, %64) |
| 6TiSCH | 0/30 |

## 3. Tam matris: 3 simülatör × 3 rejim × 10 seed = 90 koşu

- Bütün koşular rc=0 ile bitti ve hepsi ayrıştırıldı (`runs/manifest.tsv`) `[VERIFIED]`.
- Görev döngüsü eşlemesindeki veri çerçevesi uzunluğu = Cooja veri düzlemi MAC uzunluklarının ortalaması = 55.7 B.

### Tablo A — 10-seed dağılımları (ortalama ± sd) ve Cooja'ya göre fark (Welch %95 GA)

| Metrik | Rejim | 6TiSCH | TSCH-Sim | Cooja (reference) | Δ 6TiSCH−Cooja [%95 GA] | Δ TSCH-Sim−Cooja [%95 GA] |
|---|---|---|---|---|---|---|
| PDR | low_load | 99.89% ± 0.10% | 100.00% ± 0.00% | 100.00% ± 0.00% | -0.11% [-0.18%, -0.03%] | — |
| PDR | med_load | 99.77% ± 0.09% | 100.00% ± 0.00% | 99.98% ± 0.04% | -0.20% [-0.27%, -0.14%] | 0.02% [-0.00%, 0.05%] |
| PDR | high_load | 98.74% ± 0.58% | 99.99% ± 0.03% | 99.09% ± 0.71% | -0.34% [-0.95%, 0.26%] | 0.90% [0.40%, 1.41%] |
| Gecikme [s] | low_load | 0.512 ± 0.074 | 0.348 ± 0.020 | 0.327 ± 0.049 | 0.186 [0.126, 0.246] | 0.022 [-0.015, 0.058] |
| Gecikme [s] | med_load | 0.791 ± 0.102 | 0.398 ± 0.028 | 0.498 ± 0.045 | 0.294 [0.217, 0.370] | -0.100 [-0.136, -0.064] |
| Gecikme [s] | high_load | 1.675 ± 0.295 | 0.564 ± 0.064 | 1.652 ± 0.565 | 0.023 [-0.411, 0.456] | -1.089 [-1.494, -0.683] |
| Gecikme [slotframe] | low_load | 4.658 ± 0.677 | 3.167 ± 0.186 | 2.970 ± 0.447 | 1.688 [1.143, 2.233] | 0.197 [-0.136, 0.530] |
| Gecikme [slotframe] | med_load | 7.192 ± 0.929 | 3.614 ± 0.253 | 4.524 ± 0.409 | 2.668 [1.972, 3.365] | -0.910 [-1.234, -0.586] |
| Gecikme [slotframe] | high_load | 15.226 ± 2.683 | 5.124 ± 0.579 | 15.022 ± 5.136 | 0.205 [-3.737, 4.147] | -9.897 [-13.581, -6.214] |
| Gecikme p95 [s] | low_load | 1.633 ± 0.383 | 1.233 ± 0.116 | 1.079 ± 0.262 | 0.553 [0.242, 0.865] | 0.154 [-0.043, 0.350] |
| Gecikme p95 [s] | med_load | 3.182 ± 0.767 | 1.487 ± 0.178 | 1.914 ± 0.318 | 1.268 [0.696, 1.840] | -0.428 [-0.675, -0.181] |
| Gecikme p95 [s] | high_load | 8.651 ± 1.863 | 2.281 ± 0.299 | 7.468 ± 2.485 | 1.183 [-0.893, 3.258] | -5.187 [-6.970, -3.404] |
| Ort. hop (alınan) | low_load | 1.910 ± 0.003 | — ± — | 1.908 ± 0.002 | 0.001 [-0.001, 0.004] | — |
| Ort. hop (alınan) | med_load | 1.910 ± 0.002 | — ± — | 1.910 ± 0.002 | -0.000 [-0.002, 0.001] | — |
| Ort. hop (alınan) | high_load | 1.909 ± 0.004 | — ± — | 1.841 ± 0.041 | 0.068 [0.039, 0.097] | — |
| 10. dk katılım oranı | low_load | 100.00% ± 0.00% | 100.00% ± 0.00% | 100.00% ± 0.00% | — | — |
| 10. dk katılım oranı | med_load | 100.00% ± 0.00% | 100.00% ± 0.00% | 100.00% ± 0.00% | — | — |
| 10. dk katılım oranı | high_load | 100.00% ± 0.00% | 98.18% ± 5.75% | 95.45% ± 11.54% | 4.55% [-3.71%, 12.80%] | 2.73% [-6.07%, 11.52%] |
| Görev döngüsü — ham | low_load | 9.09% ± 0.00% | 9.09% ± 0.00% | 2.67% ± 0.00% | 6.42% [6.42%, 6.42%] | 6.42% [6.42%, 6.42%] |
| Görev döngüsü — ham | med_load | 9.09% ± 0.00% | 9.09% ± 0.00% | 2.65% ± 0.00% | 6.44% [6.44%, 6.44%] | 6.44% [6.44%, 6.44%] |
| Görev döngüsü — ham | high_load | 9.09% ± 0.00% | 9.09% ± 0.00% | 7.50% ± 5.06% | 1.59% [-2.03%, 5.21%] | 1.59% [-2.02%, 5.21%] |
| Görev döngüsü — normalize | low_load | 2.14% ± 0.00% | 2.02% ± 0.00% | 2.67% ± 0.00% | -0.53% [-0.53%, -0.53%] | -0.65% [-0.65%, -0.65%] |
| Görev döngüsü — normalize | med_load | 2.16% ± 0.00% | 2.03% ± 0.00% | 2.65% ± 0.00% | -0.49% [-0.49%, -0.49%] | -0.62% [-0.62%, -0.62%] |
| Görev döngüsü — normalize | high_load | 2.19% ± 0.00% | 2.05% ± 0.00% | 7.50% ± 5.06% | -5.30% [-8.92%, -1.69%] | -5.45% [-9.07%, -1.84%] |
| EB [/düğüm/dk] | low_load | 65.715 ± 0.424 | 3.603 ± 0.072 | 4.291 ± 0.008 | 61.424 [61.120, 61.727] | -0.689 [-0.740, -0.637] |
| EB [/düğüm/dk] | med_load | 63.435 ± 0.590 | 2.843 ± 0.084 | 4.298 ± 0.017 | 59.137 [58.715, 59.559] | -1.455 [-1.516, -1.394] |
| EB [/düğüm/dk] | high_load | 59.086 ± 0.622 | 2.424 ± 0.140 | 4.410 ± 0.787 | 54.676 [54.007, 55.345] | -1.986 [-2.553, -1.419] |
| DIO [/düğüm/dk] | low_load | 2.038 ± 0.030 | 0.193 ± 0.013 | 0.178 ± 0.010 | 1.860 [1.839, 1.882] | 0.015 [0.005, 0.026] |
| DIO [/düğüm/dk] | med_load | 2.026 ± 0.025 | 0.190 ± 0.011 | 0.224 ± 0.049 | 1.802 [1.764, 1.840] | -0.034 [-0.069, 0.002] |
| DIO [/düğüm/dk] | high_load | 1.978 ± 0.031 | 0.211 ± 0.041 | 1.352 ± 1.179 | 0.626 [-0.218, 1.470] | -1.140 [-1.984, -0.296] |
| DAO [/düğüm/dk] | low_load | 0.917 ± 0.008 | 0.017 ± 0.009 | 0.021 ± 0.007 | 0.896 [0.889, 0.903] | -0.004 [-0.012, 0.003] |
| DAO [/düğüm/dk] | med_load | 0.921 ± 0.010 | 0.013 ± 0.010 | 0.027 ± 0.022 | 0.895 [0.878, 0.911] | -0.014 [-0.031, 0.002] |
| DAO [/düğüm/dk] | high_load | 0.920 ± 0.009 | 0.015 ± 0.009 | 0.338 ± 0.364 | 0.582 [0.322, 0.843] | -0.322 [-0.583, -0.062] |
| DIS [/düğüm/dk] | low_load | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | — | — |
| DIS [/düğüm/dk] | med_load | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.001 | -0.000 [-0.001, 0.001] | -0.000 [-0.001, 0.001] |
| DIS [/düğüm/dk] | high_load | 0.000 ± 0.000 | 0.003 ± 0.011 | 0.236 ± 0.216 | -0.236 [-0.390, -0.082] | -0.232 [-0.387, -0.078] |
| Kontrol toplam [/düğüm/dk] | low_load | 68.670 ± 0.444 | 3.812 ± 0.078 | 4.490 ± 0.011 | 64.180 [63.862, 64.498] | -0.677 [-0.734, -0.621] |
| Kontrol toplam [/düğüm/dk] | med_load | 66.382 ± 0.584 | 3.045 ± 0.077 | 4.548 ± 0.061 | 61.833 [61.415, 62.252] | -1.503 [-1.569, -1.438] |
| Kontrol toplam [/düğüm/dk] | high_load | 61.983 ± 0.630 | 2.654 ± 0.163 | 6.335 ± 1.382 | 55.648 [54.607, 56.689] | -3.681 [-4.672, -2.690] |
| Kontrol oranı O | low_load | 96.24% ± 0.03% | 65.23% ± 0.89% | 62.56% ± 0.04% | 33.68% [33.64%, 33.71%] | 2.67% [2.03%, 3.31%] |
| Kontrol oranı O | med_load | 92.52% ± 0.07% | 48.36% ± 0.84% | 45.89% ± 0.35% | 46.64% [46.39%, 46.89%] | 2.47% [1.84%, 3.09%] |
| Kontrol oranı O | high_load | 87.39% ± 0.12% | 35.46% ± 1.56% | 45.72% ± 9.28% | 41.67% [35.03%, 48.30%] | -10.26% [-16.93%, -3.58%] |
| Desync [/düğüm/saat] | low_load | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | — | — |
| Desync [/düğüm/saat] | med_load | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | — | — |
| Desync [/düğüm/saat] | high_load | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.200 ± 1.356 | -1.200 [-2.170, -0.230] | -1.200 [-2.170, -0.230] |

### Tablo B — Ana dönüşüm tablosu: ham vs kalibre hata, %95 PI genişliği ve kapsaması (hedef: 30 Cooja koşusu)

| Metrik | Kaynak → Cooja | Ham MAE / RMSE | LOSO MAE / RMSE | LOSO PI genişliği · kapsama | LORO MAE / RMSE | LORO PI genişliği · kapsama |
|---|---|---|---|---|---|---|
| PDR | 6TiSCH | 0.30% / 0.42% | 0.18% / 0.46% | 0.97% · 97% | 0.33% / 0.63% | 0.20% · 10% |
| PDR | TSCH-Sim | 0.32% / 0.65% | 0.19% / 0.47% | 1.11% · 97% | 0.36% / 0.65% | 0.19% · 10% |
| PDR | Simülatörsüz taban (yalnız ρ) | — / — | 0.20% / 0.48% | 1.23% · 97% | 0.37% / 0.66% | 0.19% · 10% |
| Gecikme [s] | 6TiSCH | 0.296 / 0.368 | 0.188 / 0.352 | 0.803 · 90% | 0.277 / 0.481 | 0.580 · 83% |
| Gecikme [s] | TSCH-Sim | 0.412 / 0.706 | 0.187 / 0.352 | 0.788 · 90% | 0.274 / 0.478 | 0.570 · 83% |
| Gecikme [s] | Simülatörsüz taban (yalnız ρ) | — / — | 0.198 / 0.360 | 0.836 · 90% | 0.345 / 0.556 | 0.531 · 70% |
| Görev döngüsü — normalize | 6TiSCH | 2.11% / 4.15% | 1.81% / 3.21% | 7.73% · 93% | 2.45% / 4.08% | 4.65% · 67% |
| Görev döngüsü — normalize | TSCH-Sim | 2.24% / 4.22% | 1.81% / 3.21% | 7.73% · 93% | 2.45% / 4.08% | 4.65% · 67% |
| Görev döngüsü — normalize | Simülatörsüz taban (yalnız ρ) | — / — | 1.81% / 3.21% | 7.74% · 93% | 2.46% / 4.08% | 4.65% · 67% |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | 60.552 / 60.663 | 0.601 / 0.901 | 2.973 · 93% | 1.144 / 1.456 | 2.098 · 70% |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | 1.956 / 2.451 | 0.467 / 0.844 | 2.680 · 93% | 0.625 / 0.963 | 2.240 · 70% |
| Kontrol toplam [/düğüm/dk] | Simülatörsüz taban (yalnız ρ) | — / — | 0.584 / 0.892 | 2.921 · 93% | 1.077 / 1.391 | 2.102 · 70% |

### Tablo C — Rejimler arası transfer (LORO) MAE, rejime göre (orta = interpolasyon, uçlar = ekstrapolasyon)

| Metrik | Kaynak | LORO MAE low_load | LORO MAE med_load | LORO MAE high_load | Ham MAE low_load | Ham MAE med_load | Ham MAE high_load |
|---|---|---|---|---|---|---|---|
| PDR | 6TiSCH | 0.06% | 0.08% | 0.86% | 0.08% | 0.19% | 0.63% |
| PDR | TSCH-Sim | 0.07% | 0.12% | 0.89% | 0.02% | 0.03% | 0.89% |
| PDR | Simülatörsüz taban (yalnız ρ) | 0.07% | 0.15% | 0.91% | — | — | — |
| Gecikme [s] | 6TiSCH | 0.091 | 0.097 | 0.643 | 0.181 | 0.287 | 0.420 |
| Gecikme [s] | TSCH-Sim | 0.090 | 0.095 | 0.637 | 0.044 | 0.101 | 1.092 |
| Gecikme [s] | Simülatörsüz taban (yalnız ρ) | 0.118 | 0.139 | 0.776 | — | — | — |
| Görev döngüsü — normalize | 6TiSCH | 1.29% | 1.19% | 4.88% | 0.53% | 0.49% | 5.30% |
| Görev döngüsü — normalize | TSCH-Sim | 1.29% | 1.19% | 4.88% | 0.65% | 0.62% | 5.45% |
| Görev döngüsü — normalize | Simülatörsüz taban (yalnız ρ) | 1.29% | 1.20% | 4.88% | — | — | — |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | 0.951 | 0.662 | 1.818 | 64.179 | 61.831 | 55.645 |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | 0.426 | 0.266 | 1.182 | 0.678 | 1.504 | 3.685 |
| Kontrol toplam [/düğüm/dk] | Simülatörsüz taban (yalnız ρ) | 0.888 | 0.610 | 1.732 | — | — | — |

### Tablo D — Kalibrasyon modeli (tüm veri, dönüştürülmüş uzay): β₀, β₁ [%95 GA] ve uyum eksikliği testi

| Metrik | Kaynak | β₀ [%95 GA] | β₁ [%95 GA] | s_resid | Lack-of-fit F (p) |
|---|---|---|---|---|---|
| PDR | 6TiSCH | 1.249 [0.646, 1.851] | -1.478 [-3.730, 0.773] | 0.665 | 26.71 (1.9e-05) |
| PDR | TSCH-Sim | 2.094 [1.414, 2.775] | -11.774 [-14.318, -9.231] | 0.751 | 41.57 (6.6e-07) |
| Gecikme [s] | 6TiSCH | -0.699 [-0.905, -0.492] | 1.554 [0.782, 2.326] | 0.228 | 4.73 (0.038) |
| Gecikme [s] | TSCH-Sim | -0.620 [-0.826, -0.414] | 4.158 [3.388, 4.928] | 0.227 | 4.57 (0.042) |
| Görev döngüsü — normalize | 6TiSCH | -0.299 [-0.713, 0.114] | 3.299 [1.754, 4.844] | 0.456 | 5.46 (0.027) |
| Görev döngüsü — normalize | TSCH-Sim | -0.246 [-0.660, 0.167] | 3.348 [1.803, 4.893] | 0.456 | 5.46 (0.027) |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | -2.967 [-3.091, -2.843] | 1.630 [1.167, 2.093] | 0.137 | 8.25 (0.0078) |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | -0.155 [-0.266, -0.043] | 2.571 [2.155, 2.987] | 0.123 | 1.45 (0.24) |

### Tablo E — Kalibre tahmin (LOSO ort.) ve %95 PI, rejim başına

| Metrik | Rejim | Ham 6TiSCH | Kalibre 6TiSCH [PI] | Ham TSCH-Sim | Kalibre TSCH-Sim [PI] | Cooja ort. |
|---|---|---|---|---|---|---|
| PDR | low_load | 99.81% | 99.95% [99.77%, 99.99%] | 99.90% | 99.95% [99.76%, 99.99%] | 100.00% |
| PDR | med_load | 99.74% | 99.90% [99.58%, 99.97%] | 99.94% | 99.88% [99.42%, 99.97%] | 99.98% |
| PDR | high_load | 98.72% | 99.43% [97.56%, 99.87%] | 99.95% | 99.47% [97.33%, 99.90%] | 99.09% |
| Gecikme [s] | low_load | 0.512 | 0.300 [0.182, 0.495] | 0.348 | 0.301 [0.184, 0.492] | 0.327 |
| Gecikme [s] | med_load | 0.791 | 0.561 [0.344, 0.915] | 0.398 | 0.560 [0.346, 0.907] | 0.498 |
| Gecikme [s] | high_load | 1.675 | 1.487 [0.909, 2.435] | 0.564 | 1.489 [0.919, 2.414] | 1.652 |
| Görev döngüsü — normalize | low_load | 2.14% | 2.29% [0.86%, 5.93%] | 2.02% | 2.29% [0.86%, 5.93%] | 2.67% |
| Görev döngüsü — normalize | med_load | 2.16% | 3.42% [1.33%, 8.49%] | 2.03% | 3.42% [1.33%, 8.49%] | 2.65% |
| Görev döngüsü — normalize | high_load | 2.19% | 5.55% [2.22%, 13.19%] | 2.05% | 5.55% [2.22%, 13.19%] | 7.50% |
| Kontrol toplam [/düğüm/dk] | low_load | 68.670 | 4.246 [3.156, 5.713] | 3.812 | 4.386 [3.357, 5.731] | 4.490 |
| Kontrol toplam [/düğüm/dk] | med_load | 66.382 | 4.992 [3.742, 6.660] | 3.045 | 4.729 [3.643, 6.139] | 4.548 |
| Kontrol toplam [/düğüm/dk] | high_load | 61.983 | 5.951 [4.475, 7.919] | 2.654 | 6.099 [4.719, 7.887] | 6.335 |

## 4. Ana dönüşüm tablosu (6TiSCH → Cooja ve TSCH-Sim → Cooja)

**Model** (`docs/mathematical_models.md` §5.4): $z_c = \bar z_{src}(\rho) + \beta_0 + \beta_1\rho + \varepsilon$.
- Dönüştürülmüş uzayda OLS, 30 Cooja koşusu.
- LOSO: bir Cooja koşusu dışarıda.
- LORO: bir rejimin 10 koşusu dışarıda.

**Simülatörsüz taban:** Aynı model, ama $\bar z_{src} \equiv 0$ (yani Cooja yalnızca ρ ile tahmin ediliyor). Bu, kaynak simülatörün kalibrasyona gerçekten bilgi katıp katmadığını ölçmek için eklendi `[PROPOSED]`.

### Tablo B — Ana dönüşüm tablosu: ham vs kalibre hata, %95 PI genişliği ve kapsaması (hedef: 30 Cooja koşusu)

| Metrik | Kaynak → Cooja | Ham MAE / RMSE | LOSO MAE / RMSE | LOSO PI genişliği · kapsama | LORO MAE / RMSE | LORO PI genişliği · kapsama |
|---|---|---|---|---|---|---|
| PDR | 6TiSCH | 0.30% / 0.42% | 0.18% / 0.46% | 0.97% · 97% | 0.33% / 0.63% | 0.20% · 10% |
| PDR | TSCH-Sim | 0.32% / 0.65% | 0.19% / 0.47% | 1.11% · 97% | 0.36% / 0.65% | 0.19% · 10% |
| PDR | Simülatörsüz taban (yalnız ρ) | — / — | 0.20% / 0.48% | 1.23% · 97% | 0.37% / 0.66% | 0.19% · 10% |
| Gecikme [s] | 6TiSCH | 0.296 / 0.368 | 0.188 / 0.352 | 0.803 · 90% | 0.277 / 0.481 | 0.580 · 83% |
| Gecikme [s] | TSCH-Sim | 0.412 / 0.706 | 0.187 / 0.352 | 0.788 · 90% | 0.274 / 0.478 | 0.570 · 83% |
| Gecikme [s] | Simülatörsüz taban (yalnız ρ) | — / — | 0.198 / 0.360 | 0.836 · 90% | 0.345 / 0.556 | 0.531 · 70% |
| Görev döngüsü — normalize | 6TiSCH | 2.11% / 4.15% | 1.81% / 3.21% | 7.73% · 93% | 2.45% / 4.08% | 4.65% · 67% |
| Görev döngüsü — normalize | TSCH-Sim | 2.24% / 4.22% | 1.81% / 3.21% | 7.73% · 93% | 2.45% / 4.08% | 4.65% · 67% |
| Görev döngüsü — normalize | Simülatörsüz taban (yalnız ρ) | — / — | 1.81% / 3.21% | 7.74% · 93% | 2.46% / 4.08% | 4.65% · 67% |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | 60.552 / 60.663 | 0.601 / 0.901 | 2.973 · 93% | 1.144 / 1.456 | 2.098 · 70% |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | 1.956 / 2.451 | 0.467 / 0.844 | 2.680 · 93% | 0.625 / 0.963 | 2.240 · 70% |
| Kontrol toplam [/düğüm/dk] | Simülatörsüz taban (yalnız ρ) | — / — | 0.584 / 0.892 | 2.921 · 93% | 1.077 / 1.391 | 2.102 · 70% |

### Beceri (kaynak simülatörün simülatörsüz tabana göre katkısı)

| Metrik | Kaynak | Beceri LOSO = 1 − MAE/MAE_taban | Beceri LORO |
|---|---|---|---|
| PDR | 6TiSCH | +7.8% | +10.8% |
| PDR | TSCH-Sim | +4.1% | +3.9% |
| Gecikme | 6TiSCH | +5.1% | +19.6% |
| Gecikme | TSCH-Sim | +5.3% | +20.6% |
| Görev döngüsü (normalize) | 6TiSCH | +0.0% | +0.0% |
| Görev döngüsü (normalize) | TSCH-Sim | +0.0% | +0.0% |
| Kontrol yükü | 6TiSCH | -2.9% | -6.2% |
| Kontrol yükü | TSCH-Sim | +20.0% | +42.0% |

### Tablo C — Rejimler arası transfer (LORO) MAE, rejime göre (orta = interpolasyon, uçlar = ekstrapolasyon)

| Metrik | Kaynak | LORO MAE low_load | LORO MAE med_load | LORO MAE high_load | Ham MAE low_load | Ham MAE med_load | Ham MAE high_load |
|---|---|---|---|---|---|---|---|
| PDR | 6TiSCH | 0.06% | 0.08% | 0.86% | 0.08% | 0.19% | 0.63% |
| PDR | TSCH-Sim | 0.07% | 0.12% | 0.89% | 0.02% | 0.03% | 0.89% |
| PDR | Simülatörsüz taban (yalnız ρ) | 0.07% | 0.15% | 0.91% | — | — | — |
| Gecikme [s] | 6TiSCH | 0.091 | 0.097 | 0.643 | 0.181 | 0.287 | 0.420 |
| Gecikme [s] | TSCH-Sim | 0.090 | 0.095 | 0.637 | 0.044 | 0.101 | 1.092 |
| Gecikme [s] | Simülatörsüz taban (yalnız ρ) | 0.118 | 0.139 | 0.776 | — | — | — |
| Görev döngüsü — normalize | 6TiSCH | 1.29% | 1.19% | 4.88% | 0.53% | 0.49% | 5.30% |
| Görev döngüsü — normalize | TSCH-Sim | 1.29% | 1.19% | 4.88% | 0.65% | 0.62% | 5.45% |
| Görev döngüsü — normalize | Simülatörsüz taban (yalnız ρ) | 1.29% | 1.20% | 4.88% | — | — | — |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | 0.951 | 0.662 | 1.818 | 64.179 | 61.831 | 55.645 |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | 0.426 | 0.266 | 1.182 | 0.678 | 1.504 | 3.685 |
| Kontrol toplam [/düğüm/dk] | Simülatörsüz taban (yalnız ρ) | 0.888 | 0.610 | 1.732 | — | — | — |

### Tablo D — Kalibrasyon modeli (tüm veri, dönüştürülmüş uzay): β₀, β₁ [%95 GA] ve uyum eksikliği testi

| Metrik | Kaynak | β₀ [%95 GA] | β₁ [%95 GA] | s_resid | Lack-of-fit F (p) |
|---|---|---|---|---|---|
| PDR | 6TiSCH | 1.249 [0.646, 1.851] | -1.478 [-3.730, 0.773] | 0.665 | 26.71 (1.9e-05) |
| PDR | TSCH-Sim | 2.094 [1.414, 2.775] | -11.774 [-14.318, -9.231] | 0.751 | 41.57 (6.6e-07) |
| Gecikme [s] | 6TiSCH | -0.699 [-0.905, -0.492] | 1.554 [0.782, 2.326] | 0.228 | 4.73 (0.038) |
| Gecikme [s] | TSCH-Sim | -0.620 [-0.826, -0.414] | 4.158 [3.388, 4.928] | 0.227 | 4.57 (0.042) |
| Görev döngüsü — normalize | 6TiSCH | -0.299 [-0.713, 0.114] | 3.299 [1.754, 4.844] | 0.456 | 5.46 (0.027) |
| Görev döngüsü — normalize | TSCH-Sim | -0.246 [-0.660, 0.167] | 3.348 [1.803, 4.893] | 0.456 | 5.46 (0.027) |
| Kontrol toplam [/düğüm/dk] | 6TiSCH | -2.967 [-3.091, -2.843] | 1.630 [1.167, 2.093] | 0.137 | 8.25 (0.0078) |
| Kontrol toplam [/düğüm/dk] | TSCH-Sim | -0.155 [-0.266, -0.043] | 2.571 [2.155, 2.987] | 0.123 | 1.45 (0.24) |

### Tablo E — Kalibre tahmin (LOSO ort.) ve %95 PI, rejim başına

| Metrik | Rejim | Ham 6TiSCH | Kalibre 6TiSCH [PI] | Ham TSCH-Sim | Kalibre TSCH-Sim [PI] | Cooja ort. |
|---|---|---|---|---|---|---|
| PDR | low_load | 99.81% | 99.95% [99.77%, 99.99%] | 99.90% | 99.95% [99.76%, 99.99%] | 100.00% |
| PDR | med_load | 99.74% | 99.90% [99.58%, 99.97%] | 99.94% | 99.88% [99.42%, 99.97%] | 99.98% |
| PDR | high_load | 98.72% | 99.43% [97.56%, 99.87%] | 99.95% | 99.47% [97.33%, 99.90%] | 99.09% |
| Gecikme [s] | low_load | 0.512 | 0.300 [0.182, 0.495] | 0.348 | 0.301 [0.184, 0.492] | 0.327 |
| Gecikme [s] | med_load | 0.791 | 0.561 [0.344, 0.915] | 0.398 | 0.560 [0.346, 0.907] | 0.498 |
| Gecikme [s] | high_load | 1.675 | 1.487 [0.909, 2.435] | 0.564 | 1.489 [0.919, 2.414] | 1.652 |
| Görev döngüsü — normalize | low_load | 2.14% | 2.29% [0.86%, 5.93%] | 2.02% | 2.29% [0.86%, 5.93%] | 2.67% |
| Görev döngüsü — normalize | med_load | 2.16% | 3.42% [1.33%, 8.49%] | 2.03% | 3.42% [1.33%, 8.49%] | 2.65% |
| Görev döngüsü — normalize | high_load | 2.19% | 5.55% [2.22%, 13.19%] | 2.05% | 5.55% [2.22%, 13.19%] | 7.50% |
| Kontrol toplam [/düğüm/dk] | low_load | 68.670 | 4.246 [3.156, 5.713] | 3.812 | 4.386 [3.357, 5.731] | 4.490 |
| Kontrol toplam [/düğüm/dk] | med_load | 66.382 | 4.992 [3.742, 6.660] | 3.045 | 4.729 [3.643, 6.139] | 4.548 |
| Kontrol toplam [/düğüm/dk] | high_load | 61.983 | 5.951 [4.475, 7.919] | 2.654 | 6.099 [4.719, 7.887] | 6.335 |

Grafikler (300 DPI):
- `docs/figures/fig3_3sim_raw_vs_calibrated.png`: 3 rejimde ham 6TiSCH, ham TSCH-Sim, kalibre tahminler (%95 PI bandıyla) ve Cooja referansı.
- `docs/figures/fig4_error_reduction_3sim.png`: Ham, LOSO ve LORO MAE değerleri; %95 PI genişliği ve kapsaması; simülatörsüz taban.

## 5. Bulgular

1. `[VERIFIED]` **Yapısal uyum ham sapmayı azaltıyor; en büyük etki kontrol yükünde.**
   - TSCH-Sim'in MAC/RPL varsayılanları (EB 16 s periyodik, DIS 30 s, Trickle 2^12/8/0) Contiki-NG ile aynı. Ham kontrol yükü MAE'si 6TiSCH'te 60.6, TSCH-Sim'de 1.96 çerçeve/düğüm/dk.
   - 6TiSCH'in olasılıksal EB politikası 11 slotluk slotframe'de düğüm başına dakikada yaklaşık 60 EB üretiyor. Cooja'da bu sayı yaklaşık 4,3.
   - Ham gecikme low ve med rejimlerde TSCH-Sim'de Cooja'ya çok daha yakın. MAE: 6TiSCH 0,18 / 0,29 s, TSCH-Sim 0,04 / 0,10 s.
2. `[VERIFIED]` **Cooja `high_load`'da seed'e bağlı kısmi kararsızlık gösteriyor; iki kaynak simülatör bunu yeniden üretmiyor.**
   - Bazı Cooja seed'lerinde DIS, desync ve DC yükseliyor (DC 2,6–17 %; desync 0–3,8 /düğüm/saat). TSCH-Sim ve 6TiSCH'te high_load'da desync 0 ve DC yaklaşık %2.
   - Bu yüzden high_load'daki hata hem ham hem kalibre değerlendirmede baskın. Uyum-eksikliği testi PDR, gecikme, DC ve 6TiSCH kontrol yükünde anlamlı (p < 0,05; Tablo D): Cooja'nın yük yanıtı ρ'da doğrusal değil.
3. `[VERIFIED]` **Kalibrasyondan sonra kaynaklar arasındaki fark büyük ölçüde kapanıyor, ama simülatörsüz tabana göre kazanç sınırlı.**
   - LOSO MAE iki kaynakta neredeyse aynı (gecikme 0,188 ve 0,187 s; DC her ikisinde 1,81 pp).
   - Kaynağın kendi eğrisi ρ'ya yaklaşık doğrusal ya da sabit olduğunda, 2 parametreli düzeltme Cooja'nın ρ eğrisini yeniden öğreniyor.
   - Kaynak simülatörün bilgi katkısı (beceri tablosu) LORO'da en belirgin: kontrol yükünde TSCH-Sim %42, gecikmede yaklaşık %21. DC'de katkı yaklaşık sıfır: iki kaynağın normalize DC'si rejimden bağımsız olarak yaklaşık %2.
4. `[VERIFIED]` **UQ kalitesi:**
   - LOSO %95 PI kapsaması %90–97 arasında, yani nominale yakın.
   - LORO (transfer) kapsaması gecikmede %83, DC'de %67, kontrol yükünde %70, PDR'de %10.
   - PDR'deki %10'un nedeni: logit uzayında PDR ≈ 1 ve neredeyse sıfır varyanslı rejimler (TSCH-Sim ve Cooja'da low_load %100 ± 0) ekstrapolasyon PI'ını aşırı daraltıyor.
5. `[HYPOTHESIS]` Normalize DC'de kalan tabandaki fark (low_load'da 6TiSCH %2,14 / TSCH-Sim %2,02, Cooja %2,67) $\tau_c$ eşlemesinin (RxWait 2200 µs) Contiki'nin bekleme ve koruma süresini tam yakalamamasından kaynaklanıyor olabilir. Tek koşuluk bir Energest/slot-log karşılaştırmasıyla doğrulanmalı.

## 6. Sınırlamalar ve önerilen sonraki adımlar `[PROPOSED]`

- **Doğrusal olmayan yanıt:** Yük ekseninde doğrusal $\beta_1\rho$ yetersiz (uyum eksikliği anlamlı). Seçenekler:
  - (a) Rejim sayısını 5'e çıkarmak ve $\rho^2$ ya da logistic bir yük terimi eklemek,
  - (b) Cooja'nın kararsızlık bölgesini (ρ ≳ 0,35) ayrı bir rejim sınıfı olarak modellemek.
- **Taban karşılaştırması:** Kalibrasyonun değeri simülatörsüz tabana göre raporlanmalı. Yalnızca "ham → kalibre" hata düşüşünü raporlamak katkıyı abartır.
- **Kalan yapısal farklar** (§5.2):
  - TSCH-Sim: storing MOP, uniform uygulama jitter'i
  - 6TiSCH: BE 1..7, desync 17,5 s, EB politikası

  Bunlar kodla eşitlenmiş "ablation" koşularıyla tek tek ölçülmeli.
- **TSCH-Sim çıktıları:** Katılım/tarama varyansı yüksek; ısınma 10 dk sınırında. TSCH-Sim hop sayısını loglamıyor; bu yüzden "Ort. hop" sütunu boş.
- **Senaryo kapsamı:** Tek topoloji (12 düğüm). Ek topolojiler olmadan kalibrasyonun topolojiye genellenebilirliği test edilmedi.
