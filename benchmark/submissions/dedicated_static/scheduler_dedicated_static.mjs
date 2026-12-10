/*
 * Static collision-free dedicated schedule for TSCH-Sim.  [PROPOSED]
 * Benchmark plugin: copied into a private TSCH-Sim overlay by benchmark/adapters/tschsim.py.
 *
 * Slotframe 0 (length TSCH_SCHEDULE_CONF_DEFAULT_LENGTH): one shared TX|RX|SHARED advertising cell at slot 0
 *   (as 6TiSCH Minimal) for EBs, DIOs, DIS and any unicast without a dedicated cell.
 * Slotframe 1 (length from the schedule file): dedicated TX / RX cells from BENCH_STATIC_SCHEDULE
 *   (benchmark/submissions/dedicated_static/schedule_<scenario>.json, common 1-based ids).
 * A unicast data frame to a neighbour for which the node owns a dedicated TX cell is bound to slotframe 1
 * (any timeslot); everything else is bound to slotframe 0.
 */
import fs from 'fs';
import config from './config.mjs';
import constants from './constants.mjs';
import * as log from './log.mjs';
import * as time from './time.mjs';

export const plugin_name = "DedicatedStatic";
let schedule = null;

function set_timings()
{
    const n = config.TSCH_SCHEDULE_CONF_DEFAULT_LENGTH;
    time.timeline.slot_timings = new Array(n).fill(config.MAC_SLOT_DURATION_US / 1000000);
}

export function on_new_time_source(node, old_neighbor, new_neighbor) {}
export function on_child_added(node, addr) {}
export function on_child_removed(node, addr) {}
export function on_tx(node, packet, status_ok) {}
export function on_rx(node, packet) {}
export function add_root(node, root_id) {}
export function on_node_becomes_root(node) {}

export function on_packet_ready(node, packet)
{
    let sf = 0;
    if (packet.packetbuf.PACKETBUF_ATTR_FRAME_TYPE === constants.FRAME802154_DATAFRAME
        && packet.nexthop_id > 0 && node.ds_tx_to.has(packet.nexthop_id)) {
        sf = 1;
    }
    packet.packetbuf.PACKETBUF_ATTR_TSCH_SLOTFRAME = sf;
    packet.packetbuf.PACKETBUF_ATTR_TSCH_TIMESLOT = 0xffffffff;
    packet.packetbuf.PACKETBUF_ATTR_TSCH_CHANNEL_OFFSET = 0xffffffff;
    return true;
}

export function node_init(node)
{
    const sf_common = node.add_slotframe(0, "default", config.TSCH_SCHEDULE_CONF_DEFAULT_LENGTH);
    node.add_cell(sf_common,
                  constants.CELL_OPTION_RX | constants.CELL_OPTION_TX | constants.CELL_OPTION_SHARED,
                  constants.CELL_TYPE_ADVERTISING, constants.BROADCAST_ID, 0, 0);
    const sf_ded = node.add_slotframe(1, "dedicated", schedule.slotframe);
    node.ds_tx_to = new Set();
    let ntx = 0, nrx = 0;
    for (const c of schedule.cells) {
        if (c.tx === node.id) {
            node.add_cell(sf_ded, constants.CELL_OPTION_TX, constants.CELL_TYPE_NORMAL, c.rx, c.slot, c.ch, true);
            node.ds_tx_to.add(c.rx);
            ntx++;
        } else if (c.rx === node.id) {
            node.add_cell(sf_ded, constants.CELL_OPTION_RX, constants.CELL_TYPE_NORMAL, c.tx, c.slot, c.ch, true);
            nrx++;
        }
    }
    log.log(log.INFO, node, "TSCH", `*** dedicated static: ${ntx} tx + ${nrx} rx cells in slotframe 1 (size ${schedule.slotframe})`);
}

export function initialize()
{
    if (!config.hasOwnProperty("TSCH_SCHEDULE_CONF_DEFAULT_LENGTH")) {
        config.TSCH_SCHEDULE_CONF_DEFAULT_LENGTH = 7;
    }
    schedule = JSON.parse(fs.readFileSync(config.BENCH_STATIC_SCHEDULE, "utf8"));
    if (schedule.slotframe !== config.TSCH_SCHEDULE_CONF_DEFAULT_LENGTH) {
        /* both slotframes must have the same length so the timeline stays uniform */
        throw new Error("dedicated slotframe length differs from TSCH_SCHEDULE_CONF_DEFAULT_LENGTH");
    }
    log.log(log.INFO, null, "TSCH", `initializing dedicated static schedule, ${schedule.cells.length} cells`);
    set_timings();
}
