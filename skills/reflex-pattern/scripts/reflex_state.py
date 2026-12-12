#!/usr/bin/env python3
"""Keep a Reflex project's state in the project so every run resumes recorded work.

Run `next` first in every session. It reports where work stands, what each app
has or lacks, an open or interrupted run, and one next step.

Exit codes: 0 done; 1 invalid input or unreadable state; 2 refused until the step
named in the message is taken. Results are JSON on stdout; errors go to stderr.
"""

import argparse
from datetime import datetime, timezone
from fnmatch import fnmatchcase
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit


VERSION = 3
PATH_KEYS = {"status", "decisions", "runs", "evidence", "ledger", "product"}
KINDS = ("unit", "integration", "binding", "store", "journey", "visual", "motion")
RESULTS = ("passed", "failed", "blocked")
CELL_RESULTS = ("present", "missing", "different")
OUTCOMES = ("complete", "partial", "blocked", "no-change")
AUTHORITIES = ("user", "source", "vendor", "experiment", "assumption")
GEN_START = "<!-- reflex:generated:start -->"
GEN_END = "<!-- reflex:generated:end -->"
INCOMPLETE = "<!-- reflex:incomplete"
ATTENTION_LIMIT = 25
SKILL_DIR = Path(__file__).resolve().parent.parent
PLACEHOLDERS = {
    "Did": "No work recorded yet.",
    "Not done": "Not recorded yet.",
    "Next action": "Not recorded yet.",
}


class Refused(Exception):
    """The request is valid but the recorded state requires another step first."""


def now():
    return datetime.now(timezone.utc)


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo)] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return result.stdout if result.returncode == 0 else None


def local_path(repo, name):
    if not isinstance(name, str) or not name:
        raise ValueError("State paths must be nonempty repository-relative strings")
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Paths must stay inside the selected repository: " + name)
    path = (repo / relative).resolve()
    try:
        path.relative_to(repo)
    except ValueError:
        raise ValueError("Paths must stay inside the selected repository: " + name)
    return path


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def create_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content)
        return True
    except FileExistsError:
        if not path.is_file():
            raise ValueError("Expected a file at " + str(path))
        return False


# Manifest and ledger


def read_manifest(state_dir):
    manifest = state_dir / "manifest.json"
    if not manifest.is_file():
        return None
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int:
        raise ValueError("State manifest is not a versioned object; preserve it and inspect it by hand")
    return data


def load_state(repo, state_dir):
    data = read_manifest(state_dir)
    if data is None:
        raise Refused("State is not initialized. Inspect existing project records, then run: init --repo " + str(repo))
    if data["schema_version"] == 1:
        raise Refused("State uses schema 1. Run `migrate` first; it adds the ledger and product context and keeps every record.")
    if data["schema_version"] == 2:
        raise Refused("State uses schema 2. Run `migrate` first; it keeps the latest receipt for each check.")
    if data["schema_version"] != VERSION:
        raise ValueError("Unsupported state schema %s; this helper writes schema %s" % (data["schema_version"], VERSION))
    paths = data.get("paths")
    if not isinstance(paths, dict) or set(paths) != PATH_KEYS or not isinstance(data.get("targets"), dict):
        raise ValueError("Incomplete or unknown state layout; inspect the manifest before changing it")
    resolved = resolve_paths(repo, paths)
    return data, resolved, read_ledger(resolved)


def read_ledger(paths):
    path = paths["ledger"]
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema_version": VERSION, "items": []}


def resolve_paths(repo, names):
    paths = {key: local_path(repo, value) for key, value in names.items()}
    values = list(paths.values())
    for index, path in enumerate(values):
        for other in values[index + 1:]:
            if path == other or (path in other.parents and path.suffix) or (other in path.parents and other.suffix):
                raise ValueError("State document paths must not overlap")
    return paths


def skill_copy():
    """A digest of this skill's files, so a run can tell that another copy wrote the state."""
    digest = hashlib.sha256()
    for path in sorted(SKILL_DIR.rglob("*")):
        parts = path.relative_to(SKILL_DIR).parts
        if path.is_file() and path.name != "field-log.md" and "__pycache__" not in parts and not any(part.startswith(".") for part in parts):
            digest.update("/".join(parts).encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return {"digest": digest.hexdigest()[:16], "recorded": now().strftime("%Y-%m-%d")}


def unreadable_decisions(path):
    """Decision headings that `decide` and `next` cannot count, such as `## D1 · Title`."""
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return [line for line in re.findall(r"(?m)^## D-?\d+\b.*$", text) if not re.match(r"## D-\d+ · ", line)]


def refuse_unreadable_decisions(path, command):
    headings = unreadable_decisions(path)
    if headings:
        raise Refused(
            "%s cannot count these decision headings, so it would reuse their numbers: %s. "
            "Rename each to `## D-NNN · Title`, keeping their order (D1 becomes D-001), update references to the old names, "
            "and add a line to the file that maps each old name to its new one. Then run `%s` again."
            % (command, "; ".join(headings), command)
        )


def save_ledger(paths, ledger):
    def fields(data, depth, encode):
        pad = "  " * depth
        return "{\n" + ",\n".join(
            pad + json.dumps(key, ensure_ascii=False) + ": " + encode(key, value)
            for key, value in data.items()
        ) + "\n" + pad[:-2] + "}"

    def item_field(key, value):
        if key == "receipts":
            # A leading comma adds a receipt without editing the previous line.
            lines = [json.dumps(receipt, ensure_ascii=False) for receipt in value]
            return "[\n" + ("        " + "\n      , ".join(lines) + "\n" if lines else "") + "      ]"
        return json.dumps(value, indent=None if key in ("require", "resume") else 2, ensure_ascii=False).replace("\n", "\n      ")

    def ledger_field(key, value):
        if key == "items" and value:
            return "[\n" + ",\n".join("    " + fields(item, 3, item_field) for item in value) + "\n  ]"
        return json.dumps(value, indent=2, ensure_ascii=False).replace("\n", "\n  ")

    write_atomic(paths["ledger"], fields(ledger, 1, ledger_field) + "\n")


def default_paths(prefix, status_doc=None, decisions_doc=None):
    return {
        "status": status_doc or prefix + "/status.md",
        "decisions": decisions_doc or prefix + "/decisions.md",
        "runs": prefix + "/runs",
        "evidence": prefix + "/evidence",
        "ledger": prefix + "/ledger.json",
        "product": prefix + "/product.md",
    }


STATUS_TEMPLATE = (
    "# Reflex project status\n\n"
    "Read the product context first. The block below is generated from the ledger and run records; "
    "change it through reflex_state.py. Text outside the block is preserved.\n\n"
    + GEN_START + "\n" + GEN_END + "\n\n"
    "## Notes\n\nBlockers, context and limits that the ledger cannot express.\n"
)
DECISIONS_TEMPLATE = (
    "# Reflex decisions\n\n"
    "Append-only. Add entries with `reflex_state.py decide`; correct an entry by superseding it.\n"
)
PRODUCT_TEMPLATE = (
    "# Product context\n\n"
    + INCOMPLETE + ": replace each prompt with the project's facts, then delete this line -->\n\n"
    "## Product\n\nWhat the app is for and who uses it, in two or three sentences.\n\n"
    "## Platforms and business core\n\nMark web, iOS and Android selected or deferred. Include minimum versions, constraints and decision IDs. "
    "Choose Crux-inspired Rust or Foundation-free Swift, with Wasm for web. Record the bindings.\n\n"
    "## Page maps\n\nFor each page record or link the shell, navigation, page, detail and transient hierarchy. "
    "Map each node by selected host and supported size. Include thresholds, safe areas, input, Back, focus and resize behaviour.\n\n"
    "## Default control styling\n\nMatch web and Android. List iOS controls using native Liquid Glass or system fallback. "
    "Exclude only mapped material and system geometry. Preserve actions, labels and states.\n\n"
    "## Vocabulary and copy\n\nThe product's names for its things and actions. Where user-visible strings are defined and how each target reads them.\n\n"
    "## Shared identifiers and design tokens\n\nWhere accessibility identifiers, colours, type and spacing are defined, and how each target consumes them.\n\n"
    "## Accepted differences\n\nDifferences between targets that the user accepted, each with its decision ID.\n"
)


def create_records(repo, state_dir, data):
    paths = resolve_paths(repo, data["paths"])
    created = []
    state_dir.mkdir(parents=True, exist_ok=True)
    for key, content in [
        ("status", STATUS_TEMPLATE),
        ("decisions", DECISIONS_TEMPLATE),
        ("product", PRODUCT_TEMPLATE),
        ("ledger", json.dumps({"schema_version": VERSION, "items": []}, indent=2) + "\n"),
    ]:
        if create_text(paths[key], content):
            created.append(paths[key].relative_to(repo).as_posix())
    for key in ("runs", "evidence"):
        if paths[key].exists() and not paths[key].is_dir():
            raise ValueError("Expected a directory at " + str(paths[key]))
    paths["runs"].mkdir(parents=True, exist_ok=True)
    return paths, created


def command_init(repo, state_dir, args):
    existing = read_manifest(state_dir)
    prefix = state_dir.relative_to(repo).as_posix()
    if existing and existing["schema_version"] == 1:
        raise Refused("State uses schema 1. Run `migrate`; it keeps every existing record.")
    if existing:
        data = load_state(repo, state_dir)[0]
        for key, override in [("status", args.status_doc), ("decisions", args.decisions_doc)]:
            if override and override != data["paths"][key]:
                raise ValueError("The manifest already owns " + key + "; reconcile its mapping deliberately")
    else:
        data = {"schema_version": VERSION, "paths": default_paths(prefix, args.status_doc, args.decisions_doc), "targets": {}}
    data["skill"] = skill_copy()
    paths, created = create_records(repo, state_dir, data)
    if not (state_dir / "manifest.json").is_file():
        created.append((state_dir / "manifest.json").relative_to(repo).as_posix())
    write_atomic(state_dir / "manifest.json", json.dumps(data, indent=2) + "\n")
    render_status(repo, state_dir, data, paths, load_state(repo, state_dir)[2])
    return {"created": created, "preserved_existing_files": True, "skill_copy": data["skill"], "next": "Record platform selection, core and page maps in product.md. Declare the core and selected hosts with `target`, then run `next`."}


def command_migrate(repo, state_dir, args):
    existing = read_manifest(state_dir)
    if existing is None:
        raise Refused("Nothing to migrate. Run `init`.")
    if existing["schema_version"] == VERSION:
        return {"migrated": False, "reason": "State already uses schema %s." % VERSION}
    if existing["schema_version"] == 2:
        if set(existing.get("paths", {})) != PATH_KEYS or not isinstance(existing.get("targets"), dict):
            raise ValueError("Only an intact schema 2 manifest can be migrated; inspect this one by hand")
        paths = resolve_paths(repo, existing["paths"])
        ledger = read_ledger(paths)
        removed = 0
        for item in ledger["items"]:
            receipts, item["receipts"] = item.get("receipts", []), []
            for receipt in receipts:
                save_receipt(item, receipt)
            removed += len(receipts) - len(item["receipts"])
        ledger["schema_version"] = existing["schema_version"] = VERSION
        existing["skill"] = skill_copy()
        save_ledger(paths, ledger)
        write_atomic(state_dir / "manifest.json", json.dumps(existing, indent=2) + "\n")
        render_status(repo, state_dir, existing, paths, ledger)
        return {"migrated": True, "superseded_receipts_removed": removed,
                "next": "Run `next` to see the latest checks and app parity."}
    if existing["schema_version"] != 1 or set(existing.get("paths", {})) != {"status", "decisions", "runs", "evidence"}:
        raise ValueError("Only an intact schema 1 or 2 manifest can be migrated; inspect this one by hand")
    refuse_unreadable_decisions(local_path(repo, existing["paths"]["decisions"]), "migrate")
    prefix = state_dir.relative_to(repo).as_posix()
    data = {"schema_version": VERSION, "paths": dict(default_paths(prefix), **existing["paths"]), "targets": {}, "skill": skill_copy()}
    paths, created = create_records(repo, state_dir, data)
    write_atomic(state_dir / "manifest.json", json.dumps(data, indent=2) + "\n")
    render_status(repo, state_dir, data, paths, {"schema_version": VERSION, "items": []})
    return {
        "migrated": True,
        "created": created,
        "kept": "Status notes, decisions, run records and evidence are unchanged.",
        "next": "Declare targets with `target`, then re-enter each tracked work item from the old status table with `item`. Earlier results stay in their run records; record a receipt only after rerunning the check.",
    }


# Source tree, digests and check states


class Tree:
    """The project's files outside the state directory, hashed on demand."""

    def __init__(self, repo, state_dir):
        self.repo = repo
        prefix = state_dir.relative_to(repo).as_posix() + "/"
        listed = git(repo, "ls-files", "-co", "--exclude-standard", "-z")
        if listed is not None:
            names = [name for name in listed.decode("utf-8", "surrogateescape").split("\0") if name]
        else:
            names = [path.relative_to(repo).as_posix() for path in repo.rglob("*") if path.is_file() and ".git" not in path.parts]
        self.files = sorted(set(name for name in names if not name.startswith(prefix)))
        self.hashes = {}

    def match(self, patterns):
        return [name for name in self.files if any(fnmatchcase(name, pattern) for pattern in patterns)]

    def file_hash(self, name):
        if name not in self.hashes:
            path = self.repo / name
            self.hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"
        return self.hashes[name]

    def digest(self, patterns, extra):
        names = self.match(patterns)
        summary = hashlib.sha256()
        for name in names:
            summary.update((name + "\0" + self.file_hash(name) + "\n").encode("utf-8", "surrogateescape"))
        summary.update(json.dumps(extra, sort_keys=True).encode("utf-8"))
        return summary.hexdigest(), len(names)

    def mentions(self, patterns, needle):
        encoded = needle.encode("utf-8")
        for name in self.match(patterns):
            path = self.repo / name
            if path.is_file() and path.stat().st_size <= 1_000_000 and encoded in path.read_bytes():
                return True
        return False


def normalize_patterns(values):
    patterns = []
    for value in values:
        if not value or value.startswith("/") or ".." in Path(value).parts:
            raise ValueError("Input patterns are repository-relative globs such as platforms/apple/**: " + repr(value))
        patterns.append(value + "*" if value.endswith("/") else value)
    return patterns


def parse_check(manifest, key):
    target, _, kind = key.partition(":")
    if target not in manifest["targets"]:
        raise Refused("Unknown target %r. Declared targets: %s. Declare it with `target --name %s --inputs <glob>`." % (target, ", ".join(manifest["targets"]) or "none", target))
    if kind not in KINDS:
        raise ValueError("Check is <target>:<kind>, with kind one of: " + ", ".join(KINDS))
    return target, kind


def check_patterns(manifest, item, target):
    targets = manifest["targets"]
    patterns = list(targets[target]["inputs"])
    if target != "core" and "core" in targets:
        patterns += targets["core"]["inputs"]
    return patterns + item.get("inputs", [])


def comparison(key):
    return key.partition(":")[2] in ("visual", "motion")


def ui_item(item):
    return bool(item.get("ui") or item.get("motion") or item.get("ui_ids") or item.get("review_spec")
                or any(comparison(key) for key in item.get("require", [])))


def check_digest(tree, manifest, item, target, key):
    extra = {"acceptance": item["acceptance"], "ui_ids": item.get("ui_ids", [])}
    if comparison(key):
        extra["inventory"] = item.get("behaviours", [])
        spec = item.get("review_spec")
        if spec:
            extra["review_spec"] = [spec, tree.file_hash(spec)]
    # Leave existing digests unchanged until a host returns to scope.
    if restored := manifest["targets"][target].get("restored_at"):
        extra["restored_at"] = restored
    return tree.digest(check_patterns(manifest, item, target), extra)


def app_journey(key):
    target, _, kind = key.partition(":")
    return target != "core" and kind == "journey"


def required_checks(manifest, item):
    targets = manifest["targets"]
    keys = (["core:unit"] if "core" in targets else []) + [name + ":journey" for name in targets if name != "core"]
    if ui_item(item):
        for name in targets:
            if name != "core":
                keys.append(name + ":visual")
                if item.get("motion"):
                    keys.append(name + ":motion")
    for key in item.get("require", []):
        if key not in keys and key.partition(":")[0] in targets:
            keys.append(key)
    return [key for key in keys if key not in item.get("waived", {}) and not (item.get("behaviours") and app_journey(key))]


def receipt_key(receipt):
    return receipt["check"], receipt.get("behaviour")


def save_receipt(item, receipt):
    receipts = item["receipts"]
    for index, previous in enumerate(receipts):
        if receipt_key(previous) == receipt_key(receipt):
            # Keep the slice gate's prior-proof bit, not the earlier result.
            if receipt["result"] != "passed" and (previous["result"] == "passed" or previous.get("previously_passed")):
                receipt["previously_passed"] = True
            receipts[index] = receipt
            return
    receipts.append(receipt)


def evidence_file(receipt):
    evidence = receipt.get("evidence")
    return evidence if evidence and not evidence.startswith(("http://", "https://")) else None


def evidence_problem(path, recorded_hash):
    if not path.is_file():
        return "Evidence file is missing: "
    if hashlib.sha256(path.read_bytes()).hexdigest() != recorded_hash:
        return "Evidence file changed after it was recorded: "
    return None


def review_problem(receipt):
    for field in ("reviewer", "implementer", "revision", "evidence"):
        if not (receipt.get(field) or "").strip():
            return "A comparison needs --" + field
    if receipt["reviewer"].strip().casefold() == receipt["implementer"].strip().casefold():
        return "The reviewer must be independent of the implementer."
    if receipt["revision"] != receipt["head"] or receipt["dirty"]:
        return "Review the clean integration commit and supply its full SHA with --revision."
    if receipt.get("skipped"):
        return "A comparison cannot pass with skipped checks."
    if not evidence_file(receipt) and (any(c.isspace() for c in receipt["evidence"]) or not urlsplit(receipt["evidence"]).hostname):
        return "Supply a durable evidence URL or a capture in the repository."


def check_state(repo, tree, manifest, item, key, receipt, decisions):
    if receipt is None:
        return {"state": "not-run"}
    detail = {"run": receipt["run_id"], "at": receipt["at"]}
    if receipt["result"] == "different":
        if not valid_exception(decisions, receipt["decision"], item, key, receipt.get("behaviour")):
            return dict(detail, state="stale", why="Review decision " + receipt["decision"] + " is no longer valid.")
        return dict(detail, state="different", decision=receipt["decision"])
    if receipt["result"] != "passed":
        return dict(detail, state=receipt["result"], why=receipt.get("note") or receipt.get("command"))
    if comparison(key) and (problem := review_problem(receipt)):
        return dict(detail, state="stale", why=problem)
    if check_digest(tree, manifest, item, key.partition(":")[0], key)[0] != receipt["input_digest"]:
        return dict(detail, state="stale", why="Inputs, acceptance or review inventory changed since the pass recorded at " + str(receipt.get("head"))[:12])
    evidence = evidence_file(receipt)
    if evidence and (problem := evidence_problem(repo / evidence, receipt.get("evidence_sha256"))):
        return dict(detail, state="stale", why=problem + evidence)
    return dict(detail, state="passed")


def ever_proven(manifest, item):
    if item.get("proven_before_behaviours"):
        return True
    required = [(key, None) for key in required_checks(manifest, item)]
    required += [(name + ":journey", behaviour["id"]) for name in manifest["targets"]
                 if name != "core" and name + ":journey" not in item.get("waived", {})
                 for behaviour in item.get("behaviours", [])]
    proven = {receipt_key(receipt) for receipt in item.get("receipts", [])
              if receipt["result"] in ("passed", "different") or receipt.get("previously_passed")}
    return bool(required) and all(key in proven for key in required)


def live_items(ledger):
    return [item for item in ledger["items"] if item["state"] != "dropped"]


# Decisions and run records


def read_decisions(paths):
    text = paths["decisions"].read_text(encoding="utf-8") if paths["decisions"].is_file() else ""
    decisions = []
    for block in re.split(r"(?m)^(?=## D-\d+ )", text):
        heading = re.match(r"## (D-\d+) · (.*)", block)
        if not heading:
            continue
        fields = dict(re.findall(r"(?m)^- (Authority|Supersedes|Confirms|Scope): (.*)$", block))
        decisions.append({"id": heading.group(1), "title": heading.group(2).strip(), "fields": fields})
    by_id = {decision["id"]: decision for decision in decisions}
    for decision in decisions:
        decision["status"] = "assumed" if decision["fields"].get("Authority", "").startswith("assumption") else "accepted"
    # Supersession is permanent. Replacing a replacement never revives an older decision.
    for decision in decisions:
        superseded = decision["fields"].get("Supersedes")
        if superseded in by_id:
            by_id[superseded]["status"] = "superseded"
    for decision in reversed(decisions):
        if decision["status"] == "superseded":
            continue
        confirmed = decision["fields"].get("Confirms")
        if confirmed in by_id and decision["status"] == "accepted" and by_id[confirmed]["status"] == "assumed":
            by_id[confirmed]["status"] = "accepted"
    return decisions


def valid_exception(decisions, decision_id, item, key, behaviour=None):
    decision = decisions.get(decision_id)
    if not decision or decision["status"] != "accepted":
        return False
    if not ui_item(item) and not app_journey(key) and not comparison(key):
        return True
    scope = " ".join(filter(None, (item["id"], key, behaviour)))
    for candidate in decisions.values():
        fields = candidate["fields"]
        if candidate["id"] != decision_id and fields.get("Confirms") != decision_id:
            continue
        authority = fields.get("Authority", "")
        if candidate["status"] != "accepted" or not authority.startswith("user:") or not authority[5:].strip():
            continue
        recorded = fields.get("Scope", decision["fields"].get("Scope"))
        if recorded == scope or (not recorded and not ui_item(item)):
            return True
    return False


def require_exception(paths, decision_id, item, key, behaviour=None):
    decisions = {d["id"]: d for d in read_decisions(paths)}
    if not valid_exception(decisions, decision_id, item, key, behaviour):
        scope = " ".join(filter(None, (item["id"], key, behaviour)))
        raise Refused('Cite a current user decision with --scope "' + scope + '".')


def accepted_decision(paths, decision_id, purpose):
    for decision in read_decisions(paths):
        if decision["id"] == decision_id:
            if decision["status"] != "accepted":
                raise Refused("%s is %s. %s needs a decision the user or a cited source settled. Confirm it with `decide --confirms %s --authority user --authority-ref \"<the user's words>\"`." % (decision_id, decision["status"], purpose, decision_id))
            return decision
    raise Refused("%s is not in the decisions record. Record it with `decide` first." % decision_id)


def section(text, heading):
    match = re.search(r"(?ms)^## " + re.escape(heading) + r"\n(.*?)(?=^## |\Z)", text)
    return match.group(1).strip() if match else ""


def read_runs(repo, paths):
    runs = []
    for path in sorted(paths["runs"].glob("*.md")) if paths["runs"].is_dir() else []:
        text = path.read_text(encoding="utf-8")
        status = re.search(r"(?m)^Run status: (\S+)", text)
        runs.append({
            "id": path.stem,
            "record": path.relative_to(repo).as_posix(),
            "status": status.group(1) if status else "unknown",
            "next_action": section(text, "Next action"),
            "not_done": section(text, "Not done"),
        })
    return runs


def open_run(repo, paths, run_id=None):
    runs = [run for run in read_runs(repo, paths) if run["status"] == "in_progress"]
    if run_id:
        runs = [run for run in runs if run["id"] == run_id]
    if len(runs) != 1:
        raise Refused(("No open run." if not runs else "Several runs are open; pass --run.") + " Open one with `start`, or see `next`.")
    return runs[0]


def source_context(repo, state_dir):
    excluded = ":(exclude)" + state_dir.relative_to(repo).as_posix()
    head = git(repo, "rev-parse", "HEAD")
    branch = git(repo, "symbolic-ref", "--short", "HEAD")
    dirty = git(repo, "status", "--porcelain", "--untracked-files=normal", "--", ".", excluded)
    return {
        "head": head.decode().strip() if head else None,
        "branch": branch.decode().strip() if branch else None,
        "dirty_paths": dirty.decode().splitlines()[:40] if dirty else [],
    }


# The computed view


def assess(repo, state_dir, manifest, paths, ledger):
    tree = Tree(repo, state_dir)
    targets = manifest["targets"]
    attention, matrix = [], []
    decisions = {d["id"]: d for d in read_decisions(paths)}
    for stored in live_items(ledger):
        # Ignore revoked waivers without rewriting history. The underlying check is due again.
        item = dict(stored, waived={key: decision for key, decision in stored.get("waived", {}).items()
                                   if valid_exception(decisions, decision, stored, key)})
        row = {"id": item["id"], "title": item["title"], "state": item["state"], "resume": item.get("resume"), "checks": {}, "apps": {}}
        receipts = {receipt_key(receipt): receipt for receipt in item.get("receipts", [])}
        required = required_checks(manifest, item)
        # Compare against the most recently reviewed build. Keep earlier hosts open
        # until independently rechecked, even if the edit was in another host.
        reviews = [receipts[(key, None)] for key in required
                   if comparison(key) and (key, None) in receipts and receipts[(key, None)].get("revision")]
        revision = max(reviews, key=lambda review: review["at"])["revision"] if reviews else None
        for key in required:
            receipt = receipts.get((key, None))
            state = check_state(repo, tree, manifest, item, key, receipt, decisions)
            if comparison(key) and state["state"] == "passed" and receipt["revision"] != revision:
                state = {"state": "stale", "why": "Repeat comparison on integration revision " + revision}
            row["checks"][key] = state["state"]
            if state["state"] not in ("passed", "different") and item["state"] == "active":
                attention.append(dict(state, item=item["id"], check=key))
        for key, decision in item.get("waived", {}).items():
            if key.partition(":")[0] in targets:
                row["checks"][key] = "waived (%s)" % decision
        complete = [value in ("passed", "different") or value.startswith("waived") for value in row["checks"].values()]
        named = item.get("behaviours", [])
        cell_behaviours = named or [{"id": "acceptance", "text": item["acceptance"]}]
        for name in targets:
            if name == "core":
                continue
            key = name + ":journey"
            waiver = item.get("waived", {}).get(key)
            cells = row["apps"][name] = []
            for behaviour in cell_behaviours:
                state = check_state(repo, tree, manifest, item, key, receipts.get((key, behaviour["id"] if named else None)), decisions)
                label = {"passed": "present", "not-run": "not-checked"}.get(state["state"], state["state"])
                cells.append(dict(behaviour, state=label, **{field: state[field] for field in ("why", "decision") if state.get(field)}))
                if named and not waiver:
                    satisfied = label in ("present", "different")
                    complete.append(satisfied)
                    if not satisfied and item["state"] == "active":
                        attention.append(dict(state, state=label, item=item["id"], check=key, behaviour=behaviour["id"]))
        if item["state"] == "active":
            for identifier in item.get("ui_ids", []):
                for name in targets:
                    if name != "core" and (name + ":journey") not in item.get("waived", {}) and not tree.mentions(check_patterns(manifest, item, name), identifier):
                        complete.append(False)
                        attention.append({"state": "identifier-missing", "item": item["id"], "check": name + ":journey", "why": "Shared identifier %r appears in neither the %s sources nor the core sources" % (identifier, name)})
        if item["state"] == "active" and complete and all(complete):
            row["state"] = "verified"
        matrix.append(row)
    order = {"failed": 0, "blocked": 1, "identifier-missing": 2, "stale": 3, "missing": 4, "not-run": 5, "not-checked": 5}
    attention.sort(key=lambda entry: (order[entry["state"]], entry["item"], entry["check"]))
    runs = read_runs(repo, paths)
    closed = [run for run in runs if run["status"] in OUTCOMES]
    opened = [run for run in runs if run["status"] == "in_progress"]
    interrupted = [run["id"] for run in runs if run["status"] == "interrupted" and (not closed or run["id"] > closed[-1]["id"])]
    assumed = [decision for decision in decisions.values() if decision["status"] == "assumed"]
    product = paths["product"].read_text(encoding="utf-8") if paths["product"].is_file() else INCOMPLETE
    script = "python3 " + str(Path(__file__).resolve()) + " %s --repo " + str(repo)
    items = live_items(ledger)
    planned = [item for item in items if item["state"] == "planned"]
    if not [name for name in targets if name != "core"]:
        phase, reason = "setup", "No app target is declared."
        step = "Record platform selection, core and page maps in product.md. Declare the core and selected hosts with their source globs, for example: " + script % "target" + " --name ios --inputs 'platforms/apple/**'"
    elif not items:
        phase, reason = "inventory", "The ledger has no work items."
        step = "Record the first observable journey as an item, then activate it: " + script % "item" + " --title <title> --acceptance <observable result> --state active"
    else:
        phase = "slice" if not any(ever_proven(manifest, item) for item in items) else ("expand" if attention or planned else "maintain")
        reason = {
            "slice": "No item has passed every required check on every target yet. Prove one before starting another.",
            "expand": "A vertical slice is proven. Work through the remaining checks and planned items.",
            "maintain": "Every active item passes its required checks against the current inputs.",
        }[phase]
        if attention:
            first = attention[0]
            step = {
                "failed": "Repair the failing check before other work: ",
                "blocked": "Resolve the blocker or record why it still blocks: ",
                "identifier-missing": "Add the shared identifier to that target, or correct the item's --ui-id list: ",
                "stale": "Rerun the check against the current inputs and record a new receipt: ",
                "not-run": "Implement and run the check, then record its receipt: ",
                "missing": "Implement the missing behaviour, then verify it: ",
                "not-checked": "Check whether the app has the behaviour, then record the result: ",
            }[first["state"]] + result_label(first["item"], first["check"], first.get("behaviour")) + ((" (" + first["why"] + ")") if first.get("why") else "")
        elif planned:
            step = "Activate the next planned item: " + script % "item" + " --id " + planned[0]["id"] + " --state active"
        else:
            step = "No open work is recorded. Add the user's next request as an item before changing code."
    return {
        "schema_version": VERSION,
        "phase": phase,
        "reason": reason,
        "do": step,
        "open_runs": [{"id": run["id"], "record": run["record"]} for run in opened],
        "last_handoff": ({"run": closed[-1]["id"], "outcome": closed[-1]["status"], "record": closed[-1]["record"], "not_done": closed[-1]["not_done"], "next_action": closed[-1]["next_action"]} if closed else None),
        "interrupted_since_handoff": interrupted,
        "attention": attention[:ATTENTION_LIMIT],
        "attention_total": len(attention),
        "assumed_decisions": [decision["id"] + " · " + decision["title"] for decision in assumed],
        "product_context_incomplete": INCOMPLETE in product,
        "matrix": matrix,
        "read": [manifest["paths"]["product"], manifest["paths"]["status"]] + ([closed[-1]["record"]] if closed else []) + [manifest["paths"]["decisions"]],
        "targets": {name: target["inputs"] for name, target in targets.items()},
        "deferred_targets": manifest.get("deferred_targets", {}),
        "source_now": source_context(repo, state_dir),
    }


def result_label(item, check, behaviour):
    return item + " " + check + (" " + behaviour if behaviour else "")


def render_status(repo, state_dir, manifest, paths, ledger):
    view = assess(repo, state_dir, manifest, paths, ledger)
    columns = []
    for row in view["matrix"]:
        columns += [key for key in row["checks"] if key not in columns]
    lines = ["Phase: %s. %s" % (view["phase"], view["reason"]), ""]
    for name, record in view["deferred_targets"].items():
        lines.append("Deferred target: %s (%s)" % (name, record["decision"]))
    if view["deferred_targets"]:
        lines.append("")
    if columns:
        lines += ["| Item | State | " + " | ".join(columns) + " |", "| --- | --- |" + " --- |" * len(columns)]
        for row in view["matrix"]:
            lines.append("| %s %s | %s | %s |" % (row["id"], row["title"].replace("|", "/"), row["state"], " | ".join(row["checks"].get(key, "n/a") for key in columns)))
        lines.append("")
    for row in view["matrix"]:
        lines += ["### %s %s (%s)" % (row["id"], row["title"], row["state"]), ""]
        if note := row["resume"]:
            for key, label in (("status", "Where it stands"), ("next", "Next step"), ("blocker", "Blocker")):
                if note.get(key):
                    lines.append("- %s: %s" % (label, " ".join(note[key].splitlines())))
        else:
            lines.append("- No resume note recorded.")
        for app, cells in row["apps"].items():
            lines.append("- **%s**" % app)
            for cell in cells:
                detail = cell.get("decision") or cell.get("why")
                lines.append("  - %s · %s — %s%s" % (cell["id"], cell["text"].replace("\n", " "), cell["state"],
                                                     " (%s)" % " ".join(detail.splitlines()) if detail else ""))
        lines.append("")
    handoff = view["last_handoff"]
    if handoff:
        lines += ["Last closed run: %s (%s). Its next action: %s" % (handoff["run"], handoff["outcome"], handoff["next_action"].replace("\n", " ")), ""]
    if view["open_runs"]:
        lines += ["Open run: " + ", ".join(run["id"] for run in view["open_runs"]), ""]
    if view["interrupted_since_handoff"]:
        lines += ["Interrupted since then, outcome unrecorded: " + ", ".join(view["interrupted_since_handoff"]), ""]
    if view["assumed_decisions"]:
        lines += ["Assumptions awaiting the user: " + "; ".join(view["assumed_decisions"]), ""]
    block = GEN_START + "\n" + "\n".join(lines).rstrip() + "\n" + GEN_END
    text = paths["status"].read_text(encoding="utf-8") if paths["status"].is_file() else STATUS_TEMPLATE
    if GEN_START in text and GEN_END in text:
        text = text[:text.index(GEN_START)] + block + text[text.index(GEN_END) + len(GEN_END):]
    else:
        text = text.rstrip("\n") + "\n\n" + block + "\n"
    if not paths["status"].is_file() or paths["status"].read_text(encoding="utf-8") != text:
        write_atomic(paths["status"], text)
    return view


# Commands that change state


def command_target(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    if not re.fullmatch(r"[a-z][a-z0-9-]*", args.name):
        raise ValueError("Target names are lowercase, such as core, ios, android or web")
    patterns = normalize_patterns(args.inputs)
    matched = len(Tree(repo, state_dir).match(patterns))
    existed = args.name in manifest["targets"]
    target = manifest["targets"].setdefault(args.name, {})
    target["inputs"] = patterns
    if manifest.get("deferred_targets", {}).pop(args.name, None):
        target["restored_at"] = now().isoformat()
    write_atomic(state_dir / "manifest.json", json.dumps(manifest, indent=2) + "\n")
    render_status(repo, state_dir, manifest, paths, ledger)
    return {
        "target": args.name,
        "inputs": patterns,
        "files_matched_now": matched,
        "effect": ("Changed inputs make this target's earlier passes stale." if existed else "Every live item now requires %s." % (args.name + (":unit" if args.name == "core" else ":journey"))),
    }


def command_defer_target(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    targets = manifest["targets"]
    if args.name == "core" or args.name not in targets:
        raise Refused("Only a selected app target can be deferred.")
    if len(set(targets) - {"core"}) <= 1:
        raise Refused("Keep at least one app selected. Add its replacement first.")
    decision = accepted_decision(paths, args.decision, "Deferring a platform")
    if not decision["fields"].get("Authority", "").startswith("user:"):
        raise Refused("Deferring a platform needs a user decision. Cite the user's decision ID.")
    record = {"inputs": targets.pop(args.name)["inputs"], "decision": args.decision}
    manifest.setdefault("deferred_targets", {})[args.name] = record
    write_atomic(state_dir / "manifest.json", json.dumps(manifest, indent=2) + "\n")
    render_status(repo, state_dir, manifest, paths, ledger)
    return {"deferred": args.name, **record}


def command_item(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    if args.id:
        matches = [item for item in ledger["items"] if item["id"] == args.id]
        if not matches:
            raise ValueError("No item " + args.id)
        item = matches[0]
    else:
        if not args.title or not args.acceptance:
            raise ValueError("A new item needs --title and --acceptance (the observable result that proves it)")
        item = {"id": "F-%03d" % (len(ledger["items"]) + 1), "title": "", "acceptance": "", "state": "planned", "ui_ids": [], "require": [], "inputs": [], "waived": {}, "receipts": []}
        ledger["items"].append(item)
    if args.behaviour and not item.get("behaviours") and ever_proven(manifest, item):
        item["proven_before_behaviours"] = True
    if args.ui or args.motion or args.review_spec:
        item["ui"] = True
    if args.motion:
        item["motion"] = True
    if args.review_spec:
        spec = local_path(repo, args.review_spec)
        if not spec.is_file():
            raise Refused("Write the review checklist before registering --review-spec.")
        item["review_spec"] = spec.relative_to(repo).as_posix()
    for field, value in [("title", args.title), ("acceptance", args.acceptance)]:
        if value:
            item[field] = value.strip()
    for field, values in [("ui_ids", args.ui_id), ("inputs", normalize_patterns(args.inputs or []))]:
        item[field] += [value for value in values or [] if value not in item[field]]
    for key in args.require or []:
        parse_check(manifest, key)
        if key not in item["require"]:
            item["require"].append(key)
    if args.behaviour:
        if not item.get("behaviours"):
            # The acceptance-only cells no longer exist once the item has its own rows.
            item["receipts"] = [receipt for receipt in item["receipts"] if not app_journey(receipt["check"])]
        behaviours = item.setdefault("behaviours", [])
        for text in args.behaviour:
            if not text.strip() or len(text.splitlines()) != 1:
                raise ValueError("A behaviour must be one nonempty line")
            if not any(behaviour["text"] == text.strip() for behaviour in behaviours):
                behaviours.append({"id": "B-%03d" % (len(behaviours) + 1), "text": text.strip()})
    if args.state and args.state != item["state"]:
        if args.state == "dropped":
            if not args.decision:
                raise Refused("Dropping an item changes product scope. Pass --decision with an accepted decision ID.")
            accepted_decision(paths, args.decision, "Dropping an item")
            item["dropped_by"] = args.decision
        if args.state == "active":
            others = [other for other in live_items(ledger) if other["state"] == "active" and other is not item]
            if others and not any(ever_proven(manifest, other) for other in ledger["items"]):
                if not args.bypass_reason:
                    raise Refused("%s is active and no item has passed every required check on every target. Prove that slice first, or pass --bypass-reason to record why a second item must start now." % others[0]["id"])
                item.setdefault("bypasses", []).append({"rule": "one active item until a slice is proven", "reason": args.bypass_reason, "at": now().isoformat()})
        item["state"] = args.state
    save_ledger(paths, ledger)
    render_status(repo, state_dir, manifest, paths, ledger)
    return {"item": {key: item[key] for key in ("id", "title", "acceptance", "state", "ui_ids", "require", "inputs")},
            "behaviours": item.get("behaviours", [{"id": "acceptance", "text": item["acceptance"]}]),
            "required_checks": required_checks(manifest, item)}


def command_resume_note(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    item = next((item for item in live_items(ledger) if item["id"] == args.item), None)
    if item is None:
        raise ValueError("No live item " + args.item)
    if not args.status.strip() or not args.next.strip():
        raise ValueError("A resume note needs a nonempty --status and --next")
    item["resume"] = {"status": args.status.strip(), "next": args.next.strip()}
    if args.blocker and args.blocker.strip():
        item["resume"]["blocker"] = args.blocker.strip()
    save_ledger(paths, ledger)
    render_status(repo, state_dir, manifest, paths, ledger)
    return {"item": args.item, "resume": item["resume"]}


def command_receipt(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    target, _ = parse_check(manifest, args.check)
    run = open_run(repo, paths, args.run)
    items = [item for item in ledger["items"] if item["id"] in args.item]
    if len(items) != len(set(args.item)):
        raise ValueError("Unknown item among: " + ", ".join(args.item))
    journey = app_journey(args.check)
    if not journey and (args.behaviour or args.result in CELL_RESULTS):
        raise ValueError("Behaviour results need an app journey check, such as ios:journey")
    if args.behaviour and len(items) != 1:
        raise ValueError("Record named behaviours for one item at a time; behaviour IDs are local to the item")
    for item in items:
        named = {behaviour["id"] for behaviour in item.get("behaviours", [])}
        if journey and named and not args.behaviour:
            raise Refused("%s has named behaviours. Pass --behaviour for each behaviour the journey covered." % item["id"])
        if set(args.behaviour or []) - named:
            raise ValueError("Unknown behaviour for " + item["id"] + "; list its IDs with `next` or `item --id " + item["id"] + "`")
    if args.result == "different":
        if not args.decision:
            raise Refused("A different behaviour needs --decision with an accepted decision ID.")
        for item in items:
            for behaviour in args.behaviour or [None]:
                require_exception(paths, args.decision, item, args.check, behaviour)
    evidence_hash = None
    if args.evidence and not args.evidence.startswith(("http://", "https://")):
        evidence_path = local_path(repo, args.evidence)
        if not evidence_path.is_file():
            raise Refused("Evidence file does not exist: %s. Use an existing artefact or omit --evidence." % args.evidence)
        evidence_hash = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
    result = "passed" if args.result == "present" else args.result
    if args.skipped < 0 or args.failed < 0 or (args.executed is not None and args.executed < 0):
        raise ValueError("Test counts cannot be negative")
    if result == "passed":
        if not (args.command_line or "").strip():
            raise Refused("A pass needs --command (what ran).")
        if not args.executed or args.executed < 1 or args.failed:
            raise Refused("A pass needs --executed of at least 1 and no failures. Zero discovered tests, a skipped target or a successful compile is not a pass; record `blocked` with a --note instead.")
    elif result != "different" and (not args.note or ((args.behaviour or result == "missing") and not args.note.strip())):
        if result == "missing":
            raise Refused("A missing behaviour needs --note saying how its absence was established.")
        raise Refused("A %s result needs --note: the symptom and the smallest reproduction, or what blocks the check." % result)
    tree = Tree(repo, state_dir)
    context = source_context(repo, state_dir)
    recorded = []
    for item in items:
        needs_inputs = result not in ("missing", "different") and not (args.behaviour and result == "blocked")
        if needs_inputs:
            digest, count = check_digest(tree, manifest, item, target, args.check)
        if needs_inputs and count == 0:
            raise Refused("No file matches the inputs of target %r, so a later change could not make this result stale. Fix the globs with `target`." % target)
        receipt = {
            "check": args.check, "result": result, "run_id": run["id"], "at": now().isoformat(),
            "head": context["head"], "dirty": bool(context["dirty_paths"]),
            "command": args.command_line,
            "executed": args.executed, "failed": args.failed, "skipped": args.skipped, "environment": args.environment, "note": args.note,
        }
        if needs_inputs:
            receipt.update(input_digest=digest, input_files=count)
        if result == "different":
            receipt["decision"] = args.decision
        if args.evidence:
            receipt.update(evidence=args.evidence, evidence_sha256=evidence_hash)
        if comparison(args.check) and result == "passed":
            receipt.update(reviewer=args.reviewer, implementer=args.implementer, revision=args.revision)
            if problem := review_problem(receipt):
                raise Refused(problem)
            if evidence_file(receipt) and evidence_path.stat().st_size == 0:
                raise Refused("A comparison needs nonempty evidence.")
            spec = item.get("review_spec")
            if spec and (not local_path(repo, spec).is_file() or git(repo, "show", "HEAD:" + spec) != local_path(repo, spec).read_bytes()):
                raise Refused("Commit the current review specification before accepting comparisons.")
        for behaviour in dict.fromkeys(args.behaviour or [None]):
            save_receipt(item, dict(receipt, behaviour=behaviour) if behaviour else receipt)
        if not args.behaviour and args.check not in required_checks(manifest, item) and args.check not in item.get("waived", {}):
            item["require"].append(args.check)
        recorded.append(item["id"])
    save_ledger(paths, ledger)
    view = render_status(repo, state_dir, manifest, paths, ledger)
    return {"recorded": recorded, "check": args.check, "result": args.result, "run": run["id"], "phase": view["phase"], "do": view["do"]}


def command_compact_evidence(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    all_targets = {**manifest.get("deferred_targets", {}), **manifest["targets"]}
    patterns = [pattern for target in all_targets.values() for pattern in target["inputs"]]
    patterns += [pattern for item in ledger["items"] for pattern in item.get("inputs", [])]
    protected = {(repo / name).resolve() for name in Tree(repo, state_dir).match(patterns)}
    protected.update(paths.values())
    protected.add(state_dir / "manifest.json")

    def matches_keep(path):
        return any(fnmatchcase(path.relative_to(repo).as_posix(), pattern) for pattern in args.keep)

    def keep(path, resolved):
        return (resolved in protected or paths["runs"] in resolved.parents
                or ".git" in resolved.relative_to(repo).parts
                or matches_keep(path) or matches_keep(resolved))

    groups, invalid, kept = {}, {}, set()
    for item in ledger["items"]:
        for receipt in item.get("receipts", []):
            name = evidence_file(receipt)
            if not name:
                continue
            try:
                resolved = local_path(repo, name)
            except ValueError as error:
                invalid[name] = str(error)
                continue
            path = repo / name
            if comparison(receipt["check"]) and receipt["result"] == "passed":
                protected.add(resolved)
            groups.setdefault(resolved, []).append((path, receipt))
            problem = evidence_problem(path, receipt.get("evidence_sha256"))
            if problem:
                invalid[name] = problem + name

    evidence_paths = {path: path.resolve() for path in sorted(paths["evidence"].rglob("*")) if path.is_file()}
    protected.update(resolved for path, resolved in evidence_paths.items() if matches_keep(path))
    unreferenced, remove = [], set()
    for path, resolved in evidence_paths.items():
        if resolved not in groups:
            name = path.relative_to(repo).as_posix()
            unreferenced.append(name)
            if repo not in resolved.parents or keep(path, resolved):
                kept.add(name)
            elif args.prune_unreferenced:
                remove.add(path)

    archived = 0
    for resolved, group in groups.items():
        # Any retained reference protects the file shared by these receipts.
        if any(receipt["evidence"] in invalid or keep(path, resolved) for path, receipt in group):
            kept.update(receipt["evidence"] for _, receipt in group if receipt["evidence"] not in invalid)
            continue
        for path, receipt in group:
            receipt["archived_evidence"] = {"path": receipt.pop("evidence"), "sha256": receipt.pop("evidence_sha256")}
            # Unlink a referenced symlink itself, not an unreferenced target.
            remove.add(path.parent.resolve() / path.name)
            archived += 1
    if archived:
        # Persist the archive before unlinking so a failed write cannot stale a pass.
        save_ledger(paths, ledger)
    for path in sorted(remove):
        path.unlink(missing_ok=True)
    return {"archived_receipts": archived, "removed": sorted(path.relative_to(repo).as_posix() for path in remove),
            "invalid": invalid, "kept": sorted(kept), "unreferenced": unreferenced}


def command_waive(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    parse_check(manifest, args.check)
    accepted_decision(paths, args.decision, "Waiving a check")
    matches = [item for item in ledger["items"] if item["id"] == args.item]
    if not matches:
        raise ValueError("No item " + args.item)
    require_exception(paths, args.decision, matches[0], args.check)
    matches[0].setdefault("waived", {})[args.check] = args.decision
    save_ledger(paths, ledger)
    render_status(repo, state_dir, manifest, paths, ledger)
    return {"item": args.item, "waived": args.check, "decision": args.decision}


def command_decide(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    refuse_unreadable_decisions(paths["decisions"], "decide")
    decisions = read_decisions(paths)
    known = {decision["id"] for decision in decisions}
    for reference in (args.supersedes, args.confirms):
        if reference and reference not in known:
            raise ValueError("No decision " + reference)
    if args.confirms and args.authority == "assumption":
        raise Refused("Confirming needs an authority other than assumption: the user's words, a source location, a vendor document or an experiment.")
    decision_id = "D-%03d" % (len(decisions) + 1)
    lines = ["", "## %s · %s" % (decision_id, args.title.strip()), "", "- Date: " + now().strftime("%Y-%m-%d")]
    for label, value in [
        ("Scope", args.scope), ("Decision", args.decision), ("Reason", args.reason), ("Alternatives rejected", args.alternatives),
        ("Authority", args.authority + ": " + args.authority_ref), ("Revisit when", args.revisit),
        ("Supersedes", args.supersedes), ("Confirms", args.confirms),
    ]:
        if value:
            lines.append("- %s: %s" % (label, " ".join(value.split())))
    create_text(paths["decisions"], DECISIONS_TEMPLATE)
    with paths["decisions"].open("a", encoding="utf-8") as stream:
        stream.write("\n".join(lines) + "\n")
    render_status(repo, state_dir, manifest, paths, ledger)
    status = "assumed" if args.authority == "assumption" else "accepted"
    return {"id": decision_id, "status": status, "note": ("Name this assumption in the final reply so the user can veto it." if status == "assumed" else None)}


def command_start(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    opened = [run for run in read_runs(repo, paths) if run["status"] == "in_progress"]
    stamp = now()
    if opened:
        if not args.interrupted or {run["id"] for run in opened} != set(args.interrupted):
            raise Refused("Run %s is still open. If this session opened it, keep using it. Otherwise read %s, reconcile it with the tree, then run `start --interrupted %s`." % (opened[0]["id"], opened[0]["record"], " ".join(run["id"] for run in opened)))
        for run in opened:
            path = repo / run["record"]
            text = path.read_text(encoding="utf-8").replace("Run status: in_progress", "Run status: interrupted", 1)
            write_atomic(path, text.rstrip("\n") + "\n\n## Addendum " + stamp.strftime("%Y-%m-%d") + "\n\nClosed as interrupted by the next run. Its outcome was never recorded; treat its claims as unverified.\n")
    view = assess(repo, state_dir, manifest, paths, ledger)
    run_id = stamp.strftime("%Y%m%dT%H%M%S.%fZ")
    path = paths["runs"] / (run_id + ".md")
    handoff = view["last_handoff"]
    inherited = ["Phase at start: %s. %s" % (view["phase"], view["reason"])]
    if handoff:
        inherited += ["Previous run: %s (%s)." % (handoff["run"], handoff["outcome"]), "Its next action: " + handoff["next_action"], "Its not done: " + handoff["not_done"]]
    if view["interrupted_since_handoff"]:
        inherited.append("Interrupted since then, outcome unrecorded: " + ", ".join(view["interrupted_since_handoff"]))
    inherited += ["- %s %s: %s%s" % (entry["item"], entry["check"], entry["state"], (" — " + entry["why"]) if entry.get("why") else "") for entry in view["attention"][:10]]
    content = (
        "# Reflex run " + run_id + "\n\n"
        "Run status: in_progress\n\nStarted: " + stamp.isoformat() + "\n\n"
        "## Source at start\n\n```json\n" + json.dumps(view["source_now"], indent=2) + "\n```\n\n"
        "## Inherited\n\n" + "\n".join(inherited) + "\n\n"
        "## Chose and why\n\nNot selected yet.\n\n"
        "## Did\n\n" + PLACEHOLDERS["Did"] + "\n\n"
        "## Findings\n\nReasoning, hypotheses and failed attempts that a receipt cannot hold. Check results go in the ledger through `receipt`.\n\n"
        "## Not done\n\n" + PLACEHOLDERS["Not done"] + "\n\n"
        "## Next action\n\n" + PLACEHOLDERS["Next action"] + "\n"
    )
    if not create_text(path, content):
        raise ValueError("Run ID collision; retry")
    render_status(repo, state_dir, manifest, paths, ledger)
    return {"run_id": run_id, "record": path.relative_to(repo).as_posix(), "do": view["do"]}


def command_finish(repo, state_dir, args):
    manifest, paths, ledger = load_state(repo, state_dir)
    run = open_run(repo, paths, args.run)
    path = repo / run["record"]
    text = path.read_text(encoding="utf-8")
    for heading, placeholder in PLACEHOLDERS.items():
        body = section(text, heading)
        if not body or body == placeholder:
            raise Refused("Write the `## %s` section of %s before finishing. For Next action give a command or procedure, its target and the result that would accept it; write `None` only when nothing remains." % (heading, run["record"]))
    unresolved = []
    for item in ledger["items"]:
        for receipt in item.get("receipts", []):
            if receipt["check"].partition(":")[0] not in manifest["targets"]:
                continue
            if receipt["run_id"] == run["id"] and receipt["result"] in ("failed", "blocked"):
                unresolved.append(result_label(item["id"], *receipt_key(receipt)))
    if args.outcome == "complete" and unresolved:
        raise Refused("This run recorded checks that still fail or are blocked (%s). Finish as `partial` or `blocked`." % ", ".join(sorted(unresolved)))
    text = text.replace("Run status: in_progress", "Run status: " + args.outcome, 1).replace("\n\n## Source at start", "\n\nFinished: " + now().isoformat() + "\n\n## Source at start", 1)
    write_atomic(path, text)
    view = render_status(repo, state_dir, manifest, paths, ledger)
    return {"run": run["id"], "outcome": args.outcome, "phase": view["phase"], "assumed_decisions": view["assumed_decisions"], "attention_total": view["attention_total"], "handoff": "Commit the state directory with the change it describes. In the final reply state the outcome, what was verified on which target, what is not done and the next action."}


def command_next(repo, state_dir, args):
    data = read_manifest(state_dir)
    if data is None:
        return {"schema_version": None, "phase": "uninitialized", "do": "Inspect existing plans and records, then run `init`."}
    if data["schema_version"] == 1:
        return {"schema_version": 1, "phase": "legacy", "do": "Run `migrate`. It adds the ledger and product context and keeps every existing record.", "read": sorted(data.get("paths", {}).values())}
    if data["schema_version"] == 2:
        return {"schema_version": 2, "phase": "legacy", "do": "Run `migrate`. It keeps the latest receipt for each check and adds app parity.", "read": sorted(data.get("paths", {}).values())}
    manifest, paths, ledger = load_state(repo, state_dir)
    view = assess(repo, state_dir, manifest, paths, ledger)
    if view["open_runs"]:
        ids = " ".join(run["id"] for run in view["open_runs"])
        view["do"] = "Run %s is still open. If this session opened it, continue it. Otherwise read its record, reconcile it with the tree and run `start --interrupted %s`. Then: %s" % (ids, ids, view["do"])
    elif view["interrupted_since_handoff"]:
        view["do"] = "Read the interrupted run records (%s) and reconcile their unrecorded work with the tree. Then: %s" % (", ".join(view["interrupted_since_handoff"]), view["do"])
    recorded, current = manifest.get("skill"), skill_copy()
    view["skill_copy"] = {"digest": current["digest"], "recorded_digest": (recorded or {}).get("digest"), "recorded_on": (recorded or {}).get("recorded")}
    if not recorded:
        view["do"] = "The state does not record which copy of this skill wrote it; run `init` to record this one. Then: " + view["do"]
    elif recorded.get("digest") != current["digest"]:
        view["do"] = ("This copy of the skill differs from the one that last recorded this state (on %s). It may be newer or older: compare it with the skill's source, "
                      "read the references this step needs, then run `init` to record this copy. Then: %s" % (recorded.get("recorded"), view["do"]))
    return view


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default=".", help="Project repository root (default: current directory)")
    common.add_argument("--state-dir", default=".reflex", help="State directory relative to the repository (default: .reflex)")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name, handler, summary):
        sub = commands.add_parser(name, parents=[common], help=summary, description=summary)
        sub.set_defaults(handler=handler)
        return sub

    sub = add("init", command_init, "Create missing state files and record which copy of this skill is in use. Never overwrites a record.")
    sub.add_argument("--status-doc", help="Existing status document to adopt, relative to the repository")
    sub.add_argument("--decisions-doc", help="Existing decisions document to adopt, relative to the repository")
    add("migrate", command_migrate, "Upgrade schema 1 or 2 state in place. Keep only the latest receipt for each check.")
    add("next", command_next, "Read-only. Report where each item stands, app parity, checks needing attention and one next step.")
    add("resume", command_next, "Alias of next.")
    sub = add("target", command_target, "Declare a target (core, ios, android, web) and the source globs whose changes make its results stale.")
    sub.add_argument("--name", required=True)
    sub.add_argument("--inputs", required=True, nargs="+", metavar="GLOB", help="Repository-relative globs; * also matches /")
    sub = add("defer-target", command_defer_target, "Defer a selected app with a user decision. Restore it with target.")
    sub.add_argument("--name", required=True)
    sub.add_argument("--decision", required=True)
    sub = add("item", command_item, "Add a work item, or update one with --id. Items are features or journeys with one acceptance result shared by every target.")
    sub.add_argument("--id", help="Existing item to update, such as F-001")
    sub.add_argument("--title")
    sub.add_argument("--acceptance", help="The observable result that proves the item on every target")
    sub.add_argument("--behaviour", action="append", metavar="TEXT", help="Add a one-line observable behaviour with a stable ID; repeatable")
    sub.add_argument("--state", choices=("planned", "active", "dropped"))
    sub.add_argument("--ui", action="store_true", help="Require independent visual review on every selected host")
    sub.add_argument("--motion", action="store_true", help="Require visual and motion review on every selected host")
    sub.add_argument("--review-spec", help="Committed item checklist with fixture and reference versions. Implies --ui")
    sub.add_argument("--ui-id", action="append", help="Identifier every UI target must use for this item; repeatable")
    sub.add_argument("--require", action="append", metavar="TARGET:KIND", help="Extra required check, such as android:binding; repeatable. Kinds: " + ", ".join(KINDS))
    sub.add_argument("--inputs", nargs="+", metavar="GLOB", help="Extra files whose changes make this item's results stale")
    sub.add_argument("--decision", help="Accepted decision ID; required to drop an item")
    sub.add_argument("--bypass-reason", help="Why a second item must be active before any slice is proven")
    sub = add("resume-note", command_resume_note, "Replace an item's current status, next step and optional blocker.")
    sub.add_argument("--item", required=True)
    sub.add_argument("--status", required=True)
    sub.add_argument("--next", required=True)
    sub.add_argument("--blocker")
    sub = add("receipt", command_receipt, "Replace the latest result for a check or app behaviour in the open run.")
    sub.add_argument("--item", required=True, action="append", help="Item ID; repeatable when one command covered several items")
    sub.add_argument("--check", required=True, metavar="TARGET:KIND")
    sub.add_argument("--behaviour", action="append", metavar="ID", help="Behaviour covered by this app journey; repeatable for one item")
    sub.add_argument("--result", required=True, choices=RESULTS + CELL_RESULTS)
    sub.add_argument("--decision", help="Accepted decision ID; required for a different behaviour")
    sub.add_argument("--command", dest="command_line", help="The exact command or procedure that ran")
    sub.add_argument("--reviewer", help="Independent review thread or person ID")
    sub.add_argument("--implementer", help="Implementation thread or person ID")
    sub.add_argument("--revision", help="Full reviewed integration commit SHA")
    sub.add_argument("--evidence", help="Optional artefact inside the repository, or a durable http(s) URL")
    sub.add_argument("--executed", type=int)
    sub.add_argument("--failed", type=int, default=0)
    sub.add_argument("--skipped", type=int, default=0)
    sub.add_argument("--environment", help="Host, OS, simulator, emulator or device, ABI and toolchain")
    sub.add_argument("--note", help="Limits of a pass; required for failed, blocked and missing")
    sub.add_argument("--run", help="Run ID when several runs are open")
    sub = add("compact-evidence", command_compact_evidence, "Archive file paths and hashes in receipts and delete the corresponding files. Keep named artefacts with --keep.")
    sub.add_argument("--keep", action="append", default=[], metavar="GLOB", help="Keep files matching a repository-relative glob; repeatable, * also matches /")
    sub.add_argument("--prune-unreferenced", action="store_true", help="Also delete unreferenced files under the evidence directory, except those kept")
    sub = add("waive", command_waive, "Stop requiring a check for an item, citing the accepted decision that allows the difference.")
    sub.add_argument("--item", required=True)
    sub.add_argument("--check", required=True, metavar="TARGET:KIND")
    sub.add_argument("--decision", required=True)
    sub = add("decide", command_decide, "Append a decision and get its ID. Authority `assumption` records a default the user has not confirmed.")
    sub.add_argument("--title", required=True)
    sub.add_argument("--decision", required=True, help="What was chosen")
    sub.add_argument("--reason", required=True)
    sub.add_argument("--authority", required=True, choices=AUTHORITIES)
    sub.add_argument("--authority-ref", required=True, help="The user's words, a file or URL with access date, or the evidence path of an experiment")
    sub.add_argument("--alternatives", help="Options considered and why each was rejected")
    sub.add_argument("--scope")
    sub.add_argument("--revisit", help="The condition that should reopen this decision")
    sub.add_argument("--supersedes", metavar="D-NNN")
    sub.add_argument("--confirms", metavar="D-NNN", help="Turn an assumed decision into an accepted one")
    sub = add("start", command_start, "Open a run record. Refuses while another run is open.")
    sub.add_argument("--interrupted", nargs="+", metavar="RUN_ID", help="Close these open runs as interrupted after reconciling them")
    sub = add("finish", command_finish, "Close the open run after its Did, Not done and Next action sections are written.")
    sub.add_argument("--outcome", required=True, choices=OUTCOMES)
    sub.add_argument("--run", help="Run ID when several runs are open")

    args = parser.parse_args()
    try:
        repo = Path(args.repo).resolve()
        if not repo.is_dir():
            raise ValueError("Repository directory does not exist: " + args.repo)
        state_dir = local_path(repo, args.state_dir)
        if state_dir == repo:
            raise ValueError("Select a state subdirectory, not the repository root")
        print(json.dumps(args.handler(repo, state_dir, args), indent=2, ensure_ascii=False))
        return 0
    except Refused as refusal:
        print("reflex_state: refused: " + str(refusal), file=sys.stderr)
        return 2
    except (OSError, ValueError, TypeError, KeyError) as error:
        print("reflex_state: " + str(error) + ". Run with --help for usage.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
