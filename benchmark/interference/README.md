# Foreign 802.15.4 traffic (Cooja)

`run_interference.py` adds one transmitter of another PAN (0xb56d, the PAN heard in the FIT IoT-LAB Grenoble pilot
logs) to the tree16_v3 Cooja scenario and reruns the benchmark schedulers; `analyze_interference.py` scores the runs
with the v2 rule and compares them with the published runs (rate 0). Results and discussion: `docs/FOREIGN_TRAFFIC.md`.

- `firmware/interferer.c`: Contiki-NG app (nullnet, nullmac), Poisson frames of 90 B (+ FCS) at `IFR_RATE_MILLI`/1000
  frames per second, each on a channel drawn from the benchmark hopping sequence {15, 25, 26, 20}, no CCA, radio off
  between frames, no log output.
- The interferer sits at the centroid of the node positions and uses the scenario's UDGM radio (50 m range, 100 m
  interference range), so it interferes with the nodes within 100 m of the centroid on the channel it uses.
- Everything else (firmware, `.csc`, seeds, KPI parser, collapse rule) is the unchanged benchmark run.

```bash
python3 benchmark/interference/run_interference.py --rates 20 80 320 --profiles R1_light R3_heavy --seeds 10 --max-cooja 2
python3 benchmark/interference/analyze_interference.py
```
