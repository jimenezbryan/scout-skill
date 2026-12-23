# Report contract · version 1

For a chat review, include the scope, strongest recommendation, existing capabilities, evidence, limits and ranked findings. For portable reports, prepare one UTF-8 JSON object. Use the CLI below to validate and render it. The helper never invokes a model.

## Example

```json
{
  "version": 1,
  "project": "Borrow Desk",
  "revision": "working-tree",
  "scope": "Source review of the librarian’s path from a member record to a new loan. Fictional example.",
  "checks": "Read the member links, both loan form fields and the history branch. Compared direct entry with entry from a member record.",
  "limitations": "No login, server, deployment, usage data or browser run was reviewed. Scores are estimates.",
  "features": [
    "Member record with separate New loan and Loan history links",
    "Standalone loan entry with required member and book fields",
    "History mode hides the loan form"
  ],
  "findings": [
    {
      "id": "LOAN-001",
      "title": "Carry the member into New loan",
      "priority": "Now",
      "difficulty": "Medium",
      "value": 4,
      "confidence": "supported",
      "problem": "The librarian opens a member, selects New loan and has to enter the member number again.",
      "impact": "The operator repeats an identifier on the main checkout path. This adds typing and creates a chance of selecting another member.",
      "fix": "Offer the selected member on the existing form. Show the member clearly and keep direct entry available. Confirm the operator can act on the selection before saving.",
      "acceptance": "Starting from M-203 shows that member. Direct entry stays blank. Switching members clears the earlier choice. Opening the page records no loan.",
      "model": "One coding agent and a librarian for the walkthrough",
      "evidence": [
        {
          "path": "member.html",
          "line": 5,
          "note": "New loan opens the generic form while the adjacent history link passes the member number."
        },
        {
          "path": "loan.html",
          "line": 6,
          "note": "The required member field starts empty."
        },
        {
          "path": "loan.html",
          "line": 11,
          "note": "Only history mode reads the member number."
        }
      ]
    }
  ]
}
```

## Rules

- Use the same stable `project` string across reports. Use the full lowercase Git commit ID when every cited file matches HEAD byte for byte. Use `working-tree` for excerpts, non-Git folders or local edits and describe scope in ordinary language. Include the date or version in scope where available.
- `scope`, `checks` and `limitations` must be nonempty. `features` is a list of reviewed capabilities. `findings` can be empty. Do not add a finding just to generate output.
- Reuse a prior ID only for the same actor, problem and surface. Use uppercase letters, digits and dashes with a numeric suffix such as `LOAN-001`. Keep IDs unique.
- Required finding text fields are `id`, `title`, `problem`, `impact`, `fix`, `acceptance`, `priority`, `difficulty` and `confidence`. Use `Now`, `Next` or `Later`, `Small`, `Medium` or `Large`, and `observed`, `supported` or `hypothesis`. Value is an integer from 1 through 5. Follow [the evidence guide](evidence.md).
- For observed findings include `observation` with environment and result. For hypotheses use a validation step as `acceptance`. Never label a hypothesis Now. Optional `model` gives the suggested reviewer or role.
- Cite at least one source per finding using a relative path with forward slashes, one-based integer line and a note explaining its relevance. Leave runtime-only findings without a safe file reference in the chat summary. Use no personal identifiers, absolute paths, access tokens or raw customer data. Every input field, even an extra field, appears in the copied JSON.
- The helper checks the format, files and line ranges. It cannot evaluate the meaning of an assertion. Check evidence manually. Use only readable UTF-8 text up to 2 MiB per file. Avoid symlinks, hidden credentials, generated files and vendor directories.

## Local helper

Use the script from your **trusted installation** with explicit paths. Replace `SKILL_DIR`, `TARGET` and the report paths. The examples below use a POSIX shell.

```bash
python3 "$SKILL_DIR/scripts/scout.py" inventory --repo "$TARGET" --limit 100
python3 "$SKILL_DIR/scripts/scout.py" inventory --repo "$TARGET" --base HEAD~1
python3 "$SKILL_DIR/scripts/scout.py" check findings.json --repo "$TARGET"
python3 "$SKILL_DIR/scripts/scout.py" render findings.json --repo "$TARGET" --out ../scout-review
```

Inventory expects the root of a Git checkout with a commit and reports index names, extension counts, truncation and optional committed changes. A rename appears as a removal and an addition. It excludes common secret names and build directories by heuristic. Inspect the result privately. Check staged, unstaged and untracked changes separately when in scope.

Rendering requires a fresh directory outside the reviewed tree. It writes a standalone Report.html, Findings.json, Feature-Inventory.md, Implementation-Plan.md and Changes.md. Use Print all / PDF in a browser for a PDF. Add `--previous path/to/Findings.json` to compare IDs for the same project. Older citations are structurally checked only. A missing ID needs a human recheck. No file is closed or modified automatically.
