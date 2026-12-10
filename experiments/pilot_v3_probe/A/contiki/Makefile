# Pilot 12n firmware: TSCH + 6TiSCH Minimal + RPL-Lite OF0 + periodic UDP to root
CONTIKI_PROJECT = node-root node-sender
all: $(CONTIKI_PROJECT)

SEND_INTERVAL_S ?= 60
CFLAGS += -DSEND_INTERVAL_S=$(SEND_INTERVAL_S)

MAKE_MAC = MAKE_MAC_TSCH
MAKE_ROUTING = MAKE_ROUTING_RPL_LITE
MODULES += os/services/simple-energest

CONTIKI = ../../../repos/contiki-ng
include $(CONTIKI)/Makefile.include
