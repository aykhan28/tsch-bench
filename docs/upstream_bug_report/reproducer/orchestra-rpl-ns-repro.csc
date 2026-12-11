<?xml version="1.0" encoding="UTF-8"?>
<simconf version="2023090101">
  <simulation>
    <title>Orchestra rpl_ns: unicast to former time source stalls the TSCH queue</title>
    <randomseed>123456</randomseed>
    <motedelay_us>1000000</motedelay_us>
    <radiomedium>
      org.contikios.cooja.radiomediums.UDGM
      <transmitting_range>50.0</transmitting_range>
      <interference_range>100.0</interference_range>
      <success_ratio_tx>1.0</success_ratio_tx>
      <success_ratio_rx>1.0</success_ratio_rx>
    </radiomedium>
    <events>
      <logoutput>40000</logoutput>
    </events>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <description>root (udp-server)</description>
      <source>[CONFIG_DIR]/udp-server.c</source>
      <commands>$(MAKE) -j$(CPUS) udp-server.cooja TARGET=cooja</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.IPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <mote>
        <interface_config>
          org.contikios.cooja.interfaces.Position
          <pos x="0.0" y="0.0" />
        </interface_config>
        <interface_config>
          org.contikios.cooja.contikimote.interfaces.ContikiMoteID
          <id>1</id>
        </interface_config>
      </mote>
    </motetype>
    <motetype>
      org.contikios.cooja.contikimote.ContikiMoteType
      <description>node (udp-client)</description>
      <source>[CONFIG_DIR]/udp-client.c</source>
      <commands>$(MAKE) -j$(CPUS) udp-client.cooja TARGET=cooja</commands>
      <moteinterface>org.contikios.cooja.interfaces.Position</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiMoteID</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRS232</moteinterface>
      <moteinterface>org.contikios.cooja.interfaces.IPAddress</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiRadio</moteinterface>
      <moteinterface>org.contikios.cooja.contikimote.interfaces.ContikiClock</moteinterface>
      <mote>
        <interface_config>
          org.contikios.cooja.interfaces.Position
          <pos x="40.0" y="0.0" />
        </interface_config>
        <interface_config>
          org.contikios.cooja.contikimote.interfaces.ContikiMoteID
          <id>2</id>
        </interface_config>
      </mote>
      <mote>
        <interface_config>
          org.contikios.cooja.interfaces.Position
          <pos x="80.0" y="0.0" />
        </interface_config>
        <interface_config>
          org.contikios.cooja.contikimote.interfaces.ContikiMoteID
          <id>3</id>
        </interface_config>
      </mote>
    </motetype>
  </simulation>
  <plugin>
    org.contikios.cooja.plugins.ScriptRunner
    <plugin_config>
      <script>/*
 * Orchestra rpl_ns stall reproducer.
 *  t = 0     : 1 = root (0,0); 2 = S (40,0) hears 1 and 3; 3 = N (80,0) hears only 2.
 *              N associates to TSCH through S (time source S) and takes S as RPL parent.
 *  30 s after N selects S as RPL parent: N is moved to (30,30): it now hears the root AND still hears S.
 *              RPL switches N's parent S -&gt; root, TSCH switches the time source S -&gt; root,
 *              and rpl_ns new_time_source() removes the Tx link at S's slot although S is
 *              still a neighbor. Later unicast to S (RPL probing, DIO) can never be sent.
 * PASS = no TSCH queue error on any node; FAIL = at least one "! add packet failed" or
 * "! can't send packet". A summary line "REPRO ..." is printed at the end.
 */
TIMEOUT(3600000, timeout_function());
var MOVE_AT = -1; /* us; set 30 s after N picks S as its first RPL parent */
var moved = false;
var qerr = 0, firstErr = -1, eqfull = 0;
var txN = 0, rxN = 0, txN2 = 0, rxN2 = 0; /* app packets of N (all / after t = 2700 s, last 15 min) */
var switched = -1, removed = 0;
timeout_function = function() {
  log.log("REPRO queue_errors=" + qerr + " first_error_s=" + (firstErr &lt; 0 ? "none" : (firstErr / 1e6).toFixed(1))
          + " eb_enqueue_errors=" + eqfull + " moved_s=" + (moved ? (MOVE_AT / 1e6).toFixed(1) : "never") + " N_parent_switch_s=" + (switched &lt; 0 ? "none" : (switched / 1e6).toFixed(1))
          + " N_app_tx=" + txN + " root_rx_from_N=" + rxN
          + " N_app_tx_after2700s=" + txN2 + " root_rx_from_N_after2700s=" + rxN2 + "\n");
  if (qerr &gt; 0) { log.log("REPRO RESULT: FAIL (bug reproduced)\n"); log.testFailed(); }
  else { log.log("REPRO RESULT: PASS\n"); log.testOK(); }
};
while (true) {
  log.log(time + " ID:" + id + " " + msg + "\n");
  if (MOVE_AT &lt; 0 &amp;&amp; id == 3 &amp;&amp; msg.indexOf("parent switch: (NULL IP addr) -&gt; fe80::202:2:2:2") &gt;= 0) {
    MOVE_AT = time + 30000000;
  }
  if (!moved &amp;&amp; MOVE_AT &gt;= 0 &amp;&amp; time &gt;= MOVE_AT) {
    sim.getMoteWithID(3).getInterfaces().getPosition().setCoordinates(30, 30, 0);
    moved = true;
    log.log(time + " SCRIPT: moved node 3 to (30,30)\n");
  }
  if (msg.indexOf("! add packet failed") &gt;= 0 || msg.indexOf("! can't send packet") &gt;= 0) {
    qerr++;
    if (firstErr &lt; 0) firstErr = time;
  }
  if (msg.indexOf("! could not enqueue EB") &gt;= 0) eqfull++;
  if (id == 3 &amp;&amp; msg.indexOf("update time source: 0002") &gt;= 0 &amp;&amp; switched &lt; 0) switched = time;
  if (id == 3 &amp;&amp; msg.indexOf("Sending request") &gt;= 0) { txN++; if (time &gt;= 2700000000) txN2++; }
  if (id == 1 &amp;&amp; msg.indexOf("Received request") &gt;= 0 &amp;&amp; msg.indexOf("::203:3:3:3") &gt;= 0) {
    rxN++; if (time &gt;= 2700000000) rxN2++;
  }
  YIELD();
}</script>
      <active>true</active>
    </plugin_config>
  </plugin>
</simconf>
