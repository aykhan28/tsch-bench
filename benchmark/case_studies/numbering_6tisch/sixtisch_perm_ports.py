"""6TiSCH Simulator Orchestra ports under a renumbering of the nodes (docs/NODE_NUMBERING_DISTRIBUTION.md).  [PROPOSED]

The node at common id c (Cooja id, 6TiSCH mote id + 1) is given hash P_k(c), where P_k is permutation k of
benchmark/case_studies/results/perms.json (the same permutations as the Cooja variants *_hash_perm<k>).
Everything else is the published port. Classes, for k = 0..19:

  SchedulingFunctionNumRbContikiPerm<k>  RB port with Contiki-NG's hash (rb_port_contiki_hash): slot = P(c) % 17,
                                         channel offset = P(c) % 2 + 2
  SchedulingFunctionNumRbStockPerm<k>    published RB port (MSF SAX hash of the MAC): slot = 1 + SAX(mac of node P(c)) % 16,
                                         channel = SAX(...) % channels, i.e. the published hash with the ids renumbered
  SchedulingFunctionNumSbPerm<k>         sender-based port: cells at P(sender) % 17
  SchedulingFunctionNumLinkPerm<k>       link-based port: HASH2(P(a), P(b)) % 17
Identity "perm" (k = "id") gives back each published port exactly.
"""
import importlib.util
import json
import os

import SimEngine.Mote.MoteDefines as d
from sixtisch_sdk import mac_of_cid, orch_channel, cid_of_mac

HERE = os.path.dirname(os.path.abspath(__file__))
SUBS = os.path.join(HERE, "..", "..", "submissions")


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_rb = _load(os.path.join(SUBS, "orchestra", "sixtisch_orchestra_port.py"), "num_rb_base")
_sb = _load(os.path.join(SUBS, "orchestra_sender", "sixtisch_port.py"), "num_sb_base")
_link = _load(os.path.join(SUBS, "orchestra_link", "sixtisch_port.py"), "num_link_base")

PERMS = json.load(open(os.path.join(HERE, "..", "results", "perms.json")))["perms"]


def _P(k):
    if k == "id":
        return lambda c: c
    p = PERMS[str(k)]
    return lambda c: p[c - 1] if 1 <= c <= len(p) else c


def _make(k):
    P = _P(k)

    class RbContiki(_rb.SchedulingFunctionOrchestraPort):
        def _compute_autonomous_cell(self, mac_addr):
            slotframe = self.mote.tsch.get_slotframe(self.SLOTFRAME_HANDLE_AUTONOMOUS_CELLS)
            h = P(cid_of_mac(self, mac_addr)) & 0xff
            return int(h % slotframe.length), int(h % 2 + 2)

    class RbStock(_rb.SchedulingFunctionOrchestraPort):
        def _compute_autonomous_cell(self, mac_addr):
            return super()._compute_autonomous_cell(mac_of_cid(self, P(cid_of_mac(self, mac_addr))))

    class Sb(_sb.SchedulingFunctionOrchestraSenderPort):
        def cells_for_parent(self, me, parent):
            return [(P(me) % self.PERIOD, orch_channel(P(me), self.settings.phy_numChans),
                     [d.CELLOPTION_TX, d.CELLOPTION_SHARED], self.parent)]

        def cells_for_child(self, me, child):
            return [(P(child) % self.PERIOD, orch_channel(P(child), self.settings.phy_numChans), [d.CELLOPTION_RX],
                     mac_of_cid(self, child))]

    class Link(_link.SchedulingFunctionOrchestraLinkPort):
        def cells_for_parent(self, me, parent):
            return [(_link.hash2(P(me), P(parent)) % self.PERIOD, orch_channel(P(me), self.settings.phy_numChans),
                     [d.CELLOPTION_TX, d.CELLOPTION_SHARED], self.parent)]

        def cells_for_child(self, me, child):
            return [(_link.hash2(P(child), P(me)) % self.PERIOD, orch_channel(P(child), self.settings.phy_numChans),
                     [d.CELLOPTION_RX], mac_of_cid(self, child))]

    return {"RbContiki": RbContiki, "RbStock": RbStock, "Sb": Sb, "Link": Link}


for _k in list(PERMS) + ["id"]:
    for _n, _c in _make(_k).items():
        _name = "SchedulingFunctionNum%sPerm%s" % (_n, _k)
        _c.__name__ = _name
        globals()[_name] = _c
