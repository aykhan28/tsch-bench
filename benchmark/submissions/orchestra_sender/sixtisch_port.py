"""Orchestra sender-based unicast (unicast_per_neighbor_rpl_storing, SENDER_BASED=1) port for the 6TiSCH Simulator.  [PROPOSED]

Contiki-NG (orchestra-rule-unicast-per-neighbor-rpl-storing.c): a node transmits in its own slot
HASH(me) % 17 (TX|SHARED to the parent once the parent knows us) and listens in each child's slot
HASH(child) % 17, on channel offset of the sender. Downward unicast is not scheduled here (no downward
data in the scenario); it uses the common (Minimal) cell.
"""
import SimEngine.Mote.MoteDefines as d
from sixtisch_sdk import OrchestraStoringPortBase, orch_channel


class SchedulingFunctionOrchestraSenderPort(OrchestraStoringPortBase):

    def cells_for_parent(self, me, parent):
        return [(me % self.PERIOD, orch_channel(me, self.settings.phy_numChans), [d.CELLOPTION_TX, d.CELLOPTION_SHARED],
                 self.parent)]

    def cells_for_child(self, me, child):
        from sixtisch_sdk import mac_of_cid
        return [(child % self.PERIOD, orch_channel(child, self.settings.phy_numChans), [d.CELLOPTION_RX],
                 mac_of_cid(self, child))]
