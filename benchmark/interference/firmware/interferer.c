/*
 * Foreign IEEE 802.15.4 traffic for the Cooja interference test (benchmark/interference/README.md).
 *
 * One mote of another PAN (0xb56d, as seen in the FIT IoT-LAB Grenoble pilot logs) sends data frames with Poisson
 * arrivals at IFR_RATE_MILLI / 1000 frames per second. Each frame goes out on a channel drawn uniformly from the
 * benchmark's TSCH hopping sequence (TSCH_HOPPING_SEQUENCE_4_4 = 15, 25, 26, 20), without CCA, and is IFR_LEN bytes
 * long (MAC header + payload, FCS added by the radio). The radio is off between frames, so the mote never receives.
 * The mote logs nothing, so the benchmark's KPI parser does not see it.
 */
#include "contiki.h"
#include "dev/radio.h"
#include "net/netstack.h"
#include "lib/random.h"
#include <math.h>
#include <string.h>

#ifndef IFR_RATE_MILLI
#define IFR_RATE_MILLI 5000
#endif
#ifndef IFR_LEN
#define IFR_LEN 90
#endif

static const uint8_t channels[] = { 15, 25, 26, 20 };
static uint8_t frame[IFR_LEN];
static struct etimer et;

PROCESS(interferer_process, "foreign 802.15.4 traffic");
AUTOSTART_PROCESSES(&interferer_process);

static clock_time_t
next_gap(void)
{
  /* exponential inter-arrival time, at least one clock tick */
  double u = ((double)random_rand() + 1.0) / ((double)RANDOM_RAND_MAX + 2.0);
  double gap_s = -log(u) * 1000.0 / (double)IFR_RATE_MILLI;
  clock_time_t t = (clock_time_t)(gap_s * CLOCK_SECOND);
  return t > 0 ? t : 1;
}

PROCESS_THREAD(interferer_process, ev, data)
{
  static uint8_t seq;
  PROCESS_BEGIN();
  NETSTACK_RADIO.off();
  /* data frame, PAN ID compression, short dst and src addresses */
  memset(frame, 0x5a, sizeof(frame));
  frame[0] = 0x41; frame[1] = 0x88;          /* FCF */
  frame[3] = 0x6d; frame[4] = 0xb5;          /* dst PAN 0xb56d */
  frame[5] = 0xff; frame[6] = 0xff;          /* dst broadcast */
  frame[7] = 0x34; frame[8] = 0x12;          /* src 0x1234 */
  etimer_set(&et, next_gap());
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&et));
    frame[2] = seq++;
    NETSTACK_RADIO.set_value(RADIO_PARAM_CHANNEL, channels[random_rand() % sizeof(channels)]);
    NETSTACK_RADIO.send(frame, sizeof(frame));
    NETSTACK_RADIO.off();
    etimer_set(&et, next_gap());
  }
  PROCESS_END();
}
