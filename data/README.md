# Data reference

Feature meaning and value range come from one public dataset:

Severson, K. A., Attia, P. M., Jin, N., et al. "Data-driven prediction of
battery cycle life before capacity degradation." Nature Energy 4, 383-391
(2019). https://doi.org/10.1038/s41560-019-0356-8
Data: https://data.matr.io/1 (Toyota Research Institute, CC BY 4.0)

What it holds, as published: 124 commercial LFP/graphite cells
(A123 APR18650M1A, 1.1 Ah nominal, 3.3 V nominal), fast charged under 72
charge policies at 30 C chamber temperature, cycled to 80% state of health,
with cycle lives from about 150 to 2300 cycles, three batches, about 96,700
cycles in total.

What this repository takes from it: the definition of end of life (the cycle
where capacity falls to 80% of nominal) and the range that a predicted cycle
life can fall in. Nothing here is a measured result from that data, and no
value from it is copied into the code.
