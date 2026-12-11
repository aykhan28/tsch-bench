Fixes #ISSUE_NUMBER

## Problem

With the `unicast_per_neighbor_rpl_ns` rule, a node can end up with a neighbor that has no Tx link in the unicast slotframe. Every unicast frame to that neighbor is still stamped for that slotframe and timeslot, and with the TSCH link selector (on by default with Orchestra) it is never sent.

Those frames, typically RPL-Lite probing DIOs, use up `QUEUEBUF_NUM`. After that, all traffic of the node fails with `MAC_TX_QUEUE_FULL` (`queue 0/16 10/10`, status 6), and the node drops out of the DODAG.

The usual trigger: a node joins TSCH through a sibling, then picks another node as RPL parent. `new_time_source()` → `remove_uc_link()` → `tsch_schedule_remove_link_by_offsets()` removes *both* links at the sibling's timeslot: the one installed for the time source and the one from `neighbor_updated()`. The sibling is still a DS6 neighbor, so its link is never restored.

Full analysis, logs and a 3-node Cooja reproducer are in #ISSUE_NUMBER.

## Change

One file: `os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c`.

1. `new_time_source()`: remove the old time source's link only if it is no longer a DS6 neighbor (`uip_ds6_nbr_ll_lookup()`).
2. `select_packet()`: claim a frame only if a Tx link exists at the receiver's timeslot (`has_tx_link_to()`). Otherwise the frame falls through to `default_common`, which is what `rpl_storing` does via `neighbor_has_uc_link()`. This also covers neighbors whose timeslot collides with a removed one.

Each part fixes the reproducer on its own. Part 1 removes the cause; part 2 keeps any remaining "no Tx link" case from blocking the queue.

## Testing

- **3-node reproducer** (Cooja, 5 seeds, on `develop` @ `b6492b297`): 5/5 fail before the change, 5/5 pass after. Delivery from the affected node is 100 % after the change.
- **24-node static topology**, dense ring of depth-1 nodes around the root (Cooja, 5 seeds):
  - Before: subtree collapse in 5/5 runs, network PDR 0.68–0.92.
  - After: 0/5 collapses, PDR 1.000, no queue errors.
  - Latency (median 0.24 s), duty cycle and control-traffic rate are unchanged.
- **16-node tree** where the bug does not trigger (5 seeds): per-seed KPIs identical before and after.
- **Builds:** `examples/6tisch/simple-node` with `MAKE_WITH_ORCHESTRA=1 WERROR=1` builds without warnings for `cooja`, `zoul` and `nrf52840`.

## Trade-offs

- `has_tx_link_to()` walks the unicast slotframe's link list for each outgoing unicast frame. The list holds one Rx link plus one Tx link per neighbor, so the cost is small.
- An alternative that claims only frames to the time source also removes the stall. However, it moves all other unicast (including traffic to children) into the shared cell, and it changed latency in our tests, so it is not proposed here.

No wiki pages are affected.
