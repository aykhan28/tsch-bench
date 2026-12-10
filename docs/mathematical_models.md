# Mathematical Models — Inter-Simulator Normalization, Calibration and UQ

Tarih: 2026-12-09 · Dayanak: `docs/source_code_audit.md` (sürümler `docs/VERSIONS.md`) ·
Pilot: `experiments/pilot_12n/`

Terminoloji: Cooja/Contiki-NG bu çalışmada **high-fidelity reference simulator** olarak ele alınır.
Hedef, Cooja ile "gerçeklik" arasında bir eşitlik kurmak değildir. Hedef, 6TiSCH Simulator çıktısını Cooja referansına **kalibre edilebilir ve belirsizliği nicelenebilir** hale getirmektir.

Etiketler: `[VERIFIED]` kaynak kodda satır aralığıyla doğrulandı · `[LITERATURE-SUPPORTED]` · `[HYPOTHESIS]` · `[PROPOSED]`.

---

## 0. Notasyon

| Sembol | Anlam |
|---|---|
| $s \in \{6t, cj\}$ | Simülatör (6TiSCH Simulator, Cooja) |
| $r$ | Senaryo/rejim (topoloji + trafik yükü), $k = 1..K$ seed indeksi |
| $\mathcal{N}$ | Kök olmayan düğümler, $N = |\mathcal{N}|$ (pilotta $N = 11$) |
| $T_{slot} = 10$ ms, $L_{sf} = 101$ | Timeslot süresi ve slotframe uzunluğu (iki simülatörde eşitlendi) |
| $\lambda = 1/T_{app}$ | Düğüm başına uygulama paket üretim hızı [pkt/s] |
| $h_i$, $\bar h$ | Düğüm $i$'nin köke hop sayısı ve ortalaması (pilot: $\bar h = 1.909$, $h_{max} = 3$) |
| $[t_w, t_e]$ | Ölçüm penceresi (ısınma $t_w$ sonrası; $t_e = T_{run} - \Delta_{drain}$) |

---

## 1. Katman 1 — Analitik Normalizasyon (White-Box)

Amaç: Aynı fiziksel büyüklüğü farklı birim ve tanımlarla raporlayan iki simülatörün ham çıktısını deterministik dönüşümlerle ortak bir metrik uzayı $\mathcal{M}$'ye taşımak. Bu dönüşümler simülatör iç modellerini değiştirmez; yalnızca **ölçüm tanımlarını** eşitler.

### 1.1 Ortak ölçüm penceresi ve katılım koşulu

$$
\mathcal{P}_{s,i} = \{\, p : \text{düğüm } i \text{ tarafından üretildi},\; t_w \le t^{gen}_p \le T_{run} - \Delta_{drain} \,\}
$$

- `[VERIFIED]` 6TiSCH, veri üretimini RPL tercihli ebeveyn seçimi ve DAO'dan sonra başlatır (`SimEngine/Mote/rpl.py:370-376`, `:410-418`). Contiki-NG istemcisi de yalnızca `node_is_reachable()` doğruysa gönderir (`experiments/pilot_12n/contiki/node-sender.c`). Böylece iki tarafta da "üretilen paket" yalnızca katılmış düğümler için sayılır.
- `[VERIFIED]` Smoke test, 101 slotluk minimal çizelgede katılımın yavaş olduğunu gösterdi. 6TiSCH'te 600 s'de 11 düğümden 7'si senkronize oldu (`tsch.synced` = 7). Cooja'da 91 adet `NOTREACH` satırı var. Bu nedenle $t_w$ zorunludur.
- `[PROPOSED]` Pilot için $t_w = 20$ dk, $T_{run} = 60$ dk ve $\Delta_{drain} = 30$ s (gözlenen en büyük gecikme yaklaşık 3.9 s). Ayrıca katılım süresi $t^{join}_i$ ayrı bir metrik olarak raporlanır.

### 1.2 Uçtan uca PDR

$$
\mathrm{PDR}_s = \frac{\sum_{i \in \mathcal{N}} \big|\{p \in \mathcal{P}_{s,i} : p \text{ kökte alındı}\}\big|}{\sum_{i \in \mathcal{N}} |\mathcal{P}_{s,i}|}
$$

- 6TiSCH: pay ve payda `app.rx` ve `app.tx` olaylarından gelir ($(src, appcounter)$ eşleştirmesi). Cooja: `TX <id> <seq>` ve `RX <id> <seq> <hops>` log satırlarından gelir. `[VERIFIED]` Her iki format smoke test çıktısında mevcut.
- `[PROPOSED]` Kalibrasyonda sınır etkisini önlemek için logit dönüşümü kullanılır. Haldane düzeltmesiyle $\tilde{\mathrm{PDR}} = (n_{rx} + 0.5)/(n_{tx} + 1)$ ve $z = \mathrm{logit}(\tilde{\mathrm{PDR}})$.

### 1.3 Uçtan uca gecikme

$$
D^{6t}_p = (\mathrm{ASN}^{rx}_p - \mathrm{ASN}^{tx}_p)\, T_{slot},
\qquad
D^{cj}_p = (t^{rx}_p - t^{tx}_p)\cdot 10^{-6}\ \text{s}
$$

- `[VERIFIED]` 6TiSCH zamanı tamsayı ASN ile ilerler (`SimEngine.py:114-141`), dolayısıyla $D^{6t}$ slota kuantize edilmiştir. Cooja log zamanı µs çözünürlüklüdür.
- `[PROPOSED]` Ortak birim **slotframe** olarak seçilir. Minimal çizelgede bir düğümün her slotframe'de tek iletim fırsatı vardır, bu yüzden bu fiziksel olarak anlamlı bir zaman birimidir:
$$
\tilde D_p = \frac{D_p}{L_{sf}\,T_{slot}}, \qquad \tilde D^{hop}_p = \frac{\tilde D_p}{h_p}
$$
  Kuantizasyon farkı için $D^{cj}$ tarafında $\lceil D^{cj}/T_{slot} \rceil$ yuvarlaması bir duyarlılık analizi olarak raporlanır.
- `[HYPOTHESIS]` Kuyruklama yokken $\mathbb{E}[\tilde D^{hop}] \approx 0.5 + \bar B$ olmalı. Burada $0.5$ slotframe ortalama bekleme süresi, $\bar B$ ise paylaşımlı hücre backoff'unun slotframe cinsinden ortalaması. Bu ifade iki simülatör için ortak bir analitik referans eğrisi sağlar.

### 1.4 Radyo görev döngüsü ve enerji

İki simülatörün enerji temsili yapısal olarak farklıdır `[VERIFIED]`:

- **6TiSCH:** slot kategorisi başına sayaç tutar, $n_c$ ve $c \in \{IL, TxRxAck, Tx, RxTxAck, Rx, Sleep\}$ (`radio.py:145-176`). Kategori başına sabit şarj değerleri kullanır: $q_c$ = 6.4, 54.5, 49.5, 32.6, 22.6 ve 0.0 µC (`MoteDefines.py:113-130`).
- **Contiki-NG Energest:** yalnızca durum sürelerini tutar, $t_{LISTEN}$ ve $t_{TRANSMIT}$ (rtimer tick; Cooja'da 1 µs). Akım sabiti içermez (`energest.h:95-111`, `cooja-radio.c:167-181`, `:249-288`).

**Birincil ortak metrik: radyo görev döngüsü (zaman uzayı).** `[PROPOSED]`

$$
\mathrm{DC}^{cj}_{i} = \frac{t^{i}_{LISTEN} + t^{i}_{TRANSMIT}}{t^{i}_{total}},
\qquad
\mathrm{DC}^{6t}_{i} = \frac{\sum_c n^{i}_c\,(\tau^{rx}_c + \tau^{tx}_c)}{\big(\sum_c n^{i}_c\big)\, T_{slot}}
$$

6TiSCH'in slot kategorilerini Energest süresine çevirmek için kategori başına radyo-açık süreleri $\tau_c$ gerekir. Bunlar Contiki-NG 10 ms slot şablonundan türetilir. Şablon değerleri `[VERIFIED]` (`tsch-timeslot-timing.c:81-94`): $\mathrm{RxWait} = 2200$, $\mathrm{AckWait} = 400$, $\mathrm{TxAckDelay} = 1000$ µs. 250 kbps'te bayt başına $8/250\text{k} = 32$ µs düşer; $\ell$ PHY çerçeve uzunluğu, $\ell_{ack}$ ACK uzunluğudur.

| Kategori $c$ | $\tau^{tx}_c$ | $\tau^{rx}_c$ |
|---|---|---|
| IdleListen | 0 | $\mathrm{RxWait}$ |
| TxData (broadcast) | $32\ell$ | 0 |
| TxDataRxAck | $32\ell$ | $\mathrm{AckWait} + 32\ell_{ack}$ |
| RxData | 0 | $\mathrm{RxWait}/2 + 32\ell$ |
| RxDataTxAck | $32\ell_{ack}$ | $\mathrm{RxWait}/2 + 32\ell$ |
| Sleep | 0 | 0 |

`[HYPOTHESIS]` Bu eşleme, 6TiSCH'in soyut slot modelini Contiki-NG'nin µs şablonuyla değerlendirir. Kalan fark (ör. Cooja'da TX/RX turnaround'un `COOJA_SIMULATE_TURNAROUND = 0` ile kapatılması) Katman 2 artığına kalır.

**İkincil metrik: şarj ve ortalama akım.** `[PROPOSED]`

$$
Q^{6t}_i = \sum_c n^i_c\, q_c,
\qquad
Q^{cj}_i = I_{rx}\, t^i_{LISTEN} + I_{tx}\, t^i_{TRANSMIT} + I_{sleep}\,(t^i_{total} - t^i_{LISTEN} - t^i_{TRANSMIT})
$$

- `[LITERATURE-SUPPORTED]` Ortak akım modeli için CC2420 veri sayfası değerleri kullanılabilir: $I_{rx} = 18.8$ mA, $I_{tx} = 17.4$ mA (0 dBm). Kaynak: TI CC2420 datasheet.
- `[HYPOTHESIS]` 6TiSCH $q_c$ sabitlerinin hangi donanımda ölçüldüğü kodda belgelenmemiş. Bu yüzden $Q$ karşılaştırması DC'ye göre ikincil tutulur.
- `[VERIFIED]` Cooja native platformda CPU/LPM Energest'i anlamsızdır: CPU sürekli açıktır, LPM = 0. Yalnızca radyo süreleri kullanılır.
- `[PROPOSED]` DC ve $Q$ yalnızca $t \ge \max(t_w, t^{join}_i)$ için hesaplanır. Cooja'da senkronizasyon öncesi tarama sırasında radyo sürekli açıktır (smoke test'te ilk periyotta "Radio total 1000 permil" görüldü). Bu dönem dahil edilirse metrik iki simülatör arasında yapay olarak ayrışır.

**Düzeltme (Faz 3, 2026-12-09)** `[VERIFIED]`

Pilot verisi, 6TiSCH düğümlerinin sık sık desync olduğunu gösterdi: pencerede düğüm başına saatte yaklaşık 2.5 kez. Desync eşiği `MoteDefines.py:96` içinde 1750 slot = 17.5 s. Desync aralığında radyo tam açık tarama yapar ve bu slotlar `idle_listen` olarak sayılır.

Bu yüzden normalizasyon şöyle güncellendi:
$$
\mathrm{DC}^{6t}_i = \frac{\sum_c n_c^i(\tau^{rx}_c+\tau^{tx}_c) + n^{i}_{scan}\,(T_{slot}-\mathrm{RxWait})}{\big(\sum_c n^i_c\big)T_{slot}}
$$
Burada $n^{i}_{scan}$, `tsch.synced`/`tsch.desynced` olaylarından hesaplanan desync slot sayısıdır ve $n^i_{scan} \le n^i_{IL}$. Uygulama: `scripts/analyze_poc.py` içindeki `dc_6tisch`.

### 1.5 Kontrol yükü

$$
O_s = \frac{N^{ctrl}_s}{N^{ctrl}_s + N^{data}_s}, \qquad N^{ctrl} = N_{EB} + N_{DIO} + N_{DIS} + N_{DAO} + N_{KA}
$$

Sayımlar MAC iletim denemeleridir (retransmission dahil).

- `[VERIFIED]` 6TiSCH: `tsch.txdone` olayı paket tipini (`EB/DIO/DAO/DIS/KEEP_ALIVE/DATA`) içerir.
- `[PROPOSED]` Cooja tarafında bu sayım varsayılan loglarda yok. Contiki-NG `TSCH_LOG_CONF_PER_SLOT` ile slot başına log ya da Cooja radyo loglayıcısı ile ek enstrümantasyon gerekir (açık iş).
- `[VERIFIED]` Yapısal fark: 6TiSCH EB'yi olasılıksal üretir (`tsch.py:1141-1151`). Contiki-NG EB'yi periyodik üretir, $[0.75T_{EB}, T_{EB})$ ve $T_{EB} = 16$ s (`tsch.c:963-989`, `tsch-conf.h:78-92`). Bu yüzden $O_s$ farkının bir kısmı **protokol konfigürasyonu kaynaklı**dır ve Katman 2'de açıklayıcı değişken olarak ele alınmalıdır.

### 1.6 Yapısal yük göstergesi (Katman 2 için öznitelik)

`[PROPOSED]` Minimal çizelgede ağın tek paylaşımlı hücresinin kapasitesi $C = 1/(L_{sf} T_{slot}) = 0.990$ hücre/s. Veri kaynaklı MAC kullanım oranı:

$$
\rho = \frac{N\,\lambda\,\bar h}{C} = N\,\lambda\,\bar h\,L_{sf}\,T_{slot}
$$

Pilot değerleri: `low_load` ($T_{app} = 60$ s) için $\rho = 0.354$; `high_load` ($T_{app} = 30$ s) için $\rho = 0.707$.

- `[HYPOTHESIS]` $\rho \to 1$ yaklaştıkça çarpışma ve backoff kaynaklı farklar büyür. Bu farkları belirleyen yapılar `[VERIFIED]` olarak tespit edildi: 6TiSCH'teki lock-on hatası (`Connectivity.py:211`), $BE_{max}$ farkı 7'ye 5 (pilotta 7'ye eşitlendi) ve UDGM'nin capture'sız çarpışma modeli.
- `[PROPOSED]` $\rho$ 1'i aşınca sonuçlara kuyruk taşması hâkim olur. Bu yüzden pilot rejimler $\rho < 1$ seçildi.

---

## 2. Katman 2 — Grey-Box Kalibrasyon Modeli

Katman 1 tanımları eşitledikten sonra kalan sistematik fark, simülatör **modellerinin** farkıdır: PHY/çarpışma, ETX tahmini, EB politikası ve zamanlama soyutlaması (audit, 5 eksen). Bu fark, yapısal özniteliklere bağlı düşük boyutlu bir artık modeliyle öğrenilir.

### 2.1 Model

Metrik $m \in \{\mathrm{logit\,PDR},\ \log \tilde D,\ \mathrm{DC},\ O\}$ için:

$$
y^{cj}_{r} = y^{6t}_{r} + \delta_m(\mathbf{x}_r) + \varepsilon_r,
\qquad
\delta_m(\mathbf{x}) = \boldsymbol\beta^\top \phi(\mathbf{x}),
\qquad \varepsilon_r \sim (0, \sigma^2_m)
$$

$$
\phi(\mathbf{x}) = \big[\,1,\ \rho,\ \bar h,\ \rho\,\bar h,\ \rho^2\,\big]^\top,
\qquad
\hat y^{cj}_r = y^{6t}_r + \hat{\boldsymbol\beta}^\top \phi(\mathbf{x}_r)
$$

`[PROPOSED]` Artık formu (6TiSCH çıktısına additif düzeltme), "6TiSCH'in yapısal olarak doğru ama yanlı" olduğu varsayımını kodlar. Bu bir grey-box yaklaşımıdır: $y^{6t}$ fiziksel bilgiyi taşır, $\delta$ yalnızca farkı öğrenir. Alternatif olarak $y^{cj} = \alpha + \gamma y^{6t} + \boldsymbol\beta^\top\phi + \varepsilon$ ($\gamma \ne 1$ serbest) ikinci bir aday olarak test edilir.

### 2.2 Kestirim (OLS / Ridge)

Seed ortalamaları $\bar y^{s}_r = K^{-1}\sum_k y^{s}_{r,k}$ ile artık $e_r = \bar y^{cj}_r - \bar y^{6t}_r$ tanımlanır. $\Phi$ tasarım matrisidir:

$$
\hat{\boldsymbol\beta}_{OLS} = (\Phi^\top\Phi)^{-1}\Phi^\top \mathbf e,
\qquad
\hat{\boldsymbol\beta}_{Ridge} = (\Phi^\top\Phi + \alpha\,\mathbf I^{*})^{-1}\Phi^\top \mathbf e
$$

Burada $\mathbf I^{*}$, kesişim terimini cezalandırmayan birim matristir. $\alpha$, leave-one-scenario-out çapraz doğrulama ile seçilir.

- `[PROPOSED]` Seed varyansı rejime göre değişiyorsa ağırlıklı en küçük kareler kullanılır: $w_r = \big(s^2_{cj,r}/K + s^2_{6t,r}/K\big)^{-1}$.
- `[VERIFIED]` Tanımlanabilirlik kısıtı: pilotta tek topoloji ($\bar h = 1.909$ sabit) ve iki yük düzeyi var. Bu nedenle yalnızca $[1, \rho]$ (2 parametre) kestirilebilir. $\bar h$, etkileşim ve $\rho^2$ terimleri için en az 3 topoloji derinliği ve 4 yük düzeyi gerekir.
- `[PROPOSED]` Tam tasarım: $\bar h \in \{1.5, 2, 3\}$ ve $\rho \in \{0.2, 0.4, 0.6, 0.8\}$ olmak üzere 12 senaryo, her biri $K = 10$ seed ve iki simülatörde. Sonuç $12 \times 10 \times 2 = 240$ koşudur.

### 2.3 Modele girmesi gereken bilinen yapısal farklar

| Fark | Kaynak | Kalibrasyondaki rolü |
|---|---|---|
| 6TiSCH `SFNone`'da ETX güncellenmez, OF0 ETX=3 ile min-hop gibi davranır | `rpl.py:657` `[VERIFIED]` | Kayıpsız linkli pilotta etkisi küçük olmalı `[HYPOTHESIS]`. Kayıplı link senaryolarında baskın olur. |
| Lock-on: yeni iletim girişim listesine ekleniyor | `Connectivity.py:205-216` `[VERIFIED]` | $\rho$ ile büyüyen negatif PDR yanlılığı beklenir `[HYPOTHESIS]`. $\rho$ ve $\rho^2$ terimleri yakalar. |
| EB politikası (olasılıksal ↔ 16 s periyodik) | `tsch.py:1141-1151`, `tsch.c:963-989` `[VERIFIED]` | Katılım süresi ve $O$ farkı; $\phi$'ye $N_{nbr}$ eklenebilir `[PROPOSED]`. |
| Trickle: 6TiSCH $k=3$ fiilen etkisiz; Contiki-NG $k=0$ | `trickle_timer.py:85-92`, `rpl-conf.h:214-268` `[VERIFIED]` | Bastırma iki tarafta da yok; DIO farkı esas olarak $I_{min}$ / doublings kaynaklı. |
| Slot şablonu soyut ↔ µs | `SimEngine.py:114-141`, `tsch-timeslot-timing.c:81-94` `[VERIFIED]` | DC için §1.4 eşlemesiyle büyük ölçüde giderilir. |

---

## 3. Katman 3 — Belirsizlik Nicelendirme (UQ)

### 3.1 Neden dağılım düzeyinde karşılaştırma

`[VERIFIED]` İki simülatörün RNG yapısı farklıdır. 6TiSCH tek bir global Python `random` kullanır (`SimEngine.py:372-389`). Cooja'da simülasyon seed'i `SafeRandom` ile yönetilir, düğüm seed'i ise `seed + moteID`'den HKDF, CSPRNG ve sfc32 zinciriyle türetilir (`Simulation.java:188-199`, `ContikiMoteID.java:70-76`, `moteid.c:39-60`, `random.c:55-79`). Aynı tamsayı seed iki simülatörde **ilişkisiz** rastgele akışlar üretir.

`[PROPOSED]` Bu yüzden $y^{6t}_{r,k}$ ile $y^{cj}_{r,k}$ eşleştirilmiş gözlem olarak ele alınmaz. Her rejimde iki **bağımsız örneklem** karşılaştırılır. Seed listesi (`experiments/pilot_12n/seeds.json`) yalnızca tekrarlanabilirlik için paylaşılır.

### 3.2 Ortalama farkı: Welch t aralığı

$$
\hat\Delta_r = \bar y^{cj}_r - \bar y^{6t}_r,
\qquad
\mathrm{SE}_r = \sqrt{\frac{s^2_{cj,r}}{K_{cj}} + \frac{s^2_{6t,r}}{K_{6t}}},
\qquad
\hat\Delta_r \pm t_{\nu,\,0.975}\,\mathrm{SE}_r
$$

$$
\nu = \frac{\mathrm{SE}_r^4}{\dfrac{(s^2_{cj,r}/K_{cj})^2}{K_{cj}-1} + \dfrac{(s^2_{6t,r}/K_{6t})^2}{K_{6t}-1}}
\quad \text{(Welch–Satterthwaite)}
$$

`[PROPOSED]` "Karşılaştırılabilirlik" iddiası için TOST eşdeğerlik testi kullanılır. Önceden belirlenen bir marj $\pm\delta_m$ için (ör. PDR'de 2 yüzde puan, gecikmede 0.25 slotframe), %90 Welch aralığı $[-\delta_m, \delta_m]$ içindeyse iki simülatör eşdeğer kabul edilir.

### 3.3 Kalibre edilmiş tahmin için %95 tahmin aralığı

Yeni bir senaryo $\mathbf x_0$ için tek bir Cooja koşusunun tahmini $\hat y^{cj}_0 = \bar y^{6t}_0 + \hat{\boldsymbol\beta}^\top\phi_0$ olur. $n$ senaryo ve $p$ parametre için:

$$
\mathrm{PI}_{95\%}:\quad
\hat y^{cj}_0 \;\pm\; t_{n-p,\,0.975}\;
\sqrt{\hat\sigma^2_{\varepsilon}\big(1 + \phi_0^\top(\Phi^\top\Phi)^{-1}\phi_0\big) + \frac{s^2_{cj,0}}{1} + \frac{s^2_{6t,0}}{K}}
$$

$\hat\sigma^2_\varepsilon = \frac{1}{n-p}\sum_r (e_r - \hat{\boldsymbol\beta}^\top\phi_r)^2$ model artık varyansıdır. Son iki terim sırasıyla tek Cooja koşusunun seed varyansını ve 6TiSCH ortalamasının örnekleme varyansını ekler. Ridge için $(\Phi^\top\Phi)^{-1}$ yerine $(\Phi^\top\Phi+\alpha \mathbf I^*)^{-1}\Phi^\top\Phi(\Phi^\top\Phi+\alpha \mathbf I^*)^{-1}$ kullanılır. `[PROPOSED]`

`[HYPOTHESIS]` $K = 10$ ve küçük $n$ ile $t$ kuantilleri büyüktür ($t_{9,0.975} = 2.262$). Bu yüzden pilot PI'ları geniş çıkacaktır. Pilotun amacı aralık genişliğini ve seed varyansını kestirip tam deney için gereken $K$'yi belirlemektir.

### 3.4 Bootstrap formülasyonu (dağılım varsayımsız)

`[PROPOSED]`

1. **Fark aralığı (iki örneklem, tabakalı):** $b = 1..B$ ($B = 10\,000$) için her simülatörün $K$ seed'i ayrı ayrı yerine koyarak yeniden örneklenir ve $\Delta^{*}_b = \bar y^{cj*}_b - \bar y^{6t*}_b$ hesaplanır. %95 aralık, persentil ya da BCa aralığıdır: $[\Delta^{*}_{(0.025)}, \Delta^{*}_{(0.975)}]$.
2. **Tahmin aralığı (artık + seed bootstrap):** Her $b$'de senaryo artıkları yeniden örneklenir ve $\hat{\boldsymbol\beta}^*_b$ yeniden kestirilir. Ardından şu değer üretilir:
$$
y^{cj*}_{0,b} = \bar y^{6t*}_{0,b} + \hat{\boldsymbol\beta}^{*\top}_b\phi_0 + \varepsilon^{*}_b + \eta^{*}_b
$$
   Burada $\varepsilon^*_b$ model artıklarından, $\eta^*_b$ ise merkezlenmiş Cooja seed sapmalarından ($y^{cj}_{0,k} - \bar y^{cj}_0$) çekilir. PI, $y^{cj*}_{0,\cdot}$'nin 2.5. ve 97.5. persentilleridir.
3. **Dağılım uzaklığı:** Düğüm düzeyindeki metrikler (PDR$_i$, $\tilde D_i$, DC$_i$) için birinci Wasserstein uzaklığı $W_1(F^{cj}, F^{6t})$ ve iki örneklem KS istatistiği hesaplanır. Bootstrap ile null dağılımı elde edilir.
4. **Kalibrasyon kalitesi:** Leave-one-scenario-out ile **PI kapsama oranı** (hedef ≈ 0.95) ve kapsama başına ortalama aralık genişliği raporlanır.

---

## 4. Pilot ile ilişki ve açık noktalar

- `[VERIFIED]` Pilot (`experiments/pilot_12n/`) şunları eşitler: 6TiSCH Minimal, $L_{sf} = 101$, $T_{slot} = 10$ ms, RPL OF0, $BE \in [1, 7]$, maksimum 5 yeniden deneme, 10 paketlik kuyruk havuzu, UDGM disk modeli. Disk modeli 6TiSCH'e K7 trace ile aynı link kümesi olarak verildi: iletişim linklerinde PDR = 1, girişim linklerinde PDR = 0 ve RSSI = −95 dBm.
- `[HYPOTHESIS]` 6TiSCH'te girişim yalnızca trace'te RSSI'ı tanımlı çiftlerde hesaplanır. 50–100 m girişim halkası bu yüzden açıkça trace'e yazıldı. UDGM'deki "girişim menzili içinde her örtüşme = bozulma" kuralı ise 6TiSCH'te SINR→PDR tablosuyla yaklaşık olarak modellenir ve birebir eşdeğer değildir.
- `[PROPOSED]` Açık işler:
  - Cooja'da MAC düzeyi kontrol yükü enstrümantasyonu (§1.5).
  - $\tau_c$ eşlemesinin tek bir 6TiSCH/Cooja koşusunda doğrulanması (§1.4).
  - Tam tasarım için ek topolojilerin üretilmesi (§2.2).

---

## 5. PoC v2 eki (3 simülatör: 6TiSCH Simulator, TSCH-Sim → Cooja high-fidelity reference simulator)

### 5.1 Uyumlaştırma kapsamı

Tek kaynak: `scripts/gen_pilot_v2_3sim.py`, `experiments/pilot_v2_3sim/scenario_v2.json`.

**Ortak senaryo:**
- Slotframe 11 × 10 ms; 30 dk koşu, 10 dk ısınma.
- Pencere: PDR ve gecikme için $[600, 1770]$ s üretim zamanı; DC ve kontrol yükü için $[600, 1800]$ s.
- Topoloji ve yönlü link matrisi v1 ile aynı (UDGM 50/100 m kuralı).
- OF0, uygulama yükü 10 B.

**Üç simülatörde de eşitlenen değerler** `[VERIFIED]`:

| Parametre | 6TiSCH (config) | TSCH-Sim (config) | Contiki-NG/Cooja (project-conf) |
|---|---|---|---|
| Slotframe / timeslot | `tsch_slotframeLength=11`, 10 ms | `TSCH_SCHEDULE_CONF_DEFAULT_LENGTH=11`, `MAC_SLOT_DURATION_US=10000` | `TSCH_SCHEDULE_CONF_DEFAULT_LENGTH 11`, `tsch_timeslot_timing_us_10000` |
| Kanal sayısı | `phy_numChans=4` → `[16,17,23,18]` (`tsch.py:84-87`) | `TSCH_HOPPING_SEQUENCE_4_4` | `TSCH_HOPPING_SEQUENCE_4_4` |
| Maks. yeniden deneme | `tsch_max_tx_retries=7` | `MAC_MAX_RETRIES=7` | `TSCH_CONF_MAC_MAX_FRAME_RETRIES 7` |
| Kuyruk | `tsch_tx_queue_size=10` (global) | `MAC_QUEUE_SIZE=10` (komşu başına) | `QUEUEBUF_CONF_NUM 10` (paylaşılan havuz) |
| OF | `rpl_of=OF0` | `RPL_OBJECTIVE_FUNCTION=OF0` + `EMULATE_CONTIKI` (histerezissiz) | `RPL_OCP_OF0` |
| Link matrisi | K7 trace (iletişim pdr 1; girişim pdr 0, −95 dBm) | `CONNECTIONS` Fixed (aynı matris) | UDGM 50/100 m |

Kanal kimlikleri farklıdır ama link matrisi kanaldan bağımsız olduğu için etkisizdir.

**Capture:**
- TSCH-Sim'de `PHY_CO_CHANNEL_REJECTION_DB=-1000` ile kapatıldı. Tek alınabilir paket + girişim (`node.mjs:1490-1600`) durumunda her örtüşme kayıptır; bu UDGM ile eşdeğerdir `[VERIFIED]`.
- 6TiSCH'te konfigürasyonla kapatılamaz (lock-on + SINR→PDR).

### 5.2 Kod değiştirmeden eşitlenemeyen yapısal farklar `[VERIFIED]`

| Fark | 6TiSCH Simulator | TSCH-Sim | Contiki-NG/Cooja | Kaynak |
|---|---|---|---|---|
| BE aralığı | **1..7** (kod sabiti) | 1..5 | 1..5 | `MoteDefines.py:90-91` |
| Desync eşiği | **1750 slot = 17,5 s** (kod sabiti); keep-alive 10 s | 120 s; keep-alive 60 s | 120 s (2 × 60 s); keep-alive 12..60 s | `MoteDefines.py:96`; `tsch-conf.h:51-72` |
| DIS aralığı | **60 s** (kod sabiti) | 30 s | 30 s | `rpl.py:46` |
| DIO Trickle | **Imin 2^14 ms, d=9, k=3** (kod sabiti) | 2^12 / 8 / 0, ikinci yarı sapması | 2^12 / 8 / 0 | `rpl.py:41-43`; `routing_rpl.mjs:1310` |
| EB politikası | **Olasılıksal** `0.33/(1+komşu)` | 16 s periyodik | 16 s periyodik | `tsch.py:1141-1151` |
| MOP | Non-storing | **Storing** | Non-storing | `routing_rpl.mjs:1588-1589` |
| Uygulama jitter'i | $T(1+U(-1/T, 1/T)) = T \pm 1$ s | **Her periyotta $U[0, T)$** (anahtar yok) | $T \pm 1$ s | `app.py:189-218`; `packet_source.mjs:52, :88-95` |
| Uygulama başlangıcı | İlk DAO'dan sonra | RPL `DAG_JOINED` sonrası (öncesinde üretim yok) | `node_is_reachable()` (DAO-ACK) | `rpl.py:401-420`; `packet_source.mjs:97-124` |
| Capture | Lock-on + SINR | Kapatıldı | UDGM: yok | — |

Bu farklar Katman 2'de sabit $\beta_0$ ve yük eğimi $\beta_1$ içine emilir. TSCH-Sim'de 4 MAC/RPL farkı (BE, desync, DIS, EB) ortadan kalktığı için ham sapmanın 6TiSCH'tekinden küçük olması beklenir `[HYPOTHESIS]`.

### 5.3 Yük rejimleri

$\rho = N \lambda \bar h L_{sf} T_{slot}$, burada $N=11$, $\bar h = 1.909$, $L_{sf} = 11$:

| Rejim | $T$ [s] | $\rho$ |
|---|---|---|
| low_load | 20 | 0.115 |
| med_load | 10 | 0.231 |
| high_load | 6 | 0.385 |

İlk deneme $T = 12/6/4$ s idi ($\rho$ = 0.19 / 0.39 / 0.58). Cooja'da $T=4$ s'de 400–600 s arasında ağ genelinde ebeveyn kaybı ve TSCH desync oluştu; kararlı durum yoktu. Bu yüzden rejimler aşağı çekildi (`experiments/pilot_v2_3sim/smoke_test_r1_T12-6-4/`) `[VERIFIED]`.

### 5.4 Kalibrasyon modeli (aşırı belirlenmiş, 3 rejim × 2 parametre) `[PROPOSED]`

Kaynak $s \in \{\text{6TiSCH}, \text{TSCH-Sim}\}$, dönüştürülmüş uzayda ($g$ = PDR ve DC için logit, gecikme ve kontrol yükü için log):

$$z_{c,j} = \bar z_s(\rho_j) + \beta_0 + \beta_1\rho_j + \varepsilon_j,\qquad \varepsilon_j \sim \mathcal N(0, \sigma^2)$$

Kestirim, 30 Cooja koşusu üzerinde OLS ile yapılır ($n - 2 = 28$ sd).

**Değerlendirmeler:**
- **LOSO:** bir Cooja koşusu dışarıda bırakılır.
- **LORO:** bir rejimin 10 koşusu dışarıda bırakılır. med_load için bu interpolasyon, uç rejimler için ekstrapolasyondur.

%95 PI:

$$\hat z \pm t_{0.975,\,\nu}\sqrt{s^2\,(1 + x_0^\top (X^\top X)^{-1} x_0) + s_{s}^2(\rho_0)/K_s}$$

Doğrusallık, 1 serbestlik dereceli uyum-eksikliği F testiyle sınanır:

$$F = \frac{SS_{lof}/(c-2)}{SS_{pe}/(n-c)},\qquad c = 3$$

v1'deki "tam belirli model" sınırlaması böylece kalkar.

### 5.5 TSCH-Sim için Katman 1 eşlemesi `[VERIFIED]`

- **DC:** Kümülatif `TSCH stats` sayaçları (`idle_listen`, `channel_scan`, `rx_data`, `rx_data_tx_ack`, `tx_data`, `tx_data_rx_ack`) 60 s'de bir loglanır (`node.mjs:1819-1835`) ve pencere farkı alınır. $\tau_c$ 6TiSCH ile aynıdır (§1.4). `channel_scan` slotları açıkça tam slot (10 ms) sayılır; desync olay geri çatımı gerekmez.
- **EB sayımı:** Yalnızca DEBUG seviyesinde mümkün (`will tx an EB packet`, `node.mjs:1186`). Bu yüzden `LOG_LEVELS.TSCH=4` kullanıldı.
- **Katılım durumu:** TSCH `joined/associated` / `leaving network` ve RPL `parent switch: X -> Y` (Y = `null` ise ebeveyn yok).

---

## 6. PoC v3 eki: stresli senaryo, düğüm düzeyi çok değişkenli grey-box, heteroskedastik UQ

Bu bölüm 120 koşuluk matris sonuçlarına bakılmadan önce yazıldı (2026-12-09). Uygulama: `scripts/analyze_poc_v3.py`.

### 6.1 Senaryo ve rejim seçimi `[VERIFIED]`

**Uyumlaştırma:** v2 ile aynı (§5.1). Slotframe 29.

**Topoloji:** 16 düğüm. Kökün yalnızca 2 tek-hop komşusu var (darboğaz). Derinlik histogramı {1: 2, 2: 6, 3: 6, 4: 1}, $\bar h = 2.4$.

**İlk yerleşim (40 m grid, köşegen komşuluklu) bütün yüklerde çöktü:**
- Cooja, T=60 s, seed 3001: 30 dk'da 28 uygulama paketi, 424 `NOTREACH`, 6675 unicast deneme.
- Paylaşımlı hücre başına 1,27 gönderim düştü. Gizli terminal çarpışmaları yeniden denemeleri ve ebeveyn değişimlerini besledi.
- Arşiv: `experiments/pilot_v3_probe/grid40_sf29/`.

**Seçim kuralı (sonuçlardan önce sabitlendi):** En hafif yükte üç simülatörde de katılım@600 s ≥ %90 ve PDR ≥ %97 sağlayan seçenekler arasından spesifikasyona en yakın olan seçilir.
- Seçenek A (`lines45`: 45 m dal yerleşimi, slotframe 29): kuralı sağladı (T=60: katılım 93 / 100 / 100 %, PDR 99,6 / 100 / 100 %).
- Seçenek B (grid40, slotframe 17): yedekti, gerek kalmadı.
- Çıktılar: `experiments/pilot_v3_probe/{A,B}/`.

**Rejim kuralı:**
- R1: Cooja'nın kusursuz çalıştığı en hafif nokta (T=60).
- R4: Cooja ağ PDR'ının %75–85 bandına düştüğü en hafif nokta (T=25, %78).
- R2 ve R3: ρ ekseninde eşit aralıklı (T=40 ve T=30).
- Sonuç: ρ = 0.174 / 0.261 / 0.348 / 0.418.

`[VERIFIED]` Cooja, tek seed'de yük ekseninde iki kararlı durumlu (bistable) davranıyor: T=50'de çöküş, T=40'ta %100, T=30'da %76. Çöküş olasılığı yükle artıyor. Bu nedenle R3–R4'te katılım@600 ≥ %90 her koşuda garanti edilemez; koşu başına raporlanır.

### 6.2 Öğrenme birimi ve öznitelikler `[PROPOSED]`

Ağ düzeyi kaynak öznitelikleri yalnızca rejimle değişir. 4 rejim, 4 farklı öznitelik vektörü verir; ≥ 5 katsayılı bir model bu kadar noktadan öğrenilemez. Bu yüzden birim **(rejim r, düğüm i)** seçildi. Düğümler üç simülatörde aynı koordinatta olduğundan eşleştirme anlamlıdır ve 15 × 4 = 60 farklı öznitelik vektörü elde edilir.

**Hedef:** $z = g(y^{c}_{r,i,k})$, her Cooja koşusu k için.

**Taban öznitelikleri** (yalnızca a priori bilgi): $\phi_0 = [\rho_r,\ d_i,\ \rho_r d_i]$; $d_i$ topolojik derinlik.

**Grey-box öznitelikleri:** $\phi = [\phi_0,\ \bar z^{s}_{r,i},\ \mathrm{sd}_k(z^{s}_{r,i,k}),\ \bar h^{s}_{r,i},\ \overline{\mathrm{retx}}^{s}_{r,i},\ \bar\rho^{s}_{\mathrm{eff},r}]$. Açılımı:
- $\bar z^s$: kaynağın aynı metriği; sd: tohumlar arası düğüm sapması.
- $\bar h^s$: gözlenen hop. 6TiSCH'te `hop_limit`, TSCH-Sim'de 60 s'de bir örneklenen RPL ebeveyn zinciri.
- $\mathrm{retx}$: unicast denemelerinden ACK'lenmeyenlerin oranı. 6TiSCH `tsch.txdone.isACKed`, TSCH-Sim `tx done … acked=`.
- $\rho_{\mathrm{eff}}$: penceredeki toplam TX slotu / paylaşımlı hücre sayısı.

Grey-box ⊇ taban olduğundan kıyas "kaynak simülatör bilgisi a priori bilginin üzerine değer katıyor mu?" sorusunu sınar.

**Model:** Standartlaştırılmış özniteliklerle Ridge. $\lambda \in \{10^{-3}, \dots, 10^{3}\}$, iç gruplu çapraz doğrulamayla seçilir: LOSO dış katında iç LOSO, LORO dış katında iç LORO. Dış kat verisi λ seçimine girmez.

**Ağ düzeyi tahmin:** $\hat y_k = \frac{1}{15}\sum_i g^{-1}(\hat z_{r,i})$; hedef, Cooja koşusunun düğüm ortalaması.

### 6.3 UQ `[PROPOSED]`

Her dış kat için, eğitim koşularının iç çapraz doğrulama artıkları $r_j$ ağ düzeyinde hesaplanır (aynı λ ile). LORO'da iç LORO artıkları rejim transfer hatasını içerir.

- **Homoskedastik PI:** $\hat y \pm t_{0.975,\,n-1}\, s$, burada $s^2 = \overline{r^2}$.
- **Heteroskedastik PI:** $\log|r_j| = a + b\,c_j$; tıkanıklık göstergesi $c$ = kaynak $\bar\rho_{\mathrm{eff}}$ (taban için ρ). $\sigma(c) = \kappa\, e^{a + b c}$ ve $\kappa^2 = \overline{r^2 / e^{2(a + b c)}}$. PI: $\hat y \pm t\,\sigma(c_0)$.

Kapsama hedefi %85–95 bir değerlendirme ölçütüdür, ayar hedefi değildir. Yöntem sonuçlara göre değiştirilmez.

### 6.4 Anlamlılık `[PROPOSED]`

40 Cooja koşusunun her biri için $\Delta_k = |e^{gb}_k| - |e^{taban}_k|$ hesaplanır.
- Rejim içinde tabakalı bootstrap ile %95 GA (B = 10 000).
- Wilcoxon işaretli sıra testi.

"Anlamlı üstünlük" = GA'nın tamamı < 0 ve p < 0,05.

## 7. PoC v4 eki: iki bileşenli (hurdle/karışım) dönüşüm — v3 verisi üzerinde, yeni koşu yok

Bu bölüm `scripts/analyze_poc_v4_mixture.py` ilk kez çalıştırılmadan önce yazıldı. Sonradan yapılan her değişiklik `docs/POC_V4_RESULTS.md` içinde ayrıca işaretlenir.

### 7.1 Hedef ve mod tanımı `[PROPOSED]`

- **Gözlem birimi:** Bir Cooja koşusunun ağ düzeyi değeri (düğüm ortalaması, v3 ile aynı). Hedef, her rejimde bu değerin **dağılımı** ve **rejim ortalaması**dır.
- **Çöküş modu (birincil tanım):** Bir koşu, $\mathrm{PDR}_{net} < 0{,}95$ **veya** ortalama gecikme $> 10$ s ise "çöküş" sayılır. Bu bir hizmet-kalitesi tanımıdır; aynı kural kaynak simülatörlere de uygulanır.
- **Duyarlılık tanımları:** (a) normalize DC $> \%3$ (sağlıklı koşuların DC tabanı yaklaşık %1); (b) 40 Cooja koşusunda, dönüştürülmüş 4 metrik üzerinde 2 kümeli k-ortalamalar.

### 7.2 Kaynak tıkanıklık indeksi $c_s(r)$ `[PROPOSED]`

Kaynak simülatör $s$ ve rejim $r$ için, 10 kaynak koşusunun ortalaması olarak şu öznitelikler hesaplanır:
- yeniden iletim oranı (düğüm ortalaması),
- kontrol yükü,
- ρ_eff,
- düşürülen paket oranı (Σ drop / Σ üretilen),
- ortalama hop,
- kaynakta çöküş moduna giren koşuların oranı.

Kuyruk doluluğu üç simülatörün loglarından tek tip çıkarılamadığı için düşürülen paket oranı onun yerine vekil olarak kullanılır.

Her öznitelik 4 rejim üzerinden z-skorlanır ve işareti ρ ile korelasyonuna göre "yük arttıkça artan" yöne çevrilir. $c_s(r)$, bu z-skorların ortalamasıdır. Burada yalnızca kaynak verisi kullanılır; LORO'da dışarıda bırakılan rejimin kaynak koşuları meşru olarak bilinir. Simülatörsüz tabanda $c = \rho$ (z-skorlanmış) alınır.

### 7.3 Model `[PROPOSED]`

- **Bileşen 1:** $\operatorname{logit} p_{\text{collapse}}(r) = \alpha + \beta\, c(r)$. Cooja koşu etiketleri üzerinde L2 cezalı lojistik regresyon (β'ya λ = 1).
- **Bileşen 2:** Her mod $k \in \{h, c\}$ ve metrik için, dönüştürülmüş uzayda (PDR/DC için logit, gecikme/kontrol için log) $z = a_k + b_k\, c(r) + \varepsilon_k$. Ridge (b'ye λ = 1). Bir modda eğitim koşusu 3'ten azsa ya da tek rejimden geliyorsa yalnızca kesişim kullanılır. $\varepsilon_k$ dağılımı, o modun eğitim artıklarının ampirik havuzudur.
- **Öngörü dağılımı:** Eğitim Cooja koşuları rejim içinde B = 300 kez yeniden örneklenir, model her seferinde yeniden kurulur. Her bootstrap'ta mod $\sim$ Bernoulli($\hat p$) çekilir, ardından $z = \hat a_k + \hat b_k c + \varepsilon^*$ ve ters dönüşüm uygulanır. Böylece öngörü dağılımı fiziksel aralıkta kalır ($[0,1]$, $>0$).
- **Rejim ortalaması:** $\hat y = (1-\hat p)\,\hat y_h + \hat p\,\hat y_c$; $\hat y_k$, k modundaki ters-dönüşümlü örneklerin ortalamasıdır.
- **%95 PI:** Karışım örneklerinin %2,5 ve %97,5 kantilleri.
- **Ek karşılaştırma:** Tek modlu taban (mod yok, $z = a + b\rho + \varepsilon$, aynı bootstrap).

### 7.4 Değerlendirme `[PROPOSED]`

Değerlendirme yalnızca LORO ile yapılır (4 katlı). Ölçütler:
- rejim ortalaması mutlak hatası (n = 4; istatistiksel test yok, Cooja ortalamasının SE'si ile birlikte verilir),
- $p_{\text{collapse}}$ mutlak hatası ve Brier skoru,
- koşu başına CRPS (40 Cooja koşusu),
- rejim başına Wasserstein-1 (öngörü örnekleri vs 10 Cooja koşusu),
- PI kapsaması ve genişliği.

Anlamlılık testi, v3 §6.4 ile aynıdır: koşu başına CRPS farkı (grey-box − taban), rejim içinde tabakalı bootstrap %95 GA ve Wilcoxon işaretli sıra testi. "Anlamlı daha iyi" demek için GA < 0 ve p < 0,05 olmalıdır.
