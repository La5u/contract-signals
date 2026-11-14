## amcu, all tenders: 2716 positives (1145 buyers), 8679 comparisons; left out: {'collusion': 67}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| M2 coordinated bids (2+ offers) | 56% (1369/2641) | NA | NA | 52% (3304/6826) | 1.08 [1.02, 1.15] | 1.09 [1.01, 1.18] | 1.08 [0.99, 1.18] | 1.2 [0.3, 2.0] | 0.9 points |
| M2 coordinated bids (all) | 56% (1369/2660) | NA | NA | 40% (3304/8624) | 1.41 [1.32, 1.49] | 1.41 [1.30, 1.53] | 1.39 [1.27, 1.52] | 4.9 [4.0, 5.8] | 4.6 points |
| BID-COUNT 4-5 | 22% (556/2716) | NA | NA | 12% (1009/8679) | 1.83 [1.62, 2.09] | 1.80 [1.48, 2.16] | 1.84 [1.53, 2.21] | 8.7 [6.9, 10.7] | 8 points |
| BID-COUNT 3 | 21% (563/2716) | NA | NA | 17% (1519/8679) | 1.21 [1.07, 1.36] | 1.29 [1.10, 1.52] | 1.12 [0.94, 1.32] | 2.7 [1.0, 4.4] | 2.1 points |
| BID-COUNT 6-10 | 8% (199/2716) | NA | NA | 4% (311/8679) | 2.11 [1.64, 2.68] | 2.25 [1.64, 3.11] | 1.93 [1.33, 2.76] | 10.8 [7.2, 14.2] | 9.7 points |
| BID-COUNT 1 | 1% (19/2716) | NA | NA | 24% (1798/8679) | 0.06 [0.03, 0.09] | 0.07 [0.04, 0.12] | 0.06 [0.03, 0.09] | 0.0 [0.0, 0.0] | no points |
| BID-COUNT 11+ | 0% (11/2716) | NA | NA | 0% (11/8679) | 2.47 [0.51, 7.11] | 2.88 [0.02, 8.10] | 1.47 [0.02, 4.63] | 13.0 [0.0, 28.3] | 6.8 points |

Below 1:
  BID-COUNT 1: LR at 75th percentile 0.067, negative points -39.0

## amcu, one per case: 873 positives (556 buyers), 8679 comparisons; left out: {'collusion': 67}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| M2 coordinated bids (2+ offers) | 52% (414/848) | NA | NA | 52% (3304/6826) | 1.00 [0.92, 1.09] | 0.96 [0.86, 1.08] | 1.04 [0.92, 1.16] | 0.0 [0.0, 1.2] | no points |
| M2 coordinated bids (all) | 52% (414/850) | NA | NA | 40% (3304/8624) | 1.30 [1.20, 1.42] | 1.26 [1.11, 1.41] | 1.34 [1.19, 1.50] | 3.8 [2.6, 5.0] | 3.4 points |
| BID-COUNT 4-5 | 21% (179/873) | NA | NA | 12% (1009/8679) | 1.78 [1.51, 2.10] | 1.66 [1.29, 2.08] | 1.86 [1.46, 2.35] | 8.3 [5.9, 10.7] | 7.5 points |
| BID-COUNT 3 | 20% (171/873) | NA | NA | 17% (1519/8679) | 1.17 [0.98, 1.38] | 1.36 [1.09, 1.67] | 0.99 [0.77, 1.26] | 2.3 [0.0, 4.6] | 1.5 points |
| BID-COUNT 6-10 | 8% (69/873) | NA | NA | 4% (311/8679) | 2.10 [1.55, 2.78] | 1.64 [0.95, 2.48] | 2.42 [1.60, 3.50] | 10.7 [6.3, 14.8] | 9.2 points |
| BID-COUNT 1 | 0% (2/873) | NA | NA | 24% (1798/8679) | 0.03 [0.02, 0.06] | 0.05 [0.03, 0.08] | 0.05 [0.03, 0.09] | 0.0 [0.0, 0.0] | no points |
| BID-COUNT 11+ | 0% (7/873) | NA | NA | 0% (11/8679) | 2.85 [0.02, 9.22] | 6.94 [0.03, 18.34] | 0.21 [0.03, 0.83] | 15.1 [0.0, 32.1] | 5.4 points |

Below 1:
  BID-COUNT 1: LR at 75th percentile 0.04, negative points -46.4

## verdict, all tenders: 249 positives (142 buyers), 880 comparisons; left out: {'corruption': 36, 'fraud': 39}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| M2 coordinated bids (2+ offers) | 50% (71/172) | 50% (40/117) | 50% (31/55) | 54% (306/609) | 0.94 [0.75, 1.15] | 0.96 [0.72, 1.27] | 0.92 [0.69, 1.18] | 0.0 [0.0, 2.0] | no points |
| BID-COUNT 1 | 40% (77/249) | 26% (29/146) | 51% (48/103) | 32% (264/880) | 1.23 [0.99, 1.50] | 0.94 [0.67, 1.25] | 1.54 [1.18, 1.97] | 3.0 [0.0, 5.9] | 2 points |
| M2 coordinated bids (all) | 30% (71/249) | 38% (40/146) | 25% (31/103) | 37% (306/873) | 0.84 [0.65, 1.08] | 0.99 [0.69, 1.36] | 0.72 [0.51, 1.00] | 0.0 [0.0, 1.1] | no points |
| BID-COUNT 3 | 15% (38/249) | 16% (23/146) | 14% (15/103) | 12% (104/880) | 1.22 [0.79, 1.84] | 1.48 [0.73, 2.63] | 0.97 [0.51, 1.62] | 2.8 [0.0, 8.8] | 0.7 points |
| BID-COUNT 4-5 | 12% (25/249) | 14% (14/146) | 10% (11/103) | 13% (105/880) | 0.90 [0.52, 1.38] | 0.96 [0.49, 1.68] | 0.83 [0.39, 1.51] | 0.0 [0.0, 4.6] | no points |
| BID-COUNT 6-10 | 2% (5/249) | 4% (4/146) | 1% (1/103) | 4% (24/880) | 0.60 [0.12, 1.38] | 0.65 [0.12, 1.94] | 0.53 [0.12, 1.67] | 0.0 [0.0, 4.7] | no points |
| BID-COUNT 11+ | 1% (3/249) | 2% (1/146) | 1% (2/103) | 0% (2/880) | 3.35 [0.06, 10.04] | 2.43 [0.12, 7.57] | 1.68 [0.11, 6.12] | 17.4 [0.0, 33.3] | 7.4 points |

Below 1:
  M2 coordinated bids (2+ offers): LR at 75th percentile 1.0, negative points 0.0
  M2 coordinated bids (all): LR at 75th percentile 0.909, negative points -1.4
  BID-COUNT 4-5: LR at 75th percentile 1.052, negative points 0.0
  BID-COUNT 6-10: LR at 75th percentile 0.794, negative points -3.3

## verdict, one per case: 118 positives (110 buyers), 880 comparisons; left out: {'corruption': 36, 'fraud': 39}

| Candidate | Hit rate, convicted | Corruption | Fraud | Comparisons | LR+ all [95 %] | LR+ learn half [95 %] | LR+ check half | Points (all) [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|---|
| M2 coordinated bids (2+ offers) | 49% (46/92) | 46% (22/47) | 52% (24/45) | 54% (306/609) | 0.92 [0.73, 1.13] | 0.96 [0.72, 1.27] | 0.89 [0.67, 1.15] | 0.0 [0.0, 1.7] | no points |
| M2 coordinated bids (all) | 38% (46/118) | 35% (22/60) | 40% (24/58) | 37% (306/873) | 1.02 [0.79, 1.30] | 1.16 [0.81, 1.58] | 0.90 [0.64, 1.21] | 0.3 [0.0, 3.8] | no points |
| BID-COUNT 1 | 23% (26/118) | 23% (13/60) | 24% (13/58) | 32% (264/880) | 0.73 [0.52, 0.97] | 0.58 [0.35, 0.84] | 0.96 [0.65, 1.30] | 0.0 [0.0, 0.0] | no points |
| BID-COUNT 3 | 17% (21/118) | 15% (9/60) | 20% (12/58) | 12% (104/880) | 1.40 [0.89, 2.11] | 1.64 [0.78, 2.88] | 1.13 [0.57, 1.89] | 4.8 [0.0, 10.8] | 2.6 points |
| BID-COUNT 4-5 | 14% (17/118) | 12% (7/60) | 15% (10/58) | 13% (105/880) | 1.05 [0.60, 1.64] | 1.08 [0.53, 1.87] | 1.00 [0.46, 1.88] | 0.8 [0.0, 7.1] | no points |
| BID-COUNT 6-10 | 3% (4/118) | 4% (3/60) | 2% (1/58) | 4% (24/880) | 0.78 [0.17, 1.80] | 0.79 [0.15, 2.39] | 0.72 [0.15, 2.15] | 0.0 [0.0, 8.5] | no points |
| BID-COUNT 11+ | 2% (2/118) | 2% (1/60) | 2% (1/58) | 0% (2/880) | 4.24 [0.08, 12.64] | 2.95 [0.14, 9.38] | 2.14 [0.14, 7.79] | 20.8 [0.0, 36.6] | 10.8 points |

Below 1:
  M2 coordinated bids (2+ offers): LR at 75th percentile 0.985, negative points -0.2
  BID-COUNT 1: LR at 75th percentile 0.811, negative points -3.0
  BID-COUNT 6-10: LR at 75th percentile 1.033, negative points 0.0
