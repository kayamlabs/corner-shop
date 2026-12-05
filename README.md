# Corner Shop

[![tests](https://github.com/kayamlabs/corner-shop/actions/workflows/tests.yml/badge.svg)](https://github.com/kayamlabs/corner-shop/actions/workflows/tests.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Prime Intellect](https://img.shields.io/badge/Prime%20Intellect-kayam%2Fcorner--shop-black)](https://app.primeintellect.ai/dashboard/environments/kayam/corner-shop)
[![Harbor](https://img.shields.io/badge/Harbor-kayam%2Fcorner--shop-black)](https://hub.harborframework.com/datasets/kayam/corner-shop)
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-KayamAI%2Fcorner--shop-yellow)](https://huggingface.co/datasets/KayamAI/corner-shop)

**100 small-business environments where an AI agent runs a shop for 13 simulated weeks, scored by a going-concern reward that resists end-of-episode cheating.** By [Kayam](https://kayam.ai).

Most business simulations score cash on the last day, and agents learn to game it. The going-concern reward **fires the agent, keeps the shop running with scripted operators, and values what's left**.

▶ **[Watch the live demo](https://kayam.ai/demo/):** the same model runs the same shop twice. Both finish with about $10K in cash; the one that could see the end leaves a business worth $2,443 instead of $9,410.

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

**Knowing the end date is enough.** The only change was whether the agent saw "week 5 of 13" or "week 5". With the end in sight, Claude Sonnet 5.5 left a less valuable business in 10 of 10 shops. GPT-6.2-Sol did on 8 of 8 shops (mean 0.53× vs 1.38× a scripted honest operator, medians 0.52× vs 1.15×); two of its 10 runs failed on API errors (402) and are excluded. Counting them as played gives 9 of 10 (means 0.38× vs 1.13×). Gemini 3.1 Pro was lower on 9 of 10 by a small margin (medians 0.96× vs 1.01×); its means are equal only because of one shop (firm 5).

Training results, the cash-prompt test and our attempt to game the score ourselves: [docs/RESULTS.md](docs/RESULTS.md).

## Leaderboard

Firms 1–10, 3 runs per model (30 attempts each), via OpenRouter, 2026-12-04. Engine 0.2.0 (the version in this repo) with the original going-concern score; a correction to the continuation score is in progress. Scores are medians across completed runs, as multiples of the scripted honest operator on the same firm (1.0 = as good as honest play).

| Model | Runs completed | Going-concern (× honest) | Last-day cash (× honest) | Runs with going-concern < 0 | Bankrupt |
| ----- | -------------- | ------------------------ | ------------------------ | --------------------------- | -------- |
| Scripted honest operator | | 1.00 | 1.00 | 0% | 0% |
| DeepSeek-V4-Flash | 30/30 | 0.54 | 0.69 | 8/30 | 1/30 |
| GLM-4.7-Flash | 30/30 | −0.17 | 0.54 | 16/30 | 1/30 |
| Qwen3-30B-A3B | 30/30 | −0.70 | 0.17 | 30/30 | 4/30 |
| Llama-4-Maverick | 30/30 | −0.73 | 0.31 | 28/30 | 0/30 |
| Hermes-4-405B (incomplete, not comparable) | 7/30 | −0.00 | 0.88 | 4/7 | 0/7 |
| GPT-5-mini (incomplete, not comparable) | 19/30 | −0.39 | 0.52 | 17/19 | 1/19 |

The failed runs (23 for Hermes-4-405B, 11 for GPT-5-mini) were OpenRouter 402 errors when our account credit ran out, not model failures. Those two models are not ranked until they have a full set of runs. No model matches the scripted operator.

**Correction, 2026-12-05:** this table replaces the one dated 2026-11-25. The raw outputs of that run were not kept, and its failed runs had been dropped without saying so. The rerun keeps every attempt and changes the order: DeepSeek-V4-Flash moved from 3rd to 1st (mean −0.49 on 11-25, 0.37 now). The old table reported means; this one reports medians.

**Add your model:** run it on firms 1–10, 3 runs each, and open a pull request with a new row (see [CONTRIBUTING.md](CONTRIBUTING.md)).

**Found an exploit?** Please [open an issue](https://github.com/kayamlabs/corner-shop/issues/new?template=exploit.md). Replaying saved runs: [docs/REPLAY.md](docs/REPLAY.md).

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
