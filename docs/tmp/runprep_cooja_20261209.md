Aşağıda 12 düğümlü, sabit koordinatlı **TSCH + 6TiSCH Minimal + RPL-Lite (OF0) + periyodik UDP (düğümler → root)** senaryosunu Cooja native mote (`TARGET=cooja`) üzerinde **headless** çalıştırmak için gereken tüm bilgiler ve ilgili kaynak satırları yer almaktadır.

---

### 1. Cooja'yı Headless Çalıştırma ve CLI Seçenekleri

#### Gradle Wrapper ile Çalıştırma
`tools/cooja` dizininden:
```bash
./gradlew run --args="--no-gui --contiki=/abs/path/repos/contiki-ng --logdir=/abs/path/out --random-seed=1 /abs/path/sim.csc"
```
Başka bir dizinden `-p` ile çağrılabilir ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L259-L279)):
- `run` görevi `--cooja $projectDir` argümanını otomatik ekler ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L261-L263)) ve çalışma dizinini (`user.dir`) korur ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L278)).

#### JAR ile Çalıştırma
`./gradlew build` komutu `build/libs/cooja.jar` (ve bağımlılıkları `build/libs/lib/` içine) üretir ([README.md](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/README.md#L14), [build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L191-L211)); `./gradlew fullJar` tüm bağımlılıkları tek jar'da (`build/libs/cooja-full.jar`) toplar ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L213-L233)).

> **Önemli JVM gereksinimleri:** Cooja bu sürümde **Java 25** kullanır ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L10-L16)) ve `ContikiMoteType` FFM (`Arena`) kullandığı için `--enable-native-access=ALL-UNNAMED` bayrağı gerekir ([build.gradle](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/build.gradle#L101-L103)):
```bash
java -Xms400M -Xmx2048M --enable-native-access=ALL-UNNAMED \
  -jar repos/contiki-ng/tools/cooja/build/libs/cooja.jar \
  --no-gui --cooja=/abs/path/repos/contiki-ng/tools/cooja \
  --contiki=/abs/path/repos/contiki-ng --logdir=/abs/path/out \
  --random-seed=1 /abs/path/sim.csc
```

#### CLI Seçenekleri ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L61-L158))
- `--no-gui` / `--gui` (`negatable = true`, [Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L71-L72)): `--no-gui` verildiğinde `java.awt.headless=true` ayarlanır ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L212-L214)), yoksa `logDir` oluşturulur ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L215-L223)), hız limiti kaldırılır ([Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L1168-L1170)) ve simülasyon bitince otomatik çıkılır (`0` = OK, `!=0` = FAIL, [Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L1144-L1187)).
- `--autostart` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L120-L121)): `--no-gui` ile zaten otomatik `true` olur (`options.autoStart || !options.gui`, [Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L265)).
- `--logdir=DIR` (varsayılan `.`, [Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L84-L85)): `COOJA.testlog` çıktı dizini.
- `--random-seed=SEED` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L114-L115)): `.csc` içindeki `<randomseed>` değerini ezer ([Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L1235-L1236)).
- `--contiki=DIR` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L96-L97)), `--cooja=DIR` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L102-L103)), `--config=FILE` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L108-L109)), `--nashorn-args=ARGS` (varsayılan `--language=es6`, [Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L90-L91)), `--no-log-color` ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L77-L79)).
- Konumsal `.csc` argümanları (`FILE[,key=val,...]`): Tek çalıştırmada çoklu simülasyon ve dosya başına `random-seed=...`, `logdir=...`, `autostart=...` geçersiz kılma desteklenir ([Main.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Main.java#L234-L270)).

#### `tests/` Altındaki Test Scriptlerinin Çağrı Şekli
Tüm simülasyon test dizinleri (örn. [tests/07-simulation-base/Makefile](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/Makefile#L1)) ortak [Makefile.simulation-test](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/Makefile.simulation-test#L42-L68) dosyasını dahil eder ve Cooja'yı şu şekilde çağırır ([Makefile.simulation-test](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/Makefile.simulation-test#L64-L68)):
```makefile
$(GRADLE) --no-watch-fs --parallel --build-cache -p $(CONTIKI)/tools/cooja run \
  -Dslf4j.provider=ch.qos.logback.classic.spi.LogbackServiceProvider \
  --args="--no-gui --contiki=$(realpath $(CONTIKI)) --logdir=$(dir $(realpath $<)) --random-seed=$$SEED $(realpath $^)"
```

---

### 2. Bir `.csc` Dosyasının Asgari Yapısı

Güncel şema sürümü `2023090101` ([Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L104)). `createSimulation()` içindeki zorunlu alanlar ([Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L1231-L1244)):
- `<title>`, `<randomseed>` (tamsayı veya `generated`), `<motedelay_us>` (mikrosaniye cinsinden başlangıç gecikmesi, örn. `1000000` veya `0`), `<radiomedium>`.
- **UDGM parametreleri** ([UDGM.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/radiomediums/UDGM.java#L343-L397)):
  - `<transmitting_range>`, `<interference_range>`, `<success_ratio_tx>`, `<success_ratio_rx>`.
- **`<motetype>` (`org.contikios.cooja.contikimote.ContikiMoteType`)** ([Simulation.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Simulation.java#L290-L305), [ContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/ContikiMoteType.java#L560-L585), [BaseContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/mote/BaseContikiMoteType.java#L245-L310)):
  - `<source>` **zorunlu** ([ContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/ContikiMoteType.java#L575-L578)); `[CONTIKI_DIR]` veya `[CONFIG_DIR]` makro yollarını destekler ([Cooja.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Cooja.java#L114-L117)). Firmware yolu otomatik `<source_dir>/build/cooja/<basename>.cooja` olarak türetilir ([BaseContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/mote/BaseContikiMoteType.java#L174-L181), [ContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/ContikiMoteType.java#L580)).
  - `<commands>` **zorunlu** ([ContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/ContikiMoteType.java#L581-L583)), örn. `$(MAKE) -j$(CPUS) udp-server.cooja TARGET=cooja`.
  - `<moteinterface>`: `Position`, `ContikiMoteID`, `ContikiRS232`, `ContikiRadio`, `ContikiClock`, `IPAddress` (eksik arayüzler için Cooja `COOJA_*=0` derleme bayrağı ekler, [ContikiMoteType.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/ContikiMoteType.java#L109-L119)).
- **`<mote>` konum ve ID'leri** ([Simulation.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/Simulation.java#L298-L300), [Position.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/interfaces/Position.java#L166-L199)):
  - Modern formatta `<mote>` doğrudan `<motetype>` içinde tanımlanır.
  - `Position`: `<pos x="10.0" y="20.0" />` (`z` isteğe bağlı, varsayılan `0.0`; eski `<x><y><z>` formatı da desteklenir).
  - `ContikiMoteID`: `<id>1</id>` … `<id>12</id>`.
- **`ScriptRunner` eklentisi** ([ScriptRunner.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/plugins/ScriptRunner.java#L434-L458), [LogScriptEngine.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/LogScriptEngine.java#L69-L170), [ScriptParser.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/script/ScriptParser.java#L55-L174)):
  - Headless modda `<active>true</active>` olmasa bile script otomatik etkinleştirilir ([ScriptRunner.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/plugins/ScriptRunner.java#L453-L455)). Harici dosya için `<scriptfile>...</scriptfile>` kullanılabilir ([ScriptRunner.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/plugins/ScriptRunner.java#L443-L446)).
  - `TIMEOUT(ms)` yalnızca süre verir (süre dolunca `TEST TIMEOUT` + çıkış kodu `1`); **sabit süreli veri toplama koşusu için** `TIMEOUT(ms, log.testOK());` kullanıldığında süre dolunca `TEST OK` ve çıkış kodu `0` döner ([ScriptParser.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/script/ScriptParser.java#L66-L75), [L140-L146](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/script/ScriptParser.java#L140-L146), [L166](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/script/ScriptParser.java#L166)). `TIMEOUT` yazılmazsa varsayılan 20 dk (`1200000` ms) kullanılır ([LogScriptEngine.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/LogScriptEngine.java#L69)).
  - `log.log(...)` headless modda `<logdir>/COOJA.testlog` dosyasına yazar ([LogScriptEngine.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/LogScriptEngine.java#L118-L124), [L164-L169](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/LogScriptEngine.java#L164-L169)). Her düğüm çıktısında `time` (µs), `id`, `msg`, `mote` değişkenleri güncellenir ([LogScriptEngine.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/LogScriptEngine.java#L86-L89)).

Asgari şablon:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<simconf version="2023090101">
  <simulation>
    <title>TSCH-OF0-UDP-12</title>
    <randomseed>1</randomseed>
    <motedelay_us>1000000</motedelay_us>
    <radiomedium>
      org.contikios.cooja.radiomediums.UDGM
      <transmitting_range>50.0</transmitting_range>
      <interference_range>100.0</interference_range>
      <success_ratio_tx>1.0</success_ratio_tx>
      <success_ratio_rx>1.0</success_ratio_rx>
    </radiomedium>
    <events><logoutput>40000</logoutput></events>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <description>Root</description>
      <source>[CONFIG_DIR]/udp-server.c</source>
      <commands>$(MAKE) -j$(CPUS) udp-server.cooja TARGET=cooja</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.IPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <mote>
        <interface_config>org.contikios.cooja.interfaces.Position<pos x="0.0" y="0.0" /></interface_config>
        <interface_config>org.contikios.cooja.contikimote.interfaces.ContikiMoteID<id>1</id></interface_config>
      </mote>
    </motetype>
    <!-- 2. motetype: udp-client.c ve ID 2..12 mote'ları -->
  </simulation>
  <plugin>
    org.contikios.cooja.plugins.ScriptRunner
    <plugin_config>
      <script>TIMEOUT(600000, log.testOK());
while (true) {
  log.log(time + " ID:" + id + " " + msg + "\n");
  YIELD();
}</script>
      <active>true</active>
    </plugin_config>
  </plugin>
</simconf>
```

#### Örnek Mevcut TSCH `.csc` Dosyaları
- **En iyi modern headless referans:** [19-cooja-rpl-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/19-cooja-rpl-tsch.csc#L1-L190) (9 düğümlü `ContikiMoteType`, `UDGM`, 6TiSCH Minimal `MAKE_WITH_ORCHESTRA=0`, `<pos x= y=/>`, `ScriptRunner`).
- **İki ayrı mote tipi (`udp-server` + `udp-client`) referansı:** [rpl-udp-cooja.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/rpl-udp-cooja.csc#L17-L106).
- **Diğer örnek:** [rpl-tsch-cooja.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/rpl-tsch-cooja.csc#L1-L60) (eski format, `ScriptRunner` içermez).

---

### 3. Firmware: TSCH + 6TiSCH Minimal + RPL-Lite + OF0 Yapılandırması

#### Makefile
- **`MAKE_MAC = MAKE_MAC_TSCH`** (**dikkat:** `MAC_TSCH` değil, tam adı `MAKE_MAC_TSCH` — [Makefile.include](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/Makefile.include#L284), [L301-L304](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/Makefile.include#L301-L304); `-DMAC_CONF_WITH_TSCH=1` ekler ve `os/net/mac/tsch` modülünü dahil eder). Örnek: [examples/6tisch/simple-node/Makefile](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/Makefile#L21).
- **`MAKE_ROUTING = MAKE_ROUTING_RPL_LITE`**: IPv6 (`MAKE_NET = MAKE_NET_IPV6`, varsayılan) ile zaten varsayılandır ([Makefile.include](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/Makefile.include#L322), [L349-L363](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/Makefile.include#L349-L363)).
- **6TiSCH Minimal**: `orchestra` modülü eklenmediği sürece `BUILD_WITH_ORCHESTRA` tanımsızdır; bu durumda `TSCH_SCHEDULE_WITH_6TISCH_MINIMAL` otomatik `1` olur ([tsch-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-conf.h#L320-L324)) ve `tsch_schedule_create_minimal()` otomatik olarak Slotframe 0'ı (uzunluk `TSCH_SCHEDULE_DEFAULT_LENGTH`) ve `(timeslot=0, channel_offset=0)` adresinde tek bir paylaşımlı `TX|RX|SHARED|TIME_KEEPING` advertising hücresi oluşturur ([tsch.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch.c#L583-L584), [L710-L712](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch.c#L710-L712), [tsch-schedule.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-schedule.c#L533-L549)).

#### `project-conf.h` Makroları
```c
/* 1. 6TiSCH Minimal slotframe uzunluğu (varsayılan 7; simple-node'da 3) */
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 1
#define TSCH_SCHEDULE_CONF_DEFAULT_LENGTH      7

/* 2. Timeslot uzunluğu: 10 ms (zaten varsayılan) */
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING      tsch_timeslot_timing_us_10000

/* 3. RPL-Lite OF0 seçimi — İKİ MAKRO BİRLİKTE ŞARTTIR! */
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0
#define RPL_CONF_SUPPORTED_OFS                 {&rpl_of0}

/* 4. Time source: RPL tercihli ebeveynine bağla (varsayılan 0, önerilen) */
#define TSCH_CONF_AUTOSELECT_TIME_SOURCE       0

/* 5. TSCH otomatik başlatma (varsayılan 1) */
#define TSCH_CONF_AUTOSTART                    1
```
Kaynak doğrulamaları:
- `TSCH_SCHEDULE_CONF_DEFAULT_LENGTH`: varsayılan `7` ([tsch-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-conf.h#L336-L340)); `simple-node` örneğinde `3` ([examples/6tisch/simple-node/project-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/project-conf.h#L59)).
- `TSCH_CONF_DEFAULT_TIMESLOT_TIMING`: varsayılan `tsch_timeslot_timing_us_10000` ([tsch-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-conf.h#L447-L451)), `TimeslotLength = 10000` µs ([tsch-timeslot-timing.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-timeslot-timing.c#L81-L94)).
- **OF0 kritik not**: `RPL_CONF_OF_OCP` varsayılanı `RPL_OCP_MRHOF` ([rpl-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-conf.h#L85-L89), [rpl-const.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-const.h#L90-L91)) ve **`RPL_CONF_SUPPORTED_OFS` varsayılanı yalnızca `{&rpl_mrhof}`** ([rpl-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-conf.h#L96-L100), [rpl-dag.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-dag.c#L57-L58)). `RPL_CONF_SUPPORTED_OFS` içine `&rpl_of0` eklenmezse düğümler OF0 DAG'ına katılamaz. Ayrıca `RPL_OF_OCP == RPL_OCP_OF0` olduğunda `RPL_MIN_HOPRANKINC` otomatik `256` olur ([rpl-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-conf.h#L360-L364)).
- **Time source ve RPL–TSCH entegrasyonu**: `TSCH_CONF_AUTOSELECT_TIME_SOURCE` varsayılanı `0`'dır ([tsch-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-conf.h#L128-L137)); çünkü `MAC_CONF_WITH_TSCH=1` iken `rpl-conf.h` otomatik olarak `RPL_CALLBACK_PARENT_SWITCH = tsch_rpl_callback_parent_switch` ve `RPL_CALLBACK_NEW_DIO_INTERVAL = tsch_rpl_callback_new_dio_interval` geri çağrılarını bağlar ([rpl-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-conf.h#L405-L415)).
- **Root ve TSCH Coordinator ayarı**:
  - Root düğümde `NETSTACK_ROUTING.root_start();` çağrılması yeterlidir (ayrı root firmware'i: [udp-server.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-server.c#L72); tek firmware içinde `if(node_id == 1)`: [examples/6tisch/simple-node/node.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/node.c#L64-L69)).
  - `rpl_dag_root_start()` ([rpl-dag-root.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/routing/rpl-lite/rpl-dag-root.c#L124-L155)) çalıştığında RPL DIO zamanlayıcısı `tsch_rpl_callback_new_dio_interval()` fonksiyonunu tetikler ve bu fonksiyon root için **otomatik olarak `tsch_set_coordinator(1)` çağırır** ([tsch-rpl.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-rpl.c#L112-L116)).
  - Eğer `TSCH_CONF_AUTOSTART 0` yapılırsa ([examples/6tisch/simple-node/project-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/project-conf.h#L55)), uygulama içinde `NETSTACK_MAC.on();` çağrılmalıdır ([tsch.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch.c#L1095-L1099), [examples/6tisch/simple-node/node.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/6tisch/simple-node/node.c#L69)).

---

### 4. Paket Gönderim Aralığı ve Root'ta Alımın Loglanması

- **Gönderim aralığı (`SEND_INTERVAL`)**: [udp-client.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-client.c#L17) içinde doğrudan `#define SEND_INTERVAL (10 * CLOCK_SECOND)` tanımlıdır (`#ifndef` koruması yoktur; proje kopyasında `#ifndef SEND_INTERVAL` ile `project-conf.h` veya `CFLAGS` üzerinden ayarlanabilir hale getirilebilir).
  - İlk bekleme rastgele `[0, SEND_INTERVAL)` aralığındadır ([udp-client.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-client.c#L59)).
  - Sonraki periyotlar ±1 sn jitter ile `SEND_INTERVAL - CLOCK_SECOND + (random_rand() % (2 * CLOCK_SECOND))` olarak kurulur ([udp-client.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-client.c#L86-L88)).
  - İstemci gönderim logu: `[INFO: App       ] Sending request <tx_count> to <root_ipv6>` ve payload `"hello <tx_count>"` ([udp-client.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-client.c#L73-L78)); her 10 pakette bir `Tx/Rx/MissedTx` özeti basar ([udp-client.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-client.c#L67-L70)).
- **Root'ta alımın loglanması**: [udp-server.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-server.c#L49-L65) içindeki `udp_rx_callback` şu formatta log basar (`LOG_MODULE "App"`, `LOG_LEVEL_INFO`, [udp-server.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-server.c#L36-L37), önek [log-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/sys/log-conf.h#L112)):
  ```text
  [INFO: App       ] Received request 'hello 0' from fd00::202:2:2:2
  ```
- **Tek yön (düğümler → root) uyarısı**: [udp-server.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-server.c#L39) içinde `#define WITH_SERVER_REPLY 1` aktiftir ve her pakete yankı yanıtı döner ([udp-server.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/examples/rpl-udp/udp-server.c#L60-L64)). Sadece **düğümler → root** trafiği isteniyorsa `WITH_SERVER_REPLY` `0` yapılmalıdır.

---

### 5. Energest Çıktısı (`simple-energest`)

- **Etkinleştirme**: Makefile'a `MODULES += os/services/simple-energest` eklenir. [module-macros.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/services/simple-energest/module-macros.h#L1-L2) otomatik olarak `BUILD_WITH_SIMPLE_ENERGEST 1` ve `ENERGEST_CONF_ON 1` tanımlar; [contiki-main.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/contiki-main.c#L207) `energest_init()` ve [contiki-main.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/contiki-main.c#L293-L295) `simple_energest_init()` çağrılarını otomatik yapar.
- **Periyot**: Varsayılan `CLOCK_SECOND * 60` (60 saniye); `project-conf.h` içinde `#define SIMPLE_ENERGEST_CONF_PERIOD (CLOCK_SECOND * 60)` ile değiştirilebilir ([simple-energest.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/services/simple-energest/simple-energest.h#L51-L55), [simple-energest.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/services/simple-energest/simple-energest.c#L115-L119)).
- **Log formatı** ([simple-energest.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/services/simple-energest/simple-energest.c#L53-L100), önek [log-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/sys/log-conf.h#L112)):
  ```text
  [INFO: Energest  ] --- Period summary #0 (60 seconds)
  [INFO: Energest  ] Total time  :   60000000
  [INFO: Energest  ] CPU         :   60000000/  60000000 (1000 permil)
  [INFO: Energest  ] LPM         :          0/  60000000 (0 permil)
  [INFO: Energest  ] Deep LPM    :          0/  60000000 (0 permil)
  [INFO: Energest  ] Radio Tx    :     123456/  60000000 (2 permil)
  [INFO: Energest  ] Radio Rx    :    2345678/  60000000 (39 permil)
  [INFO: Energest  ] Radio total :    2469134/  60000000 (41 permil)
  ```
  - Zaman birimi `ENERGEST_SECOND = RTIMER_SECOND` ([energest.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/sys/energest.h#L54-L56)) olup Cooja platformunda `1000000` tick/sn (1 µs) çözünürlüğündedir ([rtimer-arch.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/rtimer-arch.h#L41)).
  - **Cooja platformu Energest kısıtı**: [cooja-radio.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/dev/cooja-radio.c#L170-L180) ve [L249-L286](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/dev/cooja-radio.c#L249-L286) `ENERGEST_TYPE_LISTEN` ve `ENERGEST_TYPE_TRANSMIT` geçişlerini doğru izler (**Radio Tx / Rx / total duty cycle güvenilirdir**). Buna karşın [platform.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/platform.c#L123-L142) hiç `LPM`/`DEEP_LPM` geçişi yapmaz; `energest_init()` başında açılan `ENERGEST_TYPE_CPU` ([energest.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/sys/energest.c#L58)) hep açık kalır (**CPU daima 1000 permil, LPM=0, Deep LPM=0**).

---

### 6. Cooja Native Platformda TSCH Kısıtları ve Mevcut Testler

#### `tests/` Altındaki Cooja Platformlu TSCH Testleri
Evet, CI'da aktif çalışan çok sayıda `ContikiMoteType` (`TARGET=cooja`) TSCH testi vardır:
- **RPL + TSCH (6TiSCH Minimal / Orchestra / Security):**
  - [tests/07-simulation-base/19-cooja-rpl-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/19-cooja-rpl-tsch.csc) (6TiSCH Minimal)
  - [20-cooja-rpl-tsch-orchestra.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/20-cooja-rpl-tsch-orchestra.csc), [21-cooja-rpl-tsch-security.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/21-cooja-rpl-tsch-security.csc), `24..28-cooja-rpl-tsch-orchestra-*.csc`, `30-rpl-tsch-orchestra-*.csc`
- **NullNet TSCH:** [04-nullnet-broadcast-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/04-nullnet-broadcast-tsch.csc), [06-nullnet-unicast-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/06-nullnet-unicast-tsch.csc)
- **IPv6 Ping + TSCH (+RPL):** `tests/09-ipv6/{03,04,07,08,10,12}-ping-*-tsch-*.csc` (örn. [04-ping-ula-tsch-w-rpl.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/09-ipv6/04-ping-ula-tsch-w-rpl.csc))
- **IEEE 802.15.4 / 6top / Queue:** [02-tsch-flush-nbr-queue.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/13-ieee802154/02-tsch-flush-nbr-queue.csc), `03..08-cooja-test-sixtop*.csc`
- **Border Router + TSCH:** [02-border-router-cooja-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/17-tun-rpl-br/02-border-router-cooja-tsch.csc)

#### Teknik Özellikler ve Kısıtlar
1. **Saat sapması (clock drift) simüle edilmez**: `ContikiClock` sabit `deviation = 1.0` döndürür ve `setDeviation()` desteklenmez ([ContikiClock.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/interfaces/ContikiClock.java#L108-L116)); yalnızca başlangıç ofseti (`motedelay_us`) ve 1 ms yuvarlamalı drift vardır ([ContikiClock.java](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tools/cooja/java/org/contikios/cooja/contikimote/interfaces/ContikiClock.java#L93-L95)). Gerçek kristal drift testleri Z1 üzerinde yapılır (örn. `26-tsch-drift-z1.csc`).
2. **Cycle-accurate değil ama TSCH uyumlu**: Native proses yürütmesi 0 simülasyon süresi alır ([doc/platforms/cooja.md](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/doc/platforms/cooja.md#L3-L5)). 64-bit 1 MHz `rtimer` ([contiki-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/contiki-conf.h#L108), [rtimer-arch.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/rtimer-arch.h#L41)), `RTIMER_BUSYWAIT_UNTIL_ABS` içinde `cooja_mt_yield()` ([rtimer-arch.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/rtimer-arch.h#L55-L63)) ve Cooja'ya özel `RTIMER_GUARD = 0u` ([tsch-slot-operation.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/os/net/mac/tsch/tsch-slot-operation.c#L100-L102)) sayesinde TSCH slot zamanlaması stabil çalışır.
3. **Radyo modeli**: TSCH açıkken `COOJA_SIMULATE_TURNAROUND` otomatik `0` olur ([cooja-radio.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/dev/cooja-radio.h#L42)) ve `RADIO_DELAY_BEFORE_TX/RX/DETECT = 0` ([contiki-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/contiki-conf.h#L114-L116)). Kanal atlama (`RADIO_PARAM_CHANNEL`) tam desteklidir ([cooja-radio.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/dev/cooja-radio.c#L435-L443)); donanım adres filtresi/auto-ACK desteklenmez ([cooja-radio.c](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/dev/cooja-radio.c#L415-L425)), TSCH zaten yazılım poll modunu kullanır.
4. **CPU/LPM Energest ölçümü yok**: Yalnızca radyo TX/RX süreleri anlamlıdır (Bölüm 5).
5. **Derleme izolasyonu**: Aynı dizinde farklı derleme bayraklarıyla birden fazla `ContikiMoteType` tanımlanırsa `build/cooja/` çakışmasını önlemek için `<commands>` başına `$(MAKE) TARGET=cooja clean` eklenmelidir (bkz. [19-cooja-rpl-tsch.csc](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/tests/07-simulation-base/19-cooja-rpl-tsch.csc#L21-L22)); `udp-server.c` ve `udp-client.c` aynı bayrakları paylaşıyorsa paralel derleme güvenlidir. Cooja varsayılan tablo boyutları (`NETSTACK_MAX_ROUTE_ENTRIES=300`, `NBR_TABLE_CONF_MAX_NEIGHBORS=300`, `QUEUEBUF_CONF_NUM=64`, [contiki-conf.h](file:///home/ayhan/tsch_poc_workspace/repos/contiki-ng/arch/platform/cooja/contiki-conf.h#L81-L91)) 12 düğüm için fazlasıyla yeterlidir.
exit=0
