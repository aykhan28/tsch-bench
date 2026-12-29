# Node numbering and Orchestra in Cooja (tree16_v3, seeds 3001-3010)

Healthy median latency [s] (not healthy runs of 10) under each address hash:

| Scheduler | Profile | default (id) | reversed (255 - id) | scrambled (7 id) |
|---|---|---|---|---|
| Orchestra RB | R1_light | 0.316 (0) | 0.149 (0), p = 0.00018 | 0.218 (0), p = 0.00018 |
| Orchestra RB | R2_mod | 0.336 (0) | 0.162 (0), p = 0.00018 | 0.227 (0), p = 0.00018 |
| Orchestra RB | R3_heavy | 0.346 (0) | 0.168 (0), p = 0.00018 | 0.248 (0), p = 0.00018 |
| Orchestra SB | R1_light | 0.270 (0) | 0.159 (0), p = 0.00018 | 0.216 (0), p = 0.00018 |
| Orchestra SB | R2_mod | 0.269 (0) | 0.162 (0), p = 0.00018 | 0.215 (0), p = 0.00018 |
| Orchestra SB | R3_heavy | 0.269 (0) | 0.161 (0), p = 0.00018 | 0.218 (0), p = 0.00018 |
| Orchestra link-based | R1_light | 0.211 (0) | 0.230 (0), p = 0.00018 | 0.202 (0), p = 0.0073 |
| Orchestra link-based | R2_mod | 0.212 (0) | 0.229 (0), p = 0.00018 | 0.204 (0), p = 0.00044 |
| Orchestra link-based | R3_heavy | 0.214 (0) | 0.232 (0), p = 0.00018 | 0.206 (0), p = 0.00044 |

Order (leaderboard key with PDR at 1%; Minimal with its published default-hash runs):

| Hash | Profile | order |
|---|---|---|
| default | R1_light | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| reversed | R1_light | Orchestra RB > Orchestra SB > Orchestra link-based > 6TiSCH Minimal |
| scrambled | R1_light | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| default | R2_mod | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| reversed | R2_mod | Orchestra SB > Orchestra RB > Orchestra link-based > 6TiSCH Minimal |
| scrambled | R2_mod | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| default | R3_heavy | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| reversed | R3_heavy | Orchestra SB > Orchestra RB > Orchestra link-based > 6TiSCH Minimal |
| scrambled | R3_heavy | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
