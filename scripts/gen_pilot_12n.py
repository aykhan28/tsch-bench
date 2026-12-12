#!/usr/bin/env python3
"""Generate the paired 12-node pilot scenario for 6TiSCH Simulator and Cooja.

Single source of truth: node coordinates + UDGM link rule. From these it writes
  experiments/pilot_12n/topology_12n.json        (coordinates, id mapping, links)
  experiments/pilot_12n/seeds.json               (shared external seed list)
  experiments/pilot_12n/6tisch/topology_12n.k7.gz  (static K7 connectivity trace)
  experiments/pilot_12n/6tisch/config_<regime>.json (template; seed filled by runner)
  experiments/pilot_12n/cooja/pilot_<regime>.csc
Design rationale: docs/mathematical_models.md, experiments/pilot_12n/README.md.
"""
import gzip
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXP = os.path.join(ROOT, "experiments", "pilot_12n")
SIM6 = os.path.join(ROOT, "repos", "6tisch-simulator")

# ---- shared physical / protocol parameters -------------------------------
TX_RANGE = 50.0          # m, Cooja UDGM transmitting_range
INTF_RANGE = 100.0       # m, Cooja UDGM interference_range
SS_STRONG, SS_WEAK = -10.0, -95.0   # dBm, AbstractRadioMedium.java:71-73
SLOTFRAME = 101
SLOT_S = 0.010
DURATION_MIN = {"smoke": 10, "full": 60}
REGIMES = {"low_load": 60, "high_load": 30}   # app period T [s] per non-root node
SEEDS = [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010]

# 6TiSCH id i  <->  Cooja id i+1 ; id 0 / Cooja 1 is the DODAG root.
# Branch layout: A(+x) 3 nodes, B(+y) 3, C(-x) 3, D(-y) 2, spacing 40 m.
COORDS = [(0.0, 0.0)]
for dx, dy, n in [(1, 0, 3), (0, 1, 3), (-1, 0, 3), (0, -1, 2)]:
    for k in range(1, n + 1):
        COORDS.append((40.0 * k * dx, 40.0 * k * dy))
assert len(COORDS) == 12


def dist(a, b):
    return math.hypot(COORDS[a][0] - COORDS[b][0], COORDS[a][1] - COORDS[b][1])


def udgm_rssi(d):
    # UDGM.java:294-332  SS_STRONG + (d / TX_RANGE) * (SS_WEAK - SS_STRONG)
    return SS_STRONG + (d / TX_RANGE) * (SS_WEAK - SS_STRONG)


def links():
    out = []
    for s in range(12):
        for t in range(12):
            if s == t:
                continue
            d = dist(s, t)
            if d <= TX_RANGE:      # SUCCESS_RATIO_TX = RX = 1.0 -> PDR 1.0
                out.append(dict(src=s, dst=t, dist_m=round(d, 2), pdr=1.0,
                                rssi=round(udgm_rssi(d), 2), kind="comm"))
            elif d <= INTF_RANGE:  # interference only (UDGM): pdr 0, rssi SS_WEAK
                out.append(dict(src=s, dst=t, dist_m=round(d, 2), pdr=0.0,
                                rssi=SS_WEAK, kind="interference"))
    return out


def hop_depths(lk):
    adj = {i: [l["dst"] for l in lk if l["src"] == i and l["kind"] == "comm"] for i in range(12)}
    depth, frontier = {0: 0}, [0]
    while frontier:
        nxt = []
        for u in frontier:
            for v in adj[u]:
                if v not in depth:
                    depth[v] = depth[u] + 1
                    nxt.append(v)
        frontier = nxt
    return depth


def write_k7(lk, path, duration_h=2):
    hdr = {"start_date": "2026-01-01T00:00:00.0",
           "stop_date": "2026-01-01T%02d:00:00.0" % duration_h,
           "node_count": 12, "channels": list(range(11, 27))}
    with gzip.open(path, "wt") as f:
        f.write(json.dumps(hdr) + "\n")
        f.write("datetime,src,dst,channel,mean_rssi,pdr\n")
        for l in lk:   # empty channel -> applied to all channels (Connectivity.py:770-789)
            f.write("%s,%d,%d,,%s,%s\n" % (hdr["start_date"], l["src"], l["dst"], l["rssi"], l["pdr"]))


def sixtisch_config(regime, period, k7path):
    base = json.load(open(os.path.join(SIM6, "bin", "config.json")))
    reg = base["settings"]["regular"]
    over = {
        "exec_numSlotframesPerRun": None,
        "exec_minutesPerRun": DURATION_MIN["full"],
        "exec_randomSeed": "__SEED__",          # runner substitutes an int from seeds.json
        "secjoin_enabled": False,                # Contiki side runs without link-layer security
        "app": "AppPeriodic",
        "app_pkPeriod": period,
        "app_pkPeriodVar": round(1.0 / period, 4),   # Contiki client: T +/- 1 s jitter
        "app_pkLength": 10,                      # Contiki payload "hello N" (~7-10 B)
        "rpl_of": "OF0",
        "sf_class": "SFNone",                    # 6TiSCH Minimal only
        "tsch_slotDuration": SLOT_S,
        "tsch_slotframeLength": SLOTFRAME,
        "tsch_max_tx_retries": 5,
        "tsch_tx_queue_size": 10,
        "conn_class": "K7",
        "conn_trace": "{ws}/" + os.path.relpath(k7path, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),   # resolved at run time
        "conn_simulate_ack_drop": False,
        "radio_stats_log_period_s": 60,
        "phy_numChans": 16,
    }
    for k in over:
        assert k in reg, k
    reg.update(over)
    base["settings"]["combination"] = {"exec_numMotes": [12]}
    base["execution"] = {"numCPUs": 1, "numRuns": 1}   # one run per external seed
    base["post"] = []
    base["log_directory_name"] = "startTime"
    return base


CSC_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<simconf version="2023090101">
  <simulation>
    <title>pilot_12n_{regime}</title>
    <randomseed>{seed}</randomseed>
    <motedelay_us>1000000</motedelay_us>
    <radiomedium>
      org.contikios.cooja.radiomediums.UDGM
      <transmitting_range>{tx}</transmitting_range>
      <interference_range>{intf}</interference_range>
      <success_ratio_tx>1.0</success_ratio_tx>
      <success_ratio_rx>1.0</success_ratio_rx>
    </radiomedium>
    <events>
      <logoutput>40000</logoutput>
    </events>
{motetypes}
  </simulation>
  <plugin>
    org.contikios.cooja.plugins.ScriptRunner
    <plugin_config>
      <script>TIMEOUT({timeout_ms}, log.testOK());
/* per-node control-packet counters, printed every 60 s of simulated time as
   "CTRL id eb_tx eb_rx dio_tx dio_rx dis_tx dis_rx dao_tx dao_rx daoack_tx daoack_rx" */
var K = ["eb_tx","eb_rx","dio_tx","dio_rx","dis_tx","dis_rx","dao_tx","dao_rx","daoack_tx","daoack_rx"];
var c = {{}};
var next = 60000000;
function inc(i, k) {{
  if (!c[i]) {{ c[i] = {{}}; for (var j = 0; j &lt; K.length; j++) c[i][K[j]] = 0; }}
  c[i][k]++;
}}
while (true) {{
  log.log(time + " ID:" + id + " " + msg + "\\n");
  if (msg.indexOf("bc-0-") &gt;= 0) {{
    if (msg.indexOf(" tx ") &gt;= 0) inc(id, "eb_tx"); else if (msg.indexOf(" rx ") &gt;= 0) inc(id, "eb_rx");
  }} else if (msg.indexOf("-DIO") &gt;= 0) {{
    if (msg.indexOf("sending a ") &gt;= 0) inc(id, "dio_tx"); else if (msg.indexOf("received a ") &gt;= 0) inc(id, "dio_rx");
  }} else if (msg.indexOf("a DIS") &gt;= 0) {{
    if (msg.indexOf("sending a DIS") &gt;= 0) inc(id, "dis_tx"); else if (msg.indexOf("received a DIS") &gt;= 0) inc(id, "dis_rx");
  }} else if (msg.indexOf("DAO-") &gt;= 0) {{
    if (msg.indexOf("sending a DAO-") &gt;= 0) inc(id, "daoack_tx"); else if (msg.indexOf("received a DAO-") &gt;= 0) inc(id, "daoack_rx");
  }} else if (msg.indexOf("DAO seqno") &gt;= 0 &amp;&amp; msg.indexOf("sending a ") &gt;= 0) {{
    inc(id, "dao_tx");
  }} else if (msg.indexOf("DAO from") &gt;= 0 &amp;&amp; msg.indexOf("received a ") &gt;= 0) {{
    inc(id, "dao_rx");
  }}
  if (time &gt;= next) {{
    for (var n in c) {{
      var s = time + " CTRL " + n;
      for (var j = 0; j &lt; K.length; j++) s += " " + c[n][K[j]];
      log.log(s + "\\n");
    }}
    next += 60000000;
  }}
  YIELD();
}}</script>
      <active>true</active>
    </plugin_config>
  </plugin>
</simconf>
"""

MOTETYPE_TMPL = """    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <description>{desc}</description>
      <source>[CONFIG_DIR]/../contiki/{src}.c</source>
      <commands>{commands}</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.IPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
{motes}
    </motetype>"""

MOTE_TMPL = """      <mote>
        <interface_config>
          org.contikios.cooja.interfaces.Position
          <pos x="{x}" y="{y}" />
        </interface_config>
        <interface_config>
          org.contikios.cooja.contikimote.interfaces.ContikiMoteID
          <id>{id}</id>
        </interface_config>
      </mote>"""


def csc(regime, period, timeout_ms, seed=1):
    def motes(ids):
        return "\n".join(MOTE_TMPL.format(x=COORDS[i][0], y=COORDS[i][1], id=i + 1) for i in ids)
    root = MOTETYPE_TMPL.format(
        desc="root", src="node-root",
        commands="$(MAKE) TARGET=cooja clean\n$(MAKE) -j$(CPUS) node-root.cooja TARGET=cooja",
        motes=motes([0]))
    snd = MOTETYPE_TMPL.format(
        desc="sender T=%ds" % period, src="node-sender",
        commands="$(MAKE) -j$(CPUS) node-sender.cooja TARGET=cooja SEND_INTERVAL_S=%d" % period,
        motes=motes(range(1, 12)))
    return CSC_TMPL.format(regime=regime, seed=seed, tx=TX_RANGE, intf=INTF_RANGE,
                           motetypes=root + "\n" + snd, timeout_ms=timeout_ms)


def main():
    os.makedirs(os.path.join(EXP, "6tisch"), exist_ok=True)
    os.makedirs(os.path.join(EXP, "cooja"), exist_ok=True)
    lk = links()
    depth = hop_depths(lk)
    assert len(depth) == 12, "topology not connected"
    k7 = os.path.join(EXP, "6tisch", "topology_12n.k7.gz")
    write_k7(lk, k7)
    topo = {
        "description": "12-node fixed-coordinate multi-hop topology (1 root + 11), 4 branches, 40 m spacing",
        "units": "meters",
        "id_mapping": "6tisch_id = i (root 0)  <->  cooja_id = i+1 (root 1)",
        "radio_rule": {"model": "UDGM", "transmitting_range_m": TX_RANGE,
                       "interference_range_m": INTF_RANGE, "success_ratio_tx": 1.0,
                       "success_ratio_rx": 1.0,
                       "rssi_dBm": "SS_STRONG + d/TX_RANGE*(SS_WEAK-SS_STRONG), SS_STRONG=-10, SS_WEAK=-95"},
        "nodes": [{"sixtisch_id": i, "cooja_id": i + 1, "x": c[0], "y": c[1],
                   "role": "root" if i == 0 else "sender", "min_hops": depth[i]}
                  for i, c in enumerate(COORDS)],
        "mean_min_hops_non_root": round(sum(depth[i] for i in range(1, 12)) / 11.0, 4),
        "max_hops": max(depth.values()),
        "links": lk,
    }
    json.dump(topo, open(os.path.join(EXP, "topology_12n.json"), "w"), indent=1)
    json.dump({"rule": "Seed i is used for run i in BOTH simulators "
                       "(6TiSCH: exec_randomSeed=int, numRuns=1 per invocation; Cooja: --random-seed). "
                       "Runs are NOT expected to match pairwise (different RNG streams); "
                       "comparison is distributional.",
               "seeds": SEEDS}, open(os.path.join(EXP, "seeds.json"), "w"), indent=1)
    for regime, T in REGIMES.items():
        cfg = sixtisch_config(regime, T, k7)
        json.dump(cfg, open(os.path.join(EXP, "6tisch", "config_%s.json" % regime), "w"), indent=2)
        open(os.path.join(EXP, "cooja", "pilot_%s.csc" % regime), "w").write(
            csc(regime, T, DURATION_MIN["full"] * 60 * 1000))
    print("nodes=12 comm_links=%d intf_links=%d max_hops=%d mean_hops=%.3f" % (
        sum(l["kind"] == "comm" for l in lk), sum(l["kind"] == "interference" for l in lk),
        topo["max_hops"], topo["mean_min_hops_non_root"]))


if __name__ == "__main__":
    main()
