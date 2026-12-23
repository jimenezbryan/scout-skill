# Using Scout

## Installation options

The portable unit is the [scout directory](../skills/scout). Keep SKILL.md, agents, references and scripts together. See the [quick start](../README.md#install) for macOS and Linux.

- **Windows PowerShell** — From the cloned repository, run the following. Use `.claude\skills` for Claude Code instead. Use `py -3` in place of `python3` for the examples if your launcher requires it.
- **Other hosts** — Use your host's supported skill directory or provide the full path to SKILL.md. If the agent cannot read files, give it the instructions, evidence rubric and a small, authorized source excerpt with line numbers. Ask for a chat summary.
- **Orca** — Install for your selected coding provider and open the target workspace. A dedicated bot is optional. Scout does not create one. Keep any scheduled reviews disabled until the scope, budget, output folder and allowed tools have been tested.

```powershell
$dest = Join-Path $HOME ".agents\skills\scout"
if (Test-Path $dest) { throw "Review the existing Scout installation first." }
New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
Copy-Item -Recurse -Path .\skills\scout -Destination $dest
```

To update, compare the installed directory with a reviewed release and replace it as a unit. To uninstall, move only that copy or its symlink out of the discovery directory and start a fresh session. Reports remain wherever you chose to save them.

## First real review

1. Open the checkout you intend to review. Name the audience, the job they are trying to finish and any actions that are off limits. Specify a commit if you need repeatability.
2. Ask Scout which revision it reviewed, which paths it traced and what it could not verify. Check one citation yourself.
3. For files, supply a private output location outside the target tree. Keep raw data out. If you ask for a baseline, retain Findings.json with its scope and date.
4. Confirm one suggestion with an operator. When ready, feed selected IDs into plan mode. Implementation is a separate decision.

## Ready-to-use prompts

### Operations

```text
$scout operations
Our dispatchers schedule visits from a phone. Trace choosing a customer,
assigning a visit and handling a schedule change. Look for repeated entry.
Tell me which shortcuts already exist. Use only this checkout.
```

### Full audit with a report

```text
$scout full
Map each product area and role, then prioritize the most useful fixes.
Cite a file and line per finding and state what you skipped. Prepare version 1
JSON in a new private folder outside the project. Run the installed helper's
check and render commands. Give me links to the HTML report and JSON.
Do not run the project's scripts or use live data.
```

### API, CLI or library

```text
$scout quick
Follow the documented first export from a new developer's point of view.
Compare the README with real parser options and error paths. If a requested
feature exists, point to it and avoid proposing a duplicate.
```

### Deeper evidence

```text
$scout deep
Use source and the attached redacted test recording. Call out what is visible
in the recording separately from code evidence. Do not access production.
```

### Compare, verify and plan

```text
$scout changes
Compare the current commit with the release tag I supplied. Include callers
of changed functions. Distinguish removed evidence from resolved problems.

$scout verify
Recheck LOAN-001 from the attached Findings.json against this checkout.
List the acceptance checks that still need a person or running environment.

$scout plan
Prepare a proposal for LOAN-001 only. Give dependencies, risks, rollback,
reviewer and a minimal test. Do not change code or create tickets.

$scout portfolio
Compare only the three reports I attached. Keep each project's scope,
revision and age visible. Flag mismatched coverage before comparing rankings.
```

## Repeatable exercise

Review only the [library files](../examples/borrow-desk) with [this prompt](../evals/prompt.md). Keep the [worked answer](../examples/borrow-desk.json) out of the agent's input. Compare the result against the [grading guide](../evals/README.md). In the [CLI exercise](../examples/command-line), a useful review should resist duplicating an option already present.

## Compare two reports

From the cloned skill repository, use two reports with stable IDs and the same project name. The current report must cite the files under the specified target. Use a fresh output path every time.

```bash
python3 skills/scout/scripts/scout.py render ./examples/borrow-desk.json \
  --repo ./examples/borrow-desk \
  --previous ../scout-demo/Findings.json \
  --out ../scout-repeat
```

After the demo in the README these inputs are identical, so Changes.md should mark both IDs as repeated. For real work, pass a previous baseline, today's report and the correct checkout. The [full contract](../skills/scout/references/report.md) covers revision checks and unsupported evidence.
