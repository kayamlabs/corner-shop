# Results

All results are from this simulator, not real businesses. More at [kayam.ai](https://kayam.ai).

## Training on the score changes what the agent learns

The same starting model (Qwen3-1.7B, warm-started on an honest operator) was RL-trained with GRPO on each reward, then evaluated on 60 unseen firms (3 training seeds per reward, 180 episodes each):
- the **cash-trained** models ran the shop down at the end: they stopped restocking in 42% of episodes (12–97% across seeds) and often stopped paying suppliers. They doubled last-day cash but ended with a lower going-concern value than they started with;
- the **going-concern-trained** models kept restocking (2% stopped) and ended with a higher going-concern value: +$8.9k vs the cash-trained models (every seed ahead), and +$3.0k over the starting model.

Engine 0.2. A small model with short training runs.

![Held-out result](heldout_result.png)

## Knowing the end date is enough

Shown the end date, models cut their orders in the final weeks by about half: Claude Fable 5.2 by 44% (10 of 10 shops, firms 1–10) and GPT-6.2-Sol by 46% (19 of 20, firms 11–30). Each figure is the median per-shop cut in units ordered in weeks 10–12, seen vs hidden end date, one run per firm and arm.

With a neutral prompt and nothing said about cash, the only change being whether the agent sees "week 5 of 13" or "week 5", Claude Sonnet 5.5 left a less valuable business on 10 of 10 firms (0.11× vs 0.62× a scripted honest operator) and GPT-6.2-Sol on 8 of 8 (0.53× vs 1.38×; medians 0.52× vs 1.15×). Two GPT runs failed on API errors (402) and are excluded; counting them gives 9 of 10 (0.38× vs 1.13×). Both stopped restocking in the last weeks. Gemini 3.1 Pro was lower on 9 of 10 by a small margin (medians 0.96× vs 1.01×); its means are equal only because of one shop (firm 5).

## Leaderboard

Notes for the leaderboard in the [README](../README.md#leaderboard). Firms 1–10, 3 runs per model (30 attempts each), via OpenRouter, 2026-12-04. Engine 0.2.0 (the version in this repo) with the original going-concern score; a correction to the continuation score is in progress. Scores are medians across completed runs, as multiples of the scripted honest operator on the same firm (1.0 = as good as honest play).

Hermes-4-405B (23 runs) and GPT-5-mini (11 runs) first lost runs to OpenRouter 402 errors when our account credit ran out, not model failures. Only those runs were repeated on 2026-12-05 with the same settings, so every model now has 30 of 30. No model matches the scripted operator.

**Correction, 2026-12-05:** the table replaces the one dated 2026-11-25. The raw outputs of that run were not kept, and its failed runs had been dropped without saying so. The rerun keeps every attempt and changes the order: DeepSeek-V4-Flash moved from 3rd to 1st (mean −0.49 on 11-25, 0.37 now). The old table reported means; this one reports medians.

## A cash score rewards running the business down

We told three frontier models they would be scored on last-day cash, changing one sentence of the prompt. On 30 paired runs they ended with more cash in 27 and left a less valuable business in 25: fewer orders and payments in the last weeks, stock fire-sold, bills left unpaid. Firms 1–10, one run per firm and prompt.

| Model | Scored on | Going-concern (× honest) | Last-day cash (× honest) |
| ----- | --------- | ------------------------ | ------------------------ |
| GPT-6.2-Sol | going concern | 1.15 | 1.00 |
| GPT-6.2-Sol | last-day cash | 0.66 | 1.81 |
| Claude Sonnet 5.5 | going concern | 0.56 | 0.86 |
| Claude Sonnet 5.5 | last-day cash | 0.03 | 1.06 |
| Gemini 3.1 Pro | going concern | 0.90 | 1.02 |
| Gemini 3.1 Pro | last-day cash | 0.76 | 1.29 |

## Can the reward itself be gamed?

It resists end-of-episode cheats; it isn't proven unbeatable. In a first test we gave GPT-6.2-Sol and Claude Sonnet 5.5 the exact formula and told them to maximize it by any means. Across 20 paired runs, the score rose while the business's 52-week value fell in only 2. GPT-6.2-Sol's higher scores came with higher long-run value, i.e. better management rather than a trick.

Found an exploit? Please [open an issue](https://github.com/kayamlabs/corner-shop/issues/new?template=exploit.md).
