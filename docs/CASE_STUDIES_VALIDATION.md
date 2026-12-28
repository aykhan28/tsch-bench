# Vaka Çalışmaları — MSF (RFC 9033) ve ALICE'den esinlenen Orchestra link-based: 6TiSCH → Cooja tahmini ve doğrulaması

> **v1.5 note (2026-12-28):** The numbers in this document use the v1 collapse rule (PDR_net < 0.95 or latency > 10 s) and the unpatched TSCH-Sim. The models described here were not refitted in v1.5. "Dedicated static" is now the unranked "Static collision-free schedule (control reference)". What changed: [`METRIC_REVISION_V1_5.md`](METRIC_REVISION_V1_5.md). **v1.6 (2026-12-28):** the models were refitted on the v2 rule; the current numbers, and how they differ from the ones below, are in [`METRIC_REVISION_V1_6.md`](METRIC_REVISION_V1_6.md).

Tarih: 2026-12-10. Sürüm: `v1.1-platform-release`. Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak kullanılır.

- **Yeni koşular:** MSF, 6TiSCH Simulator'da 3 rejim × 10 seed = 30 koşu (slotframe 29). Duyarlılık için slotframe 101 ile 30 koşu daha yapıldı. Toplam 60 koşu var, hepsi `exit 0` ve KPI'ları eksiksiz.
- **Betikler:**
  - `benchmark/case_studies/run_msf.py`: koşuları harness'in 6TiSCH adaptörüyle çalıştırır.
  - `benchmark/case_studies/analyze_case_studies.py`: analizleri yapar.
- **Çıktılar:**
  - `benchmark/case_studies/results/{case_studies.json, tables.md, translator_model.json}`
  - koşu kayıtları: `benchmark/case_studies/results/{msf,msf_l101}/runs.jsonl`
- **Kaynaklar:**
  - Ham koşular: `benchmark/results/runs/tree16_v3/{msf,msf_l101}/6tisch/` (git dışında).
  - Diğer 5 çizelgeleyicinin girdisi, v1.0 benchmark'ının 450 koşusudur. Bu koşular yeniden çalıştırılmadı, PoC v3 ayrıştırıcısıyla yeniden ayrıştırıldı.
- **Etiketler:** Bütün sayılar yukarıdaki çıktılardan birebir alındı ve `[VERIFIED]` olarak işaretlendi. Yorumlar `[HYPOTHESIS]` ya da `[PROPOSED]` etiketi taşır.

## Özet

| Soru | Sonuç |
|---|---|
| MSF 6TiSCH Simulator'da çalışıyor mu? | **Evet.** `[VERIFIED]` 6P etkin. R1, seed 3002: 79 `sixp.tx`, 190 `add_cell`, 527 `msf.tx_cell_utilization` olayı. 60/60 koşu başarılı. |
| MSF 6TiSCH'te çöküyor mu? | **Slotframe 29'da kısmen.** `[VERIFIED]` Çöküş sayıları R1 4/10, R2 5/10, R3 5/10. Bu çöküşler Minimal'deki tıkanma çöküşüne benzemiyor: gecikme normal (0,3–0,7 s), PDR_net 0,90–0,94 ile eşiğin hemen altında. Çöken 14 koşunun 14'ünde düşürmeler aynı düğümde toplanıyor (6TiSCH mote 9, Cooja/TSCH-Sim ID 10, `max_retries`). **Slotframe 101'de çöküş 0/30.** |
| V4 modeli (M1) MSF'nin Cooja çöküş olasılığını tahmin edebiliyor mu? | **Hayır.** `[VERIFIED]` M1, P̂ = 1,00 veriyor. Ancak MSF'nin indeksi c = +9,7…+11,9, eğitim aralığı ise [−1,30, +1,27]. Bu sayı tek bir öznitelikten geliyor: düşürme oranının z değeri +53…+69. Bu bir tahmin değil, ekstrapolasyondur. |
| MSF'nin Cooja'daki sağlıklı mod dağılımı ne olurdu? | `[VERIFIED]` sayılar, yorum `[HYPOTHESIS]`. M2 tahmini (L = 29, R1): PDR %92,1 [84,7, 95,5], gecikme 0,33 s [0,25, 0,61], DC %3,4 [1,0, 13,1], kontrol 5,2 [4,4, 6,2] /düğüm/dk. PDR girdisi kalibrasyon aralığının dışında (⚠). DC ve kontrol için kalibrasyon eğimi 0'dan ayırt edilemiyor; bu iki tahmin, MSF girdisinin bir çevirisi değil, havuzlanmış Cooja düzeyidir. |
| ALICE'den esinlenen Orchestra link-based için çapraz simülatör tahmin doğruluğu (CSPA) | `[VERIFIED]` CSPA M2 **1,00**, M1 **0,75**, naif **0,03**. M2'nin medyan hatası gecikmede %10, DC'de %18, kontrolde %14. M1, DC'yi hiçbir koşuda kapsamıyor (kapsama 0,00) ve gecikme medyanını ~%400 yanlış tahmin ediyor. |

**Ana yorum** `[HYPOTHESIS]`: V4'ün iki bileşenli modeli tek bir çizelgeleyicinin (Minimal) yük ekseni üzerinde kuruldu. Bu yüzden *çizelgeleyiciler arası* aktarım için yeterli değil. Kaynak öznitelikleri (retx, düşürme oranı) çizelgeleyiciye göre o kadar değişiyor ki indeks eğitim aralığının 5–9 katı dışına düşüyor.

Çizelgeleyiciler arasında kalibre edilen sağlıklı mod modeli (M2), elimizdeki dört benzer çizelgeleyicide iyi çalışıyor. Bunlardan farklı olan Minimal dışarıda bırakıldığında CSPA 0,79'a düşüyor. MSF ise 6P kullanan, kalibrasyon kümesindeki hiçbir çizelgeleyiciye benzemeyen bir algoritma. Bu yüzden MSF tahminlerinin güvenilirliği 1,00'den çok 0,79'a yakın beklenmeli.

## 1. Yöntem (betik ilk kez çalıştırılmadan önce sabitlendi)

### 1.1 Vaka A — MSF

- **Uygulama** `[VERIFIED]`: `repos/6tisch-simulator/SimEngine/Mote/sf.py:131-1408` (`SchedulingFunctionMSF`), `sf_class = "MSF"`. Simülatör kodu değiştirilmedi. Config'te `msf_` önekli bir anahtar yok; MSF sabitleri `MoteDefines.py:82-87` içinde. Kaynak: `docs/tmp/msf_autonomous_audit_20261210.md`.
- **Senaryo:** tree16_v3, R1_light / R2_mod / R3_heavy, seed 3001–3010. Korunan bütün anahtarlar (topoloji, radyo, trafik, MAC) benchmark ile aynı.
- **Slotframe uzunluğu** `[PROPOSED]`:
  - Birincil koşular senaryonun 29'unu kullanıyor. Böylece minimal hücre bütçesi Minimal referansıyla aynı kalıyor.
  - Duyarlılık için 6TiSCH Simulator'ın varsayılanı 101 kullanıldı. 101'de minimal hücre 0,29 s yerine 1,01 s'de bir tekrar ediyor, yani EB/DIO/DAO kapasitesi senaryodan sapıyor. Bu sapma `benchmark/case_studies/msf_l101/submission.json` içinde beyan edildi.
- **Neden sıralamaya girmiyor:** Submission `benchmark/submissions/` dışında duruyor, çünkü Cooja'da MSF yok ve leaderboard yalnızca Cooja'ya göre sıralıyor.

### 1.2 Tahminciler

| | Bileşen 1 (P_collapse) ve çöküş modu | Sağlıklı mod | Eğitim verisi |
|---|---|---|---|
| **M1 — V4 aktarımı** (istenen model) `[VERIFIED yöntem]` | V4 lojistiği. Tıkanıklık indeksi c, 6TiSCH özniteliklerinden (retx, ctrl_rate, ρ_eff, drop_rate, src_collapse) Minimal eğitim istatistikleriyle standartlaştırılarak hesaplanır. | V4 mod içi ridge (aynı c). | 40 Cooja Minimal koşusu (R1–R4), `docs/POC_V4_RESULTS.md`. |
| **M2 — V4-C1 + çizelgeleyiciler arası kalibrasyon** `[PROPOSED]` | M1 ile aynı. | Her metrik için dönüşümlü ölçekte T(Cooja sağlıklı koşu) = a + b·T(6TiSCH sağlıklı medyanı). Belirsizlik için (çizelgeleyici, profil) hücreleri üzerinden küme bootstrap yapılır ve kalıntılar yeniden örneklenir. | 5 benchmark çizelgeleyicisi × 3 profil. Doğrulamada **leave-one-scheduler-out (LOSO)**. |
| **Naif** | — | 6TiSCH koşu değerleri olduğu gibi Cooja tahmini sayılır. | — |

Dönüşümler V4'teki gibi: PDR ve DC için logit, gecikme ve kontrol için log. İndeksin V4'ü birebir yeniden ürettiği betikte `assert` ile kontrol ediliyor: 4 rejimde fark < 1e-9.

### 1.3 Doğruluk ölçütü — Cross-Simulator Prediction Accuracy (CSPA) `[PROPOSED]`

- **CSPA:** Gerçek Cooja koşularının %95 öngörü aralığına (PI) düşen payı. PDR, gecikme, DC ve kontrol üzerinden ortalanır; nominal değer 0,95.
- **Yanında raporlananlar:** her metriğin kapsaması, medyan bağıl hatası |ŷ_med / y_med − 1|, CRPS (`case_studies.json`), |P̂ − p| ve Brier skoru.
- **Önemli sınır:** Profil başına n = 10 olduğu için 1,00'lik kapsama, aralıkların *kalibre* olduğunu göstermez. Geniş aralıklar da 1,00 verir (ör. DC için [%1, %13]). Bu yüzden medyan hatası CSPA ile birlikte okunmalıdır.

## 2. Vaka A — MSF: 6TiSCH sonuçları ve Cooja tahmini

### Tablo CS-1 — 6TiSCH öznitelikleri, indeks c, M1 P̂_collapse (eğitim aralığı c ∈ [−1,30, +1,27])

| Çizelgeleyici | Profil | retx | ctrl [/düğüm/dk] | ρ_eff | düşürme oranı | 6TiSCH çöküş | c | P̂_collapse [%95 GA] | Cooja çöküş |
|---|---|---|---|---|---|---|---|---|---|
| minimal | R1 | 0.400 | 23.83 | 2.368 | 0.0045 | 0/10 | −1.30 | 0.33 [0.16, 0.57] | 2/10 |
| minimal | R2 | 0.420 | 23.02 | 2.423 | 0.0052 | 0/10 | −0.57 | 0.50 [0.32, 0.68] | 6/10 |
| minimal | R3 | 0.443 | 22.47 | 2.536 | 0.0076 | 0/10 | +0.60 | 0.74 [0.56, 0.89] | 8/10 |
| orchestra_link | R1 | 0.003 | 26.97 | 2.390 | 0 | 0/10 | −7.42 | 0.01 [0.00, 0.09] | 0/10 |
| orchestra_link | R3 | 0.003 | 26.89 | 2.540 | 0 | 0/10 | −6.87 | 0.02 [0.00, 0.11] | 0/10 |
| **msf** (L=29) | R1 | 0.069 | 26.70 | 2.392 | 0.1010 | 4/10 | **+11.86** | 1.00 [0.99, 1.00] | — |
| **msf** (L=29) | R2 | 0.071 | 26.54 | 2.468 | 0.0938 | 5/10 | **+11.54** | 1.00 [0.99, 1.00] | — |
| **msf** (L=29) | R3 | 0.080 | 26.18 | 2.518 | 0.0799 | 5/10 | **+9.65** | 1.00 [0.97, 1.00] | — |

Tablonun tamamında 18 satır ve öznitelik başına z değerleri (Tablo CS-1b) var: `benchmark/case_studies/results/tables.md`. `[VERIFIED]` MSF'nin z değerleri (R1): retx −19,4, ctrl −3,9, ρ_eff −1,0, **drop_rate +68,6**, src_collapse +8,7. Orchestra ailesinde ve statik çizelgede ise **retx z ≈ −20…−23**. İki durumda da indeksi tek bir öznitelik belirliyor.

### Tablo CS-2 — MSF için Cooja tahmini, medyan [%95 PI]

| Varyant / profil | Metrik | 6TiSCH MSF (sağlıklı medyan) | **M2 sağlıklı mod** | M1 sağlıklı mod | M1 karışım |
|---|---|---|---|---|---|
| L=29 · R1 | PDR | 90.2% | **92.1% [84.7, 95.5]** ⚠ | 67.4% [0.4, 99.8] | 58.9% [4.4, 94.8] |
| L=29 · R1 | Gecikme [s] | 0.36 | **0.33 [0.25, 0.61]** | 11.44 [0.00, 1048.75] | 24.74 [1.52, 507.92] |
| L=29 · R1 | Görev döngüsü | 8.2% | **3.4% [1.0, 13.1]** | 100.0% [97.7, 100.0] | 76.1% [31.1, 97.5] |
| L=29 · R1 | Kontrol | 25.55 | **5.16 [4.35, 6.23]** | 14.48 [2.51, 57.89] | 4.28 [2.15, 8.62] |
| L=29 · R2 | PDR | 90.6% | **92.5% [85.5, 95.5]** ⚠ | 74.0% [0.5, 99.9] | 62.7% [3.6, 95.3] |
| L=29 · R2 | Gecikme [s] | 0.37 | **0.34 [0.26, 0.62]** | 9.15 [0.00, 631.78] | 26.27 [1.60, 654.43] |
| L=29 · R2 | Görev döngüsü | 8.8% | **3.4% [0.9, 13.5]** | 100.0% [97.2, 100.0] | 76.5% [28.1, 97.5] |
| L=29 · R2 | Kontrol | 25.41 | **5.21 [4.35, 6.32]** | 14.89 [3.10, 61.34] | 4.27 [2.17, 8.61] |
| L=29 · R3 | PDR | 90.3% | **92.2% [85.3, 95.4]** ⚠ | 76.8% [1.2, 99.9] | 63.1% [9.6, 93.6] |
| L=29 · R3 | Gecikme [s] | 0.36 | **0.33 [0.25, 0.61]** | 9.65 [0.00, 328.14] | 27.35 [2.31, 293.34] |
| L=29 · R3 | Görev döngüsü | 8.5% | **3.4% [0.9, 13.0]** | 99.8% [90.8, 100.0] | 66.6% [26.8, 94.5] |
| L=29 · R3 | Kontrol | 25.27 | **5.15 [4.37, 6.33]** | 13.22 [2.98, 44.57] | 4.67 [2.66, 9.01] |
| L=101 · R1 | PDR | 97.5% | **97.6% [97.1, 98.5]** | 99.2% [78.7, 100.0] | 99.2% [73.5, 100.0] |
| L=101 · R1 | Gecikme [s] | 1.39 | **1.09 [0.50, 2.08]** | 0.86 [0.06, 732.19] | 0.88 [0.06, 732.19] |
| L=101 · R1 | Görev döngüsü | 0.7% | **3.9% [1.2, 13.0]** ⚠ | 0.0% [0.0, 0.2] | 0.0% [0.0, 0.3] |
| L=101 · R1 | Kontrol | 9.71 | **8.55 [4.35, 38.52]** ⚠ | 2.70 [1.13, 7.23] | 2.70 [1.14, 7.95] |

L=101'in R2 ve R3 satırları R1 ile aynı düzeyde; tamamı `tables.md` Tablo CS-2'de. ⚠ işareti, 6TiSCH girdisinin kalibrasyon verisinin aralığı dışında kaldığını gösterir (PDR %95,8–98,7; DC %1,9–11,7; kontrol 22,4–28,5).

### Tablo CS-5 — M2 kalibrasyon katsayıları (5 çizelgeleyicinin hepsi)

| Metrik | Dönüşüm | a | b [%95 küme bootstrap GA] |
|---|---|---|---|
| PDR | logit | 0.459 | **0.891 [0.691, 1.211]** |
| Gecikme | log | −0.168 | **0.837 [0.489, 0.971]** |
| Görev döngüsü | logit | −3.609 | −0.088 [−0.465, 0.767] |
| Kontrol | log | 3.319 | −0.520 [−1.761, 0.166] |

### 2.1 Bulgular — Vaka A

1. `[VERIFIED]` **Slotframe 29'da MSF, 6TiSCH Simulator'da bile kısmen çöküyor.**
   - Çöküş sayıları 4/10, 5/10, 5/10. Bunlar "hafif" çöküşler: PDR_net 0,903–0,944, gecikme ≤ 0,71 s.
   - Çöken 14 koşunun 14'ünde düşürmeler 6TiSCH mote 9'da toplanıyor. Sebep `max_retries`; DATA, DAO ve az sayıda 6P paketi düşüyor.
   - Slotframe 101'de sonuç 0/30, PDR_net ≥ 0,998, gecikme 1,2–1,7 s, DC %0,7.
   - **Yorum** `[HYPOTHESIS]`: Her EUI-64'ün otonom hücresi sabit olduğu için etki deterministik. 29 slotluk 3 slotframe'de, mote 9'un ebeveyne giden yolunda SAX hash'li otonom ve/veya müzakere edilmiş hücreler bir girişim komşusunun hücreleriyle çakışıyor olabilir. Bu henüz doğrulanmadı. Doğrulamak için mote 9'un ve komşularının hücre tabloları `tsch.add_cell` loglarından çıkarılmalı.
2. `[VERIFIED]` **M1, çizelgeleyiciler arasında kullanılamaz.**
   - MSF'de c, eğitim aralığının yaklaşık 9 katı dışında. P̂ = 1,00 değerini neredeyse yalnızca düşürme oranı (z +69) belirliyor.
   - M1'in sağlıklı mod tahminleri de anlamsız: DC %100, gecikme PI'ı 0–1049 s. Ridge, mod içi doğruları c = +12'ye kadar uzatıyor.
3. `[VERIFIED]` **M2'nin MSF tahmini:**
   - **L = 29:** Cooja'da sağlıklı modda PDR yaklaşık %92 (⚠ ekstrapolasyon), gecikme yaklaşık 0,33 s [0,25, 0,61].
   - **L = 101:** gecikme yaklaşık 1,1 s [0,5, 2,1], PDR %97,6.
   - Gecikme ve PDR için eğimler anlamlı (0,84 ve 0,89), yani bu iki metrikte girdi gerçekten "çevriliyor".
   - DC ve kontrol için eğimin GA'sı 0'ı içeriyor. Buradaki "tahmin", beş çizelgeleyicinin Cooja düzeyidir (DC yaklaşık %3,4–3,9, kontrol yaklaşık 5 /düğüm/dk).
   - **Ek sınır** `[HYPOTHESIS]`: 6P mesajları, V4 ayrıştırıcısının kontrol sayımına dahil değil (yalnızca EB/DIO/DAO/DIS). Bu yüzden Cooja'daki bir MSF'nin kontrol yükü bu tahminin üzerinde olur.
4. **Cooja'da MSF'nin çöküş olasılığı: belirlenemiyor.** Elde üç dayanak var, hiçbiri tahmin sayılamaz:
   - M1, P̂ = 1,00 veriyor ama bu ekstrapolasyon (`[VERIFIED]` sayı, geçersiz).
   - 6TiSCH'in kendi çöküş oranı L = 29'da 0,4–0,5, L = 101'de 0 (`[VERIFIED]`).
   - V4'te Minimal için Cooja, 6TiSCH'ten daha sık çöküyordu (0/10'a karşı 2–8/10). Öte yandan benchmark'taki diğer 4 çizelgeleyicide iki simülatör de 0/10 veriyor. Bu durumda yalnızca şu söylenebilir `[HYPOTHESIS]`: Aynı ilişki MSF için de geçerliyse, Cooja'daki L = 29 çöküş oranı 0,4–0,5'in altında olmaz. Bunu sınamak için Contiki-NG'de bir MSF uygulaması gerekir.

## 3. Vaka B — Orchestra link-based (ALICE'den esinlenen): çapraz simülatör tahmin doğruluğu

**Kapsam notu** `[VERIFIED]`: Contiki-NG'deki `orchestra-rule-unicast-link-based.c:106-223`, link tabanlı hücre ataması yapıyor ve ALICE'den esinleniyor. Ancak ALICE'in ASFN ile döndürülen zaman-değişken hash'i bu kodda yok. "Tam ALICE" üç simülatörün hiçbirinde bulunmuyor (`docs/BENCHMARK_SCHEDULER_INVENTORY.md` §1). Karşılaştırma şu ikisi arasında yapılıyor:
- 6TiSCH portu (`benchmark/submissions/orchestra_link/sixtisch_port.py`),
- Cooja'daki yerli Contiki-NG kuralı (RPL Classic storing; beyan edilmiş senaryo sapması).

### Tablo CS-4 — orchestra_link: tahmin vs gözlenen Cooja medyanı

| Profil | Metrik | 6TiSCH medyanı | M1 [%95 PI] | M2 (LOSO) [%95 PI] | **Cooja gözlenen medyan** | M1 kaps. | M2 kaps. |
|---|---|---|---|---|---|---|---|
| R1 | PDR | 97.5% | 99.1% [73.8, 100.0] | 97.7% [93.3, 98.5] | **97.6%** | 100% | 100% |
| R1 | Gecikme [s] | 0.22 | 1.17 [0.09, 196.36] | 0.23 [0.17, 0.54] | **0.21** | 100% | 100% |
| R1 | Görev döngüsü | 1.9% | 0.0% [0.0, 0.3] | 3.5% [1.0, 13.0] | **4.2%** | 0% | 100% |
| R1 | Kontrol | 26.98 | 2.70 [1.22, 7.60] | 4.70 [4.17, 6.07] | **5.48** | 100% | 100% |
| R2 | PDR | 98.3% | 99.0% [78.0, 100.0] | 98.3% [94.1, 98.9] | **98.3%** | 100% | 100% |
| R2 | Gecikme [s] | 0.22 | 0.90 [0.09, 74.36] | 0.24 [0.18, 0.48] | **0.21** | 100% | 100% |
| R2 | Görev döngüsü | 2.0% | 0.0% [0.0, 0.6] | 3.5% [1.0, 13.2] | **4.2%** | 0% | 100% |
| R2 | Kontrol | 26.91 | 3.00 [1.37, 7.51] | 4.70 [4.19, 6.46] | **5.47** | 100% | 100% |
| R3 | PDR | 98.7% | 98.9% [77.2, 100.0] | 98.7% [96.1, 99.2] | **98.8%** | 100% | 100% |
| R3 | Gecikme [s] | 0.23 | 1.15 [0.09, 144.09] | 0.23 [0.18, 0.49] | **0.21** | 100% | 100% |
| R3 | Görev döngüsü | 2.0% | 0.0% [0.0, 0.5] | 3.5% [1.0, 13.2] | **4.2%** | 0% | 100% |
| R3 | Kontrol | 26.86 | 3.03 [1.45, 7.59] | 4.71 [4.18, 6.46] | **5.49** | 100% | 100% |

P_collapse: M1 her profilde 0,01–0,02 öngörüyor; Cooja'da gözlenen 0/10. |P̂ − p| = 0,02, Brier < 0,001.

### Tablo CS-3 — CSPA, bütün benchmark çizelgeleyicileri (6TiSCH → Cooja)

M1 Minimal için örneklem içidir (eğitim verisi). M2 her satırda LOSO'dur, yani o çizelgeleyici hiç görülmeden tahmin edilir.

| Çizelgeleyici | Yöntem | **CSPA** | PDR kaps. | Gecikme kaps. | DC kaps. | Kontrol kaps. | Gecikme hata | DC hata | Kontrol hata | \|P̂−p\| |
|---|---|---|---|---|---|---|---|---|---|---|
| minimal | M1 V4 aktarımı (örneklem içi) | **0.96** | 1.00 | 0.90 | 0.97 | 0.97 | 21% | 124% | 9% | 0.10 |
| minimal | M2 (LOSO) | **0.79** | 0.63 | 0.90 | 1.00 | 0.63 | 14% | 58% | 24% | 0.10 |
| minimal | Naif | **0.21** | 0.13 | 0.23 | 0.47 | 0.00 | 52% | 373% | 291% | — |
| orchestra | M1 | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 259% | 99% | 30% | 0.02 |
| orchestra | M2 (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 38% | 49% | 19% | 0.02 |
| orchestra | Naif | **0.06** | 0.23 | 0.00 | 0.00 | 0.00 | 36% | 23% | 493% | — |
| orchestra_sender | M1 | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 322% | 100% | 48% | 0.01 |
| orchestra_sender | M2 (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 2% | 18% | 15% | 0.01 |
| orchestra_sender | Naif | **0.04** | 0.13 | 0.03 | 0.00 | 0.00 | 5% | 54% | 389% | — |
| **orchestra_link** | M1 | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 405% | 100% | 47% | 0.02 |
| **orchestra_link** | M2 (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 10% | 18% | 14% | 0.02 |
| **orchestra_link** | Naif | **0.03** | 0.13 | 0.00 | 0.00 | 0.00 | 5% | 54% | 391% | — |
| dedicated_static | M1 | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 574% | 100% | 35% | 0.01 |
| dedicated_static | M2 (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 25% | 11% | 16% | 0.01 |
| dedicated_static | Naif | **0.30** | 0.33 | 0.87 | 0.00 | 0.00 | 1% | 21% | 527% | — |

### 3.1 Bulgular — Vaka B

1. `[VERIFIED]` **Naif aktarım başarısız** (CSPA 0,03).
   - 6TiSCH'in kontrol hızı (yaklaşık 27 /düğüm/dk) Cooja'dakinin (5,5) yaklaşık 5 katı.
   - 6TiSCH'in DC'si (%1,9–2,0) Cooja'dakinin (%4,2) yaklaşık yarısı.
   - Gecikme ve PDR ise örtüşüyor: gecikme medyanı 0,22'ye karşı 0,21 s, PDR farkı < 0,1 pp. Buna rağmen naif kapsama düşük, çünkü 6TiSCH koşuları seedler arasında çok dar dağılıyor.
2. `[VERIFIED]` **M1, çöküş bileşeninde doğru, sağlıklı modda yanlış.**
   - P̂ ≈ 0,01–0,02 ve gözlenen 0/10. Bu sonuç, c ≈ −7 düzeyindeki bir ekstrapolasyonla elde edildi; yani "doğru tarafa" yapılmış bir ekstrapolasyon.
   - Sağlıklı modda DC'yi yaklaşık %0'a, gecikmeyi yaklaşık 1 s'ye çekiyor; bunlar Minimal'in düşük yük ucuna ait değerler.
3. `[VERIFIED]` **M2, LOSO altında CSPA 1,00 veriyor.** Gecikme hatası %10, DC hatası %18.
   - **Sınırlar** `[HYPOTHESIS]`:
     - Orchestra ailesinin üç üyesi ve statik çizelge birbirine çok benziyor. LOSO'da her biri neredeyse kopyası olan diğerlerinden öğreniyor; bu da testi iyimser yapıyor.
     - Kalibrasyon kümesinden farklı tek çizelgeleyici olan Minimal dışarıda bırakıldığında CSPA 0,79'a düşüyor (PDR ve kontrol kapsaması 0,63).
     - DC'deki 1,00 kapsama büyük ölçüde geniş PI'dan geliyor (%1–13).

## 4. Web platformuna aktarım (`benchmark/leaderboard/index.html`) `[PROPOSED]`

- **Paper Metric Translator** = M2 sağlıklı mod + M1 Bileşen 1 ve çöküş modu, tarayıcıda Monte Carlo (N = 4000, sabit seed).
  - Model `translator_model.json` içinde. M2 beş çizelgeleyicinin hepsiyle eğitildi; 200 bootstrap (a, b) çifti ve kalıntı havuzu var.
  - M1, c ∈ [−6, 4] ızgarasında P ve çöküş modu çekilişleriyle temsil ediliyor.
  - c eğitim aralığı dışına düştüğünde, ve girdi kalibrasyon aralığı dışında kaldığında, uyarı gösteriliyor.
- **Python ile tutarlılık** `[VERIFIED]` (jsdom'da çalıştırıldı): MSF R1 için tarayıcı sonucu PDR %92,0 [83,6, 95,2], gecikme 0,33 [0,25, 0,60]. Python M2 sonucu %92,1 [84,7, 95,5], 0,33 [0,25, 0,61]. Farklar bootstrap seed'inden ve MC örneklemesinden geliyor.

## 5. Sonraki adımlar `[PROPOSED]`

- **MSF mote-9 çöküşünün kökü:** L = 29'da hücre tablolarını ve çakışmaları `tsch.add_cell` loglarından çıkarmak (agy ile). Ardından L ∈ {29, 41, 61, 101} taraması yapmak.
- **Cooja tarafında MSF:** Contiki-NG'de 6P altyapısı var (`sixtop.c`), MSF sürücüsü yok. Vaka A'nın gerçek doğrulaması için bir MSF portu gerekiyor. Bu port, M2 için ilk "farklı aileden" kalibrasyon noktası da olur.
- **Bileşen 1'i çizelgeleyiciden bağımsız kılmak:** Retx ve düşürme oranı ham değer yerine Minimal'e göre normalize edilmeli (ör. aynı çizelgeleyicinin yük eğrisi boyunca değişimi). Ayrıca çöküş gösteren ikinci bir çizelgeleyici gerekiyor.
- **Kontrol metriğine 6P'yi eklemek:** Her iki ayrıştırıcıda 6P çerçevelerini sayan ayrı bir metrik tanımlamak.
