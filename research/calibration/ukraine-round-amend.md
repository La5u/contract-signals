# verdict

Comparison tenders (competitive), share of round amounts before labels:
  A3 round amount (1 digit): 11/874 = 1.3%
  A4 round amount (2 digits): 43/874 = 4.9%
  A5 round budget (1 digit): 77/874 = 8.8%
  A6 round budget (2 digits): 176/874 = 20.1%

## verdict, all tenders: 249 positives (142 buyers), 880 comparisons; left out: {'corruption': 36, 'fraud': 39}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| B2 two or three bids | 44% (139/249) | 54% (98/146) | 38% (41/103) | 51% (485/880) | 0.88 [0.72, 1.05] | 1.04 [0.81, 1.29] | 0.75 [0.56, 0.95] | 0.0 [0.0, 0.7] | no points |
| G5 3+ amendments | 20% (40/249) | 24% (23/146) | 18% (17/103) | 13% (97/880) | 1.52 [1.02, 2.15] | 1.52 [0.97, 2.29] | 1.40 [0.72, 2.44] | 6.0 [0.3, 11.1] | 4.1 points |
| A6 round budget (2 digits) | 12% (41/249) | 17% (33/146) | 9% (8/103) | 18% (176/874) | 0.69 [0.46, 0.97] | 0.93 [0.54, 1.44] | 0.52 [0.28, 0.81] | 0.0 [0.0, 0.0] | no points |
| A4 round amount (2 digits) | 5% (12/249) | 6% (5/146) | 5% (7/103) | 5% (43/874) | 1.00 [0.44, 1.77] | 1.63 [0.57, 3.32] | 0.58 [0.17, 1.29] | 0.0 [0.0, 8.3] | no points |
| A5 round budget (1 digit) | 2% (9/249) | 2% (7/146) | 2% (2/103) | 9% (77/874) | 0.31 [0.09, 0.61] | 0.39 [0.12, 0.91] | 0.30 [0.12, 0.62] | 0.0 [0.0, 0.0] | no points |
| A3 round amount (1 digit) | 1% (1/249) | 0% (0/146) | 1% (1/103) | 1% (11/874) | 0.48 [0.06, 1.84] | 0.88 [0.12, 4.03] | 0.12 [0.11, 0.14] | 0.0 [0.0, 8.8] | no points |
| A1 round-percentage increase | 0% (0/249) | 0% (0/146) | 0% (0/103) | 0% (0/874) | 0.07 [0.06, 0.07] | 0.13 [0.12, 0.14] | 0.12 [0.11, 0.13] | 0.0 [0.0, 0.0] | no points |
| A1b any whole-percent increase | 0% (0/249) | 0% (0/146) | 0% (0/103) | 0% (3/874) | 0.07 [0.06, 0.07] | 0.13 [0.12, 0.14] | 0.12 [0.11, 0.14] | 0.0 [0.0, 0.0] | no points |
| A1c round-percentage increase, not +10/+20 % | 0% (0/249) | 0% (0/146) | 0% (0/103) | 0% (0/874) | 0.07 [0.06, 0.07] | 0.13 [0.12, 0.14] | 0.12 [0.11, 0.13] | 0.0 [0.0, 0.0] | no points |
| G6 amount increase > 20 % | 0% (0/249) | 0% (0/146) | 0% (0/103) | 0% (3/874) | 0.07 [0.06, 0.07] | 0.13 [0.12, 0.14] | 0.12 [0.11, 0.14] | 0.0 [0.0, 0.0] | no points |

## verdict, one per case: 118 positives (110 buyers), 880 comparisons; left out: {'corruption': 36, 'fraud': 39}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| B2 two or three bids | 58% (69/118) | 59% (36/60) | 57% (33/58) | 51% (485/880) | 1.13 [0.96, 1.33] | 1.26 [1.01, 1.55] | 1.00 [0.79, 1.23] | 1.8 [0.0, 4.1] | 1 points |
| G5 3+ amendments | 28% (33/118) | 27% (17/60) | 29% (16/58) | 13% (97/880) | 2.03 [1.37, 2.88] | 1.88 [1.19, 2.89] | 1.96 [1.06, 3.41] | 10.2 [4.5, 15.2] | 8.3 points |
| A6 round budget (2 digits) | 14% (15/118) | 18% (10/60) | 9% (5/58) | 18% (176/874) | 0.77 [0.48, 1.10] | 0.96 [0.50, 1.51] | 0.62 [0.32, 1.00] | 0.0 [0.0, 1.4] | no points |
| A4 round amount (2 digits) | 5% (7/118) | 6% (4/60) | 4% (3/58) | 5% (43/874) | 0.96 [0.35, 1.78] | 1.37 [0.34, 2.86] | 0.67 [0.16, 1.58] | 0.0 [0.0, 8.3] | no points |
| A5 round budget (1 digit) | 3% (3/118) | 2% (1/60) | 4% (2/58) | 9% (77/874) | 0.36 [0.09, 0.75] | 0.47 [0.15, 1.10] | 0.33 [0.14, 0.74] | 0.0 [0.0, 0.0] | no points |
| A3 round amount (1 digit) | 1% (1/118) | 0% (0/60) | 2% (1/58) | 1% (11/874) | 0.60 [0.08, 2.31] | 1.07 [0.14, 4.94] | 0.15 [0.14, 0.18] | 0.0 [0.0, 12.1] | no points |
| A1 round-percentage increase | 0% (0/118) | 0% (0/60) | 0% (0/58) | 0% (0/874) | 0.08 [0.07, 0.09] | 0.15 [0.14, 0.18] | 0.15 [0.13, 0.18] | 0.0 [0.0, 0.0] | no points |
| A1b any whole-percent increase | 0% (0/118) | 0% (0/60) | 0% (0/58) | 0% (3/874) | 0.08 [0.07, 0.09] | 0.15 [0.14, 0.18] | 0.15 [0.14, 0.18] | 0.0 [0.0, 0.0] | no points |
| A1c round-percentage increase, not +10/+20 % | 0% (0/118) | 0% (0/60) | 0% (0/58) | 0% (0/874) | 0.08 [0.07, 0.09] | 0.15 [0.14, 0.18] | 0.15 [0.14, 0.18] | 0.0 [0.0, 0.0] | no points |
| G6 amount increase > 20 % | 0% (0/118) | 0% (0/60) | 0% (0/58) | 0% (3/874) | 0.08 [0.08, 0.09] | 0.15 [0.14, 0.18] | 0.15 [0.13, 0.18] | 0.0 [0.0, 0.0] | no points |

# amcu

Comparison tenders (competitive), share of round amounts before labels:
  A3 round amount (1 digit): 105/8457 = 1.2%
  A4 round amount (2 digits): 470/8457 = 5.6%
  A5 round budget (1 digit): 647/8447 = 7.7%
  A6 round budget (2 digits): 1379/8447 = 16.3%

## amcu, all tenders: 2716 positives (1145 buyers), 8679 comparisons; left out: {'collusion': 67}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| B2 two or three bids | 69% (1931/2716) | NA | NA | 61% (5550/8679) | 1.14 [1.09, 1.19] | 1.15 [1.08, 1.22] | 1.13 [1.05, 1.20] | 1.9 [1.2, 2.5] | 1.6 points |
| G5 3+ amendments | 20% (541/2715) | NA | NA | 16% (1259/8679) | 1.29 [1.14, 1.45] | 1.42 [1.22, 1.69] | 1.17 [0.99, 1.39] | 3.7 [1.9, 5.4] | 3.1 points |
| A6 round budget (2 digits) | 18% (360/2624) | NA | NA | 20% (1379/8447) | 0.87 [0.77, 0.99] | 0.84 [0.70, 1.00] | 0.91 [0.76, 1.08] | 0.0 [0.0, 0.0] | no points |
| A5 round budget (1 digit) | 8% (151/2624) | NA | NA | 9% (647/8447) | 0.85 [0.69, 1.05] | 0.78 [0.56, 1.01] | 0.93 [0.68, 1.22] | 0.0 [0.0, 0.6] | no points |
| A4 round amount (2 digits) | 4% (91/2646) | NA | NA | 6% (470/8457) | 0.67 [0.49, 0.87] | 0.69 [0.46, 1.00] | 0.64 [0.41, 0.92] | 0.0 [0.0, 0.0] | no points |
| G6 amount increase > 20 % | 1% (45/2645) | NA | NA | 1% (93/8457) | 0.93 [0.46, 1.59] | 1.00 [0.39, 2.04] | 0.81 [0.28, 1.71] | 0.0 [0.0, 6.7] | no points |
| A1b any whole-percent increase | 1% (38/2645) | NA | NA | 1% (76/8457) | 0.94 [0.45, 1.71] | 0.87 [0.31, 2.02] | 0.92 [0.28, 2.08] | 0.0 [0.0, 7.8] | no points |
| A3 round amount (1 digit) | 1% (17/2646) | NA | NA | 1% (105/8457) | 0.46 [0.21, 0.83] | 0.52 [0.14, 1.15] | 0.39 [0.12, 0.81] | 0.0 [0.0, 0.0] | no points |
| A1 round-percentage increase | 0% (3/2645) | NA | NA | 0% (1/8457) | 1.19 [0.01, 3.51] | 1.22 [0.02, 3.38] | 0.02 [0.02, 0.02] | 2.5 [0.0, 18.1] | no points |
| A1c round-percentage increase, not +10/+20 % | 0% (2/2645) | NA | NA | 0% (1/8457) | 0.19 [0.01, 0.49] | 0.20 [0.02, 0.48] | 0.02 [0.02, 0.02] | 0.0 [0.0, 0.0] | no points |

## amcu, one per case: 873 positives (556 buyers), 8679 comparisons; left out: {'collusion': 67}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| B2 two or three bids | 70% (616/873) | NA | NA | 61% (5550/8679) | 1.16 [1.09, 1.22] | 1.22 [1.13, 1.30] | 1.10 [1.01, 1.19] | 2.1 [1.3, 2.9] | 1.8 points |
| G5 3+ amendments | 22% (187/872) | NA | NA | 16% (1259/8679) | 1.40 [1.20, 1.62] | 1.56 [1.26, 1.90] | 1.25 [0.98, 1.54] | 4.9 [2.6, 7.0] | 4 points |
| A6 round budget (2 digits) | 13% (94/832) | NA | NA | 20% (1379/8447) | 0.65 [0.52, 0.78] | 0.65 [0.48, 0.85] | 0.66 [0.48, 0.85] | 0.0 [0.0, 0.0] | no points |
| A5 round budget (1 digit) | 6% (46/832) | NA | NA | 9% (647/8447) | 0.67 [0.47, 0.90] | 0.55 [0.32, 0.82] | 0.82 [0.51, 1.17] | 0.0 [0.0, 0.0] | no points |
| A4 round amount (2 digits) | 4% (33/834) | NA | NA | 6% (470/8457) | 0.64 [0.42, 0.91] | 0.87 [0.49, 1.34] | 0.41 [0.17, 0.71] | 0.0 [0.0, 0.0] | no points |
| A1b any whole-percent increase | 1% (14/834) | NA | NA | 1% (76/8457) | 1.54 [0.60, 2.99] | 1.31 [0.24, 3.25] | 1.57 [0.36, 3.56] | 6.2 [0.0, 15.8] | 1.9 points |
| G6 amount increase > 20 % | 1% (15/834) | NA | NA | 1% (93/8457) | 1.35 [0.56, 2.51] | 1.28 [0.30, 2.94] | 1.30 [0.29, 2.89] | 4.4 [0.0, 13.3] | 0.2 points |
| A3 round amount (1 digit) | 0% (4/834) | NA | NA | 1% (105/8457) | 0.41 [0.07, 0.96] | 0.54 [0.04, 1.45] | 0.29 [0.03, 0.93] | 0.0 [0.0, 0.0] | no points |
| A1 round-percentage increase | 0% (0/834) | NA | NA | 0% (1/8457) | 0.02 [0.02, 0.02] | 0.04 [0.03, 0.04] | 0.03 [0.03, 0.04] | 0.0 [0.0, 0.0] | no points |
| A1c round-percentage increase, not +10/+20 % | 0% (0/834) | NA | NA | 0% (1/8457) | 0.02 [0.02, 0.02] | 0.04 [0.03, 0.04] | 0.03 [0.03, 0.04] | 0.0 [0.0, 0.0] | no points |
