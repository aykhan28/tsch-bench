/* Pilot 12n sender: one UDP packet to the root every SEND_INTERVAL_S +/- 1 s.
 * Logs: "TX <node_id> <seq>" when handed to the stack, "NOTREACH" otherwise. */
#include "contiki.h"
#include "net/routing/routing.h"
#include "net/netstack.h"
#include "net/ipv6/simple-udp.h"
#include "sys/node-id.h"
#include "lib/random.h"
#include "sys/log.h"
#include <stdio.h>
#include <string.h>

#define LOG_MODULE "App"
#define LOG_LEVEL LOG_LEVEL_INFO
#define UDP_CLIENT_PORT 8765
#define UDP_SERVER_PORT 5678
#ifndef SEND_INTERVAL_S
#define SEND_INTERVAL_S 60
#endif
#define SEND_INTERVAL (SEND_INTERVAL_S * CLOCK_SECOND)

static struct simple_udp_connection udp_conn;
PROCESS(sender_process, "pilot sender");
AUTOSTART_PROCESSES(&sender_process);

PROCESS_THREAD(sender_process, ev, data)
{
  static struct etimer timer;
  static char str[24];
  static uint32_t seq;
  uip_ipaddr_t dest;
  PROCESS_BEGIN();
  simple_udp_register(&udp_conn, UDP_CLIENT_PORT, NULL, UDP_SERVER_PORT, NULL);
  etimer_set(&timer, random_rand() % SEND_INTERVAL);
  while(1) {
    PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer));
    if(NETSTACK_ROUTING.node_is_reachable() && NETSTACK_ROUTING.get_root_ipaddr(&dest)) {
      snprintf(str, sizeof(str), "%u %lu", node_id, (unsigned long)seq);
      LOG_INFO("TX %u %lu\n", node_id, (unsigned long)seq);
      simple_udp_sendto(&udp_conn, str, strlen(str), &dest);
      seq++;
    } else {
      LOG_INFO("NOTREACH\n");
    }
    etimer_set(&timer, SEND_INTERVAL - CLOCK_SECOND + (random_rand() % (2 * CLOCK_SECOND)));
  }
  PROCESS_END();
}
