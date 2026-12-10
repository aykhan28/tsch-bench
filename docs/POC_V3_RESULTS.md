# PoC v3 Sonuçları — Stresli 16 Düğüm, Düğüm Düzeyi Çok Değişkenli Grey-Box, Heteroskedastik UQ

Tarih: 2026-12-09. Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak kullanılır.

Bu belgedeki bütün sayılar ham koşu çıktılarından `scripts/analyze_poc_v3.py` ile üretildi:
- Ana matris: `experiments/pilot_v3_3sim/runs/` (120 koşu).
- Taramalar: `experiments/pilot_v3_probe/`.
- Ara dosyalar: `experiments/pilot_v3_3sim/analysis/{per_run.csv, per_node.csv, summary.json, tables.md}`.

Tasarım, matris sonuçlarından önce `docs/mathematical_models.md` §6'ya yazıldı. Sonradan yapılan değişiklikler §6'da ayrıca işaretlendi.

## Özet

| Hedef | Sonuç |
|---|---|
| PDR'ı %99'dan %75–85'e yayan 4 rejim | Cooja ağ PDR'ı: 94,8 → 92,0 → 84,4 → 84,8 % (seed sd 8–11 pp). Kaynak simülatörler %97–100'de kaldı; TSCH-Sim yalnızca R4'te 91,6 ± 14,5 %. `[VERIFIED]` |
| 10. dakikada katılım | Cooja'da sağlanamadı (R1 %79, R4 %34 ortalama). Nedeni: Cooja'nın yükle olasılığı artan metastabil çöküşü. `[VERIFIED]` |
| Grey-box tabanı LOSO ve LORO'da anlamlı farkla geçsin | **Gerçekleşmedi.** Önceden belirlenen ölçütü (GA < 0 ve p < 0,05) yalnızca Kontrol [/düğüm/dk] 6TiSCH LORO sağlıyor; tabana göre kazanç %4. Tabandan anlamlı ölçüde **kötü** olanlar: Gecikme [s] TSCH-Sim LORO, Kontrol [/düğüm/dk] TSCH-Sim LOSO. `[VERIFIED]` |
| LORO PI kapsaması %85–95 | Kapsama sayısal olarak bandın içinde ya da üstünde (heteroskedastik %90–100). Ancak heteroskedastik PI'lar bilgi vermeyecek kadar geniş: PDR'de 222–370 pp, fiziksel aralık 100 pp. Homoskedastik PI'lar da 56–61 pp. **Kalibrasyon kalitesi açısından hedef gerçekleşmedi.** `[VERIFIED]` |

**Ana neden** `[VERIFIED]`: Simülatörsüz tabanın LOSO hatası, koşu bazında ulaşılabilir alt sınıra (kâhin = Cooja'nın kendi rejim ortalaması) zaten eşit:

| Metrik | Taban LOSO | Kâhin alt sınırı |
|---|---|---|
| PDR | 9.85 pp | 10.02 pp |
| Gecikme | 9.00 s | 9.44 s |

Koşu bazındaki hatanın neredeyse tamamı Cooja'nın seed'e bağlı çöküş/çöküşsüzlük ikiliğinden geliyor. Hiçbir kaynak simülatör bunu taşıyamaz.

## 1. Senaryo `[VERIFIED]`

**Ortak:** v2 uyumlaştırması (`docs/mathematical_models.md` §5.1), slotframe 29 × 10 ms.

**Topoloji:**
- 16 düğüm, `lines45` yerleşimi (45 m aralıklı dallar, köşegen komşuluk yok).
- Kökün 2 tek-hop komşusu var (darboğaz). Derinlik {1: 2, 2: 6, 3: 6, 4: 1}, $\bar h$ = 2,4.
- 78 yönlü link, bunların 30'u iletişim linki.

**Rejimler:**

| Rejim | T [s] | ρ |
|---|---|---|
| R1_light | 60 | 0.174 |
| R2_mod | 40 | 0.261 |
| R3_heavy | 30 | 0.348 |
| R4_stress | 25 | 0.418 |

**Koşular:** 30 dk, 10 dk ısınma, seed 3001–3010, 3 simülatör → 120 koşu. Hepsi rc=0.

## 2. 1-seed rejim taraması (seed 3001, 30 dk)

### 2.1 İlk tasarım: 40 m grid, slotframe 29 — bütün yüklerde çöktü

| T [s] | ρ | 6TiSCH PDR · katılım@600 | TSCH-Sim PDR · katılım@600 | Cooja (reference) PDR · katılım@600 |
|---|---|---|---|---|
| 60 | 0.17 | 98.1% · 87% | 98.7% · 33% | 55.6% · 40% |
| 30 | 0.35 | 98.7% · 93% | 41.6% · 40% | 82.7% · 33% |
| 20 | 0.52 | 96.5% · 93% | 33.0% · 20% | 79.7% · 13% |
| 15 | 0.70 | 91.6% · 67% | 26.1% · 73% | 72.1% · 40% |
| 12 | 0.87 | 88.7% · 80% | 18.5% · 47% | 72.5% · 7% |
| 10 | 1.04 | 87.4% · 87% | 25.3% · 40% | 38.2% · 40% |
| 8 | 1.30 | 82.4% · 73% | 29.1% · 40% | 65.2% · 33% |

`[VERIFIED]` Cooja, T=60:
- 30 dk'da yalnızca 28 uygulama paketi gönderildi; 424 `NOTREACH` loglandı.
- 6675 unicast denemesi, 604 EB ve 580 yayın (DIO/DIS) var. Paylaşımlı hücre fırsatı başına 1,27 gönderim düşüyor.
- 536 ebeveyn değişimi ve 261 "no parent" olayı var.

Gizli terminal çarpışmaları, yeniden denemeler ve ETX bazlı ebeveyn değişimleri birbirini besleyen bir döngü oluşturuyor: kontrol düzlemi kendi kendine tıkanıyor.

### 2.2 Alternatifler (seçim kuralı sonuçlardan önce sabitlendi, §6.1)

**A: lines45, slotframe 29** (seçildi; 2. tur ince tarama dahil)

| T [s] | ρ | 6TiSCH PDR · katılım@600 | TSCH-Sim PDR · katılım@600 | Cooja (reference) PDR · katılım@600 |
|---|---|---|---|---|
| 60 | 0.17 | 99.6% · 93% | 100.0% · 100% | 100.0% · 100% |
| 50 | 0.21 | 99.7% · 93% | 100.0% · 100% | 71.4% · 33% |
| 45 | 0.23 | 98.8% · 93% | 100.0% · 100% | 83.9% · 40% |
| 40 | 0.26 | 98.5% · 80% | 100.0% · 100% | 100.0% · 100% |
| 35 | 0.30 | 98.9% · 93% | 100.0% · 100% | 86.4% · 40% |
| 30 | 0.35 | 97.6% · 93% | 100.0% · 100% | 76.2% · 100% |
| 25 | 0.42 | 96.2% · 73% | 99.8% · 100% | 78.0% · 67% |
| 15 | 0.70 | 94.4% · 93% | 40.3% · 7% | 94.8% · 27% |

**B: grid40, slotframe 17** (yedek)

| T [s] | ρ | 6TiSCH PDR · katılım@600 | TSCH-Sim PDR · katılım@600 | Cooja (reference) PDR · katılım@600 |
|---|---|---|---|---|
| 60 | 0.10 | 100.0% · 93% | 100.0% · 100% | 100.0% · 100% |
| 30 | 0.20 | 100.0% · 93% | 100.0% · 100% | 100.0% · 100% |
| 15 | 0.41 | 99.3% · 93% | 99.9% · 20% | 79.3% · 40% |

**1-seed PDR aralığı (seçilen A):**
- Cooja: %71,4–100 (T=60 → 25 arası)
- 6TiSCH: %96,2–99,7
- TSCH-Sim: %99,8–100. TSCH-Sim ancak T=15'te çöküyor (%40,3).

`[VERIFIED]` Cooja tek seed'de **iki kararlı durumlu** (bistable) davranıyor:

| T [s] | Cooja PDR | Cooja katılım @600 s |
|---|---|---|
| 50 | %71 | %33 |
| 40 | %100 | %100 |
| 30 | %76 | %100 |

Bu nedenle rejimler tek seed'in gürültüsüne göre ince ayarlanmadı. §6.1 kuralıyla seçildi: R1 = kusursuz en hafif nokta, R4 = Cooja PDR'ı %75–85 bandındaki en hafif nokta (T=25, %78), R2 ve R3 ρ'da eşit aralıklı.

## 3. Tam matris: dağılımlar

**Metrik tanımları:**
- "PDR (ağ)" = Σrx/Σtx.
- Diğer metrikler düğüm ortalamasıdır (modelin hedefi).

### Tablo A — Rejim × simülatör dağılımları (10 seed, ortalama ± sd)

| Metrik | Rejim | 6TiSCH | TSCH-Sim | Cooja (reference) |
|---|---|---|---|---|
| PDR (ağ, Σrx/Σtx) | R1_light | 98.94% ± 0.71% | 99.93% ± 0.15% | 94.78% ± 10.84% |
| PDR (ağ, Σrx/Σtx) | R2_mod | 98.01% ± 0.93% | 99.97% ± 0.08% | 91.98% ± 8.87% |
| PDR (ağ, Σrx/Σtx) | R3_heavy | 97.82% ± 0.62% | 99.80% ± 0.30% | 84.43% ± 11.09% |
| PDR (ağ, Σrx/Σtx) | R4_stress | 96.99% ± 1.22% | 91.60% ± 14.46% | 84.84% ± 8.37% |
| PDR | R1_light | 95.81% ± 1.20% | 97.39% ± 0.13% | 89.94% ± 13.63% |
| PDR | R2_mod | 95.65% ± 1.39% | 98.06% ± 0.33% | 89.08% ± 9.37% |
| PDR | R3_heavy | 95.88% ± 1.05% | 98.29% ± 0.36% | 76.33% ± 13.45% |
| PDR | R4_stress | 94.74% ± 2.10% | 89.87% ± 15.27% | 79.15% ± 10.56% |
| Gecikme [s] | R1_light | 2.309 ± 0.366 | 2.110 ± 0.402 | 8.263 ± 13.446 |
| Gecikme [s] | R2_mod | 2.721 ± 0.350 | 2.826 ± 0.392 | 9.245 ± 6.967 |
| Gecikme [s] | R3_heavy | 3.419 ± 0.469 | 3.600 ± 0.813 | 19.790 ± 12.664 |
| Gecikme [s] | R4_stress | 3.200 ± 0.837 | 8.467 ± 7.046 | 17.347 ± 9.147 |
| Görev döngüsü | R1_light | 11.03% ± 4.67% | 0.79% ± 0.00% | 6.06% ± 7.40% |
| Görev döngüsü | R2_mod | 11.39% ± 3.69% | 0.80% ± 0.00% | 10.99% ± 6.73% |
| Görev döngüsü | R3_heavy | 12.53% ± 5.08% | 2.53% ± 4.07% | 20.34% ± 6.31% |
| Görev döngüsü | R4_stress | 15.36% ± 7.14% | 8.01% ± 9.58% | 20.94% ± 7.38% |
| Kontrol [/düğüm/dk] | R1_light | 23.833 ± 1.295 | 4.107 ± 0.079 | 5.684 ± 1.734 |
| Kontrol [/düğüm/dk] | R2_mod | 23.019 ± 0.872 | 3.887 ± 0.124 | 6.971 ± 2.243 |
| Kontrol [/düğüm/dk] | R3_heavy | 22.470 ± 1.366 | 3.887 ± 0.268 | 7.181 ± 1.389 |
| Kontrol [/düğüm/dk] | R4_stress | 20.924 ± 1.885 | 4.354 ± 0.882 | 7.294 ± 1.052 |
| ρ_eff (tx slot / paylaşımlı hücre) | R1_light | 2.368 ± 0.135 | 0.550 ± 0.017 | — ± — |
| ρ_eff (tx slot / paylaşımlı hücre) | R2_mod | 2.423 ± 0.100 | 0.633 ± 0.028 | — ± — |
| ρ_eff (tx slot / paylaşımlı hücre) | R3_heavy | 2.536 ± 0.163 | 0.723 ± 0.031 | — ± — |
| ρ_eff (tx slot / paylaşımlı hücre) | R4_stress | 2.478 ± 0.237 | 0.942 ± 0.216 | — ± — |
| Katılım @600 s | R1_light | 88.67% ± 7.73% | 100.00% ± 0.00% | 79.33% ± 32.88% |
| Katılım @600 s | R2_mod | 83.33% ± 5.67% | 100.00% ± 0.00% | 53.33% ± 33.55% |
| Katılım @600 s | R3_heavy | 92.00% ± 2.81% | 82.00% ± 37.98% | 50.00% ± 30.35% |
| Katılım @600 s | R4_stress | 84.00% ± 11.42% | 80.00% ± 28.11% | 34.00% ± 19.23% |

## 4. V3 ana karşılaştırma tablosu

Yöntemler: Simülatörsüz taban vs 6TiSCH → Cooja vs TSCH-Sim → Cooja.

**Hata hesabı:** Ağ düzeyi, 40 Cooja koşusu. MAE yüzde ölçeğindeki metrikler için yüzde puanı (pp).

**Δ vs taban:** Koşu başına |hata| farkı (grey-box − taban). Negatif değer, grey-box'ın daha iyi olduğunu gösterir. Güven aralığı rejim içinde tabakalı bootstrap ile hesaplandı. Kâhin satırı, her Cooja koşusunun kendi rejimindeki diğer 9 koşunun ortalamasıyla tahmin edilmesidir (koşu bazında ulaşılabilir alt sınır).

### Tablo B — V3 ana karşılaştırma: Simülatörsüz taban vs 6TiSCH → Cooja vs TSCH-Sim → Cooja (ağ düzeyi, 40 Cooja koşusu)

| Metrik | Yöntem | Ham MAE | LOSO MAE | LORO MAE | LORO Δ vs taban [%95 bootstrap GA] (Wilcoxon p) | LORO PI kapsama homo / hetero | LORO PI genişliği homo / hetero |
|---|---|---|---|---|---|---|---|
| PDR | *Kâhin alt sınırı (Cooja rejim ort., LOO)* | — | 10.02 pp | — | — | — | — |
| PDR | Simülatörsüz taban | — | 9.85 pp | 10.13 pp | — (referans) | 98% / 95% | 61.22 pp / 295.70 pp |
| PDR | Grey-box 6TiSCH → Cooja | 13.03 pp | 9.46 pp | 10.76 pp | 0.63 pp [-0.53 pp, 1.84 pp] (0.54) | 88% / 95% | 55.77 pp / 222.41 pp |
| PDR | Grey-box TSCH-Sim → Cooja | 12.86 pp | 9.87 pp | 10.64 pp | 0.51 pp [-0.37 pp, 1.37 pp] (0.12) | 95% / 98% | 59.96 pp / 369.51 pp |
| Gecikme [s] | *Kâhin alt sınırı (Cooja rejim ort., LOO)* | — | 9.443 | — | — | — | — |
| Gecikme [s] | Simülatörsüz taban | — | 8.996 | 9.015 | — (referans) | 90% / 95% | 50.156 / 205.257 |
| Gecikme [s] | Grey-box 6TiSCH → Cooja | 11.199 | 8.661 | 7.756 | -1.259 [-2.981, 0.516] (0.16) | 98% / 95% | 45.585 / 148.017 |
| Gecikme [s] | Grey-box TSCH-Sim → Cooja | 10.135 | 8.857 | 18.099 | 9.084 [8.423, 9.662] (3.1e-05) | 65% / 90% | 51.874 / 977.902 |
| Görev döngüsü | *Kâhin alt sınırı (Cooja rejim ort., LOO)* | — | 6.15 pp | — | — | — | — |
| Görev döngüsü | Simülatörsüz taban | — | 7.71 pp | 7.94 pp | — (referans) | 98% / 98% | 40.40 pp / 136.93 pp |
| Görev döngüsü | Grey-box 6TiSCH → Cooja | 7.00 pp | 7.09 pp | 7.42 pp | -0.53 pp [-1.73 pp, 0.63 pp] (0.082) | 95% / 90% | 39.21 pp / 36.50 pp |
| Görev döngüsü | Grey-box TSCH-Sim → Cooja | 11.55 pp | 7.85 pp | 8.54 pp | 0.60 pp [0.18 pp, 1.00 pp] (0.06) | 100% / 100% | 50.85 pp / 202.17 pp |
| Kontrol [/düğüm/dk] | *Kâhin alt sınırı (Cooja rejim ort., LOO)* | — | 1.293 | — | — | — | — |
| Kontrol [/düğüm/dk] | Simülatörsüz taban | — | 1.741 | 1.948 | — (referans) | 92% / 92% | 9.022 / 9.349 |
| Kontrol [/düğüm/dk] | Grey-box 6TiSCH → Cooja | 15.779 | 1.764 | 1.866 | -0.083 [-0.109, -0.048] (0.00068) | 92% / 92% | 8.673 / 9.764 |
| Kontrol [/düğüm/dk] | Grey-box TSCH-Sim → Cooja | 2.742 | 1.800 | 1.830 | -0.118 [-0.202, -0.012] (0.85) | 92% / 90% | 8.706 / 8.580 |

### Tablo C — LOSO: taban çizgisine göre fark ve kapsama

| Metrik | Yöntem | LOSO MAE | Δ vs taban [%95 GA] (Wilcoxon p) | LOSO kapsama homo / hetero |
|---|---|---|---|---|
| PDR | Simülatörsüz taban | 9.85 pp | — | 92% / 95% |
| PDR | 6TiSCH | 9.46 pp | -0.39 pp [-1.19 pp, 0.36 pp] (0.84) | 92% / 95% |
| PDR | TSCH-Sim | 9.87 pp | 0.01 pp [-0.62 pp, 0.63 pp] (0.83) | 92% / 92% |
| Gecikme [s] | Simülatörsüz taban | 8.996 | — | 92% / 95% |
| Gecikme [s] | 6TiSCH | 8.661 | -0.335 [-1.063, 0.370] (0.49) | 92% / 95% |
| Gecikme [s] | TSCH-Sim | 8.857 | -0.139 [-0.680, 0.392] (0.66) | 95% / 95% |
| Görev döngüsü | Simülatörsüz taban | 7.71 pp | — | 95% / 95% |
| Görev döngüsü | 6TiSCH | 7.09 pp | -0.62 pp [-1.15 pp, -0.00 pp] (0.12) | 95% / 95% |
| Görev döngüsü | TSCH-Sim | 7.85 pp | 0.14 pp [-0.20 pp, 0.49 pp] (0.12) | 92% / 92% |
| Kontrol [/düğüm/dk] | Simülatörsüz taban | 1.741 | — | 90% / 92% |
| Kontrol [/düğüm/dk] | 6TiSCH | 1.764 | 0.023 [0.003, 0.041] (0.06) | 90% / 92% |
| Kontrol [/düğüm/dk] | TSCH-Sim | 1.800 | 0.059 [0.039, 0.076] (7.2e-05) | 90% / 90% |

### Tablo D — LORO MAE ve heteroskedastik kapsama, dışarıda bırakılan rejime göre

| Metrik | Yöntem | R1_light MAE · kap. | R2_mod MAE · kap. | R3_heavy MAE · kap. | R4_stress MAE · kap. |
|---|---|---|---|---|---|
| PDR | Simülatörsüz taban | 9.64 pp · 80% | 7.41 pp · 100% | 15.03 pp · 100% | 8.43 pp · 100% |
| PDR | 6TiSCH | 7.84 pp · 80% | 7.47 pp · 100% | 18.23 pp · 100% | 9.51 pp · 100% |
| PDR | TSCH-Sim | 9.43 pp · 100% | 7.34 pp · 100% | 16.42 pp · 90% | 9.38 pp · 100% |
| Gecikme [s] | Simülatörsüz taban | 7.063 · 80% | 6.337 · 100% | 13.964 · 100% | 8.694 · 100% |
| Gecikme [s] | 6TiSCH | 6.758 · 80% | 6.266 · 100% | 9.332 · 100% | 8.667 · 100% |
| Gecikme [s] | TSCH-Sim | 8.277 · 90% | 6.291 · 100% | 15.577 · 70% | 42.251 · 100% |
| Görev döngüsü | Simülatörsüz taban | 5.61 pp · 90% | 7.19 pp · 100% | 11.42 pp · 100% | 7.54 pp · 100% |
| Görev döngüsü | 6TiSCH | 5.44 pp · 70% | 7.22 pp · 100% | 9.72 pp · 90% | 7.29 pp · 100% |
| Görev döngüsü | TSCH-Sim | 6.07 pp · 100% | 7.33 pp · 100% | 14.33 pp · 100% | 6.43 pp · 100% |
| Kontrol [/düğüm/dk] | Simülatörsüz taban | 1.407 · 100% | 2.281 · 70% | 1.946 · 100% | 2.160 · 100% |
| Kontrol [/düğüm/dk] | 6TiSCH | 1.422 · 100% | 2.255 · 70% | 1.708 · 100% | 2.077 · 100% |
| Kontrol [/düğüm/dk] | TSCH-Sim | 1.528 · 100% | 2.310 · 70% | 1.997 · 90% | 1.485 · 100% |

**Grafikler** (300 DPI):
- `docs/figures/fig5_v3_multivariate_transfer.png`: LORO transfer tahminleri, ham kaynaklar, taban ve Cooja seed'leri; rejime göre LORO MAE.
- `docs/figures/fig6_v3_uq_calibration.png`: LORO PI kapsaması (homo / hetero, hedef bant) ve ortalama PI genişliği.

## 5. Keşifsel ek analiz: rejim ortalamasının transferi `[HYPOTHESIS]`

Bu analiz önceden belirlenmedi; sonuçlar görüldükten sonra eklendi.

Koşu bazındaki hata Cooja'nın iç değişkenliğiyle sınırlı olduğu için doğru soru dağılım düzeyinde: "Yeni bir rejimde Cooja'nın **ortalamasını** kim daha iyi tahmin ediyor?" Tablo, LORO tahmininin Cooja rejim ortalamasından mutlak farkını 4 rejimin ortalaması olarak veriyor. Gürültü tabanı, Cooja ortalamasının standart hatası.

| Metrik | Cooja rejim ort. SE (4 rejim ort.) | Taban | Grey-box 6TiSCH | Grey-box TSCH-Sim |
|---|---|---|---|---|
| PDR [pp] | 3.72 | 4.76 | 7.71 | 5.45 |
| Gecikme [s] | 3.34 | 6.73 | 2.85 | 15.46 |
| Görev döngüsü [pp] | 2.20 | 5.99 | 6.40 | 5.94 |
| Kontrol [/düğüm/dk] | 0.51 | 1.51 | 1.41 | 1.42 |

- **6TiSCH grey-box, gecikmede** rejim ortalamasını tabandan belirgin biçimde daha iyi tahmin ediyor (2,85 vs 6,73 s) ve Cooja SE'sinin altına iniyor.
- **TSCH-Sim, gecikmede** kötü (15,5 s). TSCH-Sim'in R4'teki çöküşü (seed'lerin bir kısmı) ekstrapolasyonu bozuyor.
- Diğer metriklerde fark yok.
- Yalnızca n = 4 rejim olduğu için bu analizin istatistiksel gücü yok.

## 6. Sonradan yapılan değişiklikler (şeffaflık)

1. **Düğüm PDR tanımı.** İlk analizde, penceredeki üretimi sıfır olan düğümler (Cooja'da hiç erişilebilir olmayıp `NOTREACH` loglayan düğümler) Haldane düzeltmesiyle (0+0,5)/(0+1) = %50 PDR aldı. Tanımsız bir değere %50 atamak bir hatadır; bu düğümler artık o koşunun düğüm ortalamasından çıkarılıyor (`n_tx = 0` → NaN). Düzeltme öncesi PDR satırları (`analysis/tables_prefix_haldane0.md`):

| Metrik | Yöntem | Ham MAE | LOSO MAE | LORO MAE | LORO Δ vs taban | LORO kap. homo / hetero | LORO genişlik homo / hetero |
|---|---|---|---|---|---|---|---|
| PDR | Simülatörsüz taban | — | 11.67 pp | 11.58 pp | — (referans) | 100% / 100% | 72.48 pp / 144.03 pp |
| PDR | Grey-box 6TiSCH → Cooja | 20.89 pp | 11.48 pp | 14.79 pp | 3.21 pp [1.55 pp, 4.86 pp] (0.0031) | 85% / 92% | 62.99 pp / 104.67 pp |
| PDR | Grey-box TSCH-Sim → Cooja | 20.41 pp | 11.65 pp | 13.67 pp | 2.09 pp [0.86 pp, 3.17 pp] (0.0051) | 98% / 100% | 74.57 pp / 136.87 pp |
| PDR | Simülatörsüz taban | 11.67 pp | — | 90% / 90% |
| PDR | Simülatörsüz taban | 15.83 pp · 100% | 10.33 pp · 100% | 15.56 pp · 100% | 4.60 pp · 100% |

   Düzeltme öncesinde grey-box PDR'de tabandan **anlamlı ölçüde kötüydü** (LORO +3,2 / +2,1 pp, p < 0,01). Düzeltmeden sonra fark anlamlı değil. Diğer metrikler değişmedi.
2. **Kâhin alt sınırı** ve **§5 rejim ortalaması analizi** sonuçlar görüldükten sonra eklendi.
3. **Grafik okunabilirliği:** fig5'te PI bantları fiziksel aralığa kırpıldı; fig6'da genişlikler ayrı bir satıra taşındı. Sayılar değişmedi.

## 7. Bulgular

1. `[VERIFIED]` **Stresli senaryoda referans simülatör iki kararlı durumlu.**
   - Cooja'da PDR, kademeli bir azalmadan çok "çöken / çökmeyen" seed'lerin karışımı olarak düşüyor. Seed sd'si PDR'de 8–11 pp, gecikmede 7–13 s.
   - 6TiSCH ve TSCH-Sim aynı yüklerde bu davranışı yeniden üretmiyor. TSCH-Sim'de çöküş eşiği daha yüksek yükte (R4'te bazı seed'ler, tek seed'de T=15).
   - Bu, çerçeve için yapısal bir bulgudur: çöküş olasılığı simülatörler arasında aktarılması gereken birincil büyüklüktür.
2. `[VERIFIED]` **Koşu bazında tahmin için modelin iyileştirme alanı yok.**
   - Tabanın LOSO MAE'si kâhin alt sınırında.
   - Çok değişkenli grey-box, önceden belirlenen anlamlılık ölçütünü yalnızca Kontrol [/düğüm/dk] 6TiSCH LORO kombinasyonunda sağlıyor; kazanç küçük.
   - TSCH-Sim gecikmesi LORO'da R4'e ekstrapolasyonda belirgin ölçüde kötü (42 s MAE). Kaynakta çöküşün başlaması öznitelikleri eğitim aralığının dışına itiyor.
3. `[VERIFIED]` **Heteroskedastik UQ kapsamayı sağlıyor ama bunu genişlikle satın alıyor.**
   - $\log|r| = a + b\,c$ ölçeği, LORO'da uç rejimlere ekstrapole edilince patlıyor (PDR'de 222–370 pp, gecikmede 148–978 s).
   - Homoskedastik PI'lar da PDR'de 56–61 pp. Bu genişlikler, Cooja'nın bistable dağılımının (iki modlu) tek bir Gauss artıkla temsil edilemeyeceğini gösteriyor.
4. `[VERIFIED]` **Ham kaynak sapmaları:**
   - 6TiSCH'in olasılıksal EB'si 29 slotta düğüm başına dakikada yaklaşık 21–24 kontrol çerçevesi üretiyor; Cooja'da bu 5,7–7,3, TSCH-Sim'de 3,9–4,4.
   - 6TiSCH'in ρ_eff değeri ≈ 2,4 (paylaşımlı hücre başına 2'den fazla gönderim), TSCH-Sim'de 0,55–0,94.
   - TSCH-Sim'in normalize DC'si R1–R2'de %0,8; Cooja'da %6–11 ve 6TiSCH'te %11. TSCH-Sim'de desync ve tarama neredeyse hiç yok.

## 8. Sonraki adımlar `[PROPOSED]`

- **Hedefi koşu yerine dağılım yapmak:** Cooja çıktısını iki bileşenli bir karışım olarak modellemek. Çöküş olasılığı $\pi(\rho, x)$ ile her moddaki metrik ayrı ayrı tahmin edilir (karışım veya hurdle modeli). PI'lar da iki modlu olur. Kaynak simülatörün bilgi katkısı en çok $\pi$ tahmininde aranmalı (ör. kaynağın kendi retx ve ρ_eff eğrisi).
- **Rejim ekseninde daha fazla nokta:** n = 4 rejim, transfer sorusu için istatistiksel güç sağlamıyor. 8–10 rejim × 5 seed, aynı hesaplama bütçesiyle daha bilgilendirici olur.
- **Çöküşün mekanizmasını eşitlemek:** Cooja'daki çöküş zinciri (ebeveyn kaybı → DIS → DAO çoğalması) TSCH-Sim'de storing MOP nedeniyle farklı işliyor. Non-storing eşdeğerliği yoksa bu fark kalibrasyonla kapatılamaz.
- **Çöküşü ayrı metrikle raporlamak:** "PDR, katılım koşuluna bağlı" ve "çöken koşu oranı" ayrı ayrı raporlanmalı. Tek bir ortalama, iki modlu bir dağılımı yanıltıcı biçimde özetliyor.
