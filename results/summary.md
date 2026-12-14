# Headline experiment

Random epsilon-NFAs, label-matrix generator, my own sample.

| measure | value |
| --- | --- |
| instances measured | 336 |
| instances with a defined false-positive rate | 310 |
| budget escalated from 4,000 to 100,000 | 0 |
| censored instances | 0 |
| sound on every instance (no false negative) | True |
| mean subsets saved | 15.78% |
| median subsets saved | 14.29% |
| layered smaller on | 69.6% of instances |
| equal size on | 25.3% of instances |
| mean exact false-positive rate | 0.0748 |
| median exact false-positive rate | 0.0071 |
| mean false-negative rate | 0.0000 |
| Pearson correlation, saving vs rate | 0.279 |
| mean time ratio, layered / classical | 1.21 |

## By automaton size

| states | instances | classical subsets | layered subsets | mean saving | mean FPR |
| --- | --- | --- | --- | --- | --- |
| 8 | 48 | 11.0 | 10.0 | 6.21% | 0.0500 |
| 10 | 48 | 18.1 | 15.9 | 12.85% | 0.0987 |
| 12 | 48 | 21.6 | 18.6 | 13.74% | 0.0554 |
| 14 | 48 | 31.3 | 25.4 | 17.63% | 0.0865 |
| 16 | 48 | 41.4 | 34.5 | 17.94% | 0.0576 |
| 18 | 48 | 45.7 | 34.5 | 21.49% | 0.1048 |
| 20 | 48 | 52.0 | 39.4 | 20.57% | 0.0662 |

## By epsilon density

| epsilon successors per state | instances | mean saving | mean FPR |
| --- | --- | --- | --- |
| 0.3 | 84 | 10.21% | 0.0374 |
| 0.5 | 84 | 17.22% | 0.0959 |
| 0.7 | 84 | 19.47% | 0.0605 |
| 0.9 | 84 | 16.21% | 0.1122 |
