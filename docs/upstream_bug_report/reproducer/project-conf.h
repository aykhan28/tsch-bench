#ifndef PROJECT_CONF_H_
#define PROJECT_CONF_H_

/* Orchestra with its default rule set (orchestra-conf.h):
 * eb_per_time_source, unicast_per_neighbor_rpl_ns, default_common.
 * Orchestra requires the 6TiSCH minimal schedule to be off. */
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 0
/* Already the default when building with Orchestra (tsch-conf.h); explicit for clarity. */
#define TSCH_CONF_WITH_LINK_SELECTOR           1

/* 10 packet buffers (value used in the original study). The per-neighbor ring is then 16
 * (tsch-conf.h rounds QUEUEBUF_CONF_NUM up to a power of two) and can hold 15, so one stalled
 * neighbor queue can absorb every buffer of the node. With a power-of-two value (8, or the
 * Cooja platform default 64) the stalled queue holds QUEUEBUF_CONF_NUM - 1 buffers and the
 * node keeps a single free buffer: degraded, not fully blocked. */
#undef  QUEUEBUF_CONF_NUM
#define QUEUEBUF_CONF_NUM                      10

/* OF0 (as in the original 24-node study). With the default MRHOF the 1-hop rank gain
 * (128) is below the parent-switch threshold, so the scripted move below would not make
 * node 3 change its parent; the bug itself is OF-independent (it is in Orchestra). */
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0
#define RPL_CONF_SUPPORTED_OFS                 {&rpl_of0}

#if REPRO_FAST
/* Accelerator only: probe every 10 s instead of 90 s (rpl-conf.h). */
#define RPL_CONF_PROBING_INTERVAL              (10 * CLOCK_SECOND)
#endif

/* Logs used by the test script */
#define LOG_CONF_LEVEL_MAC                     LOG_LEVEL_INFO
#define LOG_CONF_LEVEL_RPL                     LOG_LEVEL_INFO
#define LOG_CONF_LEVEL_APP                     LOG_LEVEL_INFO
#define TSCH_LOG_CONF_PER_SLOT                 0

#endif /* PROJECT_CONF_H_ */
