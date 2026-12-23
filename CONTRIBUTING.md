# Contributing

Start with a reproducible operator task and a small fictional example. Describe what you expected, what happened, which revision you tried and the narrowest change that would help. Keep reports and code from private repositories out of issues and pull requests.

## Local checks

From the repository root with Python 3.9+ and a recent Git installation:

```bash
python3 -m unittest discover -s tests -v
python3 skills/scout/scripts/scout.py inventory --repo . --limit 20
python3 skills/scout/scripts/scout.py check examples/borrow-desk.json --repo examples/borrow-desk
python3 skills/scout/scripts/scout.py check examples/command-line.json --repo examples/command-line
```

The tests create temporary Git fixtures. They require no network, project dependencies or model calls. For a prompt change, follow the [independent evaluation](evals/README.md) on a fresh session and record limitations. For a report change, check mobile width, keyboard controls, printing under active filters and escaping of untrusted text.

## Where changes belong

- Review behavior and routing belong in [SKILL.md](skills/scout/SKILL.md).
- Evidence and scoring rules belong in [evidence.md](skills/scout/references/evidence.md).
- Update the [contract](skills/scout/references/report.md), validator, examples and tests together. Version breaking format changes.
- Keep help and runtime references inside the portable skill. Keep public setup and demonstration material at the repository level.
- Run the helper from a trusted installation. Avoid new network calls and third-party packages. The standalone report should continue working offline.

Explain the evidence for any model claim and link to the provider. Do not present a price estimate as a measured audit cost. Keep changes compatible with the [MIT license](LICENSE).
