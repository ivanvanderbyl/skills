"""Construct paired Amp workspaces and optionally run one fresh private thread per cell."""
import argparse
import io
import json
import os
from pathlib import Path
import random
import subprocess
import tarfile
import tempfile
import time

from checks import browser_for, controls, probe, sync_playwright
from fixtures import PROMPTS, seed

ROOT = Path(__file__).resolve().parents[2]
BASE = "3525d47ce247d76049e29e9bed9a5cac1f6066a8"
SKILLS = ("reflex-pattern", "designing-interfaces", "user-interface", "duo-pattern")
HELPER = "skills/reflex-pattern/scripts/reflex_state.py"


def command(cwd, *args):
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=60).strip()


def prepare(work, case, revision):
    work.mkdir(parents=True)
    seed(case, work)
    archive = subprocess.check_output(
        ["git", "archive", revision, *["skills/" + s for s in SKILLS]], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for entry in tar:
            if entry.isfile() and not entry.name.endswith("/field-log.md"):
                tar.extract(entry, work / ".agents", filter="data")
    helper = work / ".agents" / HELPER
    helper.write_bytes((ROOT / HELPER).read_bytes())
    command(work, "git", "init", "-q")
    command(work, "git", "add", "-f", ".")
    command(work, "git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "Seed project")
    return command(work, "git", "rev-parse", "HEAD")


def execute(folder, case, model, effort, start):
    work = folder / "project"
    sources = command(work, "amp", "skills", "list", "--json")
    (folder / "sources.json").write_text(sources)
    json.loads(sources)
    for name in SKILLS:
        if str(work / ".agents/skills" / name) not in sources:
            raise RuntimeError(f"Inspect {folder}/sources.json for missing local skill {name}")
    args = ["amp", "--visibility", "private", "--model", model, "--effort", effort,
            "--stream-json", "-x", PROMPTS[case]]
    (folder / "command.json").write_text(json.dumps(args))
    t = time.monotonic()
    with (folder / "response.jsonl").open("w") as log, (folder / "errors.log").open("w") as err:
        result = subprocess.run(args, cwd=work, stdout=log, stderr=err, timeout=1200)
    stats = {"seconds": time.monotonic() - t, "exit": result.returncode, "base": start}
    (folder / "status.txt").write_text(command(work, "git", "status", "--short", "-uall"))
    (folder / "changes.diff").write_text(command(work, "git", "diff", start))
    if case in ("composer", "resume", "chip", "resize"):
        try:
            with sync_playwright() as p:
                browser = browser_for(p)
                stats["probes"] = probe(browser, case, work, folder)
                browser.close()
        except Exception as error:
            stats["probe_error"] = str(error)
    (folder / "results.json").write_text(json.dumps(stats, indent=2))
    result.check_returncode()


def run(args, out):
    candidate = command(ROOT, "git", "rev-parse", "HEAD")
    if args.live:
        if not args.astra or not args.sol or args.astra == args.sol:
            raise SystemExit("Supply distinct --astra and --sol provider/model IDs from amp models")
        if not os.getenv("AMP_API_KEY") and "No saved accounts" in command(ROOT, "amp", "account", "list"):
            raise SystemExit("Amp sign-in required. No threads started.")
        (out / "version.txt").write_text(command(ROOT, "amp", "--version"))
    cells = [(case, model, revision) for case in PROMPTS
             for model in (args.astra or "astra", args.sol or "sol") for revision in (BASE, candidate)]
    random.Random(args.seed).shuffle(cells)
    (out / "key.json").write_text(json.dumps(cells, indent=2))
    fingerprints = {}
    for i, (case, model, revision) in enumerate(cells):
        folder = out / f"{i:02}"
        work = folder / "project"
        start = prepare(work, case, revision)
        fingerprint = command(work, "git", "ls-files", "-s", "--", ".", ":(exclude).agents")
        if fingerprints.setdefault(case, fingerprint) != fingerprint or command(work, "git", "status", "--porcelain"):
            raise RuntimeError(f"Fixture drift in {case}")
        if args.live:
            execute(folder, case, model, args.effort, start)
    if not args.live:
        for case in PROMPTS:
            (out / case).mkdir()
            seed(case, out / case)
        controls(out)
    print(len(cells), "live runs finished" if args.live else "clean workspaces checked offline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--live", type=Path, help="New private output directory outside this repository")
    parser.add_argument("--astra")
    parser.add_argument("--sol")
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    if args.live:
        destination = args.live.resolve()
        if destination.is_relative_to(ROOT):
            parser.error("Use an output directory outside this repo")
        destination.mkdir(mode=0o700)
        run(args, destination)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            run(args, Path(tmp))
