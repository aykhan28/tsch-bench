# Pilot 12n — Eşleştirilmiş 12 düğümlü senaryo

Tüm dosyalar tek kaynaktan üretilir: `python3 scripts/gen_pilot_12n.py`.

## Topoloji (`topology_12n.json`)
- 1 kök + 11 gönderici. Sabit koordinatlar, kök (0,0) noktasında. 4 dal: +x, +y ve −x yönlerinde 3'er düğüm, −y yönünde 2 düğüm. Düğümler arası mesafe 40 m.
- Radyo kuralı Cooja UDGM ile aynı:
  - iletişim menzili 50 m (PDR = 1),
  - girişim menzili 100 m,
  - RSSI = −10 + (d/50)(−85) dBm.
- Toplam 22 yönlü iletişim linki ve 42 yönlü girişim linki var. En fazla 3 hop, kök dışı ortalama 1.909 hop.
- Kimlik eşlemesi: 6TiSCH id `i`, Cooja id `i+1`'e karşılık gelir (kök 0 ↔ 1).
- 6TiSCH sabit koordinat desteklemediği için aynı link kümesi statik bir K7 trace ile verilir: `6tisch/topology_12n.k7.gz`. İletişim linklerinde PDR = 1; girişim linklerinde PDR = 0 ve RSSI = −95 dBm.

## Protokol eşleştirmesi
| Parametre | 6TiSCH (`6tisch/config_*.json`) | Contiki-NG (`contiki/project-conf.h`) |
|---|---|---|
| Çizelge | `sf_class=SFNone` (yalnızca minimal hücre) | 6TiSCH Minimal (Orchestra yok) |
| Slotframe / timeslot | 101 / 10 ms | `TSCH_SCHEDULE_CONF_DEFAULT_LENGTH 101` / `tsch_timeslot_timing_us_10000` |
| Routing | RPL OF0 | RPL-Lite, `RPL_OCP_OF0` + `{&rpl_of0}` |
| Backoff üssü | 1..7 (sabit) | `TSCH_CONF_MAC_MIN_BE 1`, `TSCH_CONF_MAC_MAX_BE 7` |
| Maksimum yeniden deneme | 5 | `TSCH_CONF_MAC_MAX_FRAME_RETRIES 5` |
| Kuyruk | 10 paket | `QUEUEBUF_CONF_NUM 10` |
| Güvenlik | `secjoin_enabled=false` | LLSEC yok |
| Radyo istatistiği | `radio_stats_log_period_s=60` | simple-energest 60 s |

Eşitlenemeyen yapısal farklar `docs/source_code_audit.md` ve `docs/mathematical_models.md` §2.3'te listelendi. Başlıcaları EB politikası, ETX tahmini, Trickle ve çarpışma modeli.

## Trafik rejimleri
| Rejim | $T_{app}$ | Jitter | ρ (veri, minimal hücre) |
|---|---|---|---|
| `low_load` | 60 s | ±1 s | 0.354 |
| `high_load` | 30 s | ±1 s | 0.707 |

ρ = N·λ·h̄·L_sf·T_slot. `high_load`, çarpışmanın ve paylaşımlı hücre çekişmesinin belirginleştiği ama kuyruk doygunluğunun (ρ > 1) henüz başlamadığı bölgedir.

## Seed kuralı (`seeds.json`)
- Seed listesi `[1001..1010]`. Seed i, iki simülatörde de koşu i için kullanılır.
- 6TiSCH'te her koşu ayrı bir çağrıdır: `exec_randomSeed=<int>`, `numRuns=1`. Böylece sabit tamsayı seed'in tüm koşuları kopyalaması tuzağı oluşmaz.
- Cooja'da seed `--random-seed=<seed>` ile verilir.
- RNG akışları farklı olduğu için koşular birebir eşleşmez; karşılaştırma dağılım düzeyinde yapılır.

## Çalıştırma
```bash
scripts/run_6tisch.sh <regime> <seed> <minutes> <outdir>
scripts/run_cooja.sh  <regime> <seed> <minutes> <outdir>   # headless (--no-gui), Gradle JDK 25 toolchain
```
