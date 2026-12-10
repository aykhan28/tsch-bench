# How to add your own TSCH scheduler

This guide walks you through entering a new scheduling algorithm into the benchmark. You write a small adapter for each simulator. The harness runs your scheduler on the shared scenario in the 6TiSCH Simulator, TSCH-Sim and Cooja/Contiki-NG. Cooja is the **high-fidelity reference simulator**: your rank is computed from Cooja results only. The other two simulators feed the Cross-Simulator Consistency Score (CSCS).

The five reference schedulers in `benchmark/submissions/` are complete, working examples:

| Example | Shows how to |
|---|---|
| `minimal/` | use built-in schedulers only (no code) |
| `orchestra/`, `orchestra_sender/`, `orchestra_link/` | configure built-in Orchestra rules; port a rule to the 6TiSCH Simulator as a Python plugin; declare a routing change |
| `dedicated_static/` | ship your own code for all three simulators: a 6TiSCH Python plugin, a TSCH-Sim `.mjs` plugin and a Contiki-NG Orchestra rule in C, plus a generated per-scenario table |

## 1. Rules of the game

- **Change only scheduling.** Adapters overlay scheduler settings on the scenario's base configuration. Topology, radio, traffic, MAC retries/backoff/queue, timing and seeds are protected, and the harness rejects any overlay on them:
  - `PROTECTED` in `adapters/sixtisch.py` and `adapters/tschsim.py`
  - `PROTECTED_DEFINES` in `adapters/cooja.py`
- **Do not modify `repos/`.**
  - 6TiSCH plugins are registered at launch.
  - TSCH-Sim plugins run in a private overlay copy of the simulator.
  - Contiki-NG code is compiled from your submission folder.
- **Be honest about fidelity.** Mark each simulator as one of:
  - `native`: that simulator's own implementation;
  - `port`: your re-implementation;
  - `unavailable`: gives N/A cells and a partial CSCS.

  List every known behavioural difference in `deviations`. A routing change (e.g. `"routing": "rpl-classic-storing"` in Cooja) is a scenario deviation and must be listed there.
- **Prove that your cells are used.** Run `harness/verify_cells.py` (step 6). Results from schedulers whose traffic silently falls back to a shared cell are meaningless.

## 2. Create the submission folder

```
benchmark/submissions/my_sf/
  submission.json            # required: metadata + 3 adapters
  sixtisch_plugin.py         # optional: 6TiSCH Simulator SchedulingFunction subclass
  scheduler_my_sf.mjs        # optional: TSCH-Sim scheduler module
  orchestra-rule-my-sf.c     # optional: Contiki-NG code (e.g. an Orchestra rule)
```

`submission.json` must validate against `schemas/submission.schema.json`. In string values, `{scenario}` expands to the scenario id and `{ws}` to the workspace root.

### Template

```json
{
  "schema_version": "0.1",
  "id": "my_sf",
  "name": "My Scheduling Function",
  "version": "1.0",
  "category": "autonomous",
  "authors": ["Your Name"],
  "references": ["doi:..."],
  "description": "One paragraph: what cells, which slotframes, what information it uses.",
  "slotframes": [
    {"handle": 0, "length": 31, "purpose": "shared cell (EB, DIO, broadcast)", "cell_options": "TX|RX|SHARED"},
    {"handle": 1, "length": 17, "purpose": "unicast", "cell_options": "TX to parent / RX from children"}
  ],
  "requires": {"routing": "RPL", "sixp": false},
  "adapters": {
    "6tisch": {
      "fidelity": "port",
      "sf_class": "MySF",
      "plugin": "benchmark/submissions/my_sf/sixtisch_plugin.py:SchedulingFunctionMySF",
      "settings": {"tsch_slotframeLength": 31},
      "deviations": ["..."]
    },
    "tschsim": {
      "fidelity": "port",
      "scheduling_algorithm": "MySF",
      "plugin": "benchmark/submissions/my_sf/scheduler_my_sf.mjs",
      "config": {"MY_SF_PERIOD": 17}
    },
    "cooja": {
      "fidelity": "port",
      "modules": ["os/services/orchestra"],
      "sources": ["benchmark/submissions/my_sf/orchestra-rule-my-sf.c"],
      "files": {"my-table.h": "benchmark/submissions/my_sf/table_{scenario}.h"},
      "conf_lines": ["struct orchestra_rule;", "extern struct orchestra_rule my_sf_rule;"],
      "defines": {"TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL": 0,
                  "ORCHESTRA_CONF_RULES": "{ &eb_per_time_source, &my_sf_rule, &default_common }"},
      "routing": "rpl-lite"
    }
  }
}
```

## 3. 6TiSCH Simulator adapter (Python)

`sf_class: "MySF"` resolves to the class `SchedulingFunctionMySF`. The launcher (`adapters/sixtisch_launcher.py`) loads the class from `plugin` and registers it in `SimEngine.Mote.sf` before `runSim.py` starts. Subclass `PluginSFBase` from `adapters/sixtisch_sdk.py`. It switches off 6P and provides `add()`/`remove()` helpers, id↔MAC conversion (`cid_of_mac`, `mac_of_cid`; common ids are 1-based with root = 1) and Contiki-compatible Orchestra hashes.

```python
import SimEngine.Mote.MoteDefines as d
from sixtisch_sdk import PluginSFBase, cid_of_mac

class SchedulingFunctionMySF(PluginSFBase):
    HANDLES = [1]                                   # slotframes removed again in stop()

    def start(self):                                # called at TSCH sync (root: at boot)
        self.mote.tsch.add_slotframe(slotframe_handle=1, length=17)
        me = self.mote.id + 1
        self.add(1, me % 17, 2, [d.CELLOPTION_RX], None)

    def indication_parent_change(self, old_parent, new_parent):
        ...                                         # install / remove TX cells to the parent
```

Hooks you can use:
- `indication_tx_cell_elapsed(cell, sent_packet)`: a sent packet that is no longer in `tsch.txQueue` and has `retriesLeft >= 0` was acknowledged.
- `indication_rx_cell_elapsed(cell, received_packet)`.
- `indication_parent_change(old, new)`.

RPL in the 6TiSCH Simulator is **non-storing**. To learn your children, use the DAO pattern in `OrchestraStoringPortBase`.

Cell selection to keep in mind: in a slot, slotframe 0 wins over higher handles. A shared cell with `neighbor=None` does not carry a unicast packet whose destination already has a TX cell in any slotframe.

## 4. TSCH-Sim adapter (JavaScript)

Your `.mjs` must export the whole scheduler API, because TSCH-Sim calls every function without checking that it exists:

```
plugin_name, initialize, node_init, on_packet_ready, on_new_time_source,
on_child_added, on_child_removed, on_tx, on_rx, add_root, on_node_becomes_root
```

- `initialize()` sets `time.timeline.slot_timings`.
- `node_init(node)` creates slotframes and cells with `node.add_slotframe(handle, name, size)` and `node.add_cell(sf, options, type, neighbor_id, timeslot, channel_offset, keep_old)`. Note the argument order: options, then type.
- `on_packet_ready(node, packet)` binds a packet to cells. Set `packet.packetbuf.PACKETBUF_ATTR_TSCH_SLOTFRAME` and `PACKETBUF_ATTR_TSCH_TIMESLOT` (`0xffffffff` = any), then return `true`. Returning `false` drops the packet.
- Node ids are 1-based (root 1); the next hop is `packet.nexthop_id`.
- TSCH-Sim's RPL is storing-only, so `on_child_added` / `on_child_removed` fire from DAOs.

The adapter copies your module into a private TSCH-Sim overlay and registers it. See `scheduler_dedicated_static.mjs`.

## 5. Cooja / Contiki-NG adapter (C)

- **Built-in code:** set `modules` and `defines`; existing `#define`s in `project-conf.h` are replaced.
- **Your own code:** the simplest way is an **Orchestra rule** (`struct orchestra_rule` in `os/services/orchestra/orchestra.h:45-55`):
  - `init(handle)` builds your slotframe.
  - `select_packet(&sf, &ts, &choff)` binds a unicast frame to your slotframe; `0xffff` means "any" (`tsch-queue.c:434-443`). Returning 0 passes the frame to the next rule.
  - Declare the rule `extern` through `conf_lines` so that `ORCHESTRA_CONF_RULES` compiles.
- Cooja link-layer addresses are the mote id repeated big-endian: id 5 → `00:05:00:05:00:05:00:05` (`arch/platform/cooja/platform.c:84-114`).
- **Routing:** `"routing": "rpl-classic-storing"` switches to RPL Classic in storing mode, for rules that need the child set. This is a scenario deviation, so declare it.

## 6. Run, verify, score

```bash
# 1 seed smoke test, then check that your cells carry the traffic
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions my_sf --profiles R1_light --seeds 1
python3 benchmark/harness/verify_cells.py --submission my_sf          # add a rule for my_sf in rule() first

# full benchmark (10 seeds x 3 profiles x 3 simulators = 90 runs)
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions my_sf \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4
python3 benchmark/leaderboard/build_leaderboard.py
```

Look at the outputs:
- `benchmark/results/tree16_v3/my_sf/runs.jsonl`: one line per run. Check that no run has `"kpi": null`.
- `scores.json`: the three components and CSCS.
- `benchmark/leaderboard/`: the updated leaderboard.

## 7. Checklist before opening a pull request

- [ ] `submission.json` validates; all three adapters are present, or marked `unavailable`.
- [ ] Every port lists its deviations; any routing change is declared.
- [ ] `verify_cells.py` shows that your cells carry the unicast traffic in every available simulator. Report the share in the PR.
- [ ] 10-seed run finished with `n_failed = 0` in `scores.json`.
- [ ] Generated tables (like `schedule_<scenario>.h`) are reproducible from a script in your folder.
