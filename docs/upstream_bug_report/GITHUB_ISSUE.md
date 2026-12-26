# Orchestra `rpl_ns`: unicast to a former time source is never sent and blocks the whole TSCH queue

## Bug description

The Orchestra rule `unicast_per_neighbor_rpl_ns` can leave a node with a neighbor for which no Tx link exists in the unicast slotframe.

In that state, `select_packet()` still stamps every unicast frame to that neighbor with the unicast slotframe and the neighbor's timeslot. The TSCH link selector is on by default with Orchestra, so a stamped frame can only go out on a link at exactly that slotframe and timeslot. The `default_common` shared cell cannot carry it, and nothing else ever will.

The frames stay in the neighbor queue for good. They use up the node-wide `QUEUEBUF_NUM` pool, and after that every packet the node tries to send fails with `MAC_TX_QUEUE_FULL` (status 6): data to the parent, DAOs and EBs alike. The node is cut off from the DODAG even though its parent link is perfect.

The usual trigger is a time-source change away from a neighbor that is still a neighbor. A node joins TSCH through a sibling, then picks a different node as RPL parent, and `new_time_source()` removes the Tx link at the sibling's timeslot. Later RPL-Lite probes the sibling with unicast DIOs, and those probes are the frames that get stuck.

## Environment / version

- Contiki-NG `develop` @ `0c5e78b9f08f6a022acb09847865619155271bb8` (2026-12-08, merge of #3347). Re-checked on the current `develop` @ `b6492b297` (2026-12-09): the reproducer fails there in the same way (5/5 seeds, identical numbers), and with the proposed patch applied it passes (5/5).
- Cooja submodule @ `fabff3ee41eeeb6f3de7bd11f7c9cdf0a7d7dfc4`
- Target `cooja` (native motes), RPL-Lite (non-storing), default Orchestra rules (`eb_per_time_source`, `unicast_per_neighbor_rpl_ns`, `default_common`), `TSCH_WITH_LINK_SELECTOR` = 1 (default with Orchestra)
- Host: Ubuntu 24.04 (WSL2), gcc for the `cooja` target, Cooja run with OpenJDK 25

## Steps to reproduce (3 nodes, about 20 s wall-clock)

Reproducer files and log excerpts: GIST_URL

The application sources are unmodified copies of `examples/rpl-udp`.

`project-conf.h` (essential lines):

```c
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 0
#define TSCH_CONF_WITH_LINK_SELECTOR           1   /* default with Orchestra */
#undef  QUEUEBUF_CONF_NUM
#define QUEUEBUF_CONF_NUM                      10
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0   /* deterministic parent switch, see below */
#define RPL_CONF_SUPPORTED_OFS                 {&rpl_of0}
#define RPL_CONF_PROBING_INTERVAL              (10 * CLOCK_SECOND)  /* accelerator only (REPRO_FAST=1) */
```

The `Makefile` uses `MAKE_MAC = MAKE_MAC_TSCH`, `MAKE_ROUTING = MAKE_ROUTING_RPL_LITE` and `MODULES += os/services/orchestra`.

`orchestra-rpl-ns-repro.csc` sets up UDGM with a 50 m range and success ratios of 1.0, and three nodes:

| Node | Role | Position |
|---|---|---|
| 1 | root | (0, 0) |
| 2 | S | (40, 0) |
| 3 | N | starts at (80, 0), where it hears only S |

What happens during the run:

1. N joins TSCH through S and takes S as its RPL parent.
2. 30 s later the test script moves N to (30, 30), where it hears both the root and S.
3. RPL switches N's parent to the root. The rest unfolds as described under "Root cause" below.

The script fails the test if any node logs `! add packet failed` or `! can't send packet`.

To run it:

```sh
# download the gist files into examples/orchestra-rpl-ns-repro/, then:
cd examples/orchestra-rpl-ns-repro
java --enable-native-access=ALL-UNNAMED -jar ../../tools/cooja/build/libs/cooja.jar --no-gui \
     --cooja=../../tools/cooja --contiki=../.. --logdir=. --random-seed=1 orchestra-rpl-ns-repro.csc
grep REPRO COOJA.testlog
```

Notes:

- With `REPRO_FAST=0` (stock 90 s probing interval) the failure still happens, only later.
- OF0 is used only so that the parent switch happens soon after the scripted move. With MRHOF the reproducer also fails on 5 of 5 seeds; the switch only happens later. (Corrected on 26 Dec 2026; the first version of this text said that MRHOF does not trigger the switch.)
- No mobility is needed in general. In a static 24-node topology the same sequence happens on its own: TSCH association through a sibling, then the first RPL parent is the root. See "Static topology" below.

## Expected behavior

Unicast frames to a neighbor without a dedicated Tx link should go out in the `default_common` shared cell, as they do with the storing rule. At minimum they should not hold buffers forever.

## Observed behavior

Unpatched, node 3, Cooja `--random-seed=1`, excerpt (full excerpt `minimal_seed1_unpatched_excerpt.txt` in the gist):

```
 294364000 ID:3 [INFO: TSCH Queue] update time source: (NULL LL addr) -> 0002.0002.0002.0002
 294364000 ID:3 [INFO: TSCH Sched] add_link sf=1 opt=Tx|Sh type=NORMAL ts=2 ch=0 addr=ffff.ffff.ffff.ffff
 322654128 ID:3 [INFO: TSCH Sched] add_link sf=1 opt=Tx|Sh type=NORMAL ts=2 ch=0 addr=ffff.ffff.ffff.ffff   <- DS6 nbr added (duplicate)
 326305960 ID:3 [INFO: RPL       ] parent switch: (NULL IP addr) -> fe80::202:2:2:2
 446485960 ID:3 [INFO: RPL       ] parent switch: fe80::202:2:2:2 -> fe80::201:1:1:1
 446485960 ID:3 [INFO: TSCH Queue] update time source: 0002.0002.0002.0002 -> 0001.0001.0001.0001
 446485960 ID:3 [INFO: TSCH Sched] remove_link sf=1 opt=Tx|Sh type=NORMAL ts=2 ch=0 addr=ffff.ffff.ffff.ffff
 446485960 ID:3 [INFO: TSCH Sched] remove_link sf=1 opt=Tx|Sh type=NORMAL ts=2 ch=0 addr=ffff.ffff.ffff.ffff   <- both gone, S still a neighbor
...
1107327000 ID:3 [INFO: RPL       ] probing fe80::202:2:2:2  last tx 11 min ago
1153919000 ID:3 [INFO: TSCH      ] send packet to 0002.0002.0002.0002 with seqno 169, queue 10/16 10/10, len 21 100
1156633000 ID:3 [ERR : TSCH Queue] ! add packet failed: 0 0x7b161523cb30 8 (nil) (nil)
1156633000 ID:3 [ERR : TSCH      ] ! can't send packet to 0001.0001.0001.0001 with seqno 170, queue 0/16 10/10
1156633000 ID:3 [INFO: RPL       ] packet sent to 0001.0001.0001.0001, status 6, tx 1, new link metric 128
1162604000 ID:3 [ERR : TSCH      ] ! could not enqueue EB packet
...
2159408000 ID:3 [WARN: RPL       ] local repair (DAO max rtx)
REPRO queue_errors=1828 first_error_s=1156.6 eb_enqueue_errors=152 ... N_app_tx=305 root_rx_from_N=97
```

Note `queue 0/16 10/10`: the queue toward the parent is empty, yet the global pool is full, all held by frames to node 2 that are never sent. Status 6 is `MAC_TX_QUEUE_FULL`. Nothing is lost on the air: there is no max-retry drop, and the root logs no errors.

Results over 5 seeds (60 min simulated):

| Variant | Runs failing | First queue error [s] | Root RX from N / N TX |
|---|---|---|---|
| unpatched, probing 10 s | **5/5** | 810–1157 | 74–175 / 178–338 |
| unpatched, stock probing 90 s | **5/5** | 1464–1924 | 175–242 / 206–335 |
| patched (proposed fix below) | 0/5 | – | 328–354 / 328–354 (100 %) |

### Static topology (no mobility)

We first saw this in a 24-node static topology: root at the center, a dense ring of depth-1 nodes that hear one another, UDGM, perfect links, OF0, `QUEUEBUF_CONF_NUM` 10, one UDP packet every 60 s, 30 min runs.

- The failure appeared in **10 of 10** Cooja runs (5 seeds × 2 traffic loads).
- In 2–4 depth-1 nodes per run, the whole subtree lost connectivity, and network PDR fell to 0.68–0.92.
- The mechanism was identical: association through a ring neighbor, then the first RPL parent is the root, which removes the link to the ring neighbor (`dense24_seed4001_node2_unpatched_excerpt.txt` in the gist). Later probes to that neighbor stall and the queue reads `queue 0/16 10/10`.
- In topologies where nodes at the same depth do not hear each other, the failure never appeared (50 runs).

## Root cause

All line numbers refer to `0c5e78b9` (unchanged on current `develop`).

1. **Duplicate Tx links at one cell.**
   - `add_uc_link()` (`os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c:73-87`) adds a `TX|SHARED` link at the neighbor's timeslot with `do_remove = 0`.
   - It is called both from `new_time_source()` (line 139) and from `neighbor_updated()` (lines 100-107, through the DS6 callback in `os/net/ipv6/uip-ds6-nbr.c:69-72,193-194`).
   - So a neighbor that is both the time source and a DS6 neighbor gets two identical links at `(ts, 0)`.
2. **The time-source change removes all of them.**
   - `new_time_source()` calls `remove_uc_link(old_addr)` (line 138), which calls `tsch_schedule_remove_link_by_offsets()` (line 94).
   - That function removes *every* link at that timeslot and channel offset (`os/net/mac/tsch/tsch-schedule.c:345-364`, "remove all matching links").
   - The old time source is usually still a DS6 neighbor, so `neighbor_updated()` is never called again and its link is never restored. (The same removal also takes out the link of any other neighbor that hashes to the same timeslot.)
3. **The rule keeps claiming frames for that neighbor.**
   - `select_packet()` (lines 109-130) returns 1 for any unicast data frame whose receiver is non-null and not covered by the root rule. It does not check that a Tx link exists.
   - `orchestra_callback_packet_ready()` stops at the first rule that returns 1 (`os/services/orchestra/orchestra.c:141-148`) and writes the stamp into packetbuf attributes (lines 150-154). `default_common` is never consulted.
4. **The link selector will not use the shared cell.**
   - `tsch_queue_get_packet_for_nbr()` (`os/net/mac/tsch/tsch-queue.c:434-443`) refuses a packet whose stamped slotframe or timeslot differs from the link's.
   - The packet stays at the head of its neighbor queue. There is no timeout, and `tsch_queue_free_unused_neighbors()` does not free non-empty queues.
5. **One stalled queue starves the node.**
   - The per-neighbor ring is `QUEUEBUF_CONF_NUM` rounded up to a power of two (`os/net/mac/tsch/tsch-conf.h:290-306`). For 10 that gives 16, which holds 15, so a single stalled neighbor can absorb all 10 buffers.
   - With a power-of-two `QUEUEBUF_CONF_NUM` (8, or Cooja's 64) it absorbs N−1 buffers, and the node keeps going with one free buffer, badly degraded.
   - RPL-Lite keeps generating new frames for that neighbor. Its link statistics never refresh, so after `FRESHNESS_EXPIRATION_TIME` (10 min, `os/net/link-stats.c:50`) `get_probing_target()` (`os/net/routing/rpl-lite/rpl-timers.c:375-`) picks it again and again.

For comparison, the storing-mode rule only claims frames for neighbors it has a link to: `neighbor_has_uc_link()` in `orchestra-rule-unicast-per-neighbor-rpl-storing.c:89-107,200`. Everything else falls through to `default_common`.

## Proposed fix

Patch (one file, `os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c`, +26/−3):

- **`select_packet()` guard.** Claim a unicast frame only if a Tx link exists in the unicast slotframe at the receiver's timeslot (`has_tx_link_to()`). Otherwise return 0, so the frame falls through to `default_common`. This mirrors the storing rule, and it also covers hash collisions and any other path that removes links.
- **`new_time_source()`.** Remove the old time source's link only if it is no longer a DS6 neighbor (`uip_ds6_nbr_ll_lookup()`). Its link was also installed by `neighbor_updated()`, and `remove_uc_link()` would otherwise delete that too.

<details><summary>Patch</summary>

```diff
diff --git a/os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c b/os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c
index f1c0884af..678ee150e 100644
--- a/os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c
+++ b/os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c
@@ -44,6 +44,7 @@
 #include "orchestra.h"
 #include "net/ipv6/uip-ds6-route.h"
 #include "net/packetbuf.h"
+#include "net/ipv6/uip-ds6-nbr.h"
 
 static uint16_t slotframe_handle = 0;
 static struct tsch_slotframe *sf_unicast;
@@ -106,14 +107,31 @@ neighbor_updated(const linkaddr_t *linkaddr, uint8_t is_added)
   }
 }
 /*---------------------------------------------------------------------------*/
+/* Is there a Tx link in the unicast slotframe at the timeslot of this neighbor? */
+static int
+has_tx_link_to(const linkaddr_t *addr)
+{
+  uint16_t timeslot = get_node_timeslot(addr);
+  struct tsch_link *l = list_head(sf_unicast->links_list);
+  while(l != NULL) {
+    if(l->timeslot == timeslot && (l->link_options & LINK_OPTION_TX)) {
+      return 1;
+    }
+    l = list_item_next(l);
+  }
+  return 0;
+}
+/*---------------------------------------------------------------------------*/
 static int
 select_packet(uint16_t *slotframe, uint16_t *timeslot, uint16_t *channel_offset)
 {
-  /* Select data packets we have a unicast link to */
+  /* Select data packets we have a unicast link to. Packets to a neighbor without
+   * a Tx link fall through to the next rule (default_common). */
   const linkaddr_t *dest = packetbuf_addr(PACKETBUF_ADDR_RECEIVER);
   if(packetbuf_attr(PACKETBUF_ATTR_FRAME_TYPE) == FRAME802154_DATAFRAME
      && !orchestra_is_root_schedule_active(dest)
-     && !linkaddr_cmp(dest, &linkaddr_null)) {
+     && !linkaddr_cmp(dest, &linkaddr_null)
+     && has_tx_link_to(dest)) {
     if(slotframe != NULL) {
       *slotframe = slotframe_handle;
     }
@@ -135,7 +153,12 @@ new_time_source(const struct tsch_neighbor *old, const struct tsch_neighbor *new
   if(new != old) {
     const linkaddr_t *old_addr = tsch_queue_get_nbr_address(old);
     const linkaddr_t *new_addr = tsch_queue_get_nbr_address(new);
-    remove_uc_link(old_addr);
+    /* Keep the Tx link of the old time source if it is still a neighbor: it was
+     * also installed by neighbor_updated(), and remove_uc_link() removes every
+     * link at that timeslot. */
+    if(old_addr != NULL && uip_ds6_nbr_ll_lookup((const uip_lladdr_t *)old_addr) == NULL) {
+      remove_uc_link(old_addr);
+    }
     add_uc_link(new_addr);
   }
 }
```

</details>

We validated each part separately and together.

**3-node reproducer, 5 seeds:**

- Each part on its own, and both together, take the failure rate from 5/5 to 0/5.

**24-node static topology (Cooja, 5 seeds, light load):**

- Collapse goes from 5/5 to 0/5 for each part alone and for the combination. Network PDR is 1.000 in every run, with zero queue errors.
- Latency is unchanged (median 0.24 s), and so are duty cycle (2.76 %) and control-traffic rate.

**16-node tree where the bug does not trigger (5 seeds):**

- With the combined patch, per-seed KPIs are identical to unpatched, latency included.

We also tried a third variant: let the rule claim only frames to the time source, and send everything else, children included, through `default_common`. It fixes the stall too, but it moves all non-parent unicast into the shared cell. On the 24-node topology median latency rose by about 23 ms (0.263 s vs 0.240 s), and per-seed latencies changed on the 16-node tree. We do not propose it.

I will open a PR with this patch and link it here.
