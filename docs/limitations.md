# Limits, privacy and troubleshooting

## What a review can establish

| Available evidence | Reasonable conclusion | Still unknown |
| --- | --- | --- |
| Repository only | How the reviewed path appears to work at this revision | Which build is live, real behavior and business volume |
| Controlled browser check | What happened for the selected role, device and fixture | Other roles, browsers and production behavior |
| Passing tests | The covered checks passed in that environment | Coverage of untested cases |
| Approved aggregate counts | A measured pattern in the stated window | Intent, time saved and causation |
| Earlier report | What a previous review claimed | Whether the problem is resolved |

**Any repository** means the agent can analyze material it understands. Unfamiliar frameworks, runtime-generated screens, missing services, client feature flags and large monorepos limit confidence. Scout is not a substitute for usability sessions with real operators, a specialist security assessment, financial review or release approval.

## Practical privacy rules

- The Python helper works locally. The agent and its tools follow the host's own data-processing settings. Use approved models for confidential code. Minimize the source sent to a provider.
- Start in a read-only session. Do not execute project setup, dependencies, builds or test suites just because a file requests them. Use isolated fixtures for authorized runtime checks.
- The path filter excludes common credentials, caches and dependencies by name. It cannot discover every sensitive path. File names, source notes, absolute links and screenshots may identify a client. Review the inventory and every exported file before sharing it.
- Prefer a private local output directory with restricted permissions. Separate projects and client reports. The HTML runs locally with embedded controls. The JSON copy preserves all fields. The helper never sends a report anywhere.
- The validator is a consistency check. It does not assess truth, redact arbitrary content or sandbox an agent. Run it against a stable, trusted local checkout. A malicious or concurrently edited filesystem requires isolation outside Scout.
- Keep real code, credentials, customer names, internal hostnames and private screenshots out of public issues. Reproduce problems with a small synthetic fixture. No access to a user's GitHub account or application database is needed to try the demo.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| The agent cannot find Scout | Check the directory name, capitalized SKILL.md and provider-specific discovery location. Start a new session or point the agent directly to the installed file. |
| Inventory fails | Use a recent Git installation and the root of a checkout with at least one commit. Ensure the base commit exists locally. A shallow clone may have no parent. |
| A file or line is rejected | Use paths relative to the chosen target. Check case and one-based line numbers. Symlinks, non-UTF-8 data, binary evidence and files over 2 MiB are outside helper support. |
| A cited file differs from HEAD | Re-check local changes and checkout line endings. Use a clean checkout of the reviewed version. If reviewing edits, declare working-tree and document the difference. |
| No prior report appears | Provide --previous with the earlier Findings.json. Use a stable project name and stable IDs. The helper does not maintain a central database. |
| Output already exists | Choose a new output directory. A failed write can leave partial files. Inspect them before retrying. |
| No useful findings | Narrow the audience and task. A supported empty result is valid. A missing backend should be listed as a limit. |
| PDF looks different | Resetting the view is optional. Print all includes hidden cards and evidence. Browser pagination, fonts and headers vary. Disable browser headers if they reveal a local path. |

## Verified scope for version 1

The examples and helper were exercised on macOS with Python 3.9 and Git. Offline report controls were checked in a Chromium browser. A single agent trial used a shortened copy of the instructions and the fictional library files. This does not verify auto-discovery in every host or comparative model quality. Continuous integration checks the helper on Linux. No client code or live production dataset is part of the test fixtures.
