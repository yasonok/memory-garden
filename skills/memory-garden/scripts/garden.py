"""memory-garden: audit a shared memory export and report what to clean.

Finds duplicates (word-set similarity >= 0.92), contradictions (same
subject, different value), stale entries (superseded, or covered by a
newer entry on the same subject), and secrets (credential patterns).
Prints a JSON report. Exits 0 even when findings exist; findings are
the output, not an error.
"""

import json
import re
import sys
from pathlib import Path

SECRET_RE = re.compile(
    r"sk-[A-Za-z0-9-]{8,}|(api[_-]?key|password|token)\s*[:=]\s*\S+",
    re.IGNORECASE,
)
WORD_RE = re.compile(r"[a-z0-9]+")


def words(text: str) -> set[str]:
    return set(WORD_RE.findall(text.lower()))


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def audit(entries: list[dict]) -> dict:
    findings: list[dict] = []

    # Duplicates: keep the older entry, delete the newer copy.
    duplicate_newer: set[str] = set()
    for i, a in enumerate(entries):
        for b in entries[i + 1 :]:
            if jaccard(words(a["text"]), words(b["text"])) >= 0.92:
                older, newer = sorted([a, b], key=lambda e: e["updated"])
                duplicate_newer.add(newer["id"])
                findings.append(
                    {
                        "kind": "duplicate",
                        "entries": [older["id"], newer["id"]],
                        "action": f"keep {older['id']}, delete {newer['id']}",
                        "reason": "word sets are at least 92% identical",
                    }
                )

    # Contradictions and stale entries, grouped by subject.
    by_subject: dict[str, list[dict]] = {}
    for entry in entries:
        by_subject.setdefault(entry["subject"], []).append(entry)
    for subject, group in by_subject.items():
        values = {e["value"] for e in group}
        if len(values) > 1:
            ordered = sorted(group, key=lambda e: e["updated"])
            # One entry per distinct value, earliest first.
            by_value: dict[str, dict] = {}
            for e in ordered:
                by_value.setdefault(e["value"], e)
            conflicting = sorted(by_value.values(), key=lambda e: e["updated"])
            findings.append(
                {
                    "kind": "contradiction",
                    "entries": [e["id"] for e in conflicting],
                    "action": (
                        f"decide which value is current for '{subject}'; "
                        f"{ordered[-1]['id']} is the newest"
                    ),
                    "reason": f"same subject '{subject}', different values",
                }
            )
            for old in ordered[:-1]:
                # A newer copy of a duplicate is already reported as such.
                if old["id"] in duplicate_newer:
                    continue
                findings.append(
                    {
                        "kind": "stale",
                        "entries": [old["id"]],
                        "action": f"delete {old['id']} once the value is decided",
                        "reason": (
                            f"older entry on '{subject}', "
                            f"newer entry {ordered[-1]['id']} exists"
                        ),
                    }
                )

    # Explicitly superseded entries.
    for entry in entries:
        if entry.get("superseded_by"):
            findings.append(
                {
                    "kind": "stale",
                    "entries": [entry["id"]],
                    "action": f"delete {entry['id']}",
                    "reason": f"superseded by {entry['superseded_by']}",
                }
            )

    # Secrets.
    for entry in entries:
        if SECRET_RE.search(entry["text"]):
            findings.append(
                {
                    "kind": "secret",
                    "entries": [entry["id"]],
                    "action": (
                        f"remove {entry['id']}, rotate the credential, "
                        "and record the rotation without the value"
                    ),
                    "reason": "text matches a credential pattern",
                }
            )

    findings.sort(key=lambda f: (f["kind"], f["entries"]))
    return {
        "findings": findings,
        "summary": {
            kind: sum(1 for f in findings if f["kind"] == kind)
            for kind in ("duplicate", "contradiction", "stale", "secret")
        },
    }


def main() -> int:
    entries = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(audit(entries), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
