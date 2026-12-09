# PoC Sonuçları — 6TiSCH Simulator ↔ Cooja Eşleştirilmiş Pilot (12 düğüm)

Tarih: 2026-12-09 · Tez: *An Inter-Simulator Benchmarking and Comparability Framework for TSCH Networks*

Terminoloji: Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak ele alınır. Sonuçlar "6TiSCH Simulator, Cooja referansına göre ne kadar sapıyor ve bu sapma ne kadar kalibre edilebiliyor?" sorusunu yanıtlar. Hiçbir sonuç fiziksel gerçeklik iddiası taşımaz.

Etiketler:
- `[VERIFIED]`: ham koşu çıktılarından ya da kaynak koddan doğrulandı.
- `[HYPOTHESIS]`: henüz test edilmemiş yorum.
- `[PROPOSED]`: yöntem önerisi.

Sürümler `docs/VERSIONS.md` dosyasında:
- 6TiSCH Simulator `develop@5b6e9f28`
- Contiki-NG `develop@0c5e78b9`
- Cooja `fabff3ee`

Yöntem `docs/mathematical_models.md` dosyasında anlatılıyor.

---

## 1. Ne çalıştırıldı

| Öğe | Değer |
|---|---|
| Senaryo | `experiments/pilot_12n/`: 1 kök + 11 düğüm, sabit koordinat, UDGM disk modeli (iletişim 50 m, girişim 100 m), en fazla 3 hop, $\bar h_{min} = 1.909$ |
| Eşitlenen protokol | 6TiSCH Minimal (tek paylaşımlı hücre), $L_{sf} = 101$, 10 ms slot, RPL OF0, BE 1..7, en fazla 5 yeniden deneme, 10 paketlik kuyruk |
| Rejimler | `low_load` T = 60 s (ρ_veri = 0.354) · `high_load` T = 30 s (ρ_veri = 0.707) |
| Seed'ler | 1001–1010 (`seeds.json`). 6TiSCH'te her seed ayrı çağrıyla, `exec_randomSeed = <int>`; Cooja'da `--random-seed` |
| Koşu süresi / analiz penceresi | 60 dk / 20–60 dk (PDR ve gecikme için üretim zamanı 20–59.5 dk) |
| Matris | 2 simülatör × 2 rejim × 10 seed = **40 koşu, 40/40 başarılı (rc = 0)** `[VERIFIED]` (`runs/manifest.tsv`) |
| Koşu başına duvar saati | 6TiSCH ort. 34.3 s (low) / 47.6 s (high) · Cooja ort. 47.3 s (low) / 59.9 s (high), headless, 3+3 paralel `[VERIFIED]` |
| Ham veri | `experiments/pilot_12n/runs/<sim>/<regime>/seed_<n>/` (6TiSCH `.dat` ve `.kpi`; Cooja `COOJA.testlog` ve `.csc`), toplam 135 MB |
| Analiz | `scripts/analyze_poc.py` → `analysis/per_run.csv`, `analysis/summary.json`, `analysis/tables.md` |

**Adım 1 — Cooja kontrol yükü sayacı** `[VERIFIED]`

Firmware'e (`contiki/project-conf.h`) şunlar eklendi:
- `LOG_CONF_LEVEL_RPL = INFO`. DIO, DIS ve DAO gönderim/alım satırlarını açar (`rpl-icmp6.c:378-386`, `:508-512`, `:681-687`, `:760-768`).
- `TSCH_LOG_CONF_PER_SLOT = 1`. MAC düzeyinde EB çerçevelerini `bc-0-<n> tx|rx` satırlarıyla görünür kılar (`tsch-log.c:94-118`).
- `TSCH_LOG_CONF_QUEUE_LEN = 64`.

Cooja ScriptRunner her 60 s simülasyon zamanında düğüm başına bir `CTRL id eb_tx eb_rx dio_tx dio_rx dis_tx dis_rx dao_tx dao_rx daoack_tx daoack_rx` satırı basıyor. 2 dakikalık testte satırlar göründü ve düşen log yoktu (`logs dropped = 0`). Analizde sayımlar doğrudan ham satırlardan yapıldı. Sayım tanımı iki simülatörde de üretim düzeyinde (MAC yeniden iletimleri hariç). 6TiSCH karşılıkları: `tsch.eb.tx`, `rpl.dio.tx`, `rpl.dao.tx`, `rpl.dis.tx`.

---

## 2. Ana karşılaştırma tablosu (kalibrasyon öncesi/sonrası hata ve %95 UQ)

Hedef: 20 Cooja koşusu (2 rejim × 10 seed). Hata değerleri, tahminin Cooja koşusundan sapmasıdır. Tüm sayılar `[VERIFIED]`, kaynak `analysis/summary.json`.

| Metrik | Ham 6TiSCH MAE / RMSE | Kalibre — rejim içi (LOSO) MAE / RMSE | %95 PI kapsama (LOSO) | Kalibre — rejimler arası transfer (LORO) MAE / RMSE | %95 PI kapsama (LORO) | Yük eğimi β₁ (dönüştürülmüş uzay) [%95 bootstrap GA] |
|---|---|---|---|---|---|---|
| PDR | 18.41 / 20.56 yp | 8.75 / 10.15 yp | 100% (20/20) | 8.15 / 9.76 yp | 95% (19/20) | 0.47 [−0.95, 1.94] |
| Uçtan uca gecikme [s] | 41.02 / 48.69 | 21.26 / 28.08 | 100% (20/20) | 20.76 / 28.76 | 90% (18/20) | −0.75 [−2.17, 0.61] |
| Radyo görev döngüsü (normalize) | 42.40 / 43.61 yp | 8.89 / 10.87 yp | 95% (19/20) | 9.75 / 11.71 yp | 95% (19/20) | 0.90 [−0.90, 2.37] |
| Kontrol yükü [çerçeve/düğüm/dk] | 1.711 / 1.717 | 0.094 / 0.140 | 90% (18/20) | 0.119 / 0.151 | 100% (20/20) | −0.06 [−0.34, 0.21] |

yp = yüzde puan.

Kalibrasyon şemaları:
- **LOSO (rejim içi):** Kalibrasyon modeli $y^{cj} = y^{6t} + \beta_0 + \beta_1\rho$ (`mathematical_models.md` §2) dönüştürülmüş uzayda kuruldu: PDR ve görev döngüsü için logit, gecikme ve kontrol yükü için log. Pilotta 2 rejim olduğundan model tam belirlidir. Her Cooja seed'i sırayla dışarıda bırakılıp kalan 9 seed ile tahmin edildi.
- **LORO (transfer):** Sabit sapma diğer rejimden öğrenilip hedef rejime uygulandı. Bu, kalibrasyonun yüke genellenip genellenmediğinin dürüst testidir.
- **PI:** $\hat z \pm t_{\nu,0.975}\sqrt{\cdot}$ (`mathematical_models.md` §3.3), sonra geri dönüştürüldü.

**Rejim başına %95 tahmin aralıkları** `[VERIFIED]`

| Metrik | Rejim | Ham 6TiSCH | Kalibre LOSO [ort. %95 PI] | Kalibre LORO [%95 PI] | Cooja (reference) |
|---|---|---|---|---|---|
| PDR | low_load | 94.11% | 76.27% [41.88, 93.48] | 79.18% [57.89, 91.32] | 74.76% |
| PDR | high_load | 93.68% | 76.89% [55.29, 89.94] | 73.81% [38.69, 92.64] | 76.21% |
| Gecikme [s] | low_load | 2.72 | 42.81 [8.84, 208.79] | 32.74 [10.73, 99.92] | 51.66 |
| Gecikme [s] | high_load | 2.75 | 32.71 [10.63, 100.97] | 42.62 [9.00, 201.85] | 35.84 |
| Görev döngüsü (norm.) | low_load | 71.86% | 24.56% [9.65, 49.81] | 30.85% [5.95, 75.87] | 25.42% |
| Görev döngüsü (norm.) | high_load | 68.60% | 27.75% [5.91, 72.49] | 21.85% [8.44, 45.89] | 30.23% |
| Kontrol [/düğüm/dk] | low_load | 2.147 | 3.931 [3.614, 4.276] | 3.847 [3.348, 4.420] | 3.933 |
| Kontrol [/düğüm/dk] | high_load | 2.058 | 3.692 [3.409, 3.998] | 3.772 [3.275, 4.345] | 3.694 |

PDR satırları Haldane düzeltmeli değerlerdir; Tablo A'daki ham ortalamalar biraz farklıdır.

### Ham dağılımlar (10 seed, ortalama ± sd [%95 GA]; Δ = 6TiSCH − Cooja, Welch %95 GA) `[VERIFIED]`

| Metrik | Rejim | 6TiSCH | Cooja (reference) | Δ [Welch %95 GA] | p |
|---|---|---|---|---|---|
| PDR | low | 94.56 ± 2.14% [93.03, 96.09] | 75.03 ± 11.55% [66.77, 83.30] | +19.53 yp [11.20, 27.85] | 4.2e-4 |
| PDR | high | 93.91 ± 0.83% [93.31, 94.50] | 76.36 ± 7.34% [71.11, 81.61] | +17.55 yp [12.28, 22.81] | 3.2e-5 |
| Gecikme ort. [s] | low | 2.72 ± 0.40 [2.44, 3.00] | 51.66 ± 33.85 [27.45, 75.87] | −48.94 [−73.15, −24.73] | 1.3e-3 |
| Gecikme ort. [s] | high | 2.75 ± 0.64 [2.30, 3.21] | 35.84 ± 15.62 [24.67, 47.02] | −33.09 [−44.27, −21.91] | 8.8e-5 |
| Gecikme medyan [s] | low | 1.37 ± 0.29 | 13.16 ± 10.93 | −11.79 [−19.61, −3.97] | 7.7e-3 |
| Gecikme medyan [s] | high | 1.33 ± 0.30 | 6.82 ± 3.17 | −5.49 [−7.76, −3.22] | 3.8e-4 |
| Görev döngüsü (norm.) | low | 71.86 ± 3.35% | 25.42 ± 8.41% | +46.44 yp [40.18, 52.69] | 2e-9 |
| Görev döngüsü (norm.) | high | 68.60 ± 5.31% | 30.23 ± 11.10% | +38.37 yp [29.95, 46.78] | 2.2e-7 |
| Kontrol [/düğüm/dk] | low | 2.147 ± 0.257 | 3.933 ± 0.141 | −1.786 [−1.985, −1.587] | 1.8e-11 |
| Kontrol [/düğüm/dk] | high | 2.058 ± 0.217 | 3.694 ± 0.125 | −1.636 [−1.806, −1.466] | 4.4e-12 |
| DIS [/düğüm/dk] | low / high | 0.037 / 0.041 | 1.356 / 1.403 | ≈ −1.32 / −1.36 | < 1e-13 |
| DIO [/düğüm/dk] | low / high | 0.353 / 0.322 | 0.622 / 0.540 | −0.27 / −0.22 | ≤ 1.1e-6 |
| DAO [/düğüm/dk] | low / high | 0.229 / 0.222 | 0.609 / 0.542 | −0.38 / −0.32 | ≤ 3.5e-6 |
| EB [/düğüm/dk] | low / high | 1.528 / 1.473 | 1.346 / 1.209 | +0.18 / +0.26 | ≤ 0.012 |
| Ort. hop (alınan paketler) | low / high | 1.36 / 1.29 | 1.13 / 1.07 | +0.23 / +0.22 | ≤ 1e-4 |
| 20. dk'da katılmış düğüm oranı | low / high | 61.8% / 54.5% | 40.9% / 40.0% | +20.9 / +14.6 yp | ≤ 2e-3 |

Tüm satırlar: `analysis/tables.md`, Tablo A.

---

## 3. Yorum ve yapısal bulgular

**3.1 Çerçeve uçtan uca çalışıyor** `[VERIFIED]`

İki simülatör aynı senaryo tanımından üretildi. Ortak metrik uzayına normalize edildi (Katman 1). Dağılım düzeyinde karşılaştırıldı ve kalibre edildi (Katman 2). Belirsizlik %95 PI ile nicelendi (Katman 3). Grey-box düzeltmeyle ham 6TiSCH hatası şu kadar azaldı:
- PDR: MAE 18.4 → 8.2–8.8 yp
- Görev döngüsü: 42.4 → 8.9–9.8 yp
- Kontrol yükü: 1.71 → 0.09–0.12 çerçeve/düğüm/dk (yaklaşık %93–95 azalma)
- Gecikme: MAE 41.0 → 20.8–21.3 s

Transfer (LORO) PI kapsamı %90–100 aralığında; nominal %95 ile uyumlu.

**3.2 Yükten bağımsız sabit sapma** `[VERIFIED]` / yorum `[HYPOTHESIS]`

Dört metrikte de yük eğimi β₁'in %95 bootstrap aralığı 0'ı içeriyor. Sapma pilotun yük aralığında (ρ_veri = 0.35–0.71) ölçülebilir biçimde yükle değişmiyor. Bu yüzden sabit sapmalı transfer kalibrasyonu (LORO), rejim içi kalibrasyon kadar iyi çalışıyor.

Olası nedeni `[HYPOTHESIS]`: her iki simülatörde paylaşımlı minimal hücrenin yükünü veri değil **kontrol trafiği** belirliyor. Kontrol oranı O, 6TiSCH'te %84–91, Cooja'da %91–95. Kaba bir kestirim:
- ρ_kontrol ≈ (kontrol çerçevesi/s) / 0.990
- 6TiSCH: yaklaşık 0.42–0.43
- Cooja: yaklaşık 0.75–0.79

Buna ρ_veri eklendiğinde Cooja'da toplam kullanım 1'i aşıyor. Bu durum, Cooja'daki 30–50 s'lik ortalama gecikmeyi ve ağır kuyruğu (p95 ≈ 190–225 s) açıklayan bir kuyruklanma rejimine işaret ediyor. Paylaşımlı hücrede BE = 7 ile backoff penceresi 127 paylaşımlı-hücre fırsatına, yani yaklaşık 128 s'ye kadar çıkabiliyor.

**3.3 Sapmanın baskın kaynakları: eşitlenmemiş yapısal farklar** `[VERIFIED]` (kaynak kod)

| Fark | 6TiSCH | Contiki-NG / Cooja | Etkilediği metrik |
|---|---|---|---|
| Desync eşiği | 1750 slot = 17.5 s (`MoteDefines.py:96`) | 2 × 60 s = 120 s (`tsch-conf.h:64-71`) | 6TiSCH düğümleri pencerede düğüm başına saatte 2.50 ± 0.45 (low) / 2.52 ± 0.33 (high) kez desync oluyor. Desync süresince radyo tam açık tarama yapıyor, bu yüzden görev döngüsü yaklaşık %70. `[VERIFIED]` |
| DIS aralığı | 60 s (`rpl.py:46`) | 30 s (`rpl-conf.h:325`) | Cooja'da DIS yaklaşık 35 kat fazla; kontrol yükünün ana bileşeni. |
| EB politikası | olasılıksal `ebProb/(1+komşu)` (`tsch.py:1141-1151`) | 16 s periyodik (`tsch.c:963-989`) | EB oranı 6TiSCH'te %13–22 yüksek. |
| Kanal atlama | 16 kanal (`phy_numChans = 16`) | **4 kanal**, `TSCH_HOPPING_SEQUENCE_4_4` (`tsch-conf.h:145`, `tsch-const.h:64`) | Pilotta **eşitlenmedi**. Katılım/tarama dinamiğini etkiler; minimal hücredeki çekişmeyi etkilemez (tüm düğümler aynı ASN'de aynı kanalda). |
| Çarpışma modeli | en erken iletime kilitlenme + SINR→PDR; lock-on hatası (`Connectivity.py:211`) | UDGM: girişim menzilinde her örtüşme alımı bozar | 6TiSCH PDR'ının +18–20 yp yüksek çıkmasının olası nedenlerinden biri `[HYPOTHESIS]`. |
| ETX | `SFNone`'da hiç güncellenmez (`rpl.py:657`) | EWMA (`link-stats.c:225-241`) | Alınan paketlerin hop ortalaması 6TiSCH'te daha yüksek (1.36'ya 1.13). Cooja'da derin düğümlerin paketleri daha az ulaşıyor `[HYPOTHESIS]`. |

**3.4 Normalizasyonda yapılan düzeltme** `[PROPOSED]` → uygulandı

`mathematical_models.md` §1.4'teki τ_c eşlemesi senkronize slotları varsayıyordu. 6TiSCH'te desync aralığındaki idle-listen slotları, `tsch.synced`/`tsch.desynced` olaylarından hesaplanarak **tam slot (10 ms radyo açık)** sayıldı. Bu, Cooja Energest'in tarama sırasındaki %100 radyo süresiyle simetriktir.

Desync'i hesaba katmayan sürüm, 6TiSCH görev döngüsünü yaklaşık %16'da gösteriyordu ve yanıltıcıydı.

Analizde kullanılan parametreler:
- τ değerleri (µs): IL 2200, TxData 2202, TxDataRxAck 2202 + 944, RxData 3302, RxDataTxAck 544 + 3302
- Veri çerçevesi uzunluğu: Cooja per-slot loglarından ölçülen 60.8 B MAC + 8 B
- Görev döngüsü yalnızca $t \ge \max(20\,\text{dk}, t^{join}_i)$ için hesaplandı

---

## 4. Geçerlilik sınırları (danışman için açıkça)

1. **Kararlı durum varsayımı tutmadı** `[VERIFIED]`. 20. dakikada düğümlerin yalnızca %41 (Cooja) ile %55–62'si (6TiSCH) veri göndermeye başlamıştı; ortalama ilk TX 790–960 s. 20–60 dk penceresi kısmen katılım geçişini de içeriyor.
2. **Kalibrasyon modeli tam belirli** `[VERIFIED]`. 2 rejim ve 2 parametre olduğu için LOSO hatası esasen Cooja'nın seed varyansını ölçüyor. Asıl genelleme kanıtı LORO, o da tek bir topolojiyle sınırlı. $\bar h$ terimi kestirilemedi.
3. **PI'lar geniş** `[VERIFIED]`. Örneğin PDR için yaklaşık [42%, 93%]. Nedeni, Cooja'nın seed arası varyansının büyük olması (PDR sd: low %11.6, high %7.3). Kapsamın %90–100 çıkması kısmen bu genişlikten kaynaklanıyor. Daha dar PI için K artırılmalı ve/veya kararlı durum sağlanmalı.
4. **Kanal atlama dizisi eşitlenmedi** (4'e 16). Bu, ortak senaryo tanımından kaçan bir parametre.
5. Cooja'da kontrol sayımı üretim düzeyinde; MAC yeniden iletimleri ve keep-alive dahil değil. 6TiSCH tarafı da aynı tanımla sayıldı.

## 5. Sonraki iterasyon için öneriler `[PROPOSED]`

- **Katılımı hızlandırıp kararlı duruma ulaşmak:** slotframe 101 yerine 7–17 slot (Contiki-NG varsayılanı 7), ya da koşu süresini 120 dk'ya çıkarıp ilk 60 dk'yı ısınma saymak.
- **Ortak senaryo şemasına eklenecek parametreler:** kanal atlama dizisi (her iki tarafta 4 ya da 16), DIS aralığı ve desync eşiği. Böylece yapısal farklar ya eşitlenir ya da kontrollü bir faktör olarak taranır.
- **Kalibrasyon tasarımı:** 3 topoloji derinliği × 4 yük düzeyi × K ≥ 10 (`mathematical_models.md` §2.2) ve ρ_veri + ρ_kontrol toplamını açıklayıcı değişken olarak kullanmak.
- **Hipotez testi:** 6TiSCH lock-on hatası (`Connectivity.py:211`) yamalı ve yamasız koşulup PDR sapmasına katkısı ölçülmeli `[HYPOTHESIS]`.

## 6. Grafikler

- `docs/figures/fig1_raw_vs_calibrated.png` (300 DPI, 4024×1267 px): Dört metrik için ham 6TiSCH (ortalama ± %95 GA), kalibre 6TiSCH (LOSO, %95 PI bandı; LORO, %95 PI) ve Cooja referansı (10 seed + ortalama).
- `docs/figures/fig2_structural_gap_breakdown.png` (300 DPI, 3767×1423 px): İki rejimde EB/DIO/DAO/DIS kontrol çerçevesi oranları ve metrik bazında göreli yapısal sapma ((6TiSCH − Cooja)/Cooja, %95 bootstrap GA, symlog ölçek).
