# Headline table

Solve rate, clean subset with the 95% interval over tasks, all-task value in brackets

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| Untrained, multi-turn with the example | 19.7 [17.3, 22.3] (21.8) | 23.9 [21.3, 26.6] (25.0) | 13.0 [10.9, 15.2] (13.9) | 22.4 [19.1, 25.8] (23.8) | 19.0 [15.2, 22.9] (19.2) |
| Untrained, single-turn | 38.7 [35.1, 42.4] (41.8) | 46.3 [42.7, 50.1] (50.2) | 29.8 [26.3, 33.4] (32.0) | 41.5 [37.3, 45.8] (45.5) | 45.1 [39.3, 51.1] (45.0) |
| Untrained, multi-turn without the example | 36.3 [32.5, 40.1] (40.0) | 47.0 [43.2, 50.7] (51.1) | 27.5 [23.8, 31.1] (28.6) | 45.2 [40.5, 50.0] (48.9) | 39.5 [33.5, 45.5] (39.9) |
| RFT, multi-turn | 35.4 [32.3, 38.5] (38.7) | 40.4 [37.1, 43.8] (43.7) | 29.8 [26.5, 33.1] (31.3) | 36.2 [32.4, 40.0] (38.9) | 35.5 [30.6, 40.6] (35.8) |
| RFT, single-turn prompt | 45.8 [42.0, 49.6] (51.1) | 54.2 [50.3, 58.0] (57.8) | 37.0 [33.1, 41.0] (41.0) | 45.6 [41.2, 50.1] (49.9) | 49.8 [44.0, 55.6] (50.2) |
| RFT trained single-turn | 51.8 [48.1, 55.5] (55.5) | 57.5 [53.8, 61.1] (60.7) | 44.3 [40.3, 48.5] (47.6) | 49.2 [44.8, 53.6] (53.0) | 55.5 [49.4, 61.5] (55.4) |
| GRPO A, multi-turn | 73.0 [69.4, 76.5] (77.3) | 78.9 [75.5, 82.3] (81.4) | 61.6 [57.3, 65.9] (65.5) | 64.4 [59.8, 69.0] (67.1) | 67.9 [61.7, 74.1] (68.1) |
| Single-turn GRPO | 78.2 [74.3, 82.1] (82.5) | 84.4 [80.8, 87.9] (86.4) | 67.0 [62.3, 71.7] (71.2) | 63.2 [57.8, 68.7] (66.4) | 64.5 [57.0, 71.6] (64.7) |
| Option B, multi-turn | 84.6 [81.2, 87.9] (87.8) | 88.2 [85.2, 91.1] (89.8) | 72.3 [67.9, 76.6] (75.5) | 74.3 [69.5, 78.9] (76.9) | 76.7 [69.7, 83.1] (76.9) |

Planned and not in the table: second and third training seeds of single-turn GRPO (not run), a second training seed of Option B (stopped at step 33 of 100, no adapter), and a model fine-tuned on solved episodes of a 7B model (trained, its evaluation stopped after two files). The runs were ended to finish the project. Every trained model here is one training run.

Lead over the untrained model, points, clean subset with the 95% paired interval, all-task value in brackets.
System-level: the trained model as evaluated, minus the untrained model under each of its three protocols, smallest of the three.
Same-protocol: both models under one prompt other than the original multi-turn one, smallest over the prompts measured.

| model | lead | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|---|
| RFT, multi-turn | system-level | -3.4 [-6.8, 0.1] vs base_single (-3.0) | -6.6 [-10.3, -2.9] vs base_noexample (-7.4) | 0.0 [-3.2, 3.2] vs base_single (-0.7) | -9.1 [-13.4, -4.9] vs base_noexample (-10.0) | -9.6 [-15.2, -4.1] vs base_single (-9.1) |
| RFT, multi-turn | same-protocol | 7.1 [4.0, 10.2] vs base_single (9.3) | 7.8 [4.8, 10.8] vs base_single (7.6) | 7.2 [4.4, 10.1] vs base_single (9.0) | 4.1 [0.7, 7.5] vs base_single (4.4) | 4.7 [0.4, 9.0] vs base_single (5.2) |
| RFT trained single-turn | system-level | 13.1 [10.0, 16.3] vs base_single (13.7) | 10.5 [7.0, 14.0] vs base_noexample (9.7) | 14.5 [11.3, 17.7] vs base_single (15.6) | 4.0 [-0.1, 8.0] vs base_noexample (4.2) | 10.3 [5.6, 15.0] vs base_single (10.4) |
| RFT trained single-turn | same-protocol | 13.1 [10.0, 16.3] vs base_single (13.7) | 11.1 [7.9, 14.4] vs base_single (10.5) | 14.5 [11.3, 17.7] vs base_single (15.6) | 7.7 [4.1, 11.2] vs base_single (7.5) | 10.3 [5.6, 15.0] vs base_single (10.4) |
| GRPO A, multi-turn | system-level | 34.3 [30.6, 38.0] vs base_single (35.6) | 31.9 [28.1, 35.5] vs base_noexample (30.4) | 31.7 [27.9, 35.5] vs base_single (33.5) | 19.2 [14.9, 23.4] vs base_noexample (18.3) | 22.7 [17.1, 28.6] vs base_single (23.1) |
| GRPO A, multi-turn | same-protocol | 29.1 [25.6, 32.6] vs base_single (31.4) | 29.4 [26.0, 32.7] vs base_single (28.7) | 26.5 [23.1, 30.1] vs base_single (29.0) | 16.9 [13.2, 20.8] vs base_single (16.3) | 17.1 [11.7, 22.6] vs base_single (17.2) |
| Single-turn GRPO | system-level | 39.5 [35.1, 43.9] vs base_single (40.7) | 37.4 [33.1, 41.7] vs base_noexample (35.4) | 37.2 [32.8, 41.5] vs base_single (39.2) | 18.0 [12.6, 23.4] vs base_noexample (17.6) | 19.4 [12.0, 26.7] vs base_single (19.8) |
| Single-turn GRPO | same-protocol | 39.5 [35.1, 43.9] vs base_single (40.7) | 38.0 [33.9, 42.0] vs base_single (36.3) | 37.2 [32.8, 41.5] vs base_single (39.2) | 21.7 [16.3, 27.2] vs base_single (20.9) | 19.4 [12.0, 26.7] vs base_single (19.8) |
| Option B, multi-turn | system-level | 45.8 [41.7, 50.1] vs base_single (46.1) | 41.2 [37.1, 45.1] vs base_noexample (38.7) | 42.5 [38.4, 46.7] vs base_single (43.5) | 29.1 [24.0, 34.1] vs base_noexample (28.0) | 31.6 [24.4, 38.7] vs base_single (31.9) |
| Option B, multi-turn | same-protocol | not measured | not measured | not measured | not measured | not measured |

Solve rate, strict subset with the 95% interval over tasks, all-task value in brackets

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| Untrained, multi-turn with the example | 19.0 [16.1, 21.9] (21.8) | 24.1 [21.0, 27.3] (25.0) | 12.5 [10.0, 15.1] (13.9) | 19.3 [15.7, 23.0] (23.8) | 18.3 [14.4, 22.5] (19.2) |
| Untrained, single-turn | 36.9 [32.9, 41.0] (41.8) | 43.9 [39.6, 48.3] (50.2) | 27.6 [23.6, 31.7] (32.0) | 35.9 [31.2, 40.7] (45.5) | 43.5 [37.5, 49.6] (45.0) |
| Untrained, multi-turn without the example | 34.4 [30.3, 38.8] (40.0) | 44.4 [39.9, 48.9] (51.1) | 25.0 [21.1, 29.1] (28.6) | 38.6 [33.2, 44.0] (48.9) | 37.5 [31.0, 44.0] (39.9) |
| RFT, multi-turn | 34.1 [30.6, 37.6] (38.7) | 39.0 [35.2, 42.9] (43.7) | 28.7 [25.0, 32.6] (31.3) | 32.8 [28.5, 37.4] (38.9) | 35.8 [30.4, 41.2] (35.8) |
| RFT, single-turn prompt | 46.0 [41.4, 50.6] (51.1) | 51.2 [46.7, 55.8] (57.8) | 34.1 [29.9, 38.3] (41.0) | 41.2 [36.3, 46.3] (49.9) | 47.7 [41.7, 53.8] (50.2) |
| RFT trained single-turn | 50.4 [46.1, 54.7] (55.5) | 55.4 [51.1, 59.7] (60.7) | 41.7 [37.2, 46.1] (47.6) | 44.3 [39.2, 49.5] (53.0) | 54.0 [47.5, 60.2] (55.4) |
| GRPO A, multi-turn | 72.4 [68.3, 76.5] (77.3) | 78.4 [74.5, 82.2] (81.4) | 59.6 [54.5, 64.7] (65.5) | 59.7 [54.3, 65.2] (67.1) | 67.1 [60.4, 73.5] (68.1) |
| Single-turn GRPO | 78.5 [73.8, 83.2] (82.5) | 86.6 [82.6, 90.2] (86.4) | 66.4 [60.8, 71.7] (71.2) | 57.8 [51.5, 64.2] (66.4) | 64.0 [56.2, 71.7] (64.7) |
| Option B, multi-turn | 84.7 [80.8, 88.6] (87.8) | 88.7 [85.2, 91.9] (89.8) | 71.7 [66.6, 76.6] (75.5) | 69.4 [63.7, 75.1] (76.9) | 76.9 [69.8, 83.5] (76.9) |

Planned and not in the table: second and third training seeds of single-turn GRPO (not run), a second training seed of Option B (stopped at step 33 of 100, no adapter), and a model fine-tuned on solved episodes of a 7B model (trained, its evaluation stopped after two files). The runs were ended to finish the project. Every trained model here is one training run.

Lead over the untrained model, points, strict subset with the 95% paired interval, all-task value in brackets.
System-level: the trained model as evaluated, minus the untrained model under each of its three protocols, smallest of the three.
Same-protocol: both models under one prompt other than the original multi-turn one, smallest over the prompts measured.

| model | lead | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|---|
| RFT, multi-turn | system-level | -2.7 [-6.6, 1.2] vs base_single (-3.0) | -5.4 [-9.7, -1.1] vs base_noexample (-7.4) | 1.1 [-2.7, 5.1] vs base_single (-0.7) | -5.7 [-10.6, -1.1] vs base_noexample (-10.0) | -7.7 [-13.5, -1.9] vs base_single (-9.1) |
| RFT, multi-turn | same-protocol | 9.1 [5.5, 12.7] vs base_single (9.3) | 7.3 [3.9, 10.7] vs base_single (7.6) | 6.5 [3.1, 9.9] vs base_single (9.0) | 5.3 [1.3, 9.3] vs base_single (4.4) | 4.2 [-0.2, 8.5] vs base_single (5.2) |
| RFT trained single-turn | system-level | 13.5 [9.9, 17.1] vs base_single (13.7) | 11.0 [7.1, 14.9] vs base_noexample (9.7) | 14.1 [10.3, 17.9] vs base_single (15.6) | 5.7 [0.9, 10.5] vs base_noexample (4.2) | 10.4 [5.6, 15.4] vs base_single (10.4) |
| RFT trained single-turn | same-protocol | 13.5 [9.9, 17.1] vs base_single (13.7) | 11.5 [7.6, 15.4] vs base_single (10.5) | 14.1 [10.3, 17.9] vs base_single (15.6) | 8.4 [4.5, 12.4] vs base_single (7.5) | 10.4 [5.6, 15.4] vs base_single (10.4) |
| GRPO A, multi-turn | system-level | 35.5 [31.2, 39.7] vs base_single (35.6) | 34.0 [29.9, 38.3] vs base_noexample (30.4) | 32.0 [27.6, 36.6] vs base_single (33.5) | 21.1 [16.1, 26.2] vs base_noexample (18.3) | 23.5 [17.7, 29.4] vs base_single (23.1) |
| GRPO A, multi-turn | same-protocol | 30.4 [26.2, 34.4] vs base_single (31.4) | 32.0 [27.9, 36.1] vs base_single (28.7) | 26.6 [22.5, 30.7] vs base_single (29.0) | 18.1 [13.7, 22.5] vs base_single (16.3) | 18.1 [12.5, 23.8] vs base_single (17.2) |
| Single-turn GRPO | system-level | 41.6 [36.4, 46.9] vs base_single (40.7) | 42.2 [37.5, 47.3] vs base_noexample (35.4) | 38.8 [33.8, 43.8] vs base_single (39.2) | 19.3 [13.6, 25.3] vs base_noexample (17.6) | 20.4 [12.7, 28.1] vs base_single (19.8) |
| Single-turn GRPO | same-protocol | 41.6 [36.4, 46.9] vs base_single (40.7) | 42.7 [38.2, 47.3] vs base_single (36.3) | 38.8 [33.8, 43.8] vs base_single (39.2) | 21.9 [15.8, 28.5] vs base_single (20.9) | 20.4 [12.7, 28.1] vs base_single (19.8) |
| Option B, multi-turn | system-level | 47.9 [42.8, 52.7] vs base_single (46.1) | 44.3 [39.9, 48.9] vs base_noexample (38.7) | 44.1 [39.2, 49.0] vs base_single (43.5) | 30.9 [25.4, 36.3] vs base_noexample (28.0) | 33.3 [26.0, 40.6] vs base_single (31.9) |
| Option B, multi-turn | same-protocol | not measured | not measured | not measured | not measured | not measured |
