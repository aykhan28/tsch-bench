/* PoC v3 (3 simulators, stressed): harmonized protocol parameters. Single source: scripts/gen_pilot_v2_3sim.py */
#ifndef PROJECT_CONF_H_
#define PROJECT_CONF_H_

/* 6TiSCH Minimal: single shared cell (ts 0, ch 0), 29-slot slotframe, 10 ms timeslots, 4-channel hopping */
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 0
#define TSCH_SCHEDULE_CONF_DEFAULT_LENGTH      29
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING      tsch_timeslot_timing_us_10000
#define TSCH_CONF_DEFAULT_HOPPING_SEQUENCE     TSCH_HOPPING_SEQUENCE_4_4

/* MAC (= Contiki-NG defaults, tsch-conf.h:382-406; set explicitly for traceability) */
#define TSCH_CONF_MAC_MAX_FRAME_RETRIES        7
#define TSCH_CONF_MAC_MIN_BE                   1
#define TSCH_CONF_MAC_MAX_BE                   5
#undef  QUEUEBUF_CONF_NUM
#define QUEUEBUF_CONF_NUM                      10
/* keep-alive 12..60 s, desync threshold 2 x 60 s = 120 s (defaults, tsch-conf.h:51-72) */

/* RPL-Lite with OF0 (both macros required); DIS interval 30 s (default, rpl-conf.h:321-326) */
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0
#define RPL_CONF_SUPPORTED_OFS                 {&rpl_of0}
#define RPL_CONF_DIS_INTERVAL                  (30 * CLOCK_SECOND)

/* Energest summary every 60 s */
#define SIMPLE_ENERGEST_CONF_PERIOD            (CLOCK_SECOND * 60)

/* Instrumentation: RPL INFO (DIO/DAO/DIS tx, parent switch, found parent), MAC INFO (association done,
 * leaving the network), TSCH per-slot log (EB = bc-0- frames, frame lengths) */
#define LOG_CONF_LEVEL_RPL                     LOG_LEVEL_INFO
#define LOG_CONF_LEVEL_MAC                     LOG_LEVEL_INFO
#define TSCH_LOG_CONF_PER_SLOT                 1
#define TSCH_LOG_CONF_QUEUE_LEN                128

#undef RPL_CONF_MOP
#define RPL_CONF_MOP RPL_MOP_STORING_NO_MULTICAST
#undef ORCHESTRA_CONF_RULES
#define ORCHESTRA_CONF_RULES { &eb_per_time_source, &unicast_per_neighbor_rpl_storing, &default_common }
#undef ORCHESTRA_CONF_UNICAST_SENDER_BASED
#define ORCHESTRA_CONF_UNICAST_SENDER_BASED 1
#undef ORCHESTRA_CONF_EBSF_PERIOD
#define ORCHESTRA_CONF_EBSF_PERIOD 397
#undef ORCHESTRA_CONF_UNICAST_PERIOD
#define ORCHESTRA_CONF_UNICAST_PERIOD 17
#undef ORCHESTRA_CONF_COMMON_SHARED_PERIOD
#define ORCHESTRA_CONF_COMMON_SHARED_PERIOD 31
#endif /* PROJECT_CONF_H_ */
