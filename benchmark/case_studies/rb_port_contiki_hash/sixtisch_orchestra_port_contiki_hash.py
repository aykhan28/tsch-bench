"""Orchestra RB port for the 6TiSCH Simulator with Contiki-NG's receiver hash (docs/M2_SCHEDULER_VARIANCE.md §3).  [PROPOSED]

Identical to benchmark/submissions/orchestra/sixtisch_orchestra_port.py except for the cell of a receiver:
  Contiki-NG (orchestra-rule-unicast-per-neighbor-rpl-ns.c, orchestra-conf.h):
      slot           = ORCHESTRA_LINKADDR_HASH(addr) % 17,   hash = last byte of the link-layer address = Cooja node id
      channel offset = hash % (max - min + 1) + min,         min = 2, max = 3 for a 4-channel hopping sequence
  published port:  slot = 1 + SAX(mac) % 16,  channel = SAX(mac) % 4
The 6TiSCH mote id is the Cooja id - 1 (experiments/pilot_v3_3sim/topology_16n.json), so hash = mote id + 1.
"""
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "submissions", "orchestra", "sixtisch_orchestra_port.py")
_spec = importlib.util.spec_from_file_location("bench_orchestra_port_base", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def _mote_id(mac_addr):
    b = [int(x, 16) for x in mac_addr.split("-")]
    if b[5] == 1 and b[6] == 0 and b[7] == 0:      # the root's EUI-64 in the 6TiSCH Simulator: 02-00-00-00-00-01-00-00
        return 0
    return b[6] * 256 + b[7]


class SchedulingFunctionOrchestraPortContikiHash(_base.SchedulingFunctionOrchestraPort):
    def _compute_autonomous_cell(self, mac_addr):
        slotframe = self.mote.tsch.get_slotframe(self.SLOTFRAME_HANDLE_AUTONOMOUS_CELLS)
        h = (_mote_id(mac_addr) + 1) & 0xff
        return int(h % slotframe.length), int(h % 2 + 2)
