# Yerleşik TSCH Çizelgeleyici Envanteri ve Referans Çizelgeleyici Önerisi

Tarih: 2026-12-10. Kaynak sürümleri `docs/VERSIONS.md` ile aynıdır: 6TiSCH Simulator `5b6e9f2`, TSCH-Sim `20890b2`, Contiki-NG `0c5e78b9f`.
Tarama `agy` ile yapıldı. Ham çıktılar: `docs/tmp/scheduler_inventory_{6tisch-simulator,tsch-sim,contiki-ng}_20261210.md`, `docs/tmp/msf_autonomous_audit_20261210.md`.
Aşağıdaki satır aralıklarından `[VERIFIED]` olarak işaretlenenler `sed -n` ile ayrıca kontrol edildi.
Cooja/Contiki-NG, **high-fidelity reference simulator** olarak kullanılır.

## 1. Envanter

| Çizelgeleyici | 6TiSCH Simulator | TSCH-Sim | Contiki-NG / Cooja |
|---|---|---|---|
| **6TiSCH Minimal (RFC 8180)** | `SimEngine/Mote/tsch.py:268-283` (`add_minimal_cell`), saf hali `sf_class="SFNone"` (`sf.py:97-128`) `[VERIFIED]` | `source/scheduler_6tisch_min.mjs:41-137`, `SCHEDULING_ALGORITHM="6tischMin"` `[VERIFIED]` | `os/net/mac/tsch/tsch-schedule.c:533-549` (`tsch_schedule_create_minimal`), `TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL` `[VERIFIED]` |
| **Orchestra çatısı** | YOK (`grep -rniw orchestra` → 0) `[VERIFIED]` | `source/scheduler_orchestra.mjs:681-977`, `SCHEDULING_ALGORITHM="Orchestra"`, `ORCHESTRA_RULES` `[VERIFIED]` | `os/services/orchestra/orchestra.c:67-206`, `MODULES += os/services/orchestra` `[VERIFIED]` |
| Orchestra `eb_per_time_source` | — | `scheduler_orchestra.mjs:91-168` | `orchestra-rule-eb-per-time-source.c:94-154` |
| Orchestra `default_common` | — | `scheduler_orchestra.mjs:58-82` | `orchestra-rule-default-common.c:66-88` |
| Orchestra `unicast_per_neighbor_rpl_ns` (alıcı tabanlı) | — | `scheduler_orchestra.mjs:179-250` | `orchestra-rule-unicast-per-neighbor-rpl-ns.c:73-170` |
| Orchestra `unicast_per_neighbor_rpl_storing` (RB/SB) | — | `scheduler_orchestra.mjs:264-447` | `orchestra-rule-unicast-per-neighbor-rpl-storing.c:110-259` |
| Orchestra `unicast_per_neighbor_link_based` (ALICE'den esinlenen) | — | `scheduler_orchestra.mjs:554-677` | `orchestra-rule-unicast-link-based.c:106-223` |
| Orchestra `special_for_root` | — | `scheduler_orchestra.mjs:456-550` | `orchestra-rule-special-for-root.c:122-209` |
| **MSF (RFC 9033)** | `SimEngine/Mote/sf.py:131-1408`, `sf_class="MSF"` `[VERIFIED]` | YOK (README'de yalnızca "planned") | YOK (6P altyapısı var, MSF sürücüsü yok) |
| 6P (RFC 8480) | `SimEngine/Mote/sixp.py:32-886` | YOK | `os/net/mac/tsch/sixtop/sixp.c`, `sixtop.c:74-122` (SF API, `TSCH_CONF_WITH_SIXTOP=1`) |
| Örnek 6P SF'leri | yalnızca test stub'ları (`tests/test_sixp.py`) | — | `examples/6tisch/sixtop/sf-simple.c`, `etsi-plugtest-2017/sf-plugtest.c` |
| Statik özel çizelge | — | `source/scheduler_lf.mjs:41-192` (LeafAndForwarder) | `examples/6tisch/custom-schedule/node.c:68-106` |
| SF0, LLSF, OST, Wave, tam ALICE (ASFN döndürmeli) | YOK | YOK | YOK |

**Sonuç `[VERIFIED]`:** Üç simülatörde de *yerleşik* olan tek çizelgeleyici **6TiSCH Minimal**'dir. Orchestra yalnızca TSCH-Sim ve Contiki-NG'de var. MSF ise yalnızca 6TiSCH Simulator'da var. Bu yüzden ikinci ortak çizelgeleyici için bir **port** gerekiyordu.

## 2. v1.0 referans çizelgeleyici seti

İlk öneride 5. sırada MSF vardı. MSF'yi C'ye ve JS'ye sıfırdan taşımak yerine, beşinci referans olarak statik adanmış bir çizelge seçildi. Bu karar kullanıcı tarafından verildi (2026-12-10).

| # | id | Çizelgeleyici | 6TiSCH | TSCH-Sim | Cooja | Hücre kullanım doğrulaması (R1_light, seed 3001, t ≥ 600 s) |
|---|---|---|---|---|---|---|
| 1 | `minimal` | 6TiSCH Minimal | native | native | native | v3 koşularıyla birebir aynı (18/18, fark 0) `[VERIFIED]` |
| 2 | `orchestra` | Orchestra RB (`rpl_ns`) | port | native | native | 3 simülatörde de kural logları ve slotframe 1 hücreleri görülüyor `[VERIFIED]` |
| 3 | `orchestra_sender` | Orchestra SB (`rpl_storing`, `SENDER_BASED=1`) | port | native | native (RPL Classic storing) | Kuralın atadığı slotta gönderilen unicast payı: 6TiSCH %99,8 · TSCH-Sim %100 · Cooja %100 `[VERIFIED]` |
| 4 | `orchestra_link` | Orchestra link-based | port | native | native (RPL Classic storing) | 6TiSCH %99,5 · TSCH-Sim %100 · Cooja %100 `[VERIFIED]` |
| 5 | `dedicated_static` | Merkezi, çakışmasız, adanmış statik çizelge | port | port | port (Orchestra kuralı) | 6TiSCH %100 · TSCH-Sim %100 · Cooja %100 `[VERIFIED]` |

Notlar:
- Doğrulama betiği `benchmark/harness/verify_cells.py`. Her unicast çerçevenin slotu, kuralın verdiği slotla karşılaştırılır: SB'de `id mod 17`, link-based'de `(src + 264·dst) mod 17`, statik çizelgede çizelge tablosu. 6TiSCH portlarındaki %0,2–0,5'lik kalan, ebeveyn çocuğu henüz tanımadan önce ortak hücreden yapılan gönderimlerdir (tasarım gereği).
- **SB ve link-based için Cooja'da senaryo sapması** `[VERIFIED]`: Contiki-NG'de bu iki kural, çocuk kümesini `uip-ds6-route` callback'lerinden alır (`uip-ds6-route.c:406-428`). Bu yüzden RPL Classic storing modu (MOP 2) gerekiyor. OF0 ve DIS 30 s korundu. Sapma `submission.json` içinde beyan edildi ve leaderboard'da işaretli. TSCH-Sim'in RPL'i zaten yalnızca storing modunda çalışıyor.
- **RPL Classic log uyumu** `[VERIFIED]`: v3 Cooja ayrıştırıcısı yalnızca RPL-Lite mesajlarını tanıyor. `benchmark/harness/kpi.py` içindeki `_rpl_classic_fix`, DIO/DAO/DIS ve ebeveyn olaylarını RPL Classic biçim dizgelerinden sayar (`rpl-classic/rpl-icmp6.c`, `rpl-dag.c:246-258`). PDR, gecikme ve DC uygulama ile Energest loglarından geldiği için bu düzeltmeden etkilenmez.
- **6TiSCH portları ve çocuk öğrenimi** `[PROPOSED]`: 6TiSCH Simulator'ın RPL'i non-storing çalışıyor. SB ve link-based portları çocukları, çocuğun ebeveyne unicast gönderdiği ve ebeveyni adıyla belirten DAO'lardan öğreniyor. Bir çocuk 3 DAO periyodu boyunca (180 s) DAO göndermezse listeden düşüyor. "Ebeveyn bizi tanıyor" bayrağı, kendi DAO'muz link katmanında onaylandığında açılıyor (Contiki-NG/TSCH-Sim'deki `orchestra_parent_knows_us` ile aynı mantık).
- **`dedicated_static`** `[PROPOSED]`: `gen_schedule.py`, tree16_v3 için 36 uplink ve 15 downlink hücresi üretiyor. Hücreler 28 slotun 19'unu ve 4 kanalı kullanıyor. Her akışın yol boyunca slotları artan sırada, bu yüzden bir paket tek slotframe içinde köke ulaşabiliyor. Çizelge, her düğümün tek bir min-hop ebeveyni olmasına dayanıyor; tree16_v3'te bu koşul sağlanıyor (betik bunu kontrol ediyor).

## 3. 6TiSCH için Orchestra portu: tasarım ve doğrulama

- MSF'nin otonom hücreleri, Orchestra'nın alıcı tabanlı unicast kuralıyla aynı mantıkta çalışır `[VERIFIED]`. Düğüm kendi hash slotunda RX dinler (`sf.py:438-449`); kuyrukta paket varken alıcının hash slotunda TX|SHARED hücresi açar (`tsch.py:453-491`).
- Port, `SchedulingFunctionMSF`'i alt sınıflayarak 6P'yi, adaptasyonu ve housekeeping'i kapatır. Slotframe 1'in uzunluğu 17'dir. Slotframe 0 (Minimal hücre, uzunluk 31) `default_common` rolünü üstlenir. Simülatör koduna dokunulmaz: sınıf, çalışma anında `SimEngine.Mote.sf` modülüne kaydedilir (`benchmark/adapters/sixtisch_launcher.py`).
- Doğrulama `[VERIFIED]` (R1_light, seed 3001): slotframe 1'e 1883 `add_cell` yapıldı, 6P mesajı 0. Contiki ve TSCH-Sim loglarında Orchestra kuralları 397/17/31 boyutlarıyla başlatıldı.
- Bilinen sapmalar `submission.json` içinde beyan edildi (EB slotframe'i yok, SAX hash, hücreler talep üzerine açılıyor, slot önceliği farklı) ve leaderboard'da gösteriliyor.
