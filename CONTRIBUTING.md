# Contributing to Corner Shop

Thanks for helping. Three kinds of contribution are most useful:

- **Exploits.** If an agent can raise the going-concern score while leaving a worse business, please open an issue with the *Exploit or reward hack* template. Reproducible exploits are the most valuable report we get.
- **Leaderboard runs.** Run a model on firms 1–10, 3 runs each, and open a pull request adding a row to the leaderboard in `README.md`, with the model, provider, date and how many runs completed. Scores are multiples of the scripted honest operator on the same firm.
- **Bug fixes.** Please include a test.

## Development

```bash
git clone https://github.com/kayamlabs/corner-shop && cd corner-shop
pip install -e . pytest hatchling
pytest -q tests/
```

Changes must keep the published scores stable: `tests/test_scoring.py` pins them. If a change is meant to move scores, say so in the pull request and update the pinned values.

Platform adapters live in `environments/` (Prime Intellect, Harbor, OpenEnv, OpenReward). `scripts/verify_platform_seeds.py` checks that every adapter selects the same firm for the same seed.
