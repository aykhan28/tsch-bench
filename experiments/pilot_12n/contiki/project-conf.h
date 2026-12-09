/* Pilot 12n: protocol parameters matched to the 6TiSCH Simulator config
 * (experiments/pilot_12n/6tisch/config_*.json). See README.md. */
#ifndef PROJECT_CONF_H_
#define PROJECT_CONF_H_

/* 6TiSCH Minimal: single shared cell (ts 0, ch 0) in a 101-slot slotframe */
#define TSCH_SCHEDULE_CONF_WITH_6TISCH_MINIMAL 1
#define TSCH_SCHEDULE_CONF_DEFAULT_LENGTH      101
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING      tsch_timeslot_timing_us_10000

/* MAC parameters aligned with 6TiSCH Simulator defaults */
#define TSCH_CONF_MAC_MAX_FRAME_RETRIES        5   /* 6tisch tsch_max_tx_retries = 5 */
#define TSCH_CONF_MAC_MIN_BE                   1   /* 6tisch TSCH_MIN_BACKOFF_EXPONENT */
#define TSCH_CONF_MAC_MAX_BE                   7   /* 6tisch TSCH_MAX_BACKOFF_EXPONENT */
#undef  QUEUEBUF_CONF_NUM
#define QUEUEBUF_CONF_NUM                      10  /* 6tisch tsch_tx_queue_size = 10 */

/* RPL-Lite with OF0 (both macros are required) */
#define RPL_CONF_OF_OCP                        RPL_OCP_OF0
#define RPL_CONF_SUPPORTED_OFS                 {&rpl_of0}

/* Energest summary every 60 s (= 6tisch radio_stats_log_period_s) */
#define SIMPLE_ENERGEST_CONF_PERIOD            (CLOCK_SECOND * 60)

/* Control-overhead instrumentation (Phase 3):
 * RPL INFO -> "sending a ...-DIO", "received a ...-DIO", "sending a DAO seqno", "received a DAO from", DIS
 *             (rpl-icmp6.c:378-386, :508-512, :681-687, :760-768)
 * TSCH per-slot log -> "bc-0-<n> tx|rx" = EB frames at MAC level (tsch-log.c:94-118) */
#define LOG_CONF_LEVEL_RPL                     LOG_LEVEL_INFO
#define TSCH_LOG_CONF_PER_SLOT                 1
#define TSCH_LOG_CONF_QUEUE_LEN                64

#endif /* PROJECT_CONF_H_ */
