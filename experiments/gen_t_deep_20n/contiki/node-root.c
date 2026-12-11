/* Pilot 12n DODAG root / UDP sink. Logs: "RX <src_node_id> <seq> <hops>" */
#include "contiki.h"
#include "net/routing/routing.h"
#include "net/netstack.h"
#include "net/ipv6/simple-udp.h"
#include "net/ipv6/uip.h"
#include "sys/log.h"
#include <stdlib.h>
#include <string.h>

#define LOG_MODULE "App"
#define LOG_LEVEL LOG_LEVEL_INFO
#define UDP_CLIENT_PORT 8765
#define UDP_SERVER_PORT 5678

static struct simple_udp_connection udp_conn;
PROCESS(root_process, "pilot root");
AUTOSTART_PROCESSES(&root_process);

static void
rx_cb(struct simple_udp_connection *c, const uip_ipaddr_t *sender_addr,
      uint16_t sender_port, const uip_ipaddr_t *receiver_addr,
      uint16_t receiver_port, const uint8_t *data, uint16_t datalen)
{
  char buf[32];
  unsigned src = 0, seq = 0;
  uint16_t n = datalen < sizeof(buf) - 1 ? datalen : sizeof(buf) - 1;
  memcpy(buf, data, n);
  buf[n] = '\0';
  /* payload: "<src_node_id> <seq>" ; hops from the IPv6 hop limit (start 64) */
  char *end;
  src = (unsigned)strtoul(buf, &end, 10);
  seq = (unsigned)strtoul(end, NULL, 10);
  LOG_INFO("RX %u %u %u\n", src, seq, (unsigned)(UIP_TTL - UIP_IP_BUF->ttl + 1));
}

PROCESS_THREAD(root_process, ev, data)
{
  PROCESS_BEGIN();
  NETSTACK_ROUTING.root_start();
  simple_udp_register(&udp_conn, UDP_SERVER_PORT, NULL, UDP_CLIENT_PORT, rx_cb);
  PROCESS_END();
}
