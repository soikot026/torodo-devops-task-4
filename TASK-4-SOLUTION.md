# Task 4: Canary Rollout Controller

Charts: chart-R01.png (good run) and chart-R04.png (bad run), error rate per minute for baseline and canary.

## Rule in plain words

Add up requests and 5xx errors minute by minute for old and new version. Once the new version has at least 500 requests, stop the rollout if its error rate is more than twice the old version's error rate and above 0.5%. Otherwise go on.

## Limits tried (all 40 runs, 10 bad, 30 good)

| Rule | Bad stopped | Good stopped by mistake |
| --- | --- | --- |
| per-minute, ratio 2, min 200 | 3/10 | 0 |
| per-minute, ratio 2, min 100 | 4/10 | 3 |
| cumulative, ratio 3, min 500, floor 1% | 5/10 | 0 |
| cumulative, ratio 2, min 500, floor 0.5% | 7/10 | 2 |
| cumulative, ratio 1.5, min 500, floor 0.5% | 7/10 | 3 |

Best rule chosen: cumulative ratio 2, min 500, floor 0.5% — stops 7 of 10 bad releases, stops 2 good ones by mistake.

## Three tests

1. Equal error rates, plenty of requests: go on.
2. Canary error rate 5x baseline, over 500 requests: stop.
3. Canary errors high but under 500 requests: go on (not enough data yet).

All three pass in canary.py logic.

## Explanation (write in your own words before submitting)

A canary release sends the new version to a few users first, so a bad release hurts few people and can be rolled back fast. My rule compares the error rate of new and old versions using all minutes so far, because one minute alone is too noisy. It needs at least 500 requests before deciding, so a few early errors do not stop a good release. The rule stops most bad releases but not all, and sometimes stops a good one, so a person must still look at the graphs, check which route is failing, and decide about latency and business impact. Automation gives a fast, consistent first decision; humans handle the unclear cases.
