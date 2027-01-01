# Testbed: senders that stop being delivered

Per run: packets not received at the root, and senders (Cooja id, root = 1) whose last delivered packet
came more than 300 s before the end of the 1800 s run, with the minute of that packet.

| Scheduler | Profile | run | lost | senders stopping (id @ min) |
|---|---|---|---|---|
| minimal | R1_light | exp467387_rep1 | 9 | 15 @ 0.0, 16 @ 0.0 |
| minimal | R1_light | exp467453_rep2 | 15 | 7 @ 15.9, 8 @ 16.0, 9 @ 0.0, 10 @ 0.0 |
| minimal | R1_light | exp467453_rep3 | 7 | 12 @ 19.6, 13 @ 21.9, 16 @ 0.0 |
| minimal | R1_light | exp467453_rep4 | 0 | 6 @ 21.6, 7 @ 24.2, 8 @ 21.4, 9 @ 21.0, 11 @ 5.6 |
| minimal | R1_light | exp468224_rep5 | 19 | 2 @ 22.3, 5 @ 23.3, 7 @ 24.9, 9 @ 18.7, 10 @ 5.0, 11 @ 2.5, 15 @ 0.0 |
| minimal | R3_heavy | exp467387_rep1 | 24 | 6 @ 24.1, 7 @ 6.2, 10 @ 11.2 |
| minimal | R3_heavy | exp467453_rep2 | 32 | 7 @ 9.8, 11 @ 6.5 |
| minimal | R3_heavy | exp467453_rep3 | 14 | 8 @ 2.5, 9 @ 0.0 |
| minimal | R3_heavy | exp467453_rep4 | 41 | 8 @ 12.3, 9 @ 15.4, 15 @ 0.0 |
| minimal | R3_heavy | exp468224_rep5 | 18 | 5 @ 6.0, 7 @ 10.7, 8 @ 24.4, 9 @ 3.7, 10 @ 4.1, 12 @ 0.0, 14 @ 1.4 |
| orchestra | R1_light | exp467387_rep1 | 47 | 4 @ 22.2, 5 @ 18.5, 7 @ 23.3, 10 @ 11.2 |
| orchestra | R1_light | exp467387_rep2 | 16 | 9 @ 21.3, 14 @ 22.1 |
| orchestra | R1_light | exp467453_rep3 | 22 | 5 @ 17.6, 9 @ 21.3 |
| orchestra | R1_light | exp467453_rep4 | 20 | 9 @ 15.2 |
| orchestra | R1_light | exp468224_rep5 | 19 | 5 @ 22.6, 13 @ 17.6 |
| orchestra | R3_heavy | exp467387_rep1 | 77 | 4 @ 22.8, 15 @ 16.6 |
| orchestra | R3_heavy | exp467387_rep2 | 47 | 16 @ 23.6 |
| orchestra | R3_heavy | exp467453_rep3 | 51 | 5 @ 14.5 |
| orchestra | R3_heavy | exp467453_rep4 | 156 | 4 @ 10.8, 5 @ 17.6, 7 @ 24.6, 9 @ 16.3, 10 @ 18.2, 16 @ 21.1 |
| orchestra | R3_heavy | exp468224_rep5 | 31 | 5 @ 15.5 |
| orchestra_fix3355 | R1_light | exp467453_rep1 | 1 | — |
| orchestra_fix3355 | R1_light | exp467453_rep2 | 1 | — |
| orchestra_fix3355 | R1_light | exp468224_rep3 | 0 | — |
| orchestra_fix3355 | R3_heavy | exp467453_rep1 | 0 | — |
| orchestra_fix3355 | R3_heavy | exp467453_rep2 | 0 | — |
| orchestra_fix3355 | R3_heavy | exp468224_rep3 | 0 | — |
| orchestra_link | R1_light | exp467387_rep1 | 4 | — |
| orchestra_link | R1_light | exp467453_rep2 | 1 | — |
| orchestra_link | R1_light | exp467453_rep3 | 4 | — |
| orchestra_link | R1_light | exp467453_rep4 | 0 | — |
| orchestra_link | R1_light | exp467453_rep5 | 5 | — |
| orchestra_link | R3_heavy | exp467387_rep1 | 3 | — |
| orchestra_link | R3_heavy | exp467453_rep2 | 11 | — |
| orchestra_link | R3_heavy | exp467453_rep3 | 3 | — |
| orchestra_link | R3_heavy | exp467453_rep4 | 6 | — |
| orchestra_link | R3_heavy | exp468224_rep5 | 6 | — |
| orchestra_sender | R1_light | exp467387_rep1 | 2 | — |
| orchestra_sender | R1_light | exp467387_rep2 | 3 | — |
| orchestra_sender | R1_light | exp467453_rep3 | 4 | — |
| orchestra_sender | R1_light | exp467453_rep4 | 2 | — |
| orchestra_sender | R1_light | exp468224_rep5 | 0 | — |
| orchestra_sender | R3_heavy | exp467387_rep1 | 1 | — |
| orchestra_sender | R3_heavy | exp467387_rep2 | 2 | — |
| orchestra_sender | R3_heavy | exp467453_rep3 | 4 | — |
| orchestra_sender | R3_heavy | exp467453_rep4 | 9 | — |
| orchestra_sender | R3_heavy | exp468224_rep5 | 2 | — |

| Scheduler | Profile | runs with a stopping sender |
|---|---|---|
| minimal | R1_light | 5/5 |
| minimal | R3_heavy | 5/5 |
| orchestra | R1_light | 5/5 |
| orchestra | R3_heavy | 5/5 |
| orchestra_fix3355 | R1_light | 0/3 |
| orchestra_fix3355 | R3_heavy | 0/3 |
| orchestra_link | R1_light | 0/5 |
| orchestra_link | R3_heavy | 0/5 |
| orchestra_sender | R1_light | 0/5 |
| orchestra_sender | R3_heavy | 0/5 |
