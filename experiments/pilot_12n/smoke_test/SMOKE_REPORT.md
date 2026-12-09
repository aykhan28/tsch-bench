# Smoke Test — low_load, seed 1001, 10 dk simülasyon (2026-12-09)

| | 6TiSCH Simulator | Cooja (headless) |
|---|---|---|
| Komut | `scripts/run_6tisch.sh low_load 1001 10 …` | `scripts/run_cooja.sh low_load 1001 10 …` |
| Çıkış | rc=0, stderr boş | exit 0, `TEST OK` |
| Duvar saati | 4.66 s | 8.82 s (firmware derleme dahil) |
| Simüle süre | 600.95 s (son ASN) | 600 s (`Test ended at simulation time: 600000000`) |
| Ham çıktı | `simData/20261209-143655-079/exec_numMotes_12.dat` (1777 JSON satırı, 466 KB) | `COOJA.testlog` (1100 satır, 79 KB) |
| Türetilmiş | `exec_numMotes_12.dat.kpi` (compute_kpis.py) | — (parser: sonraki adım) |
| Seed kaydı | `simulator.random_seed = 1001` | `--random-seed=1001` |
| Uygulama TX/RX | 13 / 12 (`app.tx` / `app.rx`) | 19 / 15 (`TX` / `RX` satırları) |
| Radyo istatistiği | 120 `radio.stats` kaydı | 108 Energest "Radio total" satırı |

Gözlemler (smoke düzeyi, istatistiksel sonuç DEĞİL):
- 101 slotluk minimal çizelgede katılım yavaş. 6TiSCH'te 600 s içinde yalnızca 7 düğüm `tsch.synced` oldu. Cooja'da 91 adet `NOTREACH` satırı var. Bu yüzden tam koşularda ısınma penceresi zorunlu (öneri: 60 dk koşu, ilk 20 dk hariç).
- Cooja'da senkronizasyon öncesi tarama sırasında radyo %100 açık ("Radio total 1000 permil"). Enerji metrikleri katılım sonrasından hesaplanmalı.
- İlk denemede Cooja derlemesi `&&` nedeniyle başarısız oldu, çünkü `<commands>` shell üzerinden çalışmıyor. Komutlar satırlara bölünerek düzeltildi.
