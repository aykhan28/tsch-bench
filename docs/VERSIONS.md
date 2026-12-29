# VERSIONS — TSCH PoC Ortam Sabitlemesi

Kayıt zamanı: 2026-12-09T13:57:40+03:00
Platform: Linux 6.6.87.2-microsoft-standard-WSL2 (WSL2), Ubuntu 24.04.5 LTS

## 1. Kaynak Depolar

| Depo | URL | Branch | Commit (`git rev-parse HEAD`) | Commit tarihi |
|---|---|---|---|---|
| Contiki-NG | https://github.com/contiki-ng/contiki-ng.git | `develop` | `0c5e78b9f08f6a022acb09847865619155271bb8` | 2026-12-08T16:33:49+01:00 |
| Cooja (submodule `tools/cooja`) | https://github.com/contiki-ng/cooja.git | detached (submodule pin) | `fabff3ee41eeeb6f3de7bd11f7c9cdf0a7d7dfc4` | 2026-07-10T00:50:13+02:00 |
| 6TiSCH Simulator | https://bitbucket.org/6tisch/simulator.git | `develop` | `5b6e9f289a86624b91a46897c800309595ee81c3` | 2020-04-29T18:09:01+00:00 |
| TSCH-Sim | https://github.com/edi-riga/tsch-sim.git | `master` | `20890b2be626343209f32ed8d425b25681384672` | 2023-09-28T11:39:25+03:00 |

Not: 6TiSCH Simulator, kullanıcı kararıyla (2026-12-09) `master` (`a015d94da186a3f7c7a3203fdbe0c732e96fdb6c`, 2019-12-19) yerine daha yeni `develop` dalına geçirildi.

### Contiki-NG submodule'leri (`git submodule update --init --recursive` ile tamamı çekildi)

| Yol | Commit |
|---|---|
| `arch/cpu/arm/CMSIS` | `2b7495b8535bdcb306dac29b9ded4cfb679d7e5c` |
| `arch/cpu/cc26x0-cc13x0/lib/cc13xxware` | `82ed5915d84c5439a5e19f1e21beb1d40274da67` |
| `arch/cpu/cc26x0-cc13x0/lib/cc2640r2-sdk` | `d66a0740d460f393f10e9fb752a05fea2b9bdd4e` |
| `arch/cpu/cc26x0-cc13x0/lib/cc26xxware` | `fffef6efd63c71a627a587dcc97161a24d7d5467` |
| `arch/cpu/gecko/lib/gecko_sdk` | `310814a9016b60a8012d50c62cc168a783ac102b` |
| `arch/cpu/nrf/lib/nrfx` | `472e5c92addb926b0f53f3072e8fae3dbf1a97cf` |
| `arch/cpu/nrf/lib/sdk-nrfxlib` | `099dc6a3a985de3e3ed8235eb41df0afe9bdd8c1` |
| `arch/cpu/nrf/lib/tinyusb` | `bea5f59db2386842f272f6b39438ef6646a568f3` |
| `arch/cpu/nrf52840/lib/nrf52-sdk` | `1f7d435017471415bbe4482e1fcffe9bde6c4644` |
| `arch/cpu/simplelink-cc13xx-cc26xx/lib/coresdk_cc13xx_cc26xx` | `2e19fcded9068c96c471403354addf1b118778db` |
| `os/net/security/mbedtls` | `107ea89daaefb9867ea9121002fbbdf926780e98` |
| `os/net/security/micro-ecc` | `541b3a78026420a3e369c4c9281c396b5e531113` |
| `tests/18-coap-lwm2m/example-lwm2m-standalone` | `05d39c859b45cbb82e5c04b7aee248ec6722a831` |
| `tools/cc2538-bsl` | `4d64ac633dbaf29d098842c5937ed6eea2fd7c45` |
| `tools/cooja` | `fabff3ee41eeeb6f3de7bd11f7c9cdf0a7d7dfc4` |
| `tools/motelist` | `bfbef07548ae20e2925c3fe58ac4073af65d5275` |
| `tools/sensniff` | `70029fc5b21485cfd4afb8037c49661212d0935a` |

## 2. Araç Zinciri

| Araç | Durum / Sürüm |
|---|---|
| python3 | Python 3.12.3 (`/usr/bin/python3`) |
| java | openjdk version "21.0.13.1" 2026-11-17 |
| gradle (sistem) | YOK — sistemde kurulu değil. Cooja kendi wrapper'ını kullanır: `tools/cooja/gradlew` → Gradle 9.6.1 (doğrulandı, JVM 21) |
| arm-none-eabi-gcc | arm-none-eabi-gcc (15:13.2.rel1-2) 13.2.1 20231009 |
| agy CLI | `~/.local/bin/agy`, `agy --version` → 1.5.27; `agy -p` etkileşimsiz mod testi başarılı |
| git | git version 2.43.0 |

## 3. Çalışma Ortamı Notları (2026-12-09, Faz 2)

- `python3-venv` / `ensurepip` sistemde yok. 6TiSCH bağımlılıkları sistem paketlerine dokunmadan `~/tsch_poc_workspace/.pydeps` klasörüne kuruldu (`pip --target`) ve `PYTHONPATH` ile kullanılıyor: future 1.0.0, netaddr 1.3.0, k7 0.4.2, gitpython 3.2.1, psutil.
- numpy ve scipy sistem paketlerinden geliyor: numpy 1.26.4, scipy 1.11.4. k7 ile birlikte gelen numpy 2.x ve pandas 3.x, sistem scipy'siyle çakıştığı için kaldırıldı.
- Cooja, Gradle toolchain (foojay) üzerinden **JDK 25** kullanıyor: `~/.gradle/jdks/eclipse_adoptium-25-amd64-linux.2` (OpenJDK 25.0.4.1). Sistem Java'sı 21 olarak kalıyor. `./gradlew jar` başarılı oldu.

## 4. TSCH-Sim (3. simülatör, 2026-12-09)

- Resmi depo: https://github.com/edi-riga/tsch-sim (EDI Riga, Atis Elsts ve diğerleri). `github.com/atiselsts/tsch-sim` adresinde herkese açık bir depo yok.
- Branch `master`, commit `20890b2be626343209f32ed8d425b25681384672` (2023-09-28, "Merge pull request #35 … fix/packet-source-randomization").
- Çalışma ortamı: **Node.js v22.23.5**, npm 10.9.9 (`/usr/bin/node`). README'ye göre gereken en düşük sürüm Node.js 8; npm paketi gerekmiyor ("self-contained").
- Çalışabilirlik testi: `./tsch-sim.sh <config.json>`. 10 düğümlü star ağı, 120 s simülasyon, rc=0, duvar saati 0.19 s. Sonuç `results/<timestamp>/` altına kaydedildi.
- Git snapshot: 2 simülatörlü PoC, `v0.1-poc-2sim` etiketiyle sabitlendi (commit `0c8b898`).

## 5. TSCH-Sim timer fix (v1.5, 2026-12-28)

- From v1.5 on, TSCH-Sim runs use commit `20890b2be626343209f32ed8d425b25681384672` with `patches/tsch-sim-heap-fix.patch` applied (`git -C repos/tsch-sim apply ../../patches/tsch-sim-heap-fix.patch`). The patch fixes the timer queue in `heap.mjs`, which returned some timers late and lowered the offered load. Reported upstream as edi-riga/tsch-sim#37. Effect: `docs/METRIC_REVISION_V1_5.md` §4.
- Contiki-NG and the 6TiSCH Simulator are unchanged at the commits above.


## 6. v1.6 refit environment (2026-12-28)

- The translator model, case studies and zero-shot generalization were refitted on the v2 rule in a Linux cloud workspace: Python 3, numpy 2.5.5, scipy 1.18.1, 6TiSCH Simulator dependencies as in §3 (k7 0.4.2 from the sdist), matplotlib 3.11.2 (only fig8 regenerated). 6TiSCH Simulator at the commit in §1, unmodified. Cooja was not run; its published records were reused. With `--rule v1` these versions reproduce the v1.5 model exactly (`docs/METRIC_REVISION_V1_6.md` §2).

## 7. TSCH-Sim pinned to the upstream fix (2026-12-29)

- The maintainer confirmed edi-riga/tsch-sim#37 ("both are valid") and merged the fix as PR #38, merge commit
  `52a55b2f1d96cce42d69258528e4bd79aa179978` (2026-12-29). Its only source change against `20890b2` is `source/heap.mjs`.
- TSCH-Sim is now pinned to `52a55b2` with no local patch. All 320 TSCH-Sim runs (the 240 committed records and 80
  further seeds of the 30-seed rescore) are identical to the runs with `patches/tsch-sim-heap-fix.patch`
  (`docs/TSCHSIM_UPSTREAM_FIX.md`). The patch file stays in `patches/` for the record.
- Not adopted: later upstream commits (PR #39, loss accounting and timer handles, `2fe2cea`; PR #40, `166fa6b`).
  They change 48 of the 320 runs, mostly Minimal (same document).

## 8. TSCH-Sim with PR #39 (adopted with the v2 rule, branch v2-integration)

- TSCH-Sim pinned to `2fe2cea` (merge of PR #39, 2026-12-29): no ETX penalty for packets dropped before
  transmission, as in Contiki-NG and the 6TiSCH Simulator. 28 of the 240 published TSCH-Sim runs change (Minimal,
  and a few Orchestra RB latencies). Evaluation: `docs/TSCHSIM_PR39.md`.

## 9. FIT IoT-LAB firmware (testbed plan, 2026-12-28)

- IoT-LAB arch: https://github.com/iot-lab/iot-lab-contiki-ng, commit `db6dc5149744a28e27340c059d0daf03232e3481`, used as `ARCH_PATH` on top of the Contiki-NG commit above (its own Contiki-NG submodule is not used).
- Toolchain: arm-none-eabi-gcc 13.2.1 (Ubuntu `gcc-arm-none-eabi` 15:13.2.rel1-2). Build: `benchmark/testbed/iotlab/build_iotlab.py`; plan: `docs/TESTBED_PLAN_IOTLAB.md`.
