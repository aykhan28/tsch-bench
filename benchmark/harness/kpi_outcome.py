"""Offered-load PDR, participation and a three-state run outcome (proposed fix for to-do item K1).

PDR_net = sum(rx)/sum(tx) counts only packets that a node handed to its stack. A node that never becomes
reachable, or that stops sending after a desync, drops out of both sums, so a network in which most nodes are
silent can still score PDR_net = 1. These KPIs keep those nodes in the denominator:

  offered       = n_senders * window_s / period_s        (what the scenario asks every sender to send)
  pdr_offered   = sum(rx of packets generated in the window) / offered
  participation = share of senders with at least one packet handed to the stack in the window
  formed        = share of senders that were synced and had an RPL parent at some moment before the end
                  of the warm-up (join_600 only looks at t = 600 s and so counts nodes that joined and then
                  fell off as never joined)
  state         = not_formed  if formed < formed_min
                  collapsed   if pdr_offered < pdr_min or latency > lat_max
                  healthy     otherwise
"""


def outcome(scenario, profile, r, formed, formed_min=0.8, pdr_min=0.90, lat_max=10.0):
    meas = scenario["measurement"]
    win0 = meas["warmup_s"]
    win1 = meas["duration_s"] - meas.get("drain_s", 30)
    period = scenario["traffic"]["profiles"][profile]["period_s"]
    nodes = r["nodes"]
    n_send = len(nodes)
    offered = n_send * (win1 - win0) / period
    tx = sum(v["n_tx"] for v in nodes.values())
    rx = sum(v["n_rx"] for v in nodes.values())
    part = sum(1 for v in nodes.values() if v["n_tx"] > 0) / max(n_send, 1)
    pdr_off = rx / offered if offered else float("nan")
    lat = r["net"].get("lat_s")
    if formed < formed_min:
        state = "not_formed"
    elif pdr_off < pdr_min or lat is None or lat != lat or lat > lat_max:
        state = "collapsed"
    else:
        state = "healthy"
    return {"offered": offered, "tx_total": tx, "rx_total": rx, "pdr_offered": pdr_off,
            "participation": part, "formed": formed, "state": state}
def ever_joined(jev, t_end):
    """True if the node was synced and had a parent at some moment before t_end."""
    sync = parent = False
    for ts, kind, v in sorted(jev, key=lambda e: e[0]):
        if ts > t_end:
            break
        if kind == "sync":
            sync = v > 0
        else:
            parent = bool(v)
        if sync and parent:
            return True
    return False

def formed_fraction(p, nodes, t_end):
    return sum(ever_joined(p["jev"].get(n, []), t_end) for n in nodes) / max(len(nodes), 1)
