# Çoklu Topoloji ve Ölçeklenebilirlik Genelleme Deneyi (`v1.2-generalization-suite`)

> **v1.5 notu (2026-12-28):** Bu belgedeki sayılar v1 çöküş kuralıyla (PDR_net < 0,95 veya gecikme > 10 s) ve yamasız TSCH-Sim ile hesaplandı. v1.5'ten itibaren site ve `LEADERBOARD.md` yeni kuralı (oluşmadı / sunulan yüke göre PDR < 0,90 / gecikme > 10 s) ve zamanlayıcı yaması uygulanmış TSCH-Sim'i kullanıyor. "Dedicated static" artık "Static collision-free schedule (control reference)" adıyla sıralanmayan bir kontrol referansı. Güncel sayılar ve neyin değiştiği: [`METRIC_REVISION_V1_5.md`](METRIC_REVISION_V1_5.md). **v1.6 notu (2026-12-28):** Sıfır atışlı M2 bölümü (G-5–G-7) artık v2 kuralıyla yeniden eğitilmiş modeli kullanıyor; güncel değerler (ör. CSPA_healthy 0,90 → 0,87) [`METRIC_REVISION_V1_6.md`](METRIC_REVISION_V1_6.md) içinde. Şekil 8 de v2 modeliyle yeniden üretildi. **v2-integration notu (2026-12-29):** TSCH-Sim artık upstream `2fe2cea`'da (PR #39). Bu, yalnızca TSCH-Sim'in Minimal CSCS değerlerini değiştiriyor (ör. T_small_10n R3_heavy tree16 referansı 0,42 → 0,03); M2 ve sıfır atışlı sonuçlar aynı. Ayrıntı: [`TSCHSIM_PR39.md`](TSCHSIM_PR39.md).

Tarih: 2026-12-11. Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak kullanılır.

**Hakem itirazı:** "Tek bir 16 düğümlü topoloji üzerinde eğitildiniz. Farklı ağ boyutlarında ve topoloji geometrilerinde sıralama ve kalibrasyon genelleniyor mu?"

**Kapsam:**
- **Yeni koşular:** 3 topoloji × 3 çizelgeleyici × 2 rejim × 5 seed × 3 simülatör = **270 koşu**. Hepsi `exit 0` ile bitti, KPI eksiği yok. Aynı anda en fazla 6 Cooja JVM'i çalıştı.
- **Referans:** tree16_v3 sonuçları v1.0'dan alındı (10 seed). Yeniden koşturulmadı.

**Betikler** (hepsi `benchmark/scenarios/generalization/` altında):
- `layouts.py`: koordinatlar.
- `gen_topologies.py`: 3 simülatör için materyalizasyon ve `dedicated_static` çizelgesi.
- `check_connectivity.py`: 1-seed bağlantı kontrolü.
- `analyze_generalization.py`: analiz.

**Çıktılar:**
- `benchmark/results/generalization/{generalization.json, tables.md, connectivity_R1_light_4001.json}`
- `benchmark/results/<topoloji>/<çizelgeleyici>/{runs.jsonl, scores.json}`
- `docs/figures/fig8_multi_topology_generalization.png` (300 DPI)

**Etiketler:** Bütün sayılar bu çıktılardan birebir alındı ve `[VERIFIED]` olarak işaretlendi. Yorumlar `[HYPOTHESIS]`, tasarım kararları `[PROPOSED]` etiketi taşır.

## Özet

| Soru | Sonuç |
|---|---|
| Sıralama korunuyor mu? | **Büyük ölçüde evet.** `[VERIFIED]` Dedicated static 6/6 hücrede 1. sırada. Üç çizelgeleyicinin sırası 4/6 hücrede tree16 ile aynı. Kalan 2 hücre (T_dense_24n, R1 ve R3) beraberlik: Orchestra RB ve Minimal ikisi de 5/5 çöktüğü için resmi anahtar eşit (#2 = #2), Kendall τ-b = 0,82. Bu iki hücrede **ters sıralama yok**. |
| CSCS korunuyor mu? | **Çöküş olmayan hücrelerde evet, çöküş olan hücrelerde hayır.** `[VERIFIED]` Dedicated static ve Orchestra RB'nin CSCS'i, tek istisna dışında tree16'dakinden en çok ±0,04 farklı. İstisna, Orchestra'nın T_dense_24n'deki değeri: Cooja'da 5/5 çöküş olduğu için CSCS 0,00. Minimal'in CSCS'i çöküş uyumuna bağlı olduğundan büyük ölçüde değişiyor. Bütün çiftlerde Spearman 0,57 (n = 36). |
| M2 hiç yeniden eğitilmeden yeni topolojilere aktarılıyor mu? | **Sağlıklı modda büyük ölçüde evet.** `[VERIFIED]` CSPA_healthy **0,90** (sırasıyla 0,88 / 1,00 / 0,90), naif aktarım 0,18. Medyan hatası: PDR yaklaşık %0, gecikme %19, kontrol %10. **Görev döngüsünde (DC) aktarılmıyor:** medyan hatası %71, naif aktarımda %46. |
| Çöküş bileşeni (V4-C1) aktarılıyor mu? | **Hayır.** `[VERIFIED]` 18 hücrenin 17'sinde c eğitim aralığının dışında. \|P̂ − p\| = 0,13. En önemli kaçırma: T_dense_24n'de Orchestra RB'nin Cooja'daki 5/5 çöküşü (P̂ = 0,29–0,34). Kaynak simülatörlerde bu çöküş hiç görülmüyor. |
| Yeni bir bulgu var mı? | **Evet.** `[VERIFIED]` Contiki-NG'deki Orchestra `rpl_ns` kuralı, yoğun halka geometrisinde kuyruk tıkanmasıyla çöküyor (§4). 6TiSCH portu ve TSCH-Sim bunu yeniden üretmiyor. |

## 1. Topolojiler (Adım 1)

### 1.1 Tasarım `[PROPOSED]`

- **Senaryodan aynen alınanlar:** radyo modeli (UDGM, iletişim 50 m, girişim 100 m, iletişim PDR'si 1), MAC ve RPL ayarları, trafik periyotları (R1_light 60 s, R3_heavy 30 s), slotframe 29, 30 dk koşu ve 10 dk warm-up, Contiki firmware'i. Firmware dosyaları tree16_v3 ile bayt bayt aynı.
- **Değişen tek şey** düğüm sayısı ve koordinatlar.
- **Seed'ler:** 4001–4005. tree16_v3'ün 3001–3010 bloğundan bağımsız.
- **Senaryo kimlikleri:** Şema yalnızca küçük harfe izin verdiği için `t_small_10n`, `t_dense_24n`, `t_deep_20n` kullanıldı.
- **Tek ebeveyn koşulu:** Her düğümün köke doğru tek bir min-hop ebeveyni var. Bunu hem `dedicated_static` çizelge üreteci istiyor, hem de RPL'in statik ağaçla aynı ağacı kurmasını sağlıyor.

| Topoloji | N | Derinlik dağılımı (hop: düğüm) | Ortalama hop | Kök derecesi | Ort. iletişim / girişim derecesi | ρ_minimal R1 / R3 |
|---|---|---|---|---|---|---|
| tree16_v3 (referans) | 16 | 1:2, 2:6, 3:6, 4:1 | 2.40 | 2 | — | 0.174 / 0.348 |
| **T_small_10n** — 3 kol, seyrek | 10 | 1:3, 2:4, 3:2 | 1.89 | 3 | 1.8 / 4.2 | 0.082 / 0.164 |
| **T_dense_24n** — kökte 40 m'lik 8 düğümlü halka + radyal kollar | 24 | 1:8, 2:8, 3:5, 4:2 | 2.04 | 8 | 2.6 / 10.7 | 0.227 / 0.454 |
| **T_deep_20n** — 6 ve 5 hop'luk iki zincir + yan düğümler | 20 | 1:2, 2:3, 3:4, 4:4, 5:4, 6:2 | 3.58 | 2 | 1.9 / 4.9 | 0.329 / 0.657 |

### 1.2 Üç simülatörde birebir eşleşme `[VERIFIED]`

- **Koordinatlar:** Cooja `.csc` dosyalarındaki `<pos>`, TSCH-Sim'deki `POSITIONS` ve 6TiSCH topoloji dosyası, üç topolojide de düğüm düğüm aynı.
- **Kimlikler:** Cooja ID'leri 1..N. 6TiSCH ID'si = Cooja ID'si − 1.
- **6TiSCH K7 bağlantı matrisi:** Aynı bağlantı listesinden yazıldı. Satır sayıları 42 / 256 / 98; topoloji dosyasıyla aynı.
- **Bağlı DAG:** Üç topolojide de bütün düğümler köke bağlı. Hiçbir düğümde birden fazla min-hop ebeveyn adayı yok (`gen_topologies.py` ve `gen_schedule.py` bunu kontrol ediyor).

### 1.3 1-seed çalışma kontrolü (R1_light, seed 4001; 27 koşu) `[VERIFIED]`

- **Koşular:** 27/27 koşu `exit 0` ile bitti ve hepsinde KPI var.
- **Her düğüm köke paket ulaştırdı mı?** (`check_connectivity.py`, ölçüm penceresinde en az bir paket)
  - Dedicated static ve Orchestra RB'de 3 simülatörde ve 3 topolojide **evet** (18/18 koşu).
  - 6TiSCH Minimal T_dense_24n ve T_deep_20n'de 2–10 düğüm sessiz kaldı. Bu bir topoloji hatası değil, tek paylaşımlı hücredeki tıkanmanın sonucu. Aynı topolojide çekişmesiz çizelgeleyicilerle bütün düğümler paket ulaştırıyor.
- **`dedicated_static` hücre kullanımı** (`verify_cells.py`): small ve deep'te 3 simülatörde %100. dense'te 6TiSCH %100, TSCH-Sim %94,6, Cooja %93,8. Kalan payın sebebi aşağıda.
- **Çizelge sınırı** `[VERIFIED]`: T_dense_24n'de half-duplex kök, 23 uplink akışı için 28 slotun 23'ünü kullanıyor. Bu yüzden köke ait 8 downlink hücresinin 5'i sığmıyor.
  - Bu bağlantılar paylaşımlı hücreyi kullanıyor (`schedule_t_dense_24n.json`: `down_on_shared_cell`).
  - Üretece bu yedek yol eklendi. tree16_v3 çizelgesinin değişmediği `cmp` ile doğrulandı.
  - Sapma `benchmark/submissions/dedicated_static/submission.json` içinde beyan edildi.
- **Gözlem** `[VERIFIED]`: 6TiSCH'te katılım süresi derinlikle uzuyor. Son düğümün ebeveyn edindiği an:

| Simülatör | small | dense | deep |
|---|---|---|---|
| 6TiSCH | 556–591 s | 767–851 s | ≈1140 s |
| TSCH-Sim | 110–420 s (tüm topolojiler) | | |
| Cooja | 163–436 s (tüm topolojiler) | | |

  Bu nedenle 6TiSCH'te T_deep_20n ölçüm penceresinin ilk ~9 dakikası katılım sürecine denk geliyor. Warm-up, kullanıcının belirttiği gibi 10 dk'da sabit tutuldu.

## 2. Sıralama ve çöküş (Adım 3.1)

### Tablo G-1 — Resmi sıra (yalnızca Cooja) ve Cooja çöküş oranı k/n [Jeffreys %95 GA]

| Profil | Çizelgeleyici | tree16_v3 | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Dedicated static | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] |
| R1_light | Orchestra RB (`rpl_ns`) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | **#2 · 5/5** [0.62, 1.00] | #2 · 0/5 [0.00, 0.38] |
| R1_light | 6TiSCH Minimal | #3 · 2/10 [0.04, 0.50] | #3 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #3 · 3/5 [0.21, 0.91] |
| R3_heavy | Dedicated static | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] |
| R3_heavy | Orchestra RB (`rpl_ns`) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | **#2 · 5/5** [0.62, 1.00] | #2 · 0/5 [0.00, 0.38] |
| R3_heavy | 6TiSCH Minimal | #3 · 8/10 [0.50, 0.96] | #3 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #3 · 5/5 [0.62, 1.00] |

### Tablo G-2 — Cooja sağlıklı mod medyanları (PDR_net · gecikme [s] · DC [%]) ve çöküş modu medyanları

| Profil | Çizelgeleyici | tree16_v3 | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1 | Dedicated static | 1.000 · 0.15 · 3.49 | 1.000 · 0.15 · 2.96 | 1.000 · 0.15 · 2.87 | 1.000 · 0.14 · 4.72 |
| R1 | Orchestra RB | 1.000 · 0.32 · 2.76 | 1.000 · 0.23 · 2.75 | çöküş modu: PDR_net 0.822 · 0.24 s | 1.000 · 0.50 · 2.76 |
| R1 | Minimal | 1.000 · 1.93 · 0.99 | 1.000 · 0.88 · 1.00 | çöküş: 0.803 · 16.7 s | 0.971 · 5.65 · 2.10 (çöküş: 0.636 · 23.8 s) |
| R3 | Dedicated static | 1.000 · 0.14 · 3.50 | 1.000 · 0.15 · 2.97 | 1.000 · 0.16 · 2.88 | 1.000 · 0.14 · 4.73 |
| R3 | Orchestra RB | 1.000 · 0.35 · 2.77 | 1.000 · 0.24 · 2.76 | çöküş: 0.852 · 0.29 s | 1.000 · 0.53 · 2.78 |
| R3 | Minimal | 0.993 · 1.36 · 18.95 | 1.000 · 1.54 · 0.99 | çöküş: 0.783 · 22.3 s | çöküş: 0.842 · 25.6 s |

### Tablo G-3 — tree16_v3 sırasıyla tutarlılık

| Topoloji | R1_light | R3_heavy |
|---|---|---|
| T_small_10n | aynı sıra, τ-b = 1,00 | aynı sıra, τ-b = 1,00 |
| T_dense_24n | **beraberlik** (Orchestra #2 = Minimal #2), τ-b = 0,82 | **beraberlik**, τ-b = 0,82 |
| T_deep_20n | aynı sıra, τ-b = 1,00 | aynı sıra, τ-b = 1,00 |

### 2.1 Bulgular — sıralama

1. `[VERIFIED]` **Dedicated static her topolojide ve her rejimde 1. sırada.** Çöküş 0/5. Sağlıklı modda gecikme 0,14–0,16 s ve topolojiden bağımsız. Bunun nedeni, her akışın yolunun tek slotframe içinde artan slotlarla çizelgelenmesi.
2. `[VERIFIED]` **Sıralama ters dönmüyor.** Hiçbir hücrede tree16'da altta olan bir çizelgeleyici üstte olana geçmiyor. Tek fark T_dense_24n'deki beraberlik.
   - Resmi olmayan modlar, beklenen değerlere (E[·]) bakarak bu beraberliği tree16 ile aynı yönde bozuyor. Örneğin dengeli Pareto modunda Orchestra 67–73 puan, Minimal 0 puan alıyor. Sebebi, Orchestra'nın çöküş modunun çok daha hafif olması: gecikme 0,24 s'ye karşı 16,7 s.
3. `[VERIFIED]` **Minimal'in çöküş oranı topolojiye çok duyarlı.**
   - T_small_10n'de 0/5 ve 0/5, çünkü ρ = 0,08–0,16; tree16'da ρ = 0,17–0,35.
   - T_dense_24n'de 5/5 ve 5/5.
   - T_deep_20n'de 3/5 ve 5/5.
   - **Yorum** `[HYPOTHESIS]`: Çöküşü belirleyen, tek paylaşımlı hücrenin yükü ρ = (N−1)·h̄·L·t_slot/T ve köke yakın düğümlerin yoğunluğu. Düğüm sayısının tek başına etkisi bundan daha zayıf.

## 3. CSCS tutarlılığı (Adım 3.1)

### Tablo G-4 — CSCS (tree16_v3 → yeni topoloji)

| Topoloji | Profil | Çizelgeleyici | 6TiSCH | TSCH-Sim |
|---|---|---|---|---|
| T_small_10n | R1 | Dedicated static | 0.73 → 0.73 | 0.90 → 0.89 |
| T_small_10n | R1 | Orchestra RB | 0.63 → 0.64 | 0.88 → 0.91 |
| T_small_10n | R1 | Minimal | 0.30 → 0.65 | 0.47 → 0.90 |
| T_small_10n | R3 | Dedicated static | 0.73 → 0.73 | 0.87 → 0.87 |
| T_small_10n | R3 | Orchestra RB | 0.64 → 0.66 | 0.83 → 0.85 |
| T_small_10n | R3 | Minimal | 0.01 → 0.48 | 0.01 → 0.86 |
| T_dense_24n | R1 | Dedicated static | 0.73 → 0.73 | 0.90 → 0.89 |
| T_dense_24n | R1 | Orchestra RB | 0.63 → **0.00** | 0.88 → **0.00** |
| T_dense_24n | R1 | Minimal | 0.30 → 0.47 | 0.47 → 0.62 |
| T_dense_24n | R3 | Dedicated static | 0.73 → 0.74 | 0.87 → 0.86 |
| T_dense_24n | R3 | Orchestra RB | 0.64 → **0.00** | 0.83 → **0.00** |
| T_dense_24n | R3 | Minimal | 0.01 → 0.46 | 0.01 → 0.54 |
| T_deep_20n | R1 | Dedicated static | 0.73 → 0.69 | 0.90 → 0.90 |
| T_deep_20n | R1 | Orchestra RB | 0.63 → 0.65 | 0.88 → 0.87 |
| T_deep_20n | R1 | Minimal | 0.30 → 0.07 | 0.47 → 0.10 |
| T_deep_20n | R3 | Dedicated static | 0.73 → 0.70 | 0.87 → 0.86 |
| T_deep_20n | R3 | Orchestra RB | 0.64 → 0.66 | 0.83 → 0.79 |
| T_deep_20n | R3 | Minimal | 0.01 → 0.35 | 0.01 → 0.51 |

90 % bootstrap GA'ları `benchmark/results/generalization/tables.md` içinde. Özet istatistikler `[VERIFIED]`:
- Spearman(tree16, yeni) = 0,57, n = 36.
- Ortalama |Δ| = 0,224; ortalama Δ = +0,017.
- Hücre içi (topoloji × profil × simülatör) en yüksek CSCS'li çizelgeleyici 11/12 hücrede aynı, en düşük CSCS'li 5/12 hücrede aynı.

### 3.1 Bulgular — CSCS

1. `[VERIFIED]` **Çöküş olmayan hücrelerde CSCS bir çizelgeleyici özelliği gibi davranıyor.**
   - Dedicated static'in CSCS'i 3 topolojide de 6TiSCH için 0,69–0,74, TSCH-Sim için 0,86–0,90. Bu değerler tree16'daki 0,73 ve 0,87–0,90 ile aynı aralıkta.
   - Orchestra RB'de de (dense hariç) tablo aynı: 6TiSCH 0,64–0,66, TSCH-Sim 0,79–0,91.
   - Yani "hangi kaynak simülatör bu çizelgeleyici için ne kadar güvenilir?" sorusunun cevabı topolojiye bağlı değil.
2. `[VERIFIED]` **Çöküş olan hücrelerde CSCS, kaynakların çöküşü görüp görmediğine bağlı.** Minimal için CSCS, tree16'da 0,01–0,47 iken yeni topolojilerde 0,07–0,90 arasında değişiyor. Dense'teki Orchestra RB'de ise kaynaklarda çöküş 0/5, Cooja'da 5/5; bu yüzden CSCS 0,00.

## 4. Yeni bulgu — T_dense_24n'de Orchestra RB'nin Cooja'daki çöküşü

- **Belirti** `[VERIFIED]`:
  - Cooja'da 10/10 koşu çöküyor. PDR_net 0,68–0,92 aralığında (medyan 0,82 / 0,85), gecikme ise normal (0,22–0,32 s).
  - Kayıplar, halkadaki 2–4 derinlik-1 düğümünden başlayıp o düğümlerin kollarının tamamına yayılıyor. Seed 4001'de bu düğümler ID 2 ve 6: 0° ve 180° kolları.
  - Aynı topolojide 6TiSCH portunda çöküş 0/10, PDR_net ≥ 0,993. TSCH-Sim'de 0/10, PDR_net ≥ 0,955.
- **Mekanizma (log)** `[VERIFIED]`:
  - Kaynak: agy analizi, `docs/tmp/gen_dense_orchestra_loss_20261211.md`. Sayımları `grep -c` ile ayrıca tekrarladım.
  - Kayıplı düğümler, halkadaki kardeşlerine (ör. ID 2 → ID 3) RPL unicast paketleri kuyruğa ekliyor. Bu paketler hiç gönderilmiyor (iletilen 0) ve kuyrukta kalıyor.
  - Böylece düğümün 10 paketlik global TSCH kuyruğu doluyor: `queue 0/16 10/10`.
  - Ardından köke giden uygulama paketleri kuyruğa giremiyor. Seed 4001, ID 2'de 35 kez `! can't send packet`, 66 kez `! add packet failed`, RPL'e `status 6` dönüyor.
  - Kök tarafında hiç hata yok. Hava arayüzünde max-retry'dan düşen paket de yok.
  - Bu durum T_dense_24n'deki Orchestra Cooja koşularının **10/10'unda** görülüyor. tree16_v3 (30 koşu), T_small_10n ve T_deep_20n'de (10'ar koşu) Orchestra Cooja koşularının **hiçbirinde** görülmüyor.
- **Mekanizma (kod)** `[VERIFIED]`:
  - Kaynak: `docs/upstream_bug_report/VALIDATION_REPORT.md` §1. Kod yolu satır satır okundu, loglarla eşleştirildi ve 3 düğümlü minimal reproducer ile ayrıca doğrulandı (yamasız 5/5 FAIL). Bu madde v1.2'deki "kardeş DS6 tablosunda değil" hipotezinin yerini alıyor; o hipotez yanlıştı.
  - **Çift bağ:** `add_uc_link()` (`orchestra-rule-unicast-per-neighbor-rpl-ns.c:73-87`) TX|SHARED bağını `do_remove = 0` ile ekliyor. Kardeş hem zaman kaynağı (`new_time_source()`, satır 139) hem DS6 komşusu (`neighbor_updated()`, satır 100-107) olduğu için aynı hücreye iki bağ kuruluyor.
    - Seed 4001, ID 2: t = 28,6 s ve 38,6 s'de ts=3'e iki ayrı `add_link sf=1 opt=Tx|Sh` satırı var.
  - **İkisinin birden silinmesi:** İlk RPL ebeveyni kök olunca (t = 51,1 s) `new_time_source()` → `remove_uc_link(ID 3)` (satır 138) → `tsch_schedule_remove_link_by_offsets()` (satır 94; `tsch-schedule.c:345-364`) o hücredeki **iki bağı birden** siliyor. Logda aynı zaman damgalı iki `remove_link sf=1 ... ts=3` satırı var.
  - **Bağ geri gelmiyor:** ID 3 DS6 komşusu olarak kaldığı için `neighbor_updated()` bir daha çağrılmıyor.
  - **Paketler takılıyor:** `select_packet()` (satır 109-130) TX bağı olup olmadığına bakmadan çerçeveyi sf=1 ve kardeşin slotuyla damgalıyor. `TSCH_WITH_LINK_SELECTOR` etkin olduğu için damgalı paket `default_common` hücresinden gönderilemiyor (`tsch-queue.c:434-443`).
    - Kardeşin link istatistikleri 10 dk sonra bayatlayınca (`link-stats.c:50`) RPL-Lite onu unicast DIO ile yokluyor (`rpl-timers.c:375-`). Bu paketler süresiz bekliyor ve `QUEUEBUF_NUM` havuzunu tüketiyor.
  - **Düzeltme:** `docs/upstream_bug_report/fix_orchestra_rpl_ns.patch` (`select_packet` için TX bağı kontrolü + eski zaman kaynağı hâlâ DS6 komşusuysa bağını koruma). T_dense_24n R1_light'ta çöküş 5/5 → 0/5. tree16_v3'te seed başına KPI'lar değişmedi.
- **Yorum**:
  - **Neden yalnızca bu topolojide?** `[VERIFIED]` Halka geometrisinde derinlik-1 düğümleri birbirini duyuyor. Bir düğüm TSCH'ye bir kardeşin EB'si üzerinden katılıyor (zaman kaynağı kardeş), ama ilk RPL ebeveyni olarak kökü seçiyor. Yukarıdaki zincir bu zaman kaynağı değişiminde tetikleniyor. tree16, small ve deep topolojilerinde aynı derinlikteki düğümler birbirini duymuyor, bu yüzden "kardeş üzerinden katıl, kökü ebeveyn seç" sırası oluşmuyor.
  - **Neden TSCH-Sim'de yok?** `[HYPOTHESIS]` TSCH-Sim'in `rpl_ns` kuralı her unicast slota TX|SHARED kuruyor. Bu, v1.0'da `submission.json` içinde beyan edilmiş bir sapma ve TSCH-Sim'in bu çöküşü üretmemesini açıklıyor.
  - **Neden 6TiSCH portunda yok?** `[HYPOTHESIS]` Port, TX hücresini talep üzerine açıyor.
  - **Değerlendirme:** Bu çöküş, "kaynak simülatörün bir çizelgeleyicinin çöküş riskini göremediği" durumun somut ve kaynak koduna kadar izlenmiş bir örneği. Beyan edilen port sapmalarının topolojiye bağlı sonuçları olabileceğini gösteriyor.

## 5. Sıfır-ayar (zero-shot) out-of-topology M2 testi (Adım 3.2)

### 5.1 Yöntem

- **Model** `[VERIFIED]` aynen v1.1'deki gibi kullanıldı: `benchmark/case_studies/results/translator_model.json` (M2 kalibrasyonu + V4-C1 ızgarası). Model yalnızca tree16_v3'ün 5 çizelgeleyici × 3 profil hücresiyle eğitilmişti. **Hiçbir katsayı yeniden eğitilmedi.**
- **Her yeni hücre için girdiler:**
  - 6TiSCH sağlıklı medyanı → M2 sağlıklı mod tahmini.
  - 6TiSCH V4 öznitelikleri (retx, ctrl_rate, ρ_eff, drop_rate, src_collapse) → c → P̂_collapse ve çöküş modu.
- **Ölçütler:**
  - **CSPA_healthy:** Cooja sağlıklı koşularının M2 sağlıklı mod %95 PI'ına düşme payı. Yalnızca en az bir sağlıklı Cooja koşusu olan hücrelerde (13/18) hesaplanabiliyor.
  - **CSPA_mixture:** Bütün Cooja koşularının karışım PI'ına düşme payı.
  - **Naif:** 6TiSCH koşu değerlerinin olduğu gibi Cooja dağılımı sayılması.

### Tablo G-5 — Zero-shot özet

| Topoloji | Hücre (≥1 sağlıklı) | **CSPA_healthy (M2)** | CSPA_mixture (M2 + V4-C1) | CSPA naif | \|P̂−p\| | Brier | c eğitim aralığı dışında |
|---|---|---|---|---|---|---|---|
| T_small_10n | 6 (6) | **0.88** | 0.88 | 0.25 | 0.02 | 0.000 | 6/6 |
| T_dense_24n | 6 (2) | **1.00** | 0.86 | 0.20 | 0.27 | 0.160 | 5/6 |
| T_deep_20n | 6 (5) | **0.90** | 0.94 | 0.09 | 0.10 | 0.065 | 6/6 |
| **Üçü birlikte** | 18 (13) | **0.90** | **0.89** | **0.18** | 0.13 | 0.075 | 17/18 |

### Tablo G-6 — Metrik bazında (üç topoloji birlikte)

| Metrik | Sağlıklı kapsama M2 | Karışım kapsama | Naif kapsama | Medyan hata M2 | Medyan hata naif |
|---|---|---|---|---|---|
| PDR | 0.85 | 0.93 | 0.27 | 0% | 0% |
| Gecikme | 0.96 | 0.92 | 0.28 | 19% | 14% |
| Görev döngüsü | 0.81 | 0.82 | 0.18 | **71%** | 46% |
| Kontrol | 1.00 | 0.89 | 0.00 | 10% | 475% |

Hücre bazında tahmin ve gözlem karşılaştırması `tables.md` Tablo G-7'de.

### 5.2 Bulgular — zero-shot M2

1. `[VERIFIED]` **M2'nin sağlıklı mod tahmini yeni topolojilere büyük ölçüde aktarılıyor.**
   - CSPA_healthy 0,90 (nominal 0,95), naif aktarımda 0,18.
   - tree16 içindeki LOSO değerleri v1.1'de 0,79–1,00'dı; zero-shot sonuç bu aralıkta.
   - Kontrol yükü tahmininin hatası %10. Naif aktarımda bu hata %475, çünkü 6TiSCH Cooja'nın yaklaşık 5 katı kontrol trafiği sayıyor.
2. `[VERIFIED]` **Gecikmede M2'nin medyan hatası (%19) naif aktarımdan (%14) biraz yüksek. Buna karşılık kapsamada M2 çok daha iyi: 0,96'ya karşı 0,28.**
   - **Yorum** `[HYPOTHESIS]`: b = 0,84 eğimi gecikmeyi tree16 ortalamasına doğru büzüştürüyor. Yeni topolojilerde gecikme aralığı genişliyor: deep'te Orchestra 0,50 s, Minimal 5,65 s. Bu yüzden medyan hata biraz artıyor.
3. `[VERIFIED]` **Görev döngüsünde aktarım yok.**
   - M2'nin DC eğimi 0'dan ayırt edilemiyor (v1.1, Tablo CS-5). Bu yüzden M2 her hücre için yaklaşık %3,1–3,8'lik havuzlanmış bir Cooja DC düzeyi tahmin ediyor.
   - Cooja'da Minimal'in sağlıklı DC'si %1,0, deep'teki Dedicated static'inki %4,7. Medyan hata %71.
   - Bu, v1.1'deki uyarının doğrulanması: DC çevirisi topolojiye ve çizelgeleyiciye özgü bir kalibrasyon gerektiriyor.
4. `[VERIFIED]` **Çöküş bileşeni (V4-C1) aktarılmıyor.**
   - 18 hücrenin 17'sinde c eğitim aralığı [−1,30, 1,27] dışında (c = −11,1 … +23,6).
   - Düşük yönde (c < −1,30) 13 hücre var. Bunların 12'sinde P̂ ≤ 0,11 ve gözlenen 0/5, yani tahmin doğru. Tek yanlış hücre dense'teki Orchestra RB, R1.
   - Yüksek yönde de doğru: dense ve deep'te Minimal için P̂ = 0,97, gözlenen 3/5–5/5.
   - Ama dense'te Orchestra RB'nin 5/5 çöküşü kaçırıldı (P̂ = 0,29–0,34). Kaynak öznitelikleri bu çöküşü taşımıyor; mekanizma §4'te.
   - **Yorum** `[HYPOTHESIS]`: ρ_eff ağ genelinde bir toplam olduğu için N ile birlikte büyüyor. Bu, c indeksini topolojiye bağımlı hale getiriyor. Topolojiden bağımsız bir çöküş indeksi için düğüm başına normalize edilmiş öznitelikler gerekiyor.

## 6. Sınırlar

- **Örneklem büyüklüğü:** Hücre başına n = 5. P_collapse için Jeffreys %95 aralığı 0/5 durumunda [0, 0,38]. CSCS bootstrap aralıkları tree16'dakinden (n = 10) daha geniş.
- **Çizelgeleyici sayısı:** 3 çizelgeleyici ile Kendall τ yalnızca {−1, −0,33, 0,33, 1} değerlerini alabiliyor (beraberlik varken τ-b 0,82). Sıralama tutarlılığı bu yüzden kaba bir ölçüt.
- **Radyo modeli:** Yalnızca UDGM ve ideal iletişim bağları (PDR 1) kullanıldı. Kayıplı bağlar ve gerçek iz (trace) tabanlı bağlar test edilmedi.
- **Rejimler:** Yalnızca R1 ve R3 koşuldu.
- **`dedicated_static` dense sapması** (§1.3) çizelgeleyicinin sonuçlarını etkilemiyor: Cooja'da 0/5 çöküş ve PDR_net 1,000. Ancak bu topolojide çizelge "tam adanmış" değil.

## 7. Sonraki adımlar `[PROPOSED]`

- **Orchestra `rpl_ns` tıkanması:** Tamamlandı (`v1.3-upstream-bug-report`). İki aday ve kök neden düzeltmesi sınandı; sonuçlar `docs/upstream_bug_report/VALIDATION_REPORT.md` dosyasında. Upstream issue ve PR gönderimi bekliyor.
- **Çöküş indeksi:** V4-C1 için ρ_eff'i düğüm başına normalize etmek ve kök komşuluğu yoğunluğunu öznitelik olarak eklemek. Ardından 4 topoloji ile leave-one-topology-out testi yapmak.
- **DC kalibrasyonu:** Bir topoloji ve çizelgeleyici sınıfı ortak değişkeniyle (ör. adanmış / otonom / paylaşımlı) hiyerarşik bir M2-DC modeli kurmak.
