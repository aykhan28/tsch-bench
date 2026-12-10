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

## 2. Önerilen 5 referans çizelgeleyici `[PROPOSED]`

| # | Çizelgeleyici | 6TiSCH | TSCH-Sim | Cooja | Durum | Gerekçe |
|---|---|---|---|---|---|---|
| 1 | **6TiSCH Minimal** | native | native | native | **bağlı, v3 ile birebir aynı sonuç** `[VERIFIED]` | Tek paylaşımlı hücre; tıkanma/çöküş eşiği için alt sınır. |
| 2 | **Orchestra RB (rpl_ns)** | **port** (`benchmark/submissions/orchestra/sixtisch_orchestra_port.py`) | native | native | **bağlı, 3 simülatörde çalışıyor** `[VERIFIED]` | Contiki-NG'nin varsayılan Orchestra kural seti; otonom çizelgelemenin referansı. |
| 3 | Orchestra SB (rpl_storing, gönderici tabanlı) | port gerekli | native | native (`MAKE_WITH_STORING_ROUTING=1` → RPL Classic) | önerilen | Aynı çatıda gönderici ve alıcı tabanlı yaklaşımları karşılaştırır. Storing yönlendirme gerektirdiği için rota modu senaryoya bağlı. |
| 4 | Orchestra link-based (ALICE'den esinlenen) | port gerekli | native | native (`MAKE_WITH_LINK_BASED_ORCHESTRA=1`) | önerilen | Bağlantı tabanlı hash ile çarpışma azaltımını ölçer. Tam ALICE (ASFN döndürmeli) hiçbir simülatörde yok. |
| 5 | MSF (RFC 9033) | native | port gerekli (6P yok, büyük iş) | port gerekli (`sixtop_sf_t` sürücüsü olarak) | önerilen, en maliyetli | 6TiSCH'in standart dağıtık SF'si. Platformun 6P'li kategoriyi kapsaması için gerekli. |

Port maliyeti yüksek bulunursa 5. sıra için yedek önerim `[PROPOSED]` şu: **düğüm kimliğine bağlı statik özel çizelge** (Contiki `examples/6tisch/custom-schedule` ve TSCH-Sim `LeafAndForwarder` desenleri). Bu çizelge üç simülatöre de kolayca taşınır.

## 3. 6TiSCH için Orchestra portu: tasarım ve doğrulama

- MSF'nin otonom hücreleri, Orchestra'nın alıcı tabanlı unicast kuralıyla aynı mantıkta çalışır `[VERIFIED]`. Düğüm kendi hash slotunda RX dinler (`sf.py:438-449`); kuyrukta paket varken alıcının hash slotunda TX|SHARED hücresi açar (`tsch.py:453-491`).
- Port, `SchedulingFunctionMSF`'i alt sınıflayarak 6P'yi, adaptasyonu ve housekeeping'i kapatır. Slotframe 1'in uzunluğu 17'dir. Slotframe 0 (Minimal hücre, uzunluk 31) `default_common` rolünü üstlenir. Simülatör koduna dokunulmaz: sınıf, çalışma anında `SimEngine.Mote.sf` modülüne kaydedilir (`benchmark/adapters/sixtisch_launcher.py`).
- Doğrulama `[VERIFIED]` (R1_light, seed 3001): slotframe 1'e 1883 `add_cell` yapıldı, 6P mesajı 0. Contiki ve TSCH-Sim loglarında Orchestra kuralları 397/17/31 boyutlarıyla başlatıldı.
- Bilinen sapmalar `submission.json` içinde beyan edildi (EB slotframe'i yok, SAX hash, hücreler talep üzerine açılıyor, slot önceliği farklı) ve leaderboard'da gösteriliyor.
