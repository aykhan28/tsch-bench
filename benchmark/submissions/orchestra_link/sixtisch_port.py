"""Orchestra link-based unicast (unicast_per_neighbor_link_based, ALICE-inspired) port for the 6TiSCH Simulator.  [PROPOSED]

Contiki-NG (orchestra-rule-unicast-link-based.c): one cell per directed link at
HASH2(from, to) % 17 with HASH2(a, b) = a + 264 b; TX|SHARED towards the parent (once the parent knows
us), RX for each child's link towards us. Channel offset from the sender's hash. Downward links are
not scheduled (no downward data in the scenario); they use the common (Minimal) cell.
"""
import SimEngine.Mote.MoteDefines as d
from sixtisch_sdk import OrchestraStoringPortBase, orch_channel, mac_of_cid


def hash2(a, b):
    return a + 264 * b


class SchedulingFunctionOrchestraLinkPort(OrchestraStoringPortBase):

    def cells_for_parent(self, me, parent):
        return [(hash2(me, parent) % self.PERIOD, orch_channel(me, self.settings.phy_numChans),
                 [d.CELLOPTION_TX, d.CELLOPTION_SHARED], self.parent)]

    def cells_for_child(self, me, child):
        return [(hash2(child, me) % self.PERIOD, orch_channel(child, self.settings.phy_numChans), [d.CELLOPTION_RX],
                 mac_of_cid(self, child))]
