"""Orchestra (receiver-based unicast + common shared) port for the 6TiSCH Simulator.  [PROPOSED]

The 6TiSCH Simulator has no Orchestra implementation (docs/tmp/scheduler_inventory_6tisch-simulator_20261210.md).
MSF's autonomous cells already implement Orchestra's receiver-based unicast rule:
  - own RX cell at hash(own MAC) in slotframe 1            (sf.py allocate_autonomous_rx_cell)
  - TX|SHARED cell at hash(neighbor MAC) while packets for it are queued (tsch.py:453-491, on-demand)
This subclass keeps exactly that and disables everything 6P-related (no negotiated cells, no adaptation,
no housekeeping/relocation). Slotframe 1 gets the Orchestra unicast period; slotframe 0 (Minimal cell,
length = tsch_slotframeLength = 31) plays the role of Orchestra's default_common slotframe.

Loaded at launch by benchmark/adapters/sixtisch_launcher.py, which registers the class in
SimEngine.Mote.sf so that settings.sf_class = "OrchestraPort" resolves to it. The simulator is not modified.
"""
from SimEngine.Mote.sf import SchedulingFunctionMSF

ORCHESTRA_UNICAST_PERIOD = 17


class SchedulingFunctionOrchestraPort(SchedulingFunctionMSF):

    def start(self):
        for handle in (self.SLOTFRAME_HANDLE_AUTONOMOUS_CELLS, self.SLOTFRAME_HANDLE_NEGOTIATED_CELLS):
            # slotframe 2 stays empty; it exists only because get_tx_cells() looks it up
            self.mote.tsch.add_slotframe(slotframe_handle=handle, length=ORCHESTRA_UNICAST_PERIOD)
        self.allocate_autonomous_rx_cell()
        # no _housekeeping_collision(): nothing to relocate without negotiated cells

    # --- 6P / adaptation disabled ------------------------------------------------
    def indication_neighbor_added(self, neighbor_mac_addr):
        pass

    def indication_tx_cell_elapsed(self, cell, sent_packet):
        pass

    def indication_rx_cell_elapsed(self, cell, received_packet):
        pass

    def indication_parent_change(self, old_parent, new_parent):
        pass

    def detect_schedule_inconsistency(self, peerMac):
        pass

    def clear_to_send_EBs_DATA(self):
        # like SFNone: no negotiated cell is required before sending
        return True
