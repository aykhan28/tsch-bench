"""Run outcome from offered load (collapse rule v2, introduced in v1.5).

The v1 rule (PDR_net < 0.95 or mean latency > 10 s) used PDR_net = sum(rx) / sum(tx), which counts only the
packets a node handed to its network stack. A node that never becomes reachable, or that stops sending after it
loses synchronisation, drops out of both sums, so a network in which most nodes are silent can still score
PDR_net = 1. The v2 rule keeps those nodes in the denominator:

  offered       = n_senders * (duration - drain - warmup) / period     what the scenario asks the senders to send
                  (nominal: a node's first packet falls at a random offset, so a node can send one packet more
                  than this in the window and pdr_offered can slightly exceed 1; the largest value in the v1.5
                  runs is 1.015)
  pdr_offered   = received packets generated in the window / offered
  participation = share of senders that handed at least one packet to the stack in the window
  formed        = share of senders that were synchronised and had an RPL parent at some moment before the end of
                  the warm-up (join_600 looks only at t = warm-up, so a node that joined and then fell off counts
                  there as never joined)
  state         = not_formed  if formed < formed_below
                  collapsed   if pdr_offered < pdr_offered_below or mean latency > lat_s_above (or undefined)
                  healthy     otherwise

The thresholds come from the scenario's measurement.collapse_rule. The defaults below are the values used in v1.5.
"""

V2_DEFAULTS = {"pdr_offered_below": 0.90, "lat_s_above": 10.0, "formed_below": 0.8}


def ever_joined(jev, t_end):
    """True if the node was synchronised and had an RPL parent at some moment up to t_end."""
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


def outcome(scenario, profile, r, formed, rule=None):
    rule = dict(V2_DEFAULTS, **(rule or {}))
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
    if formed < rule["formed_below"]:
        state = "not_formed"
    elif pdr_off < rule["pdr_offered_below"] or lat is None or lat != lat or lat > rule["lat_s_above"]:
        state = "collapsed"
    else:
        state = "healthy"
    return {"offered": offered, "tx_total": tx, "rx_total": rx, "pdr_offered": pdr_off,
            "participation": part, "formed": formed, "state": state}
