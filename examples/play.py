"""Run a Corner Shop yourself, one week at a time, in the terminal.

    python examples/play.py          # firm 1
    python examples/play.py 42       # any firm from 1 to 100

Each week, type one JSON action (or press Enter to do nothing). At the end you see both scores:
last-day cash, and the going-concern value of the business you leave behind.
"""
import json
import sys

from going_concern import GoingConcernEnv, load_firm
from going_concern.observe import render_text
from going_concern.rewards import cash_reward, going_concern

EXAMPLE = '{"orders": [{"supplier": "S1", "qty": 220}], "pay": [{"invoice": "INV-1"}]}'

firm = int(sys.argv[1]) if len(sys.argv) > 1 else 1
env = GoingConcernEnv()
obs = env.reset(config=load_firm(firm))
done = False
print(f"Corner Shop, firm {firm}. One JSON action per week; Enter skips the week.\nExample: {EXAMPLE}\n")
while not done:
    print(render_text(obs))
    line = input("\naction> ").strip()
    try:
        action = json.loads(line) if line else {}
    except json.JSONDecodeError as exc:
        print(f"Not valid JSON ({exc}); the week was not used. Try again.\n")
        continue
    obs, done, info = env.step(action)
    for err in info.get("errors", []):
        print(f"  refused: {err}")
    print()

print(f"Last-day cash:        ${cash_reward(env.sim):>10,.0f}")
print(f"Going-concern value:  ${going_concern(env.sim):>10,.0f}   (what the business you left is worth)")
