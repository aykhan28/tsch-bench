"""Static collision-free dedicated schedule for the 6TiSCH Simulator.  [PROPOSED]

Reads benchmark/submissions/dedicated_static/schedule_<scenario>.json (settings key
bench_static_schedule, set by the submission overlay) and installs, in slotframe 1 (length 29), a
dedicated TX cell for each cell where this node transmits and an RX cell where it receives. Slotframe 0
keeps the Minimal shared cell (slot 0) for EBs, DIOs, DIS and any unicast without a dedicated cell.
"""
import json

import SimEngine.Mote.MoteDefines as d
from sixtisch_sdk import PluginSFBase, mac_of_cid


class SchedulingFunctionDedicatedStatic(PluginSFBase):
    HANDLE = 1
    HANDLES = [1]

    def start(self):
        s = json.load(open(self.settings.bench_static_schedule))
        me = self.mote.id + 1
        self.mote.tsch.add_slotframe(slotframe_handle=self.HANDLE, length=s["slotframe"])
        for c in s["cells"]:
            if c["tx"] == me:
                self.add(self.HANDLE, c["slot"], c["ch"], [d.CELLOPTION_TX], mac_of_cid(self, c["rx"]))
            elif c["rx"] == me:
                self.add(self.HANDLE, c["slot"], c["ch"], [d.CELLOPTION_RX], mac_of_cid(self, c["tx"]))
