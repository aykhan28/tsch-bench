# Upstream hata raporu: doğrulama raporu (`v1.3-upstream-bug-report`)

Konu: Contiki-NG Orchestra `rpl_ns` kuralında kuyruk tıkanması. Bulgu ilk kez `docs/GENERALIZATION_RESULTS.md` §4'te raporlandı.

Ortam: Contiki-NG `0c5e78b9`, Cooja `fabff3ee` (`docs/VERSIONS.md`). Tarih: 2026-12-11.

## Özet

| Deney | Yamasız | Fix A | Fix B | Fix C | Fix A+C (önerilen yama) |
|---|---|---|---|---|---|
| Minimal (3 düğüm), probing 10 s, 5 seed | **5/5 FAIL** | 0/5 | 0/5 | 0/5 | 0/5 |
| Minimal, stok probing 90 s, 5 seed | **5/5 FAIL** | – | – | – | – |
| T_dense_24n, R1_light, 5 seed: çöküş | **5/5** (v1.2 koşuları) | **0/5** | **0/5** | **0/5** | **0/5** |
| tree16_v3, R1_light, 5 seed: çöküş (regresyon) | 0/5 | – | 0/5 | – | 0/5 |

Tüm değerler `[VERIFIED]`. Yamalı 30 Cooja koşusunun hiçbirinde `! add packet failed` ya da `! can't send packet` satırı yok.

## 1. Kök neden, §4'e göre düzeltilmiş hâli `[VERIFIED]`

§4'teki yorum şuydu: "kardeş o an DS6 komşu tablosunda değilse TX bağı oluşmuyor". Loglar bunun **eksik** olduğunu gösteriyor. Asıl mekanizma şu:

- **Çift bağ.** `add_uc_link()` aynı hücreye `do_remove = 0` ile iki kez bağ ekliyor: bir kez zaman kaynağı olarak, bir kez DS6 komşusu olarak.
  - T_dense_24n, seed 4001, ID:2: t = 28,6 s'de ts=3'e bir bağ eklendi (zaman kaynağı ID:3), t = 38,6 s'de aynı hücreye ikinci bağ eklendi (ID:3 DS6 komşusu oldu).
- **İkisinin birden silinmesi.** İlk RPL ebeveyni kök olunca (t = 51,1 s) `new_time_source()` → `remove_uc_link(ID:3)` → `tsch_schedule_remove_link_by_offsets()` o hücredeki **iki bağı da** siliyor. Logda iki ayrı `remove_link` satırı var.
- **Kardeş komşu olarak kalıyor.** ID:3 DS6 komşusu olmaya devam ettiği için `neighbor_updated()` bir daha çağrılmıyor ve bağ geri gelmiyor.
- **Paketler takılıyor.** Kardeşin link istatistikleri 10 dakika sonra bayatlıyor. RPL-Lite onu unicast DIO ile yoklamaya başlıyor (`get_probing_target`), bu paketler iletilemiyor ve kuyrukta birikiyor.

Satır numaraları ve kod zinciri: `GITHUB_ISSUE.md` → "Root cause".

İlgili ek bulgular `[VERIFIED]`:

- **Kuyruğun tamamen kilitlenmesi `QUEUEBUF_NUM`'a bağlı.** Komşu başına ring, `QUEUEBUF_NUM`'un bir üstteki 2'nin kuvvetine yuvarlanmış hâli. Ring en fazla bu boyutun bir eksiği kadar paket tutabiliyor.
  - `QUEUEBUF_NUM` = 10: ring 16, tek bir tıkalı komşu kuyruğu 10 tamponun hepsini alabiliyor.
  - `QUEUEBUF_NUM` = 8: ring 8. Minimal senaryoda `queue 7/8 7/8` görüldü. Düğüm tek boş tamponla çalışmayı sürdürüyor; kökün N'den aldığı oran son 15 dakikada %84–89 (76/90 ve 80/90).
- **MRHOF ile de tetikleniyor (26 Aralık düzeltmesi).** Önceki sürüm MRHOF ile tetiklenmediğini söylüyordu; bu yanlıştı. MRHOF ile reproducer 5 tohumun 5'inde kalıyor, ebeveyn değişimi yalnızca daha geç oluyor (717–1064 s) ve ilk kuyruk hatası 1414–1748 s'de. OF0, değişimi hareketten hemen sonra almak için kullanılıyor.

## 2. Minimal reproducer (Adım 1) `[VERIFIED]`

Dosyalar: `reproducer/` (README orada).

- **Kurulum:** 3 düğüm. N önce yalnızca S'yi duyuyor. N, S'yi ilk RPL ebeveyni olarak seçtikten 30 s sonra betik onu köke yakın bir konuma taşıyor.
- **Neden hareketlilik?** Statik 3 düğümde "TSCH'ye kardeş üzerinden katıl, ilk RPL ebeveyni olarak kökü seç" sırası seed'e bağlı. Taşıma bu sırayı deterministik hâle getiriyor ve mekanizmanın kendisini değiştirmiyor.
  - İlk sürümde taşıma sabit t = 120 s'deydi. Seed 1'de N o ana kadar henüz ağa katılmamıştı. Taşıma bu yüzden olay tetiklemeli yapıldı.
- **Koşu süresi:** Simülasyonda 60 dk. Duvar saatiyle tek başına yaklaşık 11 s, 5 koşu paralel çalışırken 22–29 s.

| Değişken | Seed 1–5 sonucu | İlk kuyruk hatası [s] | Kök RX / N TX (toplam) | Kök RX / N TX (son 15 dk) |
|---|---|---|---|---|
| Yamasız, `REPRO_FAST=1` | 5/5 FAIL (exit 1) | 810,0–1156,6 | 74–175 / 178–338 | 0–30 / 0–90 |
| Yamasız, `REPRO_FAST=0` | 5/5 FAIL | 1463,7–1923,8 | 175–242 / 206–335 | 0–31 / 0–90 |
| Fix A | 5/5 PASS | – | %100 | %100 |
| Fix B | 5/5 PASS | – | %100 | %100 |
| Fix C | 5/5 PASS | – | %100 | %100 |
| Fix A+C | 5/5 PASS | – | 328–354 / 328–354 | 89–91 / 89–91 |

Notlar:

- Bazı seed'lerde "son 15 dk" satırında N TX = 0. N, DAO'ları gönderemeyince `local repair` yaptı ve "Not reachable" durumuna düştü; uygulama da bu durumda gönderim yapmıyor.
- Seed 1 için yapılan mekanizma kontrolü (ebeveyn değişiminden sonra S'ye giden unicast paketler):
  - A ve B: ebeveyn değişiminde iki `remove_link` satırı hâlâ görülüyor, ama S'ye giden 5 paketin 5'i de iletiliyor. Paketler artık ortak hücreden çıkıyor.
  - C ve A+C: hiç `remove_link` yok; 5 paketin 5'i iletiliyor.
- Ham özetler: `data/minimal_runs.txt`. Yamasız seed 1 log kesiti: `logs/minimal_seed1_unpatched_excerpt.txt`.
- README'deki in-tree talimatlar (`examples/` altına kopyala ve göreli yollarla çalıştır) iki kez denendi: yamasız seed 1 FAIL, yamalı seed 1 PASS. İki denemeden sonra da kopya silindi.

## 3. Yama doğrulaması (Adım 2) `[VERIFIED]`

**Yöntem: overlay.**

- Her aday, `orchestra-rule-unicast-per-neighbor-rpl-ns.c`'nin yamalı bir kopyası olarak koşu başına ayrılan firmware dizinine konuldu.
- Contiki-NG `Makefile.include` içinde `SOURCEDIRS = . ...` tanımlı; proje dizini önce arandığı için yerel kopya modüldeki dosyanın yerine derleniyor.
- Bunu iki yoldan doğruladım: (i) `.deps/*.d` dosyası yamalı koşularda yerel dosyayı, yamasız koşuda `repos/contiki-ng/os/services/orchestra/...` dosyasını gösteriyor; (ii) yamalı `.o` dosyasında `has_tx_link_to` sembolü var.
- Böylece `repos/contiki-ng` koşular boyunca hiç değiştirilmedi ve adaylar paralel koşabildi.
- Son yama ayrıca `git apply` ile depoya uygulandı, reproducer derlenip koşuldu (PASS), ardından `git checkout -- .` ile geri alındı. `git status`: temiz.

**Benchmark koşuları.** T_dense_24n ve tree16_v3 koşuları benchmark'ın Cooja adaptörüyle yapıldı (`benchmark/adapters/cooja.py`, `files` overlay alanı). KPI'lar ve çöküş kuralı ilgili senaryo JSON'undan alındı (PDR_net < 0,95 ya da gecikme > 10 s). Koşu çıktıları `benchmark/results/` dizinine **yazılmadı**: ham dizinler geçici scratchpad'de kaldı, özetler `data/*.jsonl` dosyalarında.

| Senaryo / değişken | n | Çöküş | PDR_net medyan (min) | Gecikme medyan [s] | DC medyan | Kontrol hızı medyan |
|---|---|---|---|---|---|---|
| dense, yamasız (v1.2) | 5 | **5/5** | 0,822 (0,680) | 0,239 | %2,76 | 4,71 |
| dense, Fix A | 5 | 0/5 | 1,000 (1,000) | 0,240 | %2,76 | 4,60 |
| dense, Fix B | 5 | 0/5 | 1,000 (1,000) | **0,263** | %2,76 | 4,61 |
| dense, Fix C | 5 | 0/5 | 1,000 (1,000) | 0,241 | %2,76 | 4,61 |
| dense, Fix A+C | 5 | 0/5 | 1,000 (1,000) | 0,241 | %2,76 | 4,61 |
| tree16, yamasız (v1.0) | 5 | 0/5 | 1,000 | 0,315 | %2,76 | 4,54 |
| tree16, Fix A+C | 5 | 0/5 | 1,000 | 0,315 | %2,76 | 4,54 |
| tree16, Fix B | 5 | 0/5 | 1,000 | 0,318 | %2,76 | 4,53 |

**Yan etkiler:**

- **Fix A+C:** Hatanın tetiklenmediği tree16'da seed başına gecikmeler yamasız koşularla **birebir aynı** (0,303 / 0,330 / 0,315 / 0,309 / 0,316). Yama, sağlıklı yolda davranışı değiştirmiyor. Dense'te gecikme, DC ve kontrol hızı Fix A ve Fix C ile aynı düzeyde.
- **Fix B:** Ebeveyn dışına giden tüm unicast trafik (çocuklar dahil, kökün aşağı yön trafiği de) paylaşımlı hücreye kayıyor. Dense'te medyan gecikme yaklaşık 23 ms arttı (0,263'e karşı 0,240). tree16'da seed başına gecikmeler değişti (0,301–0,335). Dense'te PDR_net ve DC değişmedi, ama aşağı yön trafiğin yoğun olduğu senaryolarda paylaşımlı hücrede çakışma riski taşıyor `[HYPOTHESIS]`. Bu yüzden upstream'e önerilmedi.
- **Fix A tek başına** yeterli. Kökteki çift bağ / toplu silme sorununu ise C kapatıyor. A ayrıca hash çakışması ve diğer bağ silme yollarına karşı da bir güvence. Önerilen yama ikisini birleştiriyor.
- **Sınırlar:**
  - Yalnızca R1_light ve hücre başına n = 5. Jeffreys %95 aralığı, 0/5 için [0; 0,38].
  - R3_heavy ve T_small_10n / T_deep_20n yamayla koşulmadı `[OPEN]`.

## 4. Dosyalar

| Dosya | İçerik |
|---|---|
| `GITHUB_ISSUE.md` | İngilizce upstream issue metni (ilk satır başlık, gövde 3. satırdan başlıyor) |
| `PR_DESCRIPTION.md`, `PR_COMMIT_MSG.txt` | PR açıklaması (`ISSUE_NUMBER` yer tutucusu) ve commit mesajı |
| `fix_orchestra_rpl_ns.patch` | Önerilen yama (Fix A+C; `git apply --check` temiz, +26/−3) |
| `patches/ablation_fix{A,B,C}_*.patch` | Ablasyon yamaları |
| `reproducer/` | Minimal Cooja reproducer (`.csc`, `project-conf.h`, `Makefile`, rpl-udp kaynakları, README) |
| `logs/` | Yamasız log kesitleri (minimal seed 1; dense seed 4001 ID:2) |
| `data/` | Minimal koşu özetleri, dense ve tree16 KPI kayıtları (jsonl) |
| `scripts/` | `run_repro.sh` (minimal koşucu, overlay destekli), `dense_fix.py` (adaptör tabanlı dense/tree16 koşucusu). Çalışma alanı yolunu betiğin konumundan türetiyorlar. `dense_fix.py`, overlay ve çıktı kökünü `OVERLAY_ROOT` ortam değişkeninden alıyor (varsayılan `/tmp/tsch_overlay`). |

## 5. Upstream öncesi kontroller (2026-12-11) `[VERIFIED]`

- **Güncel upstream:** `origin/develop` @ `b6492b297` (2026-12-09), pinimizden 14 commit ileride. Aradaki commit'ler Orchestra, TSCH, RPL-Lite, `uip-ds6-nbr` veya link-stats dosyalarına dokunmuyor.
  - Temiz bir `git archive` kopyasında reproducer'ı 5 seed ile yeniden koştum: yamasız 5/5 FAIL, yamalı 5/5 PASS. Sayılar pin üzerindeki koşularla birebir aynı.
- **`git apply --check --whitespace=error`:** Pin üzerinde de, `origin/develop` üzerinde de uyarısız uygulanıyor.
- **Derleme:** Yamalı `examples/6tisch/simple-node` (`MAKE_WITH_ORCHESTRA=1 WERROR=1`) `cooja`, `zoul` ve `nrf52840` hedeflerinde 0 uyarıyla derleniyor. Ardından depo `git checkout -- .` ile geri alındı.
- **Kod stili** (`doc/project/Code-style.md`, mevcut dosya stili):
  - 2 boşluk girinti, tab yok.
  - Yalnızca `/* */` yorumlar. Contiki-NG örnek dosyası `//` kullanmıyor.
  - `if(` ve `while(` parantezden önce boşluksuz.
  - Yeni fonksiyon `static`, adı küçük harf ve alt çizgiyle.
  - Ayırıcı yorum satırları mevcut dosyadakiyle aynı.
  - Dosyadaki 100 karakteri aşan tek satır (67) yamadan önce de vardı.
  - Uncrustify bu makinede kurulu değil. `tools/code-style/uncrustify-check-style.sh` **çalıştırılmadı** `[OPEN]`. Upstream CI'da stil kontrolü yapan bir iş akışı yok (`.github/workflows` içinde uncrustify geçmiyor).
- **Issue şablonu:** `contiki-ng/contiki-ng` deposunda da, organizasyon düzeyindeki `.github` deposunda da issue şablonu yok (GitHub API, 2026-12-11). `GITHUB_ISSUE.md` bu yüzden standart başlıklarla yapılandırıldı: Bug description, Environment / version, Steps to reproduce, Expected behavior, Observed behavior, Root cause, Proposed fix.
  - Reproducer dosyaları issue'ya gist bağlantısıyla eklenecek (`GIST_URL` yer tutucusu). Yama issue'da `<details>` bloğu içinde de veriliyor.
- **Hedef dal:** `CONTRIBUTING`'e göre hata düzeltmeleri, aktif bir `release-X.Y` dalı varsa oraya gidiyor. `release-5.2` Ağustos 2026'da `master`'a birleştirilmiş, yani aktif değil. Hedef: `develop`.
- **Reproducer temizliği:** `/home`, kullanıcı adı, scratchpad ya da `/tmp` yolu yok. Yollar yalnızca `[CONFIG_DIR]` ve `CONTIKI ?= ../..`. `udp-client.c` / `udp-server.c` upstream `examples/rpl-udp` ile bayt bayt aynı. Satır sonları LF.
- `docs/GENERALIZATION_RESULTS.md` §4 bu rapordaki kök nedene göre güncellendi, §7 ise durum notuyla güncellendi.
