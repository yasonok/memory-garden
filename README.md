# memory-garden

Audits a shared memory store and reports stale, duplicated, contradictory, and secret-bearing entries for cleanup.

The skill itself is [`skills/memory-garden/SKILL.md`](skills/memory-garden/SKILL.md).

## The failure mode: The memory rots

Three agents write to one shared memory. Old facts stay. Two agents write opposite facts. A secret slips in. The next agent reads the memory and acts on the wrong one.

## What it does

memory-garden audits the store on a schedule and reports exactly what to clean. One line per finding: entry id, kind (duplicate, contradiction, stale, secret), and the action. Nothing else. Then you apply the actions you approve. It never deletes an entry without naming it in the report first, never copies a secret into the report, and treats a contradiction as a question, not a deletion.

## Installation (30-second setup)

```bash
git clone https://github.com/yasonok/memory-garden.git
cd memory-garden
cp -r skills/* ~/.claude/skills/
```

That is it. The skill is one folder with a `SKILL.md` file. Copy it into
your skills directory and it is ready.

To run the checks that prove the worked example works:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/ruff check .
```

## Worked example

Fixture: `tests/fixtures/memory-garden/memories.json` — seven entries from a shared store. Entry `m2` repeats `m1` word for word. Entries `m1` and `m3` share the subject "deploy target" with different values. Entry `m5` is superseded by `m6`. Entry `m4` holds a fake API key.

Run: `python skills/memory-garden/scripts/garden.py tests/fixtures/memory-garden/memories.json`

Expected output (`tests/fixtures/memory-garden/expected-report.json`): five findings — one duplicate (`m2`), one contradiction (`m1` vs `m3`), two stale entries (`m1`, `m5`), one secret (`m4`). Entry `m7` is clean.

## License

MIT. See [LICENSE](LICENSE).
