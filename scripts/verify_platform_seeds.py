"""Run the three SDK seed checks locally, in separate temporary virtual environments.

    python3 scripts/verify_platform_seeds.py

Package installation needs index access. The probes use local Python entry points.
Exit 0 if all platforms pass, 1 on a failed check, or 2 if setup is blocked.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"OpenEnv": "openenv", "Prime Verifiers": "corner_shop", "OpenReward": "openreward"}
CASES = [({"seed": 7}, 8), ({"seed": 100}, 1), ({"seed": 7, "firm": 42}, 42)]


def openenv_firm(options):
    from corner_shop.server import CornerShopEnvironment
    from corner_shop.server.going_concern import GoingConcernEnv, load_firm

    result = CornerShopEnvironment().reset(**options)
    expected_shop = GoingConcernEnv().reset(config=load_firm(result.firm))
    if result.shop != expected_shop:
        raise AssertionError(f"reset reported firm {result.firm} with a different shop")
    return result.firm


def prime_firm(options):
    from corner_shop import CornerShopConfig, CornerShopTaskset

    args = dict(options)
    if "firm" in args:
        args["firms"] = [args.pop("firm")]
    tasks = list(CornerShopTaskset(CornerShopConfig(**args)))
    ids = [task.data.info["firm"] for task in tasks]
    if len(ids) != 1:
        raise AssertionError(f"generated tasks for firms {ids}")
    return ids[0]


def openreward_firm(options):
    from corner_shop import CornerShop
    from corner_shop.going_concern import load_firm

    shop = CornerShop(task_spec=options)
    firm = shop.cfg.firm
    if shop.env.sim.cfg != load_firm(firm):
        raise AssertionError(f"task spec resolved to firm {firm} with a different shop")
    return firm


def check_default(platform):
    if platform == "OpenEnv":
        firm = openenv_firm({})
        if firm not in range(1, 101):
            raise AssertionError(f"default reset selected {firm}")
        return f"selected public firm {firm}"
    if platform == "Prime Verifiers":
        from corner_shop import CornerShopConfig, CornerShopTaskset

        ids = [t.data.info["firm"] for t in CornerShopTaskset(CornerShopConfig())]
        if ids != list(range(1, 101)):
            raise AssertionError(f"default taskset selected {ids}")
        return "generated firms 1 through 100"
    from corner_shop import CornerShop
    from pydantic import ValidationError

    try:
        CornerShop(task_spec={})
    except ValidationError as exc:
        if "requires a firm or a seed" not in str(exc):
            raise
    else:
        raise AssertionError("accepted an empty task spec")
    for split in ("train", "test"):
        if [task["firm"] for task in CornerShop.list_tasks(split)] != list(range(1, 101)):
            raise AssertionError(f"{split} did not enumerate all 100 firms")
    return "requires a firm for an unseeded task; both splits list firms 1 through 100"


def probe(platform):
    if platform == "OpenReward":
        # This adapter runs from the directory containing server.py, as in its Dockerfile.
        sys.path.insert(0, str(Path.cwd()))
    entry = {"OpenEnv": openenv_firm, "Prime Verifiers": prime_firm, "OpenReward": openreward_firm}[platform]
    passed = True
    for options, expected in CASES:
        try:
            actual = entry(options)
            status = "PASS" if actual == expected else "FAIL"
            detail = f"selected {actual}"
        except Exception as exc:
            status, detail = "FAIL", f"{type(exc).__name__}: {exc}"
        print(f"{platform} {options} | expected {expected} | {detail} | {status}", flush=True)
        passed = passed and status == "PASS"
    try:
        print(f"{platform} default | {check_default(platform)} | PASS")
    except Exception as exc:
        print(f"{platform} default | {type(exc).__name__}: {exc} | FAIL")
        passed = False
    return 0 if passed else 1


def verify(platform, work, interpreter):
    folder = PLATFORMS[platform]
    project = work / "environments" / folder
    shutil.copytree(ROOT / "environments" / folder, project, ignore=shutil.ignore_patterns(
        ".venv", "__pycache__", "*.egg-info", "build", "dist", "going_concern", "firms"))
    subprocess.run(["sh", "build.sh"], cwd=project, check=True)
    venv = work / f"venv-{folder}"
    python = venv / "bin/python"
    subprocess.run([interpreter, "-m", "venv", str(venv)], check=True)
    install = ["-r", "requirements.txt"] if platform == "OpenReward" else ["."]
    subprocess.run([str(python), "-I", "-m", "pip", "install", *install], cwd=project, check=True)
    result = subprocess.run([str(python), "-I", __file__, "--probe", platform], cwd=project)
    return "PASS" if result.returncode == 0 else "FAIL"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", default=sys.executable, help="Python used to create the temporary venvs")
    parser.add_argument("--probe", choices=PLATFORMS, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.probe:
        return probe(args.probe)
    results = {}
    with tempfile.TemporaryDirectory(prefix="corner-shop-sdks-") as tmp:
        work = Path(tmp)
        for folder in ("going_concern", "firms"):
            shutil.copytree(ROOT / folder, work / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for platform in PLATFORMS:
            try:
                results[platform] = verify(platform, work, args.python)
            except (OSError, subprocess.CalledProcessError) as exc:
                results[platform] = "BLOCKED"
                for options, expected in CASES:
                    print(f"{platform} {options} | expected {expected} | no result | BLOCKED")
                print(f"{platform} setup: {exc}", flush=True)
    for platform, status in results.items():
        print(f"{platform}: {status}")
    if "FAIL" in results.values():
        return 1
    return 2 if "BLOCKED" in results.values() else 0


if __name__ == "__main__":
    sys.exit(main())
