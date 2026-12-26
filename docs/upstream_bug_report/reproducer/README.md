# Minimal reproducer: Orchestra `rpl_ns` stalls the TSCH queue after a time-source change

3 Cooja motes (`ContikiMoteType`), UDGM radio with 50 m range and perfect links, RPL-Lite (non-storing) with OF0, and Orchestra with its default rules (`eb_per_time_source`, `unicast_per_neighbor_rpl_ns`, `default_common`). The TSCH link selector is on, which is already the default with Orchestra.

The application is `udp-client.c` / `udp-server.c`, unmodified copies of `examples/rpl-udp`.

| Mote | Role | Start position | Hears |
|---|---|---|---|
| 1 | root (`udp-server`) | (0, 0) | 2 (and 3 after the move) |
| 2 | S, `udp-client` | (40, 0) | 1, 3 |
| 3 | N, `udp-client` | (80, 0), then (30, 30) | 2 only, then 1 and 2 |

## What the script does

1. N can hear only S, so it joins TSCH with S as its time source and picks S as its first RPL parent.
2. 30 s later the script moves N to (30, 30). From there N hears both the root and S.
3. RPL moves N's parent from S to the root, and TSCH moves the time source from S to the root at the same time.
4. `new_time_source()` in the `rpl_ns` rule calls `remove_uc_link(S)`. That call removes **every** Tx link at S's timeslot, including the one that `neighbor_updated()` installed for S as a DS6 neighbor. S is still a neighbor, so that link is never added back.
5. About 10 min later S's link statistics are no longer fresh, and RPL-Lite starts probing S with unicast DIOs.
6. `select_packet()` stamps each probe with sf=1 and S's timeslot. No Tx link exists there, and the link selector does not let a stamped packet use the `default_common` cell. The probes stay in the queue for good.
7. The queue fills (`queue 0/16 10/10`). Every later packet from N is rejected: application data, DAOs and EBs.

The script fails the test (`log.testFailed()`, exit code 1) if any mote logs `! add packet failed` or `! can't send packet`. Otherwise it passes. It always prints one summary line that starts with `REPRO`.

## Run

Copy this folder into a Contiki-NG checkout, for example as `examples/orchestra-rpl-ns-repro`. If you put it anywhere else, set `CONTIKI=` in the `Makefile`. Then run:

```sh
cd examples/orchestra-rpl-ns-repro
java -jar ../../tools/cooja/build/libs/cooja.jar --no-gui \
     --cooja=../../tools/cooja --contiki=../.. --logdir=. --random-seed=1 orchestra-rpl-ns-repro.csc
grep REPRO COOJA.testlog
```

The run covers 60 simulated minutes and takes 10–30 s of wall-clock time.

The Cooja GUI works too: open the `.csc` and press Start, and the Script editor shows the same output.

## Optional knobs

- `REPRO_FAST=0` (Makefile): uses the stock RPL-Lite probing interval of 90 s instead of 10 s. The failure still happens; it only starts later, at 1464–1924 s instead of 810–1157 s.
- `QUEUEBUF_CONF_NUM` (project-conf.h): 10, the value used in the original 24-node study.
  - The per-neighbor ring is then 16 slots and holds up to 15 packets, so a single stalled neighbor can take every buffer the node has.
  - With a power of two (8, or the Cooja platform default of 64), the stalled queue takes QUEUEBUF_CONF_NUM − 1 buffers. The node keeps one free buffer and degrades instead of blocking completely.
- OF0 is used so that the scripted move makes RPL switch parents soon after the move. With MRHOF the switch still happens, only later (717–1064 s instead of 120–450 s), and the reproducer fails on 5 of 5 seeds as well (first queue error at 1414–1748 s). The defect is in Orchestra and does not depend on the objective function.
