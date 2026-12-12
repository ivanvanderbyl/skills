"""Drive one shared e2e test and pair its labelled screenshots for human review."""
import argparse
import base64
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def collect(output, targets, checkpoints):
    report = json.loads((output / "report.json").read_text())
    run = report["run"]
    require(report["schemaVersion"] == "report-1" and run["status"] == "passed"
            and run["exitCode"] == 0, "Unsupported report or unsuccessful run")
    results = [r for r in run["results"] if r["kind"] == "test" and r["selected"]]
    require(sorted(r["targetId"] for r in results) == sorted(targets),
            "Expected one executed test on each requested target")
    require(len({r["testId"] for r in results}) == 1, "Targets ran different tests")
    root = (output / "results").resolve()
    columns = {}
    for result in results:
        target = result["targetId"]
        require(result["status"] == "passed" and len(result["attempts"]) == 1,
                f"{target} skipped, failed or retried")
        attempt = result["attempts"][0]
        require(attempt["status"] == "passed", f"{target} did not pass")
        steps = [s for s in attempt["steps"] if s.get("api") == "app.screenshot"]
        require([s.get("label") for s in steps] == checkpoints,
                f"{target} did not capture the expected checkpoints in order")
        artifacts = {a["id"]: a for a in attempt["artifacts"]}
        images = []
        for step in steps:
            require(step["status"] == "passed" and len(step["artifacts"]) == 1,
                    f"{target} missing capture at {step['label']}")
            artifact = artifacts[step["artifacts"][0]]
            path = (root / artifact["path"]).resolve()
            require(path.is_relative_to(root) and artifact["kind"] == "screenshot"
                    and artifact["mediaType"] == "image/png", "Expected a local PNG screenshot")
            data = path.read_bytes()
            require(data.startswith(b"\x89PNG\r\n\x1a\n") and hashlib.sha256(data).hexdigest() == artifact["sha256"],
                    f"Invalid or altered capture at {path}")
            images.append(base64.b64encode(data).decode("ascii"))
        columns[target] = (result["platform"], images)
    return run["id"], results[0]["testId"], columns


def render(output, targets, checkpoints, fixture, revision):
    run, test, columns = collect(output, targets, checkpoints)
    order = sorted(targets, key=lambda t: columns[t][0] != "web")
    parts = ['<!doctype html><meta charset="utf-8"><title>Journey comparison</title>',
             '<style>body{font:16px system-ui}table{width:100%;table-layout:fixed}td{vertical-align:top}img{width:100%}</style>',
             f'<h1>{escape(test)}</h1><p>Review pending · {escape(fixture)} · {escape(revision)} · {escape(run)}</p>']
    for i, checkpoint in enumerate(checkpoints):
        parts.append(f'<h2>{escape(checkpoint)}</h2><table><tr>')
        for target in order:
            platform, images = columns[target]
            parts.append(f'<td><h3>{escape(target)} ({escape(platform)})</h3>'
                         f'<img alt="{escape(checkpoint)}" src="data:image/png;base64,{images[i]}"></td>')
        parts.append('</tr></table>')
    (output / "compare.html").write_text("\n".join(parts), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test", help="File or file:line selecting one shared test")
    parser.add_argument("--targets", nargs="+", required=True, help="e2e target IDs")
    parser.add_argument("--checkpoints", nargs="+", required=True, help="Ordered app.screenshot labels")
    parser.add_argument("--fixture", required=True, help="Fixture version and display profile")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--e2e", default="./node_modules/.bin/e2e")
    args = parser.parse_args()
    for group in (args.targets, args.checkpoints):
        if len(set(group)) != len(group) or not all(v.strip() for v in group):
            parser.error("Use distinct nonempty targets and checkpoint names")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    args.output.mkdir(parents=True, exist_ok=False)
    command = [args.e2e, "run", args.test, "--target", ",".join(args.targets),
               "--retries", "0", "--output", str(args.output.resolve())]
    (args.output / "request.json").write_text(json.dumps(dict(command=command, checkout=revision,
        fixture=args.fixture, checkpoints=args.checkpoints), indent=2))
    subprocess.run(command, check=True)
    if revision != subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip():
        parser.error("Checkout changed during capture")
    try:
        render(args.output, args.targets, args.checkpoints, args.fixture, revision)
    except (KeyError, ValueError, OSError, TypeError) as error:
        parser.error(f"Comparison incomplete: {error}")
    print("Review required:", args.output / "compare.html")


if __name__ == "__main__":
    main()
