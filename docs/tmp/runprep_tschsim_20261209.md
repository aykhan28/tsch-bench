## Soru 1

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/config.mjs` | `POSITIONING_LAYOUT`, `POSITIONING_NUM_NODES` | `source/config.mjs:233-244` | `POSITIONING_LAYOUT` varsayılanı `"Star"` olup yalnızca `"Star"`, `"Line"`, `"Grid"`, `"Mesh"` desteklenir; `"Manual"` seçeneği **NOT FOUND** (`source/generate_network.mjs:318-344` bilinmeyen düzende `ERROR` basar). `NODE_TYPES` verilmezse `POSITIONING_NUM_NODES = 7` adet düğüm otomatik yaratılır. | [VERIFIED] |
| `source/simulator.mjs` | `parse_position`, `construct_simulation` | `source/simulator.mjs:143-165` | Sabit koordinatlar üst düzey `POSITIONS` (`:308-314`) veya `NODE_TYPES[i].POSITIONS` (`:299-306`) dizisinde `{"ID": int, "X": float, "Y": float}` öğeleriyle verilir; doluysa `positions_set_manually = true` olur ve `generate_network()` atlanır (`:316-327`). Birim metredir (`source/utils.mjs:60-66` Öklid uzaklığı doğrudan `UDGM_TRANSMIT_RANGE_M = 50.0` m ve `LOGLOSS_TRANSMIT_RANGE_M = 200.0` m ile kıyaslanır). | [VERIFIED] |
| `source/simulator.mjs` | `construct_simulation` (`CONNECTIONS`, `FROM_ID`/`TO_ID`) | `source/simulator.mjs:407-468` | `LINKS` anahtarı **NOT FOUND**; yalnızca seçili düğüm çiftleri arasında yönlü bağ tanımlamak için üst düzey `CONNECTIONS` dizisinde `FROM_ID` ve `TO_ID` verilir (`*NODE_TYPE` verilmezse tekil yönlü bağ eklenir ve `:483-494` otomatik tam-graf `LogisticLoss` devre dışı kalır). Unicast ACK dönüş bağı `network.get_link(to_id, this.id)` (`source/node.mjs:1621`) aradığından her çift için hem `A->B` hem `B->A` açıkça listelenmelidir (`NODE_TYPES[i].CONNECTIONS` `:344-372` tip bazlı kartezyen çiftler üretir). | [VERIFIED] |
| `source/link_model.mjs` | `create_link`, `Link` | `source/link_model.mjs:515-545` | Her `CONNECTIONS` öğesinde `LINK_MODEL` (varsayılan `"Fixed"`; diğerleri `"UDGM"`, `"LogisticLoss"`, `"PisterHack"`), `LINK_QUALITY` (varsayılan `1.0`; `[0.0, 1.0]` skaler veya kanal-bazlı nesne `{"15": 1.0, ...}`, `:59-93`) ve `RSSI` (varsayılan `-70` dBm, `:71,520`) kullanılır. Dikkat: `"LINK_QUALITY" in connection` doğruysa `LINK_MODEL` ne olursa olsun `Fixed` `Link` oluşturulur (`:518-523`). | [VERIFIED] |
| `source/link_model.mjs` | `UnitDiskGraphLink`, `initialize` (`UDGM_*`) | `source/link_model.mjs:171-216` | `LINK_MODEL: "UDGM"` için üst düzey sabitler `UDGM_TRANSMIT_RANGE_M = 50.0` m, `UDGM_RX_SUCCESS = 1.0`, `UDGM_CONSTANT_LOSS = false` ve `TX_POWER_DBM = 0` dBm'dir (`:552,568-570`). `d <= R` içinde `UDGM_CONSTANT_LOSS = true` ise sabit `UDGM_RX_SUCCESS`, `false` ise `1 - (d/R)^2 * (1 - UDGM_RX_SUCCESS)` PDR uygulanır; RSSI `TX_POWER_DBM + (-10) + (d/R) * (-95 - (-10))` dBm olur (`:167-168,196`). | [VERIFIED] |
| `source/link_model.mjs` | `TraceManager.parse_trace`, `modify_link`, `load_trace_file` | `source/link_model.mjs:359-403` | `TRACE_FILE` (`.gz` destekli, `:480-483`) `CONNECTIONS` ile uyumsuzdur (`source/simulator.mjs:100-103` `CONNECTIONS`'ı yoksayar). İlk 2 satır (JSON meta + CSV başlık) atlanır; kalan `datetime,src,dst,channel,mean_rssi,pdr,tx_count` (≥7 alan) satırlarında 0-indeksli `src`/`dst` değerlerine `+1` eklenir (`:385-386`), `channel = -1` tüm kanalları hedefler ve bağlar `LINK_MODEL: "Fixed"` ile kurulur (`:422-459`). | [VERIFIED] |
| `examples/line/config-manual.json` | `CONNECTIONS` (`FROM_ID`/`TO_ID`) | `examples/line/config-manual.json:11-30` | Yalnızca belirli düğüm çiftleri arasında sabit PDR/RSSI (`RSSI: -80`, `LINK_QUALITY: 0.95`, `LINK_MODEL: "Fixed"`) tanımlayan 10 düğümlü yönlü çizgi topolojisi örneğidir. | [VERIFIED] |

### Komut/şema

`examples/mesh/config-manual.json:1-24` birebir alıntısı:

```json
{
    "SIMULATION_DURATION_SEC": 600,
    "NODE_TYPES": [
        {
            "NAME": "node",
            "START_ID": 1,
            "COUNT": 10,
            "CONNECTIONS" : [{"NODE_TYPE": "node", "LINK_MODEL" : "LogisticLoss"}],
            "APP_PACKETS": {"APP_PACKET_PERIOD_SEC": 10, "TO_ID": 1}
        }
    ],
    "POSITIONS": [
        {"ID": 1, "X": -35.48795617439229, "Y": 1.2947804415850492},
        {"ID": 2, "X": -3.8378407998081996, "Y": 35.34384739975304},
        {"ID": 3, "X": 52.908873480447184, "Y": -2.967356449807018},
        {"ID": 4, "X": -30.041522043006577, "Y": -51.99668761781551},
        {"ID": 5, "X": 36.23180283240772, "Y": -53.2660500378449},
        {"ID": 6, "X": 77.91409927413568, "Y": -0.24787960408874446},
        {"ID": 7, "X": -2.4588488012306247, "Y": -83.47276426407818},
        {"ID": 8, "X": 93.26951367782704, "Y": -32.46634073582364},
        {"ID": 9, "X": -58.875951003194224, "Y": 83.3993636747067},
        {"ID": 10, "X": -106.26429626833654, "Y": 5.315408476284129}
    ]
}
```

## Soru 2

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/config.mjs` | `APP_PACKET_SIZE`, `APP_PACKET_PERIOD_SEC`, `APP_WARMUP_PERIOD_SEC`, `APP_COOLDOWN_PERIOD_SEC`, `APP_PACKETS_GENERATE_ALWAYS` | `source/config.mjs:218-226` | Varsayılan uygulama parametreleri: `APP_PACKET_SIZE = 100` B (IP/MAC başlığı hariç), `APP_PACKET_PERIOD_SEC = 60` s (`0` = kapalı), `APP_WARMUP_PERIOD_SEC = 100` s, `APP_COOLDOWN_PERIOD_SEC = 0` s, `APP_PACKETS_GENERATE_ALWAYS = false`. Üst düzey ayarlar `NODE_TYPES` kopyalarına miras kalır ve düğüm tipi düzeyinde geçersiz kılınabilir (`source/simulator.mjs:260-263`). | [VERIFIED] |
| `source/simulator.mjs` | `construct_simulation` (`APP_PACKETS`, `TO_ID`, `TO_TYPE`) | `source/simulator.mjs:374-403` | `NODE_TYPES[i].APP_PACKETS` içinde hedef `TO_TYPE` (o tipteki tüm farklı düğümler) veya `TO_ID` (varsayılan `ROOT_NODE_ID = 1`; `-1` = belirsiz) ile seçilir ve `from_node_id === to_node_id` (kök→kök) atlanır. `NODE_TYPES` boşsa `:329-335` düğüm `2..N`'den düğüm `1`'e otomatik `PacketSource` oluşturur; `NODE_TYPES` tanımlıysa `APP_PACKETS` ilgili düğüm tipinin içinde verilmelidir. | [VERIFIED] |
| `source/packet_source.mjs` | `PacketSource.constructor` | `source/packet_source.mjs:46-75` | `APP_PACKETS` alt nesnesinden `APP_PACKET_PERIOD_SEC`, `IS_QUERY` (varsayılan `false`) ve `APP_COOLDOWN_PERIOD_SEC` okunur. İki kod hatası nedeniyle `APP_PACKET_SIZE` (`:63-65` `this.size` yazar ama `:113` `this.length` kullanır) ve `APP_WARMUP_PERIOD_SEC` (`:57` `this.timer_time` ataması `:69-71`'den önce yapılır) `APP_PACKETS` içinde değil üst düzey veya `NODE_TYPES[i]` içinde verilmelidir. | [VERIFIED] |
| `source/packet_source.mjs` | `PacketSource.constructor`, `generate`, `next_packet_period` | `source/packet_source.mjs:88-95` | `this.is_randomized = true` (`:52`) sabit kodlanmıştır (yapılandırılabilir jitter/varyans anahtarı **NOT FOUND**). İlk paket `warmup_period + rng.random() * period` anında üretilir; ardından `:133-152` periyodun kalanını bekleyip yeni periyotta `[0, period)` uniform rastgele an seçerek her periyotta kaymasız tam 1 paket üretir (bitişten önceki `APP_COOLDOWN_PERIOD_SEC` s içinde `:98-102` üretim durur). | [VERIFIED] |
| `source/packet_source.mjs` | `PacketSource.generate` | `source/packet_source.mjs:97-124` | `APP_PACKETS_GENERATE_ALWAYS = false` (varsayılan) iken üretim yalnızca `this.source.routing.is_joined()` (`RPL`: `state >= DAG_JOINED`, `source/routing_rpl.mjs:447-449`, yani TSCH+RPL ebeveyn seçimi sonrası) doğruysa gerçekleşir; öncesinde paket hiç üretilmez (`skipping generation of a packet`, `stats_app_num_tx` artmaz). `APP_PACKETS_GENERATE_ALWAYS = true` (`EMULATE_6TISCHSIM` ile uyumsuz, `source/simulator.mjs:95-98`) iken katılım beklenmeden `add_app_packet()` çağrılır. | [VERIFIED] |
| `source/node.mjs` | `Node.add_app_packet`, `Node.add_packet` | `source/node.mjs:672-708` | Katılım öncesi `APP_PACKETS_GENERATE_ALWAYS = true` ile üretilen paketler **kuyruğa girmez, doğrudan düşer**: `stats_app_num_tx += 1` sonrası rota yoksa (`nexthop_id == null`, `:680-689`) `stats_app_num_routing_drops += 1`, TSCH'e katılmamışsa (`!this.has_joined`, `:699-708`) `stats_app_num_other_drops += 1` artırılır. | [VERIFIED] |

## Soru 3

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/log.mjs` | `ERROR`, `WARNING`, `INFO`, `DEBUG`, `log` | `source/log.mjs:41-112` | Seviyeler `ERROR = 1`, `WARNING = 2`, `INFO = 3`, `DEBUG = 4`; satır formatı `` `asn=${sasn}\tid=${node_s}\t${topic}\t${msg}` `` (`:102`; `sasn` ≥5 krk, `node_s` 4 krk veya `"-1  "`). `ERROR` `"error: "`, `WARNING` `"warning: "` öneki alır; modül seviyesi sırasıyla `config.LOG_LEVELS[topic]`, `LOG_LEVELS_DEFAULT[topic]` (`Main/App/Node/TSCH/RPL/Link/Mobility` hepsi varsayılan `3`, `source/config.mjs:278-287`) ve `LOG_LEVEL_DEFAULT_NOTOPIC = 3`'ten çözülür. | [VERIFIED] |
| `source/main.mjs` | `main` (`SAVE_RESULTS`, `LOG_FILE`) | `source/main.mjs:70-108` | `SAVE_RESULTS = true` ve `LOG_FILE = null` (varsayılan, `source/config.mjs:276,289`) iken loglar `dirnames.results_dir` içine ana koşuda `log.txt`, çocuk koşularda `log_${SIMULATION_RUN_ID}.txt` olarak eklenir (`source/log.mjs:108-110`). `LOG_FILE` açıkça verilirse `SAVE_RESULTS = false` olsa bile yazılır (göreli yol `CONFIG_FILE` dizinine göre çözülür) ve koşu başında varsa `unlinkSync` ile temizlenir. | [VERIFIED] |
| `source/packet_source.mjs` | `PacketSource.generate` (app üretim) | `source/packet_source.mjs:112-123` | **INFO (3), `App`** (varsayılan basılır): `` `generate a packet, seqnum=${packet.seqnum} for=${this.destination_id}` `` (`:119`). Katılım yoksa **INFO (3), `App`**: `` `skipping generation of a packet, for=${this.destination_id}` `` (`:122`). | [VERIFIED] |
| `source/node.mjs` | `Node.rx_packet_network_layer` (app kökte alım) | `source/node.mjs:912-936` | **INFO (3), `App`** (varsayılan basılır): `` `rx app packet seqnum=${packet.seqnum} from=${effective_source.id}` `` (`:929`); mükerrer alım **WARNING (2), `App`**: `` `rx duplicate app packet seqnum=${packet.seqnum} from=${packet.source.id}` `` (`:916`). Sorgu modunda `:922` `rx app request ...` ve `:927` `rx app response ...` (INFO) basılır. | [VERIFIED] |
| `source/node.mjs` | `Node.tsch_associate`, `leave_network`, `rx_eb` | `source/node.mjs:988-1005` | TSCH katılım **INFO (3), `TSCH`** (varsayılan basılır): `` `joined/associated at ${round_to_ms(sec)} on receiving an EB packet from ${eb.lasthop_id}` `` (`:999`; kök için `:273` INFO/`Node`: `"becomes TSCH coordinator"`). Desync ayrılma **WARNING (2), `Node`** (`:419`, varsayılan basılır, `"warning: "` önekli): `` `leaving network, did not resynchronize with the time source for seconds=${this.config.MAC_DESYNC_THRESHOLD_SEC}` ``; yüksek JP ayrılma **WARNING (2), `TSCH`** (`:976`): `` `EB join priority too high (${join_priority}), leaving the network` ``. | [VERIFIED] |
| `source/node.mjs` | `Node.eb_timer_callback`, `get_packet_for_tx_cell`, `rx_packet_link_layer` | `source/node.mjs:315-323` | EB kuyruğa ekleme **DEBUG (4), `TSCH`** (`:320`): `"add a new EB packet"`; fiziksel slot gönderim seçimi **DEBUG (4), `TSCH`** (`:1186`): `` `will tx an EB packet on channel ${channel}` ``; EB alımı **DEBUG (4), `TSCH`** (`:1038`): `` `rx EB from ${packet.lasthop_id}` ``. **Varsayılan INFO (3) seviyesinde hiçbir EB olayı basılmaz** (`LOG_LEVELS: {"TSCH": 4}` gerekir). | [VERIFIED] |
| `source/routing_rpl.mjs` | `RPL.dio_output`, `dio_input`, `dis_output`, `dis_input` | `source/routing_rpl.mjs:1598-1632` | Tümü **INFO (3), `RPL`** (varsayılan basılır): DIO TX (`:1599`) `` `DIO output to ${destination_id}` ``, DIO RX (`:1630`) `` `DIO input from ${packet.source.id}` ``, DIS TX (`:1698`) `` `DIS output to ${destination_id}` ``, DIS RX (`:1715`) `` `received a DIS from ${packet.source.id}` `` (`DAG_UNUSED` iken `:1711` WARNING: `` `dis_input: not in an instance yet, discard` ``). Leaf düğümde broadcast DIO `:1599`'da loglandıktan sonra `:1607-1610`'da iptal edilir. | [VERIFIED] |
| `source/routing_rpl.mjs` | `RPL.dao_output`, `dao_input`, `dao_ack_output`, `rpl_process_dao_ack` | `source/routing_rpl.mjs:1634-1674` | DAO TX **INFO (3), `RPL`** (`:1635`, varsayılan basılır): `` `DAO output` `` (storing-mode ara yönlendirme `:781-788` `icmp6_send` çağırır, bu logu basmaz); DAO RX **INFO (3), `RPL`** (`:1665`): `` `DAO input from ${packet.lasthop_id}` ``. DAO-ACK TX (`:1677`, INFO) `` `DAO ACK output ${sequence} ${status}` `` ve alımda `:793` (INFO) `` `got DAO ACK seqno ${sequence} (our ${this.dao_last_seqno}), status ${status}` `` basılır (`:1686` `DAO ACK input from ...` DEBUG'dur). | [VERIFIED] |

## Soru 4

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/simulator.mjs` | `PERIODIC_TIMER_SEC`, `periodic_bookeeping`, `construct_simulation` | `source/simulator.mjs:72-85` | Periyot sabit kodlu `PERIODIC_TIMER_SEC = 60` s'dir (config'ten değiştirilemez). `construct_simulation()` içinde `time.add_timer(PERIODIC_TIMER_SEC, true, null, periodic_bookeeping)` (`:185`) ile her 60 s'de bir (`t = 60, 120, ...` s) `networknode.periodic_process()` çağrılır. | [VERIFIED] |
| `source/node.mjs` | `periodic_process` | `source/node.mjs:1819-1835` | Her düğüm için koşulsuz olarak `log.log(log.INFO, node, "TSCH", "stats: " + JSON.stringify(obj))` çağrılır (`idle_listen`, `channel_scan`, `rx_data`, `rx_data_tx_ack`, `tx_data`, `tx_data_rx_ack`). Tek basılma koşulu `"TSCH"` log seviyesinin `>= INFO` (`3`) olmasıdır (varsayılan `3` olduğundan her 60 s'de tüm düğümler için basılır). | [VERIFIED] |
| `source/node.mjs` | `Node.reset_stats` | `source/node.mjs:190-204` | Tüm 6 alan **kümülatiftir** (periyodik sıfırlanmaz): `stats_slots_rx_idle`, `stats_slots_rx_scanning`, `stats_slots_rx_packet`, `stats_slots_rx_packet_tx_ack`, `stats_slots_tx_packet` ve `stats_slots_tx_packet_rx_ack` yalnızca düğüm yaratılırken `reset_stats()` içinde sıfırlanır. Pencereli analiz için `t_end` ve `t_start` log satırları arasındaki fark alınmalıdır. | [VERIFIED] |
| `source/node.mjs` | `Node.rx_packet_link_layer`, `schedule`, `commit_tx` | `source/node.mjs:1037-1067` | `schedule()` RX slotunda `stats_slots_rx_idle += 1` (`:1372`) ve taramada `stats_slots_rx_scanning += 1` (`:1239`), `commit_tx()` `tx_packet`/`tx_packet_rx_ack` (`:1385-1390`) artırır; veri/kontrol alımında `:1049` `rx_idle -= 1` düşüp `rx_packet` veya `rx_packet_tx_ack` artırır. Katılmış düğümde EB alımı `:1037-1041`'de erken döndüğü için `idle_listen` sayacında kalır (`rx_data`'ya eklenmez). | [VERIFIED] |

## Soru 5

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/simulator.mjs` | `finish_simulation` (`stats.json` / `stats_<id>.json`) | `source/simulator.mjs:553-569` | `SAVE_RESULTS = true` iken simülasyon bitişinde tek kez `network.aggregate_stats()` çağrılır ve ana koşuda `stats.json`, çocuk koşularda `stats_${SIMULATION_RUN_ID}.json` dosyasına yazılır. Tüm alanlar **tüm koşu boyunca kümülatiftir** (pencereli ara JSON dökümü yoktur). | [VERIFIED] |
| `source/node.mjs` | `Node.aggregate_stats` (app, TSCH, join) | `source/node.mjs:1742-1773` | Düğüm alanları: `app_num_tx`, `app_num_replied`, `app_num_endpoint_rx` (kaynak düğümün istatistiğine yazılır, `:932`), `app_num_lost`, `app_reliability` (%), 5 drop sayacı (`app_num_{queue,tx_limit,routing,scheduling,other}_drops`), `tsch_eb_tx`, `tsch_eb_rx`, `tsch_keepalive_tx`, `tsch_keepalive_rx`. `tsch_join_time_sec` (`:1793`, ilk katılım s veya `null`; yeniden katılımda ilk değer korunur, `:1002-1004`) ve `tsch_num_parent_changes` (`:1794`) kümülatiftir. | [VERIFIED] |
| `source/node.mjs` | `Node.aggregate_stats` (MAC, slot, gecikme, enerji) | `source/node.mjs:1774-1815` | Diğer düğüm alanları: `mac_{tx,tx_unicast,acked,rx,rx_error,rx_collision,ack_error}`, `mac_parent_{tx_unicast,acked,rx}`, 6 `slots_*` toplamı, `app_latency_{min,avg,max}_s`, `app_latencies` (dizi), `radio_duty_cycle{,_joined}`, `charge{,_joined}_uc`, `avg_current{,_joined}_uA`, `rx_collisions` (`source/collision_analyzer.mjs:87-100`). `:1796-1797`'deki `routing_num_tx`/`routing_num_rx` `undefined` olup JSON'da düşer; `:1814` `...this.routing.stats_get()` alanlarını ekler. | [VERIFIED] |
| `source/routing_rpl.mjs` | `RPL.stats_get` (DIO/DAO/DIS sayaçları) | `source/routing_rpl.mjs:1720-1727` | Bireysel DIO/DAO/DIS sayaç alanları `stats_*.json`'da **NOT FOUND**: `RPL` dahili olarak `stats_dio_{tx,rx}`, `stats_dis_{tx,rx}`, `stats_dao_{tx,rx,fwd}`, `stats_dao_ack_{tx,rx}` (`:263-271`) tutsa da `stats_get()` bunları yalnızca kümülatif toplam `routing_tx` ve `routing_rx` olarak dışa aktarır. Ayrıca `routing_join_time_sec` (`:297,931-934`, ilk DODAG/ebeveyn zamanı s) ve `routing_num_parent_changes` yazılır. | [VERIFIED] |
| `source/network.mjs` | `Network.aggregate_stats` (`global-stats`) | `source/network.mjs:265-346` | Çıktı kökü `{"0": {"1": {...}, ..., "global-stats": {...}}}` yapısındadır; `global-stats` alanları: `app-packets-{sent,received,lost,replied}` (`total`), `mac-parent-{tx,acked}` (`total`), `current-consumed{,-when-joined}` (`mean` mA), `e2e-delivery` (delivery/loss %), `e2e-latency` (`min`/`max`/`mean` s), `collision-stats`. Düğüm bazlı `tsch_eb_*`, `routing_*` ve join zamanları `global-stats`'a yazılmaz. | [VERIFIED] |
| `source/main.mjs` | `finish`, `aggregate_global_stats` (`stats_merged.json`) | `source/main.mjs:279-295` | `SAVE_RESULTS = true` iken tek koşuda bile `stats.json` (ve çoklu koşuda `stats_1..N-1.json`) okunup `stats_merged.json` olarak kaydedilir; `SIMULATION_NUM_RUNS > 1` olduğunda koşular arası birleştirilmiş `aggregate-stats` (`:164-267`) eklenir. | [VERIFIED] |

## Soru 6

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/config.mjs` | `SIMULATION_SEED`, `SIMULATION_NUM_RUNS`, `SAVE_RESULTS`, `RESULTS_DIR` | `source/config.mjs:99-106` | `SIMULATION_SEED` (varsayılan `0`) ve `SIMULATION_NUM_RUNS` (varsayılan `1`) üst düzey JSON anahtarı olarak verilir; CLI'dan seed geçme seçeneği **NOT FOUND**. Çıktı kaydı üst düzey `SAVE_RESULTS = true` ve `RESULTS_DIR = null` (`:289-291`) ile yönetilir. | [VERIFIED] |
| `source/simulator.mjs` | `construct_simulation` (`random.rng.seed`) | `source/simulator.mjs:197-200` | Simülasyon başlatılırken `random.rng.seed(config.SIMULATION_SEED)` çağrılır (`source/random.mjs:49-53` multiply-with-carry PRNG: `m_w = (123456789 + i) & 0xffffffff`, `m_z = (987654321 - i) & 0xffffffff`). Çoklu koşuda her çocuk işlem `SIMULATION_SEED += SIMULATION_RUN_ID` (`source/main.mjs:61-63`) alır; `SIMULATION_NUM_RUNS = 1` iken yalnızca ana işlem (`RUN_ID = 0`) çalışır ve birebir config seed'i kullanılır. | [VERIFIED] |
| `tsch-sim.sh` | CLI başlatıcı | `tsch-sim.sh:6-26` | Tek koşu komutu `./tsch-sim.sh <config.json>` şeklindedir (dizin verilirse otomatik `/config.json` eklenir, `:12-14`). Betik config yolunu `realpath` ile mutlaklaştırır, `repos/tsch-sim` dizinine geçer ve `$NODE --harmony --experimental-modules $NODE_ARGUMENTS source/main.mjs "$CONFIG_FILE" $*` çalıştırır. | [VERIFIED] |
| `source/dirnames.mjs` | `dirnames.results_dir` | `source/dirnames.mjs:48-61` | `RESULTS_DIR` `null` (varsayılan) iken çıktı klasörü `<repo_kökü>/results/<YYYY-MM-DD_HH-MM-SS>` (yerel saat) olarak üretilir (`:50-53`). `RESULTS_DIR` verilirse mutlak yol doğrudan, göreli yol ise **`CONFIG_FILE` dosyasının bulunduğu dizine göre** (`path.join(path.dirname(config.CONFIG_FILE), results_dir)`) çözülür (`:54-59`). | [VERIFIED] |
| `source/main.mjs` | `main`, `finish` (`SIMULATION_NUM_RUNS = 1` çıktıları) | `source/main.mjs:70-88` | `SIMULATION_NUM_RUNS = 1` ve `SAVE_RESULTS = true` iken `results_dir` oluşturulur (`mkdirSync(..., {recursive: true})`) ve içine `log.txt` (`:85`), `<basename(CONFIG_FILE)>` (`:126-130`), `stats.json` (`source/simulator.mjs:563-568`), `stats_merged.json` (`:294`) ve `time_source_tree.dot` (`source/simulator.mjs:591-596`) yazılır (`POSITIONS` yoksa ayrıca `positions.json`, `source/generate_network.mjs:310-311`). | [VERIFIED] |

### Komut/şema

`tsch-sim.sh:11-26` birebir alıntısı:

```bash
CONFIG_FILE=$(realpath "$1")
if [ -d "$CONFIG_FILE" ] ; then
    CONFIG_FILE="$CONFIG_FILE/config.json"
fi
shift

cd `dirname "$0"`

if command -v nodejs &> /dev/null
then
    NODE=nodejs
else
    NODE=node
fi

$NODE --harmony --experimental-modules $NODE_ARGUMENTS source/main.mjs "$CONFIG_FILE" $*
```

## Soru 7

| file | symbol | lines | summary | tag |
| --- | --- | --- | --- | --- |
| `source/config.mjs` | `default_config` (`...config_struct`) | `source/config.mjs:297-306` | İstenen 13 anahtarın tamamı config JSON'da **üst düzey anahtar** olarak verilir (`...config_struct` ile global `config`'e birleşir). `source/simulator.mjs:260-263` her `NODE_TYPES` öğesine `config`'in kopyasını aktarır; ancak salt `config.<KEY>` okuyan anahtarlar yalnızca üst düzeyde etkilidir. | [VERIFIED] |
| `source/scheduler_6tisch_min.mjs` | `plugin_name`, `initialize`, `set_timings`, `node_init` | `source/scheduler_6tisch_min.mjs:103-137` | `SCHEDULING_ALGORITHM: "6tischMin"` (varsayılan `"Orchestra"`, `source/config.mjs:127`; salt üst düzey `source/simulator.mjs:205`) ve `TSCH_SCHEDULE_CONF_DEFAULT_LENGTH` (varsayılan `7`, istenen `11`) üst düzey verilir. `set_timings()` (`:45-55`) slot dizisi boyutunu üst düzey `config.TSCH_SCHEDULE_CONF_DEFAULT_LENGTH`'ten, `node_init()` slotframe uzunluğunu `node.config`'den okur (tek paylaşımlı `RX\|TX\|SHARED` + `ADVERTISING` hücresi, `ts=0`, `co=0`). | [VERIFIED] |
| `source/config.mjs` | `MAC_HOPPING_SEQUENCE`, `MAC_MAX_RETRIES`, `MAC_QUEUE_SIZE`, `MAC_MAX_BE` | `source/config.mjs:139-168` | Üst düzey MAC anahtarları (`node.config`'e miras kalır): `MAC_HOPPING_SEQUENCE` (varsayılan `"TSCH_HOPPING_SEQUENCE_4_4"`; hazır isimler `16_16`, `4_16`, `4_4`, `2_2`, `1_1`, `64_64` veya özel kanal dizisi `[16, ...]`, `source/utils.mjs:212-236`), `MAC_MAX_RETRIES = 7` (`tx_limit = 8`, `source/node.mjs:1651`), `MAC_QUEUE_SIZE = 16` (`source/node.mjs:751`), `MAC_MAX_BE = 5` (`MAC_MIN_BE = 1`, `source/node.mjs:536`). | [VERIFIED] |
| `source/config.mjs` | `MAC_KEEPALIVE_TIMEOUT_SEC`, `MAC_DESYNC_THRESHOLD_SEC` | `source/config.mjs:170-174` | Üst düzey zamanlayıcı anahtarları (`node.config`'e miras kalır): `MAC_KEEPALIVE_TIMEOUT_SEC = 60` s (ilk katılımda yarısı `30` s, `source/node.mjs:1008`; `0` = kapalı) ve `MAC_DESYNC_THRESHOLD_SEC = 120` s (`0` = kapalı; aşımda `leave_network()` çağrılır, `source/node.mjs:365-421`). | [VERIFIED] |
| `source/routing_rpl.mjs` | `initialize` (`RPL_OBJECTIVE_FUNCTION`, `RPL_DIS_INTERVAL_SEC`) | `source/routing_rpl.mjs:157-201` | Üst düzey RPL anahtarları: `RPL_OBJECTIVE_FUNCTION` (varsayılan `"MRHOF"`, OF0 için `"OF0"`; `node.config` okunur ve `"MRHOF"` dışındaki her değer OF0 seçer, `:1052-1074`) ve `RPL_DIS_INTERVAL_SEC` (varsayılan `30` s; `:1219`'da **salt üst düzey** `config.RPL_DIS_INTERVAL_SEC` okunur). | [VERIFIED] |
| `source/config.mjs` | `PHY_CO_CHANNEL_REJECTION_DB`, `SIMULATION_WITH_PACKET_COLLISIONS` | `source/config.mjs:119-120` | Çarpışma/capture anahtarları üst düzey verilir: `SIMULATION_WITH_PACKET_COLLISIONS = true` (`source/node.mjs:1520` **salt üst düzey** `config` okur) ve `PHY_CO_CHANNEL_REJECTION_DB = -3` dB (`:211`; `source/node.mjs:1580` ve `source/link_model.mjs:273` `node.config` okur). | [VERIFIED] |
| `source/simulator.mjs` | `check_config_validity` (`EMULATE_CONTIKI`) | `source/simulator.mjs:105-115` | `EMULATE_CONTIKI` (varsayılan `false`, `source/config.mjs:117`) **salt üst düzey** okunur: `true` iken `ROUTING_MAX_ROUTES === null` → `16` ve `NET_MAX_NEIGHBORS === null` → `8` yapılır (12 düğümlü topolojide 8 komşu sınırı istenmiyorsa `NET_MAX_NEIGHBORS: 0` verilmelidir). Ayrıca `source/routing_rpl.mjs:840,1121`'de OF0 ebeveyn kabulü ve seçimini histerezissiz high-fidelity reference simulator (Contiki-NG) mantığına geçirir. | [VERIFIED] |
