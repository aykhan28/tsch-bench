# Minimal reproducer: Orchestra rpl_ns + TSCH link selector, unicast to a former time source stalls.
# Sources udp-client.c / udp-server.c are unmodified copies of examples/rpl-udp.
CONTIKI_PROJECT = udp-client udp-server
all: $(CONTIKI_PROJECT)

# Point this at a Contiki-NG checkout (default: this folder copied to examples/orchestra-rpl-ns-repro)
CONTIKI ?= ../..

MAKE_MAC = MAKE_MAC_TSCH
MAKE_ROUTING = MAKE_ROUTING_RPL_LITE
MODULES += os/services/orchestra

# REPRO_FAST=1 (default): RPL probing every 10 s so the queue fills within a few simulated minutes.
# REPRO_FAST=0: stock RPL-Lite probing interval (90 s); the same failure appears, only later.
REPRO_FAST ?= 1
CFLAGS += -DREPRO_FAST=$(REPRO_FAST)

include $(CONTIKI)/Makefile.include
