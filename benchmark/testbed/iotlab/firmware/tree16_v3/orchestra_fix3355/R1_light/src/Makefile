# Pilot 12n firmware: TSCH + 6TiSCH Minimal + RPL-Lite OF0 + periodic UDP to root
CONTIKI_PROJECT = node-root node-sender
all: $(CONTIKI_PROJECT)

SEND_INTERVAL_S ?= 60
CFLAGS += -DSEND_INTERVAL_S=$(SEND_INTERVAL_S)

MAKE_MAC = MAKE_MAC_TSCH
MAKE_ROUTING = MAKE_ROUTING_RPL_LITE
MODULES += os/services/simple-energest

CONTIKI = /tmp/contiki-ng-713c7184ab7a
# --- benchmark submission: orchestra_fix3355 ---
MODULES += os/services/orchestra
# --- iotlab (testbed only) ---
ifeq ($(TARGET),iotlab)
  CFLAGS += -D__int64_t_defined=1
  CFLAGS += -DRF2XX_TX_POWER=PHY_POWER_m17dBm
endif
include $(CONTIKI)/Makefile.include
