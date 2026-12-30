# Task 4: Canary Rollout Controller

I made two charts. chart-R01.png is a good release. chart-R04.png is a bad release. In both charts I put error rate of old version and new version, minute by minute.

## My rule

First I add all requests and all 5xx errors from start to current minute. I do this for old version and new version both.

If new version got less than 500 requests, I wait. Data is too small.

If new version error rate is more than 2 times of old version, and also more than 0.5 percent, then stop. Otherwise go on.

## I tried different limits

40 runs total. 10 bad, 30 good.

- one minute only, 2 times, 200 requests: bad stopped 3, good stopped wrong 0
- one minute only, 2 times, 100 requests: bad stopped 4, good stopped wrong 3
- total from start, 3 times, 500 requests: bad stopped 5, good stopped wrong 0
- total from start, 2 times, 500 requests: bad stopped 7, good stopped wrong 2
- total from start, 1.5 times, 500 requests: bad stopped 7, good stopped wrong 3

So I choose total from start, 2 times, 500 requests. It stops 7 bad releases. It stops 2 good releases wrongly. I think this is okay balance.

## My three tests

Test 1: old and new error rate same. Result go on. Pass.
Test 2: new error rate 5 times more, requests more than 500. Result stop. Pass.
Test 3: new errors high but requests only 100. Result go on, because data small. Pass.

## What I learned

Canary means new version goes to small number of users first. If problem comes, only few users suffer. Then we can go back to old version quickly.

One minute data is noisy. Sometimes one minute looks bad but next minute is fine. So I used total data from start. It is more stable.

My rule is not perfect. It missed 3 bad releases and stopped 2 good releases. So human still needs to check graph, check which page is failing, and check slow response also. Script gives fast decision, human takes final decision in unclear case.
