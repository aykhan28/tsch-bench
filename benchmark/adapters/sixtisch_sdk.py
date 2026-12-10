"""Helpers for 6TiSCH Simulator scheduler plugins (imported by plugins; on sys.path via sixtisch_launcher).  [PROPOSED]

Ids: the benchmark uses the common 1-based id of Cooja/TSCH-Sim (root = 1); 6TiSCH mote id = common id - 1.
Orchestra hashes follow Contiki-NG defaults exactly (orchestra-conf.h): HASH(addr) = last byte of the link
address = common id, HASH2(a, b) = a + 264 * b, unicast channel offset = HASH % (MAX - MIN + 1) + MIN with
MIN = 2, MAX = channels - 1 for > 2 channels.
"""
import SimEngine.Mote.MoteDefines as d
from SimEngine.Mote.sf import SchedulingFunctionBase


def cid_of_mac(sf, mac):
    return sf.engine.get_mote_by_mac_addr(mac).id + 1


def mac_of_cid(sf, cid):
    for m in sf.engine.motes:
        if m.id == cid - 1:
            return m.get_mac_addr()
    raise KeyError(cid)


def orch_channel(cid, nchans):
    lo = 2 if nchans > 2 else 1
    hi = max(lo, nchans - 1)
    return cid % (hi - lo + 1) + lo


class PluginSFBase(SchedulingFunctionBase):
    """No 6P, no negotiation; subclasses install cells in their own slotframes."""

    def start(self):
        pass

    def stop(self):
        for handle in getattr(self, "HANDLES", []):
            sf = self.mote.tsch.get_slotframe(handle)
            if sf is None:
                continue
            for _, cells in list(sf.slots.items()):
                for c in list(cells):
                    sf.delete(c)
            self.mote.tsch.delete_slotframe(handle)

    def add(self, handle, slot, ch, opts, neighbor):
        self.mote.tsch.addCell(slotOffset=slot, channelOffset=ch, neighbor=neighbor, cellOptions=opts,
                               slotframe_handle=handle)

    def remove(self, handle, slot, ch, opts, neighbor):
        self.mote.tsch.deleteCell(slotOffset=slot, channelOffset=ch, neighbor=neighbor, cellOptions=opts,
                                  slotframe_handle=handle)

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

    def recv_request(self, packet):
        pass

    def clear_to_send_EBs_DATA(self):
        return True


class OrchestraStoringPortBase(PluginSFBase):
    """Orchestra unicast rule with RPL-storing-style neighbour knowledge, on a non-storing 6TiSCH RPL.

    Children are learnt from DAOs that a child unicasts to us naming us as its parent (storing-mode RPL
    learns them the same way, from DAOs). They expire after 3 DAO periods without such a DAO.
    'parent knows us' (Contiki/TSCH-Sim orchestra_parent_knows_us) becomes true when our own DAO to the
    current parent is link-layer acknowledged; until then unicast to the parent uses the common cell.
    """
    HANDLE = 1
    HANDLES = [1]
    PERIOD = 17

    def __init__(self, mote):
        super().__init__(mote)
        self.children = {}          # child mac -> asn of last DAO
        self.parent = None
        self.parent_knows_us = False
        self.parent_cells = []      # (slot, ch, opts, neighbor)
        self.child_cells = {}       # mac -> list of (slot, ch, opts, neighbor)

    # --- to be provided by the rule
    def cells_for_parent(self, me, parent):
        raise NotImplementedError

    def cells_for_child(self, me, child):
        raise NotImplementedError

    # --- lifecycle
    def start(self):
        self.mote.tsch.add_slotframe(slotframe_handle=self.HANDLE, length=self.PERIOD)

    def stop(self):
        super().stop()
        self.children, self.parent_cells, self.child_cells = {}, [], {}
        self.parent, self.parent_knows_us = None, False

    def _set_parent_cells(self, on):
        for c in self.parent_cells:
            self.remove(self.HANDLE, *c)
        self.parent_cells = []
        if on and self.parent is not None:
            me, p = cid_of_mac(self, self.mote.get_mac_addr()), cid_of_mac(self, self.parent)
            self.parent_cells = self.cells_for_parent(me, p)
            for c in self.parent_cells:
                self.add(self.HANDLE, *c)

    def indication_parent_change(self, old_parent, new_parent):
        self.parent, self.parent_knows_us = new_parent, False
        self._set_parent_cells(False)

    def indication_tx_cell_elapsed(self, cell, sent_packet):
        p = sent_packet
        if (p is not None and not self.parent_knows_us and p.get(u'type') == d.PKT_TYPE_DAO
                and p[u'mac'][u'dstMac'] == self.parent and p not in self.mote.tsch.txQueue
                and p[u'mac'][u'retriesLeft'] >= 0):
            self.parent_knows_us = True
            self._set_parent_cells(True)

    def indication_rx_cell_elapsed(self, cell, received_packet):
        p = received_packet
        asn = self.engine.getAsn()
        if (p is not None and p.get(u'type') == d.PKT_TYPE_DAO
                and p[u'mac'][u'dstMac'] == self.mote.get_mac_addr()
                and p.get(u'app', {}).get(u'parent_addr') == self.mote.get_ipv6_global_addr()):
            child = p[u'mac'][u'srcMac']
            if child not in self.children:
                me, c = cid_of_mac(self, self.mote.get_mac_addr()), cid_of_mac(self, child)
                self.child_cells[child] = self.cells_for_child(me, c)
                for x in self.child_cells[child]:
                    self.add(self.HANDLE, *x)
            self.children[child] = asn
        ttl = 3 * self.settings.rpl_daoPeriod / self.settings.tsch_slotDuration
        for child, last in list(self.children.items()):
            if asn - last > ttl:
                for x in self.child_cells.pop(child, []):
                    self.remove(self.HANDLE, *x)
                del self.children[child]
