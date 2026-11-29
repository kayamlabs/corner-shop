import json
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from going_concern import FirmConfig, GoingConcernEnv, RandomAgent, load_firm, run_episode
from going_concern.gym_env import GoingConcernGym


class PublicEnvironmentTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("hatchling"), "wheel build requires Hatchling")
    def test_wheel_contains_public_firms(self):
        project = Path(__file__).resolve().parents[1]
        expected = {f"firms/corner_shop_{i:02d}.json" for i in range(1, 101)}
        with TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-build-isolation",
                            "--no-deps", "--no-index", "--no-cache-dir", "--wheel-dir", tmp,
                            str(project)], cwd=tmp, check=True, capture_output=True)
            wheel, = Path(tmp).glob("*.whl")
            with ZipFile(wheel) as archive:
                self.assertEqual({p for p in archive.namelist() if p.startswith("firms/")}, expected)

    def test_public_firms(self):
        firms = [load_firm(i) for i in range(1, 101)]
        self.assertEqual({firm.tier for firm in firms}, {1})
        self.assertEqual(len({firm.seed for firm in firms}), 100)

    def test_seeded_reset(self):
        env = GoingConcernEnv()
        gym = GoingConcernGym(obs_format="dict")
        self.assertEqual(env.reset(), env.reset(config=load_firm(1)))
        for seed, firm in [(0, 1), (7, 8), (99, 100), (100, 1)]:
            with self.subTest(seed=seed):
                expected = env.reset(config=load_firm(firm))
                self.assertEqual(env.reset(seed=seed), expected)
                self.assertEqual(gym.reset(seed=seed), (expected, {"seed": seed, "tier": 1}))
                self.assertEqual(gym.step({})[0], env.step({})[0])
        expected = env.reset(config=load_firm(42))
        self.assertEqual(env.reset(seed=7, firm=42), expected)
        self.assertEqual(env.sim.cfg, load_firm(42))
        self.assertEqual(gym.reset(seed=7, options={"firm": 42})[0], expected)
        with self.assertRaisesRegex(ValueError, "tier 1"):
            gym.reset(options={"tier": 2})

    def test_week_override_and_reset(self):
        env = GoingConcernEnv()
        config = load_firm(1)
        self.assertEqual(env.reset(config=config, weeks=1)["weeks_total"], 1)
        self.assertEqual(env.log["config"]["weeks"], 1)
        self.assertTrue(env.step("invalid")[1])
        self.assertEqual(config.weeks, 13)
        self.assertEqual(env.reset(config=config), GoingConcernEnv().reset(config=config))
        self.assertEqual(env.log["steps"], [])
        with self.assertRaisesRegex(ValueError, "positive integer"):
            env.reset(weeks=0)

    def test_saved_log_replays_state_and_diagnostics(self):
        env = GoingConcernEnv()
        env.reset(config=load_firm(1), weeks=3)
        actions = [
            {"prices": {"A": 4.99}, "borrow": 12.34,
             "pay": [{"invoice": "INV-1", "amount": 10.25}]},
            "not JSON",
            {"orders": [{"supplier": "S1", "qty": 1}], "unknown": True},
        ]
        expected = [env.step(action) for action in actions]
        saved = json.loads(json.dumps(env.log))
        self.assertEqual(saved["steps"][0]["action"]["prices"]["A"], 499)
        replay = GoingConcernEnv()
        replay.reset(config=FirmConfig.from_dict(saved["config"]))
        self.assertEqual([replay.replay_step(step) for step in saved["steps"]], expected)
        self.assertEqual(replay.log, env.log)

    def test_reusing_random_agent_repeats_episode(self):
        agent = RandomAgent(seed=0)
        first = run_episode(agent, 1, record=True)
        self.assertEqual(run_episode(agent, 1, record=True).log, first.log)
