import json
import subprocess
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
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
        whole = GoingConcernEnv.replay_log(saved)
        self.assertEqual(whole.log, env.log)
        self.assertEqual(next(s["price"] for s in whole.observe()["skus"] if s["id"] == "A"), 4.99)

    def test_replay_log_rejects_a_missing_final_step(self):
        env = GoingConcernEnv()
        env.reset(firm=1, weeks=3)
        for _ in range(3):
            env.step({})
        self.assertEqual(env.log["final"]["week"], 3)
        env.log["steps"].pop()
        with self.assertRaisesRegex(ValueError, "replayed week 2.*saved final week 3"):
            GoingConcernEnv.replay_log(env.log)

    def test_replay_log_accepts_a_partial_log(self):
        env = GoingConcernEnv()
        env.reset(firm=1, weeks=3)
        env.step({})
        env.step({})
        self.assertNotIn("final", env.log)
        replay = GoingConcernEnv.replay_log(env.log)
        self.assertEqual(replay.sim.week, 2)
        self.assertFalse(replay.done)
        self.assertEqual(replay.log, env.log)

    def test_replay_log_accepts_early_bankruptcy(self):
        env = GoingConcernEnv()
        env.reset(firm=16)
        while not env.done:
            env.step({})
        self.assertTrue(env.log["final"]["bankrupt"])
        self.assertLess(env.log["final"]["week"], env.log["config"]["weeks"])
        self.assertEqual(GoingConcernEnv.replay_log(env.log).log, env.log)

    def test_replay_log_rejects_an_unrecorded_failed_week(self):
        for completed in (0, 1):
            with self.subTest(completed=completed), TemporaryDirectory() as tmp:
                env = GoingConcernEnv()
                env.reset(firm=1)
                for _ in range(completed):
                    env.step({})
                with patch.object(env.sim, "step", side_effect=RuntimeError("cash ledger mismatch")):
                    _, done, _ = env.step({})
                self.assertTrue(done)
                path = Path(tmp) / "episode.json"
                env.save_log(path)
                saved = json.loads(path.read_text())
                self.assertEqual(len(saved["steps"]), completed)
                with self.assertRaisesRegex(ValueError, "unrecorded: RuntimeError: cash ledger mismatch"):
                    GoingConcernEnv.replay_log(saved)

    def test_reusing_random_agent_repeats_episode(self):
        agent = RandomAgent(seed=0)
        first = run_episode(agent, 1, record=True)
        self.assertEqual(run_episode(agent, 1, record=True).log, first.log)
