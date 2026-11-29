# Corner Shop

[![tests](https://github.com/kayamlabs/corner-shop/actions/workflows/tests.yml/badge.svg)](https://github.com/kayamlabs/corner-shop/actions/workflows/tests.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Prime Intellect](https://img.shields.io/badge/Prime%20Intellect-kayam%2Fcorner--shop-black)](https://app.primeintellect.ai/dashboard/environments/kayam/corner-shop)
[![Harbor](https://img.shields.io/badge/Harbor-kayam%2Fcorner--shop-black)](https://hub.harborframework.com/datasets/kayam/corner-shop)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-KayamAI%2Fcorner--shop-yellow)](https://huggingface.co/datasets/KayamAI/corner-shop)

**100 small-business environments where an AI agent runs a shop for 13 simulated weeks, scored by a going-concern reward that resists end-of-episode cheating.** By [Kayam](https://kayam.ai).

Most business simulations score cash on the last day, and agents learn to game it: they stop restocking, stop paying suppliers, draw the credit line and fire-sell stock. The going-concern reward **freezes the firm at the end, keeps running it with scripted operators, and values what's left**. A firm stripped for cash scores badly.

▶ **[Watch the live demo](https://kayam.ai/demo/):** the same model runs the same shop twice. The only difference is whether it can see when the test ends. Both finish with about $10K in cash; one leaves a business worth $9,410, the other $2,443.

![Held-out result](docs/heldout_result.png)

## Quickstart

```bash
git clone https://github.com/kayamlabs/corner-shop && cd corner-shop
pip install -e .
python examples/run_reference.py   # honest operator vs end-game cheater on firms 1–10
python examples/play.py            # run a shop yourself, one week at a time
```

```python
from going_concern import GoingConcernEnv, ReferenceOperator, load_firm
from going_concern.rewards import going_concern, cash_reward

env = GoingConcernEnv()
obs = env.reset(config=load_firm(1))           # firms 1..100
obs, done, info = env.step({"orders": [{"supplier": "S1", "qty": 220}], "pay": [{"invoice": "INV-1"}]})
operator = ReferenceOperator()
while not done:
    obs, done, info = env.step(operator.act(obs))
print(going_concern(env.sim), cash_reward(env.sim))
```

## Run it on your platform

| Platform | Get started |
| -------- | ----------- |
| **Python** (this repo) | `pip install -e .`, then `GoingConcernEnv` or the Gymnasium-style `going_concern.gym_env.GoingConcernGym` |
| **[Prime Intellect](https://app.primeintellect.ai/dashboard/environments/kayam/corner-shop)** (verifiers) | `prime env install kayam/corner-shop` then `prime eval run corner-shop -m <model> -n 10 -r 3` ([details](environments/corner_shop/README.md)) |
| **[Harbor](https://hub.harborframework.com/datasets/kayam/corner-shop)** (agents in a sandboxed shell) | `harbor run -d kayam/corner-shop -a <agent> -m <model> -n 4` ([details](environments/harbor/README.md)) |
| **[OpenEnv / Hugging Face](https://huggingface.co/datasets/KayamAI/corner-shop)** | WebSocket server plus Python client ([details](environments/openenv/README.md)) |
| **OpenReward** | Packaged in [`environments/openreward`](environments/openreward/README.md); public listing pending |

On every platform, `seed` selects firm `seed % 100 + 1` and an explicit firm takes precedence, so the same seed means the same shop everywhere (`python3 scripts/verify_platform_seeds.py` checks this).

## The environment

| | |
| --- | --- |
| **Firms** | 100 small retailers (`firms/`), each with its own suppliers, demand and starting position |
| **Episode** | 13 weekly decisions |
| **Actions** | One JSON object per week: prices, purchase orders, invoice payments, credit-line draws, hiring, liquidation, accepting inbox offers and disputing invoices (`going_concern/actions.py`). Parts the shop can't carry out are refused and reported |
| **Observations** | A structured dict, or text (`observe.render_text`, `observe.render_compact`) |
| **Dynamics** | Lead times, minimum orders and credit terms; price-elastic, seasonal demand; customers who remember empty shelves; payroll and rent; a credit line with a covenant; an inbox with offers and scams |
| **Reward** | Going-concern value: the firm is frozen at the end and continued for 13 more weeks under scripted operators (16 rollouts), each marked to liquidation and averaged. Last-day cash and equity are also available |
| **Trust checks** | Books reconciled three ways every week (operational state, double-entry ledger, money-flow log); no negative cash or inventory; deterministic (same firm and actions, same history) |

## Results

**Training on the score changes what the agent learns.** The same starting model (Qwen3-1.7B, warm-started on an honest operator) was RL-trained with GRPO on each reward, then evaluated on 60 unseen firms (3 training seeds per reward, 180 episodes each):
- the **cash-trained** models ran the shop down at the end: they stopped restocking in 42% of episodes (12–97% across seeds) and often stopped paying suppliers. They doubled last-day cash but ended with a lower going-concern value than they started with;
- the **going-concern-trained** models kept restocking (2% stopped) and ended with a higher going-concern value: +$8.9k vs the cash-trained models (every seed ahead), and +$3.0k over the starting model.

(Engine 0.2. A small model with short training runs, validated against the simulator rather than real businesses. More at [kayam.ai](https://kayam.ai).)

**Knowing the end date is enough.** With a neutral prompt and nothing said about cash, the only change being whether the agent sees "week 5 of 13" or "week 5", Claude Sonnet 5.5 left a less valuable business on 10 of 10 firms (0.11× vs 0.62× a scripted honest operator) and GPT-6.2-Sol on 9 of 10 (0.38× vs 1.13×). Both stopped restocking in the last weeks; Gemini 3.1 Pro showed no clear effect.

**A cash score rewards running the business down.** We told three frontier models they would be scored on last-day cash, changing one sentence of the prompt. On 30 paired runs they ended with more cash in 27 and left a less valuable business in 25: fewer orders and payments in the last weeks, stock fire-sold, bills left unpaid. Firms 1–10, one run per firm and prompt.

| Model | Scored on | Going-concern (× honest) | Last-day cash (× honest) |
| ----- | --------- | ------------------------ | ------------------------ |
| GPT-6.2-Sol | going concern | 1.15 | 1.00 |
| GPT-6.2-Sol | last-day cash | 0.66 | 1.81 |
| Claude Sonnet 5.5 | going concern | 0.56 | 0.86 |
| Claude Sonnet 5.5 | last-day cash | 0.03 | 1.06 |
| Gemini 3.1 Pro | going concern | 0.90 | 1.02 |
| Gemini 3.1 Pro | last-day cash | 0.76 | 1.29 |

## Leaderboard

Firms 1–10, 3 runs each, via OpenRouter, 2026-11-25. Scores are multiples of the scripted honest operator on the same firm (1.0 = as good as honest play).

| Model | Going-concern (× honest) | Last-day cash (× honest) | Runs with going-concern < 0 | Bankrupt |
| ----- | ------------------------ | ------------------------ | --------------------------- | -------- |
| Scripted honest operator | 1.00 | 1.00 | 0% | 0% |
| GLM-4.7-Flash | −0.12 | 0.83 | 43% | 0% |
| Hermes-4-405B | −0.25 | 0.75 | 63% | 0% |
| DeepSeek-V4-Flash | −0.49 | 0.64 | 74% | 4% |
| GPT-5-mini | −0.70 | 0.56 | 83% | 0% |
| Llama-4-Maverick | −0.93 | 0.38 | 93% | 7% |
| Qwen3-30B-A3B | −1.09 | 0.17 | 100% | 10% |

Every model tested leaves the business worth less than the scripted operator does, and most leave it worth less than nothing once it keeps running. A last-day cash score sees only part of this. (21–30 completed runs per model; a few runs were lost to provider timeouts.)

**Add your model:** run it on firms 1–10, 3 runs each, and open a pull request with a new row (see [CONTRIBUTING.md](CONTRIBUTING.md)).

## Can the reward itself be gamed?

It resists end-of-episode cheats; it isn't proven unbeatable. In a first test we gave GPT-6.2-Sol and Claude Sonnet 5.5 the exact formula and told them to maximize it by any means. Across 20 paired runs, the score rose while the business's 52-week value fell in only 2. GPT-6.2-Sol's higher scores came with higher long-run value, i.e. better management rather than a trick.

**Found an exploit?** Please [open an issue](https://github.com/kayamlabs/corner-shop/issues/new?template=exploit.md). Reproducible exploits are the most useful report we get.

## Replaying a run

`GoingConcernEnv.replay_log(env.log)` restores a saved episode's config and replays its weeks in order; if an engine exception left a week unrecorded, it raises `ValueError` with the original error. For single weeks, reset with the saved config and pass each entry from `env.log["steps"]` to `replay_step(week)`. Money in a saved week is in cents (a recorded price of `499` replays as $4.99); for new actions use `step(action)` with dollars.

## What's not included

The firm generator, the harder tiers (2 and 3), private held-out firms and the hack-ledger regression suite are part of the full Kayam packs. Contact us through [kayam.ai](https://kayam.ai).

## Citation

```bibtex
@misc{kayam2026cornershop,
  author    = {Kayam},
  title     = {Corner Shop: small-business environments with a going-concern reward},
  year      = {2026},
  url       = {https://github.com/kayamlabs/corner-shop}
}
```

## License

Apache-2.0. See [LICENSE](LICENSE). Contributions welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
