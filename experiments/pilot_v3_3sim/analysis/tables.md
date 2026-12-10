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
