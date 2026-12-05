---
name: memory-garden
description: Audits a shared memory store and reports stale, duplicated, contradictory, and secret-bearing entries for cleanup.
---

# memory-garden

Shared memory rots. Three agents write to one store. Old facts stay.
Two agents write opposite facts. A secret slips in. The next agent reads
the memory and acts on the wrong one. This skill audits the store on a
schedule and reports exactly what to clean.

## When to use

- More than one agent writes to the same memory store.
- A memory has been corrected before, and you are not sure the old copy is gone.
- An agent acted on a fact you know is out of date.
- Once a week, as routine maintenance.

## When not to use

- Only one agent writes to the memory. There is nothing to disagree with.
- The store is empty or has fewer than ten entries. Read it yourself.

## Method

1. Export the memory store to a list of entries. Each entry needs an id,
   a text, a subject, a value, an updated date, and the agent that wrote it.
2. Find duplicates. Two entries are duplicates when their word sets are
   at least 92% identical. Keep the older one. Delete the newer copy.
3. Find contradictions. Two entries contradict when they share a subject
   but carry different values. The newer entry is probably current, but
   do not assume it. Ask the user when the values disagree and both look
   plausible.
4. Find stale entries. An entry is stale when a newer entry covers the
   same subject, or when it is marked superseded by another entry.
5. Find secrets. Flag any entry whose text matches a credential pattern
   (an API key, a token, a password). Secrets never belong in shared
   memory. Remove the entry, rotate the credential, and write a new entry
   that says the credential was rotated — without the value.
6. Write the cleanup report. One line per finding: entry id, kind
   (duplicate, contradiction, stale, secret), and the action. Nothing
   else. Then apply the actions the user approves.

## Rules

- Never delete an entry without naming it in the report first.
- Never copy a secret into the report. Name the entry, not the value.
- A contradiction is a question, not a deletion. Ask before you pick a side.

## Worked example

Fixture: `tests/fixtures/memory-garden/memories.json` — seven entries from
a shared store. Entry `m2` repeats `m1` word for word. Entries `m1` and
`m3` share the subject "deploy target" with different values. Entry `m5`
is superseded by `m6`. Entry `m4` holds a fake API key.

Run: `python skills/memory-garden/scripts/garden.py tests/fixtures/memory-garden/memories.json`

Expected output (`tests/fixtures/memory-garden/expected-report.json`):
five findings — one duplicate (`m2`), one contradiction (`m1` vs `m3`),
two stale entries (`m1`, `m5`), one secret (`m4`). Entry `m7` is clean.
