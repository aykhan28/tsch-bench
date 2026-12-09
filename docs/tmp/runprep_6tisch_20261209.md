Aşağıda `repos/6tisch-simulator` (`develop` dalı) için istenen 8 başlığın tamamı gerçek dosya ve satır referanslarıyla özetlenmiştir.

---

### 1. Çalıştırma Komutu, Çalışma Dizini, Çıktı Klasörü ve `.dat` Formatı

* **Komut ve argümanlar:** [runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L42-L54) yalnızca tek CLI argümanı kabul eder:
  ```bash
  cd repos/6tisch-simulator/bin
  python runSim.py --config=my_config.json
  ```
  * `--config` varsayılanı `'config.json'` ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L46-L52)).
  * `--config=-` verilirse JSON `stdin`'den okunur ([SimConfig.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimConfig.py#L69-L74)). *(Not: [README.md](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/README.md#L171) URL desteklediğini yazsa da `SimConfig.py` yalnızca yerel dosya yolu veya `'-'` okur.)*
* **Çalışma dizini:** `repos/6tisch-simulator/bin/` kullanılmalıdır ([test_runsim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/tests/test_runsim.py#L10-L15), [README.md](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/README.md#L74-L79)). `runSim.py` kendi dizinine göre `..` klasörünü `sys.path`'e ekler ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L17-L19)), fakat çıktı kökü `simData` ([SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L26), [runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L302)) ve `post` komutları ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L65-L68)) CWD'ye göredir. Başka dizinden çalıştırılacaksa `--config /tam/yol.json` verilip `"post": []` yapılabilir (`simData/` CWD'de oluşur).
* **Çıktı klasörü ve dosya adları:**
  * Kök dizin: `simData/<log_directory_name>/` ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L302)).
  * `<log_directory_name>`: `"startTime"` → `YYYYMMDD-HHMMSS-mmm` ([SimConfig.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimConfig.py#L139-L146)), `"hostname"` → makine adı (`_1`, `_2` sonekli) ([SimConfig.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimConfig.py#L147-L159)).
  * Çalışma sırasında her kombinasyon için `simData/<log_dir>/<k1>_<v1>_.../output_cpu<cpuID>.dat` yazılır ([SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L108-L139)).
  * Bitişte `merge_output_files()` alt klasördeki `output_cpu*.dat` dosyalarını birleştirip **`simData/<log_dir>/<k1>_<v1>_....dat`** (örn. `exec_numMotes_12.dat`) dosyasını oluşturur, alt klasörü siler ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L164-L190)) ve kullanılan yapılandırmayı `simData/<log_dir>/config.json` olarak kopyalar ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L306-L307)).
* **`.dat` dosya formatı (JSON Lines / NDJSON):**
  * Her run başında `SimLog.__init__` tüm `SimSettings` alanlarına `"_type": "config"` ve `"_run_id": <int>` ekleyerek ilk JSON satırını yazar ([SimLog.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L149-L154)).
  * Ardından her olay tek satır JSON olarak yazılır; her satırda otomatik olarak `"_asn"`, `"_run_id"`, `"_type"` ve ilgili log tanımının `keys` alanları bulunur ([SimLog.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L188-L200)).

---

### 2. `config.json` Şeması ve Tüm `exec_*` Anahtarları

Üst düzey yapı ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L1-L69), [check_config_json.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/check_config_json.py#L14-L16)):
* `"version"`: `0` zorunlu ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L203)).
* `"execution"`: `{"numCPUs": 1 (veya -1 = tüm çekirdekler), "numRuns": <int>}` ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L3-L6), [runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L210-L239)).
  * **Dikkat:** `exec_numRuns` diye bir ayar yoktur; tekrar sayısı **`execution.numRuns`** içindedir.
* `"settings"`:
  * `"combination"`: Her anahtar bir **liste** alır; tüm anahtarların kartezyen çarpımı (`itertools.product`) ayrı deney olarak çalıştırılır ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L88-L97)). **En az 1 anahtar zorunludur** (örn. `"exec_numMotes": [12]`), yoksa `getOutputFile()` alt klasör üretemez ve `merge_output_files()` bozulur ([SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L110-L114), [test_sim_config.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/tests/test_sim_config.py#L33-L41)).
  * `"regular"`: Tüm kombinasyonlarda ortak olan sabit değerler; bir anahtar `combination`'da da varsa `combination` önceliklidir ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L94-L96)).
* `"logging"`: `"all"` veya log tipi string listesi ([SimLog.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L168)).
* `"log_directory_name"`: `"startTime"` veya `"hostname"` ([SimConfig.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimConfig.py#L139-L165)).
* `"post"`: Simülasyon sonrası shell komutları listesi (`log_directory_name == "hostname"` iken atlanır) ([runSim.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/runSim.py#L311-L321)).
* Yapılandırma doğrulaması için `python bin/check_config_json.py -c <dosya>` kullanılabilir ([check_config_json.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/check_config_json.py#L184-L194)); `runSim.py` bu kontrolü otomatik çağırmaz.

**Tüm `exec_*` anahtarları (`settings` altında yalnızca 4 tane vardır):**
1. **`exec_numMotes`** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L9), [SimEngine.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimEngine.py#L393-L406)): Düğüm sayısı (`0..N-1`). `0` numaralı düğüm daima DAGRoot'tur (`DAGROOT_ID = 0`, [SimEngine.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimEngine.py#L366-L431)).
2. **`exec_numSlotframesPerRun`** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L12), [SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L65-L95), [SimEngine.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimEngine.py#L448-L450)): Slotframe cinsinden koşu süresi. Bitiş ASN'i `tsch_slotframeLength * exec_numSlotframesPerRun`.
3. **`exec_minutesPerRun`** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L13), [SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L65-L95)): Dakika cinsinden koşu süresi. `exec_numSlotframesPerRun` ile **karşılıklı dışlayıcıdır** (biri `null` olmalıdır, aksi halde `ValueError`). `ceil(exec_minutesPerRun * 60 / tsch_slotDuration / tsch_slotframeLength)` ile slotframe sayısına çevrilir ([SimSettings.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L73-L80)).
4. **`exec_randomSeed`** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L14), [SimEngine.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimEngine.py#L373-L389)): `"random"` (rastgele), `"context"` (`hostname-startTime-run_id` MD5 özeti) veya sabit tamsayı (`int`).

---

### 3. `conn_class` Seçenekleri, Sabit Topoloji ve K7 Trace Formatı

`Connectivity.__init__` sınıfı `ConnectivityMatrix{conn_class}` adıyla dinamik çözer ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L80-L83)):
* **`FullyMeshed`** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L574-L586)): Tüm çiftler tüm kanallarda `LINK_PERFECT = {'pdr': 1.00, 'rssi': -10}` ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L496)).
* **`Linear`** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L589-L615)): `0 <-> 1 <-> ... <-> N-1` zincir (`pdr=1.0, rssi=-10`; komşu olmayanlar `LINK_NONE = {'pdr': 0, 'rssi': -1000}`, [Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L497)).
* **`Random`** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L828-L1000)): `PisterHackModel` ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L1003-L1120)) ile düğüm `0`'ı `(0, 0)`'a, diğerlerini `conn_random_square_side` (km) karesine `conn_random_init_min_pdr` / `conn_random_init_min_neighbors` kısıtıyla rastgele yerleştirir. **Config'ten sabit `(x, y)` koordinat verme mekanizması yoktur** (`Mote.setLocation` kullanılmaz, [Mote.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/Mote.py#L120-L127)).
* **`K7`** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L618-L825)): `conn_trace` dosyasından PDR/RSSI okur. **Simülatör koduna dokunmadan 12 düğümlü sabit koordinatlı / sabit PDR-RSSI topolojisi tanımlamanın yolu `conn_class: "K7"` + sentetik `.k7.gz` dosyasıdır** (koordinatlardan PDR/RSSI değerleri çevrimdışı — örn. `PisterHackModel` formülüyle — hesaplanıp `.k7.gz`'ye yazılır).
  * Ek olarak `conn_simulate_ack_drop` (`true`/`false`) ACK kayıplarının dönüş linki PDR'si ile simüle edilip edilmeyeceğini kontrol eder ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L284-L290)).

#### K7 Trace Dosya Formatı ve `conn_trace`
* **`conn_trace`** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L52), [Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L639)): **Gzip sıkıştırılmış (`.k7.gz`)** dosyanın yolu (`gzip.open(..., 'r')` ile açılır).
* **1. Satır — JSON Başlık** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L640-L690), örnek: `traces/grenoble.k7.gz:1`):
  ```json
  {"start_date": "2026-01-01T00:00:00.0", "stop_date": "2026-01-02T00:00:00.0", "node_count": 12, "channels": [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]}
  ```
  * `start_date`, `stop_date`: `%Y-%m-%dT%H:%M:%S.%f` formatında ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L642-L649)). Süre kontrolü: `exec_numSlotframesPerRun <= (stop_date - start_date).total_seconds() / tsch_slotDuration` ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L685-L690); pratikte `stop_date - start_date`'i toplam simülasyon süresinden büyük tutun).
  * `node_count`: `exec_numMotes` (`12`) ile **birebir eşit** olmalıdır ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L653-L663)).
  * `channels`: `MoteDefines.TSCH_HOPPING_SEQUENCE` içindeki **16 kanalın tamamını** (`11..26`, [MoteDefines.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/MoteDefines.py#L93)) içermelidir (`phy_numChans < 16` olsa bile, [Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L667-L683)).
* **2. Satır — CSV Başlık** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L641), `traces/grenoble.k7.gz:2`):
  ```csv
  datetime,src,dst,channel,mean_rssi,pdr
  ```
  *(Varsa `tx_count` gibi ek sütunlar yoksayılır.)*
* **3+ Satırlar — Veri Satırları** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L695-L714), [L769-L825](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L769-L825)):
  * `datetime`: `%Y-%m-%dT%H:%M:%S.%f`; `asn = int((datetime - start_date).total_seconds() / tsch_slotDuration)` olarak çevrilir ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L806-L808), [L819-L823](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L819-L823)).
  * `src`, `dst`: Düğüm ID'leri (`0..11`). Linkler **yönlüdür**; simetrik bağlantı için `(a, b)` ve `(b, a)` ayrı ayrı yazılmalıdır.
  * `channel`: Tamsayı kanal numarası **veya boş (`""`)** ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L805)). Boş bırakılırsa (`None`), `_set_connectivity()` bu `pdr` ve `mean_rssi` değerini **aktif tüm kanallara** (`TSCH_HOPPING_SEQUENCE[:phy_numChans]`) uygular ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L770-L790)).
  * `mean_rssi`: `float` (dBm) veya `""` / `"None"` (→ `-1000`, [Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L812-L815)).
  * `pdr`: `float` `[0.0, 1.0]` ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L698)).
* **Statik topoloji garantisi:** Başlangıçta tüm linkler `LINK_NONE` (`pdr=0, rssi=-1000`) olur ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L510-L518)). Dosya okunurken aynı `(src, dst, channel)` çifti ikinci kez görülene kadar her satırın `asn`'i `0` yapılır ve ilk `_update()` çağrısında matrise yazılır ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L692-L718)). Dolayısıyla her yönlü link için yalnızca **tek satır** (`datetime == start_date`, `channel` boş) yazarsanız tüm matris ASN 0'da yüklenir, `asn_of_next_update = None` olur ([Connectivity.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Connectivity.py#L744-L760)) ve topoloji koşu boyunca hiç değişmez.

---

### 4. `sf_class` Seçenekleri, Minimal-Only ve `tsch_slotframeLength` İlişkisi

`SchedulingFunction.__new__` sınıfı `SchedulingFunction{sf_class}` olarak çözer ([sf.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/sf.py#L22-L26)):
* **`SFNone`** ([sf.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/sf.py#L97-L128)): Hiçbir slotframe/hücre eklemez, 6P çalıştırmaz, `clear_to_send_EBs_DATA()` daima `True` döner.
* **`MSF`** ([sf.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/sf.py#L131-L181)): Slotframe 1 (otonom hücreler) ve Slotframe 2 (6P müzakereli hücreler) ekler.

**Minimal-only çalıştırma:** `"sf_class": "SFNone"` seçilir ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L35)).
* Her düğümde `Tsch.__init__` Slotframe `0`'ı `length = tsch_slotframeLength` ile açar ([tsch.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L90-L93)).
* DAGRoot boot'ta ([Mote.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/Mote.py#L143)), diğer düğümler EB alıp senkronize olunca ([tsch.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L895)) `add_minimal_cell()` çağırır ([tsch.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L268-L283)).
* `add_minimal_cell()`, Slotframe `0`'da tek bir minimal hücre ekler: `slotOffset=0, channelOffset=0, neighbor=None, cellOptions=[TX, RX, SHARED], link_type=LINKTYPE_ADVERTISING`. `SFNone` başka hücre eklemediği için tüm kontrol + veri trafiği bu tek paylaşımlı hücreyi kullanır.
* **`tsch_slotframeLength` ilişkisi:** Minimal hücre `asn % tsch_slotframeLength == 0` olan her slotta (her `tsch_slotframeLength * tsch_slotDuration` saniyede bir) aktif olur ([tsch.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L1663-L1665)). Fiziksel kanal `hopping_sequence[(asn + 0) % phy_numChans]` ile seçilir ([tsch.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L1132-L1137)); varsayılan `101` ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L38)) `16` ile aralarında asal olduğundan tüm kanallar taranır.

---

### 5. Uygulama Trafiği (`app_*` Anahtarları ve Gönderici Düğümler)

Fabrika `App(mote)` ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L25-L37)):
* `mote.id == 0` (DAGRoot) → `AppRoot` ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L34-L35), [L132-L158](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L132-L158)): Veri göndermez (`startSendingData` → `pass`), yalnızca gelen paketleri `LOG_APP_RX` olarak kaydeder.
* `mote.id != 0` (`1..11` arası tüm düğümler) → `settings.app` ile belirtilen sınıf: **`AppPeriodic`** ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L172-L231)) veya **`AppBurst`** ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L233-L267)).

**Tüm `app` / `app_*` anahtarları** ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L18-L23)):
* `app`: `"AppPeriodic"` (veya `"AppBurst"`).
* `app_pkPeriod`: Paket üretim periyodu (saniye, `>= 0`; `0` ise hiç göndermez, [app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L196-L198)). İlk paket `[tsch_slotDuration, tsch_slotDuration + app_pkPeriod]` aralığında rastgele zamanda başlar ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L200-L203)).
* `app_pkPeriodVar`: Periyot sapma oranı (`< 1`); sonraki aralıklar `app_pkPeriod * (1 + U(-var, +var))` ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L206-L207)). Sabit periyot için `0`.
* `app_pkLength`: Uygulama paket uzunluğu (bayt, [app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L228)). `tsch_max_payload_len` aşılırsa 6LoWPAN fragmantasyonu devreye girer.
* `app_burstTimestamp`, `app_burstNumPackets`: Yalnızca `AppBurst` tarafından kullanılır ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L244-L267)); `AppPeriodic` için sırasıyla `null` ve `0` bırakılır.

**Hangi düğümler ne zaman root'a gönderir:**
* Düğüm `1..exec_numMotes-1` arası her düğüm hedef olarak `dstIp = self.mote.rpl.dodagId` (root global IPv6 adresi) kullanır ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L226-L229)).
* `startSendingData()`, düğüm TSCH senkronize olup SecJoin'i tamamladıktan ([secjoin.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/secjoin.py#L63)) ve RPL preferred parent seçip ilk DAO'yu planladıktan/gönderdikten sonra çağrılır ([rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L375), [L417](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L417)). Ayrıca gönderim anında `mote.clear_to_send_EBs_DATA()` (synced + joined + parent + SF) sağlanmalıdır ([app.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L110), [Mote.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/Mote.py#L154-L180)).

---

### 6. `rpl_of` Seçenekleri ve OF0 Seçimi

`Rpl.start()` non-root düğümlerde `Rpl{rpl_of}` sınıfını yükler ([rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L102-L105); root `RplOFNone` kullanır, [rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L60)):
* **`OFNone`** (`RplOFNone`, [rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L545-L550)): Statik/test amaçlı.
* **`OF0`** (`RplOF0`, [rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L553-L848)): RFC 6552 + RFC 8180 OF0 (`UPPER_LIMIT_OF_ACCEPTABLE_ETX = 3`, `ETX_DEFAULT = 3`, `step_of_rank = int(3*etx - 2)`, `rank_increase = step_of_rank * 256`, `RPL_PARENT_SWITCH_RANK_THRESHOLD = 640`).
* **`OFBestLinkPDR`** (`RplOFBestLinkPDR`, [rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L850-L1097)): `Connectivity` matrisinden gerçek PDR'yi doğrudan okuyarak en yüksek yol PDR'li ebeveyni seçer.

**Seçim:** `"rpl_of": "OF0"` ([config.json](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L25)).
* **Minimal-only (`SFNone`) ile önemli davranış notu:** `RplOF0.update_etx()` ([rpl.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/rpl.py#L657-L662)) `if cell.mac_addr is None: return` kontrolü nedeniyle **yalnızca adanmış (dedicated) hücrelerde** ETX günceller. `SFNone` modunda tek hücre `mac_addr=None` olan minimal hücre olduğundan ETX güncellenmez; tüm komşular `ETX_DEFAULT = 3` (`rank_increase = 1792`) ile kalır ve OF0 pratikte minimum-hop gibi davranır.

---

### 7. Log Tipleri ve `compute_kpis.py` Çıktıları

#### İlgili Log Tipleri ([SimLog.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L29-L106))
* **PDR ve Uçtan Uca Gecikme / Hop:**
  * `LOG_APP_TX` (`"app.tx"`, [SimLog.py:44](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L44), emit [app.py:121-127](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L121-L127)): `_mote_id`, `packet` (`packet.app.appcounter`, `packet.app.timestamp`, `packet.net.srcIp/dstIp/packet_length`).
  * `LOG_APP_RX` (`"app.rx"`, [SimLog.py:45](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L45), emit [app.py:152-158](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/app.py#L152-L158)): `_mote_id` (`0`), `packet` (`packet.net.hop_limit` ile hop sayısı `64 - hop_limit + 1`, [sixlowpan.py:65, 275](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/sixlowpan.py#L65)). Gecikme: `(rx_asn - tx_asn) * tsch_slotDuration`.
* **Radyo İstatistikleri ve Enerji:**
  * `LOG_RADIO_STATS` (`"radio.stats"`, [SimLog.py:96](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L96), emit [radio.py:161-176](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/radio.py#L161-L176)): `_mote_id`, `idle_listen`, `tx_data_rx_ack`, `tx_data`, `rx_data_tx_ack`, `rx_data`, `sleep` (`radio_stats_log_period_s` periyodunda kümülatif slot sayıları). Enerji katsayıları (`uC`): [MoteDefines.py:116-130](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/MoteDefines.py#L116-L130).
* **Paket Düşmeleri:**
  * `LOG_PACKET_DROPPED` (`"packet_dropped"`, [SimLog.py:33-41](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L33-L41), emit [Mote.py:184-194](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/Mote.py#L184-L194)): `_mote_id`, `packet`, `reason` (`no_route`, `txqueue_full`, `no_tx_cells`, `max_retries`, `reassembly_buffer_full`, `vrb_table_full`, `time_exceeded`, `rank_error`).
* **Kontrol Yükü (RPL, TSCH, SecJoin, 6P):**
  * `LOG_RPL_*` ([SimLog.py:55-62](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L55-L62)): `rpl.dio.tx/rx`, `rpl.dao.tx/rx`, `rpl.dis.tx/rx`, `rpl.churn`, `rpl.local_repair`.
  * `LOG_TSCH_*` ([SimLog.py:83-93](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L83-L93)): `tsch.synced`, `tsch.desynced`, `tsch.eb.tx/rx`, `tsch.add_cell`, `tsch.delete_cell`, `tsch.txdone` (`packet.type` ile `EB/DIO/DAO/DIS/DATA/JOIN_REQUEST/JOIN_RESPONSE/KEEP_ALIVE/6P` ayrımı ve `isACKed` — gerçek MAC katmanı gönderim/retransmission yükü için ana kaynak, [tsch.py:586-602](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/Mote/tsch.py#L586-L602)), `tsch.rxdone`, `tsch.be.updated`, `tsch.add_slotframe`, `tsch.delete_slotframe`.
  * Ek olarak `secjoin_enabled: true` ise `LOG_SECJOIN_*` ([SimLog.py:48-52](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L48-L52)); MSF kullanılırsa `LOG_SIXP_*` ([SimLog.py:76-80](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L76-L80)).

#### `bin/compute_kpis.py` Çıktı Dosyası ve Anahtarları
* **Çalışma ve dosya adı:** CWD altındaki `simData/` içindeki **en yeni (mtime)** alt klasörü seçer, her `*.dat` için aynı klasörde **`<dosya>.dat.kpi`** JSON dosyasını oluşturur ([compute_kpis.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L412-L429)).
* **Çıktı şeması:** `{ "<run_id>": { "<mote_id>": { ... }, "global-stats": { ... } } }`
  * **Düğüm bazlı anahtarlar** ([compute_kpis.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L43-L59), [L104-L213](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L104-L213), [L391-L401](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L391-L401)): `upstream_num_tx`, `upstream_num_rx`, `upstream_num_lost`, `join_time_s`, `sync_time_s`, `latencies`, `lifetime_AA_years`, `avg_current_uA`; ayrıca `rx > 0` ise `latency_min_s`, `latency_avg_s`, `latency_max_s`, `upstream_reliability`, `avg_hops`.
  * **`global-stats` anahtarları** ([compute_kpis.py](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L261-L387)):
    * `e2e-upstream-delivery` (`E2E Upstream Delivery Ratio`, `E2E Upstream Loss Rate` — oran `0..1` aralığındadır)
    * `e2e-upstream-latency` (`s` ve `slots` için `mean`, `min`, `max`, `99%`)
    * `current-consumed` (`mean`, `99%` — *dikkat: kodda [L252](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L252) ve [L325](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L325) aslında `uC` cinsinden `charge` değerini `'unit': 'mA'` etiketiyle yazar*)
    * `network_lifetime` (`min` yıl, `total_capacity_mAh`: `2821.5`)
    * `joining-time` (`slots` cinsinden `min`, `max`, `mean`, `99%`)
    * `app-packets-sent`, `app_packets_received`, `app_packets_lost` (`total`)
* **Sınırlamalar:** `DAGROOT_IP = 'fd00::1:0'` ve `srcIp.words[-1]` sabit kodludur ([compute_kpis.py:27, 147](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/compute_kpis.py#L27)) — yani `motes_eui64: []` varsayılanını bekler. Kontrol yükü ve `packet_dropped` analizini yapmaz; bunlar `.dat` dosyasından doğrudan parse edilmelidir.

---

### 8. Python Bağımlılıkları ve Python 3 Uyumluluğu

* **`requirements.txt`** ([requirements.txt](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/requirements.txt#L1-L11)):
  `pytest`, `matplotlib`, `scipy`, `numpy`, `k7`, `netaddr`, `eel>=0.9.11`, `watchdog`, `gitpython`, `psutil`, `future`.
  * **Sadece CLI (`runSim.py` + `compute_kpis.py`) için fiilen import edilenler:** `future` (`builtins`, `past.utils.old_div`), `netaddr`, `numpy` (grafikler için `matplotlib`, testler için `pytest`). `eel`, `watchdog`, `gitpython`, `psutil` GUI'ye aittir; `k7` paketi kod tabanında hiçbir yerde import edilmez (`.k7.gz` standart `gzip`+`json` ile okunur).
* **Python 3 uyumluluğu:**
  * CI ve doküman Python 2.7 bazlıdır ([Jenkinsfile:4](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/Jenkinsfile#L4), [bitbucket-pipelines.yml:1](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bitbucket-pipelines.yml#L1), [README.md:58-62](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/README.md#L58-L62)), ancak tüm çekirdek modüller `python-future` (`from __future__ import ...`, `builtins`, `past.utils.old_div`) ile Python 3 sözdizimine uyumlu yazılmıştır (Python 3.12 AST taramasında `SyntaxError` yoktur; yalnızca [check_config_json.py:107](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/check_config_json.py#L107) ve `mergeLogs.py` regex kaçışlarında `SyntaxWarning` verir).
  * **Python 3 çalışma zamanı dikkat noktaları:**
    1. [SimSettings.py:125](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimSettings.py#L125): `os.errno.EEXIST` Python 3'te kaldırılmıştır (`numCPUs > 1` yarış durumunda `AttributeError` verir; tek CPU'da tetiklenmez).
    2. [SimLog.py:210](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/SimEngine/SimLog.py#L210): `traceback.format_exc(err)` hata yolunda Python 3'te `TypeError` üretir (normal akışta tetiklenmez).
    3. [config.json:66-67](file:///home/ayhan/tsch_poc_workspace/repos/6tisch-simulator/bin/config.json#L66-L67): `post` komutları `"python ..."` çağırır; sistemde yalnızca `python3` varsa `post` içini `python3` yapın veya `[]` bırakıp `compute_kpis.py`'yi ayrıca çalıştırın.
    4. Python 3.12 üzerinde `past.utils.old_div` için `future>=1.0.0` (eski `future` sürümleri `imp` modülü yüzünden hata verir) + `netaddr` + `numpy` kurulu bir venv gerekir.

---

### Özet: 12 Düğümlü Sabit Topoloji + Minimal-Only + OF0 + Periyodik Trafik İçin Örnek `config.json` Çekirdeği

```json
{
    "version": 0,
    "execution": { "numCPUs": 1, "numRuns": 1 },
    "settings": {
        "combination": {
            "exec_numMotes": [12]
        },
        "regular": {
            "exec_numSlotframesPerRun": 1000,
            "exec_minutesPerRun": null,
            "exec_randomSeed": 42,
            "secjoin_enabled": true,
            "app": "AppPeriodic",
            "app_pkPeriod": 60,
            "app_pkPeriodVar": 0.05,
            "app_pkLength": 90,
            "app_burstTimestamp": null,
            "app_burstNumPackets": 0,
            "rpl_of": "OF0",
            "rpl_daoPeriod": 60,
            "rpl_extensions": ["dis_unicast"],
            "fragmentation": "FragmentForwarding",
            "sixlowpan_reassembly_buffers_num": 1,
            "fragmentation_ff_discard_vrb_entry_policy": [],
            "fragmentation_ff_vrb_table_size": 50,
            "tsch_max_payload_len": 90,
            "sf_class": "SFNone",
            "tsch_slotDuration": 0.010,
            "tsch_slotframeLength": 101,
            "tsch_probBcast_ebProb": 0.33,
            "tsch_clock_max_drift_ppm": 30,
            "tsch_clock_frequency": 32768,
            "tsch_keep_alive_interval": 10,
            "tsch_tx_queue_size": 10,
            "tsch_max_tx_retries": 5,
            "radio_stats_log_period_s": 60,
            "conn_class": "K7",
            "conn_simulate_ack_drop": false,
            "conn_trace": "/path/to/fixed_12nodes.k7.gz",
            "conn_random_square_side": 2.000,
            "conn_random_init_min_pdr": 0.5,
            "conn_random_init_min_neighbors": 3,
            "phy_numChans": 16,
            "motes_eui64": []
        }
    },
    "logging": "all",
    "log_directory_name": "startTime",
    "post": ["python3 compute_kpis.py"]
}
```
exit=0
