
Clean subset (code similarity to train below 0.5), primary: solve rate

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base | 19.7 [17.3, 22.3] | 23.9 [21.3, 26.6] | 13.0 [10.9, 15.2] | 22.4 [19.1, 25.8] | 19.0 [15.2, 22.9] |
| base_single | 38.7 [35.1, 42.4] | 46.3 [42.7, 50.1] | 29.8 [26.3, 33.4] | 41.5 [37.3, 45.8] | 45.1 [39.3, 51.1] |
| base_noexample | 36.3 [32.5, 40.1] | 47.0 [43.2, 50.7] | 27.5 [23.8, 31.1] | 45.2 [40.5, 50.0] | 39.5 [33.5, 45.5] |
| rft_s0 | 35.4 [32.3, 38.5] | 40.4 [37.1, 43.8] | 29.8 [26.5, 33.1] | 36.2 [32.4, 40.0] | 35.5 [30.6, 40.6] |
| rft_s0_single | 45.8 [42.0, 49.6] | 54.2 [50.3, 58.0] | 37.0 [33.1, 41.0] | 45.6 [41.2, 50.1] | 49.8 [44.0, 55.6] |
| grpo_multi_s0 | 73.0 [69.4, 76.5] | 78.9 [75.5, 82.3] | 61.6 [57.3, 65.9] | 64.4 [59.8, 69.0] | 67.9 [61.7, 74.1] |
| grpo_multi_s0_single | 67.8 [64.0, 71.5] | 75.7 [72.4, 79.2] | 56.4 [51.9, 60.7] | 58.5 [53.7, 63.0] | 62.2 [55.5, 68.8] |
| grpo_multi_s0_noexample | 72.4 [68.9, 75.8] | 77.8 [74.3, 81.2] | 62.3 [57.8, 66.7] | 62.7 [58.0, 67.4] | 69.5 [63.2, 75.8] |
| grpo_multi_s0_counts | 66.5 [62.6, 70.3] | 74.9 [71.3, 78.6] | 56.6 [52.1, 61.0] | 59.8 [54.9, 64.5] | 60.2 [53.4, 66.7] |
| grpo_single_s0 | 78.2 [74.3, 82.1] | 84.4 [80.8, 87.9] | 67.0 [62.3, 71.7] | 63.2 [57.8, 68.7] | 64.5 [57.0, 71.6] |
| grpo_submit_s0 | 84.6 [81.2, 87.9] | 88.2 [85.2, 91.1] | 72.3 [67.9, 76.6] | 74.3 [69.5, 78.9] | 76.7 [69.7, 83.1] |
| rft_single_s0 | 51.8 [48.1, 55.5] | 57.5 [53.8, 61.1] | 44.3 [40.3, 48.5] | 49.2 [44.8, 53.6] | 55.5 [49.4, 61.5] |

Clean subset (code similarity to train below 0.5), primary: paired difference, Holm p

| difference | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base_single vs base | 19.0 [15.6, 22.5] p=0.0005 | 22.4 [18.9, 26.0] p=0.0005 | 16.8 [13.6, 20.0] p=0.0005 | 19.1 [15.1, 23.1] p=0.0005 | 26.1 [20.7, 31.6] p=0.0005 |
| base_noexample vs base | 16.6 [13.2, 20.1] p=0.0005 | 23.1 [19.3, 26.8] p=0.0005 | 14.5 [11.3, 17.7] p=0.0005 | 22.8 [18.4, 27.2] p=0.0005 | 20.5 [14.3, 26.9] p=0.0005 |
| rft_s0 vs base | 15.6 [12.5, 18.7] p=0.0005 | 16.5 [13.1, 20.0] p=0.0005 | 16.8 [13.8, 19.8] p=0.0005 | 13.7 [10.0, 17.5] p=0.0005 | 16.5 [11.5, 21.6] p=0.0005 |
| rft_s0_single vs base | 26.1 [22.5, 29.7] p=0.0005 | 30.3 [26.5, 34.2] p=0.0005 | 24.0 [20.5, 27.4] p=0.0005 | 23.2 [19.3, 27.1] p=0.0005 | 30.8 [25.0, 36.7] p=0.0005 |
| grpo_multi_s0 vs base | 53.3 [49.9, 56.9] p=0.0005 | 55.0 [51.4, 58.6] p=0.0005 | 48.5 [44.5, 52.5] p=0.0005 | 42.0 [37.7, 46.4] p=0.0005 | 48.9 [42.9, 54.9] p=0.0005 |
| grpo_multi_s0_single vs base | 48.1 [44.4, 51.9] p=0.0005 | 51.8 [48.3, 55.3] p=0.0005 | 43.3 [39.2, 47.3] p=0.0005 | 36.1 [31.7, 40.4] p=0.0005 | 43.2 [36.8, 49.6] p=0.0005 |
| grpo_multi_s0_noexample vs base | 52.7 [49.2, 56.2] p=0.0005 | 53.9 [50.3, 57.5] p=0.0005 | 49.2 [45.0, 53.3] p=0.0005 | 40.3 [35.9, 44.8] p=0.0005 | 50.6 [44.5, 56.6] p=0.0005 |
| grpo_multi_s0_counts vs base | 46.8 [43.0, 50.5] p=0.0005 | 51.0 [47.4, 54.8] p=0.0005 | 43.6 [39.3, 47.7] p=0.0005 | 37.4 [32.8, 41.9] p=0.0005 | 41.2 [34.8, 47.6] p=0.0005 |
| grpo_single_s0 vs base | 58.5 [54.5, 62.5] p=0.0005 | 60.5 [56.7, 64.2] p=0.0005 | 54.0 [49.4, 58.4] p=0.0005 | 40.8 [35.4, 46.3] p=0.0005 | 45.5 [38.0, 53.2] p=0.0005 |
| grpo_submit_s0 vs base | 64.9 [61.3, 68.5] p=0.0005 | 64.3 [60.7, 67.8] p=0.0005 | 59.3 [54.8, 63.5] p=0.0005 | 51.9 [46.7, 56.9] p=0.0005 | 57.7 [50.9, 64.5] p=0.0005 |
| rft_single_s0 vs base | 32.1 [28.5, 35.7] p=0.0005 | 33.6 [30.0, 37.4] p=0.0005 | 31.3 [27.5, 35.0] p=0.0005 | 26.8 [22.8, 30.8] p=0.0005 | 36.5 [30.5, 42.5] p=0.0005 |
| base_noexample vs base_single | -2.4 [-5.7, 1.1] p=0.4215 | 0.7 [-2.8, 4.1] p=0.7396 | -2.3 [-5.2, 0.6] p=0.4215 | 3.7 [-0.4, 7.9] p=0.3516 | -5.6 [-11.1, -0.2] p=0.2645 |
| rft_s0 vs base_single | -3.4 [-6.8, 0.1] p=0.1220 | -5.9 [-9.6, -2.3] p=0.0092 | 0.0 [-3.2, 3.2] p=1.0000 | -5.4 [-9.3, -1.4] p=0.0252 | -9.6 [-15.2, -4.1] p=0.0080 |
| rft_s0_single vs base_single | 7.1 [4.0, 10.2] p=0.0005 | 7.8 [4.8, 10.8] p=0.0005 | 7.2 [4.4, 10.1] p=0.0005 | 4.1 [0.7, 7.5] p=0.0444 | 4.7 [0.4, 9.0] p=0.0479 |
| grpo_multi_s0 vs base_single | 34.3 [30.6, 38.0] p=0.0005 | 32.5 [29.2, 36.0] p=0.0005 | 31.7 [27.9, 35.5] p=0.0005 | 22.9 [19.0, 26.9] p=0.0005 | 22.7 [17.1, 28.6] p=0.0005 |
| grpo_multi_s0_single vs base_single | 29.1 [25.6, 32.6] p=0.0005 | 29.4 [26.0, 32.7] p=0.0005 | 26.5 [23.1, 30.1] p=0.0005 | 16.9 [13.2, 20.8] p=0.0005 | 17.1 [11.7, 22.6] p=0.0005 |
| grpo_multi_s0_noexample vs base_single | 33.7 [30.1, 37.3] p=0.0005 | 31.4 [28.0, 35.0] p=0.0005 | 32.4 [28.7, 36.2] p=0.0005 | 21.2 [17.4, 25.1] p=0.0005 | 24.4 [18.8, 30.3] p=0.0005 |
| grpo_multi_s0_counts vs base_single | 27.7 [24.2, 31.3] p=0.0005 | 28.6 [25.1, 32.1] p=0.0005 | 26.8 [23.2, 30.4] p=0.0005 | 18.2 [14.0, 22.4] p=0.0005 | 15.0 [9.4, 20.7] p=0.0005 |
| grpo_single_s0 vs base_single | 39.5 [35.1, 43.9] p=0.0005 | 38.0 [33.9, 42.0] p=0.0005 | 37.2 [32.8, 41.5] p=0.0005 | 21.7 [16.3, 27.2] p=0.0005 | 19.4 [12.0, 26.7] p=0.0005 |
| grpo_submit_s0 vs base_single | 45.8 [41.7, 50.1] p=0.0005 | 41.8 [37.9, 45.6] p=0.0005 | 42.5 [38.4, 46.7] p=0.0005 | 32.8 [27.8, 37.7] p=0.0005 | 31.6 [24.4, 38.7] p=0.0005 |
| rft_single_s0 vs base_single | 13.1 [10.0, 16.3] p=0.0005 | 11.1 [7.9, 14.4] p=0.0005 | 14.5 [11.3, 17.7] p=0.0005 | 7.7 [4.1, 11.2] p=0.0005 | 10.3 [5.6, 15.0] p=0.0005 |
| rft_s0 vs base_noexample | -1.0 [-4.6, 2.5] p=0.6113 | -6.6 [-10.3, -2.9] p=0.0032 | 2.3 [-1.1, 5.7] p=0.5873 | -9.1 [-13.4, -4.9] p=0.0010 | -3.9 [-10.0, 1.9] p=0.5873 |
| rft_s0_single vs base_noexample | 9.5 [6.0, 13.0] p=0.0005 | 7.2 [3.6, 10.7] p=0.0006 | 9.5 [6.4, 12.7] p=0.0005 | 0.4 [-3.8, 4.4] p=0.8847 | 10.3 [4.5, 16.0] p=0.0032 |
| grpo_multi_s0 vs base_noexample | 36.7 [32.7, 40.7] p=0.0005 | 31.9 [28.1, 35.5] p=0.0005 | 34.0 [30.1, 37.9] p=0.0005 | 19.2 [14.9, 23.4] p=0.0005 | 28.4 [22.6, 34.2] p=0.0005 |
| grpo_multi_s0_single vs base_noexample | 31.5 [27.5, 35.4] p=0.0005 | 28.7 [25.1, 32.4] p=0.0005 | 28.8 [25.1, 32.7] p=0.0005 | 13.2 [8.9, 17.5] p=0.0005 | 22.7 [16.5, 28.9] p=0.0005 |
| grpo_multi_s0_noexample vs base_noexample | 36.1 [32.1, 39.9] p=0.0005 | 30.8 [27.0, 34.5] p=0.0005 | 34.7 [30.8, 38.7] p=0.0005 | 17.5 [12.9, 22.1] p=0.0005 | 30.1 [24.1, 36.1] p=0.0005 |
| grpo_multi_s0_counts vs base_noexample | 30.1 [26.3, 34.1] p=0.0005 | 27.9 [24.1, 31.8] p=0.0005 | 29.1 [25.1, 33.1] p=0.0005 | 14.5 [9.9, 19.1] p=0.0005 | 20.7 [14.3, 27.1] p=0.0005 |
| grpo_single_s0 vs base_noexample | 41.9 [37.3, 46.4] p=0.0005 | 37.4 [33.1, 41.7] p=0.0005 | 39.5 [35.0, 43.9] p=0.0005 | 18.0 [12.6, 23.4] p=0.0005 | 25.0 [18.4, 31.4] p=0.0005 |
| grpo_submit_s0 vs base_noexample | 48.2 [43.9, 52.4] p=0.0005 | 41.2 [37.1, 45.1] p=0.0005 | 44.8 [40.3, 49.2] p=0.0005 | 29.1 [24.0, 34.1] p=0.0005 | 37.2 [30.3, 44.0] p=0.0005 |
| rft_single_s0 vs base_noexample | 15.5 [11.8, 19.2] p=0.0005 | 10.5 [7.0, 14.0] p=0.0005 | 16.8 [13.3, 20.4] p=0.0005 | 4.0 [-0.1, 8.0] p=0.0574 | 16.0 [10.0, 22.0] p=0.0005 |
| rft_s0_single vs rft_s0 | 10.5 [7.0, 14.1] p=0.0005 | 13.7 [10.2, 17.4] p=0.0005 | 7.2 [3.8, 10.7] p=0.0005 | 9.5 [5.7, 13.1] p=0.0005 | 14.3 [9.0, 19.5] p=0.0005 |
| grpo_multi_s0 vs rft_s0 | 37.7 [34.2, 41.3] p=0.0005 | 38.5 [34.9, 42.0] p=0.0005 | 31.7 [27.8, 35.7] p=0.0005 | 28.3 [24.3, 32.3] p=0.0005 | 32.3 [26.9, 38.0] p=0.0005 |
| grpo_multi_s0_single vs rft_s0 | 32.5 [28.9, 36.1] p=0.0005 | 35.3 [31.8, 38.8] p=0.0005 | 26.5 [22.9, 30.2] p=0.0005 | 22.3 [18.5, 26.1] p=0.0005 | 26.7 [20.9, 32.5] p=0.0005 |
| grpo_multi_s0_noexample vs rft_s0 | 37.0 [33.6, 40.6] p=0.0005 | 37.4 [33.7, 40.9] p=0.0005 | 32.4 [28.5, 36.4] p=0.0005 | 26.6 [22.6, 30.7] p=0.0005 | 34.0 [28.2, 40.0] p=0.0005 |
| grpo_multi_s0_counts vs rft_s0 | 31.1 [27.5, 34.9] p=0.0005 | 34.5 [30.6, 38.5] p=0.0005 | 26.8 [22.9, 30.5] p=0.0005 | 23.6 [19.2, 28.0] p=0.0005 | 24.6 [18.8, 30.6] p=0.0005 |
| grpo_single_s0 vs rft_s0 | 42.9 [38.9, 47.0] p=0.0005 | 43.9 [40.0, 47.8] p=0.0005 | 37.2 [32.9, 41.4] p=0.0005 | 27.1 [21.8, 32.5] p=0.0005 | 28.9 [22.2, 35.9] p=0.0005 |
| grpo_submit_s0 vs rft_s0 | 49.2 [45.6, 53.0] p=0.0005 | 47.7 [44.1, 51.5] p=0.0005 | 42.5 [38.3, 46.5] p=0.0005 | 38.1 [33.5, 42.8] p=0.0005 | 41.2 [34.8, 47.4] p=0.0005 |
| rft_single_s0 vs rft_s0 | 16.5 [13.0, 20.1] p=0.0005 | 17.0 [13.6, 20.5] p=0.0005 | 14.5 [11.0, 17.9] p=0.0005 | 13.0 [9.6, 16.5] p=0.0005 | 19.9 [14.3, 25.8] p=0.0005 |
| grpo_multi_s0 vs rft_s0_single | 27.2 [23.9, 30.6] p=0.0005 | 24.7 [21.4, 28.0] p=0.0005 | 24.5 [20.9, 28.2] p=0.0005 | 18.8 [15.1, 22.5] p=0.0005 | 18.0 [13.2, 23.1] p=0.0005 |
| grpo_multi_s0_single vs rft_s0_single | 22.0 [18.5, 25.4] p=0.0005 | 21.6 [18.3, 24.9] p=0.0005 | 19.3 [16.0, 22.6] p=0.0005 | 12.8 [9.4, 16.3] p=0.0005 | 12.4 [7.9, 17.1] p=0.0005 |
| grpo_multi_s0_noexample vs rft_s0_single | 26.5 [23.2, 29.9] p=0.0005 | 23.6 [20.4, 26.8] p=0.0005 | 25.2 [21.6, 28.8] p=0.0005 | 17.1 [13.3, 20.9] p=0.0005 | 19.7 [14.7, 25.2] p=0.0005 |
| grpo_multi_s0_counts vs rft_s0_single | 20.6 [17.3, 24.2] p=0.0005 | 20.8 [17.4, 24.3] p=0.0005 | 19.6 [16.0, 23.2] p=0.0005 | 14.1 [10.3, 18.1] p=0.0005 | 10.3 [5.5, 15.2] p=0.0005 |
| grpo_single_s0 vs rft_s0_single | 32.4 [28.5, 36.5] p=0.0005 | 30.2 [26.3, 34.1] p=0.0005 | 30.0 [25.8, 34.1] p=0.0005 | 17.6 [12.4, 22.9] p=0.0005 | 14.7 [7.9, 21.4] p=0.0005 |
| grpo_submit_s0 vs rft_s0_single | 38.7 [34.6, 42.8] p=0.0005 | 34.0 [30.3, 37.7] p=0.0005 | 35.3 [31.1, 39.5] p=0.0005 | 28.7 [23.9, 33.4] p=0.0005 | 26.9 [20.3, 33.5] p=0.0005 |
| rft_single_s0 vs rft_s0_single | 6.0 [2.9, 9.2] p=0.0012 | 3.3 [0.3, 6.3] p=0.0762 | 7.3 [4.3, 10.4] p=0.0005 | 3.6 [0.3, 6.9] p=0.0762 | 5.6 [0.9, 10.3] p=0.0762 |
| grpo_multi_s0_single vs grpo_multi_s0 | -5.2 [-8.0, -2.4] p=0.0020 | -3.1 [-5.3, -1.0] p=0.0106 | -5.2 [-8.3, -2.2] p=0.0048 | -6.0 [-9.4, -2.6] p=0.0048 | -5.6 [-9.6, -1.7] p=0.0113 |
| grpo_multi_s0_noexample vs grpo_multi_s0 | -0.6 [-3.2, 1.9] p=1.0000 | -1.1 [-3.1, 0.9] p=1.0000 | 0.7 [-1.8, 3.2] p=1.0000 | -1.7 [-4.9, 1.6] p=1.0000 | 1.7 [-2.1, 5.5] p=1.0000 |
| grpo_multi_s0_counts vs grpo_multi_s0 | -6.5 [-9.4, -3.7] p=0.0005 | -3.9 [-6.2, -1.7] p=0.0032 | -5.0 [-7.7, -2.2] p=0.0032 | -4.7 [-8.1, -1.2] p=0.0112 | -7.7 [-12.4, -3.2] p=0.0032 |
| grpo_single_s0 vs grpo_multi_s0 | 5.2 [1.8, 8.7] p=0.0136 | 5.5 [2.4, 8.4] p=0.0030 | 5.4 [1.8, 9.1] p=0.0156 | -1.2 [-6.2, 3.8] p=0.6640 | -3.4 [-9.2, 2.4] p=0.5675 |
| grpo_submit_s0 vs grpo_multi_s0 | 11.5 [8.5, 14.7] p=0.0005 | 9.3 [6.5, 12.1] p=0.0005 | 10.7 [7.4, 14.0] p=0.0005 | 9.9 [5.4, 14.2] p=0.0005 | 8.8 [3.6, 14.3] p=0.0023 |
| rft_single_s0 vs grpo_multi_s0 | -21.2 [-24.6, -17.9] p=0.0005 | -21.4 [-24.6, -18.2] p=0.0005 | -17.3 [-20.7, -13.7] p=0.0005 | -15.2 [-19.0, -11.5] p=0.0005 | -12.4 [-17.9, -7.0] p=0.0005 |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 4.6 [1.8, 7.4] p=0.0072 | 2.0 [-0.1, 4.2] p=0.0701 | 5.9 [3.1, 8.7] p=0.0005 | 4.3 [1.4, 7.3] p=0.0118 | 7.3 [2.4, 12.0] p=0.0084 |
| grpo_multi_s0_counts vs grpo_multi_s0_single | -1.3 [-3.9, 1.3] p=1.0000 | -0.8 [-3.0, 1.5] p=1.0000 | 0.2 [-2.4, 2.8] p=1.0000 | 1.3 [-2.4, 4.8] p=1.0000 | -2.1 [-6.6, 2.3] p=1.0000 |
| grpo_single_s0 vs grpo_multi_s0_single | 10.4 [7.1, 13.7] p=0.0005 | 8.6 [5.4, 11.8] p=0.0005 | 10.7 [7.2, 14.1] p=0.0005 | 4.8 [-0.2, 9.7] p=0.1146 | 2.3 [-3.8, 8.3] p=0.5126 |
| grpo_submit_s0 vs grpo_multi_s0_single | 16.8 [13.4, 20.2] p=0.0005 | 12.4 [9.6, 15.3] p=0.0005 | 16.0 [12.5, 19.4] p=0.0005 | 15.8 [11.4, 20.3] p=0.0005 | 14.5 [8.3, 20.5] p=0.0005 |
| rft_single_s0 vs grpo_multi_s0_single | -16.0 [-19.2, -12.8] p=0.0005 | -18.3 [-21.4, -15.1] p=0.0005 | -12.0 [-15.3, -8.8] p=0.0005 | -9.3 [-12.8, -5.8] p=0.0005 | -6.8 [-12.4, -1.3] p=0.0207 |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | -5.9 [-8.6, -3.2] p=0.0010 | -2.9 [-4.8, -1.0] p=0.0108 | -5.7 [-8.5, -2.9] p=0.0010 | -3.0 [-6.3, 0.3] p=0.0826 | -9.4 [-13.9, -5.1] p=0.0010 |
| grpo_single_s0 vs grpo_multi_s0_noexample | 5.8 [2.6, 9.2] p=0.0024 | 6.6 [3.5, 9.6] p=0.0005 | 4.8 [1.3, 8.3] p=0.0306 | 0.5 [-4.1, 5.1] p=0.8690 | -5.1 [-11.5, 1.3] p=0.2546 |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 12.2 [9.1, 15.4] p=0.0005 | 10.4 [7.7, 13.2] p=0.0005 | 10.0 [6.7, 13.3] p=0.0005 | 11.6 [7.4, 15.6] p=0.0005 | 7.1 [1.5, 12.8] p=0.0171 |
| rft_single_s0 vs grpo_multi_s0_noexample | -20.6 [-23.7, -17.4] p=0.0005 | -20.3 [-23.6, -17.0] p=0.0005 | -17.9 [-21.3, -14.6] p=0.0005 | -13.5 [-17.3, -9.8] p=0.0005 | -14.1 [-19.4, -8.8] p=0.0005 |
| grpo_single_s0 vs grpo_multi_s0_counts | 11.8 [8.4, 15.0] p=0.0005 | 9.4 [6.2, 12.6] p=0.0005 | 10.4 [6.8, 14.0] p=0.0005 | 3.5 [-1.3, 8.3] p=0.3296 | 4.3 [-1.7, 10.5] p=0.3296 |
| grpo_submit_s0 vs grpo_multi_s0_counts | 18.1 [14.6, 21.6] p=0.0005 | 13.2 [10.2, 16.2] p=0.0005 | 15.7 [12.2, 19.3] p=0.0005 | 14.5 [10.0, 19.1] p=0.0005 | 16.5 [10.5, 22.6] p=0.0005 |
| rft_single_s0 vs grpo_multi_s0_counts | -14.6 [-17.8, -11.5] p=0.0005 | -17.5 [-20.7, -14.3] p=0.0005 | -12.3 [-15.6, -8.9] p=0.0005 | -10.6 [-14.6, -6.6] p=0.0005 | -4.7 [-10.5, 1.3] p=0.1382 |
| grpo_submit_s0 vs grpo_single_s0 | 6.3 [3.5, 9.2] p=0.0005 | 3.8 [1.2, 6.5] p=0.0066 | 5.3 [1.8, 8.7] p=0.0064 | 11.1 [7.4, 14.8] p=0.0005 | 12.2 [7.0, 17.7] p=0.0005 |
| rft_single_s0 vs grpo_single_s0 | -26.4 [-30.4, -22.3] p=0.0005 | -26.9 [-30.8, -23.0] p=0.0005 | -22.7 [-26.5, -18.9] p=0.0005 | -14.0 [-19.2, -9.1] p=0.0005 | -9.0 [-16.4, -1.7] p=0.0194 |
| rft_single_s0 vs grpo_submit_s0 | -32.7 [-36.6, -28.9] p=0.0005 | -30.7 [-34.4, -26.9] p=0.0005 | -28.0 [-31.9, -24.2] p=0.0005 | -25.1 [-30.0, -20.2] p=0.0005 | -21.2 [-28.2, -14.3] p=0.0005 |

Clean subset (code similarity to train below 0.5), primary: pooled over the five test files (first four columns) and the three KodCode test files, intervals over references

| model | Submitted, of solved | Actions | Actions, solved | Actions, unsolved | Recovery | Attempt rate | Recovery after an attempt |
|---|---|---|---|---|---|---|---|
| base | 41.1 [38.1, 44.1] | 7.31 [7.27, 7.36] | 6.61 [6.49, 6.73] | 7.49 [7.44, 7.53] | 3.6 [2.8, 4.5] | 47.4 [45.2, 49.5] | 7.6 [6.1, 9.3] |
| base_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| base_noexample | 62.6 [60.4, 64.8] | 6.46 [6.40, 6.52] | 6.09 [6.01, 6.17] | 6.69 [6.62, 6.76] | 5.8 [4.7, 7.0] | 18.7 [16.9, 20.6] | 31.2 [26.3, 36.1] |
| rft_s0 | 42.5 [40.1, 45.0] | 7.10 [7.05, 7.15] | 6.63 [6.53, 6.73] | 7.35 [7.30, 7.41] | 8.4 [7.2, 9.7] | 42.5 [40.3, 44.8] | 19.8 [17.2, 22.6] |
| rft_s0_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_multi_s0 | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [7.99, 8.00] | 14.6 [12.0, 17.4] | 32.8 [29.5, 36.2] | 44.3 [38.3, 50.3] |
| grpo_multi_s0_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_multi_s0_noexample | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 16.3 [13.9, 18.9] | 34.5 [31.2, 37.8] | 47.2 [42.0, 52.7] |
| grpo_multi_s0_counts | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 0.4 [0.1, 0.9] | 0.9 [0.3, 1.7] | 50.0 [18.2, 77.8] |
| grpo_single_s0 | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_submit_s0 | 99.6 [99.4, 99.8] | 3.99 [3.89, 4.08] | 3.32 [3.27, 3.36] | 6.67 [6.45, 6.88] | 32.7 [27.7, 38.1] | 66.6 [62.0, 71.3] | 49.1 [42.5, 55.8] |
| rft_single_s0 | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |

Clean subset (code similarity to train below 0.5), primary: matched recovery pooled over the three KodCode test files, intervals over references

| difference | Matched recovery difference | Tasks | References | Reading | Unmatched difference |
|---|---|---|---|---|---|
| base_single vs base | -3.8 [-4.8, -2.8] p=0.0001 | 865 | 345 | reversed | -3.6 |
| base_noexample vs base | 3.9 [2.4, 5.4] p=0.0001 | 859 | 345 | positive_below_size | 2.2 |
| rft_s0 vs base | 5.8 [4.1, 7.6] p=0.0001 | 886 | 346 | supported | 4.8 |
| rft_s0_single vs base | -3.4 [-4.3, -2.5] p=0.0001 | 796 | 335 | reversed | -3.6 |
| grpo_multi_s0 vs base | 14.3 [11.4, 17.4] p=0.0001 | 559 | 285 | supported | 10.9 |
| grpo_multi_s0_single vs base | -3.1 [-4.2, -2.1] p=0.0001 | 562 | 288 | reversed | -3.6 |
| grpo_multi_s0_noexample vs base | 17.5 [14.5, 20.7] p=0.0001 | 566 | 289 | supported | 12.7 |
| grpo_multi_s0_counts vs base | -2.7 [-4.0, -1.6] p=0.0001 | 555 | 286 | reversed | -3.2 |
| grpo_single_s0 vs base | -2.5 [-3.8, -1.4] p=0.0001 | 310 | 193 | reversed | -3.6 |
| grpo_submit_s0 vs base | 34.5 [29.3, 39.9] p=0.0001 | 371 | 229 | supported | 29.1 |
| rft_single_s0 vs base | -3.2 [-4.1, -2.3] p=0.0001 | 775 | 327 | reversed | -3.6 |
| base_noexample vs base_single | 6.5 [5.2, 7.9] p=0.0001 | 823 | 338 | supported | 5.8 |
| rft_s0 vs base_single | 8.7 [7.2, 10.3] p=0.0001 | 834 | 341 | supported | 8.4 |
| rft_s0_single vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 776 | 328 | null_bounded | 0.0 |
| grpo_multi_s0 vs base_single | 17.2 [14.2, 20.3] p=0.0001 | 550 | 282 | supported | 14.6 |
| grpo_multi_s0_single vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 554 | 282 | null_bounded | 0.0 |
| grpo_multi_s0_noexample vs base_single | 20.6 [17.5, 23.8] p=0.0001 | 561 | 288 | supported | 16.3 |
| grpo_multi_s0_counts vs base_single | 0.7 [0.1, 1.6] p=0.1221 | 546 | 285 | positive_below_size | 0.4 |
| grpo_single_s0 vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 309 | 192 | null_bounded | 0.0 |
| grpo_submit_s0 vs base_single | 37.0 [31.6, 42.5] p=0.0001 | 371 | 231 | supported | 32.7 |
| rft_single_s0 vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 744 | 323 | null_bounded | 0.0 |
| rft_s0 vs base_noexample | 2.2 [0.3, 4.1] p=0.0204 | 838 | 341 | positive_below_size | 2.6 |
| rft_s0_single vs base_noexample | -6.2 [-7.6, -4.8] p=0.0001 | 766 | 326 | reversed | -5.8 |
| grpo_multi_s0 vs base_noexample | 11.4 [8.4, 14.5] p=0.0001 | 542 | 281 | supported | 8.7 |
| grpo_multi_s0_single vs base_noexample | -5.2 [-6.7, -3.8] p=0.0001 | 545 | 285 | reversed | -5.8 |
| grpo_multi_s0_noexample vs base_noexample | 15.3 [12.0, 18.9] p=0.0001 | 552 | 284 | supported | 10.4 |
| grpo_multi_s0_counts vs base_noexample | -4.5 [-6.1, -3.0] p=0.0001 | 531 | 281 | reversed | -5.4 |
| grpo_single_s0 vs base_noexample | -4.1 [-5.9, -2.5] p=0.0001 | 307 | 193 | reversed | -5.8 |
| grpo_submit_s0 vs base_noexample | 33.3 [28.0, 38.9] p=0.0001 | 365 | 228 | supported | 26.9 |
| rft_single_s0 vs base_noexample | -6.3 [-7.7, -4.9] p=0.0001 | 740 | 324 | reversed | -5.8 |
| rft_s0_single vs rft_s0 | -8.5 [-10.1, -7.0] p=0.0001 | 781 | 329 | reversed | -8.4 |
| grpo_multi_s0 vs rft_s0 | 10.7 [7.7, 13.9] p=0.0001 | 556 | 285 | supported | 6.1 |
| grpo_multi_s0_single vs rft_s0 | -6.7 [-8.3, -5.3] p=0.0001 | 553 | 285 | reversed | -8.4 |
| grpo_multi_s0_noexample vs rft_s0 | 14.0 [10.8, 17.2] p=0.0001 | 566 | 293 | supported | 7.9 |
| grpo_multi_s0_counts vs rft_s0 | -6.5 [-8.3, -4.6] p=0.0001 | 547 | 285 | reversed | -8.0 |
| grpo_single_s0 vs rft_s0 | -3.5 [-5.0, -2.2] p=0.0001 | 308 | 193 | reversed | -8.4 |
| grpo_submit_s0 vs rft_s0 | 31.9 [26.6, 37.5] p=0.0001 | 371 | 233 | supported | 24.3 |
| rft_single_s0 vs rft_s0 | -8.6 [-10.3, -7.0] p=0.0001 | 757 | 324 | reversed | -8.4 |
| grpo_multi_s0 vs rft_s0_single | 15.7 [13.0, 18.7] p=0.0001 | 536 | 273 | supported | 14.6 |
| grpo_multi_s0_single vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 539 | 281 | null_bounded | 0.0 |
| grpo_multi_s0_noexample vs rft_s0_single | 19.7 [16.6, 22.9] p=0.0001 | 548 | 282 | supported | 16.3 |
| grpo_multi_s0_counts vs rft_s0_single | 0.5 [0.1, 1.1] p=0.1224 | 532 | 279 | positive_below_size | 0.4 |
| grpo_single_s0 vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 303 | 187 | null_bounded | 0.0 |
| grpo_submit_s0 vs rft_s0_single | 36.8 [31.6, 42.2] p=0.0001 | 362 | 225 | supported | 32.7 |
| rft_single_s0 vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 718 | 316 | null_bounded | 0.0 |
| grpo_multi_s0_single vs grpo_multi_s0 | -15.6 [-18.7, -12.7] p=0.0001 | 466 | 257 | reversed | -14.6 |
| grpo_multi_s0_noexample vs grpo_multi_s0 | 2.5 [-0.5, 5.5] p=0.1055 | 477 | 257 | null | 1.7 |
| grpo_multi_s0_counts vs grpo_multi_s0 | -14.7 [-17.7, -11.8] p=0.0001 | 459 | 256 | reversed | -14.1 |
| grpo_single_s0 vs grpo_multi_s0 | -11.5 [-14.8, -8.4] p=0.0001 | 283 | 183 | reversed | -14.6 |
| grpo_submit_s0 vs grpo_multi_s0 | 20.2 [15.5, 25.2] p=0.0001 | 327 | 210 | supported | 18.2 |
| rft_single_s0 vs grpo_multi_s0 | -16.5 [-19.5, -13.6] p=0.0001 | 528 | 275 | reversed | -14.6 |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 18.3 [15.2, 21.5] p=0.0001 | 476 | 259 | supported | 16.3 |
| grpo_multi_s0_counts vs grpo_multi_s0_single | 0.8 [0.1, 1.9] p=0.1279 | 472 | 255 | positive_below_size | 0.4 |
| grpo_single_s0 vs grpo_multi_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 280 | 182 | null_bounded | 0.0 |
| grpo_submit_s0 vs grpo_multi_s0_single | 34.1 [28.8, 39.4] p=0.0001 | 331 | 216 | supported | 32.7 |
| rft_single_s0 vs grpo_multi_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 533 | 276 | null_bounded | 0.0 |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | -17.0 [-20.2, -14.1] p=0.0001 | 478 | 262 | reversed | -15.8 |
| grpo_single_s0 vs grpo_multi_s0_noexample | -12.9 [-16.5, -9.8] p=0.0001 | 291 | 184 | reversed | -16.3 |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 18.7 [14.2, 23.5] p=0.0001 | 337 | 216 | supported | 16.4 |
| rft_single_s0 vs grpo_multi_s0_noexample | -20.0 [-23.3, -16.9] p=0.0001 | 539 | 277 | reversed | -16.3 |
| grpo_single_s0 vs grpo_multi_s0_counts | -0.1 [-0.4, 0.0] p=1.0000 | 282 | 184 | null_bounded | -0.4 |
| grpo_submit_s0 vs grpo_multi_s0_counts | 34.2 [28.8, 39.7] p=0.0001 | 330 | 216 | supported | 32.3 |
| rft_single_s0 vs grpo_multi_s0_counts | -0.7 [-1.7, -0.1] p=0.1270 | 527 | 279 | reversed | -0.4 |
| grpo_submit_s0 vs grpo_single_s0 | 29.7 [24.5, 35.2] p=0.0001 | 260 | 176 | supported | 32.7 |
| rft_single_s0 vs grpo_single_s0 | 0.0 [0.0, 0.0] p=1.0000 | 301 | 190 | null_bounded | 0.0 |
| rft_single_s0 vs grpo_submit_s0 | -36.8 [-42.3, -31.5] p=0.0001 | 361 | 226 | reversed | -32.7 |

Clean subset (code similarity to train below 0.5), primary: share of episodes that end on the system prompt's example / that never write

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base | 36.3 / 9.9 | 38.9 / 9.7 | 38.3 / 9.2 | 31.5 / 8.6 | 39.3 / 6.6 |
| base_single | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.2 | 0.0 / 0.8 | 0.0 / 0.0 |
| base_noexample | 0.0 / 2.0 | 0.0 / 1.9 | 0.0 / 2.0 | 0.0 / 1.4 | 0.0 / 1.7 |
| rft_s0 | 22.8 / 2.0 | 19.2 / 1.8 | 19.5 / 1.7 | 17.0 / 3.1 | 19.0 / 3.9 |
| rft_s0_single | 0.0 / 0.2 | 0.0 / 0.3 | 0.0 / 0.2 | 0.0 / 0.1 | 0.0 / 0.2 |
| grpo_multi_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_multi_s0_single | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_multi_s0_noexample | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| grpo_multi_s0_counts | 0.0 / 0.4 | 0.0 / 0.1 | 0.0 / 0.3 | 0.0 / 0.6 | 0.0 / 0.2 |
| grpo_single_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_submit_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| rft_single_s0 | 0.0 / 0.1 | 0.0 / 0.0 | 0.0 / 0.2 | 0.0 / 0.2 | 0.0 / 0.0 |

Clean subset (code similarity to train below 0.5), primary: solve rate of the first model minus first-write accuracy of the second, paired by task

| difference | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix | Three KodCode files, by reference |
|---|---|---|---|---|---|---|
| base_single vs base | 13.0 [9.9, 16.3] better | 12.2 [8.8, 15.6] better | 11.2 [8.3, 14.1] better | 10.0 [6.2, 13.7] better | 11.8 [6.8, 16.9] better | 12.2 [10.2, 14.1] better |
| base_noexample vs base | 10.6 [7.0, 14.2] better | 12.9 [9.2, 16.4] better | 8.9 [6.0, 11.9] better | 13.6 [9.5, 17.9] better | 6.2 [-0.2, 12.6] inconclusive | 10.8 [8.8, 12.9] better |
| rft_s0 vs base | 9.6 [6.5, 12.8] better | 6.3 [2.7, 9.9] better | 11.2 [8.2, 14.3] better | 4.6 [1.0, 8.3] better | 2.3 [-2.4, 7.1] inconclusive | 9.0 [7.1, 10.9] better |
| rft_s0_single vs base | 20.1 [16.8, 23.4] better | 20.0 [16.3, 23.7] better | 18.4 [15.1, 21.7] better | 14.0 [10.6, 17.6] better | 16.5 [11.3, 22.0] better | 19.6 [17.4, 21.7] better |
| grpo_multi_s0 vs base | 47.3 [43.8, 50.9] better | 44.7 [41.1, 48.4] better | 42.9 [39.0, 46.7] better | 32.9 [28.7, 37.1] better | 34.6 [28.8, 40.6] better | 45.1 [42.6, 47.5] better |
| grpo_multi_s0_single vs base | 42.1 [38.5, 45.8] better | 41.6 [38.0, 45.1] better | 37.7 [33.8, 41.6] better | 26.9 [22.7, 31.1] better | 28.9 [23.1, 35.0] better | 40.5 [38.2, 42.9] better |
| grpo_multi_s0_noexample vs base | 46.7 [43.2, 50.2] better | 43.6 [40.1, 47.3] better | 43.6 [39.6, 47.6] better | 31.2 [26.9, 35.7] better | 36.3 [30.6, 42.3] better | 44.7 [42.3, 47.1] better |
| grpo_multi_s0_counts vs base | 40.8 [37.2, 44.4] better | 40.8 [37.0, 44.6] better | 38.0 [34.0, 41.8] better | 28.2 [23.8, 32.6] better | 26.9 [20.9, 33.1] better | 39.9 [37.3, 42.4] better |
| grpo_single_s0 vs base | 52.5 [48.5, 56.5] better | 50.2 [46.2, 54.1] better | 48.4 [44.0, 52.8] better | 31.7 [26.2, 37.2] better | 31.2 [23.7, 38.9] better | 50.4 [47.8, 53.1] better |
| grpo_submit_s0 vs base | 58.9 [55.1, 62.5] better | 54.0 [50.3, 57.7] better | 53.7 [49.4, 57.9] better | 42.7 [37.5, 47.7] better | 43.4 [36.5, 50.4] better | 55.6 [52.9, 58.2] better |
| rft_single_s0 vs base | 26.1 [22.8, 29.4] better | 23.3 [19.7, 27.0] better | 25.7 [22.0, 29.3] better | 17.6 [13.8, 21.5] better | 22.2 [16.5, 28.0] better | 25.0 [22.8, 27.2] better |
| base_noexample vs base_single | -2.4 [-5.7, 1.1] inconclusive | 0.7 [-2.8, 4.1] equivalent | -2.3 [-5.2, 0.6] inconclusive | 3.7 [-0.4, 7.9] inconclusive | -5.6 [-11.1, -0.2] worse | -1.3 [-3.2, 0.6] equivalent |
| rft_s0 vs base_single | -3.4 [-6.8, 0.1] inconclusive | -5.9 [-9.6, -2.3] worse | 0.0 [-3.2, 3.2] equivalent | -5.4 [-9.3, -1.4] worse | -9.6 [-15.2, -4.1] worse | -3.2 [-5.3, -1.0] worse |
| rft_s0_single vs base_single | 7.1 [4.0, 10.2] better | 7.8 [4.8, 10.8] better | 7.2 [4.4, 10.1] better | 4.1 [0.7, 7.5] better | 4.7 [0.4, 9.0] better | 7.4 [5.6, 9.1] better |
| grpo_multi_s0 vs base_single | 34.3 [30.6, 38.0] better | 32.5 [29.2, 36.0] better | 31.7 [27.9, 35.5] better | 22.9 [19.0, 26.9] better | 22.7 [17.1, 28.6] better | 32.9 [30.5, 35.3] better |
| grpo_multi_s0_single vs base_single | 29.1 [25.6, 32.6] better | 29.4 [26.0, 32.7] better | 26.5 [23.1, 30.1] better | 16.9 [13.2, 20.8] better | 17.1 [11.7, 22.6] better | 28.4 [26.1, 30.6] better |
| grpo_multi_s0_noexample vs base_single | 33.7 [30.1, 37.3] better | 31.4 [28.0, 35.0] better | 32.4 [28.7, 36.2] better | 21.2 [17.4, 25.1] better | 24.4 [18.8, 30.3] better | 32.5 [30.2, 34.8] better |
| grpo_multi_s0_counts vs base_single | 27.7 [24.2, 31.3] better | 28.6 [25.1, 32.1] better | 26.8 [23.2, 30.4] better | 18.2 [14.0, 22.4] better | 15.0 [9.4, 20.7] better | 27.7 [25.3, 30.1] better |
| grpo_single_s0 vs base_single | 39.5 [35.1, 43.9] better | 38.0 [33.9, 42.0] better | 37.2 [32.8, 41.5] better | 21.7 [16.3, 27.2] better | 19.4 [12.0, 26.7] better | 38.3 [35.4, 41.1] better |
| grpo_submit_s0 vs base_single | 45.8 [41.7, 50.1] better | 41.8 [37.9, 45.6] better | 42.5 [38.4, 46.7] better | 32.8 [27.8, 37.7] better | 31.6 [24.4, 38.7] better | 43.4 [40.6, 46.2] better |
| rft_single_s0 vs base_single | 13.1 [10.0, 16.3] better | 11.1 [7.9, 14.4] better | 14.5 [11.3, 17.7] better | 7.7 [4.1, 11.2] better | 10.3 [5.6, 15.0] better | 12.9 [10.9, 14.8] better |
| rft_s0 vs base_noexample | 0.6 [-2.9, 4.1] equivalent | -5.8 [-9.6, -2.3] worse | 5.8 [2.5, 9.1] better | -9.9 [-14.3, -5.4] worse | -4.9 [-11.1, 1.3] inconclusive | 0.1 [-2.1, 2.2] equivalent |
| rft_s0_single vs base_noexample | 11.1 [7.6, 14.5] better | 7.9 [4.2, 11.5] better | 13.0 [9.7, 16.3] better | -0.4 [-4.6, 3.7] equivalent | 9.4 [3.4, 15.4] better | 10.7 [8.4, 12.8] better |
| grpo_multi_s0 vs base_noexample | 38.3 [34.3, 42.3] better | 32.6 [28.9, 36.3] better | 37.6 [33.7, 41.6] better | 18.4 [13.9, 22.7] better | 27.4 [21.8, 33.3] better | 36.2 [33.5, 38.8] better |
| grpo_multi_s0_single vs base_noexample | 33.1 [29.2, 37.0] better | 29.5 [25.8, 33.1] better | 32.4 [28.5, 36.2] better | 12.5 [8.0, 16.9] better | 21.8 [15.8, 27.8] better | 31.6 [29.1, 34.2] better |
| grpo_multi_s0_noexample vs base_noexample | 37.7 [33.7, 41.5] better | 31.5 [27.8, 35.3] better | 38.3 [34.3, 42.3] better | 16.7 [12.0, 21.3] better | 29.1 [23.5, 35.0] better | 35.8 [33.2, 38.4] better |
| grpo_multi_s0_counts vs base_noexample | 31.8 [27.8, 35.7] better | 28.7 [24.7, 32.5] better | 32.6 [28.5, 36.7] better | 13.7 [9.0, 18.3] better | 19.7 [13.2, 26.3] better | 31.0 [28.2, 33.8] better |
| grpo_single_s0 vs base_noexample | 43.5 [38.9, 48.0] better | 38.1 [33.7, 42.5] better | 43.0 [38.4, 47.5] better | 17.2 [11.9, 22.6] better | 24.1 [17.7, 30.6] better | 41.5 [38.5, 44.5] better |
| grpo_submit_s0 vs base_noexample | 49.9 [45.6, 54.0] better | 41.9 [37.8, 45.9] better | 48.3 [43.9, 52.7] better | 28.3 [23.1, 33.4] better | 36.3 [29.3, 43.2] better | 46.7 [43.8, 49.6] better |
| rft_single_s0 vs base_noexample | 17.1 [13.5, 20.7] better | 11.2 [7.7, 14.8] better | 20.3 [16.7, 24.0] better | 3.2 [-1.0, 7.4] inconclusive | 15.0 [9.2, 20.7] better | 16.2 [13.8, 18.5] better |
| rft_s0_single vs rft_s0 | 9.4 [6.1, 12.8] better | 9.6 [6.2, 13.2] better | 7.4 [4.1, 10.7] better | 6.4 [2.8, 10.0] better | 11.1 [5.6, 16.5] better | 8.9 [6.9, 10.9] better |
| grpo_multi_s0 vs rft_s0 | 36.6 [33.2, 40.2] better | 34.4 [30.8, 37.9] better | 32.0 [28.0, 35.9] better | 25.2 [21.4, 29.0] better | 29.1 [23.7, 34.6] better | 34.4 [32.1, 36.7] better |
| grpo_multi_s0_single vs rft_s0 | 31.4 [28.0, 34.9] better | 31.2 [27.7, 34.8] better | 26.8 [23.1, 30.5] better | 19.2 [15.5, 23.0] better | 23.5 [17.9, 29.3] better | 29.9 [27.6, 32.1] better |
| grpo_multi_s0_noexample vs rft_s0 | 36.0 [32.4, 39.6] better | 33.3 [29.7, 36.9] better | 32.7 [28.8, 36.7] better | 23.5 [19.5, 27.6] better | 30.8 [25.2, 36.7] better | 34.0 [31.7, 36.3] better |
| grpo_multi_s0_counts vs rft_s0 | 30.1 [26.5, 33.7] better | 30.4 [26.8, 34.2] better | 27.0 [23.2, 30.8] better | 20.5 [16.3, 24.7] better | 21.4 [15.4, 27.4] better | 29.2 [26.7, 31.7] better |
| grpo_single_s0 vs rft_s0 | 41.8 [37.7, 46.0] better | 39.8 [35.9, 43.7] better | 37.4 [33.2, 41.6] better | 24.0 [18.7, 29.3] better | 25.8 [19.0, 32.7] better | 39.8 [37.1, 42.5] better |
| grpo_submit_s0 vs rft_s0 | 48.2 [44.4, 52.0] better | 43.6 [39.9, 47.4] better | 42.7 [38.5, 46.9] better | 35.1 [30.3, 39.7] better | 38.0 [31.6, 44.4] better | 44.9 [42.4, 47.4] better |
| rft_single_s0 vs rft_s0 | 15.4 [12.0, 18.9] better | 12.9 [9.6, 16.3] better | 14.7 [11.3, 18.0] better | 10.0 [6.4, 13.6] better | 16.7 [11.3, 22.2] better | 14.4 [12.4, 16.4] better |
| grpo_multi_s0 vs rft_s0_single | 27.2 [23.9, 30.6] better | 24.7 [21.4, 28.0] better | 24.5 [20.9, 28.2] better | 18.8 [15.1, 22.5] better | 18.0 [13.2, 23.1] better | 25.5 [23.3, 27.7] better |
| grpo_multi_s0_single vs rft_s0_single | 22.0 [18.5, 25.4] better | 21.6 [18.3, 24.9] better | 19.3 [16.0, 22.6] better | 12.8 [9.4, 16.3] better | 12.4 [7.9, 17.1] better | 21.0 [18.9, 23.1] better |
| grpo_multi_s0_noexample vs rft_s0_single | 26.5 [23.2, 29.9] better | 23.6 [20.4, 26.8] better | 25.2 [21.6, 28.8] better | 17.1 [13.3, 20.9] better | 19.7 [14.7, 25.2] better | 25.1 [23.0, 27.3] better |
| grpo_multi_s0_counts vs rft_s0_single | 20.6 [17.3, 24.2] better | 20.8 [17.4, 24.3] better | 19.6 [16.0, 23.2] better | 14.1 [10.3, 18.1] better | 10.3 [5.5, 15.2] better | 20.3 [18.0, 22.7] better |
| grpo_single_s0 vs rft_s0_single | 32.4 [28.5, 36.5] better | 30.2 [26.3, 34.1] better | 30.0 [25.8, 34.1] better | 17.6 [12.4, 22.9] better | 14.7 [7.9, 21.4] better | 30.9 [28.1, 33.7] better |
| grpo_submit_s0 vs rft_s0_single | 38.7 [34.6, 42.8] better | 34.0 [30.3, 37.7] better | 35.3 [31.1, 39.5] better | 28.7 [23.9, 33.4] better | 26.9 [20.3, 33.5] better | 36.0 [33.3, 38.7] better |
| rft_single_s0 vs rft_s0_single | 6.0 [2.9, 9.2] better | 3.3 [0.3, 6.3] better | 7.3 [4.3, 10.4] better | 3.6 [0.3, 6.9] better | 5.6 [0.9, 10.3] better | 5.5 [3.6, 7.4] better |
| grpo_multi_s0_single vs grpo_multi_s0 | 0.6 [-2.0, 3.2] equivalent | 0.3 [-2.0, 2.5] equivalent | 0.2 [-2.5, 3.0] equivalent | -1.0 [-4.3, 2.3] equivalent | 0.6 [-3.4, 4.5] equivalent | 0.4 [-1.1, 1.9] equivalent |
| grpo_multi_s0_noexample vs grpo_multi_s0 | 5.1 [2.5, 8.0] better | 2.3 [0.1, 4.6] equivalent_positive | 6.1 [3.4, 9.0] better | 3.3 [0.0, 6.6] inconclusive | 7.9 [3.6, 12.2] better | 4.5 [3.0, 6.2] better |
| grpo_multi_s0_counts vs grpo_multi_s0 | -0.8 [-3.3, 1.8] equivalent | -0.5 [-2.8, 1.8] equivalent | 0.5 [-2.1, 3.0] equivalent | 0.3 [-3.0, 3.6] equivalent | -1.5 [-6.0, 2.8] inconclusive | -0.3 [-1.8, 1.2] equivalent |
| grpo_single_s0 vs grpo_multi_s0 | 11.0 [7.6, 14.4] better | 8.9 [5.7, 12.0] better | 10.9 [7.3, 14.6] better | 3.8 [-1.1, 8.7] inconclusive | 2.8 [-2.8, 8.6] inconclusive | 10.3 [8.0, 12.6] better |
| grpo_submit_s0 vs grpo_multi_s0 | 17.3 [13.8, 20.8] better | 12.7 [9.7, 15.7] better | 16.2 [12.7, 19.9] better | 14.8 [10.3, 19.4] better | 15.0 [9.6, 20.5] better | 15.4 [13.1, 17.8] better |
| rft_single_s0 vs grpo_multi_s0 | -15.4 [-18.7, -12.1] worse | -18.0 [-21.1, -14.7] worse | -11.8 [-15.0, -8.4] worse | -10.3 [-14.1, -6.5] worse | -6.2 [-11.8, -0.6] worse | -15.1 [-17.2, -13.0] worse |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 4.6 [1.8, 7.4] better | 2.0 [-0.1, 4.2] equivalent | 5.9 [3.1, 8.7] better | 4.3 [1.4, 7.3] better | 7.3 [2.4, 12.0] better | 4.2 [2.8, 5.6] better |
| grpo_multi_s0_counts vs grpo_multi_s0_single | -1.3 [-3.9, 1.3] equivalent | -0.8 [-3.0, 1.5] equivalent | 0.2 [-2.4, 2.8] equivalent | 1.3 [-2.4, 4.8] equivalent | -2.1 [-6.6, 2.3] inconclusive | -0.7 [-2.0, 0.7] equivalent |
| grpo_single_s0 vs grpo_multi_s0_single | 10.4 [7.1, 13.7] better | 8.6 [5.4, 11.8] better | 10.7 [7.2, 14.1] better | 4.8 [-0.2, 9.7] inconclusive | 2.3 [-3.8, 8.3] inconclusive | 9.9 [7.7, 12.0] better |
| grpo_submit_s0 vs grpo_multi_s0_single | 16.8 [13.4, 20.2] better | 12.4 [9.6, 15.3] better | 16.0 [12.5, 19.4] better | 15.8 [11.4, 20.3] better | 14.5 [8.3, 20.5] better | 15.1 [13.0, 17.2] better |
| rft_single_s0 vs grpo_multi_s0_single | -16.0 [-19.2, -12.8] worse | -18.3 [-21.4, -15.1] worse | -12.0 [-15.3, -8.8] worse | -9.3 [-12.8, -5.8] worse | -6.8 [-12.4, -1.3] worse | -15.5 [-17.4, -13.6] worse |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | -0.1 [-2.6, 2.4] equivalent | 0.8 [-1.3, 2.9] equivalent | 1.9 [-0.8, 4.6] equivalent | 1.2 [-2.1, 4.4] equivalent | -2.3 [-6.8, 2.1] inconclusive | 0.8 [-0.6, 2.3] equivalent |
| grpo_single_s0 vs grpo_multi_s0_noexample | 11.6 [8.3, 15.0] better | 10.2 [7.1, 13.5] better | 12.3 [8.9, 16.0] better | 4.7 [0.0, 9.3] inconclusive | 2.1 [-3.8, 8.1] inconclusive | 11.4 [9.2, 13.5] better |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 18.0 [14.6, 21.4] better | 14.0 [11.1, 17.1] better | 17.6 [14.0, 21.3] better | 15.7 [11.5, 20.0] better | 14.3 [8.6, 19.9] better | 16.5 [14.3, 18.8] better |
| rft_single_s0 vs grpo_multi_s0_noexample | -14.8 [-17.7, -11.8] worse | -16.7 [-20.0, -13.2] worse | -10.4 [-13.5, -7.2] worse | -9.4 [-13.2, -5.6] worse | -7.0 [-12.8, -1.3] worse | -14.0 [-16.0, -12.0] worse |
| grpo_single_s0 vs grpo_multi_s0_counts | 12.0 [8.6, 15.3] better | 9.5 [6.3, 12.6] better | 10.6 [7.1, 14.1] better | 3.8 [-1.1, 8.6] inconclusive | 4.3 [-1.7, 10.5] inconclusive | 10.7 [8.5, 12.9] better |
| grpo_submit_s0 vs grpo_multi_s0_counts | 18.3 [14.9, 21.8] better | 13.3 [10.3, 16.3] better | 15.9 [12.3, 19.5] better | 14.8 [10.3, 19.4] better | 16.5 [10.5, 22.6] better | 15.9 [13.7, 18.1] better |
| rft_single_s0 vs grpo_multi_s0_counts | -14.4 [-17.6, -11.3] worse | -17.4 [-20.6, -14.2] worse | -12.1 [-15.4, -8.7] worse | -10.3 [-14.3, -6.3] worse | -4.7 [-10.5, 1.3] inconclusive | -14.7 [-16.8, -12.6] worse |
| grpo_submit_s0 vs grpo_single_s0 | 6.3 [3.5, 9.2] better | 3.8 [1.2, 6.5] better | 5.3 [1.8, 8.7] better | 11.1 [7.4, 14.8] better | 12.2 [7.0, 17.7] better | 5.2 [3.2, 7.2] better |
| rft_single_s0 vs grpo_single_s0 | -26.4 [-30.4, -22.3] worse | -26.9 [-30.8, -23.0] worse | -22.7 [-26.5, -18.9] worse | -14.0 [-19.2, -9.1] worse | -9.0 [-16.4, -1.7] worse | -25.4 [-28.0, -22.8] worse |
| rft_single_s0 vs grpo_submit_s0 | -24.4 [-28.2, -20.6] worse | -25.8 [-29.6, -22.0] worse | -14.5 [-18.3, -10.6] worse | -15.3 [-20.4, -10.4] worse | -6.2 [-13.5, 1.1] inconclusive | -21.7 [-24.1, -19.3] worse |

Clean subset (code similarity to train below 0.5), primary: recovery of the first model against the second on the three KodCode test files

| difference | Matched recovery read as a drop | Same first write, % of episodes | Recovery difference, same wrong first write | Episode pairs |
|---|---|---|---|---|
| base_single vs base | drop_below_size | 7.7 |  |  |
| base_noexample vs base | rise | 11.4 |  |  |
| rft_s0 vs base | rise | 10.1 |  |  |
| rft_s0_single vs base | drop_below_size | 8.3 |  |  |
| grpo_multi_s0 vs base | rise | 12.1 |  |  |
| grpo_multi_s0_single vs base | drop_below_size | 11.7 |  |  |
| grpo_multi_s0_noexample vs base | rise | 11.8 |  |  |
| grpo_multi_s0_counts vs base | drop_below_size | 11.9 |  |  |
| grpo_single_s0 vs base | drop_below_size | 11.3 |  |  |
| grpo_submit_s0 vs base | rise | 13.7 |  |  |
| rft_single_s0 vs base | drop_below_size | 8.2 |  |  |
| base_noexample vs base_single | rise | 13.5 |  |  |
| rft_s0 vs base_single | rise | 10.0 |  |  |
| rft_s0_single vs base_single | no_drop_shown | 11.2 |  |  |
| grpo_multi_s0 vs base_single | rise | 15.9 |  |  |
| grpo_multi_s0_single vs base_single | no_drop_shown | 15.7 |  |  |
| grpo_multi_s0_noexample vs base_single | rise | 16.5 |  |  |
| grpo_multi_s0_counts vs base_single | rise | 15.3 |  |  |
| grpo_single_s0 vs base_single | no_drop_shown | 14.9 |  |  |
| grpo_submit_s0 vs base_single | rise | 17.4 |  |  |
| rft_single_s0 vs base_single | no_drop_shown | 11.2 |  |  |
| rft_s0 vs base_noexample | rise | 14.5 |  |  |
| rft_s0_single vs base_noexample | clear_drop | 14.3 |  |  |
| grpo_multi_s0 vs base_noexample | rise | 20.2 |  |  |
| grpo_multi_s0_single vs base_noexample | clear_drop | 20.2 |  |  |
| grpo_multi_s0_noexample vs base_noexample | rise | 20.7 |  |  |
| grpo_multi_s0_counts vs base_noexample | drop_below_size | 19.9 |  |  |
| grpo_single_s0 vs base_noexample | drop_below_size | 19.8 |  |  |
| grpo_submit_s0 vs base_noexample | rise | 24.7 |  |  |
| rft_single_s0 vs base_noexample | clear_drop | 13.2 |  |  |
| rft_s0_single vs rft_s0 | clear_drop | 11.1 |  |  |
| grpo_multi_s0 vs rft_s0 | rise | 17.0 |  |  |
| grpo_multi_s0_single vs rft_s0 | clear_drop | 16.2 |  |  |
| grpo_multi_s0_noexample vs rft_s0 | rise | 17.2 |  |  |
| grpo_multi_s0_counts vs rft_s0 | clear_drop | 16.9 |  |  |
| grpo_single_s0 vs rft_s0 | drop_below_size | 15.7 |  |  |
| grpo_submit_s0 vs rft_s0 | rise | 20.2 |  |  |
| rft_single_s0 vs rft_s0 | clear_drop | 10.8 |  |  |
| grpo_multi_s0 vs rft_s0_single | rise | 19.0 |  |  |
| grpo_multi_s0_single vs rft_s0_single | no_drop_shown | 19.8 |  |  |
| grpo_multi_s0_noexample vs rft_s0_single | rise | 19.6 |  |  |
| grpo_multi_s0_counts vs rft_s0_single | rise | 18.7 |  |  |
| grpo_single_s0 vs rft_s0_single | no_drop_shown | 18.1 |  |  |
| grpo_submit_s0 vs rft_s0_single | rise | 21.5 |  |  |
| rft_single_s0 vs rft_s0_single | no_drop_shown | 14.2 |  |  |
| grpo_multi_s0_single vs grpo_multi_s0 | clear_drop | 37.6 |  |  |
| grpo_multi_s0_noexample vs grpo_multi_s0 | no_drop_shown | 38.7 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0 | clear_drop | 38.9 |  |  |
| grpo_single_s0 vs grpo_multi_s0 | clear_drop | 39.5 |  |  |
| grpo_submit_s0 vs grpo_multi_s0 | rise | 42.0 |  |  |
| rft_single_s0 vs grpo_multi_s0 | clear_drop | 20.1 |  |  |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | rise | 38.0 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0_single | rise | 37.4 |  |  |
| grpo_single_s0 vs grpo_multi_s0_single | no_drop_shown | 38.9 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_single | rise | 41.3 |  |  |
| rft_single_s0 vs grpo_multi_s0_single | no_drop_shown | 20.3 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | clear_drop | 38.8 |  |  |
| grpo_single_s0 vs grpo_multi_s0_noexample | clear_drop | 38.9 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_noexample | rise | 41.9 |  |  |
| rft_single_s0 vs grpo_multi_s0_noexample | clear_drop | 20.7 |  |  |
| grpo_single_s0 vs grpo_multi_s0_counts | no_drop_shown | 39.3 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_counts | rise | 41.5 |  |  |
| rft_single_s0 vs grpo_multi_s0_counts | drop_below_size | 20.2 |  |  |
| grpo_submit_s0 vs grpo_single_s0 | rise | 51.3 |  |  |
| rft_single_s0 vs grpo_single_s0 | no_drop_shown | 19.5 |  |  |
| rft_single_s0 vs grpo_submit_s0 | clear_drop | 22.3 |  |  |

All tasks, as originally run: solve rate

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base | 21.8 [19.7, 24.1] | 25.0 [22.7, 27.3] | 13.9 [12.0, 15.9] | 23.8 [20.7, 26.9] | 19.2 [15.5, 23.1] |
| base_single | 41.8 [38.6, 44.9] | 50.2 [47.0, 53.3] | 32.0 [28.9, 35.2] | 45.5 [41.3, 49.6] | 45.0 [39.2, 50.7] |
| base_noexample | 40.0 [36.8, 43.3] | 51.1 [47.8, 54.3] | 28.6 [25.5, 31.8] | 48.9 [44.3, 53.3] | 39.9 [34.0, 46.1] |
| rft_s0 | 38.7 [36.1, 41.4] | 43.7 [40.8, 46.6] | 31.3 [28.5, 34.1] | 38.9 [35.2, 42.5] | 35.8 [30.8, 40.9] |
| rft_s0_single | 51.1 [47.9, 54.3] | 57.8 [54.5, 61.1] | 41.0 [37.7, 44.4] | 49.9 [45.7, 54.1] | 50.2 [44.4, 56.0] |
| grpo_multi_s0 | 77.3 [74.4, 80.1] | 81.4 [78.6, 84.2] | 65.5 [61.8, 69.2] | 67.1 [62.8, 71.4] | 68.1 [61.8, 74.3] |
| grpo_multi_s0_single | 73.1 [70.0, 76.1] | 78.9 [76.0, 81.7] | 61.0 [57.3, 64.9] | 61.8 [57.5, 66.2] | 62.1 [55.4, 68.7] |
| grpo_multi_s0_noexample | 76.4 [73.5, 79.2] | 80.6 [77.7, 83.4] | 66.1 [62.4, 69.8] | 65.6 [61.1, 70.0] | 69.8 [63.4, 75.9] |
| grpo_multi_s0_counts | 71.5 [68.4, 74.6] | 77.8 [74.8, 80.8] | 60.7 [56.8, 64.5] | 63.2 [58.7, 67.6] | 60.1 [53.5, 66.6] |
| grpo_single_s0 | 82.5 [79.4, 85.5] | 86.4 [83.5, 89.2] | 71.2 [67.3, 75.1] | 66.4 [61.3, 71.5] | 64.7 [57.1, 72.0] |
| grpo_submit_s0 | 87.8 [85.2, 90.3] | 89.8 [87.3, 92.1] | 75.5 [71.9, 79.0] | 76.9 [72.4, 81.1] | 76.9 [70.0, 83.4] |
| rft_single_s0 | 55.5 [52.3, 58.7] | 60.7 [57.6, 63.8] | 47.6 [44.2, 51.1] | 53.0 [48.8, 57.2] | 55.4 [49.3, 61.4] |

All tasks, as originally run: paired difference, Holm p

| difference | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base_single vs base | 19.9 [17.0, 22.8] p=0.0005 | 25.2 [22.2, 28.2] p=0.0005 | 18.1 [15.2, 20.9] p=0.0005 | 21.7 [18.0, 25.4] p=0.0005 | 25.7 [20.3, 31.3] p=0.0005 |
| base_noexample vs base | 18.2 [15.2, 21.2] p=0.0005 | 26.1 [22.8, 29.3] p=0.0005 | 14.7 [11.9, 17.5] p=0.0005 | 25.1 [21.0, 29.2] p=0.0005 | 20.7 [14.6, 27.1] p=0.0005 |
| rft_s0 vs base | 16.9 [14.2, 19.7] p=0.0005 | 18.7 [15.8, 21.5] p=0.0005 | 17.4 [14.7, 20.0] p=0.0005 | 15.1 [11.7, 18.6] p=0.0005 | 16.6 [11.6, 21.6] p=0.0005 |
| rft_s0_single vs base | 29.2 [26.2, 32.3] p=0.0005 | 32.8 [29.5, 36.1] p=0.0005 | 27.1 [24.2, 30.1] p=0.0005 | 26.1 [22.4, 29.9] p=0.0005 | 31.0 [25.2, 36.8] p=0.0005 |
| grpo_multi_s0 vs base | 55.5 [52.5, 58.5] p=0.0005 | 56.4 [53.4, 59.4] p=0.0005 | 51.6 [48.2, 55.0] p=0.0005 | 43.4 [39.4, 47.3] p=0.0005 | 48.9 [42.7, 54.9] p=0.0005 |
| grpo_multi_s0_single vs base | 51.3 [48.2, 54.3] p=0.0005 | 53.9 [51.0, 56.8] p=0.0005 | 47.1 [43.6, 50.5] p=0.0005 | 38.1 [33.9, 42.2] p=0.0005 | 42.9 [36.6, 49.3] p=0.0005 |
| grpo_multi_s0_noexample vs base | 54.6 [51.6, 57.5] p=0.0005 | 55.6 [52.6, 58.5] p=0.0005 | 52.2 [48.7, 55.7] p=0.0005 | 41.9 [37.7, 46.0] p=0.0005 | 50.6 [44.8, 56.5] p=0.0005 |
| grpo_multi_s0_counts vs base | 49.7 [46.6, 52.9] p=0.0005 | 52.8 [49.8, 55.9] p=0.0005 | 46.8 [43.2, 50.3] p=0.0005 | 39.4 [35.2, 43.6] p=0.0005 | 40.9 [34.5, 47.2] p=0.0005 |
| grpo_single_s0 vs base | 60.6 [57.3, 64.0] p=0.0005 | 61.4 [58.3, 64.6] p=0.0005 | 57.3 [53.4, 61.1] p=0.0005 | 42.7 [37.5, 47.7] p=0.0005 | 45.5 [38.1, 53.2] p=0.0005 |
| grpo_submit_s0 vs base | 66.0 [63.1, 68.8] p=0.0005 | 64.8 [61.8, 67.7] p=0.0005 | 61.6 [58.0, 65.2] p=0.0005 | 53.1 [48.3, 57.7] p=0.0005 | 57.6 [50.7, 64.4] p=0.0005 |
| rft_single_s0 vs base | 33.7 [30.7, 36.7] p=0.0005 | 35.7 [32.5, 38.8] p=0.0005 | 33.7 [30.5, 36.8] p=0.0005 | 29.2 [25.5, 33.0] p=0.0005 | 36.2 [30.2, 42.2] p=0.0005 |
| base_noexample vs base_single | -1.7 [-4.7, 1.3] p=0.5281 | 0.9 [-2.1, 4.0] p=0.5819 | -3.4 [-6.0, -0.8] p=0.0665 | 3.4 [-0.4, 7.2] p=0.3240 | -5.0 [-10.6, 0.6] p=0.3240 |
| rft_s0 vs base_single | -3.0 [-6.0, -0.1] p=0.1110 | -6.5 [-9.6, -3.4] p=0.0005 | -0.7 [-3.4, 2.1] p=0.6326 | -6.6 [-10.2, -2.8] p=0.0032 | -9.1 [-14.7, -3.4] p=0.0084 |
| rft_s0_single vs base_single | 9.3 [6.6, 12.0] p=0.0005 | 7.6 [5.0, 10.4] p=0.0005 | 9.0 [6.5, 11.5] p=0.0005 | 4.4 [1.3, 7.6] p=0.0132 | 5.2 [0.7, 9.7] p=0.0306 |
| grpo_multi_s0 vs base_single | 35.6 [32.5, 38.7] p=0.0005 | 31.3 [28.5, 34.1] p=0.0005 | 33.5 [30.4, 36.9] p=0.0005 | 21.6 [17.9, 25.3] p=0.0005 | 23.1 [17.4, 28.7] p=0.0005 |
| grpo_multi_s0_single vs base_single | 31.4 [28.4, 34.5] p=0.0005 | 28.7 [25.9, 31.5] p=0.0005 | 29.0 [26.1, 32.1] p=0.0005 | 16.3 [12.7, 19.9] p=0.0005 | 17.2 [11.9, 22.8] p=0.0005 |
| grpo_multi_s0_noexample vs base_single | 34.7 [31.7, 37.8] p=0.0005 | 30.4 [27.6, 33.3] p=0.0005 | 34.1 [30.9, 37.5] p=0.0005 | 20.1 [16.4, 23.8] p=0.0005 | 24.8 [19.2, 30.6] p=0.0005 |
| grpo_multi_s0_counts vs base_single | 29.8 [26.8, 32.9] p=0.0005 | 27.7 [24.9, 30.5] p=0.0005 | 28.7 [25.7, 31.8] p=0.0005 | 17.7 [13.8, 21.6] p=0.0005 | 15.1 [9.5, 20.7] p=0.0005 |
| grpo_single_s0 vs base_single | 40.7 [37.1, 44.3] p=0.0005 | 36.3 [33.0, 39.6] p=0.0005 | 39.2 [35.6, 43.0] p=0.0005 | 20.9 [16.0, 25.9] p=0.0005 | 19.8 [12.3, 27.1] p=0.0005 |
| grpo_submit_s0 vs base_single | 46.1 [42.7, 49.5] p=0.0005 | 39.6 [36.4, 42.8] p=0.0005 | 43.5 [40.0, 47.2] p=0.0005 | 31.4 [26.8, 36.0] p=0.0005 | 31.9 [24.8, 39.0] p=0.0005 |
| rft_single_s0 vs base_single | 13.7 [10.9, 16.5] p=0.0005 | 10.5 [7.9, 13.2] p=0.0005 | 15.6 [12.9, 18.5] p=0.0005 | 7.5 [4.2, 10.9] p=0.0005 | 10.4 [5.8, 15.3] p=0.0005 |
| rft_s0 vs base_noexample | -1.3 [-4.4, 1.9] p=0.4490 | -7.4 [-10.4, -4.4] p=0.0005 | 2.7 [-0.3, 5.7] p=0.2337 | -10.0 [-13.9, -6.0] p=0.0005 | -4.1 [-10.1, 1.7] p=0.3994 |
| rft_s0_single vs base_noexample | 11.0 [8.0, 14.1] p=0.0005 | 6.8 [3.7, 9.9] p=0.0006 | 12.4 [9.6, 15.2] p=0.0005 | 1.1 [-2.7, 4.8] p=0.6189 | 10.3 [4.5, 15.9] p=0.0016 |
| grpo_multi_s0 vs base_noexample | 37.3 [34.0, 40.7] p=0.0005 | 30.4 [27.3, 33.6] p=0.0005 | 36.9 [33.5, 40.5] p=0.0005 | 18.3 [14.4, 22.2] p=0.0005 | 28.2 [22.2, 34.0] p=0.0005 |
| grpo_multi_s0_single vs base_noexample | 33.1 [29.7, 36.5] p=0.0005 | 27.8 [24.8, 30.9] p=0.0005 | 32.4 [29.0, 35.9] p=0.0005 | 13.0 [9.0, 16.9] p=0.0005 | 22.2 [15.9, 28.5] p=0.0005 |
| grpo_multi_s0_noexample vs base_noexample | 36.4 [33.1, 39.8] p=0.0005 | 29.5 [26.4, 32.8] p=0.0005 | 37.5 [34.1, 41.0] p=0.0005 | 16.8 [12.5, 20.9] p=0.0005 | 29.9 [23.9, 35.8] p=0.0005 |
| grpo_multi_s0_counts vs base_noexample | 31.5 [28.2, 34.9] p=0.0005 | 26.8 [23.6, 30.1] p=0.0005 | 32.1 [28.5, 35.6] p=0.0005 | 14.3 [10.1, 18.6] p=0.0005 | 20.1 [13.6, 26.7] p=0.0005 |
| grpo_single_s0 vs base_noexample | 42.5 [38.7, 46.2] p=0.0005 | 35.4 [31.9, 39.0] p=0.0005 | 42.6 [38.7, 46.6] p=0.0005 | 17.6 [12.8, 22.4] p=0.0005 | 24.8 [18.5, 31.3] p=0.0005 |
| grpo_submit_s0 vs base_noexample | 47.8 [44.3, 51.4] p=0.0005 | 38.7 [35.3, 42.1] p=0.0005 | 46.9 [43.0, 50.7] p=0.0005 | 28.0 [23.4, 32.4] p=0.0005 | 36.9 [30.0, 43.7] p=0.0005 |
| rft_single_s0 vs base_noexample | 15.5 [12.2, 18.7] p=0.0005 | 9.7 [6.7, 12.7] p=0.0005 | 19.0 [15.9, 22.1] p=0.0005 | 4.2 [0.4, 7.8] p=0.0330 | 15.5 [9.5, 21.5] p=0.0005 |
| rft_s0_single vs rft_s0 | 12.3 [9.3, 15.5] p=0.0005 | 14.1 [11.1, 17.2] p=0.0005 | 9.8 [6.8, 12.6] p=0.0005 | 11.0 [7.4, 14.6] p=0.0005 | 14.4 [9.1, 19.6] p=0.0005 |
| grpo_multi_s0 vs rft_s0 | 38.6 [35.6, 41.6] p=0.0005 | 37.8 [34.7, 40.9] p=0.0005 | 34.3 [30.9, 37.6] p=0.0005 | 28.3 [24.6, 32.0] p=0.0005 | 32.3 [26.7, 37.9] p=0.0005 |
| grpo_multi_s0_single vs rft_s0 | 34.4 [31.4, 37.4] p=0.0005 | 35.2 [32.3, 38.2] p=0.0005 | 29.8 [26.7, 32.9] p=0.0005 | 23.0 [19.3, 26.5] p=0.0005 | 26.3 [20.5, 32.3] p=0.0005 |
| grpo_multi_s0_noexample vs rft_s0 | 37.7 [34.7, 40.7] p=0.0005 | 36.9 [33.9, 40.0] p=0.0005 | 34.9 [31.6, 38.1] p=0.0005 | 26.8 [22.9, 30.6] p=0.0005 | 34.0 [28.0, 39.9] p=0.0005 |
| grpo_multi_s0_counts vs rft_s0 | 32.8 [29.7, 35.8] p=0.0005 | 34.2 [31.0, 37.4] p=0.0005 | 29.4 [26.1, 32.8] p=0.0005 | 24.3 [20.1, 28.4] p=0.0005 | 24.3 [18.1, 30.4] p=0.0005 |
| grpo_single_s0 vs rft_s0 | 43.7 [40.3, 47.1] p=0.0005 | 42.8 [39.5, 46.1] p=0.0005 | 40.0 [36.3, 43.6] p=0.0005 | 27.6 [22.6, 32.4] p=0.0005 | 28.9 [21.8, 36.0] p=0.0005 |
| grpo_submit_s0 vs rft_s0 | 49.1 [46.0, 52.3] p=0.0005 | 46.1 [43.0, 49.2] p=0.0005 | 44.2 [40.7, 47.8] p=0.0005 | 38.0 [33.6, 42.3] p=0.0005 | 41.0 [34.5, 47.4] p=0.0005 |
| rft_single_s0 vs rft_s0 | 16.8 [13.6, 19.9] p=0.0005 | 17.0 [14.0, 20.1] p=0.0005 | 16.4 [13.4, 19.3] p=0.0005 | 14.1 [10.7, 17.5] p=0.0005 | 19.6 [13.8, 25.4] p=0.0005 |
| grpo_multi_s0 vs rft_s0_single | 26.3 [23.5, 29.1] p=0.0005 | 23.6 [20.9, 26.3] p=0.0005 | 24.5 [21.4, 27.7] p=0.0005 | 17.2 [13.7, 20.7] p=0.0005 | 17.9 [13.1, 22.6] p=0.0005 |
| grpo_multi_s0_single vs rft_s0_single | 22.0 [19.2, 24.9] p=0.0005 | 21.1 [18.5, 23.8] p=0.0005 | 20.0 [17.2, 22.8] p=0.0005 | 11.9 [8.7, 15.2] p=0.0005 | 11.9 [7.3, 16.8] p=0.0005 |
| grpo_multi_s0_noexample vs rft_s0_single | 25.4 [22.6, 28.3] p=0.0005 | 22.8 [20.1, 25.6] p=0.0005 | 25.1 [22.1, 28.1] p=0.0005 | 15.7 [12.3, 19.1] p=0.0005 | 19.6 [14.6, 25.0] p=0.0005 |
| grpo_multi_s0_counts vs rft_s0_single | 20.5 [17.7, 23.3] p=0.0005 | 20.0 [17.3, 22.9] p=0.0005 | 19.7 [16.6, 22.8] p=0.0005 | 13.3 [9.7, 16.9] p=0.0005 | 9.9 [5.0, 14.9] p=0.0005 |
| grpo_single_s0 vs rft_s0_single | 31.4 [28.1, 34.8] p=0.0005 | 28.6 [25.4, 32.0] p=0.0005 | 30.2 [26.6, 33.8] p=0.0005 | 16.5 [11.7, 21.2] p=0.0005 | 14.6 [7.8, 21.3] p=0.0005 |
| grpo_submit_s0 vs rft_s0_single | 36.8 [33.5, 40.1] p=0.0005 | 32.0 [28.9, 35.1] p=0.0005 | 34.5 [30.9, 38.1] p=0.0005 | 26.9 [22.5, 31.3] p=0.0005 | 26.7 [20.1, 33.2] p=0.0005 |
| rft_single_s0 vs rft_s0_single | 4.4 [1.7, 7.1] p=0.0096 | 2.9 [0.4, 5.4] p=0.0879 | 6.6 [3.9, 9.3] p=0.0005 | 3.1 [0.0, 6.2] p=0.0879 | 5.2 [0.4, 9.9] p=0.0879 |
| grpo_multi_s0_single vs grpo_multi_s0 | -4.2 [-6.4, -2.0] p=0.0015 | -2.5 [-4.2, -0.8] p=0.0098 | -4.5 [-7.0, -2.1] p=0.0028 | -5.3 [-8.5, -2.1] p=0.0042 | -6.0 [-10.1, -1.9] p=0.0098 |
| grpo_multi_s0_noexample vs grpo_multi_s0 | -0.9 [-2.9, 1.1] p=1.0000 | -0.8 [-2.4, 0.7] p=1.0000 | 0.6 [-1.4, 2.6] p=1.0000 | -1.5 [-4.4, 1.4] p=1.0000 | 1.7 [-1.9, 5.4] p=1.0000 |
| grpo_multi_s0_counts vs grpo_multi_s0 | -5.8 [-8.0, -3.7] p=0.0005 | -3.6 [-5.3, -1.8] p=0.0005 | -4.8 [-7.1, -2.6] p=0.0005 | -4.0 [-7.2, -0.8] p=0.0157 | -8.0 [-12.7, -3.5] p=0.0014 |
| grpo_single_s0 vs grpo_multi_s0 | 5.1 [2.4, 7.8] p=0.0005 | 5.0 [2.6, 7.3] p=0.0008 | 5.7 [2.7, 8.8] p=0.0015 | -0.7 [-5.1, 3.8] p=0.7905 | -3.4 [-9.3, 2.6] p=0.5769 |
| grpo_submit_s0 vs grpo_multi_s0 | 10.5 [8.0, 13.0] p=0.0005 | 8.3 [6.1, 10.6] p=0.0005 | 10.0 [7.3, 12.8] p=0.0005 | 9.7 [5.7, 13.7] p=0.0005 | 8.8 [3.4, 14.2] p=0.0019 |
| rft_single_s0 vs grpo_multi_s0 | -21.8 [-24.7, -19.0] p=0.0005 | -20.7 [-23.4, -18.0] p=0.0005 | -17.9 [-21.0, -15.0] p=0.0005 | -14.1 [-17.6, -10.7] p=0.0005 | -12.7 [-18.1, -7.5] p=0.0005 |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 3.3 [1.1, 5.5] p=0.0132 | 1.7 [0.0, 3.4] p=0.0634 | 5.1 [2.9, 7.4] p=0.0005 | 3.8 [1.1, 6.5] p=0.0132 | 7.6 [3.0, 12.3] p=0.0124 |
| grpo_multi_s0_counts vs grpo_multi_s0_single | -1.6 [-3.6, 0.5] p=0.7129 | -1.1 [-2.8, 0.7] p=1.0000 | -0.3 [-2.5, 1.9] p=1.0000 | 1.3 [-2.1, 4.8] p=1.0000 | -2.1 [-6.5, 2.2] p=1.0000 |
| grpo_single_s0 vs grpo_multi_s0_single | 9.4 [6.7, 12.0] p=0.0005 | 7.5 [5.0, 10.1] p=0.0005 | 10.2 [7.3, 13.2] p=0.0005 | 4.6 [0.0, 9.2] p=0.1012 | 2.6 [-3.5, 8.6] p=0.4417 |
| grpo_submit_s0 vs grpo_multi_s0_single | 14.7 [12.1, 17.4] p=0.0005 | 10.9 [8.6, 13.2] p=0.0005 | 14.5 [11.6, 17.5] p=0.0005 | 15.0 [10.9, 19.2] p=0.0005 | 14.7 [8.4, 20.9] p=0.0005 |
| rft_single_s0 vs grpo_multi_s0_single | -17.6 [-20.4, -14.9] p=0.0005 | -18.2 [-20.8, -15.6] p=0.0005 | -13.4 [-16.1, -10.8] p=0.0005 | -8.8 [-12.2, -5.5] p=0.0005 | -6.7 [-12.3, -1.3] p=0.0207 |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | -4.9 [-6.9, -2.9] p=0.0005 | -2.7 [-4.3, -1.2] p=0.0022 | -5.4 [-7.8, -3.2] p=0.0005 | -2.5 [-5.6, 0.6] p=0.1222 | -9.7 [-14.2, -5.4] p=0.0005 |
| grpo_single_s0 vs grpo_multi_s0_noexample | 6.1 [3.4, 8.8] p=0.0005 | 5.9 [3.5, 8.2] p=0.0005 | 5.1 [2.2, 8.1] p=0.0015 | 0.8 [-3.5, 5.1] p=0.7476 | -5.0 [-11.4, 1.3] p=0.2576 |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 11.4 [8.9, 14.0] p=0.0005 | 9.2 [7.0, 11.4] p=0.0005 | 9.4 [6.7, 12.1] p=0.0005 | 11.2 [7.4, 15.1] p=0.0005 | 7.1 [1.5, 12.9] p=0.0191 |
| rft_single_s0 vs grpo_multi_s0_noexample | -20.9 [-23.6, -18.2] p=0.0005 | -19.9 [-22.6, -17.2] p=0.0005 | -18.5 [-21.3, -15.8] p=0.0005 | -12.6 [-16.2, -9.0] p=0.0005 | -14.4 [-19.8, -9.3] p=0.0005 |
| grpo_single_s0 vs grpo_multi_s0_counts | 10.9 [8.3, 13.6] p=0.0005 | 8.6 [6.1, 11.1] p=0.0005 | 10.5 [7.5, 13.5] p=0.0005 | 3.3 [-1.1, 7.6] p=0.2898 | 4.7 [-1.7, 11.0] p=0.2898 |
| grpo_submit_s0 vs grpo_multi_s0_counts | 16.3 [13.5, 19.1] p=0.0005 | 11.9 [9.5, 14.3] p=0.0005 | 14.8 [12.0, 17.8] p=0.0005 | 13.7 [9.5, 17.9] p=0.0005 | 16.8 [10.6, 22.9] p=0.0005 |
| rft_single_s0 vs grpo_multi_s0_counts | -16.0 [-18.8, -13.3] p=0.0005 | -17.1 [-19.8, -14.5] p=0.0005 | -13.1 [-16.0, -10.3] p=0.0005 | -10.2 [-13.9, -6.4] p=0.0005 | -4.7 [-10.6, 1.3] p=0.1395 |
| grpo_submit_s0 vs grpo_single_s0 | 5.3 [3.1, 7.6] p=0.0005 | 3.3 [1.3, 5.5] p=0.0052 | 4.3 [1.4, 7.2] p=0.0052 | 10.4 [7.1, 14.0] p=0.0005 | 12.1 [6.9, 17.5] p=0.0005 |
| rft_single_s0 vs grpo_single_s0 | -27.0 [-30.3, -23.6] p=0.0005 | -25.7 [-28.9, -22.6] p=0.0005 | -23.6 [-27.0, -20.3] p=0.0005 | -13.4 [-18.0, -8.7] p=0.0005 | -9.3 [-16.6, -2.1] p=0.0135 |
| rft_single_s0 vs grpo_submit_s0 | -32.3 [-35.5, -29.2] p=0.0005 | -29.1 [-32.1, -26.0] p=0.0005 | -27.9 [-31.2, -24.7] p=0.0005 | -23.9 [-28.2, -19.3] p=0.0005 | -21.5 [-28.5, -14.4] p=0.0005 |

All tasks, as originally run: pooled over the five test files (first four columns) and the three KodCode test files, intervals over references

| model | Submitted, of solved | Actions | Actions, solved | Actions, unsolved | Recovery | Attempt rate | Recovery after an attempt |
|---|---|---|---|---|---|---|---|
| base | 42.1 [39.5, 44.7] | 7.30 [7.26, 7.34] | 6.55 [6.45, 6.66] | 7.49 [7.45, 7.53] | 4.0 [3.4, 4.8] | 46.9 [45.0, 48.8] | 8.6 [7.2, 10.1] |
| base_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| base_noexample | 61.9 [60.0, 63.8] | 6.45 [6.40, 6.50] | 6.09 [6.02, 6.15] | 6.71 [6.65, 6.77] | 5.9 [5.0, 6.9] | 18.5 [17.0, 20.1] | 31.8 [27.7, 36.0] |
| rft_s0 | 43.1 [41.1, 45.1] | 7.06 [7.01, 7.10] | 6.58 [6.49, 6.66] | 7.35 [7.30, 7.39] | 8.9 [7.8, 10.0] | 42.9 [41.0, 44.8] | 20.7 [18.4, 23.2] |
| rft_s0_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_multi_s0 | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 15.1 [12.8, 17.7] | 31.8 [28.8, 34.9] | 47.6 [42.0, 53.3] |
| grpo_multi_s0_single | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_multi_s0_noexample | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 16.2 [14.0, 18.7] | 33.0 [30.0, 36.2] | 49.1 [44.1, 54.2] |
| grpo_multi_s0_counts | 0.0 [0.0, 0.0] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 8.00 [8.00, 8.00] | 0.6 [0.2, 1.1] | 1.0 [0.4, 1.7] | 62.5 [38.9, 85.7] |
| grpo_single_s0 | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |
| grpo_submit_s0 | 99.6 [99.4, 99.8] | 3.83 [3.75, 3.91] | 3.27 [3.24, 3.31] | 6.51 [6.29, 6.72] | 33.6 [28.8, 38.6] | 64.8 [60.3, 69.3] | 51.8 [45.6, 58.0] |
| rft_single_s0 | 0.0 [0.0, 0.0] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |  |

All tasks, as originally run: matched recovery pooled over the three KodCode test files, intervals over references

| difference | Matched recovery difference | Tasks | References | Reading | Unmatched difference |
|---|---|---|---|---|---|
| base_single vs base | -4.2 [-5.1, -3.3] p=0.0001 | 1171 | 473 | reversed | -4.0 |
| base_noexample vs base | 3.6 [2.2, 4.9] p=0.0001 | 1151 | 475 | positive_below_size | 1.9 |
| rft_s0 vs base | 6.2 [4.6, 7.8] p=0.0001 | 1206 | 479 | supported | 4.8 |
| rft_s0_single vs base | -3.9 [-4.7, -3.1] p=0.0001 | 1062 | 462 | reversed | -4.0 |
| grpo_multi_s0 vs base | 14.7 [12.0, 17.6] p=0.0001 | 678 | 361 | supported | 11.1 |
| grpo_multi_s0_single vs base | -3.1 [-4.1, -2.3] p=0.0001 | 687 | 369 | reversed | -4.0 |
| grpo_multi_s0_noexample vs base | 17.6 [15.0, 20.4] p=0.0001 | 696 | 368 | supported | 12.2 |
| grpo_multi_s0_counts vs base | -2.5 [-3.7, -1.4] p=0.0001 | 684 | 366 | reversed | -3.5 |
| grpo_single_s0 vs base | -2.8 [-4.0, -1.6] p=0.0001 | 363 | 230 | reversed | -4.0 |
| grpo_submit_s0 vs base | 35.8 [30.9, 40.8] p=0.0001 | 450 | 283 | supported | 29.5 |
| rft_single_s0 vs base | -3.3 [-4.1, -2.6] p=0.0001 | 1031 | 449 | reversed | -4.0 |
| base_noexample vs base_single | 6.6 [5.5, 7.8] p=0.0001 | 1094 | 462 | supported | 5.9 |
| rft_s0 vs base_single | 9.6 [8.2, 11.0] p=0.0001 | 1122 | 466 | supported | 8.9 |
| rft_s0_single vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 1032 | 450 | null_bounded | 0.0 |
| grpo_multi_s0 vs base_single | 17.9 [15.1, 20.8] p=0.0001 | 667 | 357 | supported | 15.1 |
| grpo_multi_s0_single vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 675 | 361 | null_bounded | 0.0 |
| grpo_multi_s0_noexample vs base_single | 20.6 [17.8, 23.6] p=0.0001 | 689 | 366 | supported | 16.2 |
| grpo_multi_s0_counts vs base_single | 1.1 [0.3, 2.0] p=0.0158 | 672 | 365 | positive_below_size | 0.6 |
| grpo_single_s0 vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 362 | 228 | null_bounded | 0.0 |
| grpo_submit_s0 vs base_single | 38.3 [33.3, 43.4] p=0.0001 | 447 | 283 | supported | 33.6 |
| rft_single_s0 vs base_single | 0.0 [0.0, 0.0] p=1.0000 | 987 | 438 | null_bounded | 0.0 |
| rft_s0 vs base_noexample | 2.7 [1.0, 4.5] p=0.0030 | 1111 | 468 | positive_below_size | 3.0 |
| rft_s0_single vs base_noexample | -6.2 [-7.4, -5.1] p=0.0001 | 1007 | 450 | reversed | -5.9 |
| grpo_multi_s0 vs base_noexample | 11.8 [9.0, 14.6] p=0.0001 | 653 | 353 | supported | 9.2 |
| grpo_multi_s0_single vs base_noexample | -4.9 [-6.3, -3.7] p=0.0001 | 662 | 363 | reversed | -5.9 |
| grpo_multi_s0_noexample vs base_noexample | 15.7 [12.7, 18.7] p=0.0001 | 674 | 359 | supported | 10.3 |
| grpo_multi_s0_counts vs base_noexample | -4.4 [-5.9, -3.0] p=0.0001 | 653 | 359 | reversed | -5.3 |
| grpo_single_s0 vs base_noexample | -4.1 [-5.7, -2.7] p=0.0001 | 358 | 229 | reversed | -5.9 |
| grpo_submit_s0 vs base_noexample | 35.0 [30.0, 40.2] p=0.0001 | 440 | 281 | supported | 27.7 |
| rft_single_s0 vs base_noexample | -6.5 [-7.8, -5.3] p=0.0001 | 975 | 440 | reversed | -5.9 |
| rft_s0_single vs rft_s0 | -9.5 [-11.0, -8.1] p=0.0001 | 1031 | 452 | reversed | -8.9 |
| grpo_multi_s0 vs rft_s0 | 11.0 [8.2, 13.9] p=0.0001 | 671 | 358 | supported | 6.2 |
| grpo_multi_s0_single vs rft_s0 | -6.7 [-8.1, -5.4] p=0.0001 | 676 | 366 | reversed | -8.9 |
| grpo_multi_s0_noexample vs rft_s0 | 13.3 [10.3, 16.3] p=0.0001 | 692 | 371 | supported | 7.3 |
| grpo_multi_s0_counts vs rft_s0 | -6.0 [-7.8, -4.2] p=0.0001 | 673 | 364 | reversed | -8.3 |
| grpo_single_s0 vs rft_s0 | -3.8 [-5.2, -2.5] p=0.0001 | 361 | 230 | reversed | -8.9 |
| grpo_submit_s0 vs rft_s0 | 32.7 [27.7, 38.1] p=0.0001 | 450 | 287 | supported | 24.7 |
| rft_single_s0 vs rft_s0 | -9.6 [-11.2, -8.2] p=0.0001 | 1001 | 443 | reversed | -8.9 |
| grpo_multi_s0 vs rft_s0_single | 16.9 [14.3, 19.7] p=0.0001 | 653 | 349 | supported | 15.1 |
| grpo_multi_s0_single vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 652 | 354 | null_bounded | 0.0 |
| grpo_multi_s0_noexample vs rft_s0_single | 19.8 [17.0, 22.7] p=0.0001 | 673 | 361 | supported | 16.2 |
| grpo_multi_s0_counts vs rft_s0_single | 0.9 [0.3, 1.6] p=0.0162 | 652 | 354 | positive_below_size | 0.6 |
| grpo_single_s0 vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 355 | 223 | null_bounded | 0.0 |
| grpo_submit_s0 vs rft_s0_single | 37.8 [32.9, 43.1] p=0.0001 | 437 | 278 | supported | 33.6 |
| rft_single_s0 vs rft_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 945 | 430 | null_bounded | 0.0 |
| grpo_multi_s0_single vs grpo_multi_s0 | -15.8 [-18.7, -13.2] p=0.0001 | 557 | 321 | reversed | -15.1 |
| grpo_multi_s0_noexample vs grpo_multi_s0 | 1.4 [-1.5, 4.2] p=0.3428 | 578 | 324 | null_bounded | 1.1 |
| grpo_multi_s0_counts vs grpo_multi_s0 | -14.7 [-17.5, -12.1] p=0.0001 | 549 | 316 | reversed | -14.5 |
| grpo_single_s0 vs grpo_multi_s0 | -11.1 [-14.1, -8.3] p=0.0001 | 331 | 217 | reversed | -15.1 |
| grpo_submit_s0 vs grpo_multi_s0 | 21.3 [16.8, 26.0] p=0.0001 | 389 | 256 | supported | 18.4 |
| rft_single_s0 vs grpo_multi_s0 | -17.7 [-20.5, -14.9] p=0.0001 | 642 | 347 | reversed | -15.1 |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 18.3 [15.5, 21.3] p=0.0001 | 569 | 322 | supported | 16.2 |
| grpo_multi_s0_counts vs grpo_multi_s0_single | 0.8 [0.1, 1.8] p=0.0670 | 566 | 318 | positive_below_size | 0.6 |
| grpo_single_s0 vs grpo_multi_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 327 | 216 | null_bounded | 0.0 |
| grpo_submit_s0 vs grpo_multi_s0_single | 34.7 [29.9, 39.7] p=0.0001 | 394 | 265 | supported | 33.6 |
| rft_single_s0 vs grpo_multi_s0_single | 0.0 [0.0, 0.0] p=1.0000 | 648 | 350 | null_bounded | 0.0 |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | -16.7 [-19.5, -14.0] p=0.0001 | 570 | 322 | reversed | -15.6 |
| grpo_single_s0 vs grpo_multi_s0_noexample | -12.6 [-15.9, -9.5] p=0.0001 | 339 | 218 | reversed | -16.2 |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 20.2 [15.9, 24.6] p=0.0001 | 402 | 263 | supported | 17.3 |
| rft_single_s0 vs grpo_multi_s0_noexample | -19.6 [-22.5, -16.8] p=0.0001 | 661 | 350 | reversed | -16.2 |
| grpo_single_s0 vs grpo_multi_s0_counts | -0.1 [-0.3, 0.0] p=1.0000 | 327 | 215 | null_bounded | -0.6 |
| grpo_submit_s0 vs grpo_multi_s0_counts | 35.2 [30.2, 40.4] p=0.0001 | 393 | 263 | supported | 33.0 |
| rft_single_s0 vs grpo_multi_s0_counts | -0.9 [-1.8, -0.2] p=0.0316 | 647 | 355 | reversed | -0.6 |
| grpo_submit_s0 vs grpo_single_s0 | 28.2 [23.4, 33.3] p=0.0001 | 297 | 204 | supported | 33.6 |
| rft_single_s0 vs grpo_single_s0 | 0.0 [0.0, 0.0] p=1.0000 | 352 | 226 | null_bounded | 0.0 |
| rft_single_s0 vs grpo_submit_s0 | -37.9 [-43.0, -33.0] p=0.0001 | 433 | 278 | reversed | -33.6 |

All tasks, as originally run: share of episodes that end on the system prompt's example / that never write

| model | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix |
|---|---|---|---|---|---|
| base | 35.6 / 9.6 | 38.2 / 9.9 | 38.2 / 9.4 | 32.0 / 8.4 | 39.2 / 6.5 |
| base_single | 0.0 / 0.1 | 0.0 / 0.3 | 0.0 / 0.3 | 0.0 / 0.7 | 0.0 / 0.0 |
| base_noexample | 0.0 / 1.9 | 0.0 / 2.0 | 0.0 / 1.9 | 0.0 / 1.3 | 0.0 / 1.7 |
| rft_s0 | 20.8 / 2.3 | 18.7 / 2.1 | 19.4 / 1.8 | 16.7 / 3.0 | 18.8 / 4.1 |
| rft_s0_single | 0.0 / 0.2 | 0.0 / 0.3 | 0.0 / 0.2 | 0.0 / 0.1 | 0.0 / 0.2 |
| grpo_multi_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_multi_s0_single | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_multi_s0_noexample | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.1 | 0.0 / 0.0 |
| grpo_multi_s0_counts | 0.0 / 0.4 | 0.0 / 0.2 | 0.0 / 0.3 | 0.0 / 0.5 | 0.0 / 0.2 |
| grpo_single_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| grpo_submit_s0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| rft_single_s0 | 0.0 / 0.2 | 0.0 / 0.1 | 0.0 / 0.2 | 0.0 / 0.2 | 0.0 / 0.0 |

All tasks, as originally run: solve rate of the first model minus first-write accuracy of the second, paired by task

| difference | Test-ID | Held-out bug types | Two bugs | MBPP+ | HumanEvalFix | Three KodCode files, by reference |
|---|---|---|---|---|---|---|
| base_single vs base | 13.2 [10.5, 16.0] better | 14.8 [11.8, 17.8] better | 12.5 [9.9, 15.0] better | 10.7 [7.2, 14.1] better | 11.4 [6.3, 16.6] better | 13.5 [11.7, 15.2] better |
| base_noexample vs base | 11.5 [8.6, 14.4] better | 15.7 [12.5, 18.8] better | 9.1 [6.5, 11.6] better | 14.0 [10.1, 18.0] better | 6.3 [0.2, 12.9] better | 12.1 [10.3, 13.9] better |
| rft_s0 vs base | 10.2 [7.4, 13.0] better | 8.3 [5.4, 11.2] better | 11.8 [9.1, 14.4] better | 4.1 [0.6, 7.5] better | 2.2 [-2.6, 6.9] inconclusive | 10.0 [8.4, 11.7] better |
| rft_s0_single vs base | 22.5 [19.8, 25.3] better | 22.4 [19.3, 25.5] better | 21.5 [18.7, 24.3] better | 15.1 [11.7, 18.5] better | 16.6 [11.4, 22.0] better | 22.2 [20.3, 24.0] better |
| grpo_multi_s0 vs base | 48.8 [45.9, 51.7] better | 46.0 [42.9, 49.2] better | 46.0 [42.6, 49.4] better | 32.3 [28.4, 36.2] better | 34.5 [28.7, 40.5] better | 47.0 [44.9, 49.1] better |
| grpo_multi_s0_single vs base | 44.6 [41.6, 47.6] better | 43.5 [40.5, 46.5] better | 41.5 [38.2, 44.8] better | 27.0 [23.1, 30.9] better | 28.5 [22.8, 34.5] better | 43.2 [41.3, 45.3] better |
| grpo_multi_s0_noexample vs base | 47.9 [45.0, 50.9] better | 45.2 [42.2, 48.3] better | 46.6 [43.3, 50.1] better | 30.8 [26.8, 34.8] better | 36.2 [30.6, 42.0] better | 46.6 [44.6, 48.6] better |
| grpo_multi_s0_counts vs base | 43.0 [40.0, 45.9] better | 42.5 [39.3, 45.6] better | 41.2 [37.8, 44.6] better | 28.4 [24.3, 32.4] better | 26.5 [20.3, 32.8] better | 42.2 [40.1, 44.4] better |
| grpo_single_s0 vs base | 53.9 [50.7, 57.2] better | 51.1 [47.7, 54.4] better | 51.7 [47.9, 55.5] better | 31.6 [26.5, 36.7] better | 31.2 [23.7, 38.8] better | 52.3 [50.0, 54.5] better |
| grpo_submit_s0 vs base | 59.3 [56.3, 62.3] better | 54.4 [51.2, 57.5] better | 56.0 [52.4, 59.6] better | 42.0 [37.1, 46.7] better | 43.3 [36.2, 50.2] better | 56.6 [54.4, 58.7] better |
| rft_single_s0 vs base | 26.9 [24.1, 29.7] better | 25.3 [22.2, 28.5] better | 28.1 [25.0, 31.2] better | 18.2 [14.7, 21.6] better | 21.8 [16.2, 27.8] better | 26.8 [24.9, 28.7] better |
| base_noexample vs base_single | -1.7 [-4.7, 1.3] equivalent | 0.9 [-2.1, 4.0] equivalent | -3.4 [-6.0, -0.8] worse | 3.4 [-0.4, 7.2] inconclusive | -5.0 [-10.6, 0.6] inconclusive | -1.4 [-3.1, 0.3] equivalent |
| rft_s0 vs base_single | -3.0 [-6.0, -0.1] worse | -6.5 [-9.6, -3.4] worse | -0.7 [-3.4, 2.1] equivalent | -6.6 [-10.2, -2.8] worse | -9.1 [-14.7, -3.4] worse | -3.4 [-5.3, -1.6] worse |
| rft_s0_single vs base_single | 9.3 [6.6, 12.0] better | 7.6 [5.0, 10.4] better | 9.0 [6.5, 11.5] better | 4.4 [1.3, 7.6] better | 5.2 [0.7, 9.7] better | 8.7 [7.0, 10.3] better |
| grpo_multi_s0 vs base_single | 35.6 [32.5, 38.7] better | 31.3 [28.5, 34.1] better | 33.5 [30.4, 36.9] better | 21.6 [17.9, 25.3] better | 23.1 [17.4, 28.7] better | 33.5 [31.4, 35.6] better |
| grpo_multi_s0_single vs base_single | 31.4 [28.4, 34.5] better | 28.7 [25.9, 31.5] better | 29.0 [26.1, 32.1] better | 16.3 [12.7, 19.9] better | 17.2 [11.9, 22.8] better | 29.7 [27.8, 31.8] better |
| grpo_multi_s0_noexample vs base_single | 34.7 [31.7, 37.8] better | 30.4 [27.6, 33.3] better | 34.1 [30.9, 37.5] better | 20.1 [16.4, 23.8] better | 24.8 [19.2, 30.6] better | 33.1 [31.0, 35.2] better |
| grpo_multi_s0_counts vs base_single | 29.8 [26.8, 32.9] better | 27.7 [24.9, 30.5] better | 28.7 [25.7, 31.8] better | 17.7 [13.8, 21.6] better | 15.1 [9.5, 20.7] better | 28.7 [26.7, 30.8] better |
| grpo_single_s0 vs base_single | 40.7 [37.1, 44.3] better | 36.3 [33.0, 39.6] better | 39.2 [35.6, 43.0] better | 20.9 [16.0, 25.9] better | 19.8 [12.3, 27.1] better | 38.8 [36.4, 41.2] better |
| grpo_submit_s0 vs base_single | 46.1 [42.7, 49.5] better | 39.6 [36.4, 42.8] better | 43.5 [40.0, 47.2] better | 31.4 [26.8, 36.0] better | 31.9 [24.8, 39.0] better | 43.1 [40.7, 45.5] better |
| rft_single_s0 vs base_single | 13.7 [10.9, 16.5] better | 10.5 [7.9, 13.2] better | 15.6 [12.9, 18.5] better | 7.5 [4.2, 10.9] better | 10.4 [5.8, 15.3] better | 13.3 [11.6, 15.0] better |
| rft_s0 vs base_noexample | 0.1 [-3.1, 3.2] equivalent | -6.1 [-9.1, -3.2] worse | 5.7 [2.8, 8.5] better | -10.6 [-14.7, -6.4] worse | -5.0 [-11.4, 1.1] inconclusive | -0.2 [-2.1, 1.6] equivalent |
| rft_s0_single vs base_noexample | 12.4 [9.4, 15.3] better | 8.0 [4.9, 11.1] better | 15.5 [12.6, 18.4] better | 0.4 [-3.4, 4.2] equivalent | 9.3 [3.4, 15.1] better | 11.9 [10.0, 13.8] better |
| grpo_multi_s0 vs base_noexample | 38.6 [35.3, 42.0] better | 31.6 [28.5, 34.9] better | 40.0 [36.5, 43.6] better | 17.7 [13.6, 21.7] better | 27.2 [21.5, 33.0] better | 36.7 [34.5, 38.9] better |
| grpo_multi_s0_single vs base_noexample | 34.4 [31.1, 37.7] better | 29.1 [26.0, 32.3] better | 35.5 [32.1, 38.9] better | 12.4 [8.2, 16.4] better | 21.3 [15.1, 27.4] better | 33.0 [30.8, 35.1] better |
| grpo_multi_s0_noexample vs base_noexample | 37.7 [34.5, 41.0] better | 30.8 [27.6, 34.1] better | 40.6 [37.1, 44.1] better | 16.2 [11.8, 20.3] better | 28.9 [23.1, 34.9] better | 36.3 [34.1, 38.5] better |
| grpo_multi_s0_counts vs base_noexample | 32.8 [29.5, 36.2] better | 28.1 [24.8, 31.3] better | 35.1 [31.6, 38.7] better | 13.7 [9.4, 18.0] better | 19.2 [12.3, 26.1] better | 32.0 [29.7, 34.3] better |
| grpo_single_s0 vs base_noexample | 43.8 [40.1, 47.5] better | 36.7 [33.1, 40.2] better | 45.7 [41.7, 49.6] better | 17.0 [12.1, 21.9] better | 23.9 [17.5, 30.4] better | 42.0 [39.5, 44.5] better |
| grpo_submit_s0 vs base_noexample | 49.1 [45.6, 52.6] better | 40.0 [36.5, 43.4] better | 49.9 [46.2, 53.8] better | 27.4 [22.8, 32.0] better | 36.0 [29.1, 42.9] better | 46.3 [43.9, 48.7] better |
| rft_single_s0 vs base_noexample | 16.8 [13.6, 19.9] better | 10.9 [7.9, 14.0] better | 22.1 [18.9, 25.2] better | 3.5 [-0.4, 7.5] inconclusive | 14.6 [8.8, 20.3] better | 16.5 [14.5, 18.5] better |
| rft_s0_single vs rft_s0 | 10.7 [7.7, 13.7] better | 10.6 [7.7, 13.6] better | 9.3 [6.4, 12.0] better | 7.7 [4.3, 11.1] better | 11.2 [5.8, 16.6] better | 10.2 [8.5, 12.0] better |
| grpo_multi_s0 vs rft_s0 | 37.0 [34.0, 40.1] better | 34.2 [31.3, 37.2] better | 33.8 [30.3, 37.3] better | 24.9 [21.4, 28.4] better | 29.1 [23.7, 34.7] better | 35.0 [33.0, 37.1] better |
| grpo_multi_s0_single vs rft_s0 | 32.7 [29.8, 35.6] better | 31.7 [28.7, 34.7] better | 29.3 [26.1, 32.4] better | 19.6 [16.2, 23.0] better | 23.1 [17.4, 29.1] better | 31.3 [29.3, 33.2] better |
| grpo_multi_s0_noexample vs rft_s0 | 36.0 [32.9, 39.2] better | 33.4 [30.4, 36.5] better | 34.4 [31.1, 37.6] better | 23.4 [19.6, 27.1] better | 30.8 [25.0, 36.6] better | 34.6 [32.6, 36.7] better |
| grpo_multi_s0_counts vs rft_s0 | 31.2 [28.1, 34.3] better | 30.6 [27.6, 33.8] better | 28.9 [25.7, 32.2] better | 20.9 [17.0, 24.9] better | 21.1 [14.9, 27.2] better | 30.3 [28.1, 32.4] better |
| grpo_single_s0 vs rft_s0 | 42.1 [38.7, 45.6] better | 39.2 [36.0, 42.5] better | 39.5 [35.7, 43.2] better | 24.2 [19.3, 29.2] better | 25.7 [18.8, 32.6] better | 40.3 [38.0, 42.6] better |
| grpo_submit_s0 vs rft_s0 | 47.5 [44.2, 50.7] better | 42.6 [39.4, 45.7] better | 43.7 [40.1, 47.3] better | 34.6 [30.2, 39.0] better | 37.9 [31.5, 44.2] better | 44.6 [42.5, 46.8] better |
| rft_single_s0 vs rft_s0 | 15.1 [12.1, 18.1] better | 13.5 [10.7, 16.3] better | 15.9 [13.0, 18.7] better | 10.8 [7.3, 14.3] better | 16.4 [11.0, 22.0] better | 14.8 [13.0, 16.6] better |
| grpo_multi_s0 vs rft_s0_single | 26.3 [23.5, 29.1] better | 23.6 [20.9, 26.3] better | 24.5 [21.4, 27.7] better | 17.2 [13.7, 20.7] better | 17.9 [13.1, 22.6] better | 24.8 [23.0, 26.7] better |
| grpo_multi_s0_single vs rft_s0_single | 22.0 [19.2, 24.9] better | 21.1 [18.5, 23.8] better | 20.0 [17.2, 22.8] better | 11.9 [8.7, 15.2] better | 11.9 [7.3, 16.8] better | 21.1 [19.4, 22.8] better |
| grpo_multi_s0_noexample vs rft_s0_single | 25.4 [22.6, 28.3] better | 22.8 [20.1, 25.6] better | 25.1 [22.1, 28.1] better | 15.7 [12.3, 19.1] better | 19.6 [14.6, 25.0] better | 24.4 [22.7, 26.2] better |
| grpo_multi_s0_counts vs rft_s0_single | 20.5 [17.7, 23.3] better | 20.0 [17.3, 22.9] better | 19.7 [16.6, 22.8] better | 13.3 [9.7, 16.9] better | 9.9 [5.0, 14.9] better | 20.1 [18.1, 22.0] better |
| grpo_single_s0 vs rft_s0_single | 31.4 [28.1, 34.8] better | 28.6 [25.4, 32.0] better | 30.2 [26.6, 33.8] better | 16.5 [11.7, 21.2] better | 14.6 [7.8, 21.3] better | 30.1 [27.8, 32.4] better |
| grpo_submit_s0 vs rft_s0_single | 36.8 [33.5, 40.1] better | 32.0 [28.9, 35.1] better | 34.5 [30.9, 38.1] better | 26.9 [22.5, 31.3] better | 26.7 [20.1, 33.2] better | 34.4 [32.3, 36.7] better |
| rft_single_s0 vs rft_s0_single | 4.4 [1.7, 7.1] better | 2.9 [0.4, 5.4] better | 6.6 [3.9, 9.3] better | 3.1 [0.0, 6.2] inconclusive | 5.2 [0.4, 9.9] better | 4.6 [3.0, 6.2] better |
| grpo_multi_s0_single vs grpo_multi_s0 | 0.8 [-1.2, 2.9] equivalent | 0.5 [-1.3, 2.2] equivalent | 0.9 [-1.3, 3.1] equivalent | -0.8 [-3.8, 2.3] equivalent | 0.6 [-3.4, 4.7] equivalent | 0.7 [-0.5, 1.9] equivalent |
| grpo_multi_s0_noexample vs grpo_multi_s0 | 4.1 [2.0, 6.3] better | 2.2 [0.4, 3.9] equivalent_positive | 6.0 [3.7, 8.4] better | 3.0 [0.0, 5.9] inconclusive | 8.2 [3.9, 12.7] better | 4.1 [2.8, 5.3] better |
| grpo_multi_s0_counts vs grpo_multi_s0 | -0.8 [-2.8, 1.2] equivalent | -0.6 [-2.4, 1.3] equivalent | 0.6 [-1.5, 2.7] equivalent | 0.5 [-2.6, 3.5] equivalent | -1.5 [-6.0, 3.0] inconclusive | -0.3 [-1.4, 0.9] equivalent |
| grpo_single_s0 vs grpo_multi_s0 | 10.2 [7.5, 12.9] better | 8.0 [5.5, 10.5] better | 11.1 [8.0, 14.2] better | 3.8 [-0.5, 8.2] inconclusive | 3.2 [-2.6, 9.0] inconclusive | 9.7 [7.9, 11.6] better |
| grpo_submit_s0 vs grpo_multi_s0 | 15.5 [12.7, 18.4] better | 11.3 [8.9, 13.8] better | 15.4 [12.4, 18.4] better | 14.2 [10.1, 18.4] better | 15.3 [9.9, 20.9] better | 14.1 [12.2, 16.0] better |
| rft_single_s0 vs grpo_multi_s0 | -16.8 [-19.6, -14.1] worse | -17.7 [-20.4, -15.1] worse | -12.5 [-15.4, -9.8] worse | -9.6 [-13.2, -6.0] worse | -6.2 [-11.8, -0.6] worse | -15.7 [-17.5, -14.0] worse |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | 3.3 [1.1, 5.5] better | 1.7 [0.0, 3.4] equivalent | 5.1 [2.9, 7.4] better | 3.8 [1.1, 6.5] better | 7.6 [3.0, 12.3] better | 3.3 [2.2, 4.5] equivalent_positive |
| grpo_multi_s0_counts vs grpo_multi_s0_single | -1.6 [-3.6, 0.5] equivalent | -1.1 [-2.8, 0.7] equivalent | -0.3 [-2.5, 1.9] equivalent | 1.3 [-2.1, 4.8] equivalent | -2.1 [-6.5, 2.2] inconclusive | -1.0 [-2.1, 0.1] equivalent |
| grpo_single_s0 vs grpo_multi_s0_single | 9.4 [6.7, 12.0] better | 7.5 [5.0, 10.1] better | 10.2 [7.3, 13.2] better | 4.6 [0.0, 9.2] inconclusive | 2.6 [-3.5, 8.6] inconclusive | 9.0 [7.3, 10.8] better |
| grpo_submit_s0 vs grpo_multi_s0_single | 14.7 [12.1, 17.4] better | 10.9 [8.6, 13.2] better | 14.5 [11.6, 17.5] better | 15.0 [10.9, 19.2] better | 14.7 [8.4, 20.9] better | 13.3 [11.6, 15.1] better |
| rft_single_s0 vs grpo_multi_s0_single | -17.6 [-20.4, -14.9] worse | -18.2 [-20.8, -15.6] worse | -13.4 [-16.1, -10.8] worse | -8.8 [-12.2, -5.5] worse | -6.7 [-12.3, -1.3] worse | -16.5 [-18.1, -14.9] worse |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | 0.0 [-1.9, 1.9] equivalent | 0.4 [-1.3, 2.1] equivalent | 1.4 [-0.8, 3.5] equivalent | 1.6 [-1.5, 4.6] equivalent | -2.6 [-7.1, 1.9] inconclusive | 0.6 [-0.6, 1.7] equivalent |
| grpo_single_s0 vs grpo_multi_s0_noexample | 10.9 [8.3, 13.6] better | 9.0 [6.5, 11.4] better | 11.9 [8.9, 15.0] better | 4.9 [0.5, 9.1] better | 2.1 [-3.5, 7.8] inconclusive | 10.6 [8.8, 12.4] better |
| grpo_submit_s0 vs grpo_multi_s0_noexample | 16.3 [13.5, 19.1] better | 12.3 [9.9, 14.7] better | 16.2 [13.1, 19.3] better | 15.3 [11.4, 19.3] better | 14.2 [8.6, 19.8] better | 14.9 [13.1, 16.8] better |
| rft_single_s0 vs grpo_multi_s0_noexample | -16.0 [-18.6, -13.4] worse | -16.8 [-19.5, -14.1] worse | -11.7 [-14.4, -9.1] worse | -8.6 [-12.0, -4.9] worse | -7.3 [-13.2, -1.7] worse | -14.9 [-16.6, -13.3] worse |
| grpo_single_s0 vs grpo_multi_s0_counts | 11.2 [8.6, 13.9] better | 8.7 [6.2, 11.2] better | 10.7 [7.7, 13.7] better | 3.5 [-0.8, 7.9] inconclusive | 4.9 [-1.5, 11.2] inconclusive | 10.2 [8.4, 12.0] better |
| grpo_submit_s0 vs grpo_multi_s0_counts | 16.5 [13.8, 19.3] better | 12.0 [9.6, 14.4] better | 15.0 [12.1, 18.0] better | 14.0 [9.7, 18.2] better | 17.0 [10.8, 23.1] better | 14.5 [12.7, 16.4] better |
| rft_single_s0 vs grpo_multi_s0_counts | -15.8 [-18.5, -13.0] worse | -17.0 [-19.7, -14.4] worse | -12.9 [-15.7, -10.2] worse | -9.9 [-13.7, -6.1] worse | -4.5 [-10.4, 1.5] inconclusive | -15.3 [-17.0, -13.6] worse |
| grpo_submit_s0 vs grpo_single_s0 | 5.3 [3.1, 7.6] better | 3.3 [1.3, 5.5] better | 4.3 [1.4, 7.2] better | 10.4 [7.1, 14.0] better | 12.1 [6.9, 17.5] better | 4.3 [2.7, 6.0] better |
| rft_single_s0 vs grpo_single_s0 | -27.0 [-30.3, -23.6] worse | -25.7 [-28.9, -22.6] worse | -23.6 [-27.0, -20.3] worse | -13.4 [-18.0, -8.7] worse | -9.3 [-16.6, -2.1] worse | -25.5 [-27.7, -23.4] worse |
| rft_single_s0 vs grpo_submit_s0 | -24.7 [-27.9, -21.5] worse | -24.8 [-27.7, -21.8] worse | -16.2 [-19.5, -13.0] worse | -14.5 [-19.1, -9.8] worse | -6.5 [-14.0, 0.6] inconclusive | -22.0 [-24.0, -20.1] worse |

All tasks, as originally run: recovery of the first model against the second on the three KodCode test files

| difference | Matched recovery read as a drop | Same first write, % of episodes | Recovery difference, same wrong first write | Episode pairs |
|---|---|---|---|---|
| base_single vs base | drop_below_size | 8.5 |  |  |
| base_noexample vs base | rise | 12.5 |  |  |
| rft_s0 vs base | rise | 10.6 |  |  |
| rft_s0_single vs base | drop_below_size | 8.8 |  |  |
| grpo_multi_s0 vs base | rise | 13.2 |  |  |
| grpo_multi_s0_single vs base | drop_below_size | 13.2 |  |  |
| grpo_multi_s0_noexample vs base | rise | 13.2 |  |  |
| grpo_multi_s0_counts vs base | drop_below_size | 12.9 |  |  |
| grpo_single_s0 vs base | drop_below_size | 12.6 |  |  |
| grpo_submit_s0 vs base | rise | 14.5 |  |  |
| rft_single_s0 vs base | drop_below_size | 9.4 |  |  |
| base_noexample vs base_single | rise | 15.0 |  |  |
| rft_s0 vs base_single | rise | 10.9 |  |  |
| rft_s0_single vs base_single | no_drop_shown | 12.9 |  |  |
| grpo_multi_s0 vs base_single | rise | 18.3 |  |  |
| grpo_multi_s0_single vs base_single | no_drop_shown | 17.8 |  |  |
| grpo_multi_s0_noexample vs base_single | rise | 18.5 |  |  |
| grpo_multi_s0_counts vs base_single | rise | 17.7 |  |  |
| grpo_single_s0 vs base_single | no_drop_shown | 17.1 |  |  |
| grpo_submit_s0 vs base_single | rise | 19.4 |  |  |
| rft_single_s0 vs base_single | no_drop_shown | 12.6 |  |  |
| rft_s0 vs base_noexample | rise | 15.3 |  |  |
| rft_s0_single vs base_noexample | clear_drop | 15.9 |  |  |
| grpo_multi_s0 vs base_noexample | rise | 22.1 |  |  |
| grpo_multi_s0_single vs base_noexample | drop_below_size | 22.4 |  |  |
| grpo_multi_s0_noexample vs base_noexample | rise | 22.8 |  |  |
| grpo_multi_s0_counts vs base_noexample | drop_below_size | 21.8 |  |  |
| grpo_single_s0 vs base_noexample | drop_below_size | 22.1 |  |  |
| grpo_submit_s0 vs base_noexample | rise | 26.1 |  |  |
| rft_single_s0 vs base_noexample | clear_drop | 14.8 |  |  |
| rft_s0_single vs rft_s0 | clear_drop | 12.4 |  |  |
| grpo_multi_s0 vs rft_s0 | rise | 18.9 |  |  |
| grpo_multi_s0_single vs rft_s0 | clear_drop | 18.3 |  |  |
| grpo_multi_s0_noexample vs rft_s0 | rise | 18.8 |  |  |
| grpo_multi_s0_counts vs rft_s0 | clear_drop | 18.5 |  |  |
| grpo_single_s0 vs rft_s0 | drop_below_size | 17.3 |  |  |
| grpo_submit_s0 vs rft_s0 | rise | 21.5 |  |  |
| rft_single_s0 vs rft_s0 | clear_drop | 12.3 |  |  |
| grpo_multi_s0 vs rft_s0_single | rise | 22.2 |  |  |
| grpo_multi_s0_single vs rft_s0_single | no_drop_shown | 22.3 |  |  |
| grpo_multi_s0_noexample vs rft_s0_single | rise | 22.5 |  |  |
| grpo_multi_s0_counts vs rft_s0_single | rise | 21.4 |  |  |
| grpo_single_s0 vs rft_s0_single | no_drop_shown | 20.9 |  |  |
| grpo_submit_s0 vs rft_s0_single | rise | 24.1 |  |  |
| rft_single_s0 vs rft_s0_single | no_drop_shown | 15.9 |  |  |
| grpo_multi_s0_single vs grpo_multi_s0 | clear_drop | 42.6 |  |  |
| grpo_multi_s0_noexample vs grpo_multi_s0 | no_drop_shown | 43.7 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0 | clear_drop | 43.1 |  |  |
| grpo_single_s0 vs grpo_multi_s0 | clear_drop | 43.8 |  |  |
| grpo_submit_s0 vs grpo_multi_s0 | rise | 46.7 |  |  |
| rft_single_s0 vs grpo_multi_s0 | clear_drop | 23.1 |  |  |
| grpo_multi_s0_noexample vs grpo_multi_s0_single | rise | 43.3 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0_single | rise | 42.1 |  |  |
| grpo_single_s0 vs grpo_multi_s0_single | no_drop_shown | 43.8 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_single | rise | 46.1 |  |  |
| rft_single_s0 vs grpo_multi_s0_single | no_drop_shown | 23.4 |  |  |
| grpo_multi_s0_counts vs grpo_multi_s0_noexample | clear_drop | 43.5 |  |  |
| grpo_single_s0 vs grpo_multi_s0_noexample | clear_drop | 43.8 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_noexample | rise | 46.4 |  |  |
| rft_single_s0 vs grpo_multi_s0_noexample | clear_drop | 23.7 |  |  |
| grpo_single_s0 vs grpo_multi_s0_counts | no_drop_shown | 43.4 |  |  |
| grpo_submit_s0 vs grpo_multi_s0_counts | rise | 45.7 |  |  |
| rft_single_s0 vs grpo_multi_s0_counts | drop_below_size | 22.9 |  |  |
| grpo_submit_s0 vs grpo_single_s0 | rise | 54.9 |  |  |
| rft_single_s0 vs grpo_single_s0 | no_drop_shown | 22.5 |  |  |
| rft_single_s0 vs grpo_submit_s0 | clear_drop | 24.7 |  |  |
